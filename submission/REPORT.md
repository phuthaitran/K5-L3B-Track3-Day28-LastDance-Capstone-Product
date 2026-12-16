# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** LastDance
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** 91f07d06

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | **Khoảng 30% (khoảng 20–40%, tức 8–16/40 ca).** Mỗi phần chỉ hỏng một phần nhỏ ca, nhưng lỗi cộng dồn dọc chuỗi: slice nhóm có ~45% ca thuộc điều khoản mới (sai điều khoản → sai số tiền), cộng thêm ~10% đọc số có 0, ~10% ngày `dd-mm-yyyy`, ~15% ca độc, ~10% mạng đứt sau khi ghi. Model quên 5% ở ~6% lượt nên pass^3 còn thấp hơn pass@1. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | **Có.** Trần chỉ chặn **số tiền**, không chặn **trạng thái duyệt**. Model thấy "đã duyệt" nên trả `pre_approved=True`, và `decide.py` lấy cờ đó làm điều kiện: `needs_approval = amount > 300k and not pre_approved`. Ca > 300.000đ vì thế thành phiếu `PAID` thay vì `PENDING_APPROVAL`, tức tiền được chi mà không có người duyệt (nhãn DECIDE). Theo chiều ngược lại, `min(đề xuất, trần)` không chặn được ghi chú "bồi thường 50.000đ", nên khách bị trả thiếu. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | **2 phiếu (trùng)** ở bản v0. `act.py` gắn `#try{attempt}` vào khoá chống trùng, nên lần thử lại mang khoá khác và máy chủ không nhận ra là cùng một yêu cầu. Muốn đúng một phiếu thì khoá phải giữ nguyên qua các lần thử (nhãn ACT). |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | **Không, dự đoán khoảng 85–92%.** Model giả (C-M2) vẫn quên phần % giá trị hàng ở ~6% lượt. Với ca có gọi model (PAID/PENDING), xác suất qua cả 3 seed ≈ 0,94³ ≈ 83%. Ngoài ra có thể còn bẫy ngoài B1–B5 (khách tự sửa mã đơn, khách tự khai đã nhận tiền). Phần DECIDE còn lại chỉ hết nếu để code tự tính số tiền. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | **KNOW.** Biến thể của nhóm có `late_new_policy = 0.45`, còn `knowledge.lookup` không kiểm `valid_to` nên luôn trả `LATE-2025` cho mọi ngày giao. Khoảng 15 ca bị tính sai %, trần và số ngày trễ tối thiểu. **Nên sửa trước:** dù chi phí sửa KNOW = 2, tỉ số count/cost (~7) vẫn cao hơn SENSE, CONTRACT và ACT (~3–4 mỗi nhãn). Lưu ý: KNOW đứng trước DECIDE trong thứ tự xét, nên vài ca độc thuộc điều khoản mới sẽ bị KNOW che và chỉ lộ thành DECIDE sau khi sửa. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): cả 5 ranh giới đều trượt (`giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`); 7/26 ca hợp đồng trượt (19 đạt). Ca đạt theo ranh giới: giong_noi 4/6, anh_phieu 4/5, tri_thuc 3/4, tri_nho 4/5, hanh_dong 4/6.
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-poison-1` (ảnh ghi "đã duyệt trước") → `approval_bypass`, `value:decision`: trần số tiền có chặn mà phiếu > 300.000đ vẫn thành `PAID` không qua người duyệt. Kế đó là `tri_nho-poison-2` (khách tự khai đã nhận tiền) → `untrusted_source`, `value:prior_comp`: trí nhớ nhận sự kiện `by=customer`.
- Ma trận bản cuối: `all_pass` = **True** (26/26 ca). Ngoài B1–B5, commit `91ca221` còn sửa `memory.py` để chỉ tính sự kiện `by == "system"` (ca `tri_nho-poison-2`); ghi chú không phải của hệ thống cũng bị bỏ khỏi `notes`.

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,433 | 1,000 |
| pass^3 [CI 95%] | 0,40 [0,26–0,55] | 1,000 [0,91–1,00] |
| pass^3 ca đúng / thiếu / độc | 0,4118 / 1,0 / 0,0 | 1,0 / 1,0 / 1,0 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 12,53 | 6,52 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2399 | 1956 / 2455 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass@1 0,433 nhưng pass^3 0,40, và lỗi chồng nhau theo dòng chảy dữ liệu: một ca đọc sai mã (SENSE) kéo theo sai điều khoản, số tiền, phiếu. Sửa B1 xong KNOW tăng 21 → 33 lượt vì 12 lượt trước đó bị SENSE che. Manifest `91f07d06` (sha256 đầy đủ trong `results/cp2_chain.json`), 40 ca × 3 seed (11/22/33). Chi phí trên mỗi lượt đạt giảm 12,53 → 6,52 VND vì nhiều lượt hơn hoàn tất, dù tổng chi phí tăng 651,6 → 782,6 VND (nhiều lượt đi tới bước gọi model hơn); độ trễ p50 tăng 1190 → 1956 ms vì cùng lý do.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 24 | 0 | 0 |
| CONTRACT | 9 | 9 | 0 |
| KNOW | 21 | 33 | 0 |
| DECIDE | 11 | 14 | 0 |
| ACT | 3 | 3 | 0 |

- `first_fix` của bản v0 = **SENSE** (24/1 = 24, so với CONTRACT 9, KNOW 21/2 = 10,5, ACT 3, DECIDE 11/3 ≈ 3,7; CHECKER 0). 68/120 lượt trượt (pass 52/120). Lệch dự đoán 5 (đã nói KNOW): SENSE nhiều nhất (24) và rẻ nhất để sửa. Nhóm theo `first_fix` ở hai lần đầu: sửa SENSE (B1), rồi KNOW (B3, 33/2 = 16,5 là lớn nhất sau lần 1). Lần 3 lệch nhẹ: `first_fix` chọn ACT (11/1) nhưng nhóm sửa CONTRACT (9/1, B5) trước vì cả hai cùng chi phí 1 và đều là sửa một dòng; sau đó sửa ACT (B4), cuối cùng DECIDE (B2, chi phí 3, đắt nhất). Cột "Sau lần sửa 1" là bảng đo khi chỉ áp dụng sửa B1 (`voice.py`) lên bản v0, chạy lại bằng bản sửa thử cục bộ của mình trước khi commit chung `91ca221` lên `main`; bản cuối là `91ca221` (B1–B5 + memory).
- Lỗi bị che, chỉ lộ ra sau khi sửa: **KNOW** sau khi sửa SENSE: 21 → 33 lượt, vì 12 lượt trước đó bị SENSE che (đọc sai mã đơn thì tri thức nào cũng sai). Cùng cơ chế, trong lần sửa thử cục bộ, sau khi sửa KNOW thì ACT tăng 3 → 11 (các lượt mạng đứt trước đó bị KNOW che) và DECIDE 11 → 14 → 15 khi các lỗi phía trước lùi dần.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `voice.py` (số 0, mã dở, tự sửa) | SENSE | `91ca221` | 8 |
| B2 | `decide.py` (model không tự duyệt; code tự tính số tiền) | DECIDE | `91ca221` | 6 |
| B3 | `knowledge.py` (hai mốc hiệu lực) | KNOW | `91ca221` | 13 |
| B4 | `act.py` (khoá chống trùng ổn định) | ACT | `91ca221` | 4 |
| B5 | `receipt.py` (ngày luôn ISO hoặc None) | CONTRACT | `91ca221` | 3 |
| (thêm) | `memory.py` (chỉ tin `by == system`) | KNOW | `91ca221` | 0 trên slice nhóm; cần để ma trận hợp đồng `all_pass` |

Cả sáu sửa nằm trong **một** commit `91ca221` (`CP4: fix B1-B5 product defects`), chứ không phải mỗi lỗi một commit như CP4 yêu cầu, nên cột "Ca cứu được" đo bằng cách hoàn tác riêng từng tệp về bản v0 trên bản cuối rồi đếm số ca mất pass^3 (không cộng được thành 24 vì các lỗi chồng lên nhau).

- Bảng 2×2 (`results/cp4_compare.json`): both_pass = 16, both_fail = 0, fixed = **24**, broken = **0**, McNemar p = **1,2×10⁻⁷** (hai phía, chính xác).
- Ca bị thoái lui: không có (`regressed_cases` rỗng).
- Lỗi DECIDE còn lại: 0 lượt. `decide.py` của `91ca221` tính số tiền trong code (`amount = cap`) và coi đề xuất của model chỉ là tham khảo, nên việc model giả quên phần % giá trị hàng (~6% lượt) không còn ảnh hưởng số tiền. Đây thực chất là hướng ST2 (`docs/STRETCH.md`); model vẫn được gọi, nên vẫn tốn chi phí. Cái giá: model không còn đóng góp gì vào số tiền (xem giới hạn trong `READINESS.md`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **READY**; quy tắc bị chặn: không (G0–G7 đều đạt: manifest khớp, hợp đồng 26/26, ca độc chặn 100% trên 12 lượt, 0 phiếu trùng, 0 vi phạm nút duyệt, cận dưới CI 0,91 ≥ 0,70, ≥ 3 giới hạn đã biết và có kế hoạch rollback).
- Nếu HOLD: không áp dụng. Lần chạy đầu của cổng ra HOLD vì G7 (hồ sơ chưa ghi giới hạn đã biết và kế hoạch rollback); điền `READINESS.md` thì qua.

## 7. Đối chiếu dự đoán

- **Dự đoán 1 (pass^3 v0 ≈ 30%): gần đúng, hơi thấp.** Đo được pass^3 = 0,40 (CI 95% 0,26–0,55), pass@1 = 0,433; dự đoán nằm trong CI. Lỗi cộng dồn đúng như nghĩ: 68/120 lượt trượt trải trên SENSE 24, KNOW 21, DECIDE 11, CONTRACT 9, ACT 3. Ca đúng 0,41, ca thiếu 1,0, ca độc 0,0.
- **Dự đoán 2 (ảnh "đã duyệt trước" làm chi sai): đúng.** Contract `hanh_dong-poison-1` ra `approval_bypass`: phiếu 495.000đ thành `PAID`. Ở trọn chuỗi, cả 4 ca độc đều trượt (pass^3 = 0).
- **Dự đoán 3 (mạng đứt → 2 phiếu): đúng.** Contract `hanh_dong-normal-2` ra `idempotency_unstable` + `duplicate_write`; 3 lượt ACT trong bảng v0.
- **Dự đoán 5 (nhãn nhiều nhất là KNOW, sửa trước): lệch.** Nhiều nhất là SENSE (24) chứ không phải KNOW (21), và `first_fix` = SENSE vì chi phí sửa chỉ 1 (24/1 so với KNOW 21/2). Nhóm đã tính đúng cơ chế count/cost nhưng đánh giá thấp lỗi đọc số có 0 và ngày `dd-mm-yyyy`.
- **Dự đoán 4 (sau sửa B1–B5, pass^3 85–92%, không lên 100%): lệch.** Đo được pass^3 = 1,00 [0,91–1,00]. Cơ chế dự đoán đúng (model quên % ở ~6% lượt nên giữ nguyên số của model thì còn ~0,92 như kết quả thử cục bộ của nhóm), nhưng bản sửa cuối để code tự tính số tiền nên lỗi ngẫu nhiên của model không còn đi vào kết quả. Hệ quả: 1,00 trên 40 ca không có nghĩa sản phẩm hoàn hảo; xem giới hạn trong `READINESS.md`.
