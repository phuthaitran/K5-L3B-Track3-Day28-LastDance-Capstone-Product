# Phân công CP1–CP5 cho nhóm 3 người

Tôi theo quy tắc gộp vai trong [TEAM.md](TEAM.md) cho nhóm 3 người, chia theo ba vị trí A, B, C để nhóm tự ghép tên sau:

| Vị trí | Vai gộp | Phụ trách |
|---|---|---|
| **A** | P1 + P3: Hợp đồng và Quy lỗi | `starter/contracts.py`, `starter/attribution.py` |
| **B** | P2 + P5: Đo, so cặp, Cổng sẵn sàng và điều phối | `starter/full_chain.py`, `starter/compare.py`, `starter/readiness.py`, `READINESS.md`, giữ giờ và tag |
| **C** | P4: Sửa sản phẩm | `product/*.py` (B1–B5), mỗi lỗi một commit |

Năm tệp trong `starter/` có test riêng và không phụ thuộc nhau. Vì vậy B và C không cần chờ A xong CP1 mới bắt đầu, và cả ba có thể làm song song ngay từ phút 15.

## Theo từng chặng

| Chặng | A | B | C |
|---|---|---|---|
| **CP1** (15–55′) | **Dẫn chặng.** Viết `check_contract` cho 5 ranh giới và `contract_matrix`. Chạy `python run.py contracts` trên bản v0. Điền REPORT mục 2. | Đọc `docs/METRICS.md`, bắt đầu viết `full_chain.py` (pass@1, pass^k, CI Wilson, chi phí, độ trễ). | Đọc `docs/CONTRACTS.md` và `product/`. Giúp A soạn ca thiếu và ca độc cho từng ranh giới, nối mỗi ranh giới với lỗi B1–B5 nghi ngờ. |
| **CP2** (55–90′) | Viết `tag_failure` theo `docs/FAILURE_TAXONOMY.md` và `docs/TRACE.md`. | **Dẫn chặng.** Hoàn thành `full_chain.py`, chạy `python run.py all` lần đầu để có số bản v0. Điền REPORT mục 3 (cột v0). | Đọc lại diff của B. Chuẩn bị bản sửa B1–B5 trên nhánh riêng nhưng **chưa commit vào `main`**. Viết một ca thử nhỏ cho mỗi lỗi. |
| **CP3** (90–125′) | **Dẫn chặng.** Viết `failure_table`, `first_fix`, `failures_by_kind`. Chạy `all`, điền REPORT mục 4 (cột v0). | Bắt đầu viết `compare.py` (bảng 2×2, McNemar). Đánh tag `quyloi-d28` trước phút 125. | Đối chiếu bảng nhãn của A với các lỗi đã tìm, đề xuất thứ tự sửa theo `first_fix`. |
| **CP4** (125–170′) | Sau mỗi lần sửa, chạy lại `all` và cập nhật bảng nhãn (cột "Sau lần sửa 1", "Bản cuối"). Ghi lỗi nào bị lỗi phía trước che. | Hoàn thành `compare.py`. Đọc diff của C trước mỗi commit. Điền REPORT mục 5. | **Dẫn chặng.** Sửa từng lỗi theo thứ tự `first_fix`, commit `CP4: fix B? (<nhãn>)`, chạy lại `all` sau mỗi lỗi. |
| **CP5** (170–195′) | Cùng B soát quy tắc cổng. Hoàn tất REPORT mục 7 (đối chiếu dự đoán). | **Dẫn chặng.** Viết `readiness.py`, chạy `all` để ra quyết định cổng. Điền `READINESS.md` và REPORT mục 6. | Nếu cổng ra HOLD: xử lý lượt DECIDE còn lại hoặc ca biên. Chuẩn bị ca live và ca bị chặn cho demo ở CP6. |

## Ba điểm cần giữ

- **Bản sửa của C chỉ vào `main` sau khi đã đánh tag `quyloi-d28`.** Số đo bản v0 không bị ảnh hưởng vì đó là bản đóng băng trong `baseline/product_v0/`. Nhưng bảng quy lỗi "trước khi sửa" phải đúng mốc, và CP4 yêu cầu sửa từng lỗi một rồi đo lại.
- **Không ai tự commit sản phẩm.** Ở CP4, B đọc diff của C. Ở CP1 và CP3, C đọc diff của A.
- **B giữ giờ.** Theo `CHECKPOINTS.md`, ai kẹt một hàm quá 15 phút thì chạy `python run.py hint CP<n>` rồi hỏi coach.

Khi nhóm đã ghép tên vào A, B, C, tôi có thể điền cột "Vai" và "Phần việc" trong [TEAM.md](TEAM.md).