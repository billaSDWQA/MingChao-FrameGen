#!/usr/bin/env python3
"""Lightweight source-configuration invariants, NOT an Android compile/test."""
from pathlib import Path
root = Path(__file__).resolve().parents[1]
files = {str(p.relative_to(root)): p.read_text(errors="replace") for p in [
    root/'app/src/main/cpp/lsfg_jni.cpp',
    root/'app/src/main/cpp/lsfg_render_loop.cpp',
    root/'app/src/main/java/com/prismforge/mobile/NativeLsfgService.java',
    root/'app/src/main/java/com/frameflow/s25/session/NativeBridge.java',
    root/'app/build.gradle.kts',
    root/'gradle.properties',
    root/'lsfg-vk-android/framegen/v3.1p_src/context.cpp',
    root/'lsfg-vk-android/framegen/v3.1p_src/shaders/generate.cpp',
]}
blob='\n'.join(files.values())
checks = [
    'prismforgeDirectAhb=true',
    'prismforgeNativeMode=cmake',
    'pushFrameLeased(',
    'makeCapturedImageLease(',
    'g.deferredInputImageLease',
    'g.previousDirectImageLease',
    'retireCompletedDirectSources()',
    'DIRECT_AHB_BACKPRESSURE',
    'importSessionCaptureCached',
    'previous.handle()!=current.handle()',
    'prior.handle()!=current.handle()',
    'needsCopiedInputBootstrap',
    'AHARDWAREBUFFER_USAGE_GPU_SAMPLED_IMAGE',
    'SESSION_AHB_CACHE',
    'pfnImportSemaphoreFdKHR',
]
for needle in checks:
    if needle not in blob:
        raise AssertionError(f'missing invariant: {needle}')
print(f'PASS: {len(checks)} source invariants (NOT NDK build or device testing)')
# WSI admission is reserved for the complete generated+real pair before LSFG.
render = next(v for k,v in files.items() if k.endswith('lsfg_render_loop.cpp'))
assert 'bool reserveWsiPosts(size_t count, size_t& reserved)' in render
assert 'presentOutstanding + g.presentReserved + count' in render or 'g.presentOutstanding, g.presentReserved, count' in render
assert 'canReserveWsiBatch' in render
assert 'WSI_PAIR_SKIPPED' in render
assert 'reservedPosts != nullptr && *reservedPosts > 0' in render
# Transient WSI failures retain both ImageReader leases until an output fence retires.
transient=render.split('} else if (wsiAdmissionBusy || wsiTransientFailure) {',1)[1].split('} else {',1)[0]
assert 'directRealPostTransientFailure = true;' in transient
assert 'directCaptureAhbEnabled=false' not in transient
assert 'g.deferredDirectSources[lastFramegenOutputFence]' in render
# Capture callback diagnostics must be visible in Logcat, not only the in-app note buffer.
service=next(v for k,v in files.items() if k.endswith('NativeLsfgService.java'))
assert 'Log.i("MotionStrideCapture", diag);' in service
assert 'System.nanoTime()' in service
print('PASS: pair admission, transient lease retirement, and Logcat capture diagnostics')
