# Bài 3: Context cơ bản cho dự án — master context, thư mục ai-doc và chia task

[← Bài trước](02-ai-agent-cho-lap-trinh.md) · [Mục lục](README.md) · [Bài tiếp →](04-mcp-va-demo.md)

Ở bài trước, các bạn đã thấy AI coding agent làm việc như thế nào. Bài này bắt đầu chủ đề quan trọng nhất khi dùng agent cho dự án thật: **context**. Câu hỏi đặt ra là: với một source code đã có sẵn, làm sao để khi các bạn prompt, AI hiểu đúng dự án và viết được một module khác, một chức năng khác, kể cả những phần khó hơn, mà vẫn giữ đúng kiến trúc và quy ước của dự án. Câu trả lời ở mức cơ bản nhất gồm hai việc: không cho agent đọc quá nhiều file không cần thiết, và tạo một nơi để agent hiểu dự án nhanh hơn. Nửa sau của bài áp dụng cùng tư duy đó cho một dự án mới hoàn toàn: nghiên cứu giải pháp, lập plan, rồi chia plan thành các task nhỏ.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Dự án mẫu dùng trong bài](#dự-án-mẫu-dùng-trong-bài)
- [Chặn những file agent không cần đọc](#chặn-những-file-agent-không-cần-đọc)
- [Thử prompt khi chưa có context](#thử-prompt-khi-chưa-có-context)
- [Context window hoạt động thế nào](#context-window-hoạt-động-thế-nào)
- [Context engineering là gì](#context-engineering-là-gì)
- [Demo 1: Tạo master context cho dự án có sẵn](#demo-1-tạo-master-context-cho-dự-án-có-sẵn)
- [Demo 2: Implement module mới theo master context](#demo-2-implement-module-mới-theo-master-context)
- [Bảo trì master context khi AI làm sai](#bảo-trì-master-context-khi-ai-làm-sai)
- [Prompt summary để agent đỡ quên](#prompt-summary-để-agent-đỡ-quên)
- [Chia nhỏ context và chỉ nạp khi cần](#chia-nhỏ-context-và-chỉ-nạp-khi-cần)
- [Hai nguyên tắc về rule](#hai-nguyên-tắc-về-rule)
- [Demo 3: Nghiên cứu giải pháp cho dự án mới bằng Manus](#demo-3-nghiên-cứu-giải-pháp-cho-dự-án-mới-bằng-manus)
- [Demo 4: Làm slide roadmap bằng Genspark](#demo-4-làm-slide-roadmap-bằng-genspark)
- [Demo 5: Từ plan tổng đến plan frontend](#demo-5-từ-plan-tổng-đến-plan-frontend)
- [Demo 6: Chia plan thành task bằng template và workflow](#demo-6-chia-plan-thành-task-bằng-template-và-workflow)
- [Toàn cảnh thư mục ai-doc](#toàn-cảnh-thư-mục-ai-doc)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu context window của một AI agent gồm những gì (system prompt, prompt của các bạn, kết quả tool, code sinh ra) và vì sao nó đầy rất nhanh.
- Nhận ra các triệu chứng khi context quá tải: nhầm stack, lặp lại giải pháp cũ, quên yêu cầu.
- Biết **context engineering** nhắm tới điều gì: context ngắn gọn, đúng và đủ.
- Tạo được file **master context** cho một dự án có sẵn, dùng nó để implement module mới, và biết cách bảo trì nó.
- Biết tổ chức thư mục `ai-doc` (master context, template, workflow, task) để dùng được với bất kỳ AI agent nào.
- Biết quy trình cơ bản cho dự án mới: nghiên cứu giải pháp, lập plan, tách plan theo từng phần, rồi chia thành task theo template.

## Chuẩn bị

- Kiến thức của hai bài trước: LLM, token, cách viết prompt, và AI agent với vòng lặp gọi tool.
- Một AI code editor hoặc agent bất kỳ. Các demo trong bài dùng **Cursor** với model Claude Sonnet 4 (năm 2025), nhưng cách làm trong bài không phụ thuộc vào Cursor.
- Một source code để thực hành. Dự án mẫu của bài là một project backend viết bằng NestJS; các bạn có thể dùng bất kỳ source code nào của mình.
- Git trong project, để lưu trạng thái trước khi cho agent chạy thử và bỏ kết quả đi khi cần.
- Tuỳ chọn cho phần dự án mới: tài khoản Manus và Genspark. Từ năm 2025, Manus đã không còn dùng miễn phí thoải mái như trước, nên các bạn có thể chỉ đọc phần này để nắm quy trình. Không có tài khoản, các bạn vẫn làm tiếp được các demo sau với một file plan Markdown do công cụ nghiên cứu khác tạo ra.

> **Lưu ý:** Tính đến tháng 11/2026, Claude Sonnet 4 đã bị Anthropic ngừng phục vụ trên API (từ ngày 15/6/2026), nên các bạn sẽ không còn chọn được đúng model này. Hãy dùng model Sonnet hiện hành hoặc model tương đương mà công cụ của các bạn cung cấp; cách làm trong bài không phụ thuộc vào model cụ thể. Về Manus: Meta công bố mua lại Manus cuối tháng 12/2025, cơ quan quản lý Trung Quốc yêu cầu huỷ thương vụ vào cuối tháng 4/2026, và tháng 8/2026 Manus thông báo quay lại hoạt động độc lập. Gói cước và credit của cả Manus lẫn Genspark thay đổi thường xuyên, các bạn xem trang giá chính thức trước khi đăng ký.

---

## Dự án mẫu dùng trong bài

Dự án mẫu là một project backend vừa đủ nhỏ để demo. Project viết bằng **NestJS**, đã có sẵn một module `todo` và được tổ chức như sau:

- **Modular:** code chia theo module.
- **Clean architecture:** mỗi module chia thành các tầng.
- **CQRS:** trong tầng service, phần query và phần command được tách riêng, không gộp chung vào một lớp.
- **Phần shared:** domain dùng chung, DTO dùng chung, filter, interceptor của NestJS, và các module dùng chung. Ví dụ kết nối database được chia sẻ qua một module, không dùng biến connection kiểu singleton.
- **Xử lý lỗi:** có sẵn một bộ xử lý lỗi dùng factory method, kế thừa `HttpException` của NestJS. Các lỗi chung, hay gặp được khai báo sẵn để tái sử dụng.
- **Dependency injection:** repository được inject qua constructor dưới dạng interface.
- Toàn bộ config được dồn về một chỗ, nơi load biến môi trường rồi validate.

Điểm cần chú ý không nằm ở NestJS mà ở lời khuyên đi kèm:

> Nếu các bạn định dùng AI cho một dự án cũ, hãy có ít nhất một module hoặc một chức năng được làm mẫu thật tốt.

AI sẽ học theo mẫu đó. Mẫu càng chuẩn thì những phần AI viết sau càng dễ đúng.

---

## Chặn những file agent không cần đọc

Bước đầu tiên, trước cả việc prompt: mỗi AI editor hay agent có một file ignore riêng. Với Cursor, đó là file `.cursorignore` đặt ở thư mục gốc của project.

Cursor đã tự bỏ qua sẵn những gì có trong `.gitignore` và một danh sách mặc định, gồm `.env*`, các file lock, `node_modules/`, `.git/`, file nhị phân, ảnh và media. Vì vậy `.cursorignore` chủ yếu dùng để chặn thêm những thứ riêng của dự án. Nếu các bạn muốn chắc chắn, hãy khai báo rõ trong file này những gì agent không được đọc:

- Các thư mục và file sinh ra tự động, thư viện cài về. Chúng rất nhiều, đọc vào chỉ tốn token vô ích.
- Các file biến môi trường `.env`. Đây là nơi chứa thông tin nhạy cảm, không nên cho AI đọc.

File này dùng cú pháp giống `.gitignore`. Ví dụ cho một project Node.js:

```gitignore
# Thư viện và file sinh tự động
node_modules/
dist/
coverage/
*.log

# Thông tin nhạy cảm
.env
.env.*
```

Từ lúc file này có hiệu lực, agent sẽ không đọc những file đã liệt kê khi tìm hiểu project.

> **Lưu ý:** `.cursorignore` không phải lớp bảo vệ tuyệt đối. Theo tài liệu của Cursor (tính đến tháng 11/2026), lệnh chạy trong terminal và tool của MCP server không bị `.cursorignore` chặn, và Cursor không cam kết chặn được hoàn toàn. Các bạn đừng để secret thật ở nơi agent có thể chạy lệnh. Mỗi công cụ khác có cơ chế chặn file riêng, các bạn xem tài liệu của công cụ mình dùng.

---

## Thử prompt khi chưa có context

Để thấy vấn đề, các bạn hãy thử cho agent làm một tính năng mà không chuẩn bị gì.

1. Lưu trạng thái hiện tại bằng Git (nếu project chưa có Git thì chạy `git init` rồi commit). Nhờ vậy sau khi thử xong có thể bỏ toàn bộ thay đổi và quay về trạng thái cũ rất nhanh.
2. Nhập một prompt ngắn:

   ```text
   Implement a new module for user. CRUD API.
   ```

3. Quan sát agent chạy.

Điều xảy ra: agent đi đọc gần hết các file của module `todo` và phần shared, và ở lần đầu nó **đọc full file**. Sau đó nó mới bắt đầu tạo error, entity, và các file khác. Vì model mạnh và source code nhỏ nên kết quả vẫn khá đúng hướng, nhưng chỉ số context đã tăng lên đáng kể trước khi viết được dòng code nào.

4. Dừng agent, rồi bỏ thay đổi bằng Git để quay về trạng thái ban đầu.

Với project nhỏ thì chưa sao. Với project thật, mỗi file dài hơn nhiều và số file cũng nhiều hơn, nên cách làm này tốn context và không hiệu quả. Từ đó có hai yêu cầu, cũng là trọng tâm của bài:

- Có cách để agent **không đọc quá nhiều file không cần thiết**.
- Có **một nơi để agent hiểu project nhanh hơn**.

---

## Context window hoạt động thế nào

Hãy hình dung context window là một khoảng không gian có giới hạn. Mọi thứ agent làm đều chiếm chỗ trong khoảng này.

Giới hạn đó mỗi model một khác. Năm 2025, bản chuẩn của Claude Sonnet 4 (model chạy trong các demo của bài) là 200k token, còn một số model khác trong danh sách của Cursor rộng hơn, ví dụ GPT-5 được ghi là 272k. Số liệu của demo cũng khớp với mức 200k: ở phần sau, 25k token tương ứng 12,8% context, tức cửa sổ khoảng 195k–200k. Các bạn không cần nhớ con số nào cả, vì công cụ thường hiển thị sẵn giới hạn cùng phần trăm đã dùng.

```mermaid
flowchart LR
    SP["System prompt<br/>khoảng 3k đến 12k token"] --> UP["Prompt của các bạn<br/>thường chỉ vài token"]
    UP --> TL["Kết quả tool<br/>list, read file, grep/search"]
    TL --> OUT["Token output<br/>để sinh code"]
    OUT --> FREE["Phần còn trống"]
    style SP fill:#ffc9c9,stroke:#333
    style UP fill:#a5d8ff,stroke:#333
    style TL fill:#ffec99,stroke:#333
    style OUT fill:#b2f2bb,stroke:#333
    style FREE fill:none,stroke:#333,stroke-dasharray: 4 3
```

| Thành phần | Ai kiểm soát | Lượng token |
|---|---|---|
| System prompt | Nhà làm công cụ (ví dụ Cursor) thiết lập để điều chỉnh hành vi của model. Các bạn không đụng vào được. | Thường khoảng 3k đến 12k token, tuỳ agent |
| Prompt của các bạn | Các bạn | Rất ít, trừ khi viết dài |
| Kết quả tool (list, read file, grep/search…) | Agent tự quyết định gọi | Mỗi lần chạy đổ thêm một lượng token. Đặc biệt nhiều ở lần đầu, vì agent chưa có thông tin nên đọc full file |
| Token output | Model sinh ra | Một lượng nữa để sinh file, sinh code |

Con số 3k–12k cho system prompt là ước lượng theo kinh nghiệm của mình. Ngoài system prompt, phần cố định ở đầu mỗi phiên còn gồm định nghĩa các tool, các file rule của dự án và danh sách tool của MCP server (bài 4), nên tổng phần này có thể lớn hơn. Để các bạn có một mốc so sánh: ví dụ minh hoạ trong tài liệu của Claude Code ghi system prompt khoảng 4,2k token, và toàn bộ phần được nạp trước khi người dùng gõ chữ nào là khoảng 7,9k token.

Với project lớn, chỉ riêng việc đọc xong một lượt có thể đã chiếm 40–50% context. Sau đó agent mới sinh code, và lại tốn thêm.

### Khi context đầy thì chuyện gì xảy ra

Có hai vấn đề:

- Không gian context còn lại rất ít.
- Không phải model nào cũng giữ được hiệu suất khi lượng token tiêu thụ đã nhiều. Context càng nhiều, model chạy càng yếu và bắt đầu **nhầm lẫn**.

Vấn đề thứ hai đã được đo đạc chứ không chỉ là cảm nhận. Báo cáo "Context Rot" của Chroma (7/2025) thử 18 model và thấy kết quả kém ổn định dần khi đầu vào dài ra, kể cả với bài toán đơn giản. Anthropic cũng dùng thuật ngữ "context rot" và ví context như một ngân sách chú ý có hạn.

Các triệu chứng quen thuộc, đặc biệt với những ai ngồi prompt liên tục (thấy lỗi lại prompt tiếp để sửa, cứ thế mãi):

1. **Làm sai stack:** project đang là TypeScript, agent lại viết sang JavaScript.
2. **Lặp lại giải pháp cũ:** các bạn đã nói cách đó sai, agent thử hai ba cách khác rồi lại vòng về đúng cách cũ.
3. **Quên yêu cầu:** bảo làm một việc, làm một lúc thì agent quên luôn, vì nó đã đi quá xa.

### Cửa sổ trượt và việc quên

Cách hình dung đơn giản nhất về việc quên là một **cửa sổ trượt**. Khi đã hết chỗ, agent không chạy tiếp được, nên cửa sổ buộc phải dịch chuyển lên. Trong quá trình dịch chuyển, những gì nằm ở phần đầu sẽ bị bỏ lại, tức là bị quên.

```mermaid
flowchart TB
    subgraph T1["Lúc đầu: cửa sổ còn chỗ"]
        A1["System prompt"] --> A2["Yêu cầu ban đầu"] --> A3["Đọc file"] --> A4["Sinh code"]
    end
    subgraph T2["Khi đã đầy: cửa sổ dịch lên"]
        B0["Phần đầu bị quên"] -.-> B1["Đọc file lần sau"] --> B2["Sửa lỗi"] --> B3["Sinh code tiếp"]
    end
    T1 --> T2
    style B0 fill:#eee,stroke:#999,stroke-dasharray: 4 3
```

Hình ảnh cửa sổ trượt là cách nói đơn giản hoá, và các bạn nên hiểu thêm cơ chế thật. Bản thân model không tự trượt: mỗi lượt, công cụ gửi lại toàn bộ lịch sử hội thoại cho model, và nếu lịch sử vượt quá giới hạn thì request không chạy được. Vì vậy chính công cụ phải làm gọn lịch sử trước khi gửi, thường theo một trong hai cách: cắt bớt các tin nhắn và kết quả tool cũ, hoặc tóm tắt phần cũ thành một đoạn ngắn (Cursor gọi là summarization, Claude Code gọi là compaction). Cách nào thì hệ quả với các bạn cũng như nhau: chi tiết ở phần đầu cuộc hội thoại không còn nguyên vẹn. Ngoài ra, model có thể bỏ sót thông tin ngay cả khi nó vẫn còn trong context, do hiện tượng suy giảm đã nói ở trên.

Vì vậy cần một hành động chủ động: cho agent **tóm tắt lại những gì nó đã làm**, để bản tóm tắt nằm ở phần mới nhất của context. Phần [Prompt summary để agent đỡ quên](#prompt-summary-để-agent-đỡ-quên) sẽ nói cụ thể.

Context window rộng dần theo thời gian. Nhiều model thế hệ trước chỉ có 128k token, nên hồi đó việc quản lý context còn quan trọng hơn nữa; đến năm 2025, các model phổ biến đã ở mức khoảng 200k token hoặc hơn. Dù vậy, cửa sổ rộng hơn không làm vấn đề biến mất.

> **Lưu ý:** Tính đến tháng 11/2026, context window 1 triệu token đã phổ biến: phần lớn model Claude hiện hành, dòng Gemini 4 và các model DeepSeek hiện hành đều ghi 1M trong tài liệu chính thức; trong Cursor, một số model GPT-5.x có lựa chọn 272k hoặc 1M. Cửa sổ rộng hơn giúp ít gặp cảnh bị cắt hoặc tóm tắt, nhưng không xoá được hiện tượng suy giảm khi context dài, và token đầu vào nhiều hơn thì tốn tiền hơn (với một số model trong Cursor, phần đầu vào vượt 272k còn bị tính giá cao hơn). Nguyên tắc của bài vẫn giữ nguyên: đưa vào ít nhưng đúng.

---

## Context engineering là gì

Ở bài đầu tiên, các bạn học cách prompt, tức cách ra lệnh cho AI sao cho chi tiết và hiệu quả. Trong môi trường agent thì có thêm một yếu tố: agent chạy theo **vòng lặp giữa LLM và các tool**.

```mermaid
flowchart LR
    U["Prompt của các bạn"] --> L["LLM"]
    L -->|"cần thêm thông tin"| T["Tool: đọc file, search, fetch website"]
    T -->|"kết quả đổ vào context"| L
    L -->|"đã đủ thông tin"| C["Thiết kế và viết code"]
```

Mỗi khi cần tìm hiểu thông tin, agent bắt buộc phải dùng tool: fetch website, đọc file để biết source code của các bạn là gì. Nắm đủ thông tin rồi nó mới thiết kế và viết code. Quy trình này dài hay ngắn tuỳ task, và qua từng lượt (turn 1, turn 2…) nó đổ một lượng rất lớn token vào context.

Vì vậy các bạn phải để ý và quản lý context. Toàn bộ các kỹ thuật để tối ưu việc này được gọi là **context engineering**. Nó không có gì ghê gớm. Mục tiêu của nó là:

> Context phải **ngắn gọn**, phải **đúng**, phải **đủ** những thứ cần thiết nhất để làm task, và không chứa những thứ dư thừa.

Để đọc kỹ hơn về khái niệm này, các bạn xem bài [Context Engineering for Agents](https://www.langchain.com/blog/context-engineering-for-agents) (7/2025) trên blog của LangChain. Bài đó gom các kỹ thuật thành bốn nhóm, và các bạn có thể dùng bốn nhóm này làm khung để xếp những gì học trong bài:

| Nhóm | Ý nghĩa | Kỹ thuật tương ứng trong bài này |
|---|---|---|
| Write | Ghi thông tin ra ngoài context để dùng lại | Master context, thư mục `ai-doc`, file task |
| Select | Chỉ đưa vào context thứ cần cho bước hiện tại | File ignore, rule có điều kiện, OpenAPI chia nhỏ |
| Compress | Nén lịch sử dài thành bản ngắn | Prompt summary, tính năng tự tóm tắt của công cụ |
| Isolate | Tách việc ra các context riêng | Mở chat mới cho từng việc, chia plan thành task |

Cột cuối đối chiếu từng nhóm với các kỹ thuật của bài này. Một bài đọc thêm khác là [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) của Anthropic (9/2025).

Cách đơn giản nhất, cũng là nội dung của bài này: mỗi lần prompt làm tính năng, agent nên có sẵn một thứ gì đó để dựa theo và hiểu nhanh hơn. Thứ đó là **master context**.

---

## Demo 1: Tạo master context cho dự án có sẵn

Mục tiêu: thay vì mỗi lần làm tính năng mới agent lại tự tìm hiểu project từ đầu, các bạn cho nó phân tích một lần, ghi kết quả vào một file, và những lần sau nó chỉ cần đọc file đó rồi làm theo.

Cursor có index code nên việc tự tìm hiểu cũng không đến mức quá tệ. Nhưng cách làm ở đây dùng được cho **bất kỳ AI agent nào**, không chỉ những công cụ có bộ index code như Cursor hay Windsurf.

### Bước 1: Dọn context

Mở một chat mới (hoặc dùng lệnh reset/clear context của công cụ), đóng các tab file đang mở để context hoàn toàn sạch. Những gì agent đã đọc ở lần thử trước không nên còn nằm trong context.

### Bước 2: Prompt phân tích codebase

Từ bài này, các bạn bắt đầu dùng một thư mục đặc biệt tên là **`ai-doc`**. Thư mục này chứa toàn bộ thông tin phục vụ việc làm việc với AI. File đầu tiên trong đó là `master-context.md`, viết dạng Markdown. Tên file tuỳ các bạn đặt.

Các bạn kéo module mẫu (ở đây là `todo`) vào chat rồi gửi prompt. Prompt mẫu:

```text
Analyze <module mẫu, ở đây là module todo> to make an architecture file
in ai-doc/master-context.md.

Content:
- Project structure: approximate, for implementing a new module
  (both files and folders)
- Architecture and layers: each layer has a short description
- Conventions and patterns
- Rules to implement

Keep it concise and effective.
```

Ý nghĩa từng phần:

- **Project structure, ở mức "approximate":** agent không cần liệt kê cứng nhắc toàn bộ cây thư mục, mà chỉ mô tả cấu trúc cần có khi implement một module mới, gồm cả file lẫn folder.
- **Architecture and layers, mô tả ngắn:** file này sẽ được kèm vào mỗi lần làm task, nên nếu quá dài thì chính nó lại ảnh hưởng đến context.
- **Conventions and patterns**, và **rules to implement**.
- Các bạn có thể prompt kỹ hơn, ví dụ yêu cầu agent phải để ý phần shared.

Đây cũng chỉ là kỹ thuật prompting bình thường, chỉ là phần instruction dài hơn một chút.

**Lưu ý với codebase lớn:** project demo nhỏ nên phân tích cả source cũng không tốn bao nhiêu token. Nếu source của các bạn lớn, đừng cho agent analyze toàn bộ. Hãy chọn ra module mà các bạn thấy ổn nhất và chỉ cho nó phân tích module đó.

### Bước 3: Xem kết quả

Agent vẫn phải đọc các file giống hệt lần thử trước, vì nó đang ở đúng tình huống một prompt mới. Khác biệt là lần này kết quả được lưu lại. Kết quả sinh ra có tính bất định, mỗi lần chạy có thể khác nhau, nên các bạn phải đọc lại để kiểm tra. Với dự án mẫu, file sinh ra gồm:

- Mô tả tổng quan: một backend NestJS theo domain-driven, clean architecture.
- Cách tổ chức thư mục và cách các layer được tổ chức, kèm các ý chính.
- Quy ước đặt tên file, đúng theo cách module mẫu đang đặt (action, entity, query…).
- Một số ví dụ.
- Danh sách rule và một checklist nhanh.

Vì dự án dùng TypeORM, file sinh ra cũng có các quy tắc liên quan tới TypeORM. Đây là điểm đáng nhớ: master context phản ánh đúng những thư viện mà dự án đang dùng.

Dưới đây là một khung ví dụ (tên thư mục chỉ là minh hoạ) để các bạn biết một master context thường trông ra sao:

```markdown
# Master context: <tên dự án>

## Overview
NestJS backend, modular, clean architecture, CQRS.

## Project structure (for a new module)
src/modules/<module>/
  domain/          entity, errors
  application/     commands/, queries/ (one handler per file)
  infrastructure/  repository implementation
  presentation/    controller, DTO
  <module>.module.ts

## Layers
- domain: entity extends the shared base entity, created via factory methods.
- application: command and query handlers are separate; inject repository interfaces.

## Conventions
- File name: <action>-<entity>.<type>.ts

## Rules
- Reuse errors, DTOs and modules from src/shared; never rewrite them.

## Snippets
(one short sample per layer)

## Quick checklist
- [ ] Module registers its providers and controller
```

Sau bước này, chỉ số context là khoảng 12,8%, tương đương khoảng 25k token.

### Bước 4: Bổ sung phần còn thiếu

Vì chỉ kéo module `todo` vào, agent chưa hiểu phần shared. Các bạn prompt tiếp ngay trong chat đó:

```text
Analyze folder shared and update file master-context.md to contain some rules relative to it.
```

Không cần kéo lại file master context vào, vì agent vừa tạo nó nên đã biết. Lý do cần bước này: có những trường hợp agent phải dùng lại những thứ trong shared, không được phép viết lại.

Điểm đáng chú ý: khi prompt tiếp, agent **không đọc lại** những file đã đọc. Nó đã nắm phần context phía trên, nên chỉ đọc thêm phần chưa biết rồi cập nhật file. Ở đây nó thêm khoảng 75 dòng: phần app error là gì, cách định nghĩa lỗi như thế nào, và các thứ liên quan.

### Bước 5: Đảm bảo có code snippet

File master context nên có các đoạn code mẫu ngắn (snippet). Model mạnh có thể tự đưa vào; nếu không thấy, các bạn yêu cầu thêm:

```text
Put some concise sample code for some layers.
```

### Bước 6: Đo kích thước file

Các bạn dán nội dung file vào một công cụ tokenizer để đếm. Với dự án mẫu, file dài khoảng **2,7k token**. Nghĩa là mỗi lần làm module mới, các bạn chỉ tốn khoảng 2,7k token để AI biết một module được implement như thế nào, thay vì hàng chục nghìn token cho việc đọc lại source. Con số này phụ thuộc tokenizer của từng model nên chỉ là ước lượng. Các bạn có thể dùng trang tokenizer của nhà cung cấp model, hoặc đơn giản là xem chỉ số context của công cụ trước và sau khi đính kèm file.

```mermaid
flowchart LR
    subgraph B["Không có master context"]
        B1["Prompt"] --> B2["Đọc full nhiều file<br/>mỗi lần làm tính năng"] --> B3["Sinh code"]
    end
    subgraph A["Có master context"]
        A1["Prompt + master-context.md<br/>khoảng 2,7k token"] --> A2["Đọc thêm vài file<br/>khi thật sự cần"] --> A3["Sinh code"]
    end
```

---

## Demo 2: Implement module mới theo master context

1. **Mở một cửa sổ chat mới** và đóng file đang mở, để chat này không mang theo context của lần phân tích.
2. Kéo file master context vào và yêu cầu agent làm theo. Bài này chưa dùng tới rule nên các bạn vẫn phải gõ tay câu "follow":

   ```text
   Follow @ai-doc/master-context.md
   Implement a new module for user.
   ```

3. Quan sát: bước đầu tiên agent đọc file master context, đọc thêm một số file để nắm lại, lập to-do rồi bắt đầu implement.

Nhắc lại sơ đồ context window: system prompt là của công cụ, các bạn không đụng được. Phần các bạn tác động được là phần ngay sau đó, và master context chính là thứ các bạn đặt vào đấy.

> **Lưu ý:** Tính đến tháng 11/2026, việc gõ tay câu "Follow…" ở mỗi chat đã có cách chuẩn để tự động hoá, và master context chính là loại nội dung dành cho các file đó.
>
> - **`AGENTS.md`**: file Markdown đặt ở gốc project, là định dạng mở cho chỉ dẫn dành cho coding agent, hiện do Agentic AI Foundation thuộc Linux Foundation quản lý. Trang agents.md liệt kê các công cụ hỗ trợ, trong đó có Codex, Cursor, Gemini CLI, GitHub Copilot coding agent, Windsurf và Zed. Agent tự đọc file này khi bắt đầu phiên. Có thể đặt thêm `AGENTS.md` trong thư mục con, khi đó file gần nhất được ưu tiên.
> - **`CLAUDE.md`**: file tương ứng của Claude Code, được nạp vào đầu mỗi phiên. Lệnh `/init` cho Claude phân tích codebase và sinh bản đầu tiên, đúng tinh thần của Demo 1. Theo tài liệu, từ bản 2.1.277 Claude Code cũng đọc `AGENTS.md` khi project không có `CLAUDE.md`; nếu có cả hai, các bạn viết `@AGENTS.md` trong `CLAUDE.md` để import.
> - **Cursor**: ngoài `AGENTS.md`, Cursor có project rules là các file `.mdc` trong `.cursor/rules/`.
>
> Cách áp dụng với bài này: giữ `ai-doc/master-context.md` như cũ, rồi tạo một file `AGENTS.md` ngắn ở gốc project, ghi vài quy tắc quan trọng nhất và dặn agent đọc `ai-doc/master-context.md` khi implement module mới. Các file này được nạp ở mọi phiên nên càng phải ngắn: tài liệu Claude Code khuyên dưới 200 dòng cho mỗi file `CLAUDE.md`, tài liệu Cursor khuyên mỗi rule dưới 500 dòng và nên trỏ tới file thay vì chép nội dung vào. Các nguyên tắc trong bài (lập từ code thật, có snippet, bảo trì mỗi khi agent sai) áp dụng nguyên vẹn cho những file này.

Hai lưu ý:

- Cách này dành cho việc **implement một module mới, một tính năng hoàn toàn mới**, không phải cho việc sửa code có sẵn.
- Prompt trên còn yếu: nó không nói module user cần những API nào, bảng dữ liệu ra sao. Mục đích của demo chỉ là kiểm tra agent có làm theo master context hay không.

### Kiểm tra kết quả

Các bạn đọc lại từng tầng của module `user` vừa sinh ra và so với module mẫu. Với dự án mẫu, kết quả như sau:

- **Entity:** dùng base entity trong shared, có factory method để tạo mới và để dựng lại từ database, giống mẫu.
- **Schema:** dùng thư viện validate giống mẫu, gồm name, email, password, status. Thực tế thường cần nhiều trường hơn, nhưng cơ bản là đủ.
- **Controller (tầng HTTP):** có các handler create user, get user, list user…
- **Service (tầng quan trọng nhất):** tách command và query đúng kiểu CQRS. Ví dụ command xoá user có kiểm tra user tồn tại và kiểm tra trạng thái trong trường hợp xoá mềm; repository command và repository query được inject riêng.
- **Module:** khai báo các token dùng cho dependency injection, gom repository và handler thành mảng provider, đăng ký controller.

Kết luận: agent làm theo master context gần như chính xác, và lượng token của những lần chạy như vậy được kiểm soát tốt hơn.

Tuy vậy có một chênh lệch nhỏ: cách module mới khai báo lỗi không giống module mẫu. Đây là nội dung của phần tiếp theo.

---

## Bảo trì master context khi AI làm sai

Khi thấy agent làm lệch so với mẫu, việc đầu tiên là tìm nguyên nhân trong master context. Ở đây, file chỉ ghi rằng thư mục error chứa "error definition, domain specific error constant", nhưng **không nói lỗi phải được khai báo dưới dạng nào**. Agent không có thông tin đó nên tự chọn cách của nó. Module mẫu khai báo mỗi lỗi là một instance của lớp lỗi dùng chung trong shared (ví dụ `AppError`), còn module mới chỉ khai báo thành hằng số thường.

Cách xử lý: giữ nguyên chat hiện tại (trường hợp này chưa cần mở chat mới), rồi prompt để vừa sửa code vừa cập nhật master context. Prompt mẫu:

```text
Update <file error của module user>: errors should be declared the same way as <file error của module todo>.
Then update @ai-doc/master-context.md so that next time you follow it.
```

Các bạn có thể kéo file mẫu vào để agent hiểu cách khai báo đúng.

Điều xảy ra:

- Agent sửa file error, và vì cách khai báo lỗi thay đổi nên nó **tự đi cập nhật tất cả những chỗ đang dùng các lỗi đó**. Đây chính là tính agentic.
- Agent cập nhật master context: chèn thêm quy tắc về cách khai báo lỗi và **tự thêm cả ví dụ**. Vì cấu trúc file đã hình thành sẵn (có mục rule, mục ví dụ), các bạn không cần prompt riêng để yêu cầu thêm ví dụ.

```mermaid
flowchart TB
    A["Implement task theo master context"] --> B["Đọc kỹ kết quả"]
    B --> C{"Có chỗ làm sai<br/>so với mẫu?"}
    C -->|"Không"| D["Tiếp tục task khác"]
    C -->|"Có"| E["Sửa code"]
    E --> F["Prompt cập nhật master context"]
    F --> A
```

Theo kinh nghiệm của mình, có mấy điều cần nhớ về file này:

- Master context là file **phải bảo trì**. Mỗi dự án có một file khác nhau. Không phải tạo ra một lần rồi dùng mãi.
- Mỗi lần thấy agent sai một chỗ nhỏ, các bạn lại prompt cập nhật master context. Cứ làm vậy, các bạn sẽ tự nhiên có một file vừa đúng rule, vừa khớp với chính dự án của mình.
- Hãy xem thật kỹ những gì agent sinh ra. Sai chỗ nào thì sửa chỗ đó và cập nhật file.
- Nếu code của dự án vốn tệ thì file sinh ra cũng sẽ đi theo cái tệ đó. Trường hợp đó nên tìm một boilerplate tốt để làm mẫu.

---

## Prompt summary để agent đỡ quên

Một mẹo cho những ai mới dùng và chưa có rule tự động: khi agent đã chạy được một đoạn dài, hãy yêu cầu nó tóm tắt.

```text
Summarize what you have done, what is not done, and issues (if any).
```

Mỗi model trả về một kiểu khác nhau, nhưng đều làm được việc này.

Vì sao cần? Hãy nghĩ đến tình huống sửa một lỗi dính đến rất nhiều file. Agent đã hiểu phần đầu, nhưng để sửa lỗi nó phải đọc lại nhiều chỗ, và nguyên tắc là muốn sửa một file thì phải đọc vào file đó. Context dài ra, công cụ buộc phải cắt hoặc tóm tắt phần cũ, và phần phía trước bắt đầu bị mất.

Khi các bạn cho agent summary tại một thời điểm, bản tóm tắt tất cả những gì đã làm sẽ nằm ở phần mới nhất của context. Từ đó trở đi chỉ cần đoạn này là đủ, không cần đoạn phía trước nữa, nên agent đỡ quên hơn. Việc này đơn giản nhưng ảnh hưởng khá nhiều đến quản lý context.

Một biến thể hữu ích: yêu cầu agent ghi bản tóm tắt vào một file, ví dụ `ai-doc/notes.md`, rồi mở chat mới và đính kèm file đó. Bản tóm tắt khi ấy nằm ngoài cuộc hội thoại, nên không mất khi công cụ cắt hay tóm tắt lịch sử, và chat mới bắt đầu với context sạch.

> **Lưu ý:** Tính đến tháng 11/2026, nhiều công cụ đã có lệnh riêng cho việc này. Trong Claude Code, `/compact` thay cuộc hội thoại bằng một bản tóm tắt và nhận thêm chỉ dẫn (ví dụ `/compact focus on the auth bug fix`), `/clear` xoá context khi chuyển sang việc khác, `/context` cho xem context đang bị chiếm bởi những gì. Cursor tự tóm tắt các tin nhắn cũ khi hội thoại dài, và từ bản 1.6 có lệnh `/summarize` để chủ động tóm tắt. Tên lệnh thay đổi theo phiên bản, các bạn kiểm tra tài liệu của công cụ mình dùng. Prompt summary viết tay vẫn dùng được ở mọi công cụ và cho các bạn quyết định giữ lại những gì.

### Còn tính năng tự động tóm tắt của công cụ thì sao

Một số công cụ tự động tóm tắt và dọn context khi gần đầy. Kể cả khi có tính năng này thì vẫn có một trade-off: khi context bị gom lại cho ngắn, agent có thể làm không đúng vì thiếu thông tin. Ví dụ bản tóm tắt chỉ còn ghi "lỗi phải khai báo riêng rồi dùng lại", nhưng khai báo như thế nào, dùng lại ra sao, dùng thư viện gì thì không còn. Những thứ đó cần code snippet, mà snippet thì đã mất khi tóm tắt. Đó là lý do các bạn vẫn cần một file master context nằm ngoài cuộc hội thoại.

> **Lưu ý:** Tài liệu của Claude Code (tính đến tháng 11/2026) xác nhận đúng ý này: sau khi compaction, lịch sử hội thoại bị thay bằng bản tóm tắt, còn `CLAUDE.md` ở gốc project được nạp lại nguyên văn từ đĩa. Chỉ dẫn nằm trong file bền hơn chỉ dẫn nằm trong hội thoại.

---

## Chia nhỏ context và chỉ nạp khi cần

Master context chứa những thông tin về kiến trúc. Khi dự án có nhiều loại việc khác nhau, các bạn không nên dồn tất cả vào một file, mà chia ra và để agent **cần gì thì nạp nấy**. File master context trong demo ở trên vẫn còn dài; trong thực tế mình hay chia nhỏ theo kiểu implement ở đâu thì xem file ở đó.

### Frontend: file context cho component và thư mục template

Tình huống hay gặp: một tính năng có nhiều screen, mỗi screen có nhiều form, mỗi form có nhiều input, mỗi input lại có yêu cầu riêng. Frontend không phải thế mạnh của mình, nên các bạn hãy coi cách tổ chức dưới đây là một gợi ý:

1. Frontend cũng có một file master context riêng, mô tả kiến trúc frontend và các thư mục con như component.
2. Tạo thêm một file context hoặc rule cho việc implement component, ví dụ `ai-doc/component-implement-context.md`. File này các bạn gõ tay cũng được, trong đó quy định các rule mà agent phải tuân thủ.
3. Tạo thư mục `ai-doc/templates/`, trong đó có một file kiểu "master form": một form mẫu chứa các loại input (email là một text input, tên là một text input, mỗi loại xử lý ra sao…). Không cần làm đủ mọi trường hợp. Chỉ cần những input có tính đặc thù, vì mục tiêu vẫn là tiết kiệm context.
4. Trong file context, viết rule trỏ tới template theo điều kiện:

   ```text
   Rules to generate code for UI:
   - Follow ai-doc/component-implement-context.md
   - If you generate a form, follow ai-doc/templates/master-form.md
   ```

Như vậy mỗi khi agent sinh một form, nó mới đi đọc file template và làm theo. Nó không phải nạp hết mọi context vào cùng một context window. Các bạn làm tương tự cho những loại component khác: những section đặc biệt, hay khi cần ảnh thì phải làm gì.

Lưu ý thực tế khi gõ rule: công cụ có thể tự gợi ý ra đường dẫn tới một file không tồn tại. Các bạn kiểm tra lại đường dẫn trước khi lưu.

Trong Cursor có cơ chế rule riêng để làm việc này (sẽ học ở một bài sau). Nhưng dạo này mình dùng cách đặt file trong `ai-doc` nhiều hơn, vì khi chuyển sang Claude Code, Gemini hay Codex đều dùng lại được, không bị phụ thuộc vào Cursor.

> **Lưu ý:** Tính đến tháng 11/2026, kiểu "cần gì nạp nấy" đã được các công cụ hỗ trợ sẵn, bên cạnh cách viết rule có điều kiện bằng lời như trên. Cursor có loại rule "Apply to Specific Files" (chỉ nạp khi file khớp glob nằm trong context) và "Apply Intelligently" (agent tự quyết định dựa trên mô tả của rule). Claude Code có các file trong `.claude/rules/` với trường `paths`, chỉ nạp khi Claude làm việc với file khớp đường dẫn. `AGENTS.md` có thể đặt trong từng thư mục con. So sánh hai hướng: cách dùng `ai-doc` chạy được ở mọi công cụ nhưng phụ thuộc vào việc agent có chịu mở file hay không; cơ chế của công cụ thì nạp tự động nhưng gắn với công cụ đó.

### Frontend gọi API: cho agent đọc OpenAPI, đừng đọc source backend

Tình huống: workspace có cả thư mục frontend và backend. Các bạn prompt "hãy tạo màn hình sản phẩm gồm filter và listing có phân trang, phần API thì tự vào backend mà đọc". Dù các bạn đã chỉ rõ module product nằm ở đâu, agent vẫn tốn rất nhiều token để đọc code backend.

Cách làm đúng: tạo file **OpenAPI (Swagger)** cho backend, đặt trong thư mục tài liệu, và cho agent đọc file đó khi cần gọi API.

Cách tổ chức file OpenAPI cũng quan trọng. Nếu dồn hết vào một file thì file đó rất to, agent đọc lên là gần hết context. Trong một dự án thực tế khác của mình, tài liệu được chia nhỏ như sau:

- Tách thành hai bộ: OpenAPI cho admin và OpenAPI public.
- File chính chỉ là một **index** nhỏ, link (ref) sang các file con.
- Các file con chia theo component schema và theo path, mỗi file path chỉ chứa các method của một nhóm endpoint.

```mermaid
flowchart TB
    I["File index OpenAPI<br/>nhỏ, chỉ chứa các ref"] --> S["components/schemas/*"]
    I --> P1["paths/nhóm endpoint A"]
    I --> P2["paths/nhóm endpoint B"]
    I --> P3["paths/..."]
    AG["Agent cần gọi API của nhóm A"] -.->|"chỉ đọc file này"| P1
```

Ví dụ một file index như vậy. Mỗi mục chỉ là một dòng `$ref` trỏ sang file con, đúng với cơ chế tham chiếu của OpenAPI:

```yaml
# docs/openapi-public/openapi.yaml
openapi: 3.1.0
info:
  title: Public API
  version: 1.0.0
servers:
  - url: /api/v1
paths:
  /products:
    $ref: ./paths/products.yaml
  /products/{id}:
    $ref: ./paths/products_{id}.yaml
components:
  schemas:
    Product:
      $ref: ./components/schemas/Product.yaml
```

Nếu các bạn đang có một file OpenAPI lớn, lệnh `redocly split <file> --outDir=<thư mục>` của Redocly CLI tách nó thành cấu trúc `paths/` và `components/` như trên (hỗ trợ OpenAPI 3.x), và `redocly bundle` gộp lại thành một file khi cần.

Khi agent cần làm việc với API nào, nó chỉ cần đọc đúng file của API đó. Các bạn cũng có thể kéo thẳng file path cụ thể vào chat. Điểm cần cẩn thận khi kéo trực tiếp file con: agent có thể không biết phần prefix của path được khai báo ở file ngoài (như `servers` trong ví dụ trên). Khi đó các bạn ghi luôn prefix vào prompt.

### Làm sao biết cách tổ chức context đang hiệu quả

Các bạn không cần đo đạc cầu kỳ, chỉ cần để ý **chỉ số phần trăm context** mà công cụ hiển thị:

- Dự án frontend thường tốn context hơn backend rất nhiều, vì phải sinh HTML. Chỉ số này tăng rất nhanh.
- Nếu mới sinh code xong, chưa test gì, mà context đã lên 70–80% thì các bạn đang tiêu thụ quá nhiều. Lúc đó cần một chỗ để ghi nhớ lại những thứ quan trọng, để lần sau agent không lặp lại lỗi và không phải tìm hiểu lại.
- Những thứ nên ghi lại thường là những điều nhỏ: cách implement từng tầng, những chỗ agent hay làm sai. Mỗi lần thấy sai, prompt cập nhật master context.

---

## Hai nguyên tắc về rule

**Nguyên tắc 1: Đừng dùng rule có sẵn của người khác. Rule nên là của chính các bạn.**

Có những trang tổng hợp rule theo từng stack, ví dụ Cursor Directory. Mình cố ý không nhắc tới trang này sớm hơn vì sợ các bạn lấy về dùng luôn. Các bạn hoàn toàn có thể dán những rule đó vào master context, vì chúng là các best practice. Vấn đề là chúng chưa chắc khớp với thứ các bạn đang dùng: chúng có thể nhắc tới những thư viện, công cụ mà dự án của các bạn không hề có. Mình đã từng thử các bộ rule như vậy và thấy không hiệu quả.

**Nguyên tắc 2: Đừng dùng AI để sinh rule "khống".**

Cách nên làm là: có source code, rồi lập rule dựa trên chính source code đó. Cách không nên làm là: tạo một thư mục rỗng rồi prompt "hãy search trên internet và tổng hợp cho tôi một bộ rule thật xịn, thật best practice cho dự án". AI vẫn làm được, nhưng nó nhét vào những thứ các bạn không dùng được, không liên quan, và nhiều khi làm overkill, tức khiến dự án phức tạp hơn cần thiết.

Hai nguyên tắc này rút từ kinh nghiệm cá nhân của mình, và không có nghĩa là các bộ rule cộng đồng vô dụng: chúng vẫn có ích như tài liệu tham khảo, nhất là khi dự án chưa có dòng code nào để phân tích. Nếu dùng, các bạn đọc từng dòng, bỏ những gì không khớp stack của mình, và coi đó là bản nháp để sửa dần theo code thật chứ không phải bản dùng ngay.

Cuối cùng, mỗi lần implement task mới, các bạn nhớ **đính kèm context vào**. Trong giai đoạn đầu, các bạn cứ kéo file bằng tay cho quen. Các file workflow và rule để tự động hoá việc này sẽ được bổ sung dần ở các bài sau, và tất cả đều nằm trong thư mục `ai-doc`.

---

## Demo 3: Nghiên cứu giải pháp cho dự án mới bằng Manus

Nửa sau của bài chuyển sang tình huống dự án mới, chưa có dòng code nào. Ví dụ là một MVP mạng xã hội, quản lý cả frontend lẫn backend trong cùng một thư mục.

Bước đầu là nghiên cứu giải pháp. Mình hay dùng **Manus** cho bước này vì theo kinh nghiệm của mình, Manus rất mạnh trong việc nghiên cứu giải pháp. Manus chạy trên một máy tính riêng của nó (computer use): nó tự search, mở website, kéo xuống đọc, rồi tổng hợp.

### Prompt

Prompt được viết cố ý dài và chi tiết để kết quả đầy đủ. Prompt mẫu:

```text
I am building a simple MVP for a social network like <tên một mạng xã hội quen thuộc>,
to focus on post and photo.
I want to build a story feature (photo or video).

Help me generate a plan (without source code) to implement:
- database structure
- solution to store and stream short video (under 60 seconds, HD format)
  for web and mobile (iOS)
- cloud and video encoding solution suitable for my project
```

Hai chi tiết để tiết kiệm credit: ghi rõ "simple MVP", và yêu cầu plan **không kèm source code**.

### Kết quả

Năm 2025, Manus có hai chế độ: một chế độ nhanh và một chế độ agent mạnh hơn. Demo này chạy ở chế độ nhanh nên kết quả gọn hơn bình thường. Manus sinh ra một loạt file:

- File to-do theo dõi tiến độ. Manus là công cụ đầu tiên mình thấy có kiểu file to-do này; giờ thì nhiều agent khác cũng làm vậy.
- Database schema, có các bảng như like, comment, follow. Các bạn có thể nhờ nó vẽ thêm diagram.
- Nghiên cứu về video encoding. Kết luận: **H.264** là lựa chọn an toàn nhất. H.265 nhẹ hơn nhưng không tương thích với một số hệ điều hành và thiết bị cũ. Kết luận này vẫn đứng vững khi đối chiếu: theo bảng của caniuse, Safari hỗ trợ H.265 (HEVC) đầy đủ, còn Chrome, Edge và Firefox chỉ hỗ trợ một phần.
- Gợi ý tech stack: React cho web; React Query cho server state và Zustand cho client state; Tailwind cho styling; backend là Python hoặc Node.js; database là PostgreSQL.
- File plan implement tổng: database, video storage, frontend, mobile, so sánh các giải pháp video streaming, CDN, và chia phase. Phase 1 phát triển user và post trước. Cuối file có danh sách nguồn tham khảo.

Lần chạy này tốn khoảng 75 credit. Manus trừ credit dần trong lúc chạy, nên các bạn theo dõi được mức tiêu thụ ngay khi task còn đang thực hiện. Các bạn có thể tải toàn bộ file về; cho các bước sau, các bạn chỉ cần file plan tổng dưới dạng Markdown, nặng khoảng 21 KB.

### Dùng Manus cho câu hỏi sâu hơn

Câu hỏi trong demo còn đơn giản. Manus làm được những yêu cầu sâu hơn nhiều, ví dụ: "Tôi đang tìm ý tưởng làm một app có business model đủ nhỏ để kiếm được khoảng 100 đến 200 đô la subscription mỗi tháng; hãy nghiên cứu và chứng minh vì sao app đó kiếm được số tiền đó, dựa vào đâu, và nên thực hiện thế nào." Những câu hỏi cần research thị trường như vậy sẽ chạy một quy trình dài và tốn khoảng 400 đến 500 credit với chế độ mạnh, nhưng theo kinh nghiệm của mình, kết quả rất đáng.

Một cách dùng khác cho người đang học một framework mới: lấy chính prompt trên, đổi sang framework mình đang học, và yêu cầu Manus sinh kèm một lộ trình học dựa trên dự án đó.

> **Lưu ý:** Tính đến tháng 11/2026, sau giai đoạn thuộc Meta (xem phần Chuẩn bị), Manus đã hoạt động độc lập trở lại và trang chủ giới thiệu Manus 2.0. Tên các chế độ chạy và mức credit ở trên là của năm 2025; các nguồn bên thứ ba đưa ra những con số giá khác nhau, nên các bạn chỉ nên tin trang giá chính thức. Nếu không dùng Manus, các bạn vẫn làm được bước nghiên cứu này bằng công cụ nghiên cứu đã học ở các bài trước, ví dụ Perplexity. Điều cần giữ là đầu ra: một file plan Markdown không kèm source code.

---

## Demo 4: Làm slide roadmap bằng Genspark

Công cụ thứ hai mình hay dùng kèm Manus là **Genspark** (genspark.ai), chủ yếu để làm slide trình bày khi nói chuyện với doanh nghiệp.

Các bước:

1. Mở Genspark, chọn AI Slides (hoặc prompt yêu cầu tạo slide ngay trong khung chat, nó đều hiểu).
2. Đính kèm file plan Markdown vừa tải từ Manus.
3. Prompt:

   ```text
   Make a fancy slide for a roadmap to implement this project. Under 15 pages.
   ```

4. Genspark đọc file, trích các phase chính, tìm ảnh và icon, lập dàn ý (14 slide trong demo), rồi dùng tool tạo slide. Slide được sinh bằng HTML, lần lượt từng slide một.
5. Khi xong, bấm phần preview để xem, hoặc prompt tiếp để sửa.

Đặc điểm của Genspark năm 2025:

- Mỗi ngày có 100 credit miễn phí (trước đó là 200).
- Credit chỉ bị trừ **sau khi task hoàn thành**, không trừ dần trong lúc chạy. Vì vậy có thể tận dụng để chạy một việc dài như tạo cả bộ slide.
- Muốn export slide về máy thì phải lên gói trả phí; trước đây export được thoải mái.

Kết quả trong demo có các slide: kiến trúc kỹ thuật, database schema, tech stack, video storage, feature roadmap, team, risk assessment, và success metrics (số post mỗi user mỗi ngày, daily active user, tỉ lệ phát video thành công 95%, thời gian phản hồi API trung bình 500 ms, 7-day retention 65%). Phần success metrics là góc nhìn của phía business.

Trải nghiệm thực tế không suôn sẻ: Genspark chạy chậm, có lúc treo; ảnh minh hoạ do nó tự sinh khá xấu, thiếu logo; có slide nội dung tràn khung phải chỉnh tay. Từ đó mình rút ra mấy điều:

- Nên dặn trước là không sinh ảnh minh hoạ, và dùng sơ đồ thay cho ảnh.
- Nên cung cấp sẵn tên người trình bày, tên dự án và logo. Trong demo, slide đầu còn nguyên chỗ giữ chỗ "Your name" vì prompt không có các thông tin này.
- Chất lượng slide do AI sinh khá hên xui, trừ khi các bạn đưa cho nó một bộ rule về trình bày.

Các lựa chọn khác để làm slide: Gamma, hoặc tính năng AI trong Google Slides. Theo mình, Genspark làm slide đẹp và "fancy" nhất, kể cả kiểu có animation. Tuy vậy, mình nghĩ các công cụ độc lập dạng này ngày càng khó sống, vì các hãng lớn như Microsoft và Google đã tích hợp tính năng tương tự vào sản phẩm của họ và chất lượng cũng đã ngang ngang nhau. Đây chỉ là nhận định cá nhân, không phải dự báo đã được kiểm chứng.

> **Lưu ý:** Tính đến tháng 11/2026, Genspark vẫn hoạt động. Các bài đánh giá trong năm 2026 phần lớn ghi gói miễn phí ở mức khoảng 100 credit mỗi ngày, nhưng thông tin về việc gói miễn phí có export được slide hay không thì mâu thuẫn nhau, và mình không kiểm chứng được từ trang chính thức. Cách trừ credit sau khi task hoàn thành cũng là hành vi của năm 2025. Các bạn xem trang giá và trang trợ giúp của Genspark trước khi dựa vào những chi tiết này.

---

## Demo 5: Từ plan tổng đến plan frontend

Quay lại Cursor với file plan tổng tải từ Manus.

1. Tạo thư mục `ai-doc` trong project mới, đưa file plan vào và đặt lại tên cho gọn, ví dụ `master-implement-plan.md`.
2. Xoá phần danh sách link tham khảo ở cuối file, để agent không bị loãng hoặc đi đọc các link đó.
3. Cài extension Markdown Preview để đọc file cho dễ. VS Code cũng có sẵn tính năng preview Markdown (`Ctrl+Shift+V`, trên macOS là `Shift+Cmd+V`); Cursor xây trên nền VS Code nên các bạn thử phím tắt này trước khi cài thêm.

**Cảnh báo quan trọng:** đừng lấy nguyên file plan tổng này rồi bảo agent implement. Agent sẽ chạy rất lâu và sai rất nhiều, vì nó không đủ context. File này mang vào chỉ để tổ chức lại.

4. Bước đầu tiên là **tách** file tổng thành plan cho từng phần. Ví dụ tạo plan cho frontend:

   ```text
   Analyze @ai-doc/master-implement-plan.md and create frontend plan
   in React, Vite, Tailwind v3, pnpm, Zustand.
   ```

   Các bạn ghi rõ stack mình muốn. Ở đây Tailwind được chỉ định bản v3 vì năm 2025 agent sinh code với bản v4 chạy không ổn.

5. Xem kết quả.

Trong demo, agent dùng Claude Sonnet 4 không bật thinking và đã sinh ra nhiều hơn mong đợi:

- Plan frontend có sẵn project structure (component UI, form, layout, page, store, schema, service…), tech stack (Vite, pnpm, Tailwind, Zustand, React Router 6) và các phase.
- Nó tự tạo thêm các file khác: một file về tích hợp frontend, một file component library (định nghĩa màu Tailwind, các utility, hàm format ngày tháng…), một file implementation guide.

Vài nhận xét:

- Đây là mức độ agentic của model mạnh: nó tự thấy cần thêm file nào thì tạo thêm. Có những phần hơi lố so với một bản plan, nhưng cũng có lý vì đó là phần khởi tạo ban đầu.
- Nguyên nhân sinh nhiều file nằm ở prompt: prompt viết "create frontend plan" chứ không viết "create a frontend plan **file**" kèm tên file. Nếu ghi rõ tên file, agent chỉ tạo đúng một file. Nếu chỉ nói "plan", nó hiểu là cần nhiều file. Nhiều file plan quá cũng bất lợi cho các bước sau.
- Quy ước đặt tên file agent chọn là camelCase. Nếu các bạn không thích, hãy yêu cầu nó đổi convention (ví dụ dùng dấu gạch ngang) cho hợp dự án.
- Với việc lập plan, nên dùng chế độ **thinking** của model thì kết quả tốt hơn. Demo không bật vì năm 2025 bản thinking trong Cursor tính phí cao hơn, khoảng gấp đôi.

Lần chạy này dùng khoảng 15% context ở bước đầu, tổng cộng khoảng 25% sau khi sinh hết các file.

> **Lưu ý:** Tính đến tháng 11/2026, Tailwind CSS v4 là bản chính (tài liệu chính thức đang ở v4.3). v4 đổi cách cấu hình: dùng `@import "tailwindcss"` và `@theme` ngay trong CSS thay cho các directive `@tailwind` và file `tailwind.config.js`. Model học chủ yếu từ code v3 nên dễ sinh sai với v4, và đó là bối cảnh của lựa chọn v3 trong demo. Với dự án mới hôm nay, các bạn nên dùng v4, trừ khi phải hỗ trợ trình duyệt cũ (v4 yêu cầu Safari 16.4+, Chrome 111+, Firefox 128+). Nếu agent vẫn viết theo kiểu v3, hãy cho nó đọc tài liệu mới; bài 4 hướng dẫn cách làm việc này qua MCP. Về thinking: ở các model Claude hiện hành, thinking thường bật mặc định và được chỉnh bằng mức effort thay vì một công tắc bật tắt; cách hiển thị và tính phí tuỳ từng công cụ.

---

## Demo 6: Chia plan thành task bằng template và workflow

Từ plan, bước tiếp theo là tạo ra các **task** để agent implement từng phần. Đây là cách dùng cơ bản, chỉ dùng thuần AI agent, chưa cài thêm công cụ hỗ trợ lập plan nào.

### Bước 1: Tạo thư mục tasks

Tạo `ai-doc/tasks/`. Thư mục này chứa các file task, mỗi file mô tả một việc cần làm.

### Bước 2: Tạo template cho task

Nguyên tắc chung: **khi các bạn muốn AI phải tuân thủ một cái khung nào đó, hãy tạo template cho nó**. Template đặt trong `ai-doc/templates/`, ví dụ `task-tpl.md`. Template mẫu:

```markdown
# <number>-<task-name>

## Task description
(concise)

## Context
(small context or resources needed for this task)

## Todo
(a todo list in detail, but without code)

## Checklist
(checklist of the task in detail, and some quality checks)

## Rules to implement
(concise)

## Handoff
(handoff note for the next task. Keep it empty at the first time.)
```

Giải thích:

- **Todo không chứa code**, vì chứa code thì file rất dài.
- **Context** có thể chứa một ít context nhỏ riêng cho task đó.
- **Handoff** là ghi chú bàn giao cho task tiếp theo, để một agent khác hoặc một phiên chat khác chạy tiếp thì biết task trước đã làm gì. Lúc mới tạo task thì để trống. Bình thường mình không để phần này trong file task mà để ở một nơi riêng cho các task đang chạy.

### Bước 3: Tạo workflow chia task

Để không phải lặp lại cùng một lời dặn mỗi lần chia task, các bạn viết nó thành một file workflow trong `ai-doc/workflows/`. Workflow mẫu:

```markdown
# Instruction to break down a requirement / project plan into tasks (one or many)

1. Read the requirement / plan carefully.
2. Follow the template in `ai-doc/templates/task-tpl.md` to break down
   the requirement into tasks.
3. Put task files in `ai-doc/tasks/`.
   File name: `<number>-<task-name>.md`
4. Task dependencies (if any): link to the task file.
```

Các bạn có thể thêm bước riêng cho từng loại việc, ví dụ nếu là frontend thì agent cần lưu ý những gì.

**Mẹo đặt tên:** đặt tiền tố loại file lên đầu, ví dụ `wf-break-task.md` thay vì `break-task-wf.md`. Khi gõ `wf` trong ô chat, tất cả workflow sẽ hiện ra ngay.

Những thứ như template và workflow này đều là kỹ thuật prompting, các bạn chưa quen thì nên tập. Viết bằng tiếng Việt cũng được.

### Bước 4: Chạy workflow

Mở một tab chat mới để không dính context cũ, rồi prompt:

```text
Follow @ai-doc/workflows/wf-break-task.md to process @<file plan frontend>
```

### Bước 5: Sửa workflow khi phát hiện thiếu sót

Trong demo, bản workflow đầu tiên quên yêu cầu đánh số thứ tự, nên agent tạo các file task không có số. Cách xử lý:

1. Dừng agent.
2. Sửa file workflow: thêm tiền tố số vào quy tắc đặt tên.
3. Báo cho agent biết:

   ```text
   I updated the workflow. Update how tasks are named.
   ```

Agent đọc lại workflow, hiểu là có thêm tiền tố số, tự sinh lệnh đổi tên các file task đã tạo (1, 2, 3, 4), rồi làm tiếp task thứ 5.

### Kết quả

Từ file plan được đưa vào, agent tạo ra 7 task đúng theo template. Ví dụ task đầu tiên là thiết lập nền tảng cho project, có 10 mục to-do và 11 mục checklist; task thứ hai là hệ thống authentication. Muốn chia tiếp phần còn lại của plan, các bạn prompt "continue" kèm file plan tương ứng.

Nội dung các task trong demo vẫn còn chung chung. Lý do: model không bật thinking, và file đầu vào cũng chỉ chi tiết đến mức đó.

```mermaid
flowchart TB
    R["Nghiên cứu giải pháp<br/>(Manus)"] --> MP["ai-doc/master-implement-plan.md"]
    MP --> FP["Plan theo từng phần<br/>ví dụ plan frontend"]
    TPL["ai-doc/templates/task-tpl.md"] --> WF["ai-doc/workflows/wf-break-task.md"]
    FP --> WF
    WF --> TK["ai-doc/tasks/<br/>1-..., 2-..., 3-..."]
    TK --> IM["Implement từng task<br/>(bài sau)"]
```

Đây là cách mình triển khai một dự án không có nhiều ràng buộc. Khi còn trong giai đoạn tập, các bạn chỉ cần dùng AI theo cách này là đủ, không cần cài thêm phần mềm nào. Mọi thứ đều đơn giản, dễ quản lý, và các bạn tự chỉnh sửa dần lên. Mình khuyên chưa nên dùng các bộ công cụ bên ngoài, vì sẽ khó kiểm soát.

> **Lưu ý:** Tính đến tháng 11/2026, nhiều agent có sẵn plan mode và danh sách to-do trong phiên làm việc, ví dụ plan mode của Claude Code. Các tính năng đó tiện cho một phiên, còn file task trong `ai-doc/tasks/` vẫn có giá trị riêng: nằm trong Git, đọc được bằng mọi công cụ, và giữ được phần handoff giữa các phiên.

---

## Toàn cảnh thư mục ai-doc

Gom lại những gì đã xuất hiện trong bài, thư mục `ai-doc` có dạng như sau. Tên file là ví dụ, các bạn đặt theo ý mình.

```text
ai-doc/
├── master-context.md               # kiến trúc, layer, convention, rule, snippet
├── component-implement-context.md  # rule khi implement component (frontend)
├── master-implement-plan.md        # plan tổng của dự án mới
├── templates/
│   ├── master-form.md              # form mẫu với các input đặc thù
│   └── task-tpl.md                 # khung của một file task
├── workflows/
│   └── wf-break-task.md            # hướng dẫn chia plan thành task
└── tasks/
    ├── 1-<task-name>.md
    └── 2-<task-name>.md
```

| Loại file | Dùng khi nào | Ai tạo |
|---|---|---|
| Master context | Mỗi lần implement module hoặc tính năng mới | AI phân tích từ module mẫu, các bạn kiểm tra và bảo trì |
| Context theo chủ đề (component, API…) | Khi task đụng tới chủ đề đó | Gõ tay hoặc nhờ AI, dựa trên code thật |
| Template | Khi muốn AI sinh ra thứ gì đó theo một khung cố định | Các bạn |
| Workflow | Khi một chuỗi chỉ dẫn được lặp lại nhiều lần | Các bạn |
| Task | Đầu vào cho từng lần implement | AI sinh theo workflow và template |

---

## Lỗi thường gặp và mẹo

- **Prompt làm tính năng khi chưa có context.** Agent sẽ đọc full rất nhiều file. Với project lớn, context có thể mất 40–50% trước khi sinh code.
- **Ngồi prompt liên tục trong một chat để sửa lỗi.** Đây là cách nhanh nhất để gặp ba triệu chứng: nhầm stack, lặp giải pháp cũ, quên yêu cầu. Hãy cho agent summary, hoặc mở chat mới với context sạch.
- **Không tách chat giữa việc phân tích và việc implement.** Sau khi tạo master context, mở chat mới rồi mới implement. Ngược lại, khi chỉ sửa một chỗ nhỏ và cập nhật master context ngay sau đó thì cứ giữ chat hiện tại.
- **Cho agent analyze toàn bộ một codebase lớn.** Chỉ chọn module tốt nhất làm mẫu. Nếu buộc phải phân tích phần lớn và nằm rải rác, xem câu hỏi về model 1 triệu token ở phần dưới.
- **Master context quá dài hoặc thiếu snippet.** File này được kèm vào mỗi task nên phải ngắn. Nhưng thiếu snippet thì agent biết "phải làm gì" mà không biết "làm như thế nào".
- **Tạo master context một lần rồi bỏ đó.** Mỗi lần agent làm sai một chi tiết, hãy sửa code và cập nhật file.
- **Dùng master context cho việc sửa code.** Nó dành cho việc implement module hoặc tính năng mới.
- **Dồn mọi thứ vào một file.** Chia theo chủ đề và viết rule có điều kiện ("nếu sinh form thì đọc file X") để agent chỉ nạp khi cần.
- **Cho agent đọc source backend để biết API.** Dùng file OpenAPI đã chia nhỏ theo path.
- **Đưa nguyên file plan tổng cho agent implement.** Agent không đủ context, chạy rất lâu và sai nhiều. Hãy tách plan, rồi chia task.
- **Prompt tạo file mà không ghi tên file.** Agent mạnh sẽ tự tạo nhiều file. Muốn đúng một file thì ghi rõ tên.
- **Quên quy tắc đặt tên trong workflow.** Sửa workflow rồi báo agent cập nhật; nó sẽ tự đổi tên các file đã tạo.
- **Luôn có Git trước khi cho agent chạy.** Thử xong không ưng thì bỏ thay đổi và quay lại trạng thái cũ.
- **Kiểm tra đường dẫn do công cụ tự gợi ý.** Khi gõ rule, autocomplete có thể tự chế ra đường dẫn tới file không tồn tại.
- **Coi file ignore là lớp bảo mật.** File ignore giúp tiết kiệm context và giảm rủi ro, nhưng agent chạy lệnh trong terminal vẫn có thể đọc được file. Secret thật không nên nằm trong thư mục làm việc của agent.
- **Dùng thinking mode khi lập plan và chia task.** Kết quả ở chế độ không thinking thường chung chung hơn.

---

## Câu hỏi thường gặp

**Tính năng có nhiều screen, mỗi screen nhiều form, mỗi form nhiều input có yêu cầu riêng. Nên chia cấu trúc context thế nào?**
Ngoài master context về kiến trúc, tạo một file context hoặc rule riêng cho việc implement component, và một thư mục template chứa form mẫu với các input đặc thù. Trong file context, viết rule có điều kiện: nếu sinh form thì làm theo file template. Agent chỉ đọc template khi task đụng tới form, nên không phải nạp hết mọi thứ vào context.

**Project frontend có component nằm rải rác, vừa ở thư mục component chung vừa ở trong từng feature module. Analyze thư mục chung thì thiếu các component bên trong. Làm sao tạo được file context đầy đủ?**
Dùng một model có context window lớn. Năm 2025, lựa chọn phù hợp là Gemini 2.5 Pro với 1 triệu token context, dùng qua Google AI Studio hoặc Gemini CLI để có đủ context đó (trong Cursor lúc ấy model này chỉ được khoảng 200k). Cho nó analyze theo đúng quy trình ở trên để tạo file. File sinh ra có thể còn thiếu chỗ này chỗ kia, nhưng cần có bản cơ bản trước, rồi dùng và cập nhật dần. Cũng không cần quá lo: file context chỉ là thứ hỗ trợ. Khi cần, agent vẫn tự đi đọc source code. File giúp nó biết nên đọc ở đâu, thay vì list file ra rồi đọc lung tung.

> **Lưu ý:** Tính đến tháng 11/2026, Gemini 2.5 Pro đã bị Google đưa vào diện deprecated: không còn chọn được trong Google AI Studio, và theo trang model của Google, từ 1/12/2026 các request tới `gemini-2.5-pro` sẽ được chuyển sang một model khác. Bù lại, context window 1 triệu token không còn hiếm: dòng Gemini 4 và phần lớn model Claude hiện hành đều có 1M, nên các bạn có thể làm bước phân tích này bằng model 1M mà công cụ của mình cung cấp. Hai lưu ý vẫn còn nguyên: nạp cả codebase thì tốn tiền hơn, và context càng dài model càng dễ bỏ sót, nên hãy đọc kỹ file sinh ra.

**Làm sao biết cách tổ chức context của mình đang hiệu quả, có giảm được lượng token trong context window không?**
Không cần đo cầu kỳ. Theo dõi chỉ số phần trăm context của công cụ. Nếu mới sinh code xong, chưa test gì mà đã lên 70–80% thì đang tiêu thụ quá nhiều, cần ghi lại những thứ quan trọng vào file context để lần sau agent không phải tìm hiểu lại.

**Công cụ đã tự động tóm tắt context khi gần đầy, vậy có cần master context nữa không?**
Vẫn cần. Tóm tắt tự động làm context ngắn lại nhưng đánh đổi bằng việc mất chi tiết, nhất là các code snippet. Agent còn nhớ "phải làm gì" nhưng không còn thông tin "làm như thế nào". Master context nằm trong file nên không bị mất.

**Có nên lấy các bộ rule có sẵn trên mạng về dùng không?**
Không nên lấy về dùng ngay. Các bộ rule đó là best practice chung, thường nhắc tới những thứ dự án của các bạn không có. Rule nên được lập từ chính source code của các bạn và bồi đắp dần mỗi khi agent làm sai; bộ rule có sẵn chỉ nên là tài liệu tham khảo hoặc bản nháp để sửa dần.

**Có cần Cursor mới làm được cách này không?**
Không. Toàn bộ cách làm chỉ dựa trên file Markdown trong thư mục `ai-doc` và các câu prompt "follow file này". Cursor có cơ chế rule riêng (học ở một bài sau), nhưng cách dùng `ai-doc` chạy được với Claude Code, Gemini, Codex hay bất kỳ agent nào.

**Slide do AI sinh bị tràn nội dung ra ngoài khung, phải ngồi chỉnh thủ công. Có cách nào không?**
Chất lượng slide do AI sinh khá hên xui. Muốn ổn định hơn thì phải đưa cho nó một bộ rule về trình bày.

**Nếu mình tự build một chatbot AI public cho user dùng, user cứ prompt thì có tốn token LLM của mình không?**
Có. Khi hệ thống của các bạn cầm API key để gọi LLM thì các bạn chắc chắn chịu phí, không có cách nào chặn hết. Ngoại lệ duy nhất là để user tự nhập API key của họ, nhưng ít ai làm vậy. Để giảm chi phí: giữ system prompt ngắn gọn, đúng mục đích phục vụ, và dùng model giá rẻ. Ví dụ với giá năm 2025: DeepSeek là model rẻ, còn GPT-5 (1,25 USD cho một triệu token đầu vào và 10 USD cho một triệu token đầu ra) và Claude Sonnet 4 (3 và 15 USD) đều đắt hơn DeepSeek nhiều lần, dù GPT-5 rẻ hơn Sonnet 4. Với chatbot đơn giản, các bạn nên chọn model rẻ.

Các bạn không tránh được việc trả tiền, nhưng giới hạn được số tiền: bắt đăng nhập, đặt rate limit và hạn mức theo từng user, giới hạn độ dài câu hỏi và số token đầu ra, đặt hạn mức chi tiêu ở phía nhà cung cấp, và bật prompt caching cho phần system prompt lặp lại (bài 2).

> **Lưu ý:** Tính đến tháng 11/2026, giá đã đổi nhiều. Theo bảng giá chính thức, DeepSeek bản Flash ở mức 0,15–0,30 USD đầu vào và 0,60–1,20 USD đầu ra cho một triệu token, tuỳ giờ cao điểm. Phía Claude, theo bảng model hiện hành của Anthropic: Haiku 5.5 là 0,10 và 0,50 USD (với prompt đến 100k token), Sonnet 5.5 là 2 và 10 USD, Opus 5.5 là 4 và 20 USD. Claude Sonnet 4 và Opus 4 đã ngừng phục vụ từ 15/6/2026. Trước khi chọn model cho sản phẩm, các bạn xem lại bảng giá hiện hành của từng nhà cung cấp.

---

## Bài tập thực hành

Các bài tập dùng một source code bất kỳ của các bạn và một AI agent bất kỳ. Trước mỗi bài, hãy commit trạng thái hiện tại bằng Git để bỏ kết quả đi khi cần.

1. **Đo context khi chưa có gì.** Tạo file ignore cho project (với Cursor là `.cursorignore`). Mở chat mới, prompt một tính năng ngắn kiểu "Implement a new module for …" và để agent chạy đến khi bắt đầu sinh code thì dừng. Ghi lại: agent đã đọc những file nào, chỉ số context là bao nhiêu phần trăm. Sau đó bỏ toàn bộ thay đổi bằng Git.
2. **Tạo master context và đo lại.** Chọn module tốt nhất của project, dùng prompt ở Demo 1 để sinh `ai-doc/master-context.md`, bổ sung phần dùng chung và snippet. Đếm số token của file. Mở chat mới, prompt "Follow @ai-doc/master-context.md. Implement a new module for …" với cùng tính năng ở bài 1. So sánh số file agent đọc và chỉ số context với kết quả bài 1.
3. **Bảo trì một vòng.** Đọc kỹ module vừa sinh ở bài 2 và tìm ít nhất một chỗ lệch so với module mẫu (đặt tên, khai báo lỗi, cách inject…). Prompt để agent sửa code và cập nhật master context. Kiểm tra lại bằng cách mở chat mới và cho implement một module khác: chỗ lệch đó còn lặp lại không?
4. **Rule có điều kiện.** Chọn một loại việc lặp lại trong project của các bạn (form, bảng dữ liệu, gọi API…). Tạo một file template trong `ai-doc/templates/` và thêm vào file context một rule dạng "If you generate …, follow …". Prompt một task có đụng tới loại việc đó và một task không đụng tới, rồi quan sát agent có đọc template đúng lúc hay không.
5. **Từ plan đến task.** Viết (hoặc nhờ AI viết) một plan ngắn khoảng một trang cho một tính năng. Tạo `ai-doc/templates/task-tpl.md` và `ai-doc/workflows/wf-break-task.md` theo Demo 6, rồi cho agent chia plan thành task trong một chat mới. Kiểm tra: tên file có đánh số không, phần Todo có lẫn code không, phần Handoff có để trống không. Nếu sai, sửa workflow chứ không sửa tay từng file task.

---

## Tóm tắt

- **Context window** là không gian có giới hạn, chứa system prompt (khoảng 3k–12k token, không đụng được), prompt của các bạn, kết quả tool và code sinh ra. Phần tốn nhất là kết quả tool, nhất là lần đầu agent đọc full file.
- Khi context đầy, model yếu đi và nhầm lẫn: **sai stack, lặp giải pháp cũ, quên yêu cầu**. Khi hết chỗ, công cụ phải cắt hoặc tóm tắt phần cũ, nên chi tiết ở đầu cuộc hội thoại bị mất (hình ảnh "cửa sổ trượt" là cách hình dung đơn giản hoá của việc này).
- **Context engineering** là các kỹ thuật quản lý context sao cho **ngắn gọn, đúng, đủ**, không dư thừa.
- **File ignore** (với Cursor là `.cursorignore`): chặn file sinh tự động và file `.env`.
- **Master context** (`ai-doc/master-context.md`): cho AI phân tích một module mẫu tốt, ghi lại project structure, architecture và layer, convention và pattern, rule, kèm snippet. Trong demo file dài khoảng 2,7k token.
- Quy trình: dọn context → prompt phân tích → bổ sung phần thiếu (shared) → mở chat mới → "Follow master context, implement…" → đọc kỹ kết quả → sai thì sửa code và **cập nhật master context**.
- **Prompt summary** ("đã làm gì, chưa làm gì, issue gì") đưa thông tin quan trọng về phần mới nhất của context. Tự động tóm tắt của công cụ không thay được master context vì làm mất chi tiết.
- **Chia nhỏ và nạp khi cần:** file context theo chủ đề, thư mục template, rule có điều kiện; với API thì dùng OpenAPI chia nhỏ theo path, không đọc source backend.
- **Hai nguyên tắc về rule:** không dùng rule có sẵn của người khác; không để AI sinh rule khống từ internet. Rule phải lập từ source code của chính các bạn.
- **Dự án mới:** nghiên cứu giải pháp (Manus) → plan tổng dạng Markdown → đưa vào `ai-doc` → tách plan theo từng phần → dùng **template** và **workflow** để chia thành các file **task** có đánh số. Không đưa nguyên plan tổng cho agent implement.
- Mọi thứ nằm trong thư mục **`ai-doc`**, dùng được với bất kỳ AI agent nào, không cần cài thêm phần mềm.
- Ngày nay master context thường được nối vào các file chuẩn mà agent tự đọc, như `AGENTS.md` hoặc `CLAUDE.md`; nguyên tắc viết và bảo trì thì không đổi.
- Bài tiếp theo giới thiệu **MCP**, cách nối AI coding agent với tài liệu, database và công cụ bên ngoài, tức là thêm một nguồn context nữa mà các bạn cần quản lý.

---

[← Bài trước](02-ai-agent-cho-lap-trinh.md) · [Mục lục](README.md) · [Bài tiếp →](04-mcp-va-demo.md)
