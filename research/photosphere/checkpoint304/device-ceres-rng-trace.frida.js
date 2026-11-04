/*
 * Checkpoint304 — optional READ-ONLY GCam ARM64 Ceres/RNG capture trace.
 *
 * Use with the exact original GCam 8.8.225 / liblightcycle.so SHA pinned
 * in README. NOT executed on a physical phone yet.
 * Records only selected numeric Ceres options, branch entry origins,
 * seed argument words, statuses, thread IDs and event order.
 * Does NOT capture images, location, JPEGs or native buffers; does not
 * call srand/rand or modify Google Camera logic.
 *
 *   frida -U -f com.google.android.GoogleCamera -l device-ceres-rng-trace.frida.js
 *
 * Instrumentation can perturb timing. Neither successful hooks nor an
 * observed seed establish process-global Bionic rand() parity.
 */
'use strict';
(function () {
  const name = 'liblightcycle.so';
  let installed = false;
  let base = null;
  let size = 0;
  let events = 0;
  const maxEvents = 250;

  function emit(fields) {
    if (++events > maxEvents) return;
    send(Object.assign({
      checkpoint: 304,
      source: 'original-gcam-ceres-rng-entries',
      timestamp_ms: Date.now(),
      tid: Process.getCurrentThreadId()
    }, fields));
  }

  function offsetOf(address) {
    try {
      if (base === null || address.isNull() ||
          address.compare(base) < 0 ||
          address.compare(base.add(size)) >= 0) return null;
      return '0x' + address.sub(base).toString(16);
    } catch (_) {
      return null;
    }
  }

  function hook(offset, title, handlers) {
    try {
      Interceptor.attach(base.add(offset), handlers);
      emit({event: 'hook-installed', name: title, offset: '0x' + offset.toString(16)});
    } catch (error) {
      emit({event: 'hook-error', name: title, error: String(error)});
    }
  }

  function install(mod) {
    if (installed) return;
    installed = true;
    base = mod.base;
    size = mod.size;
    emit({event: 'module-loaded', module: name});

    hook(0x1ad7f4, 'TrustRegionPreprocessor', {
      onEnter(args) {
        this.output = args[3];
        this.caller = offsetOf(this.returnAddress);
        emit({
          event: 'ceres-trust-region-enter',
          output_null: this.output.isNull(),
          caller_offset: this.caller
        });
      },
      onLeave(retval) {
        let typeWord = null;
        let secondaryType = null;
        try {
          if (!this.output.isNull()) {
            typeWord = this.output.add(0xe8).readS32();
            secondaryType = this.output.add(0xec).readS32();
          }
        } catch (error) {
          emit({event: 'ceres-type-read-error', reason: String(error)});
        }
        emit({
          event: 'ceres-trust-region-return',
          status: retval.toInt32(),
          effective_solver_type: typeWord,
          secondary_solver_type: secondaryType,
          schur_range_3_to_5: typeWord === null ? null : (typeWord >= 3 && typeWord <= 5),
          caller_offset: this.caller
        });
      }
    });
    hook(0x1af5c0, 'conditional preprocessor non-Schur helper', {
      onEnter() {
        emit({
          event: 'ceres-conditional-numeric-setup',
          caller_offset: offsetOf(this.returnAddress)
        });
      }
    });
    hook(0x2d4de4, 'mode2 numeric wrapper', {
      onEnter(args) {
        emit({
          event: 'ceres-mode2-wrapper',
          config_null: args[4].isNull(),
          caller_offset: offsetOf(this.returnAddress)
        });
      }
    });
    hook(0x2d70a4, 'original srand argument entry', {
      onEnter() {
        const value = this.context.x0;
        emit({
          event: 'original-srand-argument',
          x0_full_width: value.toString(),
          full_width_minus_one: value.equals(ptr('0xffffffffffffffff')),
          caller_offset: offsetOf(this.returnAddress)
        });
      }
    });
    hook(0x30f860, 'original RANSAC', {
      onEnter() {
        this.caller = offsetOf(this.returnAddress);
        emit({event: 'ransac-enter', caller_offset: this.caller});
      },
      onLeave(retval) {
        emit({
          event: 'ransac-return',
          return_w0: retval.toInt32(),
          caller_offset: this.caller
        });
      }
    });
    emit({
      event: 'trace-ready',
      no_libc_rng_hook: true,
      no_image_or_location_payload: true,
      no_original_device_capture_yet: true
    });
  }

  let attempts = 0;
  const timer = setInterval(() => {
    attempts++;
    if (installed || attempts > 400) {
      clearInterval(timer);
      if (!installed) emit({event: 'module-not-loaded', attempts: attempts});
      return;
    }
    try {
      const mod = Process.findModuleByName(name);
      if (mod !== null) {
        clearInterval(timer);
        install(mod);
      }
    } catch (e) {
      clearInterval(timer);
      emit({event: 'trace-install-error', reason: String(e)});
    }
  }, 300);
})();
