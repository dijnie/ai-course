# Mục lục khoá học Lập trình với AI (CA03)

Khoá học này dạy cách lập trình cùng AI: từ hiểu LLM và viết prompt, giao việc cho coding agent, quản lý context, nối công cụ qua MCP, viết rule, đến dùng Claude Code với command, subagent và Spec Kit. Học lần lượt từ Bài 0 đến Bài 9.

Mọi bài học (file `.md`) nằm chung trong thư mục này. Đầu và cuối mỗi bài đều có thanh điều hướng **Bài trước / Mục lục / Bài tiếp**.

Vài điều cần biết trước khi học:

- Các demo trong bài được thực hiện trong nửa cuối năm 2025. Công cụ, model và giá thay đổi rất nhanh, nên những chỗ đã khác đi đều có khối **Lưu ý** nêu tình trạng tính đến tháng 11/2026.
- Bộ bài chưa có Bài 6 và Bài 7 (phần nhập môn Claude Code). Cách cài và đăng nhập Claude Code có ở Bài 0 và Bài 2, đủ để các bạn theo được Bài 8.
- Các prompt, lệnh và file cấu hình trong bài là ví dụ mẫu. Các bạn nên chỉnh theo dự án của mình thay vì chép nguyên.

Tài liệu đi kèm từng bài nằm trong `tai-lieu/<tên-bài>/transcript.txt`: bản ghi lời giảng gốc (tiếng Việt, có mốc thời gian) để tra cứu khi cần. Đây là phụ đề tự động nên có nhiều chỗ sai chữ và mất dấu.

| Bài | Chủ đề | Nội dung chính |
|---|---|---|
| 00 | [Giới thiệu khoá học và bức tranh công cụ AI cho lập trình viên](00-gioi-thieu-khoa-hoc.md) | Lộ trình khoá học, các nhóm công cụ AI coding, vì sao cùng một model mà mỗi công cụ chạy khác nhau, AI làm tốt gì và dở gì |
| 01 | [LLM và prompting cơ bản — token, context window, prompt và AI agent](01-llm-va-prompting-co-ban.md) | Cách LLM sinh token, temperature/top-p/top-k, thành phần của một prompt tốt, chatbot so với AI agent, thực hành LM Studio |
| 02 | [AI Agent cho lập trình — Cursor, Windsurf, Roo Code, Codex CLI và cách giao việc cho agent](02-ai-agent-cho-lap-trinh.md) | Agent khác chat ở đâu, vòng lặp agent và prompt caching, demo app chat gọi LM Studio, viết prompt khởi tạo cho landing page |
| 03 | [Context cơ bản cho dự án — master context, thư mục ai-doc và chia task](03-context-co-ban-cho-du-an.md) | Context engineering, tạo và bảo trì master context, tổ chức `ai-doc`, quy trình từ nghiên cứu giải pháp đến plan và chia task |
| 04 | [MCP — nối AI coding agent với tài liệu, database và công cụ bên ngoài](04-mcp-va-demo.md) | MCP là gì, cài Context7 vào Cursor, viết MCP server MySQL, Task Master, MCP cho Claude Desktop, an toàn và tiết kiệm context |
| 05 | [Kiến trúc code cho AI, Rules trong Cursor và demo AI agent, RAG trên n8n](05-rules-n8n-va-rag.md) | Kiến trúc hexagonal và chia file nhỏ cho AI, global rule và project rule, dựng AI agent trên n8n, RAG với Pinecone |
| 08 | [Claude Code nâng cao — slash command, subagent, Spec Kit và hooks](08-claude-code-commands-va-subagents.md) | Custom command, tối ưu context, subagent và hand-off, spec-driven development, hooks, demo sinh backend NestJS + MySQL qua MCP |
| 09 | [Tổng kết khoá học — làm POC bằng AI, Spec Kit và kinh nghiệm thực chiến](09-tong-ket-khoa-hoc.md) | POC trợ lý chăm sóc khách hàng, trọn quy trình Spec Kit, ba điều kiện để AI sửa được lỗi, memory và rule, chi phí token theo ngôn ngữ |
