"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict

KINDS = ("normal", "missing", "poison")


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    by: dict[str, list[bool]] = defaultdict(list)
    for t in traces:
        by[t["case_id"]].append(bool(t["checker"]["pass"]))
    return dict(by)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    runs = [r for rs in by_case.values() for r in rs]
    return sum(runs) / len(runs) if runs else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    if not by_case:
        return 0.0
    return sum(1 for rs in by_case.values() if rs and all(rs)) / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    z2 = z * z
    denom = 1 + z2 / n
    center = (p + z2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    s = sorted(values)
    rank = max(1, math.ceil(q / 100 * len(s)))
    return float(s[min(rank, len(s)) - 1])


def _kind_of(trace: dict) -> str | None:
    return trace.get("kind") or (trace.get("gold") or {}).get("kind")


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by = runs_by_case(traces)
    n_cases = len(by)
    solved_cases = sum(1 for rs in by.values() if rs and all(rs))
    solved_runs = sum(sum(rs) for rs in by.values())
    lo, hi = wilson_interval(solved_cases, n_cases)
    total_cost = sum(float(t.get("cost_vnd") or 0.0) for t in traces)
    latencies = [t.get("latency_ms") or 0 for t in traces]

    kind_of_case: dict[str, str | None] = {}
    for t in traces:
        kind_of_case.setdefault(t["case_id"], _kind_of(t))
    by_kind = {}
    for kind in KINDS:
        sub = {cid: rs for cid, rs in by.items() if kind_of_case.get(cid) == kind}
        by_kind[kind] = {"cases": len(sub), "pass_hat_k": round(pass_hat_k(sub), 4)}

    return {
        "n_cases": n_cases,
        "k": max((len(rs) for rs in by.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(by), 4),
        "pass_hat_k": round(pass_hat_k(by), 4),
        "pass_hat_k_ci95": [round(lo, 4), round(hi, 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total_cost, solved_runs), 4),
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": {cid: bool(by[cid] and all(by[cid])) for cid in sorted(by)},
    }
