"""Day 03: local JSONL operational release gate (Python 3.9+; no dependencies)."""
import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path


class InputError(ValueError):
    pass


def parse_line(line):
    event = json.loads(line)
    if not isinstance(event, dict):
        raise InputError("record must be a JSON object")
    stamp = event.get("timestamp")
    if not isinstance(stamp, str):
        raise InputError("timestamp must be an ISO-8601 string")
    timestamp = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if timestamp.utcoffset() is None:
        raise InputError("timestamp must include a timezone")
    code = event.get("status")
    latency = event.get("latency_ms")
    if type(code) is not int or not 100 <= code <= 599:
        raise InputError("status must be an integer from 100 to 599")
    if type(latency) not in (int, float) or not math.isfinite(latency) or latency < 0:
        raise InputError("latency_ms must be finite and nonnegative")
    return timestamp.astimezone(timezone.utc), code, float(latency)


def analyze(lines, max_error_pct=5.0, max_p95_ms=500.0, min_samples=20):
    rows = []
    invalid = []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            rows.append(parse_line(line))
        except (ValueError, TypeError, OverflowError) as exc:
            # Do not echo the raw log line, which might contain a secret.
            invalid.append({"line": number, "reason": str(exc)})
    report = {"generated_at_utc": datetime.now(timezone.utc).isoformat(),
              "samples": len(rows), "invalid_count": len(invalid),
              "invalid_records": invalid[:10], "gate": "BLOCK",
              "thresholds": {"block_error_pct_at_or_above": max_error_pct,
                             "max_p95_ms_inclusive": max_p95_ms,
                             "min_samples": min_samples}}
    if invalid or len(rows) < min_samples:
        report["reason"] = "Invalid records or insufficient evidence"
        return report, 2
    lats = sorted(row[2] for row in rows)
    error_count = sum(500 <= row[1] <= 599 for row in rows)
    error_pct = 100 * error_count / len(rows)
    p95 = lats[math.ceil(0.95 * len(lats)) - 1]
    report.update({"window_start_utc": min(row[0] for row in rows).isoformat(),
                   "window_end_utc": max(row[0] for row in rows).isoformat(),
                   "server_errors_5xx": error_count,
                   "error_pct": round(error_pct, 4),
                   "p95_latency_ms": p95,
                   "mean_latency_ms": round(sum(lats) / len(lats), 2)})
    # Fail on equality or worse for error rate, and strictly greater for latency.
    # Thresholds demonstrate a lab policy, not a universal production SLO.
    failures = []
    if error_pct >= max_error_pct:
        failures.append("5xx rate at or above configured threshold")
    if p95 > max_p95_ms:
        failures.append("p95 latency above configured limit")
    report["gate"] = "BLOCK" if failures else "PASS"
    report["reason"] = "; ".join(failures) if failures else "Both thresholds satisfied"
    return report, 1 if failures else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Local synthetic JSONL log")
    parser.add_argument("--max-error-pct", type=float, default=5.0)
    parser.add_argument("--max-p95-ms", type=float, default=500.0)
    parser.add_argument("--min-samples", type=int, default=20)
    args = parser.parse_args(argv)
    if not math.isfinite(args.max_error_pct) or not 0 < args.max_error_pct <= 100:
        parser.error("--max-error-pct must be >0 and <=100")
    if not math.isfinite(args.max_p95_ms) or args.max_p95_ms < 0 or args.min_samples < 1:
        parser.error("latency limit must be finite and nonnegative; min-samples >=1")
    try:
        with args.input.open(encoding="utf-8") as handle:
            result, code = analyze(handle, args.max_error_pct, args.max_p95_ms, args.min_samples)
    except (OSError, UnicodeError) as exc:
        print(json.dumps({"generated_at_utc": datetime.now(timezone.utc).isoformat(),
                          "gate": "BLOCK", "reason": type(exc).__name__}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
