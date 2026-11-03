/*
 * Original GCam 8.8.225 optional camera+0x30 correction provenance.
 *
 * Frida instrumentation for a physical ARM64 device running the exact
 * APK/library SHA specified in checkpoint299/README.md.
 * This script emits only camera addresses/vptrs and the correction
 * pointer (NO image bytes, JPEGs, or user location).
 *
 * NOT a substitute for testing: the file is syntax-checked in CI but
 * it has not been executed against a physical original GCam session.
 *
 * Usage (with a separately running Frida server / compatible access):
 *   frida -U -f com.google.android.GoogleCamera -l device-correction-trace.frida.js
 *
 * Collect the 'send' JSON payloads from the Frida console or a
 * connected Frida Python host, then compare camera+0x30 across
 * construction, source clones, index getter, and post-solve setters.
 */
'use strict';

(function () {
  const originalLibrary = 'liblightcycle.so';
  const observed = new Map();
  const models = {
    LinearCamera: 0x40d540,
    FisheyeCamera: 0x40d480,
    EquirectCamera: 0x40d3c8,
    RotatedVerticalEquirectCamera: 0x40cdb8
  };
  let installed = false;
  let moduleBase = null;

  function emit(event) {
    send(Object.assign({
      checkpoint: 299,
      kind: 'real-device-camera-correction-provenance',
      timestamp_ms: Date.now(),
      thread_id: Process.getCurrentThreadId()
    }, event));
  }

  function inspectCamera(camera, origin) {
    try {
      if (camera.isNull()) return;
      const vptr = camera.readPointer();
      const values = Object.entries(models);
      const match = values.find((entry) =>
        vptr.equals(moduleBase.add(entry[1])));
      if (!match) return;
      const correction = camera.add(0x30).readPointer();
      const key = camera.toString();
      const now = correction.toString();
      const previous = observed.get(key);
      const changed = previous !== now;
      if (changed) {
        observed.set(key, now);
        emit({
          event: 'camera-correction-state',
          origin: origin,
          camera: key,
          class_name: match[0],
          vptr: vptr.toString(),
          correction_pointer: now,
          correction_present: !correction.isNull(),
          previous_correction_pointer: previous === undefined ? null : previous,
          newly_observed: previous === undefined
        });
      }
    } catch (error) {
      emit({ event: 'safe-read-failed', origin: origin, error: String(error) });
    }
  }

  function hookFunction(relativeOffset, label, callbacks) {
    Interceptor.attach(moduleBase.add(relativeOffset), callbacks);
    emit({ event: 'hook-installed', function_name: label, elf_offset: '0x' + relativeOffset.toString(16) });
  }

  function install(module) {
    if (installed) return;
    moduleBase = module.base;
    installed = true;
    emit({ event: 'library-found', library: originalLibrary, module_base: moduleBase.toString() });

    hookFunction(0x331344, 'LinearCamera constructor', {
      onEnter(args) { this.camera = args[0]; },
      onLeave() { inspectCamera(this.camera, 'linear-constructor-exit'); }
    });
    hookFunction(0x3315f8, 'LinearCamera clone +0x10', {
      onEnter(args) {
        this.source = args[0];
        inspectCamera(this.source, 'linear-clone-source-entry');
      },
      onLeave(retval) {
        inspectCamera(this.source, 'linear-clone-source-exit');
        inspectCamera(retval, 'linear-clone-destination-exit');
      }
    });
    hookFunction(0x330acc, 'FisheyeCamera clone +0x10', {
      onEnter(args) {
        this.source = args[0];
        inspectCamera(this.source, 'fisheye-clone-source-entry');
      },
      onLeave(retval) {
        inspectCamera(this.source, 'fisheye-clone-source-exit');
        inspectCamera(retval, 'fisheye-clone-destination-exit');
      }
    });
    hookFunction(0x344828, 'StandardRosette indexed camera +0x20', {
      onLeave(retval) {
        inspectCamera(retval, 'rosette-indexed-camera-return');
      }
    });
    hookFunction(0x331368, 'LinearCamera focal setter +0x58', {
      onEnter(args) { inspectCamera(args[0], 'linear-focal-setter-entry'); }
    });
    hookFunction(0x330a8c, 'Linear/Fisheye center setter +0x60', {
      onEnter(args) { inspectCamera(args[0], 'camera-center-setter-entry'); }
    });
    hookFunction(0x3317bc, 'LinearCamera width-height resize +0x70', {
      onEnter(args) { inspectCamera(args[0], 'linear-resize-entry'); }
    });

    // Projection/unprojection methods can execute per pixel. They are
    // intentionally not intercepted to avoid distorting performance.
    emit({ event: 'ready', scope: 'constructors/clones/rosette-getter/intrinsic-setters-only' });
  }

  // Original GCam loads liblightcycle.so lazily; start even before native
  // LightCycle.Init without a busy loop or unbounded timer callbacks.
  const timer = setInterval(function () {
    if (installed) {
      clearInterval(timer);
      return;
    }
    try {
      const module = Process.findModuleByName(originalLibrary);
      if (module !== null) {
        clearInterval(timer);
        install(module);
      }
    } catch (error) {
      emit({ event: 'installation-failed', error: String(error) });
      clearInterval(timer);
    }
  }, 300);
})();
