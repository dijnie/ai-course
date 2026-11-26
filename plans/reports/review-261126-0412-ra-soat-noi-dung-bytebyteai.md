# Báo cáo rà soát nội dung khoá học `bytebyteai/`

Ngày rà soát: 26/11/2026. Phạm vi: `README.md` và 12 bài học (11.724 dòng).

## Kết quả

Đã rà toàn bộ 12 bài, ghi nhận 86 phát hiện và sửa trực tiếp vào 12 file bài học (110 dòng thêm, 92 dòng bớt). `README.md` không có lỗi. Các thay đổi chưa được commit.

Sau khi sửa, mọi liên kết tương đối và đường dẫn ảnh vẫn tồn tại, các khối code vẫn đóng mở đủ. Chưa chạy lại code trong bài và chưa render lại các sơ đồ mermaid.

## Ai đã rà soát

Phần của Astra (Codex CLI, model `gpt-6.2-astra`) không hoàn thành. Cả ba lượt chạy đều dừng giữa chừng vì tài khoản Codex chạm giới hạn sử dụng, trước khi trả về phát hiện nào. Theo yêu cầu "làm thay đi", lượt chạy lại đã bị huỷ và toàn bộ phần rà soát do Claude thực hiện.

Bốn agent Claude đọc độc lập bốn nhóm bài, đối chiếu với transcript, slide gốc và nguồn web. Sau đó từng phát hiện được xem lại trong ngữ cảnh file trước khi sửa. Vì vậy báo cáo này chỉ có một lượt đọc cho mỗi bài, chưa có lượt kiểm chéo từ model thứ hai như dự định ban đầu.

## Phân bố phát hiện

| Bài | Số phát hiện | Nhóm lỗi chính |
|---|---|---|
| 01 | 1 | Câu dịch sai nghĩa |
| 02 | 11 | Số liệu, công thức, lỗi gõ |
| 03 | 7 | Code, tên model, giải thích kỹ thuật |
| 04 | 9 | LoRA, tên thư viện, model đã ngừng |
| 05 | 6 | Cơ chế splitter và FAISS, API LangChain |
| 06 | 13 | MCP, sản phẩm đã ngừng, lỗi gõ trong sơ đồ |
| 07 | 5 | API LangChain, cấu hình MCP |
| 08 | 6 | Danh sách model ChatGPT đã lỗi thời |
| 09 | 3 | Tham số `n` trên Ollama, lỗi gõ |
| 10 | 12 | Năm phát hành, model sinh ảnh và video đã lỗi thời |
| 11 | 9 | Số mục trong tham chiếu chéo, nhầm kiến trúc model |
| 12 | 4 | Số bài, MCP, import LangChain |

## Sai số liệu và công thức

- **Bài 02, chi phí huấn luyện:** bài viết GPT-4 và Gemini Ultra "cỡ hàng trăm triệu USD". Theo AI Index 2024, GPT-4 khoảng 78 triệu USD và Gemini Ultra khoảng 191 triệu USD. Đã sửa.
- **Bài 02, số tham số GPT-2:** bài 02 ghi 117 triệu, bài 03 ghi 124 triệu. OpenAI đã đính chính 117 triệu là tính sai. Đã thống nhất về 124 triệu.
- **Bài 02, token ID:** dãy `[145692, …]` là của "tell me a joke" viết thường. Với "Tell me a joke" như bài viết, tokenizer `o200k_base` cho `[60751, 668, 261, 41751]`. Đã sửa ở ba chỗ.
- **Bài 02, perplexity:** bài mô tả là "lấy log rồi cộng lại", thiếu bước lấy trung bình, đổi dấu và lấy luỹ thừa. Đã bổ sung công thức và ghi rõ càng thấp càng tốt.
- **Bài 02, Common Crawl:** tổ chức thành lập năm 2007 nhưng dữ liệu crawl có từ 2008. Đã sửa câu chữ.
- **Bài 03, tokenizer:** token được gộp là "ievable", không phải "evable".
- **Bài 04, voyage-3-large:** 2048 là số chiều tối đa, mặc định là 1024.
- **Bài 10, Imagen 3:** phát hành năm 2024, không phải 2025. Đã sửa ở sơ đồ và bảng.
- **Bài 10, timestep:** một chỗ ghi "0 đến 1000", các chỗ khác và transcript ghi "1 đến 1000". Đã thống nhất.
- **Bài 10, Inception Score:** bài viết "gộp các score, ví dụ lấy trung bình". Đã thay bằng công thức chuẩn `IS = exp(E[KL(p(y|x) ‖ p(y))])`.

## Lỗi kỹ thuật

- **Bài 04, LoRA:** bài viết LoRA áp dụng cho "tất cả linear layer". Code minh hoạ không khai báo `target_modules`, nên `peft` chỉ gắn vào `q_proj` và `v_proj`. Con số 3.686.400 tham số trong bài khớp đúng với hai layer này (đã tính lại). Đã sửa ở phần giải thích và phần tóm tắt.
- **Bài 04, tải adapter:** `PeftModel.from_pretrained(model, …)` bọc adapter lên một model đã có adapter. Đã sửa để tải lại model gốc trước.
- **Bài 04, Dedoc và Docling:** hình và lời giảng nói về Dedoc, phần chữ lại ghi tên và link của Docling. Đã đổi về Dedoc.
- **Bài 05, FAISS:** `FAISS.from_documents` của LangChain tạo index phẳng `IndexFlatL2` (tìm chính xác), không phải ANN như bài viết. Đã sửa.
- **Bài 05, splitter và embedding:** `RecursiveCharacterTextSplitter` tách theo danh sách dấu phân cách chứ không cắt thuần theo ký tự; input dài hơn 512 token bị cắt bỏ chứ không phải "xử lý kém hiệu quả". Đã sửa cả hai.
- **Bài 03, chọn device:** code rơi về `mps` trên mọi máy không có CUDA, sẽ lỗi trên máy Windows hoặc Linux không có GPU. Đã thêm nhánh `cpu`.
- **Bài 03, chiến lược `beam`:** bài mời thử `beam` nhưng hàm `generate()` không có nhánh này. Đã sửa câu hướng dẫn.
- **Bài 03, Qwen3-0.6B:** bài giải thích model không trả lời vì "không phải bản chat". Thực tế đây là bản đã post-train; nguyên nhân là prompt không được bọc bằng chat template. Đã sửa.
- **Bài 06 và 07, biến môi trường GitHub MCP:** server đọc `GITHUB_PERSONAL_ACCESS_TOKEN`, không phải `GITHUB_TOKEN`. Đã sửa ở bốn chỗ.
- **Bài 06, local và remote MCP:** bài phân biệt theo "ai viết server". Đặc tả MCP phân biệt theo nơi server chạy và cách kết nối. Đã viết lại hai gạch đầu dòng.
- **Bài 09, tham số `n=k`:** endpoint tương thích OpenAI của Ollama không hỗ trợ `n`, nên ví dụ Tree of Thoughts chỉ nhận một đề xuất mỗi lần gọi. Đã thêm lưu ý và cách khắc phục.
- **Bài 11, kiến trúc model:** SDXL và ModelScope text-to-video 1.7B là U-Net, nhưng bài viết dễ làm người học hiểu chúng là DiT. Đã thêm lưu ý ở ba chỗ.
- **Bài 12:** `total_duration` của Ollama luôn có trong response và tính bằng nano giây; `GET /tools` và `POST /invoke` là tên riêng của dự án học viên, không phải giao thức MCP. Đã sửa và thêm lưu ý.

## Nội dung lỗi thời

Các chỗ này được giữ nguyên nội dung gốc và thêm mốc thời gian hoặc ghi chú "Cập nhật (11/2026)".

- **LangChain 1.0 (10/2025):** `create_react_agent`, `ConversationalRetrievalChain` và các import kiểu `langchain.text_splitter` đã deprecated hoặc chuyển gói. Đã ghi chú ở bài 05, 07 và 12. Link tài liệu text splitter ở bài 04 đã đổi sang địa chỉ mới.
- **ChatGPT (bài 08):** GPT-4o không còn là model mặc định; o3, o4-mini và quy tắc đặt tên "bắt đầu bằng o" chỉ còn giá trị lịch sử. Đã thêm ghi chú và viết lại lời khuyên theo nguyên tắc thay vì tên model.
- **Sinh ảnh và video (bài 10):** gpt-image-1, Imagen 4 và Veo 3 không còn là mới nhất; OpenAI đã thông báo ngừng Sora vào tháng 3/2026. Đã thêm ghi chú.
- **Dịch vụ và model đã ngừng:** `text-embedding-004` (1/2026), `gemini-2.0-flash` (6/2026), OpenAI Operator bản độc lập (8/2025), Bing Search API (8/2025), gói `@modelcontextprotocol/server-github`. Đã ghi chú hoặc gỡ khỏi danh sách.
- **Đổi tên và đổi chủ quản:** LMArena thành Arena (1/2026); `anthropic-cookbook` thành `claude-cookbooks`; MCP và A2A đã chuyển về Linux Foundation. Đã cập nhật.

## Chính tả, câu dịch và nhất quán

- **Lỗi gõ tiếng Anh trong sơ đồ:** "Germna-born", "unverificable", "smapling", "Differet", "Clinets", "Predictibality", "denosie", "and run-time". Đã sửa. Một số lỗi có sẵn trong slide gốc, nên sơ đồ sẽ không còn khớp từng chữ với ảnh slide.
- **Câu dịch sai nghĩa:** "project của tuần trước" (bài 01) và "Bốn tuần trước" (bài 10) đã viết lại cho đúng ý gốc.
- **Tham chiếu chéo sai số mục:** năm chỗ ở bài 11 trỏ đúng đích nhưng ghi sai số mục của bài 10 hoặc bài 06. Bài 12 gọi "bài 1, bài 2, bài 4" theo số tuần của khoá gốc. Đã sửa.
- **Sơ đồ mâu thuẫn với văn bản:** tiêu đề "4. Self-correction" (bài 08), nhãn "input video" trong mục huấn luyện ảnh (bài 10), dấu ngoặc lệch (bài 08), JSON thiếu dấu phẩy (bài 07), bước tự hồi quy thiếu dấu chấm (bài 06). Đã sửa.

## Những chỗ cố ý sửa nhẹ hơn đề xuất

- **Chi phí GPT-3 (bài 02):** giữ "dưới 10 triệu USD" vì con số 4 triệu chỉ đọc được từ biểu đồ thang log.
- **Model thay thế `gemini-2.0-flash` (bài 06):** chỉ thêm chú thích rằng model đã ngừng, không điền model ID mới vì chưa xác minh được ID hiện hành.
- **Hyperbolic (bài 04, 06):** chỉ ghi "nếu không còn model này thì dùng nhà cung cấp khác", vì việc ngừng Llama 3.1 405B BASE mới có nguồn bên thứ ba.
- **Sơ đồ decoder-only (bài 02):** giữ sơ đồ theo slide và thêm lưu ý về khối cross-attention, không vẽ lại.
- **Câu trả lời Delivery (bài 05):** giảng viên đánh giá là "kind of okay", nên giữ nhận xét tạm ổn và chỉ thêm cảnh báo về con số "7.95 days".
- **Tên "LMArena" trong chú thích ảnh chụp cũ (bài 02, 08, 10):** giữ nguyên vì mô tả đúng ảnh tại thời điểm ghi hình.

## Câu hỏi còn mở

1. Tên model trong notebook gốc của bài 03 là gì? Bài ghi "Qwen1.5-8B-Chat", một model không tồn tại. Đã sửa thành "Qwen1.5-1.8B-Chat" dựa trên suy luận (bài 01 nói model khoảng 2 tỷ tham số), chưa đối chiếu được notebook.
2. Có muốn chạy lại phần rà soát của Astra khi hạn mức Codex được làm mới không? Thông báo lỗi ghi có thể thử lại từ 7:37 AM.
3. Các ghi chú "Cập nhật (11/2026)" về model mới nhất dựa trên một lượt tìm kiếm web. Tình trạng Sora sau tháng 3/2026 và model mặc định hiện tại của ChatGPT chưa được kiểm chéo.
