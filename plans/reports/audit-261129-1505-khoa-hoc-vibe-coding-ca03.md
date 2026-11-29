# Báo cáo audit khoá học `vibe-coding/` (CA03)

Ngày: 29/11/2026. Phạm vi: 8 bài học được lọc từ 8 transcript trong `temp/` (khoảng 16 giờ giảng, 9.293 dòng phụ đề tự động).

## Kết quả

Tám bài học (tổng cộng 6.722 dòng) và file mục lục `README.md` đã nằm trong `vibe-coding/`. Lượt audit ghi nhận 314 phát hiện và đã sửa trực tiếp vào các bài; các bài tăng từ 5.386 lên 6.722 dòng. Các thay đổi chưa được commit.

Sau khi sửa, mọi liên kết nội bộ và liên kết giữa các bài đều trỏ tới heading hoặc file tồn tại, các khối code đóng mở đủ, không bài nào còn ký tự lỗi "�", và cả 41 sơ đồ mermaid đều qua được bộ phân tích cú pháp của thư viện mermaid. Chưa chạy lại lệnh cài đặt hay code mẫu nào trong bài, và chưa xem sơ đồ dưới dạng hình đã render.

## Cách làm

1. Giải mã transcript (HTML entity, xuống dòng CRLF) và đặt vào `vibe-coding/tai-lieu/<tên-bài>/transcript.txt`. File nguồn đã mất sẵn các nguyên âm có dấu thuộc bảng Latin-1 (hiện thành "�"); phần này không khôi phục được bằng máy, nên bản ghi chỉ dùng để tra cứu.
2. Tám agent Claude, mỗi agent đọc hết một transcript và viết một bài, chỉ dùng nội dung lời giảng.
3. Tám agent Claude khác, không biết gì về lượt viết, đối chiếu từng bài với transcript và với nguồn web (ưu tiên tài liệu chính thức), rồi sửa và bổ sung. Đây là một lượt audit cho mỗi bài, cùng một họ model với lượt viết; chưa có lượt kiểm chéo từ model của hãng khác.

## Phân bố phát hiện

| Bài | Số phát hiện | Dòng trước | Dòng sau | Điểm sửa đáng chú ý |
|---|---|---|---|---|
| 00 | 44 | 525 | 663 | Bảng giá và tình trạng 9 công cụ, lệnh cài Claude Code, tách quan điểm của giảng viên khỏi sự thật |
| 01 | 56 | 771 | 953 | Gán role và mixture of experts, temperature không điều khiển độ dài, mốc ra đời của agent |
| 02 | 29 | 638 | 877 | Lỗi CORS của LM Studio, khác biệt Tailwind v3 và v4, prompt caching |
| 03 | 33 | 757 | 902 | Context window 270k, cơ chế "cửa sổ trượt", `.cursorignore` không phải lớp bảo mật |
| 04 | 34 | 721 | 892 | Transport của MCP, cấu hình Context7 và Task Master, giới hạn 40 tool của Cursor, bảo mật |
| 05 | 43 | 816 | 958 | Chi phí embedding, đơn vị chunk size là ký tự, định dạng file rule của Cursor |
| 08 | 42 | 688 | 882 | Trường `model` của subagent, command gộp vào skills, cấu hình hooks, lệnh Spec Kit |
| 09 | 33 | 470 | 595 | Tên lệnh và cách cài Spec Kit, tên model của POC, RLHF |

Mỗi bài có thêm phần "Bài tập thực hành" và các khối "Cập nhật (11/2026)" (95 khối trong cả bộ) cho những công cụ, model, giá đã đổi kể từ lúc ghi hình.

## Đổi giọng văn sau audit

Sau lượt audit, cả tám bài được viết lại giọng văn cho giống khoá `bytebyteai/`: lời dạy trực tiếp, xưng "mình" và "các bạn", không còn tường thuật buổi học ("giảng viên", "buổi học", "ghi hình", "lời giảng" đều về 0). Các khối "Cập nhật (11/2026)" nhắc tới trong báo cáo này nay mang nhãn `> **Lưu ý:**`, mốc thời gian nằm trong câu. Các đoạn "lời giảng nói X, thực tế là Y" được gộp thành một lời giải thích đúng. Nội dung khối code và danh sách URL không đổi, trừ hai dòng comment trong code ở bài 02 và 03; 41 sơ đồ mermaid vẫn qua bộ phân tích cú pháp. Chưa có ai đọc soát lại toàn văn sau lượt đổi giọng này.

## Giới hạn cần biết

- **Prompt, lệnh và file cấu hình là dựng lại.** Transcript không bắt được nội dung màn hình, nên các prompt demo được dựng theo ý lời giảng, còn cấu hình và lệnh cài lấy từ tài liệu chính thức. Các bài đều ghi rõ chỗ nào là dựng lại hay minh hoạ.
- **Thiếu bài 6 và 7.** Không có transcript của hai buổi này. Bảng lộ trình module trong bài 0 theo lời giảng viên nên có thể không khớp số bài thực tế.
- **Một số chi tiết bị bỏ vì nghe không rõ**, ví dụ tên provider giá rẻ ở bài 0, giá DeepSeek, tên vài công cụ và model. Danh sách kèm mốc thời gian nằm trong phần chi tiết bên dưới.
- **Một số điểm không kiểm chứng được** từ nguồn chính thức (giá Genspark và Manus, hạn mức miễn phí của Antigravity CLI, vài con số thời ghi hình). Ở những chỗ này bài ghi rõ mức độ chắc chắn hoặc khuyên xem trang chính thức; từng bài có mục "không kiểm chứng được" bên dưới.
- **Vài nguồn chỉ đọc qua bản tóm tắt kết quả tìm kiếm** (bài 3 và 4), và hai khối JSON Context7 ở bài 4 nên được so lại với trang hướng dẫn của Context7 trước khi dùng.
- **Các khối cập nhật có hạn dùng.** Chúng phản ánh tình trạng ngày 29/11/2026; hai mốc ngừng dịch vụ được nhắc trong bài 9 rơi vào 30/11/2026.

## Chi tiết từng bài

### Audit Bài 0: Giới thiệu khoá học

File: `vibe-coding/00-gioi-thieu-khoa-hoc.md` (525 dòng trước, 663 dòng sau). Ngày kiểm tra nguồn: 2026-11-29. Transcript đã đọc hết (1024 dòng).

#### Bảng phát hiện

| # | Vị trí | Loại | Nội dung | Cách xử lý | Nguồn |
|---|---|---|---|---|---|
| 1 | Lưu ý đầu bài | Lỗi thời | Bài ghi "ghi hình khoảng năm 2025", quá mơ hồ. Các mốc trong transcript (GPT-5, giới hạn tuần của Claude 28/8/2025, khuyến mãi PayPal 3/9/2025, Warp Code) cho thấy khoảng tháng 8 tới 9/2025 | Sửa thành quý 3/2025, giải thích cơ chế khối Cập nhật | https://techcrunch.com/2025/07/28/anthropic-unveils-new-rate-limits-to-curb-claude-code-power-users/ ; PayPal Newsroom (mục 14) |
| 2 | Khoá học dành cho ai | Bỏ sót | Khoá 9 buổi, project kéo 1 tới 2 tháng vẫn được hỗ trợ (13:34) | Thêm một câu | Transcript |
| 3 | Khoá học dành cho ai | Bỏ sót | Cách học viên đang dùng AI (công cụ nội bộ + n8n, review PR tự động, Amazon Q với rule, gen code trong chat) có giá trị định vị người đọc (16:44 tới 37:42) | Thêm 5 gạch đầu dòng ẩn danh | Transcript |
| 4 | Lộ trình, sơ đồ mermaid và Tóm tắt | Hiểu sai transcript | Nút Bonus ghi "Gemini CLI, Codex, MCP". Transcript: bonus là Claude Code, Gemini CLI, Codex (11:18 tới 11:48); MCP là nội dung thế chỗ buổi hexagonal (10:47 tới 11:14) | Sửa nhãn nút và dòng tóm tắt | Transcript |
| 5 | Bức tranh công cụ | Bổ sung sư phạm | Bài dùng token, context window, agent, MCP, system prompt, credit mà không giải thích | Thêm mục con "Thuật ngữ dùng trong bài" (bảng 9 dòng) | Kiến thức nền |
| 6 | Warp | Lỗi thời | Free 150 AI request/tháng đã bỏ. 30/10/2025 ra gói Build 20 USD; trang giá hiện nay: Free không kèm AI hằng tháng, Build kèm 20 USD lượng dùng theo giá API | Thêm khối Cập nhật | https://www.warp.dev/pricing ; https://www.warp.dev/blog/warp-new-pricing-flexibility-byok |
| 7 | Warp | Bổ sung sư phạm | Prompt mẫu thiếu lời nhắc đọc lệnh trước khi chạy | Thêm một câu | - |
| 8 | Cursor | Sai kỹ thuật | "80 tới 100 prompt với 20 USD" là ước lượng của giảng viên, lệch với ước tính chính thức (khoảng 225 request Sonnet 4). Bài cũng thiếu mốc 16/6/2025 và chi tiết Sonnet tính 2 request ở chế độ cũ | Giữ số của giảng viên, thêm đoạn đối chiếu và lý do chênh | https://cursor.com/blog/june-2025-pricing |
| 9 | Cursor | Lỗi thời | Gói Pro 20 USD thành legacy; gói mới Plus 8, Premium 30, Super 100, Ultra 200 USD; quỹ dùng theo tuần | Thêm khối Cập nhật | https://cursor.com/docs/account/pricing |
| 10 | Windsurf | Lỗi thời | Windsurf đổi tên thành Devin Desktop (Cognition); Pro 20 USD, Max 200, Teams 80; hạn mức theo ngày và tuần thay cho 500 credit; trang giá không nhắc ưu đãi sinh viên | Thêm khối Cập nhật | https://devin.ai/desktop ; https://devin.ai/pricing |
| 11 | Trae | Sai kỹ thuật | Giá 6 USD (giảng viên) và 3 USD (học viên) đều không khớp giá niêm yết thời đó: Pro 10 USD, tháng đầu 3 USD (nguồn bên thứ ba) | Thêm đoạn làm rõ, ghi rõ là nguồn bên thứ ba | https://www.datacamp.com/tutorial/trae-ai (và các bài tổng hợp khác trong kết quả search) |
| 12 | Trae | Lỗi thời | Giá hiện nay: Free, Pro 20, Pro+ 60, Ultra 200 USD | Thêm khối Cập nhật | https://www.trae.ai/pricing |
| 13 | GitHub Copilot | Lỗi thời | Sinh viên chuyển sang gói Copilot Student (13/3/2026), đơn vị premium request thay bằng AI credit, chỉ có chế độ Auto | Thêm khối Cập nhật | https://docs.github.com/en/copilot/get-started/plans ; https://github.blog/changelog/2026-03-13-updates-to-github-copilot-for-students |
| 14 | Perplexity | Lỗi thời | Khuyến mãi PayPal: công bố 3/9/2025, chỉ cho người dùng Mỹ, hết hạn nhận 31/12/2025, tự gia hạn có phí. Hạn mức free 3 Pro Search/ngày vẫn đúng | Thêm khối Cập nhật | https://newsroom.paypal-corp.com/2025-09-03-Skip-the-Waitlist-PayPal-and-Venmo-Users-Offered-Early-Access-to-Perplexitys-New-Comet-Browser-with-Free-Perplexity-Pro-Subscription ; https://perplexity.ai/help-center/en/articles/11187416-which-perplexity-subscription-plan-is-right-for-you |
| 15 | Claude Code, bảng gói | Sai kỹ thuật | "Gói cơ bản" không phải tên chính thức; tên đúng là Pro | Thêm tên Pro vào bảng | https://claude.com/pricing |
| 16 | Claude Code, quota | Bổ sung sư phạm | Thiếu hai ý: quota không tính theo số prompt cố định mà theo token; quota dùng chung giữa chat Claude và Claude Code. Thêm mốc 28/8/2025 cho giới hạn tuần | Thêm đoạn giải thích; thêm mẹo tương ứng ở Lỗi thường gặp | https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan ; TechCrunch (mục 1) |
| 17 | Claude Code, quota | Lỗi thời | Gói cá nhân hiện nay: Free (không có Claude Code), Pro 20 (17 nếu trả năm), Max 100, Ultra 200 USD; usage credits tính theo giá API | Thêm khối Cập nhật | https://claude.com/pricing ; support article ở mục 16 |
| 18 | Claude Code trong VS Code | Bổ sung sư phạm | Ghi chú người viết không nghe rõ cú pháp nhắc file ("am vậy nè", 1:13:25). Tài liệu chính thức: gõ `@` kèm tên file hoặc thư mục | Bổ sung cú pháp `@` | https://code.claude.com/docs/en/vs-code |
| 19 | Claude Code trong VS Code | Lỗi thời | "Không kéo thả được": nay có Option+K / Alt+K chèn tham chiếu kèm số dòng và Shift+kéo file; tên extension là "Claude Code", cần VS Code 1.94+ | Thêm khối Cập nhật; chỉnh câu FAQ liên quan | https://code.claude.com/docs/en/vs-code |
| 20 | Demo đăng nhập, bước 1 | Bổ sung sư phạm | Bài ghi "transcript không ghi rõ lệnh cài" và bỏ trống (giải quyết ghi chú mục 3 của người viết) | Thêm lệnh cài chính thức (curl, PowerShell, npm) và bước kiểm tra `claude --version`; bước 2 ghi rõ chạy `claude` | https://code.claude.com/docs/en/setup |
| 21 | Demo đăng nhập | Lỗi thời | Extension nay kèm sẵn CLI cho khung chat, có màn hình Sign in riêng; `/cost` thành alias của `/usage`; kiểm tra phương thức đăng nhập bằng `/status`, chuyển bằng `/login` | Thêm khối Cập nhật ba ý; chỉnh mục Lỗi thường gặp, FAQ, Tóm tắt | https://code.claude.com/docs/en/vs-code ; https://code.claude.com/docs/en/commands ; https://code.claude.com/docs/en/costs ; https://code.claude.com/docs/en/authentication |
| 22 | Demo đăng nhập, Lưu ý | Bỏ sót (kỹ thuật) | Bẫy tính tiền phổ biến không được nhắc: biến môi trường `ANTHROPIC_API_KEY` khiến Claude Code dùng API key thay subscription | Thêm vào Lưu ý và Lỗi thường gặp | https://code.claude.com/docs/en/authentication |
| 23 | Demo đăng nhập, Lưu ý | Kiểm chứng (đúng) | "Claude Code không có bản dùng thử miễn phí": tài liệu ghi gói Free không kèm Claude Code | Giữ, thêm dẫn chứng | https://code.claude.com/docs/en/setup |
| 24 | Gemini CLI | Kiểm chứng (đúng) | 1000 request/ngày, Gemini 2.5 Pro, context 1 triệu token, đăng nhập Google cá nhân: khớp thông báo ra mắt 25/6/2025 (kèm 60 request/phút) | Giữ, thêm mốc và con số 60/phút | https://blog.google/technology/developers/introducing-gemini-cli-open-source-ai-agent/ |
| 25 | Gemini CLI | Lỗi thời | Từ 18/6/2026 Gemini CLI ngừng phục vụ người dùng miễn phí và AI Pro/Ultra, thay bằng Antigravity CLI; chỉ còn qua API key trả tiền hoặc giấy phép doanh nghiệp. Context 1 triệu token không còn riêng của Gemini (Claude 4.6+ cũng có) | Thêm khối Cập nhật; sửa mục Chuẩn bị, mẹo tiết kiệm, FAQ sinh viên | https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/ ; https://geminicli.com/docs/resources/quota-and-pricing/ ; https://platform.claude.com/docs/en/about-claude/pricing |
| 26 | Gemini CLI | Sai kỹ thuật (nhận định) | "Anthropic train model riêng cho code" là đơn giản hoá; Claude là model đa dụng | Giữ ý, ghi rõ là cảm nhận, thêm góc nhìn cân bằng | - |
| 27 | Gemini CLI | Bỏ sót | Mẹo của học viên: cho AI quét codebase cũ rồi tự sinh rule, về sau code dựa trên rule (24:03 tới 24:23) | Thêm đoạn và prompt mẫu (ghi rõ dựng lại) | Transcript |
| 28 | Codex | Lỗi thời | Codex đi kèm các gói ChatGPT (Free, Go 8, Plus 20, Pro từ 100 USD), không buộc dùng API key; model đã sang GPT-6 nên so sánh GPT-5 chỉ còn giá trị lịch sử | Thêm khối Cập nhật | https://developers.openai.com/codex/pricing (chuyển hướng tới learn.chatgpt.com/docs/pricing) |
| 29 | Vì sao cùng model khác kết quả, yếu tố 3 | Sai kỹ thuật (nhận định) | Cơ chế "bước điều phối bóp thinking" và "Cursor siết model" là suy đoán, không có nguồn; tài liệu Cursor nói request không bị hạ chất lượng hay tốc độ | Giữ nội dung, thêm đoạn tách phần chắc chắn và phần suy đoán, dẫn tới bài tập tự kiểm chứng | https://cursor.com/docs/account/pricing |
| 30 | Các đường API | Bổ sung sư phạm | Giá 3/15 USD không có ví dụ quy đổi nên người mới không hình dung được | Thêm ví dụ tính tiền một lượt agent và lý do subscription lợi hơn | https://platform.claude.com/docs/en/about-claude/pricing |
| 31 | Các đường API | Lỗi thời | Sonnet 4 đã ngừng trên API Anthropic; Sonnet 4.5/4.6 vẫn 3/15, Sonnet 5 và 5.5 là 2/10 USD; tokenizer mới sinh nhiều hơn khoảng 30% token | Thêm khối Cập nhật | https://platform.claude.com/docs/en/about-claude/pricing |
| 32 | Các đường API, Bedrock | Kiểm chứng (đúng) | Giảng viên nói "nếu nhớ không lầm": AWS xác nhận nội dung không dùng để train và không chia sẻ cho hãng model | Thêm dẫn chứng | https://aws.amazon.com/bedrock/faqs/ |
| 33 | Các đường API, OpenRouter | Bỏ sót (kỹ thuật) | "Nạp tiền một chỗ" nhưng không nhắc phí: 5,5% (tối thiểu 0,80 USD) mỗi lần nạp, không cộng giá model | Thêm một câu | https://openrouter.ai/docs/faq |
| 34 | Các đường API, provider trung gian | Bổ sung sư phạm | Rủi ro dữ liệu nêu chung chung | Thêm một câu cụ thể: không gửi code công ty, dữ liệu khách hàng, secret | - |
| 35 | Các đường API, Amazon Q | Lỗi thời | Plugin IDE của Amazon Q Developer ngừng hỗ trợ 30/4/2027, thay bằng Kiro | Thêm khối Cập nhật | https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/q-developer-ide-end-of-support.html |
| 36 | Chọn công cụ theo túi tiền | Lỗi thời | Bảng tổng hợp giá gần như đổi toàn bộ; lời khuyên "tranh thủ công cụ free" không còn áp dụng nguyên văn | Thêm khối Cập nhật có bảng tình trạng 9 công cụ và hệ quả với lời khuyên | Các nguồn ở mục 6, 9, 10, 12, 13, 14, 17, 25, 28 |
| 37 | AI làm dở: Figma | Lỗi thời | Figma có MCP server chính thức cấp variable, component, layout cho agent; không cam kết khớp tuyệt đối | Thêm khối Cập nhật, giữ nhận định gốc | https://developers.figma.com/docs/figma-mcp-server/ |
| 38 | AI làm dở: Figma | Bổ sung sư phạm | "70%" trình bày như số đo; thiếu cách làm khi vẫn phải code theo Figma | Ghi rõ là ước lượng, thêm quy trình đối chiếu | - |
| 39 | AI làm dở: suy luận, giới hạn | Sai kỹ thuật (nhận định) | "AI chỉ sao chép và trộn", "thinking không phải suy luận", "AI đã chạm giới hạn" là quan điểm còn tranh cãi (ghi chú mục 4 của người viết) | Giữ, tách lời khuyên thực hành khỏi quan điểm, thêm góc nhìn cân bằng | - |
| 40 | AI làm dở: giới hạn | Lỗi thời | Từ lúc ghi hình các hãng vẫn ra nhiều thế hệ model mới (Claude tới Opus 5.5 và Fable, GPT-6, Gemini 4) | Thêm khối Cập nhật, nói rõ bài không kiểm chứng mức cải thiện | https://platform.claude.com/docs/en/about-claude/pricing ; Codex pricing ; geminicli.com (mục 25) |
| 41 | Việc cần làm trước buổi sau | Bổ sung sư phạm | "Cài LM Studio" và "tải Gemma 3 1B" không có bước làm | Thêm nơi tải, yêu cầu hệ thống, lệnh `lms get google/gemma-3-1B-it-QAT`, bước kiểm tra | https://lmstudio.ai/docs/app/system-requirements ; https://lmstudio.ai/models/google/gemma-3-1b |
| 42 | Trước Tóm tắt | Hình thức | Bài chưa có phần Bài tập thực hành | Thêm 5 bài tập có tiêu chí đạt, cập nhật Mục lục | - |
| 43 | Chuẩn bị | Lỗi thời | "Tài khoản Gmail để thử Gemini CLI" không còn làm được | Sửa câu, trỏ tới khối cập nhật | Mục 25 |
| 44 | Tóm tắt | Hình thức | Tóm tắt chưa phản ánh các thay đổi ở trên | Thêm dòng "Tình trạng 11/2026", chỉnh dòng Claude Code và dòng AI giỏi/dở | - |

Kiểm tra hình thức sau khi sửa: 20 liên kết nội bộ đều khớp heading; 22 dấu mở/đóng khối code (11 khối, trong đó 5 mermaid) cân đối; không còn ký tự "�"; không có tên riêng học viên hay giảng viên; thanh điều hướng đầu và cuối bài giữ nguyên; cú pháp mermaid không đổi ngoài một nhãn nút.

#### Ghi chú của người viết đã giải quyết

- Lệnh cài Claude Code và cú pháp nhắc file `@`: lấy từ tài liệu chính thức (mục 18, 20).
- `/cost` hay `/status`: transcript khớp với `/cost` thời đó; hiện `/cost` là alias của `/usage`, `/status` xem phương thức đăng nhập (mục 21).
- Tên gói "cơ bản" và việc gói 20 USD dùng được Claude Code: xác nhận là Pro, vẫn kèm Claude Code (mục 15, 17).
- Nhận định về Bedrock: xác nhận (mục 32).
- Giá Trae 6 hay 3 USD: làm rõ theo nguồn bên thứ ba (mục 11).
- Các nhận định quan điểm ở mục 4 của ghi chú: đã gắn nhãn và thêm cân bằng (mục 26, 29, 39).

#### Những điểm không kiểm chứng được

1. **Tên provider trung gian giá rẻ** (transcript nghe như "zscale.io", "J scale"): không xác định được, bài vẫn không nêu tên. Tỷ giá 8.000 đồng một credit và giải thích nguồn credit là lời giảng viên, không có nguồn.
2. **Windsurf tại thời điểm ghi hình:** Claude 4 tốn 2 credit mỗi request và giá sinh viên khoảng 6 USD. Trang giá cũ không còn (chuyển hướng về devin.ai). Ngày đổi tên 2/6/2026 và việc Pro tăng lên 20 USD từ 19/3/2026 chỉ thấy ở nguồn bên thứ ba nên không đưa vào bài.
3. **Giá Trae thời ghi hình** (Pro 10 USD, tháng đầu 3 USD): chỉ có nguồn bên thứ ba; bài đã ghi rõ điều này.
4. **Copilot gói sinh viên 300 premium request/tháng** thời ghi hình: lời học viên, khớp với nguồn bên thứ ba nhưng chưa đối chiếu được bản tài liệu chính thức của thời đó. Lượng AI credit hiện nay của Copilot Student không được tài liệu nêu (một thảo luận cộng đồng nói 200). Thông tin GitHub tạm dừng đăng ký mới các gói cá nhân từ 20/4/2026 chỉ thấy qua kết quả search, không đưa vào bài.
5. **Con số "15 tới 25 prompt mỗi 5 tiếng" của gói Pro:** Anthropic hiện không công bố số prompt; không tìm lại được bản trợ giúp cũ có khoảng ước tính.
6. **Warp free 150 AI request/tháng** thời ghi hình: khớp với trí nhớ chung và với con số 150 credit trong bài thông báo 30/10/2025, nhưng không lấy được bản lưu của trang giá tháng 8 tới 9/2025.
7. **Antigravity CLI có miễn phí không và hạn mức bao nhiêu:** thông báo của Google không nêu; các nguồn bên thứ ba mâu thuẫn nhau. Bài khuyên xem trang chính thức.
8. **Kích thước 771 MB và mức RAM 1.5 GB của Gemma 3 1B:** trang LM Studio chỉ ghi bộ nhớ tối thiểu 755 MB; hai con số trong bài là lời giảng viên đọc từ màn hình, hợp lý nhưng không đối chiếu được chính xác.
9. **So sánh chất lượng** (Claude Code 10 điểm, Cursor 7, Gemini 9; GPT-5 gen giao diện hiện đại hơn; Windsurf hợp frontend; Trae kém xa về agent): đánh giá chủ quan, không kiểm chứng được và đã lỗi thời theo model.
10. **Cơ chế nội bộ "bước điều phối" bỏ qua thinking** ở các nền tảng subscription: không có tài liệu công khai xác nhận hay bác bỏ cho từng sản phẩm.
11. **Bài thông báo của AWS về Amazon Q** (blog DevOps) không tải được nội dung; ngày 30/4/2027 lấy từ trang tài liệu AWS. Ngày ngừng nhận đăng ký mới (15/5/2026) chỉ thấy qua kết quả search nên không đưa vào bài.
12. **Thứ tự module trong bảng lộ trình:** transcript mô tả lộn xộn và giảng viên nói website chưa cập nhật; số module có thể không khớp với các bài 01 tới 09 thực tế (thư mục hiện thiếu bài 06, 07). Không sửa vì không có nguồn đối chiếu.

### Audit bài 1 — LLM và prompting cơ bản

- Bài: `vibe-coding/01-llm-va-prompting-co-ban.md`
- Ngày audit: 2026-11-29. Số dòng: 771 trước, 953 sau.
- Đã đọc hết transcript (1.343 dòng) và ghi chú của người viết.
- Thời điểm ghi hình suy ra: khoảng tháng 9/2025 (Spec Kit ra 2/9/2025, còn Claude Sonnet 4 và Opus 4.1, GPT-5, sự kiện Apple). Bài ghi "khoảng quý 3 năm 2025".

#### Bảng phát hiện

Loại: BS = bỏ sót, HS = hiểu sai transcript, KT = sai kỹ thuật (hoặc quan điểm cần cân bằng), LT = lỗi thời, SP = bổ sung sư phạm, HT = hình thức.

| # | Vị trí trong bài | Loại | Nội dung | Cách xử lý | Nguồn |
|---|---|---|---|---|---|
| 1 | Token và context window > Tokenization, bước 3 | HS | Bài ghi "dấu phẩy là một token". Transcript 10:37 nói "phẩy S là một token", tức phần `'s` trong "OpenAI's" (đoạn mẫu trên trang tokenizer) | Sửa thành phần "'s" | transcript 10:27–10:42 |
| 2 | Prompt cho công việc lập trình > Thêm tính năng | HS | Chi tiết "(thêm vào component nào, tìm theo trường nào)" không có trong lời giảng (30:35–30:56 chỉ nói "cho nó biết structure ở đây thế nào") | Bỏ chi tiết suy diễn, thay bằng một prompt ví dụ ghi rõ là minh hoạ | transcript 30:35–30:56 |
| 3 | Sider > YouTube | HS | "video 30 phút còn 2 phút": transcript 2:01:31 nói lộn xộn "30 phút hay 2 phút gì đó" | Viết lại không nêu con số chắc chắn | transcript 2:01:23–2:01:40 |
| 4 | Thực hành > Thử nghiệm 2; FAQ | BS | Giảng viên trả lời lớp rằng thinking có tính vào context window (1:06:07–1:06:13). Câu hỏi không được ghi âm, suy từ ngữ cảnh | Thêm đoạn giải thích trong thử nghiệm 2 và một mục FAQ | transcript 1:06:07; https://platform.claude.com/docs/en/build-with-claude/context-windows |
| 5 | Thực hành > Thử nghiệm 2 | BS | Model tuân thủ ràng buộc "single page" (1:04:17) | Thêm một câu vào bước 2 | transcript 1:04:17 |
| 6 | Thực hành > Thử nghiệm 3 | BS | Giảng viên thử dặn model "đừng thinking" (1:20:38), không rõ kết quả | Thêm cách chính thức của Qwen3: `/no_think`, `/think`, kèm ví dụ; thêm mẹo vào mục Lỗi thường gặp | https://huggingface.co/Qwen/Qwen3-4B |
| 7 | Ba tham số > Temperature | BS | Thuật ngữ deterministic (13:03) | Thêm vào gạch đầu dòng | transcript 13:03 |
| 8 | Token và context window > Context window | BS | Lời giảng "vượt context thì model dừng" (9:16, 11:47) bị bỏ vì mâu thuẫn với phần sau | Đưa lại và hoà giải: hành vi tuỳ ứng dụng (API báo lỗi hoặc dừng, chat bỏ lượt cũ, agent tóm tắt) | https://platform.claude.com/docs/en/build-with-claude/context-windows |
| 9 | Perplexity > Tìm kiếm có nguồn, bước 6 | BS | Kết quả demo: mục "community consensus" đánh giá Claude Code hơn Gemini CLI; giảng viên nhận xét Gemini CLI mới ra (1:39:29–1:39:48) | Thêm, ghi rõ là ý kiến cộng đồng tại thời điểm đó | transcript 1:39:29 |
| 10 | Perplexity > Tasks | BS | Ví dụ task "market forecast weekly", mô tả ba bước (1:54:30–1:55:03) | Thêm một câu | transcript 1:54:30 |
| 11 | Sider | BS | Model sinh ảnh "Nano … free" (1:59:12) | Thêm, ghi rõ "nhiều khả năng là Nano Banana" | transcript 1:59:12 |
| 12 | Demo bot sinh ảnh, bước 3 | BS | Model chat trong LM Studio không sinh được ảnh (1:16:47) nên mới phải sang công cụ khác | Thêm một câu | transcript 1:16:43–1:16:55 |
| 13 | Gán vai trò cho model | KT | Giảng viên: gán role giúp model MoE "chuyển hướng tới expert chuyên lĩnh vực". Sai: router chọn expert theo từng token ở từng lớp, expert không chia theo lĩnh vực | Giữ ý chính (role xác định ngữ cảnh nhanh), giữ cách giải thích "không gian vector" kèm diễn giải dễ hiểu, sửa cách giải thích MoE, thêm góc nhìn "role không thay việc nói rõ yêu cầu" | https://huggingface.co/blog/moe ; https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices |
| 14 | Từ chatbot đến AI agent | KT | "Khái niệm AI agent ra đời từ tháng 1/2025". Sai: Auto-GPT 2023, Devin 3/2024, computer use 10/2024 | Trả lại nguyên lời giảng viên rồi sửa: 2025 là lúc agent phổ biến, không phải lúc ra đời | https://www.anthropic.com/news/3-5-models-and-computer-use (22/10/2024); các mốc khác xem mục không kiểm chứng |
| 15 | Ba tham số > Temperature, sau bảng | KT | "Temperature cao làm câu trả lời dài hơn". Temperature không điều khiển độ dài | Giữ bảng slide, thêm đoạn giải thích và cách điều khiển độ dài đúng | kiến thức cơ chế sampling; không có URL riêng |
| 16 | Ba tham số > Temperature, Cách chọn | KT | "Temperature 0 thì lần nào cũng y như nhau" và "code thì đặt 0 hoặc 0.1" bị hiểu thành quy tắc tuyệt đối | Thêm hai lưu ý: ổn định không có nghĩa là đúng, `temperature = 0` không bảo đảm output giống hệt; khuyến nghị tuỳ model (Qwen3: 0.6, không greedy) | https://platform.claude.com/docs/en/models/opus-5-5/migration-guide ; https://huggingface.co/Qwen/Qwen3-4B |
| 17 | Ba tham số > Top-p | KT | "Top-p thấp thì thiên về sự thật" | Giữ lời giảng viên, thêm: chỉ ít đa dạng hơn, không kiểm tra đúng sai | kiến thức cơ chế sampling |
| 18 | Ba tham số > Dùng tham số nào | KT | "Dùng top-k thì không dùng top-p" trình bày như quy tắc | Ghi rõ là kinh nghiệm cho người mới; về cơ chế dùng chung được, có nhà phát hành khuyến nghị cả ba | https://huggingface.co/Qwen/Qwen3-4B |
| 19 | Prompt engineering > structure | KT | "Theo nghiên cứu gần đây model không cần structure, structure chỉ cho người đọc" | Giữ ý (đúng với prompt ngắn), thêm: prompt dài và trộn nhiều loại nội dung thì cấu trúc giúp cả model (thẻ XML) | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices |
| 20 | LLM hoạt động thế nào | KT | "Mục tiêu đầu tiên của LLM là dịch" | Thêm đoạn làm rõ: dịch máy là bài toán thử nghiệm của bài báo Transformer (2017), GPT học đoán văn bản tiếp theo | https://arxiv.org/abs/1706.03762 (kiến thức nền, không fetch lại) |
| 21 | Token và context window > Tokenization | KT | "Một token xấp xỉ một chữ" áp cho tiếng Việt là không chắc | Thêm quy tắc ước lượng của OpenAI và lưu ý ngôn ngữ khác | https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them |
| 22 | Tool hoạt động thế nào | KT | Bài để người đọc hiểu là model tự gọi API và tool luôn mô tả bằng văn xuôi trong system prompt | Thêm: model chỉ sinh lời gọi, ứng dụng thực thi; tool khai báo bằng JSON Schema, kèm ví dụ `get_weather` | https://developers.openai.com/api/docs/guides/function-calling |
| 23 | Mỗi agent một nhiệm vụ | KT | "System prompt gửi lại mỗi lượt nên tốn tiền" thiếu prompt caching; "hệ thống phải nhiều agent" là quan điểm | Ghi rõ là quan điểm, thêm hai ý cân bằng: nhiều agent không tự động tốt hơn; prompt caching (đọc cache khoảng 0,1 lần giá input) và nạp tool khi cần | https://platform.claude.com/docs/en/build-with-claude/prompt-caching ; https://code.claude.com/docs/en/how-claude-code-works |
| 24 | Context window khi agent làm việc | KT | Mô tả compaction là bản đơn giản hoá | Thêm cơ chế thật của Claude Code (auto-compact, `/compact`, `/context`, `CLAUDE.md`) và khái niệm context rot | https://code.claude.com/docs/en/how-claude-code-works ; https://platform.claude.com/docs/en/build-with-claude/context-windows |
| 25 | Thực hành > Thử nghiệm 2 | KT | Giải thích 115% là "cửa sổ đã trượt" phụ thuộc thiết lập của LM Studio | Ghi rõ đây là cách giảng viên giải thích, hành vi tuỳ thiết lập tràn context | không tìm được tài liệu chính thức (xem cuối file) |
| 26 | Demo bot sinh ảnh, phần rút ra | KT | "Training bot trên GPT chỉ là system prompt" | Thêm: custom GPT gồm instructions, knowledge, actions; không có huấn luyện lại | https://help.openai.com/en/articles/8554397-creating-a-gpt |
| 27 | Đừng chạy theo thị trường | KT | "Model đang tới giới hạn, xêm xêm nhau" là quan điểm | Tách hai vế: vế đầu ghi là quan điểm 2025 còn tranh luận, vế sau (cách prompt quyết định) giữ nguyên | quan điểm, không có nguồn định lượng |
| 28 | LLM hoạt động thế nào | LT | GPT-4, GPT-5 "nổi tiếng nhất" | Thêm khối cập nhật: GPT-4o, GPT-4.1 gỡ khỏi ChatGPT 13/2/2026; dòng GPT-6; API GPT-6.2 Astra/Sol 17/11/2026 | https://help.openai.com/en/articles/9624314-model-release-notes |
| 29 | Token và context window > Context window | LT | "1M token như Gemini" | Khối cập nhật: Claude hiện hành và Gemini 4 đều 1M | https://platform.claude.com/docs/en/about-claude/models/overview ; https://ai.google.dev/gemini-api/docs/models |
| 30 | Ba tham số > Temperature | LT | Model đời mới không cho chỉnh sampling | Khối cập nhật: Anthropic yêu cầu bỏ `temperature`, `top_p`, `top_k` (lỗi 400 trên Sonnet 5, Opus 5.5); OpenAI GPT-5 theo phản ánh trên diễn đàn | https://platform.claude.com/docs/en/models/opus-5-5/migration-guide ; https://community.openai.com/t/gpt-5-models-temperature/1337957 |
| 31 | Prompt cho công việc lập trình | LT | "Claude 3.7, Claude 4" là model mạnh | Khối cập nhật: Sonnet 4, Opus 4, Opus 4.1 retired; dòng hiện hành Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5 | https://platform.claude.com/docs/en/about-claude/models/overview |
| 32 | Thực hành > Cài LM Studio và tải model | LT | Gemma 3 1B, Qwen3 4B | Khối cập nhật: Gemma 4 (4/2026), bản nhỏ context 128K | https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/ ; https://ai.google.dev/gemma/docs/core/model_card_4 |
| 33 | Demo bot sinh ảnh | LT | FLUX 1.1 Pro | Khối cập nhật: FLUX.2 từ 11/2025 | https://bfl.ai/blog/flux-2 |
| 34 | Perplexity (đoạn mở đầu) | LT | Hạn mức miễn phí, model, vị trí nút là theo thời điểm | Thêm câu dặn đối chiếu giao diện hiện tại | xem mục không kiểm chứng |
| 35 | Perplexity > Spaces | LT | Spaces nay là Projects | Khối cập nhật: instructions tối đa 8.000 ký tự, 10.000 file, 5 GB | https://www.perplexity.ai/help-center/en/articles/10352961-what-are-spaces |
| 36 | Perplexity > Tasks | LT | Tasks đã được thay bằng Automations | Khối cập nhật: vị trí, nhịp chạy, thông báo, dùng credit | https://www.perplexity.ai/help-center/en/articles/11521526-perplexity-tasks |
| 37 | Spec Kit | LT | Cách cài và tên lệnh đã đổi | Thêm lệnh gốc thời điểm ghi hình (`uvx …`, `/specify`, `/plan`, `/tasks`) và khối cập nhật: `uv tool install specify-cli`, `specify init my-project --integration claude`, `/speckit-*`, thêm constitution và converge | https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/ ; https://github.com/github/spec-kit ; https://github.github.io/spec-kit/integrations/claude.html |
| 38 | Spec Kit > Bước 3 | LT | Claude Opus 4.1 | Khối cập nhật: đã retired | https://platform.claude.com/docs/en/about-claude/models/overview |
| 39 | Sider | LT | Tính năng, model sinh ảnh | Khối cập nhật: không kiểm chứng được từng tính năng, khuyên xem trang chính thức; dòng Nano Banana có nhiều thế hệ | https://ai.google.dev/gemini-api/docs/models |
| 40 | Thế mạnh của từng nhà cung cấp | LT | Định vị hãng; Gemini 2.5 Pro | Khối cập nhật: 1M không còn riêng Google; Gemini 2.5 Pro deprecated, chuyển hướng từ 1/12/2026; context rot vẫn đúng | https://ai.google.dev/gemini-api/docs/models ; https://platform.claude.com/docs/en/build-with-claude/context-windows |
| 41 | Đừng chạy theo thị trường | LT | "Gemini CLI đang miễn phí" | Khối cập nhật: từ 18/6/2026 chuyển sang Antigravity CLI | https://github.com/google-gemini/gemini-cli ; https://developers.google.com/gemini-code-assist/resources/faqs |
| 42 | Chuẩn bị; Thực hành > Cài LM Studio và tải model | SP | Bài không có bước cài LM Studio và yêu cầu cấu hình | Thêm ba bước cài, tải, load và yêu cầu hệ thống | https://lmstudio.ai/docs/app/basics ; https://lmstudio.ai/docs/app/system-requirements |
| 43 | Dự đoán token tiếp theo | SP | Thiếu cầu nối giữa "bảng xác suất" và ba tham số | Thêm đoạn: model bốc ngẫu nhiên theo xác suất, tham số là núm điều khiển | kiến thức cơ chế |
| 44 | Tokenization | SP | "Tìm trang tokenizer" không có địa chỉ | Thêm URL; thêm ý model khác nhau đếm khác nhau | https://platform.openai.com/tokenizer |
| 45 | Các thành phần của prompt tốt | SP | Few-shot chỉ có tên, không có ví dụ | Thêm ví dụ phân loại phản hồi và gợi ý 3–5 ví dụ | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices |
| 46 | Thêm tính năng vào code có sẵn | SP | Không có prompt "tốt" cụ thể | Thêm prompt minh hoạ (ghi rõ không có trên slide) | — |
| 47 | Tool hoạt động thế nào | SP | Thiếu hình dung về khai báo tool thật | Thêm khối JSON `get_weather` | https://developers.openai.com/api/docs/guides/function-calling |
| 48 | Context window khi agent làm việc | SP | Thiếu việc người dùng nên làm gì | Thêm ba thói quen: việc nhỏ, phiên mới, ghi ra file | https://code.claude.com/docs/en/how-claude-code-works |
| 49 | Cài LM Studio và tải model | SP | Quantization và runtime giải thích mỏng | Thêm ký hiệu `Q4_K_M`, `Q8_0`, đánh đổi dung lượng, GGUF cho Windows và Linux | kiến thức chung, xem mục không kiểm chứng |
| 50 | Gán vai trò cho model | SP | "Khoanh vùng không gian vector" khó hiểu với người mới | Thêm diễn giải bằng xác suất chữ đi sau | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices |
| 51 | Lỗi thường gặp; FAQ; Tóm tắt | SP | Chưa phản ánh các điểm mới | Thêm hai gạch đầu dòng lỗi và mẹo, một FAQ, chỉnh bốn gạch đầu dòng tóm tắt | — |
| 52 | Bài tập thực hành (mới) | SP | Bài chưa có bài tập | Thêm năm bài tập ngay trước Tóm tắt | — |
| 53 | Chuẩn bị | SP | "khoảng năm 2025" quá rộng | Sửa thành "khoảng quý 3 năm 2025" | suy từ transcript |
| 54 | Mục lục | HT | Thiếu mục Bài tập thực hành | Đã thêm; 18 mục khớp 18 heading cấp 2 | — |
| 55 | Thực hành > heading cấp 3 | HT | "Chọn và tải model" đổi thành "Cài LM Studio và tải model" do thêm bước cài | Heading cấp 3, không nằm trong mục lục, không có liên kết nào trỏ tới | — |
| 56 | Toàn bài | HT | Kiểm tra hình thức | Không có ký tự U+FFFD; không có tên học viên hay tên giảng viên; 56 dòng fence (chẵn) cộng 2 fence trong blockquote; 5 khối mermaid không bị sửa, đã đọc lại cú pháp; mọi liên kết `#anchor` khớp heading; thanh điều hướng đầu và cuối giữ nguyên | script kiểm tra cục bộ |

#### Số phát hiện theo loại

| Loại | Số lượng |
|---|---|
| Bỏ sót | 9 |
| Hiểu sai transcript | 3 |
| Sai kỹ thuật / quan điểm cần cân bằng | 15 |
| Lỗi thời | 14 |
| Bổ sung sư phạm | 12 |
| Hình thức | 3 |
| Tổng | 56 |

#### Các mục trong ghi chú người viết đã giải quyết

- 1:07:29 MoE: đã sửa (mục 13).
- 36:04 agent 1/2025: đã sửa (mục 14).
- 13:11 temperature và độ dài: đã sửa (mục 15).
- 23:22 structure: đã sửa (mục 19).
- 14:03 temperature cho reasoning: gộp vào khối cập nhật mục 30.
- 16:21, 18:19: mục 17, 18.
- 40:00 prompt caching, 45:18 multi-agent: mục 23.
- 51:19 compaction, 1:05:02 LM Studio 115%: mục 24, 25.
- 1:13:52 custom GPT: mục 26.
- 9:16 và 11:47 "vượt thì dừng": mục 8.
- 1:43:15 tên slash command Spec Kit: xác nhận `/specify`, `/plan`, `/tasks` tại thời điểm đó (mục 37).
- 1:20:38 "đừng thinking": mục 6.
- 2:07:33 định vị hãng, 2:08:40 Gemini CLI: mục 40, 41.
- 10:37 "phẩy S": người viết không ghi nhận, đã sửa (mục 1).

#### Những điểm không kiểm chứng được

1. **Thiết lập xử lý tràn context của LM Studio** (rolling window, truncate middle, stop at limit): chỉ tìm thấy nguồn bên thứ ba, các nguồn mâu thuẫn về mặc định; tài liệu chính thức không có trang nào nêu. Bài chỉ nói "tuỳ thiết lập", không nêu tên tuỳ chọn.
2. **OpenAI GPT-5 từ chối `temperature`, `top_p`**: chỉ có nguồn diễn đàn cộng đồng của OpenAI, chưa tìm được trang tài liệu chính thức nêu rõ. Bài đã ghi là "lập trình viên trên diễn đàn chính thức ghi nhận".
3. **Mốc lịch sử agent**: chỉ mốc computer use (22/10/2024) được xác nhận từ nguồn sơ cấp. Auto-GPT (2023), Devin (3/2024) lấy từ nguồn thứ cấp; việc Claude Code, Codex, Gemini CLI phổ biến trong 2025 là kiến thức nền.
4. **"Nghiên cứu gần đây" về việc model không cần structure**: không xác định được giảng viên nhắc nghiên cứu nào; chưa tìm riêng.
5. **Perplexity**: số lượt Pro Search miễn phí ("khoảng ba câu"), việc chỉ chọn được nguồn ở câu hỏi đầu, danh sách model chọn được, tính năng xuất Markdown/PDF hiện nay; ngày đổi tên Spaces thành Projects (nguồn bên thứ ba ghi 30/7/2026, không đưa vào bài).
6. **Sider**: tính năng dịch, tóm tắt, web to slide, rút gọn video YouTube, giá; "Nano" có đúng là Nano Banana không; FLUX 1.1 Pro còn được cung cấp hay không.
7. **Hạn mức miễn phí của Antigravity CLI**: không có con số chính thức.
8. **Quantization**: mức ảnh hưởng "khá nhiều" đến độ chính xác (lời giảng viên) và việc "Kỳ 14 4 bit" trong transcript là `Q4_K_M`; câu "bản 4 bit là lựa chọn hợp lý để bắt đầu" và "Windows, Linux dùng GGUF" là kiến thức chung, không có URL.
9. **Nhận định cá nhân của giảng viên** không kiểm chứng được và đã giữ nguyên có ghi nguồn: GPT-5 yếu hơn khi dùng trên nền tảng khác; Gemini 2.5 Pro xử lý tốt ở 500K–800K token; LM Studio nhẹ hơn Ollama; card tích hợp không giúp được; Ubuntu cần cài thêm driver; model "xêm xêm nhau".
10. **Số liệu chỉ có trong transcript**: 86 token và 434 ký tự, 63 token, 35 token trên 4K, 115%, RAM 1,4 GB và 2,5 GB, context 185% và CPU 300% của học viên.
11. **Câu "con này hỗ trợ hình ảnh" về Qwen3 4B** (1:00:32): giảng viên tự không chắc, nhiều khả năng không đúng, không đưa vào bài.
12. **Gemma 4**: blog của Google nêu bốn cỡ, model card nêu năm cỡ; bài chỉ nhắc E2B và E4B là hai cỡ có ở cả hai nguồn.
13. **Custom GPT**: bản tóm tắt bài trợ giúp của OpenAI có nhắc custom GPT đang bị thay bằng plugins; chưa xác nhận được nên không đưa vào bài.
14. **Mermaid**: không render bằng công cụ; năm khối không bị sửa và đã đọc lại cú pháp bằng mắt.
15. **Tên model OpenAI trong nguồn tìm kiếm không thống nhất** (GPT-6 Astra, GPT-6.1 Sol, GPT-6.2 Astra…); bài chỉ dùng thông tin từ trang Model Release Notes chính thức và khuyên người đọc xem trang đó.

### Audit bài 2 — AI Agent cho lập trình

Bài: `vibe-coding/02-ai-agent-cho-lap-trinh.md` (638 dòng trước, 877 dòng sau).
Đã đọc hết transcript (1.283 dòng) và ghi chú người viết. Ngày kiểm chứng: 2026-11-29.

#### Bảng phát hiện

| # | Vị trí | Loại | Nội dung | Cách xử lý | Nguồn |
|---|---|---|---|---|---|
| 1 | Demo 1 bước 6, FAQ CORS, Lỗi thường gặp, Tóm tắt | sai kỹ thuật | "LM Studio không nhận kết nối trực tiếp từ client, phải server to server" (34:50, 54:05). Thực chất là CORS của trình duyệt; LM Studio có công tắc "Enable CORS" trong cài đặt server | Giữ lời giảng viên, thêm đính chính, giải thích origin/CORS, bảng ba cách xử lý (Enable CORS / proxy / backend), cảnh báo khi bật cùng Serve on Local Network; sửa nhãn sơ đồ mermaid | https://lmstudio.ai/docs/developer/core/server/settings |
| 2 | Bảng nhóm công cụ | sai kỹ thuật | Ghi cả Cursor và Windsurf "khoảng 20 USD"; Windsurf Pro lúc ghi hình là 15 USD | Sửa thành Cursor Pro 20 USD, Windsurf Pro 15 USD | https://www.verdent.ai/guides/windsurf-pricing-2026 (nguồn phụ: người đăng ký trước 19/03/2026 giữ giá 15 USD) |
| 3 | Mục "Cùng một model..." (lịch sử Cursor) | sai kỹ thuật | "Unlimited chỉ áp dụng cho model nhỏ" là cách nói của giảng viên; thực tế "unlimited" áp dụng cho Auto và Tab | Ghi rõ là nhận định, thêm phần kiểm chứng: 16/06/2025 đổi 500 request sang 20 USD usage; 04/07/2025 xin lỗi và hoàn tiền | https://cursor.com/blog/june-2025-pricing |
| 4 | Mục Cursor (giá, On-demand usage, Auto) | lỗi thời | Cursor thuộc SpaceX từ 14/08/2026; gói mới Plus 8 / Premium 30 / Super 100 / Ultra 200 USD; hạn mức tuần cho model Cursor/Grok; model hãng khác tính giá API từ credit nạp trước; On-demand usage chỉ còn ở gói legacy; Auto thành Cost mode; GPT-5 deprecated | Thêm khối Cập nhật (11/2026) | https://cursor.com/pricing ; https://cursor.com/docs/models-and-pricing ; https://www.advisorperspectives.com/articles/2026/08/14/spacex-completes-60-billion-cursor-acquisition ; https://developers.openai.com/api/docs/models/gpt-5 |
| 5 | Mục Cursor, ví dụ usage | bổ sung sư phạm | Dòng usage 7k/12,9k/161k = 0,16 USD chưa giải thích vì sao | Thêm bảng tự tính theo giá GPT-5 (1,25 / 0,125 / 10 USD mỗi triệu token) ra 0,158 USD, khớp transcript 23:45–24:16 | https://developers.openai.com/api/docs/models/gpt-5 |
| 6 | Mục Windsurf | lỗi thời | Windsurf đổi tên Devin Desktop (02/06/2026); bỏ credit từ 19/03/2026, chuyển sang quota ngày/tuần; Pro 20, Teams 40, Max 200 USD; giới hạn tool call mặc định 40; tài liệu không còn tên Turbo | Thêm khối Cập nhật (11/2026) | https://devin.ai/blog/windsurf-pricing-plans ; https://docs.devin.ai/desktop/devin-desktop-faq ; https://docs.devin.ai/desktop/cascade/cascade ; https://docs.devin.ai/desktop/terminal |
| 7 | Mục Windsurf, giới hạn 25 tool call | hiểu sai transcript (nghi vấn của người viết) | Transcript 32:36–33:00 và 42:38 xác nhận lúc đó đang ở Windsurf, phép tính "hai là bốn" khớp hệ số 2x. Gán cho Windsurf là đúng; Cursor cũng từng có giới hạn 25 | Giữ gán cho Windsurf, viết rõ "trong buổi học là 25", thêm ý Cursor cũng từng có; con số hiện nay (40) nằm trong khối cập nhật | https://docs.devin.ai/desktop/cascade/cascade ; https://forum.cursor.com/t/how-to-continue-when-25-tool-call-limit-is-reached/62836 |
| 8 | Mục Roo Code, Chuẩn bị, đầu mục chạy lại demo 1 bằng Roo | lỗi thời | Roo Code ngừng 15/05/2026, repo archived; README gợi ý ZooCode và Cline | Thêm khối Cập nhật và một câu dẫn ở đầu mục demo | https://github.com/RooCodeInc/Roo-Code ; https://thenewstack.io/roo-code-cloud-ides-ai-coding/ |
| 9 | Bảng CLI, Gemini CLI | bỏ sót + lỗi thời | Transcript 1:44:31 có con số theo phút (nghe không rõ); thông báo ra mắt là 60 request/phút, 1.000/ngày. Từ 18/06/2026 Gemini CLI ngừng phục vụ người dùng miễn phí và AI Pro/Ultra, chuyển sang Antigravity CLI (`agy`) | Bổ sung 60/phút; thêm khối Cập nhật | https://blog.google/innovation-and-ai/technology/developers-tools/introducing-gemini-cli-open-source-ai-agent/ ; https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/ ; https://antigravity.google/docs/cli/gcli-migration |
| 10 | Mục CLI agent, cài đặt | bổ sung sư phạm | Bài chỉ nói "xem trang Codex" | Thêm lệnh cài Codex CLI và Claude Code, cách khởi động, yêu cầu tài khoản Claude Code | https://learn.chatgpt.com/docs/codex/cli ; https://code.claude.com/docs/en/setup |
| 11 | Mục Firebase Studio và FAQ | lỗi thời | Firebase Studio bị ngừng: thông báo 19/03/2026, khoá tạo workspace 22/06/2026, đóng 22/03/2027 | Thêm khối Cập nhật và một câu trong FAQ | https://firebase.google.com/docs/studio/migrating-project |
| 12 | Vòng lặp agent và prompt caching | bổ sung sư phạm + sai kỹ thuật nhẹ | Chưa giải thích tool call; cache hoạt động theo prefix; lý do cache hit cao là do request sau chứa nguyên request trước (không chỉ vì "file không đổi"); thiếu số liệu giá và TTL | Thêm đoạn định nghĩa tool call, giải thích prefix, bảng OpenAI/Anthropic, ghi chú cache hết hạn; chỉnh câu giải thích cache hit | https://developers.openai.com/api/docs/guides/prompt-caching ; https://platform.claude.com/docs/en/build-with-claude/prompt-caching |
| 13 | Demo 1 bước 1 | bổ sung sư phạm | Chưa có cách kiểm tra server trước khi sinh app | Thêm endpoint `/v1` và lệnh curl mẫu từ tài liệu | https://lmstudio.ai/docs/developer/openai-compat |
| 14 | Demo 1 bước 4 (context 272k, ngưỡng 60%) | bổ sung sư phạm | 272k chưa giải thích; 60% là kinh nghiệm cá nhân | Giải thích 400k = 272k input + 128k output; ghi rõ 60% là kinh nghiệm, thêm góc nhìn từ báo cáo Context Rot | https://developers.openai.com/api/docs/models/gpt-5 ; https://research.trychroma.com/context-rot |
| 15 | Demo 1 bước 4 | bổ sung sư phạm | "Khởi tạo bằng CLI" chưa có lệnh ví dụ (transcript 30:18) | Thêm `pnpm create vite local-chat-app --template react-ts` | Transcript 30:18; cú pháp theo tài liệu Vite (không fetch lại) |
| 16 | Demo 1 bước 6 | bỏ sót | Transcript 43:46–44:37 và 53:29: dev server chạy ngầm trong terminal của agent, agent đọc được log nên tự sửa; muốn tự chạy phải `cd` vào thư mục app | Thêm đoạn và lệnh `cd local-chat-app && pnpm dev` | Transcript |
| 17 | Demo 1 bước 7 | hiểu sai transcript (nhẹ) + bổ sung sư phạm | Bảng tham số được trình bày như của lượt Cursor; transcript 31:50–32:36 là code do Windsurf sinh | Ghi rõ nguồn; thêm đoạn code minh hoạ lời gọi `/v1/chat/completions` | Transcript; https://lmstudio.ai/docs/developer/openai-compat |
| 18 | Chạy lại demo 1 bằng Windsurf | bỏ sót + sai kỹ thuật | Nhận định 2:08:26 "v3/v4 không khác nhiều, chủ yếu màu và đơn vị" bị người viết bỏ; bài chưa giải thích khác biệt v3/v4 dù là lỗi trung tâm | Thêm mục con "Tailwind v3 và v4 khác nhau ở đâu": bảng khác biệt, dấu hiệu nhận biết, ba bước cài v4 với Vite, đính chính nhận định, khối Cập nhật (v4.3, yêu cầu trình duyệt) | https://tailwindcss.com/docs/upgrade-guide ; https://tailwindcss.com/docs/installation/using-vite |
| 19 | Chạy lại demo 1 bằng Roo Code | bỏ sót | Transcript 51:36–52:00: model trong Roo cũng vấp Tailwind v4 và quay về v3; 55:11: xem file code trong panel kém tiện | Thêm hai gạch đầu dòng | Transcript |
| 20 | Quản lý context, lệnh `/new` | sai kỹ thuật (đã kiểm chứng là đúng) | `/new` tồn tại: "Start a new chat inside the same CLI session"; nay có thêm `/clear`, `/compact` | Giữ `/new`, thêm bảng cách mở context mới ở từng công cụ và phân biệt với compact | https://learn.chatgpt.com/docs/developer-commands?surface=cli |
| 21 | Đồng bộ index của Cursor | lỗi thời | Cursor chuyển sang Instant Grep (index cục bộ, tự động); trang cài đặt Indexing được báo là đã gỡ; tài liệu còn mâu thuẫn | Thêm khối Cập nhật, nêu rõ thông tin chưa thống nhất | https://cursor.com/docs/context/codebase-indexing ; https://forum.cursor.com/t/what-do-you-think-about-cursor-removing-the-codebase-indexing-settings/165899 ; https://cursor.com/docs/agent/tools/search.md |
| 22 | Chạy lại demo 2 bằng Codex CLI | bỏ sót | Transcript 1:42:14–1:43:25: loay hoay đính kèm file trong terminal (người viết bỏ vì không hiểu). Codex CLI dùng `@` hoặc `/mention` | Thêm cách tham chiếu file, lưu ý về quyền (`/permissions`), khối Cập nhật về model (`/model`, `/status`) | https://learn.chatgpt.com/docs/developer-commands?surface=cli |
| 23 | Bảng so sánh GPT-5 và Claude 4 | lỗi thời + bổ sung sư phạm | Đánh giá chủ quan từ một hai lần chạy; model đã cũ | Thêm đoạn cân bằng và khối Cập nhật trỏ tới bài tập 4 | https://cursor.com/docs/models-and-pricing (danh sách model hiện có) |
| 24 | Max Mode (mẹo và FAQ) | lỗi thời + bổ sung | Tài liệu: Max Mode mở rộng context, giá API + 20%, chỉ còn ở gói legacy theo request | Thêm vào FAQ và mẹo, giữ nhận xét của giảng viên là trải nghiệm cá nhân | https://cursor.com/docs/models-and-pricing |
| 25 | FAQ Comet | lỗi thời | Comet đã miễn phí cho mọi người; Linux không được hỗ trợ chính thức (khớp câu hỏi học viên 1:26:27) | Thêm hai câu | https://www.perplexity.ai/help-center/comet/en/articles/11734730-operating-system-requirements.md ; https://www.pcworld.com/article/2843970/perplexity-debuts-comet-a-free-ai-browser-that-currently-costs-200.html |
| 26 | Lỗi thường gặp, trùng port | bổ sung sư phạm | Lệnh `lsof -ti:5173 \| xargs kill` chưa giải thích; transcript 35:11 cho thấy Vite nhảy sang 5174 | Thêm giải thích lệnh và lưu ý nhìn đúng port | Transcript |
| 27 | Trước Tóm tắt | bổ sung sư phạm | Chưa có bài tập | Thêm `## Bài tập thực hành` (5 bài, có tiêu chí hoàn thành), cập nhật Mục lục | — |
| 28 | Mở bài, Chuẩn bị, Tóm tắt | lỗi thời | Người đọc cần biết ngay công cụ nào đã đổi | Thêm câu dẫn ở mở bài, khối Cập nhật ở Chuẩn bị, một câu ở Tóm tắt | Các nguồn ở mục 4, 6, 8, 9 |
| 29 | Toàn bài | hình thức | Kiểm tra: 60 dấu rào code (chẵn), 4 khối mermaid đóng đủ, không còn ký tự thay thế, không có tên học viên, mọi liên kết nội bộ khớp heading | Không cần sửa; thêm mục Bài tập vào Mục lục | — |

#### Các mục trong ghi chú người viết đã giải quyết

- LM Studio/CORS: đã đính chính (mục 1).
- `/new` của Codex CLI: đúng (mục 20).
- 25 tool call: thuộc lượt Windsurf (mục 7).
- Prompt caching: đúng về nguyên tắc, đã bổ sung cơ chế prefix và số liệu (mục 12).
- Lịch sử và giá Cursor/Windsurf: đã kiểm chứng phần lịch sử 2025 và thêm tình trạng 2026 (mục 3, 4, 6).
- Hạn mức Gemini CLI: 60/phút và 1.000/ngày lúc ghi hình; nay đã chuyển sang Antigravity CLI (mục 9).
- Tailwind v3/v4: đã thêm mục riêng (mục 18).
- Đoạn loay hoay trong Codex (1:42–1:43): hiểu là vấn đề đính kèm file, đã thêm cách làm đúng (mục 22).

#### Những điểm không kiểm chứng được

- Hạn mức miễn phí hiện tại của Antigravity CLI: trang chuyển đổi của Google không nêu con số; bài khuyên xem trang Plans.
- Gói ChatGPT nào kèm Codex CLI và hạn mức hiện tại: trang giá Codex trả về 404 khi fetch; bài khuyên xem trang giá ChatGPT.
- Lệnh `npm install -g @openai/codex`: trang Codex CLI hiện chỉ in lệnh `curl`, có nhắc tuỳ chọn npm nhưng không in lệnh; tên package lấy từ hiểu biết sẵn có, khớp transcript 1:40:14.
- Giá Windsurf Pro 15 USD lúc ghi hình: chỉ có nguồn phụ; blog chính thức chỉ nói người dùng cũ "giữ giá hiện tại".
- Giới hạn tool call của Windsurf lúc ghi hình là 25: chỉ dựa vào transcript; tài liệu hiện tại ghi 40, bản mirror cũ ghi 20.
- Tình trạng trang cài đặt Indexing của Cursor: tài liệu chính thức mâu thuẫn nhau; bài nêu rõ sự không thống nhất.
- Tính năng Previews (bấm chọn phần tử gửi vào chat) và tên "Turbo" trong Devin Desktop: không tìm thấy trên các trang tài liệu đã đọc; bài chỉ nói tài liệu hiện tại không dùng tên Turbo, không khẳng định gì về Previews.
- Tên model 256k trong Roo Code (có thể là Grok Code Fast 1), tên theme highlight, tên MCP điều khiển trình duyệt, tên model LM Studio: transcript không đủ rõ, giữ cách viết chung của người viết.
- Câu trong prompt Perplexity ở 1:18:43–1:18:57 (có thể là "support light mode and dark mode"): không đủ rõ, không thêm vào bài.
- Nhận định "Cursor siết output token", "editor sắp gồng chi phí hết nổi", "API key là đường mạnh nhất": là quan điểm của giảng viên, bài đã ghi như vậy; không có nguồn độc lập.
- Ngày ghi hình: suy ra khoảng 19/09/2025 từ transcript 5:47, khớp với các sản phẩm được nhắc (GPT-5 Codex, Sonnet 4 1M); đề bài ghi "khoảng giữa năm 2025".

### Audit bài 3: Context cơ bản cho dự án

- Bài: `vibe-coding/03-context-co-ban-cho-du-an.md`
- Transcript đã đọc hết (1294 dòng). Ngày audit: 2026-11-29.
- Số dòng bài: 757 trước, 902 sau.
- Kiểm tra hình thức sau khi sửa: 52 dấu fence (chẵn), 7 khối mermaid giữ nguyên, mục lục khớp 22 heading cấp 2, mọi anchor nội bộ hợp lệ, không còn ký tự "�", không có tên học viên.

#### Bảng phát hiện

| # | Vị trí | Loại | Nội dung | Cách xử lý | Nguồn |
|---|---|---|---|---|---|
| 1 | Context window hoạt động thế nào (đoạn mở) | Sai kỹ thuật | Bài viết "model trong buổi học có context window khoảng 270k". Sonnet 4 chuẩn là 200k; số liệu của chính demo (25k = 12,8%) cho ra khoảng 195k. 270k khớp với 272k mà Cursor ghi cho GPT-5. | Sửa câu, thêm đoạn giải thích con số, giữ ví dụ của giảng viên. | Transcript 14:16, 31:14, 48:51; https://cursor.com/docs/models/gpt-5 ; https://forum.cursor.com/t/why-is-gpt5-272k-context-and-not-400k/127825 |
| 2 | Cửa sổ trượt và việc quên | Sai kỹ thuật (đơn giản hoá quá mức) | Model không tự "trượt"; công cụ cắt hoặc tóm tắt lịch sử (Cursor summarization, Claude Code compaction). | Giữ lời giảng và sơ đồ, ghi rõ đó là hình ảnh của giảng viên, thêm đoạn cơ chế thật. Sửa câu tương ứng ở phần Prompt summary và Tóm tắt. | https://code.claude.com/docs/en/context-window ; https://docs.cursor.com/agent/chat/summarization ; https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents |
| 3 | Khi context đầy | Bổ sung sư phạm | Nhận định "context nhiều thì model yếu đi" chưa có căn cứ. | Thêm dẫn chứng Context Rot (Chroma, 18 model) và khái niệm attention budget của Anthropic. | https://www.trychroma.com/research/context-rot ; bài Anthropic ở trên |
| 4 | Bảng thành phần context | Bổ sung sư phạm | "3k–12k" là ước lượng; thiếu tool definition, rule, MCP. | Thêm đoạn ghi rõ là ước lượng, kèm mốc 4,2k / 7,9k token từ ví dụ trong tài liệu Claude Code. | https://code.claude.com/docs/en/context-window |
| 5 | Cuối phần Context window | Lỗi thời | "200k hoặc hơn" đã cũ; 1M phổ biến. | Thêm khối Cập nhật (11/2026); thêm chú thích 128k cho "120k". | Bảng model trong skill claude-api (cache 2026-11-03); https://aistudio.google.com/docs/models ; https://api-docs.deepseek.com/quick_start/pricing ; tài liệu model GPT-5.x của Cursor |
| 6 | Chuẩn bị | Lỗi thời | Claude Sonnet 4 đã retired 15/6/2026; Manus đổi chủ rồi độc lập lại. | Thêm khối Cập nhật. | `shared/models.md` của skill claude-api; https://techcrunch.com/2026/04/27/china-vetoes-metas-2b-manus-deal-after-months-long-probe/ ; https://techcrunch.com/2025/12/29/meta-just-bought-manus-an-ai-startup-everyone-has-been-talking-about ; https://eweek.com/news/meta-manus-ai-deal-china-unwind-apac/ (chỉ đọc qua kết quả tìm kiếm, trang trả 403) |
| 7 | Chuẩn bị | Bỏ sót | Giảng viên chia sẻ file plan Manus và cả thư mục ai-doc cho lớp. | Thêm một câu. | Transcript 1:29:43, 1:56:34 |
| 8 | Chặn những file agent không cần đọc | Bổ sung sư phạm + bỏ sót | Không có ví dụ nội dung file; giảng viên dán sẵn một danh sách (8:27). | Thêm ví dụ `.cursorignore` (ghi rõ là minh hoạ) và ý "dùng cú pháp gitignore". | https://cursor.com/docs/context/ignore-files |
| 9 | Chặn những file agent không cần đọc | Sai kỹ thuật (thiếu cảnh báo) | Bài viết "AI sẽ không đọc được" như tuyệt đối. Tài liệu Cursor: terminal và MCP không bị chặn, không cam kết chặn hoàn toàn; `.env*` và nhiều thứ đã bị bỏ qua mặc định. | Thêm khối Cập nhật và một mục trong Lỗi thường gặp. | https://cursor.com/docs/context/ignore-files |
| 10 | Context engineering là gì | Bổ sung sư phạm (giải quyết ghi chú người viết) | Bài LangChain không có link. | Thêm link (ghi "nhiều khả năng"), bảng bốn nhóm write/select/compress/isolate đối chiếu với kỹ thuật trong bài (ghi rõ là bổ sung), và bài của Anthropic. | https://www.langchain.com/blog/context-engineering-for-agents (trang không tải được nội dung; ngày 2/7/2025 và bốn nhóm xác nhận qua kết quả tìm kiếm) |
| 11 | Demo 1, bước 3 | Bỏ sót | Dự án dùng TypeORM nên master context có rule về TypeORM. | Thêm một đoạn ngắn. | Transcript 30:48–30:58 |
| 12 | Demo 1, bước 3 | Bổ sung sư phạm | Người mới không hình dung được file master context. | Thêm khung minh hoạ, ghi rõ không phải file của giảng viên. | — |
| 13 | Demo 1, bước 6 | Bổ sung sư phạm | Số token phụ thuộc tokenizer. | Thêm hai câu. | — |
| 14 | Demo 2 | Lỗi thời | "Chưa học rule nên gõ tay Follow": nay có AGENTS.md, CLAUDE.md, Cursor rules. | Thêm khối Cập nhật nêu quan hệ với master context và cách áp dụng. | https://agents.md/ ; https://code.claude.com/docs/en/memory ; https://cursor.com/docs/context/rules |
| 15 | Bảo trì master context | Hiểu sai / thiếu chi tiết transcript (giải quyết ghi chú) | "should be as instant", "s error instant" nhiều khả năng là "AppError instance"; 36:49 và 37:42 nói module mới không khai báo lỗi dưới dạng đó. | Thêm một câu có rào đón ("nhiều khả năng"). Prompt dựng lại giữ nguyên. | Transcript 31:59–32:59, 36:49, 37:42, 43:09, 44:31 |
| 16 | Prompt summary | Bổ sung sư phạm | Thiếu bước ghi tóm tắt ra file rồi mở chat mới. | Thêm đoạn, ghi rõ là mở rộng ngoài buổi học. | Bài Anthropic (structured note-taking) |
| 17 | Prompt summary; tự động tóm tắt | Lỗi thời | Nay có `/compact`, `/clear`, `/context` (Claude Code), tự tóm tắt và `/summarize` (Cursor); CLAUDE.md được nạp lại sau compaction. | Thêm hai khối Cập nhật. | https://code.claude.com/docs/en/context-window ; https://cursor.com/changelog/1-6 (qua kết quả tìm kiếm) |
| 18 | Chia nhỏ context | Lỗi thời | Nạp theo điều kiện nay có sẵn: rule theo glob của Cursor, `.claude/rules` với `paths`, AGENTS.md lồng nhau. | Thêm khối Cập nhật, so sánh hai hướng. | https://cursor.com/docs/context/rules ; https://code.claude.com/docs/en/memory |
| 19 | OpenAPI | Bổ sung sư phạm | Chỉ có sơ đồ, không có ví dụ; ý "prefix ở file ngoài" khó hiểu. | Thêm ví dụ YAML minh hoạ với `$ref`, lệnh `redocly split` / `bundle`, giải thích prefix qua `servers`. | https://redocly.com/docs/cli/commands/split |
| 20 | Hai nguyên tắc về rule | Quan điểm chưa ghi rõ | Trình bày như sự thật. | Ghi rõ là quan điểm, thêm góc nhìn cân bằng. | — |
| 21 | Demo 3 Manus | Bỏ sót | Manus trừ credit dần khi chạy; gợi ý dùng Manus sinh lộ trình học (lời khuyên cho học viên, đã bỏ tên). | Thêm hai câu. | Transcript 1:17:22–1:17:33, 1:25:13–1:25:28 |
| 22 | Demo 3 Manus | Lỗi thời | Chế độ, credit, tình trạng công ty đã đổi. | Thêm khối Cập nhật; gợi ý thay thế bằng Perplexity. | https://manus.im/pricing (chỉ thấy banner Manus 2.0, không có bảng giá); nguồn ở mục 6 |
| 23 | Demo 3 (H.265) | Kiểm chứng | Nhận định H.264 an toàn hơn là đúng. | Thêm một câu đối chiếu. | https://caniuse.com/hevc |
| 24 | Demo 4 Genspark | Bỏ sót | Slide còn placeholder "Your name" vì prompt thiếu thông tin. | Thêm một mục bài học. | Transcript 1:30:41, 1:33:38 |
| 25 | Demo 4 Genspark | Lỗi thời + quan điểm | Credit, export đã có thể đổi; nhận định "công cụ độc lập khó sống" là quan điểm. | Ghi rõ là quan điểm; thêm khối Cập nhật nói rõ phần không kiểm chứng được. | Các bài đánh giá bên thứ ba (presentations.ai, plusai.com, wps.com, eesel.ai); trang chính thức không tải được |
| 26 | Demo 5 | Bỏ sót | Thinking không bật vì đắt hơn, khoảng gấp đôi. | Thêm vào mục thinking, ghi "theo lời giảng viên". | Transcript 1:36:48–1:36:56 |
| 27 | Demo 5 | Lỗi thời | Tailwind v3 là lựa chọn theo thời điểm; v4 là bản chính. Thinking nay bật mặc định ở model Claude hiện hành. | Thêm khối Cập nhật, dẫn sang bài 4. | https://tailwindcss.com/docs/upgrade-guide ; skill claude-api |
| 28 | Demo 5, bước 3 | Sai kỹ thuật nhẹ | VS Code có sẵn Markdown preview, không bắt buộc cài extension. | Thêm một câu. | https://code.visualstudio.com/docs/languages/markdown |
| 29 | Demo 6 | Lỗi thời | Plan mode và to-do tích hợp đã phổ biến. | Thêm khối Cập nhật ngắn. | https://code.claude.com/docs/en/context-window |
| 30 | FAQ Gemini 2.5 Pro | Lỗi thời | Gemini 2.5 Pro deprecated; 1M đã phổ biến. | Thêm khối Cập nhật. | https://aistudio.google.com/docs/models |
| 31 | FAQ chatbot | Sai kỹ thuật + quan điểm | Xếp GPT-5 ngang Claude 4 về giá là chưa chính xác (1,25/10 so với 3/15 USD); "không có cách nào chặn" thiếu các biện pháp giới hạn chi phí. | Giữ lời giảng, thêm đoạn làm rõ và khối Cập nhật giá. | https://techcrunch.com/2025/08/08/openai-priced-gpt-5-so-low-it-may-spark-a-price-war ; https://api-docs.deepseek.com/quick_start/pricing ; skill claude-api |
| 32 | Trước Tóm tắt | Bổ sung sư phạm | Chưa có bài tập. | Thêm `## Bài tập thực hành` (5 bài), cập nhật Mục lục. | — |
| 33 | Tóm tắt | Hình thức | Câu kết dẫn sang "generate code", không khớp bài 4 (MCP). | Sửa câu kết; thêm một mục về AGENTS.md / CLAUDE.md. | Đề bài |

#### Số phát hiện theo loại

| Loại | Số lượng |
|---|---|
| Bỏ sót | 6 (mục 7, 8, 11, 21, 24, 26) |
| Hiểu sai / thiếu chi tiết transcript | 1 (mục 15) |
| Sai kỹ thuật | 6 (mục 1, 2, 9, 28, 31, và phần cảnh báo ở 8) |
| Lỗi thời | 11 (mục 5, 6, 14, 17, 18, 22, 25, 27, 29, 30, và phần giá ở 31) |
| Bổ sung sư phạm | 8 (mục 3, 4, 10, 12, 13, 16, 19, 32) |
| Quan điểm cần ghi rõ | 2 (mục 20, 25) |
| Hình thức | 1 (mục 33) |

#### Những điểm không kiểm chứng được

- Bài LangChain mà giảng viên nhắc: transcript không có link. Trang `www.langchain.com/blog/context-engineering-for-agents` không tải được nội dung; ngày đăng và bốn nhóm kỹ thuật chỉ xác nhận qua kết quả tìm kiếm. Bài ghi "nhiều khả năng".
- "270k" là của model nào: suy luận từ 272k của GPT-5 trong Cursor, không có bằng chứng trực tiếp trong transcript.
- "AppError instance": suy luận từ các đoạn nghe nhầm; bài ghi "nhiều khả năng".
- Giá và credit hiện tại của Manus: trang chính thức chỉ hiện banner Manus 2.0, không trả về bảng giá; các nguồn bên thứ ba mâu thuẫn nhau. Bài không nêu con số.
- Genspark: không tải được trang giá chính thức. Mức 100 credit mỗi ngày và việc export có cần trả phí hay không chỉ có nguồn bên thứ ba, lại mâu thuẫn nhau. Hành vi "trừ credit sau khi task xong" không kiểm chứng được.
- Tin Manus tách khỏi Meta (8/2026): bài eWeek trả 403, chỉ đọc được qua tóm tắt tìm kiếm; mốc 27/4/2026 có TechCrunch.
- Lệnh `/summarize` của Cursor: có trong changelog 1.6 (qua tìm kiếm) và các thread diễn đàn năm 2026, nhưng trang tài liệu hiện tại không liệt kê. Bài ghi "từ bản 1.6" và khuyên kiểm tra tài liệu.
- Ngày tắt hẳn Gemini 2.5 Pro: các bản chụp trang deprecations mâu thuẫn nhau; bài chỉ nêu điều trang model hiện ghi (deprecated, chuyển hướng từ 1/12/2026).
- Giá Claude hiện hành và ngày retired của Sonnet 4 / Opus 4: lấy từ bảng tham chiếu đi kèm skill claude-api (cache 2026-11-03), không tải lại trang giá chính thức. Giá Sonnet 4 lúc ghi hình (3/15 USD) dựa trên hiểu biết sẵn có và một nguồn gián tiếp.
- Phí thinking "gấp đôi" trong Cursor, "Manus là công cụ đầu tiên có file to-do", con số system prompt 3k–12k: lời giảng viên, không kiểm chứng; bài ghi rõ là lời hoặc ước lượng của giảng viên.
- Các đoạn transcript không khôi phục được và vẫn bỏ ngoài bài: rule tự tóm tắt mà giảng viên chia sẻ cho lớp (49:04), con số "89" của file index OpenAPI (1:00:22), chi phí Cursor của phiên demo (1:45:45–1:46:25), "DBC hay là giới" trong template task (1:49:57), mục nào được dặn "keep it empty" (bài giữ cách gán cho Handoff), dòng task dependencies thuộc workflow hay template (bài giữ trong workflow), tên mạng xã hội trong prompt Manus.
- Cursor Directory, Gamma, AI trong Google Slides, cơ chế index code của Cursor/Windsurf hiện nay: không kiểm tra lại, giữ nguyên lời bài.
- Phím tắt Markdown preview được xác nhận cho VS Code; với Cursor chỉ là suy ra từ việc Cursor xây trên VS Code, bài viết "các bạn thử".

### Audit Bài 4 — MCP và demo

File audit: `vibe-coding/04-mcp-va-demo.md`
Đối chiếu: `vibe-coding/tai-lieu/04-mcp-va-demo/transcript.txt` (đọc hết 1194 dòng), ghi chú người viết `04-writer.md`.
Ngày audit: 2026-11-29. Số dòng bài: 721 trước, 892 sau.

#### Bảng phát hiện

| # | Vị trí trong bài | Loại | Nội dung | Cách xử lý | Nguồn |
|---|---|---|---|---|---|
| 1 | Demo 3, đoạn Docker Compose | Hiểu sai transcript | Bài ghi agent không đọc được file cấu hình MCP "đã được che". Transcript 1:39:53–1:40:02: giảng viên nói đã "thả ra" (gỡ che) nhưng agent vẫn không đọc. | Sửa câu, ghi "theo giảng viên" và nêu file lúc đó không còn bị che. | Transcript |
| 2 | Che API key khỏi AI | Hiểu sai transcript | Bài ghi giảng viên "bỏ qua" bước `.cursorignore`. Transcript 17:02–17:30: giảng viên có bật để minh hoạ dấu hiệu trên file, rồi nói không cần giữ. | Sửa thành "bật để minh hoạ rồi gỡ ra". | Transcript |
| 3 | Giới hạn số tool; Demo 4 | Hiểu sai transcript | Bài ghi Task Master "hơn 30 tool" và tổng "gần tới ngưỡng" 50. Transcript 1:14:53–1:15:17: 31 tool, tổng 36, giảng viên nói còn 14. | Ghi đúng 31 và phép cộng 31 + 2 + 3 = 36. | Transcript |
| 4 | Giới hạn số tool | Sai kỹ thuật | Giảng viên nhớ "hình như 50". Con số nhân viên Cursor nêu thời đó là 40. | Giữ lời giảng, thêm con số 40 và lý do; thêm khối cập nhật (tài liệu hiện hành không còn nhắc giới hạn). | https://forum.cursor.com/t/tools-limited-to-40-total/67976 ; https://cursor.com/docs/context/mcp |
| 5 | Demo 4, bước cài đặt 2 | Sai kỹ thuật | "Thứ cần điền là `ANTHROPIC_API_KEY`" viết như sự thật. README: cần ít nhất một key của bất kỳ nhà cung cấp được hỗ trợ; không cần key nếu dùng Claude Code CLI hoặc Codex CLI. | Ghi rõ đây là lời giảng ("nếu nhớ không lầm"), thêm quy định của README. | https://github.com/eyaltoledano/claude-task-master |
| 6 | Demo 4, khối JSON | Sai kỹ thuật (khung trống) | `args` để `["-y", "..."]`. | Thay bằng `["-y", "task-master-ai"]`, key dạng placeholder. Khớp với transcript 1:14:28 ("trừ Y tới đây thôi"). | README Task Master |
| 7 | Cài Context7, khối JSON | Sai kỹ thuật (khung trống) | Khối cấu hình chỉ có placeholder. | Thay bằng hai cấu hình thật: remote (`url` + header `Authorization: Bearer`) và local (`npx -y @upstash/context7-mcp --api-key`). | https://context7.com/docs/resources/all-clients |
| 8 | MCP server và MCP client, bảng transport | Sai kỹ thuật | Lời giảng đối lập SSE "stream token" với stdio "về bình thường". Thực tế stdio cũng giữ kết nối suốt phiên; MCP không stream token; HTTP+SSE đã deprecated từ đặc tả 2025-03-26, trước cả buổi ghi hình. | Giữ bảng theo lời giảng, thêm ba gạch đầu dòng đính chính ngay dưới. | https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http |
| 9 | Như trên | Lỗi thời | Đặc tả 2026-07-28: giao thức thành stateless (bỏ `initialize`, bỏ `Mcp-Session-Id`), Streamable HTTP là POST tới một endpoint, HTTP+SSE xếp Deprecated; OAuth 2.1 cho transport HTTP, stdio lấy credential từ môi trường. | Thêm khối Cập nhật; sửa gạch đầu dòng tương ứng ở Tóm tắt và câu FAQ stdio/SSE. | https://modelcontextprotocol.io/specification/2026-07-28/changelog ; .../basic/authorization |
| 10 | Ý nghĩa của cái tên | Sai kỹ thuật (nói quá) | "MCP server che API key": với server local, key vẫn nằm trong file cấu hình phía client. | Thêm một đoạn cân bằng, trỏ tới phần che key. | Transcript 28:46; tài liệu Cursor |
| 11 | Che API key khỏi AI | Sai kỹ thuật (thiếu giới hạn) | `.cursorignore` không chặn terminal và tool của MCP, không bảo đảm tuyệt đối. | Thêm giới hạn theo tài liệu Cursor và cách dùng `${env:TÊN_BIẾN}`, `envFile`, kèm JSON mẫu. | https://cursor.com/docs/context/ignore-files ; https://cursor.com/docs/context/mcp |
| 12 | Mỗi tool được bật đều chiếm context | Lỗi thời | Từ 01/2026 Cursor chỉ nạp sẵn tên tool, tra mô tả khi cần; giảm 46,9% token trong thử nghiệm A/B. | Thêm khối Cập nhật, giữ nguyên tắc bật/tắt; chỉnh câu ở Tóm tắt. | https://cursor.com/blog/dynamic-context-discovery |
| 13 | Bên trong một MCP server; Demo 1 | Lỗi thời | Context7 đổi tool: `get-library-docs` thành `query-docs`; `resolve-library-id` thêm tham số `query`; không còn tham số giới hạn token. | Hai khối Cập nhật; rule "500 token" được ghi là không còn áp dụng, thay bằng query cụ thể và rule tự gọi Context7 theo README. | https://github.com/upstash/context7 |
| 14 | Cài Context7 | Lỗi thời | Phỏng đoán "sắp thu phí": hiện có Free (1.000 lượt/tháng) và Pro 10 USD/seat/tháng; key là "recommended"; có chế độ CLI + skill (`npx ctx7 setup`). | Thêm khối Cập nhật. | https://context7.com/plans ; README Context7 |
| 15 | Cách cũ: add Docs | Lỗi thời | Nhân viên Cursor (2026) xác nhận `@Docs` không còn được đầu tư, chỉ mở từ cửa sổ Editor. | Ghi rõ nhận xét là quan sát cá nhân, thêm khối Cập nhật. | https://forum.cursor.com/t/indexing-docs-missing/162796/5 |
| 16 | Global hay theo project | Bổ sung sư phạm | Bài không ghi đường dẫn file global. | Thêm `~/.cursor/mcp.json` và đường dẫn Windows; ghi chú tên menu MCP hiện hành (Customize / Tools & MCP). | Tài liệu Cursor; README Task Master; tài liệu Context7 |
| 17 | Demo 2, bước 3 | Bổ sung sư phạm + lỗi thời | Người mới chưa thấy hình dạng code của một MCP server. SDK TypeScript đã lên v2, đổi package thành `@modelcontextprotocol/server` (27/07/2026). | Thêm khung code tối thiểu theo README chính thức và khối Cập nhật về v1/v2. | https://github.com/modelcontextprotocol/typescript-sdk |
| 18 | Demo 2, bước 4 | Bổ sung sư phạm | "Chạy thử server bằng tay" không có bước cụ thể. | Thêm cách chạy `node dist/index.js` và MCP Inspector; nhắc lại trong Lỗi thường gặp. | https://github.com/modelcontextprotocol/inspector |
| 19 | Demo 2, bước 4 | Bỏ sót (chi tiết) | Lệnh build trên máy giảng viên là `pnpm` (54:44). | Thêm một câu ghi chú, giữ `npm run build`. | Transcript |
| 20 | Demo 2, phương án Repomix | Bổ sung sư phạm | Chỉ mô tả giao diện web. | Thêm lệnh CLI tương đương với các cờ thật. | https://github.com/yamadashy/repomix |
| 21 | Cảnh báo về quyền | Bổ sung sư phạm | Chỉ cảnh báo, không có cách làm thay thế. | Thêm SQL tạo tài khoản chỉ đọc và lời khuyên không tự chấp nhận tool SQL. | Cú pháp MySQL chuẩn (không fetch tài liệu) |
| 22 | Hệ sinh thái MCP | Lỗi thời | Đã có MCP Registry chính thức (preview 08/09/2025) và GitHub MCP Registry (16/09/2025), Cursor Marketplace. | Thêm khối Cập nhật. | https://blog.modelcontextprotocol.io/posts/2025-09-08-mcp-registry-preview/ ; https://github.blog/changelog/2025-09-16-github-mcp-registry-the-fastest-way-to-discover-ai-tools/ |
| 23 | Bảng server đáng biết | Quan điểm cần cân bằng + lỗi thời | "GitHub MCP không cần" là quan điểm; mục Browser Tools nhắc "lựa chọn mới hơn" nhưng không nêu. | Thêm đoạn nêu rõ là quan điểm kèm trường hợp ngược lại; giới thiệu `chrome-devtools-mcp` chính thức và cảnh báo của nó. | https://github.com/ChromeDevTools/chrome-devtools-mcp |
| 24 | Demo 4, cài đặt | Lỗi thời | Task Master mặc định 36 tool (~21.000 token); có `TASK_MASTER_TOOLS` (`standard` 15, `core` 7). | Thêm khối Cập nhật. | README Task Master |
| 25 | Demo 4, sử dụng | Bỏ sót + bổ sung sư phạm | Thiếu lệnh cài CLI, vị trí PRD, lệnh rules cụ thể, research dùng Perplexity (1:18:59), việc giảng viên quen dùng CLI (1:16:18). | Thêm một đoạn với lệnh thật từ README. | README Task Master; transcript |
| 26 | Demo 4, bước 5 | Hiểu sai transcript (nhẹ) | Bài viết như thể demo cho thấy task liên quan được cập nhật theo. Transcript 1:26:00: giảng viên không thấy task nào liên quan trong lần này. | Thêm "theo giảng viên" và câu nói rõ hiệu ứng không hiện ra trong demo. | Transcript |
| 27 | Có nên dùng không | Quan điểm | Đánh giá Task Master "chỉ tốn tiền". | Gắn nhãn quan điểm cá nhân. | Transcript 1:29:53 |
| 28 | Thiết kế database, bước 2 và 3 | Bỏ sót | Lý do mở trình xem Mermaid riêng (1:48:52); giảng viên thường prompt bằng tiếng Anh (1:50:34). | Thêm hai câu ngắn. | Transcript |
| 29 | Chọn công cụ theo việc | Lỗi thời | Sonnet 4 và Opus 4 retire 15/06/2026, Opus 4.1 retire 05/08/2026 trên Claude API. | Ghi bảng là lựa chọn cá nhân; thêm khối Cập nhật, giữ nguyên tắc thay vì tên model. | https://platform.claude.com/docs/en/about-claude/model-deprecations |
| 30 | Cài MCP cho Claude Desktop | Bổ sung sư phạm | Thiếu đường dẫn file, bước khởi động lại, cách tìm log, phân biệt local và remote. | Thêm đường đi Settings → Developer → Edit Config, bảng đường dẫn ba hệ điều hành, lỗi hay gặp, log, ghi chú Connectors. | https://modelcontextprotocol.io/docs/develop/connect-local-servers |
| 31 | Nguyên tắc an toàn | Lỗi thời / thiếu | Chưa có prompt injection qua tool, cố định phiên bản, đọc lệnh của nút cài nhanh. | Thêm khối Cập nhật ba ý; bổ sung vào gạch cuối của Tóm tắt. | https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices ; https://owasp.org/www-community/attacks/MCP_Tool_Poisoning ; https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html |
| 32 | Chuẩn bị | Sai kỹ thuật (nhẹ) | "Một API key của Anthropic" cho Task Master. | Sửa thành key của nhà cung cấp được hỗ trợ (demo dùng Anthropic). | README Task Master |
| 33 | Trước Tóm tắt; Mục lục | Hình thức / bổ sung sư phạm | Chưa có Bài tập thực hành. | Thêm 5 bài (4 bài không tốn tiền, 1 tuỳ chọn) và cập nhật Mục lục. | — |
| 34 | Toàn bài | Hình thức | Kiểm tra bằng script: 0 ký tự "�"; 54 dấu rào code, đóng mở đủ; 4 khối mermaid giữ nguyên; 19 mục lục khớp 19 heading cấp 2; mọi liên kết nội bộ khớp heading; không có tên học viên, mật khẩu hay key thật. | Không cần sửa. | — |

#### Giải quyết ghi chú của người viết

- Mục A (thuật ngữ): các cách đọc của người viết khớp với transcript khi đọc lại; "Indexing & Docs" được xác nhận qua diễn đàn Cursor. Không đổi gì.
- Mục B, C: khung JSON Context7 và `args` Task Master đã thay bằng cấu hình thật (phát hiện 6, 7). Giới hạn tool đã xử lý (3, 4). Đường dẫn global đã thêm (16).
- Mục D.1, D.2, D.6, D.7, D.11, D.14: đã xử lý ở các phát hiện 8–10, 14, 4, 5, 29. Các mục D còn lại là quan điểm, bài đã ghi "theo giảng viên"; thêm nhãn và góc nhìn cân bằng ở 23, 27.

#### Điểm không kiểm chứng được

1. Thông báo chính thức về việc Cursor gỡ giới hạn 40 tool: không tìm thấy. Bài chỉ nói tài liệu hiện hành không nhắc giới hạn và khuyên xem trang chính thức.
2. Con số 40 và phát biểu của nhân viên Cursor về `@Docs` lấy từ bản tóm tắt kết quả tìm kiếm trên diễn đàn Cursor, không mở được trực tiếp từng bài để đọc nguyên văn.
3. Nội dung hai trang OWASP (tool poisoning, cheat sheet) cũng lấy qua bản tóm tắt kết quả tìm kiếm, không fetch từng trang.
4. Hai khối JSON của Context7: công cụ fetch trả về bản mô tả cấu trúc (tên trường, giá trị), không phải nguyên văn. Trường `url`, header `Authorization: Bearer`, package `@upstash/context7-mcp` và cờ `--api-key` đều có trong mô tả; nên mở trang một lần để so từng ký tự.
5. Tham số token của `get-library-docs` tại thời điểm ghi hình (2000, gợi ý 500) và việc bản cũ có nhận giá trị nhỏ như 500 hay không: không kiểm chứng được, giữ theo lời giảng.
6. Tình trạng duy trì của Browser Tools MCP (AgentDesk): nguồn mâu thuẫn (README nói 2.0 là bản viết lại, một trang tổng hợp nói dự án ngừng). Bài không khẳng định gì về tình trạng này.
7. "Chrome Attention" ở 1:04:07 là Claude for Chrome hay Chrome DevTools MCP: không xác định được. Bài giữ cách viết chung của người viết và chỉ giới thiệu `chrome-devtools-mcp` như một lựa chọn hiện có.
8. Tên model "yếu, đời cũ" ở 1:17:01, tên repo được đóng gói bằng Repomix (117.000 token), tên file PRD nguồn, nội dung prompt update task: không dựng lại được, giữ như người viết.
9. Giao diện web repomix.com có đủ các tuỳ chọn bỏ comment, include, ignore như lời giảng hay không: README chỉ xác nhận cho CLI.
10. Lệnh `npx repomix --remote ...`: các cờ lấy từ README; tiền tố `npx` là cách chạy thông dụng, README trong lần fetch ghi `repomix --remote`.
11. Đường dẫn chính xác của file task (`tasks.json`) trong `.taskmaster`: không fetch được, bài không ghi.
12. Tình trạng model Gemini và giới hạn context 1 triệu token tính đến 11/2026: không kiểm tra, bài giữ nhãn "tại thời điểm ghi hình".
13. Câu SQL tạo tài khoản chỉ đọc là cú pháp MySQL chuẩn, viết theo hiểu biết chung, không đối chiếu tài liệu trong phiên này.
14. Các file được liên kết ở thanh điều hướng (`03-...`, `05-...`, `README.md`) do agent khác tạo, không kiểm tra.

### Báo cáo audit: Bài 5 (Rules, n8n, RAG)

- Bài: `vibe-coding/05-rules-n8n-va-rag.md`
- Transcript: `vibe-coding/tai-lieu/05-rules-n8n-va-rag/transcript.txt` (đã đọc hết 1347 dòng)
- Ngày audit: 2026-11-29. Số dòng bài: 816 trước, 958 sau.

#### Bảng phát hiện

| # | Vị trí | Loại | Nội dung | Cách xử lý | Nguồn |
|---|---|---|---|---|---|
| 1 | Hexagonal architecture nhìn nhanh, đoạn mở | Sai kỹ thuật | Bài viết "clean architecture hay còn gọi là hexagonal; về bản chất là một" (theo lời giảng 6:12). Hai kiến trúc cùng họ, không đồng nhất. | Sửa câu: giữ ý giảng viên, nói rõ cùng nguyên tắc dependency hướng vào trong nhưng khác tác giả, số lớp, tên gọi. | Kiến thức nền (không fetch) |
| 2 | Dependency hướng vào tâm | Bổ sung sư phạm | Bài không nhắc thuật ngữ port/adapter dù đang dạy "ports and adapters". | Thêm một câu gắn interface = port, class implement = adapter. | Kiến thức nền |
| 3 | Thứ tự tạo một module mới | Bổ sung sư phạm | Chia command/query không có tên gọi để người học tra cứu. | Thêm hai câu: command-query separation, lợi ích với AI qua tên file. | Kiến thức nền |
| 4 | File master context và kỹ thuật link file | Bổ sung sư phạm | Chỉ mô tả bằng lời "for complete pattern + link file", chưa có ví dụ. | Thêm khối markdown minh hoạ (ghi rõ là minh hoạ). | Transcript 24:22–24:48 |
| 5 | Rule là gì và nằm ở đâu | Bổ sung sư phạm | "Có công cụ gọi là instruction" không có ví dụ; transcript 1:12:45 nghe không ra tên. | Giữ nguyên việc giảng viên không nêu tên, thêm ví dụ kiểm chứng được: GitHub Copilot custom instructions. | https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions |
| 6 | Rule là gì và nằm ở đâu | Lỗi thời | "Rules and Memory", global rule nằm trong cài đặt là giao diện 2025. Nay: Customize → Rules, User Rules, Team Rules, thứ tự ưu tiên Team → Project → User. | Thêm khối Cập nhật (11/2026). | https://cursor.com/docs/rules |
| 7 | Rule là gì và nằm ở đâu | Lỗi thời | Bài không nhắc AGENTS.md, nay được Cursor và nhiều công cụ đọc, do Agentic AI Foundation (Linux Foundation) bảo trợ. | Đưa vào khối Cập nhật. | https://agents.md/ , https://cursor.com/docs/rules |
| 8 | Rule là gì và nằm ở đâu | Lỗi thời | Tài liệu Windsurf nay redirect sang Devin Desktop; rule ở `.devin/rules/`, `.windsurf/rules/` cũ vẫn đọc; bốn trigger `always_on`, `glob`, `model_decision`, `manual`. | Đưa vào khối Cập nhật. | https://docs.devin.ai/desktop/cascade/memories |
| 9 | Rule và các lớp system prompt | Bổ sung sư phạm | Bài nói rule "được nạp lại mỗi lần gọi" nhưng không nói gì về prompt caching, dễ hiểu thành trả đủ tiền mỗi lần. | Thêm một đoạn: caching giảm tiền, không giảm chỗ chiếm trong context. | https://openrouter.ai/docs/guides/best-practices/prompt-caching |
| 10 | Rule và các lớp system prompt | Bổ sung sư phạm (ghi rõ quan điểm) | Nhận định "hãng tối ưu token để có lời nên model kém hơn" là quan điểm, không kiểm chứng được. | Giữ, chèn chú thích là quan điểm cá nhân. | Transcript 1:31:02–1:31:31 |
| 11 | Tạo project rule | Lỗi thời | Cách tạo rule hiện tại: `/create-rule` hoặc Customize → Rules → Add Rule; file `.md` trong `.cursor/rules` bị bỏ qua. | Thêm khối Cập nhật. | https://cursor.com/docs/rules |
| 12 | Cấu tạo của một file rule (mục mới) | Bổ sung sư phạm | Writer không chắc frontmatter nên bỏ. Đã kiểm chứng: `.mdc`, ba trường `description`, `globs`, `alwaysApply`. | Thêm bảng ba trường và một file `swagger.mdc` hoàn chỉnh (ghi rõ nội dung là minh hoạ). | https://cursor.com/docs/rules |
| 13 | Bốn kiểu áp dụng | Bổ sung sư phạm | Bốn tên kiểu đúng với tài liệu Cursor hiện tại; thiếu ánh xạ sang frontmatter. | Thêm cột Frontmatter vào bảng; ghi nhận xét "ngáo ngơ" là trải nghiệm 2025. | https://cursor.com/docs/rules |
| 14 | Bốn kiểu áp dụng | Lỗi thời | Cursor có Agent Skills (`SKILL.md`, nạp theo mô tả, tài liệu chi tiết đọc khi cần), cùng ý tưởng với kỹ thuật link file. | Thêm khối Cập nhật. | https://cursor.com/docs/context/skills |
| 15 | Viết pattern | Bổ sung sư phạm | Chưa giải thích `*` và `**`; transcript không rõ đuôi `.yaml` hay `.yml`. | Thêm hai câu về glob và lưu ý đuôi file. | Kiến thức nền |
| 16 | Demo 1 bước 2; FAQ câu chào | Bỏ sót | Giảng viên chỉ cách để lượt nào cũng chào: ghi "every time" trong rule. | Bổ sung vào Demo 1 và FAQ. | Transcript 46:31 |
| 17 | Demo 2, mục "Những điều cần biết" | Hiểu sai transcript | Bài khẳng định "mỗi lần đụng file khớp pattern, rule lại được nạp"; giảng viên nói rõ mình không chắc ở bước trung gian. | Viết lại: nêu điều thấy trên giao diện và sự không chắc chắn của giảng viên. | Transcript 55:30–55:51 |
| 18 | Demo 3, hạn mức model free | Sai kỹ thuật | "Duy trì từ 10 USD credit" chưa chính xác: điều kiện là đã từng mua ít nhất 10 credit; 1000 so với 50 request/ngày; 20 request/phút. | Giữ câu gốc, thêm số liệu chính thức (đã kiểm tra, vẫn đúng 11/2026). | https://openrouter.ai/docs/api/reference/limits |
| 19 | Demo 3, tên model và giá | Lỗi thời | GLM 4.5/4.6, DeepSeek V3.1, giá 0,8 USD là thời điểm 10/2025; không kiểm chứng được giá hiện tại. | Không đoán; thêm lời khuyên chọn model theo danh sách hiện có. | Không có (xem mục không kiểm chứng) |
| 20 | Demo 4, Simple Memory | Sai kỹ thuật | Bài viết "lưu ngay trong phiên làm việc" (giảng viên nói "session trình duyệt"). Thực tế lưu trong dữ liệu workflow của n8n; không dùng ở queue mode. Tên tham số là Context Window Length. | Sửa mô tả và thêm cảnh báo. | https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.memorybufferwindow/ |
| 21 | Demo 6 | Bổ sung sư phạm | Chưa giải thích vòng lặp agent (gọi tool rồi gọi LLM lại) và giới hạn Max Iterations. | Thêm một đoạn ngắn. | https://docs.n8n.io/integrations/builtin/cluster-nodes/root-nodes/n8n-nodes-langchain.agent/tools-agent/ |
| 22 | Vì sao cần RAG, thí nghiệm | Bổ sung sư phạm | Không có code cho Code tool (transcript không nghe được). | Thêm ví dụ tối thiểu, ghi rõ không phải code gốc. | Transcript 1:36:38–1:37:25 |
| 23 | Demo 7 bước 1 | Bổ sung sư phạm | Chưa định nghĩa "index". | Thêm một câu. | Kiến thức nền |
| 24 | Demo 7 bước 1 | Bổ sung sư phạm | Chưa giải thích vì sao index 512 lỗi: model mặc định 1536, 512 chỉ có khi gửi tham số `dimensions`. | Thêm đoạn giải thích và quy tắc an toàn. | https://developers.openai.com/api/docs/guides/embeddings |
| 25 | Demo 7 bước 1 | Lỗi thời | Gói miễn phí Pinecone: hiện tối đa 5 index, 2 GB, 1 project, AWS us-east-1. | Thêm khối Cập nhật. | https://www.pinecone.io/pricing/ |
| 26 | Demo 7 bước 2, Code node | Bổ sung sư phạm | Giảng viên nói Code node phải trả object, khác Code tool; bài chưa nêu khác biệt. | Thêm giải thích và `return [{ json: { content } }];` (minh hoạ). | Transcript 1:48:33–1:48:41 |
| 27 | Demo 7 bước 2, text splitting | Bổ sung sư phạm | Chế độ Simple: Recursive Character Text Splitter, chunk 1000, overlap 200. | Bổ sung chi tiết. | https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.documentdefaultdataloader/ |
| 28 | Demo 7 bước 2, lưu ý OpenRouter | Lỗi thời | OpenRouter nay có API embeddings (có `openai/text-embedding-3-small`). Không thấy node embedding OpenRouter chính thức của n8n; cách đổi Base URL cho kết quả không đồng nhất trên diễn đàn (đến 7/2026). | Thêm khối Cập nhật, khuyên dùng key OpenAI nếu cần chắc chắn. | https://openrouter.ai/docs/api/reference/embeddings , https://community.n8n.io/t/openrouter-embeddings-model-node/217612 , https://github.com/cocoindex-io/cocoindex/pull/1359 |
| 29 | Demo 7 bước 3 | Sai kỹ thuật | Bài để "đơn vị" chung chung; giảng viên nói "từ/chữ/token". Tài liệu n8n: chunk size là số ký tự. 88 chunk cho bài ~2k token khớp với ký tự. | Ghi rõ đơn vị ký tự, nêu bằng chứng, sửa nhãn sơ đồ mermaid. | https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.textsplitterrecursivecharactertextsplitter/ |
| 30 | Demo 7 bước 3 | Bổ sung sư phạm | Chưa giải thích "recursive" nghĩa là gì và vì sao tốt hơn cắt cứng. | Thêm một đoạn. | Cùng nguồn #29 |
| 31 | Demo 7 bước 4, chi phí | Sai kỹ thuật | "Embedding là phần tốn tiền" sai thực tế. Giá `text-embedding-3-small` 0,02 USD/1M token; lượt nạp demo < 0,0001 USD; 0,52 USD là usage khác (chính giảng viên nói "chưa tính vô"). | Viết lại: nêu nhận xét gốc, sửa bằng bảng giá, chỉ ra chi phí thật của RAG, giữ ý chọn model theo chất lượng tiếng Việt. | https://developers.openai.com/api/docs/models/text-embedding-3-small , https://developers.openai.com/api/docs/guides/embeddings ; transcript 1:45:53, 2:03:17–2:04:13, 2:10:07 |
| 32 | Demo 7 bước 5 | Bổ sung sư phạm | Thiếu tên chế độ của node Pinecone Vector Store để người học tìm đúng. | Thêm tên hai chế độ. | https://docs.n8n.io/integrations/builtin/cluster-nodes/root-nodes/n8n-nodes-langchain.vectorstorepinecone/ |
| 33 | Demo 7 bước 6, token | Bổ sung sư phạm | Bài ngụ ý RAG luôn rẻ hơn; giảng viên không đọc số. Với tài liệu ngắn, thêm lượt gọi tool có thể tốn hơn. | Thêm góc nhìn cân bằng. | Transcript 2:07:47–2:08:31 |
| 34 | Demo 7 bước 6, nguyên nhân sai | Bỏ sót | Giảng viên còn nêu limit thấp khiến agent phải truy vấn nhiều lần. | Thêm nguyên nhân thứ ba (cả ở FAQ). | Transcript 2:08:58–2:09:06 |
| 35 | Demo 7 bước 6 | Bỏ sót | Giảng viên tự nhận câu hỏi thử quá khớp chữ, chưa cho thấy so khớp ngữ nghĩa. | Bổ sung kèm gợi ý câu hỏi diễn đạt lại. | Transcript 2:06:29–2:06:41 |
| 36 | Chọn chunk size thế nào | Bổ sung sư phạm (quan điểm) | "500 từ là quá lớn" là cảm nhận, không phải chuẩn. | Giữ, ghi rõ là quan điểm, thêm mốc mặc định n8n và cách thử có hệ thống. | Cùng nguồn #27 |
| 37 | Vector search hoạt động thế nào | Bổ sung sư phạm | Giải thích cosine quá mỏng ("tích vô hướng của cosin" trong lời giảng). | Thêm ví dụ ba câu và định nghĩa cosine similarity. | https://developers.openai.com/api/docs/guides/embeddings |
| 38 | Vector search, full-text, hybrid (mục con mới); FAQ full-text | Sai kỹ thuật (thiếu cân bằng) | Bài chỉ nêu điểm yếu của full-text. Thực tế full-text mạnh ở khớp chính xác, vector yếu ở đó; hybrid search kết hợp. | Thêm bảng so sánh ba cách; bổ sung FAQ (ghi rõ là bổ sung của người soát bài); sửa bullet tóm tắt. | https://docs.pinecone.io/guides/search/hybrid-search |
| 39 | Lỗi thường gặp và mẹo | Bổ sung sư phạm | Thiếu hai lỗi vừa phát hiện. | Thêm bullet "nhầm đơn vị chunk size" và "tưởng embedding đắt". | #29, #31 |
| 40 | Câu hỏi thường gặp | Hình thức (đối chiếu) | Đã đối chiếu 10 câu với transcript: tất cả câu trả lời có căn cứ trong lời giảng, giữ hết. Thêm một câu "Embedding có đắt không?". | Giữ 10 câu, sửa 3 câu (chào, full-text, RAG sai), thêm 1 câu. | Transcript 31:25, 46:23, 29:29, 1:13:17, 1:21:36, 1:42:02, 2:13:06, 2:08:49 |
| 41 | Bài tập thực hành (mục mới) | Bổ sung sư phạm | Bài chưa có bài tập. | Thêm 5 bài tập trước Tóm tắt; cập nhật Mục lục. | — |
| 42 | Tóm tắt | Hình thức | Tóm tắt chưa phản ánh các sửa đổi. | Sửa 3 bullet, thêm 1 bullet về chi phí embedding. | — |
| 43 | Toàn bài | Hình thức | Kiểm tra: liên kết nội bộ khớp heading, thứ tự mục lục khớp, 42 dấu fence (chẵn), 8 khối mermaid cân subgraph/end và ngoặc kép, không còn ký tự lỗi, không có tên riêng học viên, không có key. | Không cần sửa. | Script kiểm tra cục bộ |

#### Giải quyết ghi chú của writer

- Bốn kiểu áp dụng và định dạng `.mdc`: xác nhận đúng, đã bổ sung frontmatter (#12, #13).
- Chi phí embedding: đã sửa bằng bảng giá (#31).
- Đơn vị chunk 60/10: ký tự (#29).
- OpenRouter không có embedding: đúng lúc ghi hình, nay đã có (#28).
- Vector và full-text: đã thêm hybrid search (#38).
- "Clean = hexagonal": đã sửa (#1). "BLoC của Google": writer đã bỏ, giữ nguyên.
- Phím tắt "Shift Command B": không ghi phím, giữ cách viết "command palette" của writer; đã thêm cách tạo rule hiện tại (#11).
- Các tên nghe không rõ ("J scale", công cụ dùng chữ instruction, "C lẫn marketing", "bom"): không dựng lại được, giữ cách lược của writer.

#### Những điểm không kiểm chứng được

1. Windsurf từng đọc file theo từng chunk 250 dòng (29:35): không tìm được nguồn; bài giữ dạng "trước đây, theo giảng viên".
2. Giá DeepSeek V3.1 (0,8 USD/1M output) và đánh giá GLM 4.5/4.6 tại 10/2025; tình trạng và giá hiện tại của các model này chưa tra.
3. Chi tiết "bão đạt cấp 11 khi đổ bộ Móng Cái": chỉ khớp với bài báo giảng viên dùng (bài dự báo), không đối chiếu được bài gốc.
4. Ngày chính xác OpenRouter ra API embeddings: chỉ có bằng chứng gián tiếp sớm nhất là 2/12/2025 (PR của CocoIndex).
5. Việc n8n không có node embedding OpenRouter chính thức: chỉ là "không tìm thấy" qua tìm kiếm và diễn đàn, không phải khẳng định từ n8n.
6. Node Embeddings OpenAI của n8n có tuỳ chọn Dimensions hay không: trang tài liệu fetch được không liệt kê; bài chỉ nói ở mức API của OpenAI.
7. Hành vi nạp lại rule của Cursor ở các bước trung gian của agent: tài liệu chỉ nói rule được đính khi file khớp nằm trong context.
8. Tình trạng hiện tại của cursor.directory và extension xem OpenAPI: chưa tra.
9. Nhãn "Rules and Memory" đúng với giao diện Cursor lúc ghi hình: không có bản lưu để đối chiếu.
10. Khoản 0,52 USD trên trang usage là của việc gì: chỉ suy luận từ bảng giá và lời giảng viên.
11. Các nhận định nền không fetch nguồn trong phiên này: xuất xứ clean architecture và hexagonal, tên gọi CQS/CQRS, việc search engine full-text hỗ trợ vector search.
12. Mermaid chưa render bằng công cụ; chỉ kiểm tra cân bằng cấu trúc bằng script.

### Audit bài 8 — Claude Code: commands, subagents, Spec Kit, hooks

Ngày audit: 2026-11-29. File đã sửa: `vibe-coding/08-claude-code-commands-va-subagents.md` (688 dòng trước, 882 dòng sau). Transcript đã đọc hết (1.109 dòng).

Nguồn chính (đều truy cập ngày 2026-11-29):

- S1 Skills / custom commands: https://code.claude.com/docs/en/slash-commands (chuyển về trang skills)
- S2 Subagents: https://code.claude.com/docs/en/sub-agents
- S3 Hooks guide: https://code.claude.com/docs/en/hooks-guide
- S4 Model config: https://code.claude.com/docs/en/model-config
- S5 Commands (built-in): https://code.claude.com/docs/en/commands
- S6 Interactive mode (phím tắt): https://code.claude.com/docs/en/interactive-mode
- S7 Memory / CLAUDE.md: https://code.claude.com/docs/en/memory
- S8 Prompt caching + bảng giá: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- S9 Tools reference: https://code.claude.com/docs/en/tools-reference
- S10 Plugins overview: https://code.claude.com/docs/en/plugins/overview
- S11 MCP: https://code.claude.com/docs/en/mcp
- S12 Spec Kit README: https://raw.githubusercontent.com/github/spec-kit/main/README.md
- S13 Spec Kit integrations: https://github.github.io/spec-kit/integrations/index.html , https://github.github.io/spec-kit/integrations/claude.html , https://github.github.io/spec-kit/integrations/cli.html
- S14 Spec Kit existing projects: https://github.github.io/spec-kit/how-to/existing-projects.html

#### Bảng phát hiện

| # | Vị trí trong bài | Loại | Nội dung | Cách xử lý | Nguồn |
|---|---|---|---|---|---|
| 1 | Tạo custom command → đoạn về `model` | Sai kỹ thuật | Bài chép lời giảng "ghi `sonnet 4.5` là Claude Code hiểu". Trường `model` chỉ nhận alias, model ID đầy đủ hoặc `inherit`; tên sai không được kiểm tra trước, trường lạ bị bỏ qua im lặng. | Giữ lời giảng, thêm đoạn đính chính + ví dụ header dùng alias; thêm mục vào "Lỗi thường gặp", FAQ, Tóm tắt. | S1, S2, S4 |
| 2 | Cùng chỗ | Lỗi thời | "Chỉ có Sonnet 4.5 và Opus 4.1; gói 20 USD không có Opus". | Thêm khối Cập nhật: alias `sonnet`/`opus`/`haiku`/`fable` (Sonnet 5.5, Opus 5.5, Haiku 5.5, Fable 5.2), mặc định Opus 5.5 trên mọi gói kể cả Pro, Opus 4.1 đã ngừng. | S4, S8 |
| 3 | Slash command là gì | Lỗi thời | Custom command đã gộp vào skills; `.claude/commands` là định dạng cũ còn chạy; Claude có thể tự gọi; `disable-model-invocation`; skill thắng khi trùng tên. | Thêm khối Cập nhật + câu FAQ mới "command và skill khác nhau thế nào". | S1 |
| 4 | Truyền argument | Lỗi thời | Tài liệu hiện tại: `$ARGUMENTS[N]` đánh số từ 0, `$N` là viết tắt, nên `$1` là tham số thứ hai; không có placeholder thì tự nối `ARGUMENTS: ...`. | Thêm khối Cập nhật, khuyên thử trên bản đang cài. | S1 |
| 5 | Bảng header, dòng `allowed-tools` | Sai kỹ thuật | Bài mô tả là "tool được phép dùng, không khai báo thì kế thừa". Hiện tại: là danh sách tool được dùng không cần hỏi quyền trong lượt đó, cấp thêm chứ không thu hẹp. | Sửa ô bảng, giữ lời giảng và ghi rõ diễn đạt của tài liệu. | S1 |
| 6 | Demo fe-implement, bước 3; Lỗi thường gặp | Lỗi thời | "Phải thoát và mở lại để nhận lệnh mới". Hiện skills được theo dõi trực tiếp; `/reload-skills` quét lại cả skills lẫn commands. | Giữ bước gốc (ghi "trong buổi học"), thêm khối Cập nhật; sửa mục lỗi thường gặp. | S1, S5 |
| 7 | Demo fe-implement, bước 2 | Hình thức | Placeholder `<file rule frontend của project>`. | Thay bằng tên ví dụ `docs/frontend-rules.md`, ghi rõ là tên ví dụ vì transcript không bắt được. FAQ CLAUDE.md nhắc thêm `.claude/rules/` theo tài liệu. | S7 |
| 8 | Cây thư mục `.claude` | Sai kỹ thuật | Ghi "settings" chung chung cho file chứa lệnh đã cho phép. | Sửa thành `settings.local.json`; thêm câu về `~/.claude/commands` cho command dùng chung. | S3 (bảng vị trí settings) |
| 9 | Prompt caching | Bổ sung sư phạm | Bài chưa giải thích cache hoạt động thế nào (so khớp prefix, thứ tự tools → system → messages). | Thêm câu giải thích cơ chế. | S8 |
| 10 | Prompt caching | Sai kỹ thuật (thiếu) | "Rẻ hơn 10 lần" đúng với cache read 0,1x, nhưng thiếu cache write 1,25x và TTL 5 phút. Giảng viên chỉ bảng giá nhưng bài không có số. | Thêm số của Sonnet 4.5 (3 USD / 0,30 USD), hai lưu ý write và TTL. | S8 |
| 11 | Prompt caching | Sai kỹ thuật (mức độ) | Lợi ích của việc đặt `$ARGUMENTS` cuối một command ngắn bị nói quá: phần cache lớn là tool, system prompt, lịch sử đứng trước command; ngưỡng tối thiểu cache 1.024 token (Sonnet 4.5). | Thêm đoạn "Lợi ích thực tế lớn đến đâu", giữ nguyên tắc tĩnh trước động sau; ghi nhận định về quota là của giảng viên. Sửa Tóm tắt. | S8, S5 (`/reload-plugins` cảnh báo đổi tool làm mất cache) |
| 12 | Prompt caching | Lỗi thời | Hệ số cache read của model mới (0,05x với Opus/Sonnet 5.5), ngưỡng 512 token. | Thêm khối Cập nhật. | S8 |
| 13 | Quan sát agent → output lệnh | Bỏ sót | 1:00:54: `Ctrl+O` chưa hiện hết, giảng viên nhắc `Ctrl+E`. | Thêm một câu, đối chiếu tài liệu (Ctrl+E bật tắt hiện toàn bộ trong transcript viewer, classic renderer). | S6 |
| 14 | Quan sát agent → dùng lệnh thay vì đọc file | Bỏ sót + bổ sung sư phạm | 1:00:47: agent chỉ đọc 50 dòng đầu. Bài nói "viết rule" nhưng không có ví dụ rule. | Thêm chi tiết 50 dòng và một ví dụ rule hai dòng (ghi rõ là minh hoạ). | Transcript |
| 15 | Nhận xét về công cụ | Bỏ sót | 1:56:26: ước lượng "gấp ba gấp bốn lần" so với Cursor. | Thêm con số, ghi rõ là quan điểm cá nhân, không phải số đo. | Transcript |
| 16 | Demo lập kế hoạch, bước 3 | Hiểu sai transcript | Bài viết "sau lượt chạy này mức sử dụng tăng khoảng 7%". Lời giảng (56:03): "nãy giờ chạy nhẹ nhẹ… 7% trong 5 tiếng", tức tính từ đầu buổi. | Sửa câu. | Transcript |
| 17 | Demo lập kế hoạch, bước 2 | Bỏ sót | 49:03–49:17: dòng research event-driven được thêm có chủ ý vì nếu không agent tự phân tích hết, không thấy context phình. | Thêm một câu. | Transcript |
| 18 | Demo lập kế hoạch, ghi nhận | Bỏ sót | 54:34, 1:10:20, 1:49:53: plan dùng UUID v4, giảng viên thấy "cấn", muốn ID thường hoặc v7. Người viết bỏ vì "không có kết luận". | Thêm một gạch đầu dòng; phần lý do kỹ thuật ghi rõ là bổ sung, không phải lời giảng. | Transcript |
| 19 | Demo lập kế hoạch, từ khoá `think` | Lỗi thời | Hiện chỉ `ultrathink` có tác dụng; "think hard" là chữ thường; có `/effort`. | Thêm khối Cập nhật. | S4 |
| 20 | Đặc điểm của subagent | Bổ sung sư phạm | Giải thích mỏng với người mới: chưa nói subagent không thấy hội thoại chính, chưa có tiêu chí khi nào dùng. | Thêm đoạn ví von + bảng ba câu hỏi quyết định. | S2 |
| 21 | Hai cách tạo subagent | Lỗi thời | `/agents` sau v2.1.197 chỉ in lời nhắc, không còn wizard. | Thêm khối Cập nhật; thêm câu về `~/.claude/agents` và thứ tự ưu tiên. | S2, S5 |
| 22 | Demo subagent, bước 2 | Bổ sung sư phạm + sai kỹ thuật (thiếu) | Khối cấu trúc file toàn placeholder; chưa nói giá trị hợp lệ của `tools`, `model`, `color`. | Thêm ví dụ `code-reviewer` nguyên văn từ tài liệu và đoạn giải thích trường. | S2, S9 |
| 23 | Demo subagent, bước 3 | Hiểu sai transcript (nhẹ) | 1:17:13: giảng viên nói đó là các MCP phải cài, bỏ "hai con". | Sửa câu. | Transcript |
| 24 | Demo subagent, bước 4 | Lỗi thời | "Phải thoát mở lại"; danh sách built-in. Hiện thư mục agents được theo dõi; built-in gồm Explore, Plan, general-purpose, claude, statusline-setup, claude-code-guide, web-fetch. | Thêm khối Cập nhật. | S2 |
| 25 | Demo subagent, bước 5 | Lỗi thời (thiếu) | Cách gọi thứ ba: `@` mention / `@agent-<name>`. | Thêm một câu. | S2 |
| 26 | Hand-off | Bổ sung sư phạm | Chỉ có nguyên tắc, không có ví dụ làm được. | Thêm mẫu mục "Hand-off" cho system prompt subagent (ghi rõ là minh hoạ). | — |
| 27 | Hand-off | Lỗi thời | Subagent lồng nhau (3 tầng), chạy nền, trường mới (`skills`, `mcpServers`, `permissionMode`, `maxTurns`, `memory`, `isolation`), skill `context: fork`. | Thêm khối Cập nhật. | S1, S2 |
| 28 | Spec Kit → Cài đặt | Bỏ sót (placeholder) | "Lệnh cài xem README". | Thêm lệnh thật: `uv tool install specify-cli`, `specify init my-project --integration claude`, `specify init --here --force --integration claude`; ghi rõ lấy từ tài liệu hiện tại. | S12, S13, S14 |
| 29 | Spec Kit | Lỗi thời | `--ai` → `--integration`; cài thành skills, gọi `/speckit-specify` (gạch ngang) thay vì `/speckit.specify`; thêm `/speckit-converge`; hơn 40 tích hợp, không thấy Windsurf. | Thêm khối Cập nhật. | S12, S13 |
| 30 | Spec Kit → cuối mục | Bổ sung sư phạm | Người mới khó thấy khác biệt specify và plan. | Thêm ví dụ áp vào project mạng xã hội; trỏ sang demo ở bài 9; ghi so sánh với BMAD là quan điểm. | — |
| 31 | Hooks → bảng sự kiện | Lỗi thời | Thêm nhiều sự kiện (SessionEnd, SubagentStart, PostToolUseFailure, PermissionRequest, PostCompact, FileChanged, InstructionsLoaded…); `MultiEdit` không còn trong tools reference; các kiểu hook `http`, `mcp_tool`, `prompt`, `agent`. | Thêm khối Cập nhật. | S3, S9 |
| 32 | Hooks | Bỏ sót (placeholder) + bổ sung sư phạm | Không có JSON cấu hình nào. | Thêm tiểu mục "Cấu hình một hook": vị trí file settings, JSON PostToolUse/Prettier nguyên văn tài liệu, JSON stdin mẫu, ý nghĩa exit 0 và exit 2, `/hooks`. | S3 |
| 33 | Hooks → ví dụ | Bỏ sót | Lệnh cụ thể của ví dụ log bash, ví dụ notification, ví dụ chặn sửa file nhạy cảm (1:41:46 transcript mơ hồ). | Bổ sung lệnh theo tài liệu; ví dụ thứ tư ghi rõ độ chắc thấp. | S3 |
| 34 | Hooks → ý tưởng tiết kiệm token | Sai kỹ thuật | PreToolUse chạy sau khi model đã sinh xong tham số tool (gồm nội dung file), nên chặn ở đó không tiết kiệm token output. | Giữ ý tưởng, thêm lưu ý và hướng thay thế (hook Stop + script + model rẻ). | S3 (cấu trúc `tool_input`) |
| 35 | Demo backend, bước 1 | Bỏ sót | 1:45:55: model đời trước "gãy" với lệnh lớn. | Thêm một câu. | Transcript |
| 36 | Demo backend, bước 5 | Bỏ sót + bổ sung sư phạm | 1:51:17: agent tạo bảng qua MCP không hỏi, giảng viên bất ngờ. | Thêm đoạn cảnh báo an toàn khi MCP có quyền ghi database. | Transcript |
| 37 | Demo backend, bước 4 và 7 | Lỗi thời | Kiểm tra MCP bằng `/mcp`; quản lý background task bằng `/tasks` (alias `/bashes`). | Thêm `/mcp` vào bước 4, khối Cập nhật ở bước 7, sửa mục lỗi thường gặp. | S5, S6, S11 |
| 38 | FAQ CLAUDE.md | Sai kỹ thuật (thiếu) | "Thư mục con đều tính hết" đúng nhưng nạp theo yêu cầu khi Claude đọc file trong thư mục đó. | Bổ sung thời điểm nạp và `.claude/rules/` với `paths`. | S7 |
| 39 | Bảng lệnh built-in | Bổ sung sư phạm | Transcript 15:13 nghe "contact" (context hay compact). Cả hai lệnh đều tồn tại. | Giữ `/context`, thêm `/compact` và phân biệt với `/clear`. | S5 |
| 40 | Chuẩn bị | Hình thức | "(xem bài trước)" trỏ ngầm tới bài 5, vốn không dạy cài Claude Code. | Sửa lời dẫn. | — |
| 41 | Mục lục, cuối bài | Hình thức + bổ sung sư phạm | Chưa có bài tập. | Thêm `## Bài tập thực hành` (5 bài) trước Tóm tắt, cập nhật Mục lục. | — |
| 42 | Tóm tắt | Hình thức | Đồng bộ với các sửa đổi (skills, model, cache, restart, Spec Kit, hooks). | Sửa bốn gạch đầu dòng. | — |

Kiểm tra hình thức sau khi sửa: 20 mục trong Mục lục khớp 20 heading cấp 2; 48 dấu rào code (chẵn); 5 khối mermaid giữ nguyên, cú pháp hợp lệ khi đọc tay (chưa render bằng công cụ); 0 ký tự "�"; không có tên học viên; liên kết nội bộ đều trỏ tới file tồn tại.

#### Số phát hiện theo loại

- Bỏ sót: 9 (#13, 14, 15, 17, 18, 28, 33, 35, 36)
- Hiểu sai transcript: 2 (#16, 23)
- Sai kỹ thuật: 8 (#1, 5, 8, 10, 11, 22, 34, 38)
- Lỗi thời: 13 (#2, 3, 4, 6, 12, 19, 21, 24, 25, 27, 29, 31, 37)
- Bổ sung sư phạm: 7 (#9, 20, 26, 30, 32, 39, 41)
- Hình thức: 3 (#7, 40, 42)

(Một số mục thuộc hai loại; mỗi mục được đếm theo loại chính.)

#### Những điểm không kiểm chứng được

1. Cache hit có làm quota gói subscription hao chậm hơn không. Không tìm thấy tài liệu nêu cách tính quota theo token cache; bài ghi là nhận định của giảng viên.
2. Thêm MCP server giữa phiên có cần khởi động lại không. Trang MCP không nói rõ; bài giữ cách làm trong buổi học và khuyên kiểm tra bằng `/mcp` trước.
3. `.claude/commands/` có được theo dõi trực tiếp như `.claude/skills/` không. Tài liệu chỉ khẳng định việc theo dõi cho skills, và `/reload-skills` quét lại cả hai; bài viết theo đúng mức đó.
4. Cờ `--ai` của `specify init` còn được chấp nhận không. Tài liệu hiện tại chỉ có `--integration`; chưa chạy thử CLI.
5. Tên lệnh Spec Kit đúng tại thời điểm ghi hình. Transcript nghe "paskit. Pacify" nên bài ghi dạng dấu chấm `/speckit.specify`; đây là suy đoán có cơ sở, không có nguồn xác nhận theo ngày.
6. `$1` là tham số thứ nhất hay thứ hai trong file `.claude/commands` kiểu cũ ở bản hiện tại. Tài liệu skills nói `$N` đánh số từ 0; chưa chạy thử trên command kiểu cũ.
7. Phím tắt quản lý background task (mũi tên xuống, Enter, `k`, Esc) ở bản hiện tại. Tài liệu chỉ nêu `/tasks`; bài giữ phím theo lời giảng và thêm `/tasks`.
8. `Ctrl+O` "nhấn lại để thu gọn" và việc `Ctrl+E` có ở bản ghi hình: theo lời giảng; tài liệu hiện tại mô tả `Ctrl+O` là bật tắt transcript viewer.
9. Các chi tiết người viết đã đánh dấu độ chắc thấp vẫn giữ nguyên trạng: tên repo subagent (nhiều khả năng VoltAgent/awesome-claude-code-subagents), hai công cụ bị xoá khỏi `tools` (có thể SonarQube và Semgrep), hạng mục "Accessibility 72", độ dài file plan "khoảng 2.000 dòng", lỗi thư viện ở 23:41, đoạn 1:53:45 ("nguy hiểm… bỏ qua").
10. Ví dụ hook format Markdown bằng Python (giảng viên đọc từ tài liệu cũ) không còn trong trang hooks-guide hiện tại; bài giữ theo lời giảng.
11. Nhận định "Opus 4.1 chỉ có ở gói Max" tại thời điểm ghi hình: không tìm lại được trang giá cũ để đối chiếu; bài giữ kèm "tại thời điểm ghi hình".
12. Mermaid chưa được render bằng công cụ, chỉ rà cú pháp bằng mắt (các khối này không bị sửa trong lượt audit).

### Audit — Bài 9: Tổng kết khoá học

File bài: `vibe-coding/09-tong-ket-khoa-hoc.md` (470 dòng trước, 595 dòng sau). Ngày audit: 2026-11-29. Transcript đã đọc hết (702 dòng).

#### Bảng phát hiện

| # | Vị trí | Loại | Nội dung | Cách xử lý | Nguồn |
|---|---|---|---|---|---|
| 1 | Đoạn mở đầu | hình thức | Bài ghi "khoảng năm 2025"; transcript 1:20:22 nói "bây giờ là tháng 10", khớp với Sonnet 4.5 và DevDay 6/10/2025. | Sửa thành "khoảng tháng 10/2025", giải thích quy ước khối Cập nhật. | transcript 1:20:22 |
| 2 | Chuẩn bị | lỗi thời | Windsurf đã đổi tên thành Devin Desktop; Claude Sonnet 4.5 deprecated 30/9/2026, ngừng 30/11/2026. | Thêm khối Cập nhật. | https://devin.ai/desktop ; https://platform.claude.com/docs/en/about-claude/model-deprecations |
| 3 | Chuẩn bị | bổ sung sư phạm | Bài chỉ nói "specify đã cài sẵn", người đọc không biết cài thế nào (mục ghi chú writer). | Thêm mục con "Cài lệnh `specify`": cài uv, `uv tool install specify-cli`, `specify version`, cách chạy thử bằng `uvx`; ghi lệnh cài của README lúc ghi hình. | https://github.github.io/spec-kit/installation.html ; docs/install/uv.md, docs/install/one-time.md trong repo github/spec-kit ; README tag v0.0.62 |
| 4 | Dùng AI để dựng POC nhanh | bổ sung sư phạm | Prompt gốc không được đọc, bài chỉ mô tả tính chất nên người mới khó hình dung. | Thêm một prompt minh hoạ hai phần (ý tưởng + dữ liệu mock), ghi rõ không phải prompt của giảng viên. | transcript 14:43-15:16 |
| 5 | POC, bước 2 | sai kỹ thuật | Bài ghi "DeepSeek 3.1". Tên đúng là DeepSeek V3.1, slug OpenRouter `deepseek/deepseek-chat-v3.1`. | Sửa tên, thêm một câu giải thích OpenRouter. | https://openrouter.ai/deepseek/deepseek-chat-v3.1 |
| 6 | POC, sau bước 3 | lỗi thời | Trạng thái model 11/2026. | Khối Cập nhật: model còn trang trên OpenRouter, giá 0,25-0,50 USD/1M token đầu vào tuỳ nhà cung cấp; khuyên xem danh sách hiện hành. | https://openrouter.ai/deepseek/deepseek-chat-v3.1 |
| 7 | POC, backend | bổ sung sư phạm | Chưa giải thích vì sao cho LLM trả JSON. | Thêm một đoạn ngắn. | transcript 17:33 |
| 8 | Spec Kit là gì | sai kỹ thuật | "Lúc mới ra chỉ dành cho Claude Code và Gemini" (giảng viên nhớ). Bản công bố 2/9/2025 nêu GitHub Copilot, Claude Code, Gemini CLI; Cursor (0.0.27, 12/9), Windsurf (0.0.45, 19/9), Codex (0.0.46, 20/9) thêm sau. | Giữ lời giảng viên, thêm câu đính chính. | https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/ ; https://github.com/github/spec-kit/blob/main/CHANGELOG.md |
| 9 | Spec Kit là gì | lỗi thời | Spec Kit 1.4.5 (25/11/2026), hơn 40 integration; integration Windsurf bị gỡ ở 0.12.2 (30/6/2026, PR #3213); có thêm clarify, checklist, analyze, converge. | Khối Cập nhật. | CHANGELOG ; https://github.github.io/spec-kit/integrations/index.html ; https://github.github.io/spec-kit/quickstart.html ; https://github.com/github/spec-kit/pull/3213 |
| 10 | Bước 1 | lỗi thời | `specify init --here --ai windsurf` đúng lúc ghi hình (README v0.0.62) nhưng cờ `--ai` bị deprecated ở 0.7.1 (15/4/2026) và xoá ở 0.10.0 (9/6/2026). | Giữ lệnh gốc, khối Cập nhật nêu `--integration <khoá>`, `--force`, `specify integration list`. | CHANGELOG ; https://github.github.io/spec-kit/installation.html |
| 11 | Bước 1 | bổ sung sư phạm | Bài không ghi tên thư mục sinh ra. | Thêm `.windsurf/workflows/` và `.specify/`. | AGENTS.md tag v0.0.62 của github/spec-kit |
| 12 | Bước 2 | sai kỹ thuật (đã kiểm, đúng) + lỗi thời | Mục writer nghi ngờ: `/speckit.constitution`. Kết quả: tiền tố `speckit.` được thêm ở 0.0.57 (6/10/2025); README v0.0.55 dùng `/constitution`, v0.0.62 dùng `/speckit.constitution`. Dạng trong bài đúng với thời điểm ghi hình. Hiện nay tên lệnh tuỳ công cụ: `/speckit-...` (Claude Code, Cursor, Copilot, Devin), `/speckit....` (Gemini CLI), `$speckit-...` (Codex). | Giữ lệnh gốc, thêm đoạn giải thích lịch sử tên lệnh và khối Cập nhật. | README các tag v0.0.55 / v0.0.62 ; docs/integrations/{claude,cursor-agent,gemini,codex,devin}.md |
| 13 | Bước 2, bước 3 | bổ sung sư phạm | Thiếu đường dẫn file. | Thêm `.specify/memory/constitution.md`, `specs/`, `spec.md` / `plan.md` / `tasks.md`. | templates/commands/constitution.md, specify.md ; README v0.0.62 |
| 14 | Bước 4 | hình thức (placeholder) | `<link tài liệu cài Tailwind CSS với Vite>` là placeholder. | Thay bằng URL chính thức, ghi rõ giảng viên không đọc link. | https://tailwindcss.com/docs/installation/using-vite |
| 15 | Bước 4 | bổ sung sư phạm | Không nói vì sao AI sai và cài đúng là gì. | Thêm ba bước cài Tailwind v4 với Vite (npm install, plugin, `@import "tailwindcss"`), cách dùng `use context7`. | https://tailwindcss.com/docs/installation/using-vite ; https://github.com/upstash/context7 |
| 16 | Bước 6, mục 1 | hiểu sai transcript (làm rõ) | Bài viết "bản thử nghiệm của bundler" và "không có cờ để tự trả lời". Prompt thật của create-vite lúc đó là "Use rolldown-vite (Experimental)?"; giảng viên chỉ nói không có cờ kiểu `-y`. | Nêu tên `rolldown-vite`, sửa thành "không có cờ kiểu `-y`" theo lời giảng viên. | transcript 44:27-44:41 ; https://vite.dev/guide/rolldown |
| 17 | Bước 6, sau bài học | lỗi thời | Vite 8 (12/3/2026) dùng Rolldown làm bundler duy nhất; có cờ `--no-interactive`. | Khối Cập nhật; bổ sung vào mục Lỗi thường gặp. | https://vite.dev/guide/ ; https://vite.dev/blog/announcing-vite8 |
| 18 | Bước 6, mục 4 | bổ sung sư phạm | TDD chưa được giải thích. | Thêm định nghĩa một câu và ghi workflow implement yêu cầu test trước. | templates/commands/implement.md |
| 19 | Chỉnh giao diện, cách 2 | quan điểm + lỗi thời | "Claude nhìn ảnh yếu" là nhận xét cá nhân năm 2025. | Ghi rõ là quan điểm; thêm lợi ích độc lập của cách 2; khối Cập nhật nêu tài liệu Anthropic và khuyên tự thử. | https://platform.claude.com/docs/en/about-claude/models/overview |
| 20 | Đánh giá Spec Kit | quan điểm | Đánh giá "không có gì đặc biệt", "bỏ test" là quan điểm cá nhân trên demo nhỏ. | Giữ nguyên, thêm một đoạn góc nhìn cân bằng (khi nào spec có giá trị; duyệt test case thay vì bỏ test). | transcript 48:37-51:57 |
| 21 | Ba điều kiện, mục 2 | lỗi thời | Sonnet 4 đã ngừng 15/6/2026, Sonnet 4.5 ngừng 30/11/2026; dòng hiện hành Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5. | Khối Cập nhật kèm giá Sonnet 5.5. | https://platform.claude.com/docs/en/about-claude/models/overview ; https://platform.claude.com/docs/en/about-claude/model-deprecations |
| 22 | Ví dụ AI làm hỏng store | bổ sung sư phạm | Bước "cập nhật rule" chưa có ví dụ làm thế nào. | Thêm prompt minh hoạ và tiêu chí một rule tốt. | transcript 39:19-39:34 |
| 23 | Memory | sai kỹ thuật (đơn giản hoá) | "Mọi memory là system prompt" là đơn giản hoá. | Giữ ý, thêm câu làm rõ và khuyến nghị dưới 200 dòng của Claude Code. | https://code.claude.com/docs/en/memory |
| 24 | Memory | lỗi thời | Claude Code đọc được `AGENTS.md`, có auto memory, `/init`. | Khối Cập nhật; nêu rõ chưa kiểm chứng được Memories sau khi Windsurf đổi tên. | https://code.claude.com/docs/en/memory |
| 25 | Memory trong ChatGPT | lỗi thời | Hiện tách saved memories và reference chat history; xoá chat không xoá saved memory. | Khối Cập nhật. | https://help.openai.com/en/articles/8590148-memory-faq |
| 26 | Chọn ngôn ngữ | sai kỹ thuật / quan điểm | "Python ngắn nhất" sai theo nghĩa đen (Clojure ít token nhất trong phép đo Rosetta Code, C nhiều nhất, 2,6 lần). "Go gấp rưỡi" là ước lượng, không có số đo độc lập. Go 1.21 có `slices`/`maps` nhưng không có Map/Filter/Reduce (đúng ý giảng viên). | Giữ bảng, đánh dấu là quan điểm, thêm danh sách đối chiếu có nguồn và góc nhìn "token không phải toàn bộ chi phí". Sửa dòng tương ứng trong Tóm tắt. | https://martinalderson.com/posts/which-programming-languages-are-most-token-efficient/ ; https://arxiv.org/abs/2607.22807 ; https://pkg.go.dev/slices ; https://go.dev/doc/go1.21 |
| 27 | FAQ kiểm thử | bổ sung sư phạm | Playwright MCP chỉ được nhắc tên. | Thêm mô tả và lệnh cài chính thức. | https://github.com/microsoft/playwright-mcp |
| 28 | FAQ hai câu trả lời | sai kỹ thuật | Gọi giao diện so sánh là RLHF chưa chuẩn: đó là thu thập preference data, RLHF là kỹ thuật huấn luyện. Bài cũng bỏ ý "bây giờ lâu lâu vẫn chạy". | Giữ ý giảng viên, thêm phần làm rõ và ghi đây là suy luận, không phải thông tin chính thức của OpenAI. | transcript 1:15:14-1:15:54 ; https://community.openai.com/t/stupid-feature-which-response-do-you-prefer-your-choice-will-help-make-chatgpt-better/394873 |
| 29 | FAQ Agent Builder | lỗi thời | OpenAI thông báo 3/6/2026 ngừng Agent Builder, hết hiệu lực 30/11/2026; thay bằng Agents SDK hoặc Workspace Agents. | Khối Cập nhật; đánh dấu nhận định "không quan trọng với dev" là quan điểm. | https://openai.com/index/introducing-agentkit/ |
| 30 | FAQ Apps SDK | sai kỹ thuật (làm rõ) | "Bản chất giống MCP" nói sơ lược; thực tế Apps SDK xây trên MCP. | Thêm câu xác nhận có nguồn. | https://openai.com/index/introducing-apps-in-chatgpt/ |
| 31 | FAQ | bỏ sót | Transcript 1:17:22-1:17:33: học viên xin xem cài đặt, giảng viên nói dùng nguyên mặc định, chỉ đăng nhập. | Thêm một câu hỏi FAQ (không nêu tên công cụ vì nghe không rõ). | transcript 1:17:22 |
| 32 | Trước Tóm tắt | hình thức | Bài chưa có `## Bài tập thực hành`. | Thêm 5 bài tập bám nội dung, cập nhật Mục lục. | — |
| 33 | Tóm tắt | hình thức | Dòng Spec Kit và dòng Ngôn ngữ chưa phản ánh các đính chính. | Bổ sung một câu cho mỗi dòng. | — |

#### Kiểm tra hình thức

- Liên kết mục lục và liên kết nội bộ: tất cả khớp heading (đã chạy script đối chiếu slug).
- Khối code: 38 dấu rào, đóng mở đủ. Ba khối mermaid giữ nguyên, cú pháp hợp lệ (nhãn đều trong ngoặc kép).
- Ký tự "�": không có. Tên học viên, tên đơn vị tổ chức khoá học, tên khách hàng: không có trong bài. "Shopee" chỉ là trang được chụp ảnh mẫu, không phải khách hàng của giảng viên.
- Thanh điều hướng đầu và cuối bài giữ nguyên.

#### Mục trong ghi chú writer đã giải quyết

- Tên slash command Spec Kit: xác nhận đúng với thời điểm ghi hình, thêm tình trạng hiện tại (#12).
- Cách cài Spec Kit: bổ sung (#3).
- Tên model POC: sửa thành DeepSeek V3.1 (#5).
- Đường dẫn constitution, thư mục workflow, thư mục specs: bổ sung (#11, #13).
- Prompt tương tác của create-vite: xác định là `rolldown-vite` (#16).
- Spec Kit lúc đầu hỗ trợ công cụ nào: đính chính (#8).
- Các nhận định Python/Go, Claude vision, RLHF, Apps SDK giống MCP, memory là system prompt: xử lý (#19, #23, #26, #28, #30).

#### Những điểm không kiểm chứng được

- 5:59-6:03 "test trên một cái par ... đưa cái paralel vô": có thể là "đưa PR vào để AI test", nghe không đủ rõ, không thêm vào bài.
- 6:33-6:42 model "chơi con này là đủ, chơi bên ZI": không xác định được tên model (có thể Z.ai/GLM); bài vẫn viết "một model tầm trung".
- 14:35 "không làm mấy con packing nào", 16:10 "không ràng buộc xài strip": không rõ thuật ngữ.
- 24:49 câu hỏi về "speed to test ... qua Google Gemini": không dựng lại được câu hỏi lẫn câu trả lời.
- 38:21 thư viện state management ("store ZN", có thể Zustand) và nguyên nhân gốc "key subscription": không đủ rõ để nêu tên.
- 1:05:44-1:05:53 công cụ nào "mới gần đây" trong danh sách Spec Kit: không rõ.
- 1:17:27 công cụ "con grap" mà giảng viên dùng mặc định: không rõ tên.
- Con số "Go tốn token gấp rưỡi": không tìm được phép đo độc lập cho Go; trang Rosetta Code chỉ có số trong ảnh biểu đồ, không đọc được vị trí của Python và Go.
- So sánh năng lực vision giữa Claude và ChatGPT cho việc đọc layout: không tìm được nguồn độc lập, bài khuyên tự thử.
- Mục đích thật của giao diện hai câu trả lời trong ChatGPT: không tìm được tài liệu chính thức của OpenAI; chỉ có dòng chữ trên giao diện được người dùng trích lại.
- Tình trạng Memories / Rules / Workflows trong Devin Desktop sau khi đổi tên: trang devin.ai/desktop không nêu, bài ghi rõ là chưa kiểm chứng.
- Trạng thái hiện tại của Apps SDK (preview hay GA) và tên gọi app/connector trong ChatGPT năm 2026: không xác nhận được, bài chỉ nêu điều đã công bố lúc ra mắt (xây trên MCP).
- Lệnh ví dụ `npm create vite@latest my-app -- --template react --no-interactive` ghép từ hai phần có trong tài liệu Vite (`--template`, `--no-interactive`); chưa chạy thử.
- Giá DeepSeek V3.1 trên OpenRouter lấy từ ba nhà cung cấp đầu danh sách, có thể đổi.

