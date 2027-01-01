# Day 02 — Linux, Bash, logs and networking

Independent AI-assisted learning exercise. A synthetic application binds only to loopback; no production data, cloud calls, credentials or paid resources.

## Run the exercise

Requires Python 3, Bash and curl (Linux or existing WSL). In this directory:

1. Terminal A: `python3 service.py 2>&1 | tee service.log`.
2. Terminal B: `curl -i http://127.0.0.1:8765/health`, then `curl -i http://127.0.0.1:8765/ready`. Identify the listener with `ss -lntp | grep 8765`. Run `bash probe.sh` and inspect its exit with `echo $?`.
3. Create the synthetic dependency marker with `touch dependency.ok`; rerun the probe. Remove only that marker with `rm -f dependency.ok` and run again to verify rollback.
4. Stop the lab with Ctrl+C in Terminal A and run the probe again to distinguish a refused TCP connection from an HTTP 503. If 8765 is in use, start with `--port 18765` and supply the matching local URL to the probe. Do not stop an unrelated service.

| State | HTTP | curl exit | Gate exit |
|---|---|---|---|
| Liveness | 200 | 0 | — |
| Dependency unavailable | 503 | 0 | 1 after three tries |
| Recovered | 200 | 0 | 0 |
| Rollback | 503 | 0 | 1 |
| Listener stopped | 000 | 7 (refused) | 1 |

**Learning:** Distinguish CPU/memory/disk pressure (uptime, free, df), processes (ps), listeners (ss), name resolution (getent), transport, TLS and HTTP. A successful HTTP transfer does not imply readiness. Keep retries bounded, inspect time-aligned logs, choose reversible mitigations, and confirm a representative business transaction before closing a real incident. Do not bypass certificate validation.

**Artifacts:** [Service](service.py), [bounded probe](probe.sh), [verified local test evidence](evidence.txt). The six checks were independently re-run locally; Windows native PowerShell was not tested. The exercise does not establish learner completion or production AWS deployment.

References: [curl manual](https://curl.se/docs/manpage.html), [EC2 troubleshooting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html).
