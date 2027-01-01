# Kết quả nghiên cứu RunWitness

## Cập nhật Phase 2

[Báo cáo tiếng Việt](phase2-results.vi.md) và [bằng chứng GitHub thật](live-lab-results.md) thay thế trạng thái xác minh cũ. Phần sau lưu báo cáo v1 phục vụ đối chiếu.

Có hai cách để hiểu sai lịch sử chạy. Người điều tra có thể bỏ qua job chỉ xuất hiện ở lần đầu, hoặc xem việc chuẩn bị action là bằng chứng action đã chạy. [Thí nghiệm ban đầu](hypothesis-validation.md) kiểm tra từng khả năng. [Giao thức](experimental-protocol.md) cố định cách chấm trước khi đánh giá.

<!-- runwitness-benchmark -->
Trên 300 tình huống tổng hợp đủ bằng chứng trong tập giữ lại, precision đạt 100.00%, recall 100.00% và F1 100.00%, với 115 trường hợp không kết luận. Trên cả ba tập, tỷ lệ kết luận âm tính khi thiếu bằng chứng là 0/300 và số thay đổi phát hiện được so với mốc tin cậy là 100/100.

Trong nhóm trên, công cụ xác định đúng 160 ca có thực thi và 25 ca âm tính. Cả 115 lần từ chối kết luận đều thuộc nhóm âm tính. Khoảng Wilson 95% của precision và recall là 97,66–100%. Mẫu tổng hợp chưa đủ để chứng minh độ chính xác ngoài thực tế luôn vượt ngưỡng 99%. [Kết quả theo từng tập](../../benchmarks/release/summary.md)

## Khi thông tin bị che khuất

Trong 900 điều tra trên cả ba tập, có 530 ca thật sự chạy mã mô phỏng bị ảnh hưởng. RunWitness xác nhận 338 ca. Trong 192 ca dương tính chưa kết luận, 126 ca thiếu dữ liệu và 66 ca có bằng chứng xung đột. Ở nhóm 370 ca âm tính, công cụ trả lời đúng 59 ca và bỏ ngỏ 311 ca. Precision đạt 100%, recall 63,77%, F1 77,88%. Tỷ lệ đưa ra quyết định là 44,11%. Quy tắc từ chối kết luận dương tính khi thiếu căn cứ làm giảm recall toàn tập.

311 ca sai kỳ vọng về mức đầy đủ đều có job bị hủy. Dữ liệu sinh biết chính xác lịch kết thúc. Công cụ coi job bị hủy là tín hiệu có thể mất bước cuối. 136 ca trong số đó vẫn có bằng chứng dương tính, còn 175 ca âm tính không được kết luận. Các sai lệch được giữ trong [danh sách lỗi](../../benchmarks/release/failures.json).

## Vai trò của từng nguồn

* Tìm SHA ở lần chạy cuối bỏ sót 100/100 ca chạy lại một phần đã thiết kế. Khi xét toàn bộ lịch sử còn lại, phương pháp tra SHA tìm lại đủ 100 ca.
* Cách dùng dấu tải xuống để suy ra thực thi báo dương tính giả ở toàn bộ 100 ca bỏ qua bước chính. Bổ sung metadata bước rồi đối chiếu ranh giới thực thi làm số dương tính giả toàn bộ giảm từ 134 xuống 94 rồi 34.
* Theo dõi khoảng trống giúp A4 tránh 228 kết luận âm tính khi thiếu bằng chứng. Bộ máy đầy đủ B5 còn từ chối quyết định khi SHA mâu thuẫn. Các biến thể A0–A4 là bộ so sánh độc lập bằng Python. Đo B5 qua binary Go bao gồm nhập, ghi đĩa và kiểm chứng. [Số liệu từng biến thể](../../benchmarks/release/summary.md)
* Bộ kiểm chứng phát hiện 20/20 báo cáo bị sửa rồi cập nhật checksum cục bộ. Cần mốc tin cậy bên ngoài để nhận biết một bộ thay thế hoàn toàn nhất quán. Đo được 1.000/1.000 lần nhập lặp cho cùng kết quả.
* Xử lý 100.000 job ngoài mạng theo 100 lô mất 27,58 giây riêng cho kiểm chứng. [Số đo](../performance.md)

Đối chiếu mã nguồn và các phép thử matcher cho thấy nhiều công cụ đã có chức năng kiểm kê SHA lịch sử. Đóng góp ở đây là liên kết khai báo, setup, thời gian, bước và phạm vi quan sát để người khác kiểm tra lại. Xem [đối thủ](competitor-analysis.md), [tài liệu học thuật](literature-review.md), [giới hạn đóng góp](novelty-assessment.md) và [năm sự cố](incident-analysis.md).

**LIVE LAB: NOT RUN.** Việc so sánh trên log GitHub Actions thực và xác minh độc lập trên runner thật còn mở. Số liệu mô phỏng chỉ mô tả tập đã tạo. [Báo cáo nghiệm thu](../FINAL-ACCEPTANCE-REPORT.vi.md) · [Cách tái lập](../benchmark-reproduction.md)
