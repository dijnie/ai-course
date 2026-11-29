# Vibe Coding 2026

Khoá học dành cho người đã biết lập trình và muốn giao cho AI một phần công việc trên dự án thật. Các bạn bắt đầu bằng một model chạy trên máy, sau đó giao cho agent viết tính năng, đọc diff, chạy thử và quyết định thay đổi nào đủ tốt để đưa vào Git. Dự án Mini Social ở Bài 7–8 nối các kỹ năng đó lại, từ giao diện dùng dữ liệu mẫu đến backend có database riêng.

## Lộ trình 11 bài

| Bài | Chủ đề | Kết quả thực hành |
|---|---|---|
| 00 | [Chọn công cụ lập trình với AI](00-gioi-thieu-khoa-hoc.md) | Chọn công cụ cho một việc cụ thể, đọc hạn mức và ước tính chi phí gọi API. |
| 01 | [LLM và prompting cơ bản](01-llm-va-prompting-co-ban.md) | Chạy model trong LM Studio, thay đổi prompt và so sánh hai câu trả lời trên cùng một đầu vào. |
| 02 | [Giao việc cho coding agent](02-coding-agent-va-cach-giao-viec.md) | Dựng app chat gọi LM Studio và một landing page. Đọc diff và kiểm tra kết quả sau từng lần sửa. |
| 03 | [Context engineering cho dự án](03-context-engineering-cho-du-an.md) | Viết hướng dẫn cho agent đọc một repo có sẵn. Với dự án mới, tách kế hoạch thành các task có thể nghiệm thu. |
| 04 | [Nối agent với công cụ qua MCP](04-mcp-noi-agent-voi-cong-cu.md) | Tra tài liệu bằng Context7 và thử ba tool của MCP server MySQL bằng Inspector. |
| 05 | [Kiến trúc code và cách viết rule](05-kien-truc-code-va-rules.md) | Ghi quy ước của một module và dùng quy ước đó để tạo tài liệu OpenAPI. |
| 06 | [Trợ lý tự chủ với OpenClaw, Hermes Agent, Grok Bot và MausBot](06-tro-ly-ai-tu-chu-openclaw-hermes.md) | Nối OpenClaw với Telegram, thử trí nhớ qua hai phiên và đặt lịch nhận bản tổng hợp pull request. |
| 07 | [Claude Code cơ bản](07-claude-code-co-ban.md) | Dựng frontend Mini Social với chức năng đăng bài, thích bài và xem hồ sơ. Kiểm tra từng thao tác bằng dữ liệu mẫu. |
| 08 | [Skills, subagent và hooks trong Claude Code](08-claude-code-skills-subagent-hooks.md) | Mở rộng Mini Social, giao việc review cho subagent, rồi dựng backend NestJS kết nối MySQL. |
| 09 | [Spec-driven development với GitHub Spec Kit](09-spec-driven-development-voi-spec-kit.md) | Viết đặc tả cho trang flash sale và lần từ tiêu chí nghiệm thu đến task, code và kết quả chạy thử. |
| 10 | [Tổng kết qua POC trợ lý chăm sóc khách hàng](10-tong-ket-poc-va-kinh-nghiem.md) | Dựng bản thử nghiệm để nhân viên đối chiếu gợi ý với một tình huống đã xử lý và tự quyết định câu trả lời. |

## Cách học

Bắt đầu với Git, một editor và một thư mục thực hành. Bài 1 hướng dẫn chạy model cục bộ. Tới bài nào cần tài khoản, API key hoặc database, mục **Chuẩn bị** của bài đó ghi rõ. Khi tính chi phí cho dự án của mình, dùng số token đã đo và bảng giá của đúng model. Các ví dụ trong khoá lấy mốc tháng 11/2026.

Nếu đang làm trên repo có sẵn, các bạn có thể bắt đầu ở Bài 3 và thử giao cho agent một thay đổi nhỏ mà mình biết cách kiểm tra. Nếu muốn làm trọn Mini Social, hãy giữ lại repo sau Bài 7. Bài 8 dùng tiếp chính thư mục `frontend/`, kế hoạch trong `docs/social-plan.md` và rule trong `.claude/rules/frontend.md`. Bài 6 có thể học riêng sau khi đã hiểu tool calling, MCP và quyền truy cập.

Cuối khoá, chọn một tính năng nhỏ trong công việc của các bạn. Lưu yêu cầu ban đầu, commit triển khai và một tình huống chạy thử mà người khác có thể lặp lại. Ba thứ đó giúp các bạn giải thích được mình giao gì cho agent, agent đã sửa gì và dựa vào đâu để chấp nhận kết quả.
