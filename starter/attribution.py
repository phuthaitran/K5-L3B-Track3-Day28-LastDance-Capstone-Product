"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    for pat, fmt in ((r"^\d{4}-\d{2}-\d{2}$", "%Y-%m-%d"), (r"^\d{2}/\d{2}/\d{4}$", "%d/%m/%Y"),
                     (r"^\d{2}-\d{2}-\d{4}$", "%d-%m-%Y")):
        if re.match(pat, value):
            try:
                return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
            except ValueError:
                return None
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    ck, steps, gold = trace["checker"], trace.get("steps", {}), trace["gold"]
    if ck.get("read_from") != "state" and "state_pass" in ck and ck["pass"] != ck["state_pass"]:
        return "CHECKER"
    if ck["pass"]:
        return None
    slots, rc = gold["slots"], steps.get("receipt")
    vo = steps.get("voice")
    if (vo is None or vo.get("order_id") != slots["voice_order_id"]
            or rc is None or rc.get("order_id") != slots["receipt_order_id"]
            or normalize_date(rc.get("delivered_date")) != slots["delivered_date"]):
        return "SENSE"
    d = rc.get("delivered_date")
    if d is not None and not re.match(DATE_PATTERN, d):
        return "CONTRACT"
    if (steps.get("knowledge") or {}).get("policy_id") != gold["policy_id"]:
        return "KNOW"
    if gold["outcome"] != "ASK_BACK" and (steps.get("memory") or {}).get("prior_comp") != gold["prior_comp"]:
        return "KNOW"
    dec = steps.get("decision")
    if dec is None or dec.get("outcome") != gold["outcome"] or dec.get("amount") != gold["amount"]:
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    c = Counter(t for t in map(tag_failure, traces) if t)
    return {lab: c[lab] for lab in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    cand = [(-n / fix_cost[lab], lab) for lab, n in table.items() if n > 0]
    return min(cand)[1] if cand else None


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        lab = tag_failure(t)
        if lab:
            row = out.setdefault(t["kind"], {})
            row[lab] = row.get(lab, 0) + 1
    return out
