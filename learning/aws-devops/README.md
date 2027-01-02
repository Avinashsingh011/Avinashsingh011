# AVITECHNO AWS DevOps Learning Lab

Independent AI-assisted technical learning project; synthetic data only, not a production or deployed AWS environment. This journal documents practical exercises and validated instructor test results; it does not claim learner completion or employer/client work.

## Day 01 — Service readiness & release gate

A local Python API simulates a dependency outage. Liveness stays HTTP 200 while readiness and business-transaction checks return HTTP 503. A bounded release gate fails closed, then passes once the dependency is restored. This illustrates why an ECS task running state alone cannot establish business service readiness.

**Run locally:** Python 3.10+, no packages, credentials, cloud calls, or costs. Windows: `cd day01` and run `Start-Lab.cmd`. Linux/WSL: `cd day01 && bash run_lab.sh`.

- [Source](day01/app.py), [gate](day01/gate.py), [repeatable integration exercise](day01/run_lab.py), [unit tests](day01/tests/test_app.py).
- [Verified instructor unit test report](day01/evidence/unit-test-report.txt) — 6/6 passed.
- [Integration evidence](day01/evidence/integration-report.txt) — exit 1 blocks unhealthy release; exit 0 allows recovered transaction.
- [CodeBuild buildspec example](day01/buildspec.yml) — example only; no remote build was run. Cloud resources can incur charges.

## Day 02 — Linux, Bash, logs and networking

Practice Linux troubleshooting using a loopback service and bounded Bash/curl probes. Distinguish HTTP 503 with successful transport from TCP connection refusal (HTTP 000/curl exit 7). Restore and roll back a synthetic dependency while recording UTC evidence.

- [Run the lab](day02/README.md), [Python service](day02/service.py), [Bash probe](day02/probe.sh).
- [Independent local re-test evidence](day02/evidence.txt): syntax, health, failed gate, recovery, rollback and stopped listener checks passed. No cloud calls or learner completion claim.

## Day 03 — Python structured logs and operational release gates

Validate JSONL data, normalize UTC timestamps and evaluate a deterministic release gate with HTTP 5xx rate, nearest-rank p95 and a minimum sample count. In the reproducible synthetic run, healthy passed (0% 5xx / 280 ms p95); degraded blocked (10% / 900 ms); malformed input failed closed. Instructor re-test and learner-provided Windows unit-test output both show 8/8 passing tests. Other exercises remain practice tasks.

- [Lab instructions and evidence](day03/README.md), [Python gate](day03/ops_gate.py), [fixture generator](day03/generate_logs.py), [unit tests](day03/test_ops_gate.py).
- No AWS account, paid resources, production logs or live deployment.

## Learning roadmap
Linux/Bash/Python, Git and CI/CD, IAM/VPC, ECS/Fargate, RDS/Aurora, S3/Lambda, CloudFormation/CDK, Ansible, CloudWatch/Datadog, security, incident response, controlled changes and rollback. Add a new verified exercise when ready; never present simulation as production.

**Reference:** [Amazon ECS deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html), [AWS CodeBuild](https://docs.aws.amazon.com/codebuild/latest/userguide/create-project.html). No private data or secrets.
