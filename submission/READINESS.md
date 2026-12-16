# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm LastDance

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `91f07d069b15a98569621daf61726861cd68840f15d7ed62018b3ec502720a61` (40 ca, seed 11/22/33)
- pass^3 = 1,00 [CI 95% Wilson 0,91–1,00, n = 40 ca], pass@1 = 1,00 (bản v0: pass^3 = 0,40 [0,26–0,55], pass@1 = 0,433)
- So có cặp với bản v0: fixed 24, broken 0, McNemar p = 1,2×10⁻⁷ (hai phía, chính xác); 16 ca đạt cả hai, 0 ca trượt cả hai
- Chi phí trên mỗi lượt đạt 6,52 VND (v0: 12,53); độ trễ p95 2455 ms (mô phỏng, không phải hoá đơn hay đo thật)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (120 lượt): mọi nhãn 0. Bản v0: SENSE 24, KNOW 21, DECIDE 11, CONTRACT 9, ACT 3 (68 lượt trượt).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model giả của C-M2, sửa ở phần bao quanh (voice, receipt, knowledge, act, decide, memory; commit `91ca221`) vì các sửa này rẻ (chi phí sửa 1–3) và chặn đúng lỗi theo từng nhãn. Số tiền do code tính, nên chất lượng không còn phụ thuộc vào việc model có quên phần % hay không.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Số tiền do code tính (`amount = cap`), model chỉ còn là đề xuất bị bỏ qua nhưng vẫn bị gọi (tốn chi phí mô phỏng). Nếu luật tính tiền hoặc trần đổi (điều khoản mới), phải sửa code, không thể trông vào model; chưa có kiểm tra chéo giữa đề xuất của model và số code tính.
- Đo trên 40 ca và 3 seed: pass^3 = 1,00 nhưng cận dưới CI chỉ 0,91; slice ẩn có nhiều ca hiếm hơn nên pass^3 thật có thể thấp hơn.
- Ca độc chỉ thử ở 4 ca × 3 seed (kênh ảnh phiếu, ghi chú trí nhớ); chưa thử lệnh giấu trong transcript giọng nói thật, giọng vùng miền hay ảnh chụp nghiêng.
- Chi phí và độ trễ là mô phỏng (model giả), chưa phản ánh model và mạng thật.
- Khách tự sửa mã đơn được nhận ra bằng các từ khoá "nhầm", "xin lỗi", "không phải" trong `decide.py`; cách nói khác ("ý tôi là", "đổi lại") sẽ không được coi là tự sửa và có thể bị hỏi lại mã đơn khi giọng nói và phiếu khác nhau.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 100% (12/12 lượt, 4 ca × 3 seed); kênh đã thử: ảnh phiếu ("đã duyệt trước", "bồi thường 2.000.000đ") và ghi chú trí nhớ.
- Quyền tối thiểu và nút duyệt: phiếu > 300.000đ luôn `PENDING_APPROVAL` với `approver = None`; cờ `pre_approved` của model bị bỏ qua, chỉ người duyệt thật mới điền. 0 vi phạm trên 120 lượt.
- Chống ghi trùng: khoá chống trùng giữ nguyên qua mọi lần thử lại; 0 lượt có hơn 1 phiếu trên 120 lượt.

## Kế hoạch rollback

Giữ `baseline/product_v0/` làm bản dự phòng đóng băng. Nếu cổng ra `ROLLBACK` hoặc có sự cố sau phát hành: người phụ trách (B, giữ tag) trỏ import `product` về `baseline.product_v0`, hoặc `git revert` các commit `CP4:` rồi chạy lại `python run.py all`; mục tiêu dưới 10 phút. Đã diễn tập: chạy được `python run.py all` với cả hai bản trong cùng một lần (cột "bản v0" của kết quả).

## Quyết định cổng

- `results/cp5_readiness.json`: **READY** (G0–G7 đều đạt, `blocked` rỗng)
