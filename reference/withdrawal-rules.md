# CEX Withdrawal Rules

No API key is required. The agent gathers facts live from the
exchange withdrawal page and the destination wallet/exchange,
builds one JSON snapshot, and `scripts/check.py` only scores it.
Never invent a fee, limit, network, memo requirement, or
suspension status.

## Required fields

| Field | Meaning |
|---|---|
| `asset` | Symbol being withdrawn, e.g. `USDT` |
| `amount_usd` | Withdrawal amount valued in USD |
| `withdrawal_fee_usd` | Exchange withdrawal fee in USD |
| `min_withdrawal_usd` | Minimum withdrawal in USD |
| `daily_limit_remaining_usd` | Remaining 24h withdrawal limit in USD |
| `network_match` | Selected network exactly matches destination network |
| `address_verified` | Address checked character-by-character / allowlisted |
| `memo_required` | Destination needs memo/tag/destination tag |
| `memo_provided` | Memo/tag actually entered |
| `withdrawals_suspended` | Exchange has suspended this asset/network |
| `estimated_minutes` | Exchange estimated arrival time |
| `urgency_minutes` | Your deadline in minutes |

## Optional fields

`exchange_name`, `destination_type` (`self_custody`/`exchange`),
`cheaper_network_name`, `cheaper_network_fee_usd`,
`test_transfer_done`, `price_volatility_24h_pct`.
Missing optional facts are listed as `unknown_facts`, not scored.

## Hard blockers (any one → DO NOT WITHDRAW)

- Withdrawals suspended for the asset/network
- Network mismatch between exchange selection and destination
- Memo/tag required but not provided
- Amount below the minimum withdrawal
- Amount above the remaining daily limit
- Fee greater than or equal to the amount

## Scoring (start 100)

- Fee drag: >5% −40, >2% −25, >1% −15, >0.5% −8, >0.2% −3
- A supported cheaper network saving over half the fee: −10
  (only switch if the destination supports that exact network)
- Address not verified/allowlisted: −20
- No test transfer: −15 over $1,000, −8 over $100
- ETA past deadline: −20; ETA over half the window: −8
- Using over 80% of remaining daily limit: −10
- Volatility during a ≥60 min wait: >10% −10, >5% −5

Verdicts: **WITHDRAW NOW** 80–100, **ADJUST FIRST** 50–79,
**DO NOT WITHDRAW** 0–49 or any hard blocker.

## Safety notes

- A cheaper network is only cheaper if the destination supports
  it. Sending on an unsupported network can lose the funds.
- For a first withdrawal to a new address, a small test transfer
  first is cheap insurance, especially above $100.
- Fees, limits, and suspension status change without notice —
  re-read them on the live withdrawal page right before sending.
- This checker never withdraws anything. Sending needs the
  user's explicit instruction for that exact asset, amount,
  network, and destination.
