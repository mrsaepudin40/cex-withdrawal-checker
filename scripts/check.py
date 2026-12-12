#!/usr/bin/env python3
"""Check a CEX withdrawal before sending. Stdlib only, no network, no API key."""
import argparse, json, sys

REQUIRED = ["asset","amount_usd","withdrawal_fee_usd","min_withdrawal_usd",
 "daily_limit_remaining_usd","network_match","address_verified",
 "memo_required","memo_provided","withdrawals_suspended",
 "estimated_minutes","urgency_minutes"]
OPTIONAL = ["exchange_name","destination_type","cheaper_network_name",
 "cheaper_network_fee_usd","test_transfer_done","price_volatility_24h_pct"]

def main():
    p=argparse.ArgumentParser(description="Check a CEX withdrawal before sending")
    p.add_argument("--input",required=True); p.add_argument("--output")
    a=p.parse_args()
    try:
        with open(a.input) as f: d=json.load(f)
    except Exception as e:
        print(f"error: cannot read JSON input: {e}",file=sys.stderr); return 2
    missing=[k for k in REQUIRED if k not in d]
    if missing:
        print(f"error: missing required fields: {', '.join(missing)}",file=sys.stderr); return 2
    amount=float(d["amount_usd"]); fee=float(d["withdrawal_fee_usd"])
    if amount<=0 or fee<0:
        print("error: amount_usd must be > 0 and withdrawal_fee_usd >= 0",file=sys.stderr); return 2
    fee_pct=fee/amount*100; net=amount-fee
    est=float(d["estimated_minutes"]); urg=float(d["urgency_minutes"])
    score=100; deductions=[]; blockers=[]; notes=[]
    def deduct(points,code,msg):
        nonlocal score; score-=points; deductions.append({"points":-points,"code":code,"message":msg})
    # Hard blockers
    if d["withdrawals_suspended"]: blockers.append("Withdrawals for this asset/network are suspended on the exchange.")
    if not d["network_match"]: blockers.append("Selected withdrawal network does not match the destination network — funds sent on the wrong network may be unrecoverable.")
    if d["memo_required"] and not d["memo_provided"]: blockers.append("Destination requires a memo/tag/destination tag and none was provided — the deposit may not be credited.")
    if amount < float(d["min_withdrawal_usd"]): blockers.append(f"Amount ${amount:,.2f} is below the minimum withdrawal ${float(d['min_withdrawal_usd']):,.2f}.")
    if amount > float(d["daily_limit_remaining_usd"]): blockers.append(f"Amount ${amount:,.2f} exceeds remaining daily limit ${float(d['daily_limit_remaining_usd']):,.2f}.")
    if fee >= amount: blockers.append("Withdrawal fee is greater than or equal to the amount — nothing useful would arrive.")
    # Fee drag
    if fee_pct>5: deduct(40,"fee_extreme",f"Fee is {fee_pct:.2f}% of the amount — batch a larger withdrawal or pick a cheaper network.")
    elif fee_pct>2: deduct(25,"fee_high",f"Fee is {fee_pct:.2f}% of the amount.")
    elif fee_pct>1: deduct(15,"fee_noticeable",f"Fee is {fee_pct:.2f}% of the amount.")
    elif fee_pct>0.5: deduct(8,"fee_moderate",f"Fee is {fee_pct:.2f}% of the amount.")
    elif fee_pct>0.2: deduct(3,"fee_small",f"Fee is {fee_pct:.2f}% of the amount.")
    # Cheaper network alternative
    cheaper=d.get("cheaper_network_fee_usd")
    if cheaper is not None and fee>0 and float(cheaper) < fee*0.5:
        saving=fee-float(cheaper)
        deduct(10,"cheaper_network",f"A cheaper network ({d.get('cheaper_network_name','alternative')}) costs ${float(cheaper):,.2f}, saving ${saving:,.2f} ({saving/fee*100:.0f}% of the fee) — only use it if the destination supports that exact network.")
    # Address safety
    if not d["address_verified"]:
        deduct(20,"address_unverified","Destination address is not verified/allowlisted — re-check every character and consider allowlisting first.")
    if d.get("test_transfer_done") is False:
        if amount>1000: deduct(15,"no_test_transfer","No small test transfer done for a withdrawal over $1,000.")
        elif amount>100: deduct(8,"no_test_transfer","No small test transfer done for a withdrawal over $100.")
    # Timing
    if urg>0 and est>urg: deduct(20,"too_slow",f"Estimated {est:.0f} min exceeds your {urg:.0f} min deadline.")
    elif urg>0 and est>urg*0.5: deduct(8,"slow",f"Estimated {est:.0f} min uses over half your {urg:.0f} min window — delays would miss it.")
    # Limit headroom
    limit=float(d["daily_limit_remaining_usd"])
    if limit>0 and amount>limit*0.8 and amount<=limit:
        deduct(10,"limit_headroom",f"This uses {amount/limit*100:.0f}% of the remaining daily limit — little room left today if you need another withdrawal.")
    # Volatility during a slow withdrawal
    vol=d.get("price_volatility_24h_pct")
    if vol is not None and est>=60:
        if float(vol)>10: deduct(10,"volatility_wait",f"24h volatility {float(vol):.1f}% with a {est:.0f} min wait — price can move a lot before it lands.")
        elif float(vol)>5: deduct(5,"volatility_wait",f"24h volatility {float(vol):.1f}% with a {est:.0f} min wait.")
    score=max(0,min(100,score))
    if blockers or score<50: verdict="DO NOT WITHDRAW"
    elif score<80: verdict="ADJUST FIRST"
    else: verdict="WITHDRAW NOW"
    unknown=[k for k in OPTIONAL if k not in d]
    report={
      "asset":d["asset"],"exchange_name":d.get("exchange_name"),
      "score":score,"verdict":verdict,
      "amount_usd":round(amount,2),"withdrawal_fee_usd":round(fee,2),
      "fee_pct_of_amount":round(fee_pct,4),"net_received_usd":round(net,2),
      "estimated_minutes":est,"urgency_minutes":urg,
      "daily_limit_remaining_usd":limit,
      "limit_usage_pct":round(amount/limit*100,2) if limit>0 else None,
      "hard_blockers":blockers,"deductions":deductions,"unknown_facts":unknown,
      "note":"Checker only scores the supplied snapshot. It never withdraws, and fees/limits/suspension status must be re-read live on the exchange before sending."
    }
    text=json.dumps(report,indent=2)
    if a.output:
        with open(a.output,"w") as f: f.write(text+"\n")
    print(f"{d['asset']}: {score}/100 — {verdict}")
    print(f"Amount ${amount:,.2f}, fee ${fee:,.2f} ({fee_pct:.2f}%), net ${net:,.2f}, ETA {est:.0f} min vs deadline {urg:.0f} min")
    for b in blockers: print(f"HARD BLOCKER: {b}")
    for x in deductions: print(f"{x['points']} [{x['code']}] {x['message']}")
    if unknown: print(f"Unknown facts (not scored): {', '.join(unknown)}")
    return 0

if __name__=="__main__":
    sys.exit(main())
