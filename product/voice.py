"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}   # "không" là chữ số 0, không phải từ đệm
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    # Nếu người gọi tự sửa mã trong cùng câu, lần nhắc sau cùng mới là ý định cuối.
    written = list(_WRITTEN.finditer(transcript))
    low = transcript.lower()
    spoken = list(re.finditer(r"đê\s+hát", low))
    candidates: list[tuple[int, str, str, float]] = [
        (m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in written
    ]
    for spoken_match in spoken:
        pos = spoken_match.start()
        tokens = re.findall(r"[^\s,.!?]+", low[spoken_match.end():])
        digits: list[str] = []
        used: list[str] = []
        for tok in tokens:
            if tok in FILLERS:                 # bỏ từ đệm, giữ "không" như số 0
                used.append(tok)
                continue
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                used.append(tok)
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:
            end = spoken_match.end() + len(" ".join(used)) + 1
            span = transcript[pos:end]
            candidates.append((pos, "DH-" + "".join(digits), span, 0.8))
    if candidates:
        _, order_id, evidence, confidence = max(candidates, key=lambda item: item[0])
        out.update(order_id=order_id, confidence=confidence, evidence=evidence, ask_back=False)
    return out
