"""Rebuild deterministic fictional logs, only in this project's logs folder."""
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone

root = Path(__file__).resolve().parent / "logs"
root.mkdir(exist_ok=True)
start = datetime(2027, 1, 2, 6, 0, tzinfo=timezone.utc)
good = [{"timestamp": (start + timedelta(seconds=i)).isoformat(),
         "status": 200, "latency_ms": 100 + 10 * i} for i in range(20)]
bad = [dict(item) for item in good]
bad[18].update(status=503, latency_ms=900)
bad[19].update(status=500, latency_ms=1100)
for filename, events in (("healthy.jsonl", good), ("degraded.jsonl", bad)):
    (root / filename).write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")
(root / "malformed.jsonl").write_text((root / "healthy.jsonl").read_text(encoding="utf-8") + "{bad-json}\n", encoding="utf-8")
