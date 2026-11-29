# Bài 9: Tổng kết khoá học — làm POC bằng AI, Spec Kit và kinh nghiệm thực chiến

[← Bài trước](08-claude-code-commands-va-subagents.md) · [Mục lục](README.md)

Đây là bài cuối của khoá. Bài mở đầu bằng một POC (proof of concept) thực tế làm cho doanh nghiệp, sau đó đi trọn vẹn quy trình **Spec Kit** trên một ví dụ nhỏ, rồi bàn về debug, memory, testing và chọn ngôn ngữ. Trình tự như sau: trước hết là cách dùng AI để dựng nhanh một POC, sau đó là Spec Kit từng bước, cuối cùng là các kinh nghiệm làm việc với AI coding agent mà các bạn có thể áp dụng ngay.

Các ví dụ trong bài được thực hiện vào khoảng tháng 10/2025, nên tên model, công cụ và tính năng sản phẩm phản ánh thời điểm đó. Những chỗ đã thay đổi tính đến tháng 11/2026 được ghi trong các khối **Lưu ý** đặt ngay bên dưới.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Dùng AI để dựng POC nhanh](#dùng-ai-để-dựng-poc-nhanh)
- [POC trợ lý cho nhân viên chăm sóc khách hàng](#poc-trợ-lý-cho-nhân-viên-chăm-sóc-khách-hàng)
- [Mẹo tiết kiệm context bằng trường AI context](#mẹo-tiết-kiệm-context-bằng-trường-ai-context)
- [Spec Kit là gì](#spec-kit-là-gì)
- [Demo Spec Kit với website mô phỏng flash sale](#demo-spec-kit-với-website-mô-phỏng-flash-sale)
- [Chỉnh giao diện theo ảnh mẫu](#chỉnh-giao-diện-theo-ảnh-mẫu)
- [Đánh giá Spec Kit sau demo](#đánh-giá-spec-kit-sau-demo)
- [Ba điều kiện để AI sửa được lỗi](#ba-điều-kiện-để-ai-sửa-được-lỗi)
- [Memory và cách cho AI nhớ lỗi đã gặp](#memory-và-cách-cho-ai-nhớ-lỗi-đã-gặp)
- [Chọn ngôn ngữ khi sinh code bằng AI](#chọn-ngôn-ngữ-khi-sinh-code-bằng-ai)
- [Làm giao diện trước hay backend trước](#làm-giao-diện-trước-hay-backend-trước)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Biết cách dùng AI để dựng nhanh một POC có giao diện, dữ liệu mock và lời gọi LLM thật, phục vụ việc trình bày ý tưởng.
- Hiểu mẹo dùng một trường tóm tắt ngắn (AI context) để giảm lượng context gửi cho LLM, và mối liên hệ của nó với RAG.
- Hiểu Spec Kit thực chất là gì, chạy được chuỗi lệnh constitution → specify → plan → tasks → implement, và biết ưu nhược điểm của nó.
- Biết cách chỉnh giao diện theo ảnh mẫu, kể cả khi model đang dùng nhìn ảnh kém.
- Nắm ba điều kiện để AI sửa được lỗi, và cách cập nhật rule hoặc memory để lỗi không lặp lại.
- Biết cân nhắc ngôn ngữ lập trình theo chi phí token và độ ổn định khi sinh code bằng AI.

## Chuẩn bị

- Kiến thức các bài trước: prompt, system prompt, context, rule, MCP, RAG, AI coding agent.
- Một AI coding agent bất kỳ. Các ví dụ trong bài, cả POC lẫn demo Spec Kit, được chạy bằng **Windsurf** với model **Claude Sonnet 4.5**.
- Lệnh `specify` của Spec Kit đã được cài trên máy; cách cài theo tài liệu chính thức nằm ngay bên dưới.
- Một tài khoản chatbot có khả năng đọc ảnh tốt (mình dùng ChatGPT) cho phần phân tích layout từ ảnh.

> **Lưu ý:** Tính đến tháng 11/2026, Windsurf đã được Cognition mua lại và đổi tên thành **Devin Desktop**; trang chính thức ghi rõ đây chỉ là đổi tên và thương hiệu. Claude Sonnet 4.5 đã bị Anthropic đưa vào diện deprecated từ 30/9/2026 và ngừng trên Claude API từ ngày 30/11/2026, model thay thế được khuyến nghị là Claude Sonnet 5.5. Các bạn làm theo bài bằng bất kỳ AI coding agent và model hiện hành nào cũng được, vì nội dung bài không phụ thuộc vào một công cụ cụ thể. Nguồn: [devin.ai/desktop](https://devin.ai/desktop), [Model deprecations của Anthropic](https://platform.claude.com/docs/en/about-claude/model-deprecations).

### Cài lệnh `specify`

Spec Kit là dự án mã nguồn mở của GitHub, phần dòng lệnh tên là Specify CLI. Tài liệu chính thức yêu cầu Python 3.11 trở lên và khuyên dùng `uv` (trình quản lý package của Python) để cài:

```bash
# Cài uv nếu máy chưa có (macOS, Linux)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Cài Specify CLI thành một lệnh dùng lâu dài
uv tool install specify-cli

# Kiểm tra lệnh đã có và xem phiên bản
specify version
```

Trên Windows, các bạn cài `uv` bằng `winget install --id=astral-sh.uv -e`. Nếu chỉ muốn chạy thử một lần mà không cài hẳn, dùng `uvx`:

```bash
uvx --from git+https://github.com/github/spec-kit.git specify init --here --integration claude
```

Các lệnh trên lấy từ [hướng dẫn cài đặt của Spec Kit](https://github.github.io/spec-kit/installation.html) bản tháng 11/2026 (phiên bản 1.4.5). Vào tháng 10/2025, README của Spec Kit hướng dẫn cài thẳng từ GitHub bằng `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git`.

---

## Dùng AI để dựng POC nhanh

Gần đây mình làm nhiều POC để thử công cụ và thử ý tưởng. Lý do rất thực tế: khi đi demo, chào giá hay trao đổi với đối tác, **có một bản chạy được để cho xem thì nhanh và dễ hơn nhiều** so với việc không có gì trong tay. POC được làm trước khi ý tưởng trở thành một hệ thống hoàn chỉnh.

Điểm đáng chú ý là POC trong bài này không dùng kỹ thuật gì cao siêu, tất cả đều nằm trong phạm vi khoá học:

- Prompt ban đầu **cực kỳ đơn giản**, gõ tay, viết như một người không biết code đang mô tả ý tưởng.
- Chỉ có một đoạn cần chút kiến thức lập trình: phần mô tả cách mock dữ liệu test.
- Toàn bộ prompt được đưa vào Windsurf với Claude Sonnet 4.5. Đây chưa phải công cụ mạnh nhất mà mình có (so với Claude Code), nhưng kết quả đã ổn.
- Backend không bị ràng buộc công nghệ nào: cứ để AI tự sinh cho nhanh.
- Các system prompt bên trong ứng dụng cũng **hoàn toàn do AI tự nghĩ ra**.

Việc duy nhất phải yêu cầu sửa là cho AI đổi lại dữ liệu mock cho phù hợp với ngành hàng đang demo (thiết bị máy tính).

Một prompt kiểu này gồm hai phần: phần ý tưởng viết bằng lời thường, và phần mô tả dữ liệu mock. Prompt mẫu:

```text
Tôi muốn làm một bản demo công cụ hỗ trợ nhân viên chăm sóc khách hàng của cửa hàng thiết bị máy tính.
Màn hình chia hai phần: bên trái là danh sách ticket và khung chat giữa nhân viên với khách,
bên phải là khung trợ lý AI. Khi bấm nút "Phân tích", AI đọc các tin nhắn gần nhất rồi hiển thị:
vấn đề của khách, sản phẩm liên quan, mức độ, các case study tương tự, một câu trả lời gợi ý
và sản phẩm nên đề xuất.

Dữ liệu chưa có thật, hãy mock bằng file JSON: danh sách ticket (thông tin chung và chi tiết hội thoại),
khoảng 10 case study đã xử lý thành công, và danh sách sản phẩm. Mỗi case study và mỗi sản phẩm
có thêm một trường tóm tắt ngắn để gửi cho AI thay cho toàn bộ nội dung.
```

---

## POC trợ lý cho nhân viên chăm sóc khách hàng

### Ý tưởng

Đây **không phải** chatbot trả lời khách hàng. Đây là một **assistant hỗ trợ nhân viên đang chat với khách**. Nhân viên mới cần nắm thông tin kỹ thuật và các vấn đề đã từng xảy ra; ý tưởng là xây một kho tri thức theo kiểu RAG, đẩy vào đó các **case study tiêu chuẩn**, tức những trường hợp tương tự đã được xử lý thành công, coi như bộ dữ liệu đào tạo chuẩn cho nhân viên.

Làm hệ thống thật thì khá nặng về kỹ thuật, nên mình dùng AI dựng ý tưởng này thành một giao diện để thử trước.

### Dữ liệu mock

AI sinh dữ liệu dưới dạng JSON, gồm:

- Danh sách ticket: một mảng thông tin chung và phần chi tiết của từng ticket.
- Khoảng 10 case study chuẩn.
- Danh sách sản phẩm của ngành hàng.

### Luồng xử lý

```mermaid
flowchart TB
    A["Hội thoại giữa nhân viên và khách<br/>(lấy khoảng 5 tin nhắn gần nhất)"] --> C["Backend ghép prompt"]
    B["File JSON case study và sản phẩm<br/>(chỉ lấy id, title, AI context)"] --> C
    C --> D["LLM gọi qua OpenRouter"]
    D --> E["Kết quả phân tích dạng JSON"]
    E --> F["Vấn đề, sản phẩm liên quan,<br/>mức độ, từ khoá, tag"]
    E --> G["Case study trùng khớp"]
    E --> H["Câu trả lời gợi ý"]
    E --> I["Sản phẩm đề xuất"]
```

Các bước khi dùng thử:

1. Chọn một ticket hoặc một hội thoại, rồi bấm phân tích. Nếu làm thành sản phẩm thật thì phần này chạy realtime, tức hai bên đang chat thì assistant phân tích tiếp luôn. Vì là POC nên chỉ cần một nút bấm để phân tích.
2. Backend lấy khoảng 5 tin nhắn gần nhất, ghép với ngữ cảnh case study và sản phẩm, rồi gọi LLM. POC này gọi model **DeepSeek V3.1 qua OpenRouter** (cuối năm 2025), và model này chạy khá tốt. OpenRouter là dịch vụ trung gian: các bạn dùng một API key duy nhất để gọi model của nhiều hãng, nên đổi model chỉ là đổi một chuỗi tên (ở đây là `deepseek/deepseek-chat-v3.1`).
3. LLM trả về kết quả dạng JSON, giao diện đọc và hiển thị:
   - Vấn đề của khách, sản phẩm liên quan, mức độ, từ khoá.
   - Các case study mà AI lấy ra từ bộ dữ liệu, kèm mức độ trùng khớp. Bấm vào để xem nhanh nội dung case.
   - Một câu trả lời gợi ý, có nút để đưa thẳng câu trả lời vào khung chat và gửi.
   - Sản phẩm đề xuất.
   - Tag do AI tự gắn (auto tag) và lịch sử.

> **Lưu ý:** Tính đến tháng 11/2026, DeepSeek V3.1 vẫn có trang model trên OpenRouter với nhiều nhà cung cấp, giá tham khảo khoảng 0,25 đến 0,50 USD cho một triệu token đầu vào tuỳ nhà cung cấp. DeepSeek đã có các đời model mới hơn, nên trước khi chọn model cho POC của mình các bạn hãy xem danh sách và giá hiện hành tại [openrouter.ai/deepseek](https://openrouter.ai/deepseek). Nguồn: [trang model DeepSeek V3.1 trên OpenRouter](https://openrouter.ai/deepseek/deepseek-chat-v3.1).

Phía backend, AI sinh ra một số API: lấy ticket, lấy resource và gọi AI phân tích chat. Mỗi tác vụ có system prompt riêng (ví dụ system prompt cho việc phân tích ticket, cho việc phân tích chat) và một user prompt chứa phần ngữ cảnh.

Yêu cầu LLM trả về JSON thay vì văn bản tự do là điểm mấu chốt để giao diện dùng được kết quả: code chỉ cần parse JSON rồi đổ từng trường vào đúng ô trên màn hình, không phải đoán cấu trúc câu trả lời.

### Hai ví dụ chạy thử

**Ví dụ 1, màn hình lỗi điểm chết.** AI nhận ra vấn đề, tìm được case study tương ứng, trong đó bước xử lý tiếp theo là chuẩn bị màn hình thay thế kèm voucher 1 triệu. Vì vậy phần sản phẩm đề xuất đưa ra luôn một phụ kiện gaming để khách dùng voucher đó.

**Ví dụ 2, tư vấn laptop cho sinh viên thiết kế đồ hoạ.** AI tóm tắt nhu cầu, tìm case study trùng khớp, soạn câu trả lời gợi ý và đề xuất ba sản phẩm: một laptop Lenovo, một màn hình Dell 4K (vì khách học thiết kế đồ hoạ, cần màu sắc chuẩn) và một bàn phím cơ hot-swap. Ở lần chạy này, phần xem đầy đủ case study còn lỗi, chưa chạy được. Đây là chuyện bình thường với một POC.

---

## Mẹo tiết kiệm context bằng trường AI context

Trong dữ liệu mock, mình cho thêm một trường đặc biệt gọi là **AI context**: một câu tóm tắt ngắn của từng case study và từng sản phẩm (ví dụ với sản phẩm: "phù hợp khách cần cấu hình mạnh").

Khi ghép prompt, backend đọc cả mảng case study từ file JSON nhưng **chỉ lấy ra `id`, `title` và AI context**. Phần chi tiết của case study không được gửi đi vì quá tốn token. Sản phẩm cũng vậy, chỉ gửi phần AI context. LLM so sánh hội thoại với các tóm tắt này, trả về `id` của những case trùng khớp, và giao diện dùng `id` đó để hiển thị nội dung đầy đủ.

Ví dụ, một phần tử trong prompt có dạng như sau:

```json
{
  "id": "case-03",
  "title": "Màn hình lỗi điểm chết trong thời hạn bảo hành",
  "aiContext": "Khách báo điểm chết, đã đổi màn hình thay thế kèm voucher"
}
```

Vài điểm cần nhớ:

- Đây là mẹo để khỏi phải "cầm" toàn bộ dữ liệu vào context. Dù vậy, với nhiều case study thì khối này vẫn tương đối lớn.
- Bản chất của RAG cũng chạy như thế: tìm ra những mẩu liên quan rồi mới đưa vào context. Trong thực tế, mình sẽ dùng chính trường này để xây **vector database**, nhờ đó xử lý được khối dữ liệu lớn hơn nhiều.
- POC trong bài này chưa có vector database hay RAG gì cả, chỉ là tổng hợp từ file JSON.

---

## Spec Kit là gì

Nhiều bạn kỳ vọng Spec Kit dùng với model Claude đời mới thì sẽ ổn hơn hẳn. Câu trả lời thẳng thắn: **cũng bình thường**.

- Spec Kit **không phải một agent**. Bản chất nó là một **bộ prompt** (system prompt, workflow, template) được cài vào project để AI coding agent chạy theo.
- Vì chỉ là bộ prompt, các bạn dùng với công cụ nào, model nào cũng được.
- Lợi ích: AI làm **chi tiết hơn, kỹ hơn**, chỉn chu hơn ở các tiểu tiết so với cách sinh code trực tiếp ở các bài trước.
- Cái giá: tốn nhiều token và chạy lâu hơn (xem phần [Đánh giá Spec Kit sau demo](#đánh-giá-spec-kit-sau-demo)).

Từ cuối năm 2025, Spec Kit đã hỗ trợ gần như đủ các công cụ phổ biến: Claude Code, Gemini CLI, Cursor, Windsurf… Một hiểu lầm hay gặp là lúc mới ra nó chỉ dành cho Claude Code và Gemini. Thực tế, bản công bố ngày 2/9/2025 của GitHub nêu ba công cụ là GitHub Copilot, Claude Code và Gemini CLI; Cursor, Windsurf, Codex CLI và các công cụ khác được bổ sung dần trong tháng 9/2025.

> **Lưu ý:** Tính đến tháng 11/2026, Spec Kit đã lên bản 1.4.5 (25/11/2026) và liệt kê hơn 40 integration. Integration cho Windsurf đã bị gỡ ở bản 0.12.2 (30/6/2026) vì Windsurf nhập vào Devin của Cognition; công cụ tương ứng hiện nay là **Devin for Terminal** với khoá `devin`. Ngoài năm lệnh chính trong bài, quy trình hiện có thêm các bước tuỳ chọn `clarify` (làm rõ yêu cầu sau khi specify), `checklist`, `analyze` (kiểm tra spec, plan và tasks có khớp nhau không) và `converge` (đối chiếu code với spec sau khi implement). Nguồn: [CHANGELOG của Spec Kit](https://github.com/github/spec-kit/blob/main/CHANGELOG.md), [danh sách integration](https://github.github.io/spec-kit/integrations/index.html), [Quickstart](https://github.github.io/spec-kit/quickstart.html).

Quy trình tổng thể:

```mermaid
flowchart LR
    A["specify init"] --> B["constitution<br/>(nguyên tắc chung, chạy một lần)"]
    B --> C["specify<br/>(muốn xây gì, vì sao)"]
    C --> D["plan<br/>(tech stack, cấu trúc)"]
    D --> E["tasks<br/>(chia nhỏ công việc)"]
    E --> F["implement<br/>(viết test rồi viết code)"]
```

---

## Demo Spec Kit với website mô phỏng flash sale

Ví dụ được chọn là một website mô phỏng flash sale mỹ phẩm, chỉ có frontend. Dưới đây là các bước theo đúng trình tự thực hiện.

### Bước 1: Khởi tạo Spec Kit trong project

Tạo một thư mục project mới, mở terminal trong thư mục đó và chạy lệnh khởi tạo. Ở các bản Spec Kit năm 2025, lệnh có dạng:

```bash
specify init --here --ai windsurf
```

- `--here`: khởi tạo ngay trong thư mục hiện tại, khỏi phải đặt tên project.
- `--ai windsurf`: chọn công cụ AI sẽ dùng (ví dụ này dùng Windsurf; các bạn đổi theo công cụ của mình).

Lệnh này sinh vào project một thư mục workflow cho công cụ AI (với Windsurf là `.windsurf/workflows/`) và một thư mục `.specify/` của Spec Kit chứa template, script và memory. Sau đó Spec Kit nhắc các bạn bắt đầu bằng các **slash command** trong AI agent.

> **Lưu ý:** Cờ `--ai` đã bị loại bỏ từ bản 0.10.0 (9/6/2026) và được thay bằng `--integration`. Tính đến tháng 11/2026, lệnh các bạn cần chạy là `specify init --here --integration <khoá>`, ví dụ `specify init --here --integration claude` cho Claude Code, `cursor-agent` cho Cursor, `gemini` cho Gemini CLI, `codex` cho Codex CLI, `copilot` cho GitHub Copilot, `devin` cho Devin for Terminal. Nếu thư mục đã có file, thêm `--force` để xác nhận việc gộp. Chạy `specify integration list` để xem toàn bộ khoá. Nguồn: [hướng dẫn cài đặt Spec Kit](https://github.github.io/spec-kit/installation.html), [CHANGELOG](https://github.com/github/spec-kit/blob/main/CHANGELOG.md).

### Bước 2: Constitution, bộ nguyên tắc chung của dự án

Mở khung chat của AI agent (demo dùng Sonnet 4.5), gõ slash command constitution kèm mô tả nguyên tắc. Các bạn có thể lấy luôn câu ví dụ trong tài liệu của Spec Kit:

```text
/speckit.constitution Create principles focused on code quality, testing standards, user experience consistency, and performance requirements
```

Những điều cần hiểu ở bước này:

- Đây là bước **chạy một lần đầu tiên** để quy định rule chung. Rule này tác động tới toàn bộ dự án.
- Slash command thực chất chỉ bảo AI thực thi một file workflow. Mở file đó ra, các bạn sẽ thấy nó là một system prompt viết theo từng bước (bước 1 làm gì, bước 2 làm gì). Đọc là hiểu hết.
- Workflow dùng các template có sẵn để tạo file. Ở bước này nó tạo file **constitution** nằm trong thư mục **memory** do Spec Kit quản lý (đường dẫn là `.specify/memory/constitution.md`). Ban đầu file chỉ là template rỗng, AI điền nội dung vào.

Về tên lệnh: các lệnh trong bài viết theo dạng có tiền tố `speckit.`, được dùng từ bản 0.0.57 (6/10/2025). Các bản cũ hơn dùng tên trần như `/constitution`, `/specify`, `/plan`. Nếu gõ `/` trong khung chat mà không thấy lệnh như trong bài, các bạn cứ chọn theo danh sách gợi ý mà công cụ hiện ra.

> **Lưu ý:** Tính đến tháng 11/2026, tên lệnh phụ thuộc vào công cụ, vì Spec Kit đã chuyển phần lớn integration sang dạng skill. Claude Code, Cursor, GitHub Copilot và Devin for Terminal dùng dấu gạch nối: `/speckit-constitution`, `/speckit-specify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-implement`. Gemini CLI vẫn dùng dấu chấm như trong bài (`/speckit.specify`). Codex CLI dùng tiền tố đô la (`$speckit-specify`). Các lệnh trong bài giữ dạng dấu chấm; khi làm theo, các bạn đổi sang dạng của công cụ mình dùng. Nguồn: tài liệu integration của Spec Kit cho [Claude Code](https://github.com/github/spec-kit/blob/main/docs/integrations/claude.md), [Gemini CLI](https://github.com/github/spec-kit/blob/main/docs/integrations/gemini.md), [Codex CLI](https://github.com/github/spec-kit/blob/main/docs/integrations/codex.md).

### Bước 3: Specify, mô tả muốn xây cái gì

Spec là phần mô tả **các bạn muốn xây cái gì và vì sao cần nó**. Ở bước này **không nhắc tới tech stack**. Các bạn viết mong muốn bằng ngôn ngữ thông thường. Ví dụ:

```text
/speckit.specify Xây dựng một website mô phỏng flash sale trong một khung thời gian cụ thể, có countdown. Các sản phẩm demo là mỹ phẩm, có các tag như hot deal, flash sale và một số hiệu ứng sale cần thiết. Trong một thời điểm có thể có nhiều loại mặt hàng đang flash sale, tạo thành các section riêng biệt.
```

Kết quả:

- Workflow chạy bước tạo feature mới và sinh ra một file Markdown **feature specification**, vai trò giống một bản PRD.
- Mỗi spec nằm trong một thư mục riêng có đánh số dưới `specs/` (trong demo là thư mục bắt đầu bằng `001-`). Spec Kit tổ chức mọi thứ theo từng spec: requirement, plan, tasks của spec nào nằm trong thư mục của spec đó, lần lượt là các file `spec.md`, `plan.md` và `tasks.md`.
- Trong demo, spec có 4 user story chính, có đánh dấu phần MVP, kèm một checklist kiểm tra chất lượng requirement.
- Vì đã yêu cầu hiệu ứng flash sale nên spec tập trung khá kỹ vào các điểm đó.

Việc của các bạn là **đọc lại spec xem có phù hợp không**. Thú thật mình cũng lười đọc vì nội dung nhiều, phần lớn do AI tự suy ra và khá chung chung. Với các khái niệm phổ biến như flash sale thì AI thường làm tốt, không cần quá lo.

### Bước 4: Plan, lúc này mới chọn tech stack

Từ spec, các bạn tạo plan. Đây là chỗ ghi tech stack. Prompt mẫu:

```text
/speckit.plan Xây dựng website với React, Tailwind CSS và Vite. Tham khảo hướng dẫn cài đặt tại: https://tailwindcss.com/docs/installation/using-vite. Không cần backend, chỉ cần demo trên frontend.
```

Lưu ý về đường link: AI hay làm sai bước cài Tailwind CSS, nên prompt trên kèm link trang cài Tailwind CSS với Vite trong tài liệu chính thức. Có hai cách xử lý, đã nhắc ở bài trước: dùng **Context7** để nạp tài liệu mới (thêm cụm `use context7` vào cuối prompt sau khi đã cài MCP server của Context7), hoặc đưa thẳng link tài liệu cài đặt vào prompt.

Lý do AI hay sai: từ Tailwind CSS v4, cách cài đã khác hẳn các bản cũ mà model học được nhiều nhất (không cần tạo file `tailwind.config.js` và không dùng ba dòng `@tailwind` nữa). Theo tài liệu chính thức, cài với Vite chỉ gồm ba việc:

```bash
npm install tailwindcss @tailwindcss/vite
```

```ts
// vite.config.ts
import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [tailwindcss()],
})
```

```css
/* file CSS chính, ví dụ src/index.css */
@import "tailwindcss";
```

Với template React của Vite, các bạn giữ plugin `react()` có sẵn và thêm `tailwindcss()` vào cùng mảng `plugins`. Biết trước đáp án đúng giúp các bạn nhận ra ngay khi AI bắt đầu tự chế cấu hình.

Cách plan được tạo ra khá thú vị:

- Workflow chép **template plan** ra trước, rồi đổ dần nội dung vào.
- Template chứa sẵn nhiều phương án cấu trúc project: phương án 1 là single project (không có backend), phương án 2 có backend, phương án 3 dành cho mobile.
- Spec Kit dùng rất nhiều **meta-prompt** để quy định những việc này. Khi AI thấy yêu cầu không cần backend, nó tự chọn cấu trúc phù hợp và xoá các phương án còn lại khỏi file plan.

### Bước 5: Tasks, chia nhỏ công việc

```text
/speckit.tasks
```

Workflow sinh ra file danh sách task. Trong demo, file này dài **321 dòng** với khoảng **70 task nhỏ**, chia thành nhiều phase (phase 1 có 13 task).

Một mẹo quan sát: khi công cụ "quay" rất lâu ở một bước, nghĩa là AI đang sinh một lượng token lớn cho một file to. Ở project thật, mỗi lần thấy như vậy mình thường yêu cầu AI **tách nhỏ file** để làm từng phần, tránh việc một context quá lớn khiến AI bị kẹt lâu.

### Bước 6: Implement

```text
/speckit.implement
```

AI dựa vào toàn bộ tài liệu đã sinh (spec, plan, tasks, checklist) để thực thi. Diễn biến trong demo:

1. AI tạo project bằng Vite với template React. Lệnh tạo project hỏi tương tác (có dùng `rolldown-vite`, bản bundler thử nghiệm khi đó, hay không; có cài dependency và chạy luôn không). Ở bản Vite cuối năm 2025, lệnh không có cờ kiểu `-y` để tự trả lời, nên các bạn phải **tự chọn trong terminal**. Nếu không để ý, AI sẽ đứng chờ ở đó.
2. AI làm tới đâu thì **đánh dấu hoàn thành** task tới đó trong file tasks. Nó làm vậy vì rule trong workflow yêu cầu.
3. Đến bước cài Tailwind CSS, AI **quên tài liệu** đã đưa ở bước plan và tự viết cấu hình theo trí nhớ, sinh ra nhiều thứ thừa. Lúc này các bạn đưa lại link tài liệu và yêu cầu làm theo. AI xoá các phần tự chế, chỉ giữ lại đúng những gì tài liệu yêu cầu (thêm plugin và một dòng import trong file `index.css`), cộng với phần màu chủ đạo của theme.
4. AI chạy theo **TDD** (test-driven development): viết test mô tả hành vi mong muốn trước, rồi mới viết code cho đến khi test pass. Workflow implement của Spec Kit yêu cầu thực hiện các task test trước task cài đặt tương ứng.
5. Khi được khoảng 30/70 task, AI đề nghị chạy thử. Trang đã có tiêu đề và đồng hồ đếm ngược nhưng chưa có sản phẩm. Phần product card nằm ở phase sau, nên cứ cho AI chạy tiếp.
6. Phase cuối (phase 7) là phần hoàn thiện chung cho nhiều user story: tạo loading state, tối ưu React component bằng memo, tạo error boundary, kiểm tra kích thước bundle nhỏ hơn 200 KB. Trên thực tế, AI **chỉ đánh dấu xong chứ không thấy tối ưu gì thật**.

Bài học ở bước 3 rất quan trọng: nếu để AI tự làm theo trí nhớ thì nhiều khả năng sai, và **một khi đã vào sai hướng thì quay đầu rất khó**. AI cứ tiếp tục làm sai, các bạn sửa chỗ này thì ảnh hưởng chỗ khác, rồi bị lặp trong vòng đó. Vì vậy hãy đưa tài liệu đúng **ngay từ đầu**. Model mạnh thì đỡ hơn model yếu, nhưng đặc tính này vẫn còn.

> **Lưu ý:** Tính đến tháng 11/2026, Vite ở bản 8.x; từ Vite 8 (phát hành 12/3/2026) Rolldown là bundler duy nhất nên câu hỏi về `rolldown-vite` không còn là lựa chọn thử nghiệm như cuối năm 2025. Tài liệu Vite cũng nêu cờ `--no-interactive` để tạo project mà không bị hỏi, ví dụ `npm create vite@latest my-app -- --template react --no-interactive`. Các bạn có thể ghi lệnh này vào rule để AI không bị kẹt ở bước hỏi đáp. Nguồn: [Getting Started của Vite](https://vite.dev/guide/), [thông báo Vite 8](https://vite.dev/blog/announcing-vite8).

### Kết quả

Website mô phỏng flash sale chạy được, gồm:

- Nhiều section flash sale theo loại mặt hàng (ví dụ skincare, makeup), mỗi section có thời gian bắt đầu và kết thúc riêng.
- Hiệu ứng nhấp nháy khi một phiên sale sắp hết giờ (còn khoảng 3 phút), hiệu ứng loading shimmer.
- Section nào hết giờ thì tự ẩn, chỉ còn các section đang chạy được hiển thị.

Hạn chế: ảnh sản phẩm bị lỗi hết, vì AI không biết ảnh thật nằm ở đâu nên tự sinh đường dẫn. Một vài hiệu ứng mặc định hơi lố, và thẻ sản phẩm trông chưa đẹp.

---

## Chỉnh giao diện theo ảnh mẫu

Để sửa thẻ sản phẩm, các bạn chụp lại lưới sản phẩm của một sàn thương mại điện tử (ví dụ Shopee) làm mẫu.

### Cách 1: Đưa ảnh trực tiếp cho AI coding agent

1. Tải ảnh mẫu về và kéo vào khung chat.
2. Viết prompt ngắn:

   ```text
   Update product list, make it look like my photo
   ```

3. AI đọc ảnh và rút ra bốn điểm cần sửa: nhiều tag xếp trên cùng một dòng, thanh progress bar hiển thị "đã bán", giá định dạng theo Việt Nam đồng, và layout gọn (compact) với thẻ nhỏ lại.
4. Kết quả: thẻ gọn hơn, có thanh mô phỏng "đã bán", nhưng tag quá nhiều nên bị xếp chồng lên nhau, nhìn rối. Các bạn prompt tiếp, yêu cầu chuyển bớt một số tag xuống phía dưới thẻ, và giao diện đỡ rối hơn.

### Cách 2: Nhờ một model nhìn ảnh tốt phân tích trước

Theo kinh nghiệm của mình, model Claude dùng trong demo **nhìn ảnh khá yếu** (cuối năm 2025). Đây là nhận xét cá nhân từ quá trình sử dụng, không phải kết quả đo đạc. Với layout phức tạp, mình thường đi vòng qua một chatbot có vision tốt hơn như ChatGPT:

1. Đưa ảnh vào ChatGPT với prompt:

   ```text
   Phân tích cấu trúc layout của hình ảnh này với HTML và Tailwind CSS
   ```

2. Lấy toàn bộ kết quả phân tích, dán vào AI coding agent và nhờ nó sửa giao diện theo đó.

Cách này cho kết quả chính xác hơn một chút so với việc quăng thẳng tấm ảnh cho coding agent. Với layout đơn giản như lưới sản phẩm trong demo thì cách 1 là đủ.

Cách 2 còn có một lợi ích không phụ thuộc vào model: bản mô tả layout bằng chữ là thứ các bạn đọc và sửa được trước khi đưa cho coding agent, còn với tấm ảnh thì các bạn không biết model đã hiểu nó ra sao.

> **Lưu ý:** Nhận xét "Claude nhìn ảnh yếu" gắn với các model năm 2025. Tính đến tháng 11/2026, tài liệu của Anthropic ghi mọi model Claude đang lưu hành đều nhận ảnh đầu vào và nêu xử lý ảnh là một điểm mạnh; mình chưa tìm được phép so sánh độc lập nào giữa các hãng cho đúng việc đọc layout giao diện. Cách chắc nhất là tự thử: đưa cùng một ảnh mẫu cho coding agent các bạn đang dùng theo cách 1, nếu kết quả lệch nhiều thì chuyển sang cách 2. Nguồn: [Models overview của Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview).

---

## Đánh giá Spec Kit sau demo

Kết luận của mình sau khi chạy hết quy trình: Spec Kit **chỉ có như vậy, không có gì đặc biệt**. Muốn làm thật kỹ thì dùng, còn không thì làm theo cách bình thường là đủ.

| Khía cạnh | Nhận xét |
|---|---|
| Độ chi tiết | AI làm kỹ hơn, tài liệu đầy đủ (spec, plan, tasks, checklist). |
| Chi phí | **Rất tốn token** và chạy lâu. Nếu dùng trên Cursor hoặc Claude Code thì cần cẩn thận vì token bị đốt rất nhanh. |
| Độ linh hoạt | Đôi khi ràng buộc quá mức so với nhu cầu. |
| Chất lượng kết quả | Với ví dụ nhỏ như flash sale, có Spec Kit hay không thì kết quả cũng như nhau. Model hiện tại tự hiểu được yêu cầu, chỉ cần đưa vào là làm. |
| Test tự sinh | Không nên tin tuyệt đối (xem bên dưới). |

Ba lý do chính khiến mình không dùng Spec Kit thường xuyên:

1. **Phần lớn thời gian các bạn làm việc trên một source code có sẵn.** Bản thân project và bộ rule các bạn đã xây đủ để AI hiểu và làm tiếp. Thêm một lớp system prompt dày như Spec Kit chỉ làm chạy lâu và tốn token hơn mà không thêm nhiều lợi ích.
2. **Năng lực nội tại của các model mới đã khá tốt.** Chúng chạy mượt mà không cần bị ép nhiều như vậy.
3. **TDD do AI tự sinh không bảo đảm đúng.** AI vẫn là AI: nếu nó hiểu sai yêu cầu thì viết test sai, rồi viết code sai theo cho pass test. Khi đó chạy test lại cũng không phát hiện được gì. Mỗi lần thấy AI bắt đầu sinh test hàng loạt, mình thường dừng lại và yêu cầu nó viết code luôn, bỏ qua phần test.

Nói vui thì đôi khi các bộ kit kiểu này giống như đang "tiếp tay" cho model lấy thêm tiền của mình.

Cũng cần nói cho công bằng: đánh giá trên rút ra từ một demo nhỏ chỉ có frontend và từ thói quen làm việc trên source code đã có rule tốt. Spec Kit được thiết kế cho hoàn cảnh khác: tính năng lớn, nhiều người cùng làm, cần văn bản để review trước khi viết code và để người sau đọc lại vì sao hệ thống được làm như vậy. Trong hoàn cảnh đó, spec và plan là thứ có giá trị chứ không chỉ là chi phí token. Về test, cách giảm rủi ro "test sai, code sai theo" không nhất thiết là bỏ test: các bạn có thể tự đọc và duyệt danh sách test case (chỉ cần đọc tên và ý định của từng test) trước khi cho AI viết code, vì đó là chỗ con người kiểm tra được AI có hiểu đúng yêu cầu hay không.

---

## Ba điều kiện để AI sửa được lỗi

Khi AI sinh code bị lỗi và sửa mãi không được, nhất là với ngôn ngữ mình không rành, thì xử lý thế nào? Vấn đề này gồm ba thứ.

```mermaid
flowchart TB
    Q["AI sửa mãi không hết lỗi"] --> A["1. Con người biết code<br/>để xử lý khi AI bó tay"]
    Q --> B["2. Model đủ mạnh"]
    Q --> C["3. Kỹ năng dùng AI:<br/>hiểu, hỗ trợ và kiểm soát nó"]
```

### 1. Người dùng phải biết code

Đây là điều kiện tiên quyết. Nếu AI làm sai, con người vẫn phải xử lý được. Thông thường AI làm trước; phần nào khó hoặc AI bó tay thì mình tự xử lý.

### 2. Model phải đủ mạnh

Các model cỡ Claude Sonnet 4 hay 4.5 (cuối năm 2025) là đủ mạnh. Dùng model quá yếu thì gặp rất nhiều hạn chế, và dù các bạn làm gì thì cũng chịu.

> **Lưu ý:** Claude Sonnet 4 đã ngừng trên Claude API từ 15/6/2026, Claude Sonnet 4.5 ngừng từ ngày 30/11/2026. Tính đến tháng 11/2026, dòng model hiện hành của Anthropic gồm Claude Fable 5.2, Claude Opus 5.5, Claude Sonnet 5.5 và Claude Haiku 5.5; Sonnet 5.5 có giá 2 USD cho một triệu token đầu vào và 10 USD cho một triệu token đầu ra. Nguyên tắc vẫn giữ nguyên: hãy dùng model thuộc nhóm mạnh của thời điểm các bạn đang làm việc. Tên và giá model đổi liên tục, các bạn xem bảng hiện hành tại [Models overview](https://platform.claude.com/docs/en/about-claude/models/overview) và [Model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations).

### 3. Kỹ năng dùng AI: đưa đủ và đúng thông tin

Để sửa được lỗi, AI cần có đầy đủ những thứ nó cần, và những thứ đó phải **đúng**.

Ví dụ kinh điển: backend đang chạy ở port 5000 nhưng các bạn lại nói với AI rằng backend chạy ở port 3000 và ép nó sửa theo hướng đó. Nó có chạy mấy chục lần thì vẫn vậy. Nó sẽ kết luận backend ở port 3000 không tồn tại, hoặc gọi nhầm sang một backend khác đang chiếm port 3000 và nhận về dữ liệu cũ. Các bạn hỏi vì sao dữ liệu không đúng, nó lại sửa tiếp, và cả hai bị kẹt trong một vòng lặp. Mình đã thấy chuyện này xảy ra trong thực tế. Phần con người ở đây đóng vai trò rất quan trọng.

Ngoài ra, để tránh các tình huống này, source code nên được tổ chức chuẩn: file được chia nhỏ, có bộ rule và nguyên tắc rõ ràng.

### Ví dụ thực tế: AI làm hỏng store

Gần đây mình gặp một lỗi do AI gây ra trong một trang dùng thư viện state management:

1. Mình yêu cầu AI sửa một số thứ trên trang.
2. Chạy lên thì Next.js báo lỗi vòng lặp vô hạn. Nguyên nhân bề mặt: store phát một action, một subscription ở chỗ khác nhận được rồi lại bắn ngược về store, tạo thành vòng lặp.
3. Mình yêu cầu AI kiểm tra lại và **tìm nguyên nhân gốc**. AI chỉ ra lỗi nằm ở cách tách phần subscription của store.
4. Sau khi AI sửa xong, mình chạy thêm một prompt yêu cầu **cập nhật rule**: lỗi kiểu này nên được ghi vào rule để lần sau AI tránh lặp lại.

Bước 4 là kỹ năng cần để ý: sửa xong lỗi chưa phải là xong, hãy biến bài học đó thành rule. Prompt cho bước này có thể ngắn như sau:

```text
Lỗi vừa rồi có nguyên nhân gốc là gì? Hãy viết thành một rule ngắn gọn, nêu rõ nên làm gì và không nên làm gì,
rồi thêm vào file rule của project để lần sau không lặp lại.
```

Một rule tốt mô tả nguyên nhân gốc và cách làm đúng, không chép lại thông báo lỗi. Sau khi AI ghi xong, các bạn đọc lại file rule: nếu AI viết dài dòng hoặc ghi một điều chỉ đúng cho đúng một file thì sửa hoặc xoá bớt.

---

## Memory và cách cho AI nhớ lỗi đã gặp

Câu hỏi nối tiếp: có thể cho AI tự cập nhật system prompt theo các lỗi đã gặp không? Nguyên tắc là AI **phải có memory**. Có ba cách.

| Cách | Làm thế nào |
|---|---|
| Vùng memory của công cụ | Một số công cụ như Windsurf có sẵn vùng memory. Các bạn prompt yêu cầu "nhớ điều này vào memory". |
| File hướng dẫn của công cụ | Tự duy trì file mà công cụ luôn đọc: Claude Code dùng `CLAUDE.md`, Codex dùng `AGENTS.md`, Gemini dùng file riêng của nó là `GEMINI.md`. |
| Thư mục memory tự tạo | Tạo một thư mục `memory` trong project, lưu file vào đó, và quy định trong workflow rằng AI phải đọc memory trước khi làm để có thông tin cần thiết và không lặp lại lỗi cũ. Spec Kit cũng làm đúng như vậy. |

Bản chất của mọi loại memory là **system prompt**: khi chạy, nội dung memory được nạp vào cho AI. Vì thế ghi ở đâu cũng được, kể cả một file Markdown riêng, **miễn là đừng để file quá dài**. Cách nói này là đơn giản hoá: tuỳ công cụ, nội dung memory có thể được chèn vào system prompt hoặc vào phần đầu của hội thoại, nhưng hệ quả thì giống nhau. Memory chiếm chỗ trong context ở mỗi lần chạy, và file càng dài thì AI càng dễ bỏ sót chỉ dẫn trong đó. Tài liệu của Claude Code khuyên giữ mỗi file `CLAUDE.md` dưới khoảng 200 dòng.

> **Lưu ý:** Tính đến tháng 11/2026, Claude Code đọc được cả `AGENTS.md`: nếu project không có `CLAUDE.md` thì nó dùng `AGENTS.md` làm chỉ dẫn, nên một file dùng chung cho nhiều công cụ là khả thi. Claude Code cũng có thêm **auto memory**, tức các ghi chú do chính Claude tự viết từ những lần các bạn sửa lưng nó, tách riêng khỏi `CLAUDE.md` do các bạn viết. Lệnh `/init` sinh sẵn một file `CLAUDE.md` khởi đầu từ source code. Vùng Memories của Windsurf thì mình chưa kiểm chứng được tình trạng sau khi công cụ đổi tên thành Devin Desktop; các bạn xem tài liệu của Devin Desktop trước khi dựa vào tính năng này. Nguồn: [How Claude remembers your project](https://code.claude.com/docs/en/memory).

### Memory trong ChatGPT

ChatGPT cũng có memory theo cơ chế tương tự:

- Khi các bạn chat nhiều, nó tự ghi nhớ thông tin về các bạn. Thỉnh thoảng các bạn sẽ thấy thông báo "Memory updated".
- Các bạn có thể prompt thẳng "nhớ điều này vào memory".
- Phần quản lý nằm trong Settings, mục cá nhân hoá. Ở đó các bạn xem, sửa hoặc xoá những memory không còn cần.
- Mỗi lần chạy, AI kiểm tra phần memory này. Dùng lâu, nó biết tính cách và cách prompt của các bạn để lần sau làm đúng ý hơn. Nếu hỏi "bạn thấy tôi là người thế nào", câu trả lời của nó được lấy từ chính phần memory đó.

> **Lưu ý:** Tính đến tháng 11/2026, phần quản lý nằm ở Settings → Personalization → Memory. ChatGPT tách hai loại: **saved memories** (những điều các bạn bảo nó nhớ hoặc nó tự lưu) và **reference chat history** (tham chiếu các hội thoại cũ). Saved memory được lưu riêng, nên xoá hội thoại gốc chưa chắc xoá được memory tạo ra từ hội thoại đó; muốn xoá hẳn thì phải xoá cả hai. Các tuỳ chọn có thể khác nhau theo gói, khu vực và nền tảng. Nguồn: [Memory FAQ của OpenAI](https://help.openai.com/en/articles/8590148-memory-faq).

---

## Chọn ngôn ngữ khi sinh code bằng AI

Chi phí token cũng phụ thuộc vào ngôn ngữ lập trình. Theo kinh nghiệm của mình, có thể nhìn ba ngôn ngữ phổ biến như sau.

| Ngôn ngữ | Ưu điểm khi sinh code bằng AI | Nhược điểm |
|---|---|---|
| Python | Ngắn gọn, thuộc nhóm **ít tốn token nhất**. | Bài không bàn thêm. |
| Go | Ngôn ngữ static, code **ổn định và an toàn** hơn. | Tốn token hơn, theo ước lượng của mình khoảng **gấp rưỡi** cho phần backend. Go không có sẵn các hàm xử lý mảng kiểu `map`, nên phải viết vòng lặp thủ công. |
| JavaScript | Đơn giản, làm được nhiều thứ. | Ngôn ngữ dynamic: nhiều lỗi phải đến lúc chạy mới phát hiện, khá khó chịu. |

Gợi ý của mình: muốn tiết kiệm token thì chọn Python, muốn ổn định thì chọn Go và chấp nhận tốn token hơn, còn muốn đơn giản thì JavaScript vẫn ổn.

Bảng trên là kinh nghiệm cá nhân, và con số "gấp rưỡi" là ước lượng chứ không phải số đo. Các phép đo công khai ủng hộ hướng nhận định này và cho bức tranh chi tiết hơn:

- **Python gọn nhưng không phải ngôn ngữ ngắn nhất**, dù nhiều người vẫn nghĩ vậy. Một phép đo tháng 1/2026 trên các lời giải của Rosetta Code cho 19 ngôn ngữ phổ biến, dùng tokenizer của GPT-4, cho thấy Clojure tốn ít token nhất và C tốn nhiều nhất, chênh nhau khoảng 2,6 lần. Nói Python thuộc nhóm gọn thì đúng, nói "ngắn nhất" thì không.
- **Python là ngôn ngữ rẻ nhất trong một nghiên cứu về coding agent.** Nghiên cứu năm 2026 của Wu, Anderson và Guha cho năm model giải cùng bộ bài bằng Python, Java, Rust và OCaml, rồi đếm tổng token đầu ra. Python thấp nhất ở mọi model; Java và Rust tốn khoảng 1,2 đến 1,6 lần so với Python ở bốn trên năm model. Nghiên cứu này không đo Go hay JavaScript, nên chưa có số liệu độc lập cho con số "gấp rưỡi" của Go.
- **Về Go:** từ Go 1.21, thư viện chuẩn có package `slices` và `maps` với nhiều hàm tiện ích (sắp xếp, tìm kiếm, `Contains`, `IndexFunc`…), nhưng đúng là vẫn không có `Map`, `Filter` hay `Reduce`, nên biến đổi một mảng vẫn phải viết vòng lặp `for`. Go cũng dài hơn vì phải xử lý lỗi tường minh bằng `if err != nil`.
- **Token không phải toàn bộ chi phí.** Một ngôn ngữ static như Go hay TypeScript cho AI phản hồi sớm từ compiler, nhờ đó bớt số vòng sửa lỗi lúc chạy. Số token cho một lần sinh code ít hơn chưa chắc dẫn tới tổng chi phí thấp hơn.
- **JavaScript:** nhược điểm "lỗi lộ ra lúc chạy" là lý do nhiều team dùng TypeScript khi sinh code bằng AI, đổi lại code dài hơn một chút vì có khai báo kiểu.

Nguồn: [Which programming languages are most token-efficient?](https://martinalderson.com/posts/which-programming-languages-are-most-token-efficient/), [The Best Programming Language for Tokenmaxxing](https://arxiv.org/abs/2607.22807), [package slices của Go](https://pkg.go.dev/slices).

---

## Làm giao diện trước hay backend trước

Từ website flash sale đã có, các bạn hoàn toàn có thể sinh ngược xuống backend: dựa vào rule và logic flash sale đã thể hiện trên giao diện, yêu cầu AI sinh nhanh một backend hỗ trợ đúng giao diện đó.

Dạo gần đây mình thường **làm giao diện trước, backend sau**:

- Giao diện là phần khó và tốn thời gian, vì có quá nhiều biến thể và có yếu tố đẹp xấu. Làm trước để chỉnh giao diện và logic hiển thị cho xong.
- Backend là phần mình tự tin kiểm soát được nhiều hơn, nên để sau.

---

## Lỗi thường gặp và mẹo

- **Đưa sai thông tin môi trường cho AI.** Nói sai port, sai đường dẫn hay sai trạng thái hệ thống sẽ khiến AI sửa theo hướng sai mãi mãi. Hãy kiểm tra lại dữ kiện mình cung cấp trước khi bắt AI sửa lần thứ n.
- **Để AI tự cài thư viện theo trí nhớ.** AI hay sai ở bước cài Tailwind CSS. Hãy đưa link tài liệu cài đặt hoặc dùng Context7 ngay từ đầu, và nhắc lại khi thấy nó quên.
- **Để AI đi sai hướng quá lâu.** Đã vào sai hướng thì quay đầu rất khó. Thấy AI bắt đầu tự chế thì dừng lại và đưa tài liệu đúng ngay.
- **Tin hoàn toàn vào test do AI sinh.** Test sai dẫn đến code sai mà vẫn pass.
- **Tin vào dấu tick hoàn thành.** AI có thể đánh dấu xong các task kiểu "tối ưu hiệu năng" mà không làm gì thật. Hãy tự kiểm tra.
- **Lệnh hỏi tương tác trong terminal.** Một số lệnh tạo project hỏi lại người dùng trước khi chạy. Nếu thấy AI đứng yên, hãy xem terminal có đang chờ các bạn chọn không; nếu lệnh có cờ chạy không tương tác (như `--no-interactive` của `create-vite`) thì ghi vào rule để AI dùng.
- **File sinh ra quá lớn.** Công cụ quay lâu là dấu hiệu AI đang sinh một file to. Yêu cầu tách nhỏ file để AI xử lý từng phần.
- **Ảnh trong giao diện do AI sinh thường lỗi.** AI không biết ảnh thật nằm ở đâu. Hãy tự cung cấp ảnh hoặc nguồn ảnh.
- **Model nhìn ảnh kém.** Nhờ một chatbot có vision tốt phân tích ảnh thành mô tả layout bằng HTML và Tailwind CSS, rồi đưa mô tả đó cho coding agent.
- **Chỉ gửi phần tóm tắt vào context.** Với dữ liệu tham chiếu (case study, sản phẩm), chỉ gửi `id`, tiêu đề và một trường tóm tắt ngắn; phần chi tiết tra lại theo `id`.
- **Sửa xong lỗi thì cập nhật rule hoặc memory.** Đừng để AI lặp lại cùng một lỗi ở lần sau.
- **Giữ file rule và memory ngắn gọn.** Chúng được nạp vào như system prompt mỗi lần chạy.
- **Không cần model đắt cho mọi việc.** Với những việc không đòi hỏi sinh code khó, theo kinh nghiệm của mình một model tầm trung là đủ sức chạy.

---

## Câu hỏi thường gặp

**Spec Kit dùng với model Claude mới thì có tốt hơn không?**
Cũng bình thường. Spec Kit chỉ thêm các system prompt, giúp AI làm chi tiết và chỉn chu hơn ở tiểu tiết. Với các model mới vốn đã tốt, lợi ích không nhiều so với lượng token bỏ ra.

**Có agent nào chuyên làm kiểm thử không?**
Mình không biết agent chuyên biệt nào, nhưng AI coding agent vẫn làm được testing. Với automation test trên website, cách phổ biến là cài thêm MCP, thường là Playwright. Playwright MCP là MCP server của Microsoft cho phép AI điều khiển trình duyệt thật (mở trang, bấm nút, điền form, đọc nội dung trang); với Claude Code, lệnh cài theo README chính thức là `claude mcp add playwright npx @playwright/mcp@latest`, các công cụ khác khai báo lệnh `npx @playwright/mcp@latest` trong cấu hình MCP ([nguồn](https://github.com/microsoft/playwright-mcp)). Còn test logic hay test theo use case thì dễ: AI chạy qua, test và làm một bảng report cho các bạn. Ở bài trước, phần subagent cũng đã nhắc đến demo của Anthropic về việc cho AI kiểm tra code của một commit hoặc một pull request; đó cũng là một dạng.

**AI sửa mãi không hết lỗi, mà mình lại không rành ngôn ngữ đó thì sao?**
Xem phần [Ba điều kiện để AI sửa được lỗi](#ba-điều-kiện-để-ai-sửa-được-lỗi). Tóm lại: các bạn phải biết code ở mức xử lý được khi AI bó tay, phải dùng model đủ mạnh, và phải cung cấp cho AI thông tin đầy đủ, chính xác.

**Có cho AI tự cập nhật system prompt theo các lỗi đã gặp được không?**
Được, thông qua memory: dùng vùng memory của công cụ, duy trì file như `CLAUDE.md` hay `AGENTS.md`, hoặc tự tạo thư mục memory và yêu cầu workflow đọc nó. Ghi ra một file Markdown riêng cũng được, miễn file không quá dài.

**Vì sao trước đây ChatGPT hay hiện hai câu trả lời song song để mình chọn?**
Đó là bước **thu thập dữ liệu ưu tiên** (preference data, kiểu so sánh A/B): hệ thống cố tình đưa hai phương án để người dùng chọn câu trả lời tốt hơn, tức người dùng đang giúp nhà cung cấp tối ưu kết quả. Nhiều người gọi luôn giao diện này là **reinforcement learning from human feedback** (RLHF), nhưng RLHF thật ra là tên của kỹ thuật huấn luyện dùng loại dữ liệu này: người đánh giá chọn câu trả lời tốt hơn, từ đó huấn luyện một mô hình chấm điểm, rồi dùng mô hình chấm điểm để tinh chỉnh model chính. Chính giao diện ChatGPT ghi lựa chọn của các bạn "giúp ChatGPT tốt hơn", nhưng OpenAI không công bố cụ thể dữ liệu này được dùng để huấn luyện hay chỉ để so sánh các phiên bản model, nên việc dữ liệu này phục vụ RLHF là suy luận hợp lý chứ không phải thông tin chính thức. Cuối năm 2025, thỉnh thoảng giao diện này vẫn xuất hiện.

**Agent Builder của OpenAI có đáng quan tâm không?**
Mình mới xem phần giới thiệu chứ chưa dùng thực tế. Về bản chất đây là công cụ kéo thả các node để dựng workflow cho agent, khá đơn giản và hướng tới người làm low-code. Theo mình, với lập trình viên thì nó không quá quan trọng.

> **Lưu ý:** Agent Builder ra mắt ngày 6/10/2025 trong bộ AgentKit, ở dạng beta. Ngày 3/6/2026 OpenAI thông báo ngừng Agent Builder: công cụ này ngừng trên nền tảng OpenAI từ ngày 30/11/2026. OpenAI khuyên chuyển sang Agents SDK nếu muốn giữ workflow dưới dạng code, hoặc Workspace Agents trong ChatGPT nếu chỉ cần mô tả bằng ngôn ngữ tự nhiên. Nguồn: [Introducing AgentKit](https://openai.com/index/introducing-agentkit/).

**Các ứng dụng tích hợp trong ChatGPT (qua Apps SDK) hoạt động thế nào?**
Một số hãng tích hợp ứng dụng của họ ngay trong giao diện chat, ví dụ Canva. Các bạn cũng có thể kết nối thêm nguồn dữ liệu như tài khoản Google: cấp quyền (authorize) xong là ChatGPT chạy được tác vụ trên nguồn đó ngay trong khung chat. Bản chất cách làm này giống MCP, và giống theo nghĩa đen: OpenAI công bố Apps SDK được xây trên Model Context Protocol, tức một app trong ChatGPT về cơ bản là một MCP server có kèm phần giao diện hiển thị trong khung chat ([nguồn](https://openai.com/index/introducing-apps-in-chatgpt/)). Kiến thức về MCP ở các bài trước vì vậy áp dụng được trực tiếp.

**Có cần cấu hình gì đặc biệt cho công cụ để được kết quả như trong bài không?**
Không. Mình dùng công cụ gần như nguyên bản mặc định, chỉ đăng nhập rồi dùng. Kết quả trong các demo đến từ prompt, tài liệu đưa vào và cách kiểm soát AI, không đến từ cấu hình riêng nào.

**AI thay đổi nhanh như vậy, có cần lo bị tụt lại không?**
Lĩnh vực này thay đổi rất nhanh: chỉ một hai tháng là mọi thứ đã khác. Các bạn không cần FOMO. Chỉ cần kiến thức nền tảng đủ tốt; model tốt lên thì các bạn dùng càng hiệu quả hơn.

---

## Bài tập thực hành

**Bài 1: Dựng một POC bằng một prompt.** Chọn một ý tưởng trong công việc của các bạn (ví dụ công cụ gợi ý câu trả lời cho email khách hàng). Viết prompt bằng lời thường gồm hai phần như ví dụ ở mục [Dùng AI để dựng POC nhanh](#dùng-ai-để-dựng-poc-nhanh): mô tả màn hình và mô tả dữ liệu mock dạng JSON. Đưa cho AI coding agent và để nó tự chọn công nghệ. Kết quả cần đạt: ứng dụng chạy được trên máy, có ít nhất một màn hình hiển thị dữ liệu mock và một nút gọi LLM thật rồi hiển thị kết quả.

**Bài 2: Áp dụng mẹo AI context và đo hiệu quả.** Trong POC ở bài 1 (hoặc một file JSON bất kỳ có khoảng 10 bản ghi dài), thêm cho mỗi bản ghi một trường tóm tắt một câu. Viết hai phiên bản prompt: một bản gửi toàn bộ dữ liệu, một bản chỉ gửi `id`, tiêu đề và trường tóm tắt, và yêu cầu LLM trả về JSON chứa `id` của các bản ghi phù hợp. So sánh số token đầu vào của hai bản (xem trong trang thống kê của nhà cung cấp API) và kiểm tra hai bản có chọn ra cùng các bản ghi hay không.

**Bài 3: Chạy trọn quy trình Spec Kit trên một tính năng nhỏ.** Cài Specify CLI theo mục [Chuẩn bị](#chuẩn-bị), chạy `specify init --here --integration <khoá>` trong một thư mục trống, rồi lần lượt chạy constitution, specify, plan, tasks, implement cho một trang web nhỏ chỉ có frontend (ví dụ trang đếm ngược tới một sự kiện, có danh sách sự kiện mock). Trong lúc chạy, ghi lại ba thứ: số task được sinh ra, thời gian chạy, và những chỗ AI đánh dấu xong nhưng các bạn kiểm tra thấy chưa làm thật. Sau đó làm lại đúng tính năng đó bằng một prompt trực tiếp không dùng Spec Kit, và viết vài dòng so sánh hai kết quả để tự rút ra nhận định của các bạn, rồi đối chiếu với phần [Đánh giá Spec Kit sau demo](#đánh-giá-spec-kit-sau-demo).

**Bài 4: Chỉnh giao diện theo ảnh mẫu bằng hai cách.** Chụp một thành phần giao diện các bạn thích (thẻ sản phẩm, thanh điều hướng). Làm cách 1: đưa ảnh thẳng cho coding agent. Sau đó hoàn tác thay đổi và làm cách 2: nhờ một chatbot phân tích cấu trúc layout thành HTML và Tailwind CSS, đọc lại bản phân tích, rồi đưa cho coding agent. So sánh hai kết quả với ảnh gốc và ghi lại cách nào sát hơn với model các bạn đang dùng.

**Bài 5: Biến một lỗi thành rule.** Lần tới khi AI gây ra một lỗi trong project của các bạn, đừng dừng ở việc sửa xong. Yêu cầu AI tìm nguyên nhân gốc, viết thành một rule ngắn và ghi vào file chỉ dẫn mà công cụ của các bạn đọc (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md` hoặc thư mục memory tự tạo). Mở một phiên chat mới, giao lại một việc tương tự và kiểm tra AI có tránh được lỗi cũ không. Cuối cùng đọc lại file chỉ dẫn và cắt những dòng thừa để file không phình ra.

---

## Tóm tắt

- **POC bằng AI:** một prompt đơn giản cộng với một AI coding agent đủ để dựng bản demo có giao diện, dữ liệu mock và lời gọi LLM thật. Có bản chạy được thì việc trình bày ý tưởng với đối tác nhanh và dễ hơn nhiều.
- **POC trợ lý chăm sóc khách hàng:** assistant hỗ trợ nhân viên (không phải chatbot trả lời khách). Nó phân tích hội thoại, tìm case study trùng khớp, gợi ý câu trả lời và sản phẩm đề xuất; kết quả LLM trả về dạng JSON.
- **Mẹo AI context:** chỉ gửi `id`, tiêu đề và một trường tóm tắt ngắn vào prompt thay vì toàn bộ dữ liệu. Đây cũng là tư duy của RAG; ở quy mô lớn thì chuyển trường này thành vector database.
- **Spec Kit** là một bộ prompt, workflow và template, không phải agent, và dùng được với mọi công cụ, mọi model. Quy trình: `specify init` → constitution (rule chung, chạy một lần) → specify (xây gì, vì sao, không nêu tech stack) → plan (tech stack, cấu trúc) → tasks → implement (theo TDD). Tên cờ và tên slash command đã đổi so với năm 2025 (`--integration` thay `--ai`, tên lệnh tuỳ công cụ), xem các khối lưu ý trong bài.
- **Đánh giá Spec Kit:** làm kỹ và nhiều tài liệu, nhưng rất tốn token, chạy lâu, đôi khi ràng buộc quá mức. Với project đã có source code và rule tốt, hoặc với bài toán nhỏ, lợi ích không đáng kể. Test do AI sinh có thể sai cùng với code.
- **Chỉnh giao diện theo ảnh:** đưa ảnh mẫu cho coding agent, hoặc nhờ một model vision tốt phân tích layout thành HTML và Tailwind CSS rồi đưa kết quả cho coding agent.
- **Ba điều kiện để AI sửa được lỗi:** người dùng biết code, model đủ mạnh, và kỹ năng dùng AI (đưa đủ và đúng thông tin, kiểm soát hướng đi của nó).
- **Memory:** về bản chất là system prompt được nạp mỗi lần chạy. Dùng vùng memory của công cụ, file `CLAUDE.md` hoặc `AGENTS.md`, hay một thư mục memory riêng. Sửa xong lỗi thì cập nhật rule, và giữ file ngắn.
- **Ngôn ngữ:** Python thuộc nhóm ít tốn token nhất; Go ổn định nhờ static nhưng tốn token khoảng gấp rưỡi (ước lượng cá nhân); JavaScript đơn giản nhưng lỗi lộ ra lúc chạy. Các phép đo công khai ủng hộ việc Python thuộc nhóm rẻ token, nhưng token cho một lần sinh code không phải toàn bộ chi phí.
- **Thứ tự làm việc:** mình thường làm giao diện trước vì nhiều biến thể và tốn thời gian chỉnh, rồi mới sinh backend theo giao diện.
- **Lời nhắn cuối khoá:** AI thay đổi theo từng tháng, không cần FOMO. Nắm chắc nền tảng (prompt, context, rule, memory, cách kiểm soát agent) thì model càng tốt, các bạn càng làm việc năng suất hơn.

---

[← Bài trước](08-claude-code-commands-va-subagents.md) · [Mục lục](README.md)
