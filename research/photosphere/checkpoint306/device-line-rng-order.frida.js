/*
 * Checkpoint306 — original GCam 8.8.225 read-only RNG order observer.
 * This script is NOT executed on a physical phone by CI.
 *
 * frida -U -f com.google.android.GoogleCamera -l device-line-rng-order.frida.js
 *
 * Observes the original LineAligner callsite entries, line-candidate
 * rand return, RANSAC draw return and Ceres seed entry in timestamp order.
 * It does NOT call rand/srand, change the stream, store images or locations.
 * Frida instrumentation can perturb concurrency and timing. The original
 * SHA-pinned library must be verified independently on the target device.
 */
'use strict';

(function () {
  const target = 'liblightcycle.so';
  const EVENT_LIMIT = 600;
  let moduleBase = null;
  let moduleSize = 0;
  let installed = false;
  let events = 0;
  const counts = Object.create(null);

  function append(fields) {
    const key = fields.kind || 'unknown';
    counts[key] = (counts[key] || 0) + 1;
    if (events >= EVENT_LIMIT) return;
    events += 1;
    send(Object.assign({
      checkpoint: 306,
      source: 'read-only-native-original-line-rng',
      ordinal: events,
      tid: Process.getCurrentThreadId(),
      kind_count: counts[key],
      timestamp_ms: Date.now()
    }, fields));
  }

  function originalOffset(address) {
    try {
      if (moduleBase === null || address === null ||
          address.compare(moduleBase) < 0 ||
          address.compare(moduleBase.add(moduleSize)) >= 0) return null;
      return '0x' + address.sub(moduleBase).toString(16);
    } catch (_) {
      return null;
    }
  }

  function attach(pc, label, onEnter) {
    try {
      Interceptor.attach(moduleBase.add(pc), { onEnter });
      append({kind: 'hook-attached', name: label, pc: '0x' + pc.toString(16)});
    } catch (error) {
      append({kind: 'hook-failed', name: label, reason: String(error)});
    }
  }

  function install(module) {
    if (installed) return;
    installed = true;
    moduleBase = module.base;
    moduleSize = module.size;
    append({kind: 'loaded', module: target});

    attach(0x304254, 'LineAligner line randomized branch call', function () {
      append({kind: 'line-candidates-call'});
    });
    attach(0x304f48, 'LineAligner robust estimator call', function () {
      append({kind: 'line-ransac-call'});
    });
    attach(0x31394c, 'Line candidate rand call', function () {
      append({
        kind: 'line-rand-request',
        candidate_count: this.context.x27.toUInt32()
      });
    });
    attach(0x313950, 'Line candidate rand return', function () {
      const count = this.context.x27.toUInt32();
      const draw = this.context.x0.toUInt32();
      append({
        kind: 'line-rand-result',
        candidate_count: count,
        rand_w0: draw,
        chosen_index: count > 0 ? draw % count : null
      });
    });
    attach(0x30f860, 'Native original RANSAC entry', function () {
      append({
        kind: 'ransac-enter',
        caller_offset: originalOffset(this.returnAddress)
      });
    });
    attach(0x30fd64, 'RANSAC first rand result', function () {
      append({kind: 'ransac-first-draw', rand_w0: this.context.x0.toUInt32()});
    });
    attach(0x30fd70, 'RANSAC second rand result', function () {
      append({kind: 'ransac-second-draw', rand_w0: this.context.x0.toUInt32()});
    });
    attach(0x2d70a4, 'Native original Ceres srand argument entry', function () {
      append({
        kind: 'ceres-srand-entry',
        full_width_minus_one: this.context.x0.equals(ptr('0xffffffffffffffff')),
        seed_input_x0: this.context.x0.toString(),
        caller_offset: originalOffset(this.returnAddress)
      });
    });
    append({
      kind: 'trace-ready',
      max_events: EVENT_LIMIT,
      limitation: 'module-local callsites only; not all process-global rand/srand consumers'
    });
  }

  let attempts = 0;
  const poll = setInterval(() => {
    attempts += 1;
    if (installed || attempts > 400) {
      clearInterval(poll);
      if (!installed) append({kind: 'module-not-loaded', attempts});
      return;
    }
    try {
      const mod = Process.findModuleByName(target);
      if (mod !== null) {
        clearInterval(poll);
        install(mod);
      }
    } catch (error) {
      clearInterval(poll);
      append({kind: 'trace-setup-error', reason: String(error)});
    }
  }, 300);
})();
