# Bài 2: Coding agent và cách giao việc cho agent

[← Bài trước](01-llm-va-prompting-co-ban.md) · [Mục lục](README.md) · [Bài tiếp →](03-context-engineering-cho-du-an.md)

Ở bài trước, các bạn đã chat với một model chạy trong LM Studio và luyện prompt cơ bản. Khi chỉ chat, model trả lời ra code rồi các bạn phải tự tạo file, tự dán code, tự chạy. **Coding agent** làm thay các bạn phần đó: nó tự tạo file, tự chạy lệnh, tự đọc lỗi và tự sửa. Bài này giải thích agent hoạt động thế nào và vì sao chi phí của nó phụ thuộc vào prompt caching, điểm qua các nhóm công cụ, rồi cùng làm hai demo từ thư mục rỗng: một app chat gọi vào LM Studio (dùng **Claude Code** chạy trong terminal của VS Code) và một landing page sinh từ một file prompt khởi tạo (dùng **Codex CLI** làm agent thứ hai để so sánh).

Bài chỉ dừng ở mức sử dụng cơ bản. Quản lý context cho dự án thật nằm ở [Bài 3](03-context-engineering-cho-du-an.md), MCP ở [Bài 4](04-mcp-noi-agent-voi-cong-cu.md), rule ở [Bài 5](05-kien-truc-code-va-rules.md). Công cụ đổi giá và đổi giao diện rất nhanh, nên bài nêu ít con số và dẫn link trang chính thức; còn cách làm việc với agent (viết prompt, đọc lỗi, kiểm tra kết quả) thì dùng được ở mọi công cụ.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Agent khác chat ở chỗ nào](#agent-khác-chat-ở-chỗ-nào)
- [Vòng lặp agent](#vòng-lặp-agent)
- [Prompt caching và chi phí](#prompt-caching-và-chi-phí)
- [Các coding agent hiện hành và cách tính phí](#các-coding-agent-hiện-hành-và-cách-tính-phí)
- [Demo 1 - App chat gọi vào LM Studio bằng Claude Code](#demo-1---app-chat-gọi-vào-lm-studio-bằng-claude-code)
- [Nhận diện cấu hình Tailwind lệch phiên bản](#nhận-diện-cấu-hình-tailwind-lệch-phiên-bản)
- [Demo 2 - Landing page từ prompt khởi tạo bằng Codex CLI](#demo-2---landing-page-từ-prompt-khởi-tạo-bằng-codex-cli)
- [Cùng một model nhưng mỗi agent cho kết quả khác nhau](#cùng-một-model-nhưng-mỗi-agent-cho-kết-quả-khác-nhau)
- [Thói quen cơ bản khi làm việc với agent](#thói-quen-cơ-bản-khi-làm-việc-với-agent)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu agent khác chat thường ở đâu, và "tính agentic" của một agent nghĩa là gì.
- Hiểu vòng lặp giữa ứng dụng agent và LLM, và vì sao prompt caching quyết định phần lớn chi phí khi code bằng AI.
- Tự tính được chi phí một request từ số token và bảng giá chính thức.
- Biết ba nhóm coding agent (AI editor, extension dùng API key, CLI agent) và cách từng nhóm tính phí.
- Tự dựng được một app chat gọi vào LM Studio từ thư mục rỗng chỉ bằng prompt, và xử lý được các lỗi hay gặp: CORS, trùng port, cấu hình Tailwind lệch phiên bản.
- Biết nhờ một AI khác viết prompt khởi tạo chi tiết, lưu thành file rồi giao cho agent thực thi.
- Giải thích được vì sao cùng một model mà mỗi agent cho kết quả khác nhau, và biết cách tự so sánh hai agent.
- Có các thói quen nền tảng: dùng Git, mở hội thoại mới cho task mới, đưa tài liệu cho agent, nói thẳng nguyên nhân lỗi khi mình đã biết.

## Chuẩn bị

- Kiến thức [Bài 1](01-llm-va-prompting-co-ban.md): chạy model trong LM Studio, prompt cơ bản, token, context window, temperature, tool calling.
- **LM Studio** bản 0.4.0 trở lên, đã tải sẵn ít nhất một model nhỏ. Nên chọn model không có thinking để phản hồi nhanh.
- **Node.js** 20.19 trở lên hoặc 22.12 trở lên (yêu cầu của Vite 8) và **pnpm** (các bạn dùng npm cũng được).
- **Git**.
- **VS Code** làm editor để đọc file và xem diff, cùng terminal tích hợp của nó để chạy agent.
- Hai CLI agent. Bài này dùng:
  - **Claude Code** cho demo 1. Cần một gói Claude trả phí từ Pro trở lên (gói miễn phí của claude.ai không kèm Claude Code) hoặc tài khoản Claude Console; bảng gói xem ở [claude.com/pricing](https://claude.com/pricing). Cách cài và đăng nhập tối thiểu nằm ở bước 2 của demo 1, phần đầy đủ ở [Bài 7](07-claude-code-co-ban.md).
  - **Codex CLI** cho demo 2, đăng nhập bằng tài khoản ChatGPT từ gói Plus trở lên (gói Free và Go chỉ có Codex trong ứng dụng desktop, không có CLI). Bảng gói xem ở [trang giá của Codex](https://learn.chatgpt.com/docs/pricing).
- Một AI chat để viết prompt khởi tạo ở demo 2. Bài dùng **Perplexity**; các bạn thay bằng AI chat nào đang có cũng được.

Nếu các bạn đang dùng công cụ khác (Cline, Antigravity CLI, Devin Desktop…), cứ làm theo bằng công cụ đó: prompt và quy trình giữ nguyên, chỉ khác tên nút và tên lệnh. Cách chọn công cụ theo túi tiền nằm ở [Bài 0](00-gioi-thieu-khoa-hoc.md).

---

## Agent khác chat ở chỗ nào

Khi chat, các bạn hỏi, model trả lời bằng văn bản và code, rồi các bạn tự tay tạo file và chạy. Với agent, các bạn mô tả việc cần làm, còn agent tự thực hiện: tạo và sửa file, chạy lệnh trong terminal, khởi động dev server, đọc lỗi rồi sửa tiếp. Vai trò của các bạn chuyển sang **duyệt và định hướng**: đọc diff, chấp nhận hoặc từ chối thay đổi, và nói cho agent biết việc tiếp theo.

| | Chat | Coding agent |
|---|---|---|
| Đầu ra | Văn bản và code để các bạn chép | Thay đổi thật trên file, lệnh thật đã chạy |
| Ai chạy code | Các bạn | Agent, trong terminal của nó |
| Ai đọc lỗi | Các bạn, rồi dán lại vào chat | Agent tự đọc lỗi ở terminal; lỗi trong trình duyệt thì các bạn vẫn phải đưa cho nó |
| Số lượt gọi model cho một yêu cầu | Một | Nhiều, có thể vài chục |
| Việc của các bạn | Làm tay mọi thứ | Mô tả việc, duyệt kết quả, cung cấp thông tin còn thiếu |

Lần đầu dùng agent, mình có cảm giác như có một bạn dev junior ngồi code cho mình xem: làm nhanh, chịu khó, nhưng cần được giao việc rõ ràng và cần người xem lại.

Một khái niệm sẽ lặp lại nhiều lần trong khoá là **tính agentic**: mức độ agent tự chủ làm cho tới khi xong việc. Một agent có tính agentic cao sẽ tự chạy lệnh build hoặc run sau khi sửa để kiểm tra kết quả, tự bắt warning và lỗi linter, rồi trả về một bản tổng kết rõ ràng. Agent có tính agentic thấp thì sinh code xong là dừng, các bạn phải tự chạy và báo lỗi lại cho nó. Tính agentic đến từ cả model lẫn ứng dụng bọc quanh model, và đây là thứ các bạn nên quan sát mỗi khi thử một công cụ mới.

---

## Vòng lặp agent

Ở Bài 1 các bạn đã biết **tool calling**: LLM chỉ sinh ra văn bản, nó không tự tạo file hay chạy lệnh được. Ứng dụng agent khai báo cho model một danh sách công cụ (đọc file, ghi file, chạy lệnh terminal, tìm trong code…). Khi cần, model trả về một yêu cầu có cấu trúc kiểu "hãy chạy công cụ ghi file với nội dung này"; ứng dụng thực thi trên máy các bạn rồi gửi kết quả ngược lại cho model ở request kế tiếp.

Coding agent là tool calling chạy trong một **vòng lặp**: model gọi tool, nhận kết quả, quyết định bước tiếp theo, cứ thế cho tới khi nó cho rằng việc đã xong.

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant A as Ứng dụng agent
    participant L as LLM
    U->>A: Prompt yêu cầu
    A->>L: System prompt + định nghĩa tool + prompt
    L-->>A: Kế hoạch và tool call đầu tiên
    A->>A: Chạy tool trên máy (tạo file, chạy lệnh)
    A->>L: Toàn bộ phần trước + kết quả tool
    L-->>A: Tool call tiếp theo
    A->>A: Chạy tool
    A->>L: Toàn bộ phần trước + kết quả tool
    L-->>A: Câu trả lời cuối
    A-->>U: Thay đổi để duyệt và bản tổng kết
```

Ba điều cần nhớ từ sơ đồ này:

- **Một prompt của các bạn thành nhiều request tới model.** Mỗi tool call là một lượt đi về. Sinh cả một project từ thư mục rỗng có thể tốn vài chục lượt. Khi đọc hạn mức của một gói cước, hãy nhớ "một prompt" không phải "một request".
- **LLM không nhớ gì giữa các request.** Ở mỗi lượt, ứng dụng gửi lại **toàn bộ**: system prompt, định nghĩa tool, lịch sử hội thoại, nội dung các file đã đọc, kết quả các tool đã chạy, rồi mới thêm phần mới vào cuối. Context vì thế chỉ có lớn dần trong một hội thoại.
- **System prompt của agent rất dài.** Các bạn không nhìn thấy nó, nhưng nó có mặt trong mọi request. Trong Claude Code, gõ `/context` sẽ thấy context đang bị chiếm bởi những gì (system prompt, tool, file chỉ dẫn, hội thoại…), kể cả khi các bạn mới gõ một câu ngắn.

Về bước lập kế hoạch: các agent thường tự nghĩ một kế hoạch ngắn rồi làm luôn. Nếu muốn tách bạch, các bạn yêu cầu agent **viết plan trước**, đọc và sửa plan, rồi mới cho nó implement. Nhiều công cụ có sẵn chế độ cho việc này: Claude Code có **plan mode** (nhấn `Shift+Tab` cho tới khi thanh trạng thái hiện `⏸ plan mode on`, hoặc gõ `/plan` kèm mô tả việc), Codex CLI có lệnh `/plan`. Quy trình plan cho dự án thật được học kỹ ở [Bài 3](03-context-engineering-cho-du-an.md).

---

## Prompt caching và chi phí

Vì phần đầu của mỗi request giống hệt request trước, nhà cung cấp model **cache** phần đó lại. Phần trùng được đọc từ cache (cache hit, hay cache read) và tính rẻ hơn nhiều so với token input thường.

```mermaid
flowchart LR
    subgraph R1["Request 1"]
        A1["System prompt + tool + prompt"]
    end
    subgraph R2["Request 2"]
        A2["System prompt + tool + prompt<br/>(đọc từ cache, giá rẻ)"] --> B2["Kết quả tool mới<br/>(giá input thường)"]
    end
    subgraph R3["Request 3"]
        A3["Toàn bộ request 2<br/>(đọc từ cache, giá rẻ)"] --> B3["Phần mới ở cuối<br/>(giá input thường)"]
    end
    R1 --> R2 --> R3
```

![Ba chồng giấy cao dần, phần dưới mỗi chồng giống hệt chồng trước và được tô màu cache, chỉ vài tờ mới trên cùng tính giá thường](hinh/02-prompt-cache.webp)

Cache hoạt động theo **tiền tố** (prefix): nhà cung cấp so request mới với các request trước từ token đầu tiên, khớp tới đâu thì phần đó được đọc từ cache. Chỉ cần một ký tự ở đầu thay đổi (ví dụ chèn ngày giờ hiện tại vào đầu system prompt) là toàn bộ phần phía sau không còn khớp.

Vài con số từ tài liệu chính thức để các bạn hình dung:

| | OpenAI | Anthropic |
|---|---|---|
| Cách bật | Tự động với model có hỗ trợ | Khai báo `cache_control` trong request (các coding agent đã làm sẵn việc này) |
| Độ dài tối thiểu để được cache | 1.024 token với các model mới | 512 token với các model hiện hành |
| Giá đọc cache so với input thường | 0,1 lần, hoặc 0,05 lần ở một số model mới | 0,1 lần mặc định; 0,05 lần với Opus 5.5 và Sonnet 5.5; 0,025 lần với Fable 5.2 |
| Giá ghi cache so với input thường | 1,25 lần cho 30 phút mặc định, 2,5 lần nếu chọn 12 giờ trên Responses API (GPT-5.6 trở lên) | 1,25 lần (giữ 5 phút) hoặc 2 lần (giữ 1 giờ) |
| Thời gian giữ cache mặc định | Tối thiểu 30 phút với các model mới | 5 phút, được làm mới miễn phí mỗi lần dùng lại |

Nguồn: [Prompt caching của OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching), [Prompt caching của Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-caching). Con số khác nhau theo từng model, các bạn xem trang gốc khi cần tính chính xác.

### Tự tính chi phí một request

Giả sử một lượt agent sinh app dùng Claude Sonnet 5.5 và trang usage báo các con số sau. Đây là **số giả định để minh hoạ phép tính**, không phải số đo; giá lấy từ [bảng giá của Anthropic](https://platform.claude.com/docs/en/about-claude/pricing): input 2 USD, output 10 USD, cache read 0,10 USD cho mỗi một triệu token. Phần ghi cache được bỏ qua cho gọn.

| Thành phần | Số token | Phép tính | Thành tiền |
|---|---|---|---|
| Input không qua cache | 7.000 | 7.000 × 2 / 1.000.000 | 0,014 USD |
| Output | 13.000 | 13.000 × 10 / 1.000.000 | 0,130 USD |
| Cache read | 160.000 | 160.000 × 0,10 / 1.000.000 | 0,016 USD |
| Tổng | 180.000 | | 0,160 USD |

Nếu không có cache, 167.000 token input sẽ tốn 167.000 × 2 / 1.000.000 = 0,334 USD, và cả lượt là 0,464 USD, gần gấp ba.

Hai điều đáng nhớ từ bảng này:

- **Cache read chiếm gần 89% số token nhưng chỉ 10% số tiền.** Code bằng AI có tỉ lệ cache hit rất cao, vì request sau luôn chứa nguyên văn request trước ở phần đầu.
- **Output chiếm khoảng 7% số token nhưng hơn 80% số tiền.** Output đắt gấp 5 lần input thường và gấp 100 lần cache read. Một agent viết tay từng file dài sẽ tốn hơn nhiều so với agent chạy một lệnh khởi tạo project.

Ba hệ quả thực hành:

- **Bỏ đi lâu rồi quay lại thì lượt đầu tiên đắt.** Cache có hạn sử dụng. Nếu các bạn nghỉ quá thời gian giữ cache rồi prompt tiếp trong hội thoại cũ, lượt đó phải trả giá đầy đủ cho toàn bộ context.
- **Hội thoại càng dài thì mỗi lượt càng nặng.** Dù được cache, toàn bộ lịch sử vẫn được gửi lại và vẫn bị tính tiền ở mỗi lượt. Đây là một lý do nữa để mở hội thoại mới khi sang task mới.
- **Khi tự viết system prompt, đừng chèn biến vào giữa.** Phần cố định đặt ở đầu, phần thay đổi theo từng request (thời gian, tên người dùng…) đặt ở cuối, để phần đầu giữ nguyên và tận dụng được cache.

---

## Các coding agent hiện hành và cách tính phí

Bức tranh công cụ đầy đủ và cách chọn theo túi tiền đã có ở [Bài 0](00-gioi-thieu-khoa-hoc.md). Ở đây các bạn chỉ cần nắm ba nhóm và cách mỗi nhóm thu tiền, vì cách thu tiền ảnh hưởng tới cách công cụ cư xử.

| Nhóm | Ví dụ | Cách trả tiền | Hợp với |
|---|---|---|---|
| AI editor | Devin Desktop, Antigravity, VS Code với GitHub Copilot | Subscription theo tháng, kèm một hạn mức dùng; vượt hạn mức thì trả thêm theo mức dùng | Người mới bắt đầu, thích xem diff và duyệt thay đổi trong giao diện |
| Extension dùng API key | Cline (VS Code, JetBrains) với key của nhà cung cấp model hoặc của OpenRouter | Trả theo token, đúng bảng giá của nhà cung cấp | Thử nhanh một model mới, hoặc dùng model chạy trên máy |
| CLI agent | Claude Code, Codex CLI, Antigravity CLI | Đi kèm subscription của hãng làm model (ChatGPT, Claude, Google), có hạn mức theo chu kỳ | Người đã quen terminal; công cụ do chính hãng làm model tối ưu cho model của họ |

Vài điểm cần biết khi đọc bảng giá của hai công cụ dùng trong bài:

- **Claude Code.** Có hai cách trả tiền. Đăng nhập bằng subscription của claude.ai (Pro, Max, Ultra) thì trả cố định theo tháng, hạn mức gồm hai cửa sổ năm giờ và theo tuần, dùng chung với ứng dụng chat Claude. Đăng nhập bằng tài khoản Claude Console thì trả theo token, trừ vào credit nạp trước. Gõ `/usage` trong phiên để xem các thanh hạn mức và lượng token của phiên hiện tại. Chi tiết: [claude.com/pricing](https://claude.com/pricing) và phần [Cài đặt và đăng nhập](07-claude-code-co-ban.md#cài-đặt-và-đăng-nhập) ở Bài 7.
- **Codex CLI.** Đăng nhập bằng tài khoản ChatGPT, bắt đầu từ gói Plus (20 USD mỗi tháng); gói Pro có các mức 100, 200 và 500 USD. Gói Free và Go chỉ dùng được Codex trong ứng dụng desktop, không có CLI. Hạn mức tính theo chu kỳ 5 tiếng và có thể kèm giới hạn theo tuần, tuỳ gói. Có thể đăng nhập bằng API key để trả theo token, nhưng đường này chủ yếu dành cho tự động hoá. Chi tiết: [Codex pricing](https://learn.chatgpt.com/docs/pricing).

> **Lưu ý:** Với công cụ có credit nạp trước hoặc cho dùng thêm ngoài gói, hãy đặt giới hạn chi thêm hằng tháng và cân nhắc kỹ trước khi bật. Ở Claude Code có hai đường phát sinh tiền ngoài gói: bật **usage credits** khi chạm hạn mức, và biến môi trường `ANTHROPIC_API_KEY` khiến Claude Code tính tiền theo token thay cho subscription; cách kiểm tra bằng `/status` nằm ở [Bài 7](07-claude-code-co-ban.md#bẫy-tính-tiền-với-biến-môi-trường-api-key). Một agent chạy vài chục lượt cho mỗi prompt có thể tiêu credit nhanh hơn các bạn nghĩ. Hết hạn mức thì nghỉ hoặc chuyển sang công cụ khác vẫn là cách an toàn nhất khi mới học.

Về nhóm dùng API key: thay vì nạp tiền riêng cho từng hãng, các bạn có thể dùng [OpenRouter](https://openrouter.ai), nạp tiền một chỗ và gọi được model của nhiều hãng. Cline cũng nối được với model chạy trên máy, nên các bạn có thể thử cho nó gọi LM Studio. Model nhỏ chạy cục bộ thường yếu ở khâu tool calling nên kết quả sẽ kém xa model lớn, nhưng đó là cách không tốn tiền để nhìn một agent chạy.

---

## Demo 1 - App chat gọi vào LM Studio bằng Claude Code

Mục tiêu: từ một thư mục rỗng, dùng agent sinh ra một web app chat gọi vào model đang chạy trong LM Studio. Đây là kiểu sinh mới từ thư mục rỗng, khác với làm việc trên một dự án có sẵn (học ở [Bài 3](03-context-engineering-cho-du-an.md)).

Stack của demo gồm React, TypeScript, Vite 8, Tailwind CSS v4 và pnpm.

![App chat mẫu với bộ chọn model ở góc trên, khung hội thoại và nút gửi](hinh/02-chat-cuc-bo.webp)

Ở màn hình mẫu, hai chỗ cần kiểm tra là bộ chọn model và khung trả lời. Danh sách phải lấy từ LM Studio, rồi tin nhắn phải đến đúng model vừa chọn. Khi tự chạy, mở URL mà Vite in trong terminal.

### Bước 1 - Bật LM Studio thành server

1. Mở LM Studio, vào tab **Developer**.
2. Gạt công tắc **Start server**. Server chạy ở `http://localhost:1234`.
3. Load một model nhỏ. Model càng lớn và context length càng dài thì càng tốn RAM.

Các bạn cũng có thể bật server từ terminal:

```bash
lms server start
lms server status
```

LM Studio có hai bộ API trên cùng một server. Demo này dùng bộ thứ nhất, vì gần như mọi thư viện và mọi model đều biết cách gọi nó:

| Bộ API | Đường dẫn | Dùng khi |
|---|---|---|
| OpenAI-compatible | `GET /v1/models`, `POST /v1/chat/completions`, `POST /v1/responses`, `POST /v1/embeddings` | Muốn dùng code và thư viện viết cho OpenAI, chỉ đổi base URL về `http://localhost:1234/v1` |
| REST API riêng của LM Studio | `POST /api/v1/chat`, `GET /api/v1/models`, và các endpoint tải, load, unload model | Cần quản lý model hoặc các tính năng riêng của LM Studio như chat có trạng thái |

Trước khi cho agent sinh app, hãy thử bằng `curl` để chắc server đã chạy. Lệnh đầu lấy danh sách model, lệnh sau gửi một câu chat; các bạn thay `your-model-identifier` bằng một giá trị `id` trong kết quả của lệnh đầu.

```bash
curl http://localhost:1234/v1/models

curl http://localhost:1234/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "your-model-identifier",
    "messages": [{"role": "user", "content": "Say this is a test!"}],
    "temperature": 0.7
  }'
```

Nếu lệnh trả về JSON có câu trả lời của model thì server ổn; lỗi về sau nằm ở phía app chứ không phải LM Studio.

### Bước 2 - Tạo thư mục, khởi tạo Git và mở Claude Code trong VS Code

Làm việc với agent thì **nên có Git ngay từ đầu**, để mọi thay đổi đều xem lại và hoàn tác được.

```bash
mkdir agent-demo
cd agent-demo
git init
```

Tạo file `.gitignore` với những thứ cơ bản. Bỏ qua `node_modules` còn giúp editor đỡ lag khi thư mục này phình to.

```gitignore
node_modules
dist
.env
.DS_Store
```

**Cài Claude Code.** Đây là bài đầu tiên dùng Claude Code, nên các bạn chỉ cần cài và đăng nhập ở mức tối thiểu; giải thích đầy đủ nằm ở [Bài 7](07-claude-code-co-ban.md#cài-đặt-và-đăng-nhập). Chọn một dòng lệnh đúng với hệ điều hành của mình:

```bash
# macOS, Linux, WSL
curl -fsSL https://claude.ai/install.sh | bash

# Windows PowerShell
irm https://claude.ai/install.ps1 | iex
```

Cài xong, mở một cửa sổ terminal **mới** và chạy `claude --version`. Lệnh in ra số phiên bản kèm chữ `(Claude Code)` là được.

**Mở thư mục bằng VS Code.** Mở thư mục `agent-demo` bằng VS Code (**File > Open Folder**). Vào khung Extensions, tìm và cài extension **Claude Code** (mã `anthropic.claude-code`). Các bạn vẫn gõ prompt trong terminal; extension giúp bản CLI nối được với VS Code để mở diff bằng trình xem diff của VS Code. Sau đó mở terminal tích hợp (**View > Terminal**); terminal này mở sẵn ở thư mục `agent-demo`. Chạy:

```bash
claude
```

Lần đầu chạy, các bạn làm theo các bước sau:

1. Chọn giao diện ở vài bước thiết lập đầu tiên rồi nhấn Enter.
2. Ở bước đăng nhập, chọn đăng nhập bằng tài khoản Claude (subscription). Trình duyệt mở ra, các bạn đăng nhập và bấm **Authorize**. Terminal báo `Login successful` là xong; lần sau không phải làm lại.
3. Claude Code hỏi các bạn có tin thư mục này không. Đây là thư mục các bạn vừa tạo nên đồng ý.

Mình khuyên mở thêm một terminal thứ hai trong VS Code (nút `+` ở khung terminal) để tự gõ lệnh `git`, `pnpm` của mình, còn terminal đầu dành riêng cho Claude Code.

Kiểm tra ba thứ trước khi gõ prompt:

- **Đăng nhập và kết nối.** Gõ `/status`: phương thức đăng nhập phải là subscription, và VS Code phải hiện là đã kết nối. Nếu máy có sẵn biến môi trường `ANTHROPIC_API_KEY`, Claude Code có thể tính tiền theo token thay cho gói; xem [Bài 7](07-claude-code-co-ban.md#bẫy-tính-tiền-với-biến-môi-trường-api-key) trước khi đi tiếp.
- **Model.** Gõ `/model` để chọn. Với tài khoản subscription, model mặc định là `opus`; chọn `sonnet` sẽ tốn ít hạn mức hơn và đủ sức cho demo này.
- **Permission mode**, tức cách agent xin phép trước khi sửa file và chạy lệnh. Thanh trạng thái dưới ô nhập cho biết mode đang bật, và `Shift+Tab` chuyển vòng qua các mode: Manual (hỏi trước khi sửa file hay chạy lệnh không thuộc nhóm chỉ đọc) → accept edits (tự sửa file, vẫn hỏi với phần lớn lệnh shell) → plan (chỉ đọc và lập plan), rồi tới auto nếu tài khoản có auto mode (một model phân loại xét từng hành động và chặn hành động rủi ro). Phiên mới có thể bắt đầu sẵn ở auto mode. Ở bài đầu tiên này, mình khuyên chuyển sang **Manual** để thấy rõ agent định làm gì ở từng bước. Khi Claude Code hỏi chạy một lệnh như `pnpm install`, chọn **Yes, and don't ask again for …** để lưu thành rule cho các lượt sau trong project này.

> **Lưu ý:** Auto mode giảm số lần hỏi nhưng không phải một ranh giới bảo mật: model phân loại có thể duyệt nhầm. Chế độ `bypassPermissions` (chạy mọi thứ không kiểm tra) thì đừng bật trên máy làm việc của mình, kể cả trong thư mục demo. Với project thật, các bạn vẫn phải đọc lệnh agent định chạy. Các mode và rule cho phép được giải thích kỹ ở [Bài 7](07-claude-code-co-ban.md#quyền-và-permission-mode).

### Bước 3 - Viết prompt khởi tạo

Với thư mục rỗng, các bạn cần một prompt đủ thông tin: mô tả app và nêu rõ stack muốn dùng. Cách nhanh nhất là copy cả đoạn dưới đây rồi dán vào ô nhập của Claude Code; nếu gõ tay, xuống dòng bằng `\` rồi Enter, hoặc `Ctrl+J`.

```text
Generate a chatbot web app that talks to a local LLM.

- LLM provider: LM Studio, OpenAI-compatible API at http://localhost:1234/v1.
- Load the model list from GET /v1/models and let the user pick a model.
- Stack: React, TypeScript, Vite 8, Tailwind CSS v4 (use the @tailwindcss/vite plugin).
- Use pnpm, not npm.
- Scaffold the project with the Vite CLI: pnpm create vite local-chat-app --template react-ts. Do not write the boilerplate by hand. If the CLI asks an interactive question, stop and tell me.
- The frontend calls LM Studio directly from the browser, no backend.
- Put the code in a folder named "local-chat-app".
- When you finish, run the build to check for errors and fix them.
```

Ghi chú về prompt này:

- **Nêu rõ phiên bản.** Kiến thức của model có ngày cắt, nên nó hay viết theo phiên bản thư viện mà nó thấy nhiều nhất lúc train. Ghi "Vite 8" và "Tailwind CSS v4" kèm tên plugin giúp nó đi đúng hướng ngay từ đầu.
- **Yêu cầu khởi tạo bằng CLI.** Lệnh mà agent nên chạy là `pnpm create vite local-chat-app --template react-ts`. Có agent tự làm vậy, có agent ngồi viết tay từng file boilerplate, vừa tốn output token vừa dễ lỗi build. Ghi thẳng vào prompt thì khỏi phụ thuộc vào thói quen của từng agent.
- **Yêu cầu tự kiểm tra.** Dòng cuối bù cho những agent có tính agentic thấp, sinh code xong là dừng.
- **Về backend,** có hai lựa chọn: frontend gọi thẳng LM Studio (nhanh), hoặc đi qua một backend ở giữa (cách làm của sản phẩm thật). Demo chọn gọi thẳng, và chính lựa chọn này gây ra lỗi CORS ở bước 5. Lỗi được giữ lại có chủ ý, vì cách xử lý nó là một bài học về việc giao tiếp với agent.

### Bước 4 - Quan sát agent làm việc

Trong lúc agent chạy, các bạn để ý mấy điều sau:

- **Agent khởi tạo project bằng lệnh hay viết tay?** Nếu nó vẫn viết tay dù prompt đã dặn, dừng lại và nhắc. Nếu vẫn không được, dán thẳng link [hướng dẫn khởi tạo của Vite](https://vite.dev/guide/) vào chat.
- **Diff trong VS Code.** Ở Manual mode, mỗi lần Claude Code muốn sửa file, VS Code mở thay đổi đó bằng trình xem diff của nó để các bạn đọc trước khi chọn Yes hoặc No. Nhấn `Ctrl+O` trong terminal để xem chi tiết từng bước agent đã làm (tool nào, đọc file nào).
- **Context.** Gõ `/context` để xem context đã đầy tới đâu và token chia theo nhóm nào.
- **Checkpoint.** Mỗi prompt các bạn gửi tạo ra một checkpoint. Gõ `/rewind` (hoặc nhấn `Esc` hai lần khi ô nhập trống) để quay code, hội thoại hoặc cả hai về một prompt trước. Checkpoint chỉ theo dõi file Claude sửa bằng tool sửa file của nó; file do lệnh shell tạo ra, như cả bộ khung mà `pnpm create vite` sinh, thì không được khôi phục. Vì vậy checkpoint bổ sung chứ không thay cho commit.
- **Muốn dừng hoặc nói thêm khi agent đang chạy?** Nhấn `Esc` để dừng ngay mà vẫn giữ phần đã làm, rồi nói lại hướng đi. Nếu chỉ muốn bổ sung, gõ tin nhắn rồi nhấn `Enter`: Claude Code xếp nó vào hàng đợi và chuyển cho agent ngay khi các tool call đang chạy xong, không cắt ngang lượt hiện tại.
- **Đừng tự tay sửa file khi agent đang chạy.** Thấy chỗ nào chưa ưng thì ghi lại, chờ nó chạy xong rồi sửa hoặc prompt tiếp. Sửa song song dễ làm agent ghi đè lên thay đổi của các bạn.

Khi agent báo xong, đọc lướt diff: gõ `/diff` trong Claude Code, hoặc mở khung **Source Control** của VS Code và bấm vào từng file để xem thay đổi cạnh bản cũ. Rồi commit ở terminal thứ hai:

```bash
git add .
git commit -m "feat: scaffold local chat app"
```

### Bước 5 - Chạy app và xử lý lỗi CORS

Yêu cầu agent chạy ứng dụng:

```text
Run the application.
```

Agent sẽ cài dependency, khởi động dev server và đưa ra địa chỉ để mở (mặc định của Vite là `http://localhost:5173`). Claude Code thường chạy dev server thành một tiến trình nền, nên agent vẫn đọc được log: với lỗi hiện ra ở terminal (lỗi build, thiếu import), nó tự thấy và tự sửa mà các bạn không cần dán gì. Gõ `/tasks` để xem các tiến trình nền đang chạy và dừng chúng. Nếu muốn tự cầm quyền điều khiển, các bạn dừng tiến trình của agent trong `/tasks` rồi tự chạy ở terminal thứ hai, nhớ `cd` vào đúng thư mục con:

```bash
cd local-chat-app
pnpm dev
```

Mở trang và gửi thử "Hello". Nhiều khả năng các bạn nhận được một lỗi kiểu "Failed to fetch", và console của trình duyệt có thông báo nhắc tới "CORS policy" hoặc "access control checks". Đây là lỗi **CORS** (Cross-Origin Resource Sharing).

**Origin** là bộ ba giao thức, tên máy và port. Trang của các bạn ở `http://localhost:5173`, còn LM Studio ở `http://localhost:1234`; khác port nên là hai origin khác nhau. Trình duyệt chỉ cho JavaScript đọc phản hồi từ origin khác khi server bên kia trả về header cho phép (`Access-Control-Allow-Origin`). Với request `POST` có `Content-Type: application/json`, trình duyệt còn gửi trước một request `OPTIONS` để hỏi xin phép (preflight). Server của LM Studio mặc định tắt CORS nên trình duyệt chặn. Lệnh `curl` ở bước 1 vẫn chạy được vì CORS là quy tắc của trình duyệt, không áp dụng cho chương trình gọi từ terminal hay từ một server khác.

```mermaid
flowchart LR
    B["Trình duyệt<br/>localhost:5173"] -. "Gọi thẳng: bị chặn<br/>khi LM Studio tắt CORS" .-> L["LM Studio<br/>localhost:1234"]
    B -- "Cùng origin" --> P["Proxy của Vite<br/>hoặc backend"]
    P -- "Server gọi server:<br/>không có CORS" --> L
```

Lỗi này chỉ hiện trong trình duyệt nên agent không tự thấy được. Các bạn có ba cách xử lý:

| Cách | Làm thế nào | Khi nào dùng |
|---|---|---|
| Bật CORS trong LM Studio | Tab **Developer**, mở **Server Settings**, gạt **Enable CORS**; hoặc chạy `lms server start --cors`. Không sửa code | Thử nghiệm nhanh trên máy mình |
| Proxy của dev server | Để agent cấu hình `server.proxy` trong Vite; frontend gọi vào một đường dẫn cùng origin | Lúc phát triển, không muốn đổi cài đặt LM Studio |
| Backend đứng giữa | Yêu cầu agent sinh một backend nhỏ, backend gọi LM Studio | Sản phẩm thật: giấu được token, kiểm soát được ai gọi model |

Với cách thứ hai, copy thông báo lỗi trong console và dán vào chat, kèm luôn hướng xử lý vì các bạn đã biết nguyên nhân:

```text
The browser console shows this error when I send a message:
<dán thông báo lỗi từ console>

This is a CORS issue. Fix it with a Vite dev server proxy:
the frontend should call /lmstudio/v1/..., proxied to http://localhost:1234.
```

Kết quả trong `vite.config.ts` sẽ có dạng như sau (minh hoạ, code agent sinh cho các bạn có thể khác về chi tiết):

```typescript
// vite.config.ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      "/lmstudio": {
        target: "http://localhost:1234",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/lmstudio/, ""),
      },
    },
  },
});
```

Sửa `vite.config.ts` xong thì khởi động lại dev server rồi thử lại.

> **Lưu ý:** Tài liệu của LM Studio cảnh báo việc bật CORS có thể mở server của các bạn ra trước rủi ro bảo mật: khi CORS bật, bất kỳ trang web nào đang mở trong trình duyệt của các bạn cũng gọi được model. Chỉ bật khi thử nghiệm cục bộ và tắt khi xong. Nếu các bạn còn bật **Serve on Local Network** (hoặc `--bind 0.0.0.0`), hãy bật **Require Authentication** trước. Và đừng nhúng API token vào code frontend: mọi thứ trong frontend đều đọc được từ trình duyệt, đó là lý do sản phẩm thật cần backend đứng giữa.

Bài học ở bước này quan trọng hơn bản thân lỗi CORS: **nếu các bạn biết nguyên nhân thì hãy nói thẳng cho agent.** Chỉ dán lỗi và viết "fix it" thì agent vẫn sửa được, nhưng nó phải tự chọn một trong ba cách trên và có thể chọn cách các bạn không muốn, hoặc chạy lòng vòng tốn thời gian và token.

### Bước 6 - Thử app và các tham số gọi model

Thử vài câu hỏi:

```text
Who are you?
Write a simple function in Rust.
Another function in TypeScript.
```

Kết quả giống khi chat trong LM Studio, chỉ khác là qua giao diện của các bạn. Mở đoạn code gọi LM Studio mà agent sinh ra, các bạn sẽ gặp lại những tham số quen thuộc từ Bài 1. Phần lõi thường có dạng như sau (minh hoạ rút gọn):

```typescript
const response = await fetch("/lmstudio/v1/chat/completions", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    model: selectedModel,
    messages: [{ role: "user", content: "Hello" }],
    temperature: 0.7,
    max_tokens: 1000,
    stream: false,
  }),
});
const data = await response.json();
console.log(data.choices[0].message.content);
```

Hãy đọc các giá trị agent tự đặt, vì nó chọn theo thói quen chứ không theo nhu cầu của các bạn:

| Tham số | Agent hay đặt | Gợi ý |
|---|---|---|
| `temperature` | Khoảng 0.7 | Khá cao, câu trả lời sẽ "bay bổng". Hạ xuống 0.2 đến 0.3 nếu muốn ổn định |
| `max_tokens` | Một con số nhỏ, hoặc bỏ trống | Tăng lên nếu câu trả lời bị cắt giữa chừng |
| `stream` | `false` | Bật `true` để chữ hiện dần như các app chat |
| `model` | Một tên do agent tự nghĩ ra | Phải là identifier có thật, lấy từ `GET /v1/models` |

Endpoint `/v1/chat/completions` của LM Studio nhận các tham số `model`, `messages`, `temperature`, `top_p`, `top_k`, `max_tokens`, `stream`, `stop`, `presence_penalty`, `frequency_penalty`, `logit_bias`, `repeat_penalty` và `seed` (xem [tài liệu Chat Completions của LM Studio](https://lmstudio.ai/docs/developer/openai-compat/chat-completions)).

### Bước 7 - Bật streaming

Khi `stream` đang tắt, app phải chờ model trả lời xong mới hiện cả đoạn. Mở một hội thoại mới bằng lệnh `/clear` trong Claude Code (hội thoại cũ vẫn được lưu, mở lại được bằng `/resume`), và nếu không nhớ tên tham số thì chỉ cần mô tả hành vi mong muốn:

```text
The assistant response should stream in real time, token by token.
```

Agent sẽ bật `stream: true` và sửa phần hiển thị. Khi stream, server trả về một chuỗi dòng theo định dạng server-sent events của OpenAI: mỗi dòng bắt đầu bằng `data:` và chứa một mẩu JSON, phần chữ mới nằm ở `choices[0].delta.content`, và dòng cuối cùng là `data: [DONE]`. Phần đọc stream thường có dạng:

```typescript
async function readReply(response: Response, append: (text: string) => void) {
  if (!response.ok || !response.body) {
    throw new Error(`LM Studio: HTTP ${response.status}`);
  }
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  try {
    while (true) {
      const { done, value } = await reader.read();
      buffer += done ? decoder.decode() : decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = done ? "" : (lines.pop() ?? "");
      for (const line of lines) {
        if (!line.startsWith("data:")) continue;
        const payload = line.slice(5).trim();
        if (payload === "[DONE]") {
          await reader.cancel();
          return;
        }
        if (!payload) continue;
        const event = JSON.parse(payload);
        if (event.error) throw new Error(event.error.message);
        const delta = event.choices?.[0]?.delta?.content;
        if (delta) append(delta);
      }
      if (done) return;
    }
  } finally {
    reader.releaseLock();
  }
}

await readReply(response, appendToLastMessage);
```

Các bạn không cần thuộc đoạn này, nhưng cần đọc hiểu được nó để biết agent đã làm gì. Dev server đang chạy nên trang tự hot reload; thử lại rồi commit.

### Bước 8 - Hiển thị Markdown và highlight code

Câu trả lời có code đang hiện dạng text thô với ba dấu backtick. Mở hội thoại mới và yêu cầu:

```text
Render the assistant messages as Markdown.
Code blocks must have syntax highlighting and a copy button.
Use a well-maintained React Markdown library, do not inject raw HTML.
```

Nếu code đã thành khối riêng nhưng chưa có màu, nguyên nhân thường là thiếu file CSS theme của thư viện highlight; mô tả đúng hiện tượng đó để agent kiểm tra. Dòng "do not inject raw HTML" có lý do: nội dung do model sinh ra là dữ liệu không tin cậy, và chèn thẳng nó vào trang dưới dạng HTML là mở đường cho lỗi XSS.

Nếu sau lượt sửa này app phát sinh một loạt lỗi mà agent sửa mãi không xong, đừng cố prompt tiếp trong hội thoại đó. Mở hội thoại mới và dùng một prompt duy nhất:

```text
Run the app and fix the errors.
```

Vì context trống nên agent phải tự khảo sát lại project, rồi tự chạy app, đọc lỗi và sửa. Cách này thường hiệu quả hơn vì agent không còn bị kéo theo hướng sai của hội thoại cũ.

### Bước 9 - Một prompt tệ để rút kinh nghiệm

```text
Make the UI more fancy and modern.
```

Đây là một **prompt tệ** vì quá thiếu thông tin: đẹp là đẹp thế nào, sửa ở đâu, giữ lại gì? Các bạn cứ chạy thử một lần để thấy: agent sẽ tự chọn một phong cách nào đó, có chỗ ổn, có chỗ lệch, và đụng tới cả những phần các bạn không định sửa. Xem xong thì hoàn tác bằng Git ở terminal thứ hai:

```bash
git restore .
git clean -fd
```

Khi làm thật, hãy mô tả đầy đủ điều các bạn muốn. Nếu chỉ muốn chỉnh một chi tiết, ví dụ bubble chat, thì nói đích danh chi tiết đó đang sai thế nào và cần sửa ra sao.

---

## Nhận diện cấu hình Tailwind lệch phiên bản

Nếu trang có nội dung nhưng mất toàn bộ màu và khoảng cách, thử thêm một phần tử có class `text-red-600`. Kiểm tra lần lượt ba điểm trong project:

| Nơi kiểm tra | Điều cần thấy |
|---|---|
| `package.json` | Có cả `tailwindcss` và `@tailwindcss/vite` tương thích với phiên bản yêu cầu. |
| `vite.config.ts` | Mảng `plugins` có cả plugin React và `tailwindcss()`. Giữ cấu hình proxy đang chuyển request đến LM Studio. |
| CSS mà `src/main.tsx` import | Có dòng `@import "tailwindcss";`. Sửa nhầm một file CSS chưa được import thì giao diện vẫn như cũ. |

Cài đặt đúng cho v4 với Vite, theo [tài liệu của Tailwind](https://tailwindcss.com/docs/installation/using-vite), chỉ gồm ba bước:

```bash
pnpm add tailwindcss @tailwindcss/vite
```

```typescript
// vite.config.ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
});
```

```css
/* src/index.css */
@import "tailwindcss";
```

Khi gặp lỗi này, đừng để agent tự mò. Mở hội thoại mới, đưa tài liệu và nói rõ điều không được làm:

```text
Tailwind styles are not applied. The project must use Tailwind CSS v4.
Follow this guide exactly: https://tailwindcss.com/docs/installation/using-vite
Keep the current dependency versions and the LM Studio proxy. Run the build,
then verify that a visible text-red-600 element renders in red.
```

Bài học rộng hơn Tailwind: với thư viện vừa ra bản lớn, kiến thức của model thường lệch về bản trước đó. Ghi rõ phiên bản trong prompt và đưa link tài liệu là hai cách rẻ nhất để tránh. Cách bài bản hơn là cho agent tự tra tài liệu mới qua MCP, học ở [Bài 4](04-mcp-noi-agent-voi-cong-cu.md).

---

## Demo 2 - Landing page từ prompt khởi tạo bằng Codex CLI

Prompt gõ tay như ở demo 1 đủ cho một app nhỏ. Với một trang nhiều section, nhiều nội dung, prompt gõ tay thường thiếu thông tin. Nếu các bạn không muốn tự viết một prompt dài, hãy dùng một AI khác làm điểm đầu vào: nhờ nó viết prompt khởi tạo chi tiết, rồi giao prompt đó cho coding agent. Kỹ thuật gán vai trò và nhờ AI viết prompt đã học ở [Bài 1](01-llm-va-prompting-co-ban.md); ở đây các bạn áp dụng nó vào một việc cụ thể.

```mermaid
flowchart LR
    I["Ý tưởng ngắn:<br/>landing page cho spa"] --> P["AI chat<br/>(vai trò: senior prompt engineer)"]
    P --> D["Prompt chi tiết"]
    D --> R["Đọc và chỉnh:<br/>đổi stack, bổ sung yêu cầu"]
    R --> F["Lưu thành prompt.md<br/>trong project"]
    F --> A["Coding agent:<br/>implement prompt.md"]
    A --> T["Chạy thử, báo lỗi, sửa"]
```

### Bước 1 - Nhờ AI viết prompt

Mở Perplexity (hoặc AI chat các bạn đang dùng) và viết prompt gồm đủ vai trò, bối cảnh và nhiệm vụ:

```text
You are a senior prompt engineer.

Context: I am building a landing page for a spa.

Task: write a detailed prompt for an AI coding agent to generate the full website
as a single-page web app.
- Suggest the sections, the copy for each section, and what images are needed.
- UI: modern, calm, lots of whitespace.
- Stack: React, TypeScript, Vite 8, Tailwind CSS v4 (@tailwindcss/vite plugin), pnpm.
- The prompt must be clear and unambiguous so the agent can follow it step by step.
```

Ghi rõ "single-page" để agent không sinh quá nhiều trang và file. Mình không có thói quen sưu tầm prompt mẫu mà thích tự viết, vì đó cũng là cách luyện kỹ năng prompt.

### Bước 2 - Đọc và chỉnh prompt nhận được

Prompt trả về thường khá đầy đủ: có phần yêu cầu kỹ thuật, danh sách section, gợi ý component. **Hãy đọc nó**, vì đây là bản mô tả trang các bạn sắp nhận được. Chỗ nào chưa đúng ý thì prompt tiếp để AI sửa, ví dụ:

```text
Change the following:
- Remove the blog section, add a pricing section with three membership tiers.
- Use placeholder images from local files in /public/images, do not hotlink remote image URLs.
- Split each section into its own component file.
```

Hai dòng cuối chặn trước hai lỗi hay gặp: model hay chèn đường link ảnh mà nó "nhớ" từ lúc train, link đó có thể không tồn tại hoặc trỏ tới ảnh không liên quan; và khi không được dặn, agent hay dồn cả trang vào một file lớn.

### Bước 3 - Lưu prompt thành file trong project

Tạo thư mục mới, khởi tạo Git, rồi lưu câu trả lời vào `prompt.md`. Xoá mấy câu dẫn thừa ở đầu và cuối, chỉ giữ phần prompt.

```bash
mkdir spa-landing
cd spa-landing
git init
```

Lưu thành file có nhiều cái lợi: dễ sửa, dễ bổ sung, nằm trong Git, và dùng lại được cho nhiều agent khác nhau. Các bạn sẽ cần điều cuối này ở mục so sánh hai agent phía dưới.

### Bước 4 - Cài Codex CLI và đăng nhập

Chọn một trong các cách cài theo [README của Codex](https://github.com/openai/codex):

```bash
# npm
npm install -g @openai/codex

# Homebrew
brew install --cask codex

# Trình cài độc lập cho macOS và Linux
curl -fsSL https://chatgpt.com/codex/install.sh | sh
```

Trên Windows, chạy trong PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
```

Sau đó vào thư mục project và gõ `codex`. Lần đầu chạy, chọn **Sign in with ChatGPT** và xác nhận trên trình duyệt.

```bash
cd spa-landing
codex
```

Vài lệnh cần biết ngay trong phiên Codex:

| Lệnh | Tác dụng |
|---|---|
| `/model` | Chọn model và mức reasoning effort |
| `/permissions` | Đặt những việc Codex được làm mà không cần hỏi |
| `/status` | Xem cấu hình phiên và lượng token đã dùng |
| `/diff` | Xem Git diff, gồm cả file Git chưa theo dõi |
| `/new` | Bắt đầu hội thoại mới trong cùng phiên CLI |
| `/compact` | Tóm tắt hội thoại đang có để giải phóng token |
| `@` | Tìm một file trong workspace và chèn đường dẫn của nó vào prompt |

Về quyền: Codex chạy lệnh trong một sandbox, và các bạn chọn mức bằng `/permissions`. Với thư mục demo, mức cho phép sửa file và chạy lệnh trong phạm vi workspace là đủ. Khi khởi động, các bạn cũng có thể chỉ định bằng cờ, ví dụ `codex --sandbox workspace-write --ask-for-approval on-request`.

> **Lưu ý:** Cờ `--dangerously-bypass-approvals-and-sandbox` (viết tắt `--yolo`) cho Codex chạy mọi lệnh không cần duyệt và không có sandbox. Tài liệu của Codex chỉ khuyên dùng nó bên trong một môi trường đã được cô lập sẵn như máy ảo. Đừng dùng trên máy làm việc của các bạn.

### Bước 5 - Giao việc

Giống Claude Code, Codex dùng `@` để nhắc file: gõ `@` để tìm file rồi chèn vào prompt:

```text
Implement @prompt.md. When you finish, run the build and fix any errors.
```

Trong lúc Codex chạy, hãy quan sát cách nó làm việc và so với Claude Code ở demo 1:

- Nó khởi tạo project bằng lệnh hay viết tay?
- Nó sửa file bằng cách nào? Có agent đọc lại cả file rồi xuất lại nội dung mới; có agent dùng một bản vá nhỏ hoặc một lệnh shell để thay đúng chỗ cần sửa, đỡ tốn cả token đọc lẫn token output.
- Nó có tự chạy build sau khi sinh code không, hay các bạn phải nhắc?
- Bản tổng kết cuối có nói rõ đã làm gì và còn thiếu gì không?

Khi xong, gõ `/status` để xem lượng token của phiên và `/diff` để xem thay đổi. Chạy app, mở trình duyệt và kiểm tra từng section.

### Các lỗi hay gặp ở demo này

| Hiện tượng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `pnpm install` thất bại vì không tìm thấy version của một package | Model ghi một số version không tồn tại | Dán lỗi cho agent, yêu cầu dùng bản mới nhất có thật |
| Import bằng alias path (`@/components/...`) không resolve được | Agent sinh code dùng alias nhưng không cấu hình alias | Dán lỗi cho agent sửa cấu hình Vite và TypeScript |
| Thiếu import, thiếu plugin | Sinh code xong không tự kiểm tra | Yêu cầu "Run the app and fix the errors" |
| Trang không có style, layout vỡ | Cấu hình Tailwind lệch phiên bản | Xem mục [Nhận diện cấu hình Tailwind lệch phiên bản](#nhận-diện-cấu-hình-tailwind-lệch-phiên-bản) |
| Ảnh không hiện hoặc không liên quan nội dung | Model dùng link ảnh nó "nhớ", link không còn hoặc sai | Dùng ảnh cục bộ như đã dặn ở bước 2, hoặc tự thay ảnh |
| Agent sửa qua sửa lại giữa hai cách mà không xong | Thiếu thông tin đúng nên nó lặp vòng | Dừng lại, mở hội thoại mới, đưa tài liệu và nói rõ hướng sửa |

Dòng cuối là đặc tính cần nhớ: agent không tự biết mình đang đi vòng tròn. Khi thấy nó sửa lần thứ ba cho cùng một lỗi, việc của các bạn là dừng nó lại và cấp thông tin, chứ không phải bấm cho nó chạy tiếp.

---

## Cùng một model nhưng mỗi agent cho kết quả khác nhau

Các bạn sẽ gặp tình huống này: cùng một model, ví dụ cùng một bản Claude Sonnet, chạy trong Claude Code và chạy trong Cline với API key cho hai kết quả khác nhau từ cùng một prompt. Lý do là mỗi agent là một ứng dụng đứng giữa các bạn và LLM, thường được gọi là **harness**. Hãng làm ra nó đã xây sẵn nhiều thứ mà các bạn không nhìn thấy:

- **System prompt:** chỉ dẫn model nên làm việc thế nào, khi nào nên chạy thử, khi nào nên hỏi lại, trả lời dài hay ngắn.
- **Bộ tool:** agent có những công cụ gì, mỗi tool được mô tả ra sao, sửa file bằng cách ghi đè hay bằng bản vá.
- **Cách quản lý context:** đọc cả file hay từng đoạn, tìm code bằng cách nào, khi nào tóm tắt hội thoại cũ.
- **Cấu hình gọi model:** mức reasoning effort, giới hạn output, độ dài context được phép dùng.

Hai mục tiêu chi phối các lựa chọn này: phát huy sức mạnh của model, và giữ chi phí hãng phải trả cho nhà cung cấp model ở mức chịu được. Một công cụ bán subscription giá cố định có lý do để tiết kiệm token; một công cụ để các bạn trả theo token thì không.

Ngay giữa hai công cụ dùng trong bài đã có những khác biệt đọc được từ tài liệu chính thức:

| | Claude Code | Codex CLI |
|---|---|---|
| Giao diện | Terminal; khi cài extension, diff mở trong trình xem diff của VS Code | Terminal |
| Model | Các model Claude của Anthropic (`opus`, `sonnet`, `haiku`, `fable`) | Các model GPT của OpenAI |
| File chỉ dẫn của project | `CLAUDE.md` (đọc `AGENTS.md` khi project không có `CLAUDE.md`) | `AGENTS.md` |
| Tool nổi bật | Đọc và sửa file, chạy shell, tải trang web, plan mode (`Shift+Tab` hoặc `/plan`) | Chạy shell trong sandbox, sửa file, review thay đổi (`/review`), plan (`/plan`) |
| Kiểm soát lệnh | Permission mode (Manual, accept edits, plan, auto) kết hợp rule allow, ask, deny | Sandbox (`read-only`, `workspace-write`, `danger-full-access`) kết hợp chính sách duyệt |
| Hoàn tác | Checkpoint theo từng prompt, quay lại bằng `/rewind`; không khôi phục file do lệnh shell đổi | Dựa vào Git; tài liệu khuyên commit trước và sau mỗi task |
| Xem context và lượng dùng | `/context` chia token theo nhóm, `/usage` cho lượng dùng, `/compact` để tóm tắt | `/status`, và `/compact` để tóm tắt |

Vài hệ quả rút ra:

- **Đừng đánh giá một model qua một công cụ duy nhất.** Thấy model X làm dở trong công cụ A chưa đủ để kết luận model X dở. Muốn biết sức thật của một model, hãy thử nó trên công cụ do chính hãng làm model phát hành (GPT trên Codex, Claude trên Claude Code), nơi harness được tối ưu cho đúng model đó.
- **Đừng vội đổ lỗi cho công cụ.** Trang landing page vỡ layout dễ làm các bạn nghĩ công cụ kém, trong khi nguyên nhân thật là cấu hình Tailwind lệch phiên bản, và công cụ nào cũng dính. Tìm nguyên nhân trước, kết luận sau.
- **Tự so sánh, có phương pháp.** Bảng xếp hạng trên mạng đổi theo từng tháng và không chạy trên việc của các bạn. Cách so sánh đáng tin là: cùng một file `prompt.md`, mỗi agent chạy trong một thư mục riêng, rồi chấm theo các tiêu chí cụ thể như bảng dưới. Mỗi lần chạy cho kết quả khác nhau, nên hãy coi một lần chạy là ấn tượng ban đầu chứ không phải kết quả đo lường.

| Tiêu chí | Câu hỏi để chấm |
|---|---|
| Khởi tạo | Dùng lệnh CLI hay viết tay boilerplate? |
| Tính agentic | Có tự chạy build, tự đọc lỗi và sửa không? |
| Bám yêu cầu | Đủ các section trong prompt không? Nội dung có đúng chủ đề không? |
| Độ kỹ | Có hover, transition, responsive không? Hay chỉ đúng bề nổi? |
| Cấu trúc code | Có chia component như đã dặn không? |
| Chi phí | Dùng bao nhiêu token, mất bao lâu? |

---

## Thói quen cơ bản khi làm việc với agent

Phần context engineering bài bản nằm ở Bài 3. Dưới đây là năm thói quen cần có ngay từ hôm nay.

### Luôn có Git

`git init` trước khi gõ prompt đầu tiên, và commit sau mỗi bước chạy được. Git cho các bạn ba thứ: xem chính xác agent đã sửa gì (`git diff`), quay lại khi agent làm hỏng (`git restore .`), và tự tin thử các prompt mạo hiểm. Checkpoint của công cụ tiện cho việc lùi một hai bước, nhưng chỉ Git mới đi theo project sang công cụ khác.

### Mở hội thoại mới cho task mới

Dù context còn rộng, các bạn **vẫn nên mở hội thoại mới** khi chuyển sang task khác, kể cả khi task mới là sửa tiếp chính phần vừa làm. Có ba lý do:

- Context cũ kéo agent theo hướng cũ. Nếu agent đang làm sai mà các bạn cứ prompt tiếp trong cùng hội thoại, nhiều khả năng nó sai tiếp theo hướng đó.
- Context càng đầy thì model càng dễ nhầm và bỏ sót. Theo kinh nghiệm của mình, nên giữ context đang dùng ở khoảng 60% cửa sổ trở xuống. Con số 60% là kinh nghiệm cá nhân, không phải ngưỡng chính thức của hãng nào; hiện tượng thì có thật và thường được gọi là context rot.
- Mỗi lượt đều gửi lại toàn bộ lịch sử, nên hội thoại dài thì lượt nào cũng tốn hơn.

Với hội thoại mới, các bạn không cần đính kèm gì thêm cho các task nhỏ: agent sẽ tự khảo sát lại project.

| Công cụ | Hội thoại mới | Tóm tắt hội thoại đang có |
|---|---|---|
| Claude Code | `/clear` | `/compact`; Claude Code cũng tự compact khi context gần đầy |
| Codex CLI | `/new`, hoặc `/clear` để xoá luôn màn hình | `/compact` |

Khác biệt giữa hai cột: mở mới thì agent quên hết và phải khảo sát lại; tóm tắt thì giữ lại ý chính, hợp khi task còn dang dở nhưng context đã đầy.

### Đưa tài liệu cho agent

Khi agent không biết hoặc biết sai về một thư viện, đưa tài liệu cho nó: dán link trang document và yêu cầu làm theo đúng link đó, hoặc lưu tài liệu thành file trong project rồi đính kèm bằng `@`.

```text
Follow this guide to set up Tailwind CSS v4: https://tailwindcss.com/docs/installation/using-vite
```

> **Lưu ý:** Không phải lúc nào agent cũng thật sự mở link. Nếu sau khi dán link mà kết quả vẫn sai y như cũ, nhiều khả năng nó chưa đọc. Hãy nhìn danh sách tool call xem có lượt tải trang hay không; nếu không, copy nội dung trang dán thẳng vào chat hoặc lưu thành file.

### Biết nguyên nhân thì nói luôn

Agent giỏi sửa lỗi khi có đủ thông tin và rất tốn kém khi phải đoán. Mỗi lần báo lỗi, đưa cho nó ba thứ: nguyên văn thông báo lỗi, bước để tái hiện, và nguyên nhân hoặc hướng sửa nếu các bạn đã biết. Riêng lỗi trong trình duyệt (console, giao diện vỡ, request thất bại ở tab Network) thì agent không tự thấy, các bạn phải copy hoặc chụp ảnh đưa cho nó.

### Mô tả hành vi, không cần thuộc tên tham số

Các bạn không cần biết tham số tên là `stream` để bật streaming; chỉ cần mô tả "câu trả lời phải hiện dần theo thời gian thực". Ngược lại, khi đã biết chính xác thứ cần sửa thì nói đích danh file, hàm, tham số: agent đỡ phải tìm, và các bạn đỡ tốn token.

---

## Lỗi thường gặp và mẹo

- **Lỗi CORS khi frontend gọi thẳng LM Studio.** Trình duyệt chặn request sang origin khác. Bật **Enable CORS** trong Server Settings của LM Studio khi thử nhanh, hoặc để agent cấu hình proxy của Vite. Sản phẩm thật thì dùng backend đứng giữa.
- **Agent không thấy lỗi trong trình duyệt.** Lỗi hiện ở console hay trên trang thì các bạn phải copy đưa cho nó. Trang báo lỗi của Vite thường kèm sẵn tên file và dòng lỗi, cứ dán nguyên văn.
- **Trang không có style.** Kiểm tra cấu hình Tailwind theo bảng ở mục [Nhận diện cấu hình Tailwind lệch phiên bản](#nhận-diện-cấu-hình-tailwind-lệch-phiên-bản) trước khi nghi ngờ thứ khác.
- **Trùng port dev server.** Nhiều project cùng chạy sẽ tranh port 5173, hoặc một dev server từ lượt trước vẫn chạy ngầm. Khi port bị chiếm, Vite tự nhảy sang port kế tiếp như 5174, nên hãy nhìn đúng địa chỉ mà terminal in ra; mở nhầm port là xem nhầm app của project khác. Nếu dev server cũ do Claude Code chạy nền, gõ `/tasks` để dừng nó. Ngoài ra, dọn bằng lệnh dưới đây, hoặc nhờ agent: "Stop the process on port 5173, then run dev".

  ```bash
  # macOS, Linux: in ra PID đang giữ port 5173 rồi dừng tiến trình đó
  lsof -ti:5173 | xargs kill
  ```

  ```powershell
  # Windows: tìm PID ở cột cuối rồi dừng
  netstat -ano | findstr :5173
  taskkill /PID <PID> /F
  ```

- **Agent sinh từng file thay vì dùng lệnh khởi tạo.** Ghi rõ trong prompt là khởi tạo project bằng CLI, hoặc dán tài liệu khởi tạo vào.
- **Agent tự tạo README, file example, file tổng kết không ai cần.** Dặn trong prompt "do not create README or example files". Muốn áp dụng cho mọi hội thoại thì đưa câu đó vào rule của công cụ, học ở [Bài 5](05-kien-truc-code-va-rules.md).
- **Agent ghi tên model không có thật vào code gọi LM Studio.** Yêu cầu nó lấy danh sách từ `GET /v1/models`, như prompt ở demo 1.
- **Đừng sửa file khi agent đang chạy.** Chờ nó xong lượt rồi mới can thiệp.
- **Chỉ nới quyền chạy lệnh trong thư mục demo.** Với project thật, để agent hỏi trước khi chạy những lệnh nằm ngoài danh sách các bạn đã cho phép.
- **Chọn model không thinking cho chat cục bộ** nếu máy yếu; model có thinking phản hồi chậm hơn nhiều.
- **Đặt giới hạn chi tiêu** ở những công cụ có credit nạp trước, và xem trang usage sau mỗi phiên dài trong tuần đầu để biết thói quen của mình tốn bao nhiêu.
- **Tận dụng thời gian chờ.** Agent chạy một task lớn có thể mất nhiều phút. Trong lúc đó các bạn dùng một công cụ nghiên cứu để đọc tài liệu hoặc khảo sát giải pháp cho việc kế tiếp (xem Bài 1), thay vì ngồi nhìn terminal.

---

## Câu hỏi thường gặp

**Vì sao cùng một model mà kết quả ở các công cụ lại khác nhau?**
Vì mỗi công cụ có system prompt, bộ tool, cách quản lý context và cấu hình gọi model riêng, được hãng tối ưu cho cả chất lượng lẫn chi phí của hãng. Những thứ này người dùng không nhìn thấy nhưng có mặt trong mọi request.

**Vì sao app sinh ra bị lỗi CORS dù đổi công cụ hay đổi model?**
Vì lỗi đến từ yêu cầu trong prompt (frontend gọi thẳng LM Studio), không phải từ model hay công cụ. LM Studio không từ chối kết nối từ phía client: bên chặn là trình duyệt, vì server của LM Studio mặc định không gửi header cho phép. Bật Enable CORS, dùng proxy hoặc dùng backend là xử lý được.

**Một prompt của mình tốn bao nhiêu request?**
Không cố định. Mỗi tool call là một lượt gọi model, nên một prompt sửa một dòng có thể chỉ vài lượt, còn một prompt sinh cả project có thể vài chục lượt. Lệnh `/usage` trong Claude Code (khối **Session**) hoặc `/status` trong Codex CLI cho các bạn con số thật.

**Dùng AI editor hay CLI agent thì tốt hơn?**
Tuỳ thói quen. AI editor dễ bắt đầu vì diff và nút duyệt nằm ngay trước mắt. CLI agent gọn, chạy được ở mọi nơi có terminal, và thường là nơi hãng làm model đưa tính năng mới vào trước. Khoá này chọn cách kết hợp cả hai: chạy Claude Code trong terminal tích hợp của VS Code, còn VS Code lo phần đọc file và xem diff. Claude Code được học kỹ ở [Bài 7](07-claude-code-co-ban.md).

**Muốn agent đọc hiểu một tài liệu thì làm thế nào?**
Đưa tài liệu vào: đính kèm file bằng `@`, hoặc dán link trang document, rồi yêu cầu làm theo đúng tài liệu đó. Nếu nghi agent chưa đọc link, dán thẳng nội dung.

**Có nên để agent tự commit không?**
Khi mới học, các bạn nên tự commit: bước đọc diff trước khi commit chính là lúc các bạn hiểu agent đã làm gì. Khi đã quen và có quy ước commit rõ ràng, giao việc này cho agent là bình thường.

**Có cần sưu tầm các prompt mẫu không?**
Không cần. Tự viết prompt là cách luyện tập tốt nhất. Khi cần prompt dài và chi tiết thì nhờ một AI khác viết giúp, rồi đọc và chỉnh lại như ở demo 2.

**Agent sinh code chạy được rồi, có cần đọc code không?**
Có. Agent chọn `temperature`, `max_tokens`, cách xử lý lỗi, cấu trúc file theo thói quen của nó. Chạy được không có nghĩa là đúng ý các bạn, và những chỗ như chèn HTML thô hay nhúng token vào frontend chỉ lộ ra khi có người đọc.

---

## Bài tập thực hành

Các bài tập dùng được với bất kỳ agent nào các bạn đang có. Làm trong một thư mục mới và `git init` trước khi bắt đầu.

### Bài 1 - Dựng app chat và xử lý CORS bằng hai cách

1. Bật server LM Studio, load một model nhỏ, chạy hai lệnh `curl` ở bước 1 của demo 1 để chắc server trả lời.
2. Dùng prompt ở bước 3 để agent sinh app chat. Quan sát xem agent chạy lệnh khởi tạo Vite hay viết tay từng file.
3. Chạy app, gửi một tin nhắn, mở console của trình duyệt và chép lại nguyên văn thông báo lỗi CORS.
4. Sửa theo cách thứ nhất: yêu cầu agent cấu hình proxy của Vite. Commit.
5. Sửa theo cách thứ hai: hoàn tác thay đổi ở bước 4 bằng Git, bật **Enable CORS** trong LM Studio rồi thử lại. Xong thì tắt CORS.

Hoàn thành khi: app trả lời được ở cả hai cách, và các bạn giải thích được bằng lời của mình vì sao `curl` không bị lỗi còn trình duyệt thì có.

### Bài 2 - Cải tiến app, mỗi task một hội thoại

Lần lượt làm ba việc, mỗi việc trong một hội thoại mới và commit sau mỗi việc: bật streaming, hiển thị Markdown kèm syntax highlight, hạ `temperature` xuống 0.2 và tăng `max_tokens`. Với mỗi việc, viết prompt mô tả hành vi mong muốn, rồi đọc diff xem agent đã sửa những gì.

Hoàn thành khi: lịch sử Git có ít nhất ba commit tương ứng, và các bạn chỉ ra được dòng code bật stream cùng đoạn code đọc `delta.content`.

### Bài 3 - Tự tính chi phí một request

Sau một lượt vừa chạy, gõ `/usage` trong Claude Code và đọc khối **Session** (dòng theo từng model ghi số token input, output, cache read và cache write), hoặc gõ `/status` trong Codex CLI. Ghi lại số token input, output và cache read. Tra bảng giá API của đúng model đó trên trang chính thức rồi tính lại chi phí theo cách làm ở mục [Tự tính chi phí một request](#tự-tính-chi-phí-một-request).

Hoàn thành khi: các bạn trả lời được hai câu hỏi bằng con số của chính mình: cache read chiếm bao nhiêu phần trăm số token, và chiếm bao nhiêu phần trăm số tiền?

### Bài 4 - Prompt hai bước và so sánh hai agent

1. Chọn một chủ đề landing page khác spa (quán cà phê, phòng gym, lớp học…). Nhờ một AI chat đóng vai senior prompt engineer viết prompt chi tiết, yêu cầu rõ single-page và stack các bạn muốn.
2. Đọc lại, chỉnh những chỗ chưa đúng ý, lưu thành `prompt.md`.
3. Chạy cùng file đó trên hai tổ hợp khác nhau (hai công cụ, hoặc cùng công cụ với hai model), mỗi lượt trong một thư mục riêng.
4. Lập bảng so sánh theo các tiêu chí ở mục [Cùng một model nhưng mỗi agent cho kết quả khác nhau](#cùng-một-model-nhưng-mỗi-agent-cho-kết-quả-khác-nhau).

Hoàn thành khi: có bảng so sánh với ít nhất năm tiêu chí, kèm một nhận xét về tính agentic của từng tổ hợp và một nguyên nhân cụ thể cho mỗi lỗi các bạn gặp.

### Bài 5 - Chẩn đoán cấu hình Tailwind

Trong một project vừa sinh ở bài 4, hãy kiểm tra: `package.json` đang cài Tailwind bản mấy, project có `tailwind.config.js` hay `postcss.config.js` không, và file CSS chính đang dùng `@import "tailwindcss";` hay ba dòng `@tailwind`. Nếu cấu hình lệch, mở hội thoại mới, đưa link trang cài đặt Tailwind với Vite và yêu cầu agent làm theo đúng tài liệu, không hạ phiên bản.

Hoàn thành khi: các bạn nói được project đang cấu hình theo kiểu nào, `package.json` vẫn ghi Tailwind v4 và trang hiển thị đúng style.

---

## Tóm tắt

- **Coding agent** tự tạo file, chạy lệnh, đọc lỗi và sửa. Các bạn chuyển sang vai trò giao việc, duyệt và định hướng. **Tính agentic** là mức độ agent tự làm tới khi xong việc, gồm cả tự chạy kiểm tra.
- **Vòng lặp agent:** một prompt thành nhiều request; mỗi request gửi lại toàn bộ system prompt, định nghĩa tool và lịch sử, rồi thêm phần mới ở cuối.
- **Prompt caching** hoạt động theo tiền tố và làm phần lặp lại rẻ đi nhiều lần. Trong ví dụ tính tay, cache read chiếm gần 89% số token nhưng chỉ 10% số tiền, còn output chiếm phần lớn chi phí. Cache có hạn sử dụng; khi tự viết system prompt, để phần thay đổi ở cuối.
- **Ba nhóm công cụ:** AI editor (subscription kèm hạn mức), extension dùng API key (trả theo token), CLI agent (đi kèm subscription của hãng làm model). Luôn xem trang giá chính thức và đặt giới hạn chi tiêu.
- **Demo 1:** chạy Claude Code trong terminal tích hợp của VS Code, bật server LM Studio (`localhost:1234`, API OpenAI-compatible dưới `/v1`), viết prompt nêu rõ stack và phiên bản, để agent khởi tạo bằng Vite CLI, rồi xử lý CORS (bật Enable CORS, proxy của Vite, hoặc backend), bật stream, thêm Markdown và highlight.
- **Tailwind lệch phiên bản** là nguyên nhân số một của trang không có style: project v4 đúng chỉ cần plugin `@tailwindcss/vite` và một dòng `@import "tailwindcss";`.
- **Demo 2:** nhờ một AI đóng vai senior prompt engineer viết prompt chi tiết, đọc và chỉnh, lưu thành `prompt.md`, rồi giao cho Codex CLI bằng `Implement @prompt.md`.
- **Cùng model, khác agent thì khác kết quả,** vì system prompt, bộ tool, cách quản lý context và cấu hình gọi model của từng harness. Muốn đánh giá một model, thử trên công cụ của chính hãng làm ra nó; muốn so sánh hai agent, dùng cùng một file prompt và chấm theo tiêu chí cụ thể.
- **Thói quen nền tảng:** luôn có Git, mở hội thoại mới cho task mới, đưa tài liệu khi agent không biết thư viện, nói thẳng nguyên nhân lỗi khi đã biết, và mô tả hành vi mong muốn thay vì cố nhớ tên tham số.
- **Prompt mơ hồ cho kết quả mơ hồ.** "Make the UI more fancy and modern" là ví dụ prompt tệ.
- Bài sau đi vào **context engineering** cho dự án thật: master context, thư mục `ai-doc` và quy trình từ nghiên cứu tới chia task.

---

[← Bài trước](01-llm-va-prompting-co-ban.md) · [Mục lục](README.md) · [Bài tiếp →](03-context-engineering-cho-du-an.md)
