# ITAM Readiness Gate — Returned ≠ Ready

**AVITECHNO learning lab | 31 December 2026**

An original, AI-assisted Python demonstration of an IT asset deployment-readiness decision gate. A laptop recorded as returned is not automatically safe or ready to issue.

## Run locally

```sh
python lab.py
```

Python 3.8+; standard library only. No live device access, cloud services, accounts, or cost. The script writes the synthetic CSV and JSON evidence alongside itself.

## What the gate checks

Secure wipe evidence, OS provisioning, battery health, charger/accessories, endpoint protection, patching, validation and human sign-off. A missing or non-yes check yields HOLD, as does missing evidence. Duplicate asset identifiers are rejected.

## Verified local evidence

| Scenario | READY | HOLD |
| --- | ---: | ---: |
| Initial synthetic inventory | 1 | 3 |
| After simulated check completion for LAB-102 | 2 | 2 |

All six assertions passed in a fresh local run on 31 December 2026, including duplicate identifier rejection and blank-evidence handling. See [test evidence](lab_evidence.json) and [synthetic inventory](synthetic_assets.csv).

[Full tutorial](https://youtu.be/_ybP6GY3Ngo) · [Short demonstration](https://youtube.com/shorts/76rtLpRHsFg)

This independent lab is an illustrative decision gate, not a real compliance engine. It performs no secure wipe, patching or physical asset remediation. Real deployments require authorised evidence, retention checks, organisational security policy and human sign-off. No learner completion or production implementation is claimed. Do not publish actual asset registers or employee details.
