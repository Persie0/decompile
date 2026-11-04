/*
 * Checkpoint307: optional **read-only** process-wide libc rand/srand recorder.
 *
 * Intended usage with ORIGINAL Google Camera 8.8.225 on a user-controlled
 * instrumented Android device (not run by this research/CI):
 *
 *   frida -U -f com.google.android.GoogleCamera \
 *     -l device-process-libc-rng.frida.js
 *
 * Unlike checkpoint306's module-local probes, this subscribes to exported
 * Android libc rand() and srand() to capture competing consumers from
 * OTHER libraries/threads as well. Records only RNG integers, function
 * return offsets, invocation/thread sequence and a few native path events.
 * NO location, imagery, strings from app buffers, camera bytes, or network.
 * Does not invoke, block or replace rand/srand; hooks perturb timing and
 * Frida's JavaScript ordering across OS threads is not a guaranteed global
 * happens-before relation. Inlined, alternate or symbol-bypassed calls
 * may remain invisible. Exports and hooks must exist on target Android.
 *
 * Max 4000 event messages, plus a one-shot overflow marker. A capped trace
 * is partial; do not infer completed capture, draw totals or absence of a
 * seed from it. Verify original liblightcycle.so SHA independently.
 */
'use strict';
(function () {
  const TARGET = 'liblightcycle.so';
  const LIBC = 'libc.so';
  const CAP = 4000;
  let source = null;
  let libcReady = false;
  let sourceReady = false;
  let ordinal = 0;
  let dropped = false;
  const counts = Object.create(null);

  function trace(fields) {
    const kind = fields.kind || 'other';
    counts[kind] = (counts[kind] || 0) + 1;
    ordinal++;
    if (ordinal > CAP) {
      if (!dropped) {
        dropped = true;
        send({
          checkpoint: 307,
          kind: 'trace-cap-exceeded',
          last_seq: ordinal,
          event_limit: CAP,
          warning: 'truncated trace; further events not emitted'
        });
      }
      return;
    }
    send(Object.assign({
      checkpoint: 307,
      sequence: ordinal,
      timestamp_ms: Date.now(),
      thread_id: Process.getCurrentThreadId(),
      kind_count: counts[kind]
    }, fields));
  }

  function rel(address) {
    try {
      if (source === null || !address ||
          address.compare(source.base) < 0 ||
          address.compare(source.base.add(source.size)) >= 0) return null;
      return '0x' + address.sub(source.base).toString(16);
    } catch (_) {
      return null;
    }
  }

  function category(offset) {
    if (offset === '0x313950') return 'line-candidate-draw';
    if (offset === '0x30fd64') return 'ransac-first-draw';
    if (offset === '0x30fd70') return 'ransac-second-draw';
    if (offset === '0x2d80e4' || offset === '0x2d80ec')
      return 'numeric-rand-consumer';
    return offset === null ? 'other-library-or-unknown' : 'other-lightcycle';
  }

  function installLibc(mod) {
    if (libcReady) return;
    const rand = mod.getExportByName('rand');
    const srand = mod.getExportByName('srand');
    Interceptor.attach(rand, {
      onEnter() {
        this.returnFrom = this.returnAddress;
      },
      onLeave(retval) {
        const caller = rel(this.returnFrom);
        trace({
          kind: 'libc-rand-return',
          original_caller_offset: caller,
          consumer: category(caller),
          rand_w0: retval.toUInt32()
        });
      }
    });
    Interceptor.attach(srand, {
      onEnter(args) {
        trace({
          kind: 'libc-srand-call',
          original_caller_offset: rel(this.returnAddress),
          srand_seed_w0: args[0].toUInt32()
        });
      }
    });
    libcReady = true;
    trace({
      kind: 'libc-interceptors-ready',
      process_global: true,
      library: LIBC,
      target_lib_ready: sourceReady
    });
  }

  function installSource(mod) {
    if (sourceReady) return;
    source = mod;
    sourceReady = true;
    function attach(offset, name, handler) {
      try {
        Interceptor.attach(source.base.add(offset), { onEnter: handler });
        trace({kind:'source-hook-ready', source_name:name, address: '0x' + offset.toString(16)});
      } catch (error) {
        trace({kind:'source-hook-error', source_name:name, error:String(error)});
      }
    }
    attach(0x303cf8, 'LineAlignerImpl', function () {
      trace({kind:'line-aligner-enter'});
    });
    attach(0x304254, 'LineAligner candidate callsite', function () {
      trace({kind:'line-candidate-call'});
    });
    attach(0x304f48, 'LineAligner RANSAC callsite', function () {
      trace({kind:'line-ransac-call'});
    });
    attach(0x30f860, 'original RANSAC entry', function () {
      trace({kind:'native-ransac-enter', original_caller_offset: rel(this.returnAddress)});
    });
    attach(0x31394c, 'line candidate rand import call', function () {
      trace({kind:'line-candidate-rand-enter', candidate_count:this.context.x27.toUInt32()});
    });
    attach(0x2d70a4, 'seed argument adaptor', function () {
      trace({
        kind:'native-seed-wrapper-enter',
        full_width_minus_one:this.context.x0.equals(ptr('0xffffffffffffffff')),
        seed_input_full_width:this.context.x0.toString()
      });
    });
    trace({kind:'original-source-hooks-ready', original_sha_verified_by_hook:false});
  }

  let tries = 0;
  const timer = setInterval(function () {
    tries++;
    try {
      if (!libcReady) {
        const lib = Process.findModuleByName(LIBC);
        if (lib) installLibc(lib);
      }
      if (!sourceReady) {
        const orig = Process.findModuleByName(TARGET);
        if (orig) installSource(orig);
      }
      if ((libcReady && sourceReady) || tries >= 400) {
        clearInterval(timer);
        trace({
          kind:'probe-status',
          libc_ready:libcReady,
          source_ready:sourceReady,
          partial_start_possible: true,
          cross_thread_event_total_order_proven:false,
          full_capture_recorded:false
        });
      }
    } catch (err) {
      clearInterval(timer);
      trace({kind:'probe-install-failed', error:String(err)});
    }
  }, 100);
})();
