# Uncapped low-latency capture (1.9.29)

## Change

The capture callback continues to use `ImageReader.acquireLatestImage()`. The old second-stage `CaptureCadence.acceptFixedRate(..., 33_333_333 ns)` gate has been removed. It could reject a valid frame whenever the producer timestamp arrived sooner than roughly 30 ms, even when the selected app was producing 45/60 FPS content.

The replacement `acceptLatestTimestamp()`:

- forwards every strictly newer producer timestamp, without an FPS ceiling or minimum frame interval;
- passes the original timestamp unchanged to the native frame history (no fabricated cadence timestamps);
- rejects only non-positive or non-increasing timestamps, which cannot safely advance the native history;
- updates low-cost interval/FPS/jitter telemetry using timestamps only;
- does not CPU-map Image planes or read back AHardwareBuffer pixels.

`acquireLatestImage()` remains the stale-buffer collapse point. The native input queue remains bounded and freshness-first (depth 1); it replaces/drops stale pending input rather than accumulating latency. Vulkan command-ring and WSI nonblocking behavior from the previous audit are retained.

## Reference-project review

- **ZeroFG-Android**: its latest-image acquisition and separation of capture/presentation work are relevant. The project already has these foundations; the uncapped timestamp path removes our extra rate gate rather than importing its full capture implementation.
- **Bloodframe**: AHardwareBuffer transport and explicit producer/output synchronization are relevant. MotionStride already has leased AHB input and sync-file/fence handling; preserve those lifetime rules and avoid replacing them with CPU copies or blocking waits.
- **raw_cast**: its Shizuku/hidden ScreenCapture and SurfaceControl approach is useful for understanding system capture APIs, but it still captures the system-composited output rather than the game's private Vulkan swapchain. It is not a justified low-latency replacement for the current app-only MediaProjection path on this non-root A55. No raw_cast code is copied.

Third-party source trees remain isolated under `third_party/`; no source code or model assets were copied into the Android app in this change. Existing license boundaries remain intact.

## Validation and limits

A standalone Java harness verifies 600/600 timestamp-preserving admissions at 30, 45, 60, 90 and 120 FPS, plus duplicate-timestamp rejection. This proves the admission algorithm does not impose an FPS ceiling; it does not prove that MediaProjection or the A55 can physically deliver those rates.

The next on-device log should compare `INPUT_CADENCE` estimated FPS against native accepted/dropped frames and generated/presented counts. If capture FPS rises but visible frame quality does not, the remaining bottleneck is downstream (AHB lease/fence, frame-generation execution, or output WSI), not the removed cadence gate.