---
name: cex-withdrawal-checker
description: Check a centralized-exchange withdrawal before sending — fee as a share of the amount, cheaper supported network, network match, memo/tag requirement, minimum and remaining daily limit, address verification and test transfer, ETA vs deadline, and suspension status — with a WITHDRAW NOW, ADJUST FIRST, or DO NOT WITHDRAW verdict. No network, no API key.
summary: Score a CEX withdrawal snapshot 0 to 100 and say plainly whether to withdraw now, adjust first, or not withdraw.
version: 1.0.0
tags: [cex, withdrawal, exchange, fee, network, memo, crypto, safety]
keywords: [withdraw from exchange, withdrawal fee too high, wrong network withdrawal, memo tag required, minimum withdrawal]
use_cases:
  - Decide whether a CEX withdrawal is worth its fee
  - Catch a network mismatch or missing memo/tag before sending
  - Compare a cheaper withdrawal network safely
  - Check ETA against a deadline and remaining daily limit
docs_url: https://github.com/mrsaepudin40/cex-withdrawal-checker
---

# CEX Withdrawal Checker

Check an exchange withdrawal before it becomes irreversible:
fee drag, cheaper supported network, network match, memo/tag,
minimum and daily limit, address verification, test transfer,
ETA vs deadline, and suspension status — scored 0 to 100,
verdict **WITHDRAW NOW**, **ADJUST FIRST**, or
**DO NOT WITHDRAW**.

Use when the user asks whether to withdraw from an exchange,
why a fee looks high, or which network to pick. Do NOT use it
for a cross-chain bridge quote (bridge-route-checker), a DEX
swap (swap-quote-checker), or whether claiming a reward beats
gas (claim-cost-checker). This answers one question: is *this
withdrawal, as configured*, safe and worth sending?

## What this skill does NOT do

It never withdraws, transfers, or confirms anything. Every
state-changing action needs the user's explicit instruction
for that exact asset, amount, network, and destination. It
never fetches fees or limits itself; the agent reads them live
from the exchange page and the checker only scores the
snapshot.

## Requirements

Python 3, terminal, read/write access. No network, no API
key, nothing to install. `scripts/check.py` is standard
library only.

## Workflow

### 1. Gather the withdrawal snapshot
Build one JSON object per `reference/withdrawal-rules.md`:
`asset`, `amount_usd`, `withdrawal_fee_usd`,
`min_withdrawal_usd`, `daily_limit_remaining_usd`,
`network_match`, `address_verified`, `memo_required`,
`memo_provided`, `withdrawals_suspended`,
`estimated_minutes`, `urgency_minutes`, and optionally
`exchange_name`, `destination_type`, `cheaper_network_name`,
`cheaper_network_fee_usd`, `test_transfer_done`,
`price_volatility_24h_pct`.

Missing optional facts score no deduction and are listed
under `unknown_facts`. Refuse non-JSON or snapshots missing
required fields. Never invent a fee, limit, or network —
read them from the live withdrawal page and label the
source/time. Offer `examples/sample-withdraw-now.json` as an
invented test first when there is no real snapshot.

### 2. Run the checker
```bash
python3 scripts/check.py --input snapshot.json --output report.json
```
It reads only the input file, makes no network calls.
On error, report it exactly; do not hand-write a report.

### 3. Present and get the go-ahead
Show the score, verdict, fee % and net received, every hard
blocker first, then deductions. A cheaper network is only an
option if the destination supports that exact network —
say so explicitly. Never send the withdrawal without the
user's explicit go-ahead for the exact configuration checked.
