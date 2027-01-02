# AVITECHNO NetOps-360 v1.0

A local-first network operations evidence workspace for IT support teams, network administrators, infrastructure managers and learners. One interface for **monitoring evidence, traffic summaries, speed-test results, and isolated troubleshooting practice**.

> **Reality check:** NetOps-360 is an original Python toolkit, not a bundled copy of 16 products. It does not log into any vendor, install network tools, perform broad scans or capture packets. It offers normalized JSON/CSV evidence imports across 12 sources, native iPerf3 summary import, and four lab scenarios that map to external tools. The four lab products are learning references, not live integrations.

## Quick start — zero project fee

- Python 3.10+ and a local browser; no Python packages or cloud account required for runtime.
- Extract this release, open a terminal in the folder and run:

```bash
python app.py
```

- On Windows use `start-windows.cmd` or `py -3 app.py`. On Linux/macOS use `./start.sh` or `python3 app.py`.
- Open **http://127.0.0.1:8765**. Stop with Ctrl+C.
- The server binds loopback only. It does not support remote or multi-user deployment. Never expose the local console publicly. Public hosting must use only the static demo in `showcase/netops-360.html`.
- Windows and macOS runtime tests have not yet been carried out; the verified backend tests ran on Linux/Python 3.12.

### A practical daily workflow
1. Identify the affected service and confirm permission. In Live checks, choose exactly one allowed target, set its expected TCP port and confirm authorization. The default server address 127.0.0.1 and port 8765 provides a local self-test. The resolver check verifies the system's resolution of `localhost` to loopback; it is **not a real external DNS query**.
2. For a privately addressed device you own or have permission to test, stop the app and start it with one exact address (example only, replace with your own). 
   ```bash
   python app.py --allow-target 192.168.1.10
   ```
   No ranges or public IPs. A single short TCP connection is attempted, no credentials or HTTP calls sent. A connect success is not proof the application works; verify business transactions independently.
3. Use your approved monitoring or traffic tool in its own environment. Prepare **sanitized aggregates** with short aliases, never actual credentials, users, actual network payloads, sensitive addresses or raw packet captures. Import via Evidence import.
4. Review history and status counts, filter by source or metric, and export CSV/JSON. These are observation counts, not SLA or device availability percentages.
5. Apply the appropriate practice/runbook steps, verify service recovery with owner-approved evidence, document the incident. In Practice labs, safely simulate faults and reset the baseline.

## Common evidence contract

JSON (array of 1–300 rows, or wrapper with only a `rows` array):
```json
[
  {"target":"fictional-router","metric":"CPU","value":42,"unit":"percent","status":"OK"},
  {"target":"fictional-router","metric":"interface-errors","value":7,"unit":"count","status":"WARN"}
]
```

CSV header: `target,metric,value,unit,status`; units: `ms,Mbps,packets,bytes,count,percent,bool,sessions,none`; statuses `OK,WARN,FAIL,INFO`. Numeric non-negative finite values required. Target and metric are bounded alphanumeric aliases. Unknown fields rejected. Files under 256 KB (UI chooser caps at 240 KB), no raw PCAP, no vendor token. Import status values are supplied by the operator, not automatically inferred from vendor thresholds.

Native iPerf3 JSON: select iPerf3 → Native iPerf3 JSON, choose authorized completed `iperf3` JSON summary. Parser extracts only supported `end.sum_sent/sum_received/sum.bits_per_second` into Mbps, dropping all other fields. No network throughput test is launched from this app. The fictional files in `examples/` can be used safely.

## Tool mapping

| Workflow | Tools | NetOps-360 support |
|---|---|---|
| Monitoring | Zabbix, Nagios Core, PRTG, LibreNMS | Normalized status/measurement evidence import |
| Traffic | Wireshark, tcpdump, ntopng, Arkime | Sanitized aggregate evidence import, no capture |
| Speed | iPerf3, Speedtest, Fast.com, OpenSpeedTest | Native iPerf3 JSON summary + manual normalized metrics |
| Lab | Cisco Packet Tracer, GNS3, EVE-NG, Containerlab | Scenario visualizer, guide and official links — no auto deployment |

See `web/tools.json` and [official documentation](SOURCES.md). Proprietary options are not required for the project. No vendor binaries, copyrighted OS images, product logos other than the owner's AVITECHNO logo, credentials or endorsement claims.

## Architecture and security

```text
Local browser (no external JS/CDN) → 127.0.0.1 Python HTTP service
    → validated single TCP connect / localhost system resolver
    → normalized schema + native iPerf3 parser → SQLite
    → history/filters/export and simulation runbooks
    → static, sanitized public showcase (separate HTML only)
```

Exact IPv4 allowlist at startup, no arbitrary URL fetch or proxy, one active TCP check with cooldown and timeout, safe loopback/local resolver, JSON request token and same-origin restriction, Host checks against DNS rebinding, size and row limits, HTML text rendering rather than user HTML, restricted static-file routes, CSV formula-safe aliases. The default database `data/evidence.sqlite3` is excluded in .gitignore; it may contain internal operational details, so keep private and sanitize before sharing. Export/clear apply to local records. Do not publish local data, expose the port, or use as a production security control without further review. User/device authorization remains operator responsibility.

## Verification

```bash
python -m unittest discover -s tests -v
node --check web/app.js
```

15/15 Python tests passed covering catalog, address restriction, localhost TCP positive/negative tests, local resolver, import schema, iPerf3, local persistence/export, HTTP entrypoint and token/Host/Origin controls. See `tests/test-results.txt`. Both JavaScript syntax checks and static DOM ID validation passed. Optional UI browser smoke script is in `tests/ui_smoke.py`. Its first run could not launch Chromium in the build environment because browser executable was absent; browser interaction/screenshots remain unverified. All app dependencies are stdlib. Browser QA requires separate Playwright + Chromium and does not affect runtime.

## Publish the showcase, not the live console

Copy **showcase/netops-360.html** into your website hosting path, e.g. `/netops-360.html`. The page is a self-contained responsive illustrative demo, with no external JavaScript, no live API, no real data, no form submissions. The source release can be hosted as a GitHub repository; copy only the packaged files (do not include live SQLite or personal information). Link to the GitHub repository when actually published and verify website and repository links before sharing publicly.

**Notice:** AVITECHNO brand/logo belongs to its owner. Code package provided as user's project; any public open-source licensing choice should be approved by the owner. Third-party tool names remain their owners' marks.
