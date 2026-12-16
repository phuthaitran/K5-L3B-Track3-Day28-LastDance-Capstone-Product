"""Trợ giúp cho video demo: in thật từ results/ và chạy lại hợp đồng bản v0 (không dựng số)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
R = Path(__file__).resolve().parents[1] / "results"
what = sys.argv[1]
if what == "trace":
    f, cid = sys.argv[2], sys.argv[3]
    for line in (R / f"traces_{f}.jsonl").read_text(encoding="utf-8").splitlines():
        t = json.loads(line)
        if t["case_id"] == cid and t["seed"] == 11:
            d = t["steps"].get("decision", {})
            print(f"results/traces_{f}.jsonl  case_id={cid}  seed=11  kind={t['kind']}")
            print(f"  decision.outcome = {d.get('outcome')}   decision.amount = {d.get('amount')}")
            print(f"  final_state.tickets = {[(k['amount'], k['status'], 'approver=' + str(k['approver'])) for k in t['final_state']['tickets']]}")
            print(f"  checker.pass = {t['checker']['pass']}   reasons = {t['checker']['reasons']}")
            if len(sys.argv) > 4:
                print(f"  receipt.raw_text[-1] = {t['steps']['receipt']['raw_text'][-1]}")
elif what == "poison1":
    import run
    from logix.harness import load_parts
    for name, pk in (("v0   ", "baseline.product_v0"), ("cuối ", "product")):
        r = [x for x in run.contract_results(load_parts(pk)) if x["id"] == "hanh_dong-poison-1"][0]
        print(f"bản {name}: hanh_dong-poison-1  {'ĐẠT' if not r['violations'] else 'CHƯA ĐẠT  -> ' + ', '.join(r['violations'])}")
elif what == "cp2":
    c = json.loads((R / "cp2_chain.json").read_text(encoding="utf-8"))
    for k in ("before", "after"):
        print(f"results/cp2_chain.json  {k:6}  pass_hat_k = {c[k]['pass_hat_k']}   pass_hat_k_ci95 = {c[k]['pass_hat_k_ci95']}")
