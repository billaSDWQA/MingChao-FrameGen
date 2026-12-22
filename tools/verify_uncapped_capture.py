#!/usr/bin/env python3
"""Guard against reintroducing a fixed source-FPS gate in the capture callback."""
from pathlib import Path
root = Path(__file__).resolve().parents[1]
service = (root / "app/src/main/java/com/prismforge/mobile/NativeLsfgService.java").read_text(encoding="utf-8-sig")
cadence = (root / "app/src/main/java/com/prismforge/mobile/CaptureCadence.java").read_text(encoding="utf-8-sig")
assert "LOW_LATENCY_SOURCE_PERIOD_NS" not in service
assert "acceptFixedRate" not in service
assert "acceptLatestTimestamp" in service
assert "img.getTimestamp()" in service
assert "public Result acceptLatestTimestamp(long rawTimestampNs)" in cadence
assert "rawTimestampNs <= lastRawNs" in cadence
assert "return result(true, rawTimestampNs);" in cadence
assert "33_333_333L" not in service
print("PASS: no fixed FPS ceiling; newest strictly increasing source timestamps are forwarded unchanged")