# CEX Withdrawal Checker

[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Python 3](https://img.shields.io/badge/python-3-blue)](scripts/check.py)
[![API key: not required](https://img.shields.io/badge/API%20key-not%20required-brightgreen)](reference/withdrawal-rules.md)

Check a centralized-exchange withdrawal before sending — fee as a share of the amount, cheaper supported network, network match, memo/tag requirement, minimum and remaining daily limit, address verification and test transfer, ETA vs deadline, and suspension status — scored 0 to 100, with a **WITHDRAW NOW**, **ADJUST FIRST**, or **DO NOT WITHDRAW** verdict.

No network calls. No API key. Python 3 standard library only.

## Quick start

```bash
python3 scripts/check.py --input snapshot.json --output report.json
```

Example output:

```
XRP: 35/100 — DO NOT WITHDRAW
Amount $50.00, fee $2.00 (4.00%), net $48.00, ETA 90 min vs deadline 60 min
HARD BLOCKER: Selected withdrawal network does not match the destination network — funds sent on the wrong network may be unrecoverable.
```

## How it works

1. Gather withdrawal facts (asset, amount, fee, minimum, remaining daily limit, network match, address verified, memo required/provided, suspension status, ETA, deadline, and optionally a cheaper network, test-transfer status, volatility) into one JSON snapshot — see `reference/withdrawal-rules.md`.
2. Run `scripts/check.py`; it computes fee % of amount, net received, and limit usage, scores the withdrawal, and writes a JSON report.
3. Read the verdict before sending: **WITHDRAW NOW** (80–100), **ADJUST FIRST** (50–79), or **DO NOT WITHDRAW** (0–49, or any hard blocker).

Hard blockers — any one ends the check at DO NOT WITHDRAW:
- Withdrawals suspended for the asset/network
- Network mismatch with the destination
- Memo/tag required but not provided
- Amount below minimum, or above remaining daily limit
- Fee greater than or equal to the amount

## Examples

- `examples/sample-withdraw-now.json` — invented USDT, 0.2% fee, verified address → **100/100 WITHDRAW NOW**
- `examples/sample-adjust-first.json` — invented ETH, 3% fee with a cheaper network → **57/100 ADJUST FIRST**
- `examples/sample-do-not-withdraw.json` — invented XRP, wrong network, missing memo → **35/100 DO NOT WITHDRAW**

Each has its verified `sample-report-*.json` output.

## License

MIT — see [LICENSE](LICENSE).
