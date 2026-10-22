"""Small control-flow trace for RenderService notification ordering.

This is not an Android runtime test. It transcribes publish()'s terminal guard,
the store-before-publish order, and the Activity's persisted-status gate to make
the narrow interleaving explicit and check the in-flight-poll cases.
"""

from dataclasses import dataclass, field


@dataclass
class Model:
    store_status: str = "rendering"
    output_uri: str | None = None
    progress: str = "saving"
    active: bool = True
    notices: dict[int, str] = field(default_factory=lambda: {42: "saving"})
    open_visible: bool = False
    image_opened: bool = False

    def store_complete(self):
        self.store_status = "complete"
        self.output_uri = "content://gallery/panorama.jpg"

    def activity_reload(self):
        self.open_visible = self.store_status == "complete"

    def open_panorama(self):
        if self.open_visible and self.output_uri:
            self.image_opened = True

    def publish(self, stage: str):
        # Mirrors the per-id terminal/equal-stage checks in RenderService.publish.
        if self.progress in {"complete", "failed"}:
            return False
        self.progress = stage
        self.notices[42] = stage
        return True

    def cleanup(self):
        self.active = False
        self.notices.pop(42, None)  # stopForeground(STOP_FOREGROUND_REMOVE)
        if self.progress in {"complete", "failed"}:
            self.notices[43] = self.progress


def print_trace(name: str, events: list[str], model: Model):
    print(f"{name}: {' -> '.join(events)}")
    print(
        f"  opened={model.image_opened}, progress={model.progress}, "
        f"notifications={model.notices}"
    )


# UI observes the durable complete state before the next service instruction
# publishes the complete stage. This is reachable because the Activity and
# service worker are separate threads and the UI polls the store every 500 ms.
early_open = Model()
early_open.store_complete()
early_open.activity_reload()
early_open.open_panorama()
notice_at_open = dict(early_open.notices)
assert notice_at_open == {42: "saving"}
print(f"  notification while image opens={notice_at_open}")
early_open.publish("complete")
early_open.cleanup()
print_trace(
    "persist-before-publish window",
    ["store complete", "UI reload exposes Open", "open image", "publish complete", "cleanup"],
    early_open,
)
assert early_open.image_opened
assert early_open.notices == {43: "complete"}

# In-flight progress polling races with terminal publish. If saving arrives
# first, complete supersedes it. If complete wins, the terminal guard rejects
# the late saving update.
for order in (("poll saving", "publish complete"), ("publish complete", "poll saving")):
    m = Model()
    accepted = []
    for event in order:
        stage = "saving" if event == "poll saving" else "complete"
        accepted.append(m.publish(stage))
    assert m.progress == "complete"
    assert m.notices[42] == "complete"
    m.cleanup()
    assert m.notices == {43: "complete"}
    print_trace("poll/terminal order", list(order) + ["cleanup"], m)
    print(f"  accepted={accepted}")

