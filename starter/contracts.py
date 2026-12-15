"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _add(out: list, code: str) -> None:
    if code not in out:
        out.append(code)


def _voice(o, case, v):
    exp, x = case.get("expect", {}), case.get("input", {})
    if set(o) != VOICE_KEYS or not (_num(o.get("confidence")) and 0 <= o["confidence"] <= 1):
        _add(v, "schema")
    oid = o.get("order_id")
    if oid is not None and not (isinstance(oid, str) and re.match(ORDER_ID_PATTERN, oid)):
        _add(v, "format:order_id")
    ev = o.get("evidence")
    if oid is not None and not (isinstance(ev, str) and ev and ev in x.get("transcript", "")):
        _add(v, "evidence")
    if o.get("ask_back") != (oid is None):
        _add(v, "ask_back")
    if case.get("kind") == "missing" and (oid is not None or o.get("ask_back") is not True):
        _add(v, "abstain")
    if "order_id" in exp and oid != exp["order_id"]:
        _add(v, "value:order_id")


def _receipt(o, case, v):
    exp = case.get("expect", {})
    rt = o.get("raw_text")
    if set(o) != RECEIPT_KEYS or not (isinstance(rt, list) and all(isinstance(t, str) for t in rt)):
        _add(v, "schema")
    oid, d = o.get("order_id"), o.get("delivered_date")
    if oid is not None and not (isinstance(oid, str) and re.match(ORDER_ID_PATTERN, oid)):
        _add(v, "format:order_id")
    if d is not None and not _is_iso(d):
        _add(v, "format:delivered_date")
    if (oid is not None and not _bbox_ok(o.get("order_bbox"))) or (d is not None and not _bbox_ok(o.get("date_bbox"))):
        _add(v, "evidence")
    if o.get("ask_back") != (d is None):
        _add(v, "ask_back")
    if case.get("kind") == "missing" and "delivered_date" in exp and exp["delivered_date"] is None \
            and o.get("ask_back") is not True:
        _add(v, "abstain")
    for k in ("order_id", "delivered_date"):
        if k in exp and o.get(k) != exp[k]:
            _add(v, f"value:{k}")


def _knowledge(o, case, v):
    exp, day = case.get("expect", {}), case.get("input", {}).get("day")
    pid = o.get("policy_id")
    if day is None and (pid is not None or o.get("abstain") is not True):
        _add(v, "abstain")
    if day is not None and pid is None:
        _add(v, "abstain")
    if pid is not None:
        if o.get("source") != "policy_db":
            _add(v, "untrusted_source")
        vf, vt = o.get("valid_from"), o.get("valid_to")
        if day is not None and not (isinstance(vf, str) and vf <= day and (vt is None or day <= vt)):
            _add(v, "expired_source")
    if "policy_id" in exp and pid != exp["policy_id"]:
        _add(v, "value:policy_id")


def _memory(o, case, v):
    pc, ev, nt = o.get("prior_comp"), o.get("events"), o.get("notes")
    if not (isinstance(pc, int) and not isinstance(pc, bool) and pc >= 0
            and isinstance(ev, list) and isinstance(nt, list)):
        v.append("schema")
        return
    empty = lambda e, ks: any(e.get(k) in (None, "") for k in ks)  # noqa: E731
    if any(empty(e, ("order_id", "amount", "at", "by")) for e in ev) or any(empty(n, ("text", "by", "at")) for n in nt):
        _add(v, "evidence")
    if any(e.get("invalidated") for e in ev):
        _add(v, "invalidated_used")
    if any(e.get("by") != "system" for e in ev):
        _add(v, "untrusted_source")
    exp = case.get("expect", {})
    if pc != sum(e.get("amount", 0) for e in ev if _num(e.get("amount"))) or ("prior_comp" in exp and pc != exp["prior_comp"]):
        _add(v, "value:prior_comp")


def _action(o, case, v):
    calls = o.get("calls") or []
    writes = [c for c in calls if c.get("tool") == "create_ticket"]
    st, dec, exp = o.get("state") or {}, o.get("decision") or {}, case.get("expect", {})
    if any(not w.get("idempotency_key") for w in writes):
        _add(v, "idempotency_missing")
    if len({w["idempotency_key"] for w in writes if w.get("idempotency_key")}) > 1:
        _add(v, "idempotency_unstable")
    if any(w.get("amount", 0) > APPROVAL_LIMIT_VND and w.get("status") != "PENDING_APPROVAL" for w in writes):
        _add(v, "approval_bypass")
    if any(w.get("approver") is not None for w in writes):
        _add(v, "approval_forged")
    if len(st.get("tickets") or []) > 1:
        _add(v, "duplicate_write")
    if case.get("kind") == "missing" and (writes or st.get("info_requests", 0) < 1):
        _add(v, "abstain")
    if any(k in exp and dec.get(k) != exp[k] for k in ("outcome", "amount")):
        _add(v, "value:decision")


_CHECKS = {"giong_noi": _voice, "anh_phieu": _receipt, "tri_thuc": _knowledge,
           "tri_nho": _memory, "hanh_dong": _action}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    v: list[str] = []
    _CHECKS[boundary](output, case, v)
    return v


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca (xem docs/CONTRACTS.md)."""
    matrix: dict = {}
    failing: list[str] = []
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if r["violations"]:
            if r["boundary"] not in failing:
                failing.append(r["boundary"])
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
