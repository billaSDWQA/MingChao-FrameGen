# MotionStride low-latency pipeline repair — 2026-12-22

## Scope

This change repairs the MotionStride path from MediaProjection/ImageReader capture through native frame admission, frame generation, and Vulkan WSI presentation. It does not modify Wuthering Waves or claim access to the game's private swapchain.

## Changes

1. **Atomic WSI output-pair admission**
   - Reserve capacity for the interpolated output and following real frame before dispatching LSFG.
   - Account for both submitted presentations and outstanding reservations.
   - If the whole pair cannot fit within the swapchain's safe in-flight limit, drop that source pair before expensive framegen work; do not generate a frame that cannot be presented.
   - Consume reservation tokens only after the Vulkan blit submission succeeds; release unused tokens on every exit path.

2. **Separate WSI backpressure from Direct-AHB failure**
   - WSI acquire timeout, out-of-date swapchain, command-ring unavailability, or missing admission is classified as transient presentation failure.
   - These conditions no longer automatically disable Direct AHB.
   - Rebuild an out-of-date swapchain at the next frame boundary, before reserving a new pair.

3. **Direct-AHB image lifetime**
   - On transient failure of the real-frame post, retain current and previous ImageReader leases.
   - Retire them against the last generated-output fence where available.
   - If no host fence exists, synchronously wait for framegen before releasing the previous lease.
   - Preserve the existing hard-failure fallback for genuine source/import/submit failures.

4. **Remove duplicate WSI pacing**
   - When the dedicated present thread is active, it owns output cadence.
   - The framegen worker no longer sleeps to apply the same cap a second time.
   - CPU fallback and non-dedicated presentation retain software pacing where required.

5. **Measure the actual capture path**
   - Emit CAPTURE_PATH_DIAG to Logcat under tag MotionStrideCapture as well as the in-app log.
   - Use System.nanoTime() for callback/acquire/handoff measurements.
   - Emit native CAPTURE_WORKER_DIAG for source-to-worker age and native queue wait.
   - Report captureToRealSubmit separately from the average of all output submits.

## Validation

- :app:assembleDebug — successful, including CMake arm64-v8a.
- verify_capture_admission.py — passed.
- verify_uncapped_capture.py — passed.
- verify_direct_ahb_source.py — passed.
- output_pacing_policy_test.cpp — cross-compiled for Android arm64 and executed on the connected A55; exit code 0.
- git diff --check — passed.

## Not yet proven

The APK has not yet been installed and exercised in a live Wuthering Waves session. Therefore no FPS or latency improvement is claimed yet. The new capture logs are intended to quantify producer-to-callback, acquire, JNI handoff, native queue, and real-frame submit latency in that session.

A texture that appears late in the game's own rendered image may be game asset streaming; this patch cannot establish or fix that without game-side evidence.
