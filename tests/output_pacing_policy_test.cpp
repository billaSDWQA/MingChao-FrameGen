#include "../app/src/main/cpp/output_pacing_policy.hpp"
#include <cassert>
int main() {
    using lsfg_android::shouldSoftwarePaceOutput;
    using lsfg_android::wsiAdmissionLimit;
    assert(!shouldSoftwarePaceOutput(120, 8'333'333, true));
    assert(!shouldSoftwarePaceOutput(60, 16'666'666, true));
    assert( shouldSoftwarePaceOutput(90, 8'333'333, true));
    assert(!shouldSoftwarePaceOutput(60, 8'333'333, true, true));
    assert( shouldSoftwarePaceOutput(60, 8'333'333, true, false));
    assert( shouldSoftwarePaceOutput(120, 8'333'333, false));
    assert( shouldSoftwarePaceOutput(120, 0, true));
    assert(!shouldSoftwarePaceOutput(0, 8'333'333, true));
    assert(!shouldSoftwarePaceOutput(144, 8'333'333, true));
    assert(wsiAdmissionLimit(5, 1) == 1);
    assert(wsiAdmissionLimit(5, 1, 2) == 2);
    assert(wsiAdmissionLimit(3, 1, 2) == 2);
    assert(wsiAdmissionLimit(2, 1, 2) == 1);
    assert(wsiAdmissionLimit(5, 2) == 2);
    assert(wsiAdmissionLimit(3, 2) == 2);
    assert(wsiAdmissionLimit(2, 2) == 1);
    assert(wsiAdmissionLimit(1, 2) == 1);
    using lsfg_android::canReserveWsiBatch;
    assert(canReserveWsiBatch(3, 1, 0, 0, 2));
    assert(!canReserveWsiBatch(3, 1, 1, 0, 2));
    assert(!canReserveWsiBatch(3, 1, 0, 1, 2));
    assert(canReserveWsiBatch(5, 1, 0, 0, 2));
    assert(!canReserveWsiBatch(2, 1, 0, 0, 2));
    assert(canReserveWsiBatch(3, 2, 1, 0, 1));
    assert(!canReserveWsiBatch(3, 2, 1, 1, 1));
    return 0;
}