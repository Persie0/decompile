/*
 * Checkpoint303 — optional READ-ONLY original GCam 8.8.225 ARM64 RNG trace.
 *
 * Use only with the original SHA-pinned APK / liblightcycle.so described in
 * README.md. This file has not been executed on a physical device.
 * It observes native call reachability and argument registers. It never
 * calls srand(), rand(), reads image data, or modifies the RNG stream.
 *
 *   frida -U -f com.google.android.GoogleCamera -l device-rng-entry-trace.frida.js
 *
 * Hook overhead can alter thread scheduling. Do NOT claim a reproducible
 * Bionic RNG stream merely because these entry hooks fire.
 */
'use strict';

(function () {
  const moduleName = 'liblightcycle.so';
  let installed = false;
  let moduleBase = null;
  let moduleSize = 0;
  let emitted = 0;
  const maxEvents = 300;

  function emit(fields) {
    if (emitted >= maxEvents) return;
    emitted += 1;
    send(Object.assign({
      checkpoint: 303,
      source: 'original-gcam-native-read-only',
      thread_id: Process.getCurrentThreadId(),
      timestamp_ms: Date.now()
    }, fields));
  }

  function offsetOf(value) {
    if (moduleBase === null || value === null) return null;
    try {
      if (value.compare(moduleBase) < 0 ||
          value.compare(moduleBase.add(moduleSize)) >= 0) return null;
      return '0x' + value.sub(moduleBase).toString(16).replace(/^0x/, '');
    } catch (error) {
      return null;
    }
  }

  function hook(offset, label, handlers) {
    try {
      Interceptor.attach(moduleBase.add(offset), handlers);
      emit({ event: 'hook-attached', function_name: label, offset: '0x' + offset.toString(16) });
    } catch (error) {
      emit({ event: 'hook-failed', function_name: label, error: String(error) });
    }
  }

  function install(module) {
    if (installed) return;
    installed = true;
    moduleBase = module.base;
    moduleSize = module.size;
    emit({ event: 'library-attached', module: moduleName, base: moduleBase.toString() });

    hook(0x2d4de4, 'mode2 wrapper', {
      onEnter(args) {
        emit({
          event: 'mode2-wrapper-entry',
          config_null: args[4].isNull(),
          caller_offset: offsetOf(this.returnAddress)
        });
      }
    });
    hook(0x2d3d98, 'generic numeric constructor', {
      onEnter(args) {
        emit({
          event: 'numeric-constructor-entry',
          mode: args[0].toInt32(),
          config_null: args[1].isNull(),
          caller_offset: offsetOf(this.returnAddress)
        });
      }
    });
    hook(0x2d70a4, 'native seed entry before srand', {
      onEnter() {
        const input = this.context.x0;
        emit({
          event: 'srand-argument-entry',
          input_x0: input.toString(),
          sentinel_minus_one: input.equals(ptr('0xffffffffffffffff')),
          caller_offset: offsetOf(this.returnAddress)
        });
      }
    });
    hook(0x30f860, 'original native RANSAC entry', {
      onEnter() {
        this.callOrigin = offsetOf(this.returnAddress);
        emit({
          event: 'ransac-entry',
          caller_offset: this.callOrigin
        });
      },
      onLeave(retval) {
        emit({
          event: 'ransac-return',
          caller_offset: this.callOrigin,
          return_w0: retval.toInt32()
        });
      }
    });

    emit({
      event: 'ready',
      observation_scope: 'mode2-constructor/seed-entry/native-ransac',
      does_not_hook: 'libc rand/srand calls; no image or location payloads'
    });
  }

  // The original library is lazily loaded. The bounded timer stops
  // on successful attachment or failure; no JS instrumentation of frames.
  let attempts = 0;
  const timer = setInterval(function () {
    attempts += 1;
    if (installed || attempts > 400) {
      clearInterval(timer);
      if (!installed) emit({ event: 'module-not-loaded', attempts: attempts });
      return;
    }
    try {
      const module = Process.findModuleByName(moduleName);
      if (module !== null) {
        clearInterval(timer);
        install(module);
      }
    } catch (error) {
      clearInterval(timer);
      emit({ event: 'instrumentation-setup-failed', error: String(error) });
    }
  }, 300);
})();
