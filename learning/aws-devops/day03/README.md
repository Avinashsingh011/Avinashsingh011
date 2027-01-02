# Day 03 — Python operational release gates

Independent AI-assisted AVITECHNO learning lab, using deterministic fictional service events. The script validates JSONL timestamps, status codes and latencies; normalizes to UTC; computes HTTP 5xx percentage and nearest-rank p95 duration; and returns a CI-friendly gate exit code.

## Run locally
Python 3.9+, standard library only. From this directory:
```sh
python generate_logs.py
python -m unittest -v
python ops_gate.py logs/healthy.jsonl
python ops_gate.py logs/degraded.jsonl
python ops_gate.py logs/malformed.jsonl
```
Inspect `$LASTEXITCODE` in PowerShell or `$?` in Bash immediately after each command.

## Freshly verified on 2 January 2027
| Synthetic case | Valid samples | 5xx rate | p95 | Decision / exit |
|---|---:|---:|---:|---|
| Healthy | 20 | 0% | 280 ms | PASS / 0 |
| Degraded | 20 | 10% | 900 ms | BLOCK / 1 |
| Malformed | 20 (plus 1 invalid) | withheld | withheld | BLOCK / 2 |

Independent local execution passed all eight unit tests; learner also supplied Windows PowerShell output confirming 8/8 unit tests passed. No claim is made that the learner completed the remaining exercises or ran a production service.

## Design
The illustrative threshold blocks 5xx rate at or above 5%, or p95 over 500 ms, with at least 20 valid samples. Invalid or insufficient evidence fails closed. These are lab thresholds, not production SLOs. In a real CI/CD process use fresh, representative, approved telemetry windows, protections, and rollback criteria; never edit historical logs to force a pass.

- [Gate source](ops_gate.py)
- [Deterministic fixture generator](generate_logs.py)
- [Eight tests](test_ops_gate.py)

No cloud API calls, credentials, employer data, paid resources or AWS deployment. Further practice: use Git to version the gate and design how it would run in a controlled pipeline. AI-assisted original practice materials.
