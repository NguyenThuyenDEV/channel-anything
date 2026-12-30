# channel-anything

[English](README.md) | **Tiếng Việt**

**Đưa số liệu YouTube, TikTok hoặc Facebook cho AI. Nhận lại: video nào hiệu quả, nên làm gì tiếp, và video nào còn quá sớm để kết luận.**

Bốn skill cho người làm kênh nhỏ. Dùng được trong Claude Code, viết theo chuẩn mở [Agent Skills](https://agentskills.io/specification). Chỉ cần Python, không cần khoá API, script không gửi dữ liệu đi đâu.

![Bảng số liệu dựng từ dữ liệu mẫu](assets/dashboard.png)

*Ảnh do `report.py` tạo từ số liệu bịa trong [`examples/sample.csv`](examples/sample.csv).*

## Cài đặt

```bash
npx skills add NguyenThuyenDEV/channel-anything
```

hoặc gõ trong Claude Code:

```text
/plugin marketplace add NguyenThuyenDEV/channel-anything
/plugin install channel-anything@channel-anything
```

Không có Node hay git thì tải tệp zip ở [bản phát hành mới nhất](https://github.com/NguyenThuyenDEV/channel-anything/releases/latest), giải nén vào `~/.claude/skills`, rồi mở phiên mới.

## Rồi hỏi

```text
Đây là file mình tải từ YouTube Studio. Sao dạo này view tụt?
Xem thời gian xem trung bình của Shorts ở trang nào?
TikTok đang có xu hướng gì hợp với kênh nấu ăn?
Nên làm video gì tiếp? Dựa vào số của mình, đừng khuyên chung chung.
```

AI trả lời bằng tiếng Việt. Bản báo cáo do script in ra hiện vẫn là tiếng Anh.

## Có gì bên trong

| Skill | Trả lời câu hỏi |
|---|---|
| [`channel-dashboards`](skills/channel-dashboards/SKILL.md) | "Số này xem ở trang nào?" Có 28 đường dẫn, kèm cách bấm khi link hỏng |
| [`channel-report`](skills/channel-report/SKILL.md) | "Chuyện gì đã xảy ra, vì sao?" Đọc CSV hoặc số bạn dán vào, ra báo cáo và trang HTML |
| [`channel-trends`](skills/channel-trends/SKILL.md) | "Người ta đang tìm gì?" Chỉ chỗ xem xu hướng, tìm video vượt trội trong ngách |
| [`channel-next-video`](skills/channel-next-video/SKILL.md) | "Giờ làm gì?" Chọn chủ đề, câu mở đầu, tiêu đề, thử nghiệm nhỏ |

## Đọc được tệp nào

Tệp xuất từ nền tảng hoặc bảng bạn tự gõ. Chỉ bắt buộc có cột lượt xem.

- Tên cột tiếng Anh hoặc tiếng Việt, có dấu hay không dấu: `Số lượt xem`, `luot_xem`
- Ngăn bằng dấu phẩy, chấm phẩy hoặc tab (Excel tiếng Việt thường dùng chấm phẩy)
- Số kiểu `1.865`, `1,865`, `12,9 N`, `1,2 Tr`, `47,7%`
- Ngày kiểu `29 thg 12, 2026`, `29/12/2026`, `29/12`

Tên cột lạ thì thêm `--map "Tên cột của bạn=views"`. Ô nào không đọc được, báo cáo nói rõ ô đó chứ không đoán.

## Cách nó kết luận

- Video dưới **48 giờ** chỉ liệt kê, không chấm. Một reel của tụi mình có 73 lượt xem sau hai giờ, hôm sau khoảng 5.700.
- Video dưới **100 lượt xem** coi như chưa được phân phối, không tính vào so sánh.
- Chủ đề dưới **3 video** chỉ là chuyện lẻ, chưa phải quy luật.
- So với **trung vị của chính kênh bạn**, không so với kênh người khác.

Lời khuyên rút từ ba kênh nhỏ ở Việt Nam trong tháng 11 và 12/2026, mỗi nền tảng dưới 600 người theo dõi. Mẫu này hẹp: dùng để chọn thử nghiệm đầu tiên, đừng coi là luật.

## Chạy không cần AI

Cần Python 3.9 trở lên.

```bash
git clone https://github.com/NguyenThuyenDEV/channel-anything
cd channel-anything
python skills/channel-report/scripts/report.py examples/sample.csv --as-of 2026-12-29T21:00 --html dashboard.html
```

Với số của bạn thì bỏ `--as-of`. Thêm `--history history.csv` và chạy cùng giờ mỗi ngày để biết mỗi video tăng bao nhiêu.

## Giới hạn

- Không hứa lượt xem, người theo dõi hay thu nhập.
- Không đăng bài, không trả lời bình luận, không đăng nhập thay bạn.
- Link được mở tay trong tháng 12/2026. Máy kiểm mỗi ngày xem địa chỉ còn sống, nhưng không đăng nhập được nên có thể không biết khi một thẻ đổi chỗ.
- Tên cột tiếng Việt dựa theo trang trợ giúp của YouTube và bảng tự gõ. Tệp xuất của Meta và TikTok chưa xác nhận hết.
- Chưa có Instagram.

## Câu hỏi thường gặp

**Số liệu có bị gửi đi không?** Script không gửi gì. Còn khi dùng AI, nó đọc tệp và gửi phần đã đọc tới nhà cung cấp AI đó, giống mọi tệp bạn đưa cho nó.

**Có cần khoá API không?** Không. Bạn tự tải hoặc chép số.

**Nó bỏ qua một cột của tôi.** Cuối báo cáo có ghi tên cột. Dùng `--map`, và nhờ bạn [gửi dòng tiêu đề cột](https://github.com/NguyenThuyenDEV/channel-anything/issues/new/choose), đừng gửi số liệu.

Góp ý bằng tiếng Việt thoải mái. Nếu thấy có ích, một ngôi sao giúp người khác tìm ra repo này. Giấy phép MIT.
