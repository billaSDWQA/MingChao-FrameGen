#pragma once
#include <cstddef>
#include <cstdint>
#include <algorithm>

namespace lsfg_android {
inline bool shouldSoftwarePaceOutput(int capHz, int64_t vsyncPeriodNs,
                                      bool fifoSwapchainActive) {
    if (capHz <= 0) return false;
    if (!fifoSwapchainActive || vsyncPeriodNs <= 0) return true;
    return static_cast<int64_t>(capHz) * vsyncPeriodNs < 995'000'000LL;
}

// One 2x input pair produces two independently presented images:
// one interpolated frame and the current real frame. The WSI queue must
// admit the whole pair, otherwise the second image is rejected while the
// presentation thread is pacing the first one. Reserve one swapchain image
// for compositor/recovery and clamp configured depth to [1, 2].
inline std::size_t wsiAdmissionLimit(std::size_t imageCount, int requestedDepth,
                                     std::size_t framesPerInputPair = 1) {
    if (imageCount <= 1) return 1;
    const std::size_t safeLimit = imageCount - 1;
    const std::size_t configuredDepth = static_cast<std::size_t>(
        requestedDepth < 1 ? 1 : (requestedDepth > 2 ? 2 : requestedDepth));
    // Capture backlog and WSI in-flight capacity are different controls.
    // Even with capture queue=1, 2x output must admit the interpolated frame
    // and its following real frame as one presentation pair.
    const std::size_t pairDepth = std::max<std::size_t>(1, framesPerInputPair);
    return std::min(safeLimit, std::max(configuredDepth, pairDepth));
}
} // namespace lsfg_android
