# Bài 3: Context engineering cho dự án — master context, thư mục ai-doc và chia task

[← Bài trước](02-coding-agent-va-cach-giao-viec.md) · [Mục lục](README.md) · [Bài tiếp →](04-mcp-noi-agent-voi-cong-cu.md)

Ở bài trước, các bạn đã thấy coding agent làm việc theo vòng lặp và đã giao cho nó những việc đầu tiên. Bài này bắt đầu chủ đề quan trọng nhất khi dùng agent cho dự án thật: **context**. Câu hỏi đặt ra là: với một source code đã có sẵn, làm sao để khi các bạn giao việc, agent hiểu đúng dự án và viết được một module khác, một chức năng khác, mà vẫn giữ đúng kiến trúc và quy ước đang có. Câu trả lời ở mức nền tảng gồm hai việc: không để agent đọc quá nhiều thứ không cần thiết, và tạo một nơi để agent hiểu dự án nhanh hơn. Nơi đó gọi là **master context**, và các bạn sẽ đặt nó vào đúng những file mà agent tự nạp ở đầu mỗi phiên. Nửa sau của bài áp dụng cùng tư duy cho một dự án mới hoàn toàn: nghiên cứu giải pháp, lập plan, rồi chia plan thành các task nhỏ.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Dự án mẫu dùng trong bài](#dự-án-mẫu-dùng-trong-bài)
- [Chặn những file agent không cần đọc](#chặn-những-file-agent-không-cần-đọc)
- [Thử giao việc khi chưa có context](#thử-giao-việc-khi-chưa-có-context)
- [Context window khi agent làm việc](#context-window-khi-agent-làm-việc)
- [Context engineering là gì](#context-engineering-là-gì)
- [Master context nằm ở đâu: các file agent tự nạp](#master-context-nằm-ở-đâu-các-file-agent-tự-nạp)
- [Demo 1: Tạo master context cho dự án có sẵn](#demo-1-tạo-master-context-cho-dự-án-có-sẵn)
- [Demo 2: Implement module mới theo master context](#demo-2-implement-module-mới-theo-master-context)
- [Bảo trì master context khi agent làm sai](#bảo-trì-master-context-khi-agent-làm-sai)
- [Giữ context gọn trong một phiên dài](#giữ-context-gọn-trong-một-phiên-dài)
- [Chia nhỏ context và nạp theo nhu cầu](#chia-nhỏ-context-và-nạp-theo-nhu-cầu)
- [Hai nguyên tắc khi viết master context và rule](#hai-nguyên-tắc-khi-viết-master-context-và-rule)
- [Demo 3: Nghiên cứu giải pháp cho dự án mới](#demo-3-nghiên-cứu-giải-pháp-cho-dự-án-mới)
- [Demo 4: Làm slide roadmap từ file plan](#demo-4-làm-slide-roadmap-từ-file-plan)
- [Demo 5: Từ plan tổng đến plan frontend](#demo-5-từ-plan-tổng-đến-plan-frontend)
- [Demo 6: Chia plan thành task bằng template và workflow](#demo-6-chia-plan-thành-task-bằng-template-và-workflow)
- [Toàn cảnh thư mục ai-doc](#toàn-cảnh-thư-mục-ai-doc)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu context window của một coding agent chứa những gì (phần nạp sẵn, prompt của các bạn, kết quả tool, code sinh ra) và vì sao nó đầy rất nhanh.
- Nhận ra các triệu chứng khi context quá tải: nhầm stack, lặp lại giải pháp cũ, quên yêu cầu.
- Biết **context engineering** nhắm tới điều gì: context ngắn gọn, đúng và đủ.
- Tạo được **master context** cho một dự án có sẵn, đặt nó vào `AGENTS.md` hoặc `CLAUDE.md` để agent tự nạp, dùng nó để implement module mới, và biết cách bảo trì nó.
- Biết tổ chức thư mục `ai-doc` (master context chi tiết, template, workflow, task) và nguyên tắc nạp context theo nhu cầu.
- Biết quy trình cơ bản cho dự án mới: nghiên cứu giải pháp, lập plan, tách plan theo từng phần, rồi chia thành task theo template.

## Chuẩn bị

- Kiến thức của hai bài trước: token và context window ở [Bài 1](01-llm-va-prompting-co-ban.md), vòng lặp agent và các thói quen cơ bản (Git, hội thoại mới cho việc mới) ở [Bài 2](02-coding-agent-va-cach-giao-viec.md).
- Một coding agent bất kỳ. Các ví dụ trong bài nêu cụ thể cách làm với **Cursor**, **Claude Code** và **Codex**, nhưng toàn bộ kỹ thuật chỉ dựa trên file Markdown nên dùng được ở công cụ khác.
- Một source code để thực hành. Dự án mẫu của bài là một backend NestJS; các bạn có thể dùng bất kỳ source code nào của mình.
- Git trong project, để lưu trạng thái trước khi cho agent chạy thử và bỏ kết quả đi khi cần.
- Tuỳ chọn cho nửa sau của bài: tài khoản một công cụ nghiên cứu (ví dụ [Manus](https://manus.im/) hoặc Research mode của Perplexity đã dùng ở Bài 1) và một công cụ làm slide (ví dụ [Gamma](https://gamma.app/)). Không có tài khoản, các bạn vẫn làm được Demo 5 và Demo 6 với một file plan Markdown tự viết hoặc nhờ chatbot viết.

---

## Dự án mẫu dùng trong bài

Dự án mẫu là một backend vừa đủ nhỏ để demo. Project viết bằng **NestJS**, đã có sẵn một module `todo` và được tổ chức như sau:

- **Modular:** code chia theo module.
- **Clean architecture:** mỗi module chia thành các tầng.
- **CQRS:** trong tầng service, phần query và phần command được tách riêng, không gộp chung vào một lớp.
- **Phần shared:** domain dùng chung, DTO dùng chung, filter, interceptor của NestJS, và các module dùng chung. Ví dụ kết nối database được chia sẻ qua một module, không dùng biến connection kiểu singleton.
- **Xử lý lỗi:** có sẵn một bộ xử lý lỗi dùng factory method, kế thừa `HttpException` của NestJS. Các lỗi chung, hay gặp được khai báo sẵn để tái sử dụng.
- **Dependency injection:** repository được inject qua constructor dưới dạng interface.
- Toàn bộ config được dồn về một chỗ, nơi load biến môi trường rồi validate.

Nếu chưa có repo để luyện, dùng một thư mục Git rỗng và giao cho agent yêu cầu sau. Bước chuẩn bị chỉ tạo module mẫu. Module mới sẽ là bài kiểm tra xem chỉ dẫn do các bạn viết có đủ rõ hay chưa.

```text
Dựng một backend NestJS nhỏ cho danh sách việc cần làm. Chỉ tạo module todo.
Tách controller, service và repository. Dùng injection token cho repository
và một bản lưu trong bộ nhớ để chạy được trên máy. Tách thao tác tạo todo
và lấy danh sách thành hai handler. Viết một test tạo todo rồi đọc lại.
Ghi lệnh chạy test và khởi động server vào README. Dừng sau khi test qua.
```

Chạy lại lệnh test, mở một lượt tạo todo từ controller đến repository rồi commit phiên bản này. Nếu repo của các bạn dùng tên tầng hoặc cách xử lý lỗi khác ví dụ trong bài, hãy viết master context theo code vừa kiểm tra.

Điểm cần chú ý không nằm ở NestJS mà ở lời khuyên đi kèm:

> Nếu các bạn định dùng AI cho một dự án đang chạy, hãy có ít nhất một module hoặc một chức năng được làm mẫu thật tốt.

Agent sẽ học theo mẫu đó. Mẫu càng chuẩn thì những phần agent viết sau càng dễ đúng.

---

## Chặn những file agent không cần đọc

Việc đầu tiên, trước cả khi prompt, là khai báo những gì agent không nên đọc. Có hai nhóm:

- Các thư mục và file sinh ra tự động, thư viện cài về. Chúng rất nhiều, đọc vào chỉ tốn token.
- Các file biến môi trường `.env` và những nơi chứa thông tin nhạy cảm.

Mỗi công cụ có cơ chế riêng. Hai ví dụ:

**Cursor** dùng file `.cursorignore` ở thư mục gốc, cú pháp giống `.gitignore`. Cursor đã tự bỏ qua những gì có trong `.gitignore` và một danh sách mặc định (gồm `.env*`, các file lock, `node_modules/`, `.git/`, file nhị phân và media), nên `.cursorignore` chủ yếu dùng để chặn thêm những thứ riêng của dự án:

```gitignore
# Thư viện và file sinh tự động
dist/
coverage/
*.log

# Dữ liệu và tài liệu nội bộ agent không cần
fixtures/large/
secrets/
```

**Claude Code** dùng deny rule cho tool `Read` trong file `.claude/settings.json` của project:

```json
{
  "permissions": {
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)"
    ]
  }
}
```

Với công cụ khác, các bạn tìm mục "ignore files" hoặc "permissions" trong tài liệu của công cụ đó. Tài liệu tham khảo: [Ignore files của Cursor](https://cursor.com/docs/context/ignore-files), [Configure permissions của Claude Code](https://code.claude.com/docs/en/permissions).

> **Lưu ý:** File ignore và deny rule không phải lớp bảo mật tuyệt đối. Tài liệu của Cursor ghi rõ lệnh chạy trong terminal và tool của MCP server không bị `.cursorignore` chặn. Tài liệu của Claude Code cũng ghi deny rule chỉ áp dụng cho các tool đọc file và những lệnh shell nó nhận diện được; một script Python hay Node tự mở file thì không bị chặn. Ngoài ra, Claude Code không đọc file `.claudeignore`, nên đừng đặt hy vọng vào tên file đó. Secret thật không nên nằm ở nơi agent có thể chạy lệnh.

---

## Thử giao việc khi chưa có context

Để thấy vấn đề, các bạn hãy thử cho agent làm một tính năng mà không chuẩn bị gì.

1. Commit trạng thái hiện tại bằng Git, để thử xong có thể bỏ toàn bộ thay đổi.
2. Mở một hội thoại mới và nhập một prompt ngắn:

   ```text
   Implement a new module for user. CRUD API.
   ```

3. Quan sát agent chạy, và để ý chỉ số context của công cụ (nhiều editor hiển thị nó ngay cạnh khung chat; Claude Code có lệnh `/context`).
4. Khi agent bắt đầu sinh code thì dừng lại, ghi lại số file nó đã đọc và mức context đã dùng, rồi bỏ thay đổi bằng Git.

Điều các bạn sẽ thấy: agent đi đọc gần hết các file của module `todo` và phần shared, và ở lần đầu nó thường **đọc full từng file**. Sau đó nó mới bắt đầu tạo error, entity và các file khác. Với model mạnh và source code nhỏ, kết quả vẫn khá đúng hướng, nhưng context đã tăng đáng kể trước khi có dòng code nào.

Với project nhỏ thì chưa sao. Với project thật, mỗi file dài hơn nhiều và số file cũng nhiều hơn, nên cách làm này tốn context và không ổn định: mỗi phiên agent lại tự tìm hiểu từ đầu, và mỗi lần nó có thể rút ra một kết luận hơi khác. Từ đó có hai yêu cầu, cũng là trọng tâm của bài:

- Có cách để agent **không đọc quá nhiều file không cần thiết**.
- Có **một nơi để agent hiểu project nhanh hơn**.

---

## Context window khi agent làm việc

Hãy hình dung context window là một khoảng không gian có giới hạn. Mọi thứ agent làm đều chiếm chỗ trong khoảng này.

```mermaid
flowchart LR
    SP["Phần nạp sẵn<br/>system prompt, tool,<br/>file chỉ dẫn của dự án"] --> UP["Prompt của các bạn<br/>thường chỉ vài chục token"]
    UP --> TL["Kết quả tool<br/>list, read file, search, chạy lệnh"]
    TL --> OUT["Token output<br/>phân tích và code sinh ra"]
    OUT --> FREE["Phần còn trống"]
    style SP fill:#ffc9c9,stroke:#333
    style UP fill:#a5d8ff,stroke:#333
    style TL fill:#ffec99,stroke:#333
    style OUT fill:#b2f2bb,stroke:#333
    style FREE fill:none,stroke:#333,stroke-dasharray: 4 3
```

| Thành phần | Ai kiểm soát | Đặc điểm |
|---|---|---|
| System prompt và định nghĩa tool | Nhà làm công cụ | Các bạn không sửa được. Có mặt ở mọi phiên |
| File chỉ dẫn của dự án (`AGENTS.md`, `CLAUDE.md`, rule) | Các bạn | Cũng có mặt ở mọi phiên, nên đây là chỗ các bạn tác động được nhiều nhất |
| Danh sách tool của MCP server, mô tả skill | Các bạn (qua việc cài gì) | Cài càng nhiều, phần nạp sẵn càng lớn ([Bài 4](04-mcp-noi-agent-voi-cong-cu.md), [Bài 8](08-claude-code-skills-subagent-hooks.md)) |
| Prompt của các bạn | Các bạn | Rất ít, trừ khi viết dài |
| Kết quả tool | Agent tự quyết định gọi | Phần tốn nhất. Mỗi lần đọc file, search, chạy test đều đổ thêm token |
| Token output | Model sinh ra | Phân tích, code, bản tóm tắt thay đổi |

Để có một mốc cụ thể, các bạn xem ví dụ minh hoạ trong trang [Explore the context window](https://code.claude.com/docs/en/context-window) của tài liệu Claude Code. Trong phiên ví dụ đó, trước khi người dùng gõ chữ nào, context đã có: system prompt 4.200 token, auto memory 680, thông tin môi trường 280, tên các tool MCP 120, mô tả skill 450, `CLAUDE.md` cá nhân 320 và `CLAUDE.md` của project 1.800. Cộng lại là 7.850 token. Prompt đầu tiên chỉ có 45 token, còn bốn lần đọc file ngay sau đó tốn 2.400 + 1.100 + 1.800 + 1.600 = 6.900 token. Tài liệu ghi rõ đây là số minh hoạ, nhưng tỉ lệ thì đúng với thực tế: prompt của các bạn gần như không đáng kể so với kết quả tool.

Về giới hạn: bảng model của Anthropic ghi cả bốn model Claude hiện hành (Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5) đều có context window 1M token, và trang model của Google ghi dòng Gemini 4 cũng 1M. Con số áp dụng cho các bạn còn tuỳ công cụ và gói đang dùng, nên cách chắc nhất là nhìn chỉ số mà công cụ hiển thị. Nguồn: [Models overview của Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview), [trang model của Gemini](https://ai.google.dev/gemini-api/docs/models).

> **Lưu ý:** Cửa sổ 1M token không có nghĩa là cứ đổ thoải mái. Token đầu vào nhiều hơn thì mỗi lượt tốn tiền và chậm hơn, vì toàn bộ lịch sử được gửi lại ở mỗi lượt ([Bài 2](02-coding-agent-va-cach-giao-viec.md) đã nói về prompt caching). Và chất lượng suy giảm khi context dài vẫn xảy ra dù cửa sổ rộng đến đâu, như phần ngay dưới đây.

### Khi context đầy thì chuyện gì xảy ra

Có hai vấn đề tách biệt:

- Không gian còn lại ít dần, đến lúc công cụ phải làm gọn lịch sử.
- Model làm việc kém đi khi context dài, ngay cả khi vẫn còn chỗ.

Vấn đề thứ hai đã được đo đạc chứ không chỉ là cảm nhận. Báo cáo [Context Rot](https://research.trychroma.com/context-rot) của Chroma thử 18 model và thấy kết quả kém ổn định dần khi đầu vào dài ra, kể cả với bài toán đơn giản. Anthropic cũng dùng thuật ngữ "context rot" và ví context như một ngân sách chú ý có hạn.

Các triệu chứng quen thuộc, đặc biệt với những ai ngồi prompt liên tục trong một hội thoại (thấy lỗi lại prompt tiếp để sửa, cứ thế mãi):

1. **Làm sai stack:** project đang là TypeScript, agent lại viết sang JavaScript.
2. **Lặp lại giải pháp cũ:** các bạn đã nói cách đó sai, agent thử hai ba cách khác rồi lại vòng về đúng cách cũ.
3. **Quên yêu cầu:** bảo làm một việc, làm một lúc thì agent quên luôn, vì nó đã đi quá xa.

### Công cụ làm gọn lịch sử như thế nào

Bản thân model không tự quên. Mỗi lượt, công cụ gửi lại toàn bộ lịch sử hội thoại cho model, và nếu lịch sử vượt giới hạn thì request không chạy được. Vì vậy chính công cụ phải làm gọn lịch sử trước khi gửi, thường bằng cách tóm tắt phần cũ thành một đoạn ngắn. Claude Code gọi việc này là compaction, Cursor gọi là summarization.

```mermaid
flowchart TB
    subgraph T1["Trước khi làm gọn"]
        A1["Phần nạp sẵn"] --> A2["Yêu cầu ban đầu"] --> A3["Nhiều lượt đọc file"] --> A4["Sinh code, sửa lỗi"]
    end
    subgraph T2["Sau khi làm gọn"]
        B1["Phần nạp sẵn<br/>nạp lại nguyên văn từ file"] --> B2["Bản tóm tắt hội thoại<br/>mất chi tiết"] --> B3["Các lượt mới"]
    end
    T1 --> T2
    style B2 fill:#eee,stroke:#999,stroke-dasharray: 4 3
```

Hệ quả với các bạn: chi tiết ở phần đầu hội thoại không còn nguyên vẹn. Bản tóm tắt có thể còn ghi "lỗi phải khai báo riêng rồi dùng lại", nhưng khai báo như thế nào, dùng thư viện gì thì không còn, vì những thứ đó nằm trong code snippet và snippet thì đã mất khi tóm tắt.

Ngược lại, những gì nằm trong file chỉ dẫn của dự án thì bền hơn. Tài liệu Claude Code liệt kê rõ: sau compaction, system prompt vẫn áp dụng và `CLAUDE.md` ở gốc project được nạp lại nguyên văn từ đĩa, còn lịch sử hội thoại thì bị thay bằng bản tóm tắt. Đây là lý do kỹ thuật đứng sau toàn bộ bài này: **chỉ dẫn nằm trong file bền hơn chỉ dẫn nằm trong hội thoại**.

---

## Context engineering là gì

Ở Bài 1, các bạn học cách viết prompt, tức cách ra lệnh cho AI sao cho rõ và hiệu quả. Trong môi trường agent có thêm một yếu tố: agent chạy theo vòng lặp giữa LLM và các tool, và mỗi vòng lại đổ thêm token vào context.

```mermaid
flowchart LR
    U["Prompt của các bạn"] --> L["LLM"]
    L -->|"cần thêm thông tin"| T["Tool: đọc file, search, chạy lệnh"]
    T -->|"kết quả đổ vào context"| L
    L -->|"đã đủ thông tin"| C["Thiết kế và viết code"]
```

Vì vậy các bạn phải để ý và quản lý context. Toàn bộ các kỹ thuật để làm việc này được gọi là **context engineering**. Nó không có gì ghê gớm. Mục tiêu của nó là:

> Context phải **ngắn gọn**, phải **đúng**, phải **đủ** những thứ cần thiết nhất để làm task, và không chứa những thứ dư thừa.

Bài [Context Engineering for Agents](https://www.langchain.com/blog/context-engineering-for-agents) trên blog của LangChain gom các kỹ thuật thành bốn nhóm. Các bạn có thể dùng bốn nhóm này làm khung để xếp những gì học trong bài:

| Nhóm | Ý nghĩa | Kỹ thuật tương ứng trong bài này |
|---|---|---|
| Write | Ghi thông tin ra ngoài hội thoại để dùng lại | `AGENTS.md`, master context, thư mục `ai-doc`, file task, file ghi chú |
| Select | Chỉ đưa vào context thứ cần cho bước hiện tại | File ignore, con trỏ có điều kiện tới template, OpenAPI chia nhỏ |
| Compress | Nén lịch sử dài thành bản ngắn | Prompt summary, lệnh tóm tắt của công cụ |
| Isolate | Tách việc ra các context riêng | Hội thoại mới cho từng việc, chia plan thành task |

Một bài đọc thêm khác là [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) của Anthropic.

Cách đơn giản nhất, cũng là nội dung chính của bài: mỗi lần giao việc, agent nên có sẵn một thứ để dựa theo và hiểu dự án nhanh hơn. Thứ đó là **master context**.

---

## Master context nằm ở đâu: các file agent tự nạp

**Master context** là bản mô tả ngắn gọn về dự án, viết cho agent đọc: project structure, kiến trúc và các tầng, convention, rule khi implement, kèm vài code snippet mẫu. Nó trả lời câu hỏi "ở dự án này, một module mới phải được viết như thế nào".

Các bạn không cần nghĩ ra một cơ chế riêng để đưa nó vào context. Các coding agent hiện hành đều tự nạp một số file chỉ dẫn ở đầu mỗi phiên, và master context chính là nội dung dành cho các file đó.

| File | Công cụ đọc | Cách nạp |
|---|---|---|
| `AGENTS.md` | Định dạng mở, do Agentic AI Foundation thuộc Linux Foundation quản lý. Trang [agents.md](https://agents.md/) liệt kê Codex, Cursor, GitHub Copilot coding agent, VS Code, Zed, Devin, Jules, opencode và nhiều công cụ khác | Tự nạp ở đầu phiên. Là Markdown thuần, không có trường bắt buộc. Có thể đặt thêm trong thư mục con; file gần với chỗ đang làm việc nhất được ưu tiên |
| `CLAUDE.md` | Claude Code | Tự nạp ở đầu phiên. Lệnh `/init` cho Claude phân tích codebase và sinh bản đầu tiên. Hỗ trợ import file khác bằng cú pháp `@đường/dẫn` |
| Rule của editor | Ví dụ Cursor: các file `.mdc` trong `.cursor/rules/`. Claude Code: các file trong `.claude/rules/` | Nạp luôn hoặc nạp theo điều kiện (theo đường dẫn file, theo mô tả). Dạy kỹ ở [Bài 5](05-kien-truc-code-va-rules.md) |

Một điểm tiện: Claude Code đọc thẳng `AGENTS.md` khi project không có `CLAUDE.md`, nên các bạn chỉ cần **một file `AGENTS.md`** là dùng được ở hầu hết công cụ. Chi tiết ở trang [How Claude remembers your project](https://code.claude.com/docs/en/memory#agents-md).

> **Lưu ý:** Trong Claude Code, `AGENTS.md` chỉ được đọc trực tiếp khi thư mục làm việc và các thư mục cha không có `CLAUDE.md`, `.claude/CLAUDE.md` hay `CLAUDE.local.md` (và cần bản 2.1.277 trở lên). Chỉ cần ai đó thêm một file `CLAUDE.local.md` cho ghi chú cá nhân là Claude ngừng đọc `AGENTS.md`. Nếu project có cả hai, hãy đặt dòng `@AGENTS.md` ở đầu `CLAUDE.md` để import, rồi viết phần riêng cho Claude ở bên dưới.

### Hai lớp: phần luôn nạp và phần nạp theo nhu cầu

Các file trên được nạp ở **mọi phiên**, kể cả khi các bạn chỉ nhờ agent sửa một lỗi chính tả. Vì vậy chúng càng phải ngắn. Tài liệu Claude Code khuyên giữ mỗi file `CLAUDE.md` dưới 200 dòng, vì file dài hơn vừa tốn context vừa làm agent tuân thủ kém đi. Tài liệu Cursor khuyên mỗi rule dưới 500 dòng và nên trỏ tới file thay vì chép nội dung vào. Codex gộp các file `AGENTS.md` từ gốc project xuống thư mục hiện tại và mặc định dừng ở 32 KiB.

Từ đó có cách tổ chức hai lớp mà bài này dùng xuyên suốt:

```mermaid
flowchart TB
    subgraph L1["Lớp 1: luôn nạp"]
        AG["AGENTS.md hoặc CLAUDE.md<br/>tổng quan, lệnh build và test,<br/>vài rule quan trọng nhất,<br/>mục lục trỏ sang ai-doc"]
    end
    subgraph L2["Lớp 2: nạp theo nhu cầu, trong ai-doc/"]
        MC["master-context.md<br/>cấu trúc module, layer, snippet"]
        TP["templates/"]
        WF["workflows/"]
        TK["tasks/"]
    end
    AG -->|"khi implement module mới"| MC
    AG -->|"khi sinh form, sinh task"| TP
    AG -->|"khi chia plan"| WF
    WF --> TK
```

- **Lớp 1** là file agent tự nạp. Nó chứa những gì đúng với mọi task: dự án là gì, chạy lệnh nào để build và test, vài rule không được vi phạm, và một danh sách "làm việc gì thì đọc file nào".
- **Lớp 2** là thư mục **`ai-doc`**, chứa toàn bộ tài liệu phục vụ việc làm với AI: master context chi tiết, template, workflow, task. Agent chỉ mở file trong đây khi task cần.

Với dự án nhỏ, các bạn có thể gộp cả master context vào `AGENTS.md` miễn là file vẫn ngắn. Khi nó dài ra, hãy chuyển phần chi tiết sang `ai-doc/master-context.md` và để lại một dòng trỏ tới. Vì `ai-doc` chỉ là thư mục Markdown, nó dùng lại được nguyên vẹn khi các bạn đổi công cụ.

---

## Demo 1: Tạo master context cho dự án có sẵn

Mục tiêu: thay vì mỗi lần làm tính năng mới agent lại tự tìm hiểu project từ đầu, các bạn cho nó phân tích một lần, ghi kết quả vào file, và những phiên sau nó chỉ cần đọc file đó rồi làm theo.

### Bước 1: Dọn context

Mở một hội thoại mới và đóng các tab file đang mở, để context hoàn toàn sạch. Những gì agent đã đọc ở lần thử trước không nên còn nằm trong context.

### Bước 2: Prompt phân tích module mẫu

Tạo thư mục `ai-doc` ở gốc project. Đính kèm module mẫu (ở đây là thư mục `todo`; trong phần lớn công cụ các bạn gõ `@` rồi chọn thư mục) và gửi prompt:

```text
Analyze the todo module to make an architecture file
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
- **Architecture and layers, mô tả ngắn:** file này sẽ được đọc ở mỗi lần làm module mới, nên nếu quá dài thì chính nó lại chiếm context.
- **Conventions and patterns**, và **rules to implement**.
- **Ghi rõ tên file đầu ra.** Nếu không ghi, agent mạnh có thể tự tạo nhiều file theo ý nó.

Đây chỉ là kỹ thuật prompting bình thường, phần instruction dài hơn một chút.

> **Lưu ý:** Dự án mẫu nhỏ nên phân tích cả source cũng không tốn bao nhiêu. Nếu source của các bạn lớn, đừng cho agent analyze toàn bộ. Hãy chọn ra module mà các bạn thấy ổn nhất và chỉ cho nó phân tích module đó.

### Bước 3: Đọc lại kết quả

Agent vẫn phải đọc các file giống lần thử ở phần trước, vì nó đang ở đúng tình huống một phiên mới. Khác biệt là lần này kết quả được lưu lại. Kết quả sinh ra có tính bất định, mỗi lần chạy có thể khác nhau, nên các bạn phải đọc lại để kiểm tra. Với dự án mẫu, file thường gồm:

- Mô tả tổng quan: một backend NestJS theo clean architecture, CQRS.
- Cách tổ chức thư mục và các layer, kèm các ý chính.
- Quy ước đặt tên file, đúng theo cách module mẫu đang đặt.
- Danh sách rule và một checklist nhanh.

Vì dự án dùng TypeORM, file sinh ra cũng có các quy tắc liên quan tới TypeORM. Đây là điểm đáng nhớ: master context phản ánh đúng những thư viện mà dự án đang dùng.

Một khung ví dụ (tên thư mục chỉ là minh hoạ) để các bạn biết một master context thường trông ra sao:

````markdown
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
````

### Bước 4: Bổ sung phần còn thiếu

Vì chỉ đính kèm module `todo`, agent chưa hiểu kỹ phần shared. Các bạn prompt tiếp ngay trong hội thoại đó:

```text
Analyze folder shared and update ai-doc/master-context.md
to contain some rules relative to it.
```

Lý do cần bước này: có những trường hợp agent phải dùng lại những thứ trong shared, không được phép viết lại.

Điểm đáng chú ý: khi prompt tiếp, agent **không đọc lại** những file đã đọc. Nó đã có phần context phía trên, nên chỉ đọc thêm phần chưa biết rồi cập nhật file: lớp lỗi dùng chung là gì, cách định nghĩa một lỗi, và các thứ liên quan.

### Bước 5: Đảm bảo có code snippet

Master context nên có các đoạn code mẫu ngắn. Model mạnh thường tự đưa vào; nếu không thấy, các bạn yêu cầu thêm:

```text
Put some concise sample code for some layers.
```

Thiếu snippet thì agent biết "phải làm gì" mà không biết "làm như thế nào".

### Bước 6: Nối vào file agent tự nạp

Bây giờ tạo lớp 1. Các bạn có thể tự gõ file `AGENTS.md` ở gốc project, hoặc nhờ agent viết rồi sửa lại. Nó nên ngắn như sau (các lệnh là ví dụ, hãy thay bằng lệnh thật của dự án):

````markdown
# <tên dự án>

NestJS backend, modular, clean architecture, CQRS, TypeORM.

## Commands
- Install: `pnpm install`
- Dev server: `pnpm start:dev`
- Test: `pnpm test`
- Lint: `pnpm lint`

## Always
- TypeScript only.
- Reuse errors, DTOs and modules from `src/shared`; never rewrite them.
- Never read or edit `.env*` files.

## Read before you work
- Implementing a new module or feature: read `ai-doc/master-context.md` first
  and follow it.
````

Nếu các bạn dùng Claude Code và muốn có điểm khởi đầu nhanh, lệnh `/init` phân tích codebase rồi sinh một `CLAUDE.md` gồm lệnh build, lệnh test và các convention nó tìm thấy. Nếu project đã có `CLAUDE.md`, `/init` đề xuất cải thiện chứ không ghi đè. Dù sinh bằng cách nào, các bạn vẫn phải đọc lại và cắt bớt.

### Bước 7: Đo kích thước

Các bạn kiểm tra hai file vừa tạo chiếm bao nhiêu context. Cách đơn giản nhất là xem chỉ số context của công cụ trước và sau khi đính kèm file; trong Claude Code, lệnh `/context` cho xem context đang bị chiếm bởi những nhóm nào và những file chỉ dẫn nào đã được nạp. Một master context viết gọn cho một module mẫu thường chỉ ở mức vài nghìn token, trong khi để agent tự đọc lại source ở mỗi phiên tốn nhiều lần hơn thế. Các bạn sẽ tự đo con số của dự án mình ở phần bài tập.

```mermaid
flowchart LR
    subgraph B["Không có master context"]
        B1["Prompt"] --> B2["Đọc full nhiều file<br/>ở mỗi phiên làm tính năng"] --> B3["Sinh code"]
    end
    subgraph A["Có master context"]
        A1["Prompt + AGENTS.md tự nạp"] --> A2["Đọc master-context.md<br/>và vài file thật sự cần"] --> A3["Sinh code"]
    end
```

---

## Demo 2: Implement module mới theo master context

1. Commit hai file vừa tạo, rồi **mở một hội thoại mới** để phiên này không mang theo context của lần phân tích.
2. Giao việc. Vì `AGENTS.md` đã được nạp sẵn và đã dặn đọc master context, prompt chỉ cần nói việc cần làm:

   ```text
   Implement a new module for user.
   ```

3. Quan sát: bước đầu tiên agent đọc `ai-doc/master-context.md`, đọc thêm một số file để nắm lại, lập to-do rồi bắt đầu implement.

Nếu agent không mở master context, có hai khả năng: công cụ chưa nạp `AGENTS.md` (kiểm tra bằng chỉ số context hoặc hỏi thẳng agent "which instruction files did you load?"), hoặc dòng chỉ dẫn trong `AGENTS.md` chưa đủ rõ. Trong lúc chờ sửa, các bạn luôn có thể gọi tên file trực tiếp, và cách này chạy ở mọi công cụ:

```text
Follow @ai-doc/master-context.md
Implement a new module for user.
```

Hai lưu ý:

- Master context kiểu này dành cho việc **implement một module mới, một tính năng mới**, không phải cho việc sửa code có sẵn.
- Prompt trên còn yếu: nó không nói module user cần những API nào, bảng dữ liệu ra sao. Mục đích của demo chỉ là kiểm tra agent có làm theo master context hay không.

### Kiểm tra kết quả

Các bạn đọc lại từng tầng của module `user` vừa sinh ra và so với module mẫu. Những điểm cần so:

- **Entity:** có dùng base entity trong shared không, có factory method để tạo mới và để dựng lại từ database như mẫu không.
- **Schema:** có dùng đúng thư viện validate của dự án không.
- **Controller (tầng HTTP):** các handler create, get, list có theo đúng kiểu của mẫu không.
- **Service (tầng quan trọng nhất):** command và query có được tách đúng kiểu CQRS không; repository command và repository query có được inject riêng không.
- **Module:** các token cho dependency injection, mảng provider, đăng ký controller.

Với dự án mẫu, agent làm theo master context gần như chính xác, và lượng context của những phiên như vậy được kiểm soát tốt hơn nhiều so với lần thử không có gì.

Tuy vậy, gần như lần nào cũng có một chênh lệch nhỏ. Trong lần chạy của mình, cách module mới khai báo lỗi không giống module mẫu. Đây là nội dung của phần tiếp theo.

---

## Bảo trì master context khi agent làm sai

Khi thấy agent làm lệch so với mẫu, việc đầu tiên là tìm nguyên nhân trong master context. Ở đây, file chỉ ghi rằng thư mục error chứa "error definition, domain specific error constant", nhưng **không nói lỗi phải được khai báo dưới dạng nào**. Agent không có thông tin đó nên tự chọn cách của nó. Module mẫu khai báo mỗi lỗi là một instance của lớp lỗi dùng chung trong shared (ví dụ `AppError`), còn module mới chỉ khai báo thành hằng số thường.

Cách xử lý: giữ nguyên hội thoại hiện tại (trường hợp này chưa cần mở hội thoại mới), rồi prompt để vừa sửa code vừa cập nhật master context:

```text
Update <file error của module user>: errors should be declared
the same way as <file error của module todo>.
Then update ai-doc/master-context.md so that next time you follow it.
```

Điều xảy ra:

- Agent sửa file error, và vì cách khai báo lỗi thay đổi nên nó **tự đi cập nhật tất cả những chỗ đang dùng các lỗi đó**.
- Agent cập nhật master context: chèn thêm quy tắc về cách khai báo lỗi và thường tự thêm cả ví dụ, vì cấu trúc file đã có sẵn mục rule và mục snippet.

```mermaid
flowchart TB
    A["Implement task theo master context"] --> B["Đọc kỹ kết quả"]
    B --> C{"Có chỗ làm sai<br/>so với mẫu?"}
    C -->|"Không"| D["Tiếp tục task khác"]
    C -->|"Có"| E["Sửa code"]
    E --> F["Prompt cập nhật master context"]
    F --> A
```

Theo kinh nghiệm của mình, có mấy điều cần nhớ:

- Master context là file **phải bảo trì**. Mỗi dự án có một file khác nhau. Không phải tạo ra một lần rồi dùng mãi.
- Mỗi lần thấy agent sai một chỗ nhỏ, các bạn lại prompt cập nhật. Cứ làm vậy, các bạn sẽ tự nhiên có một file vừa đúng rule, vừa khớp với chính dự án của mình.
- Chọn đúng lớp để ghi. Điều gì đúng với mọi task (ví dụ "chỉ dùng TypeScript") thì ghi vào `AGENTS.md`. Điều gì chỉ liên quan tới việc viết module mới thì ghi vào `ai-doc/master-context.md`.
- Thêm thì cũng phải bớt. Hai chỉ dẫn mâu thuẫn nhau khiến agent chọn bừa một cái, nên thỉnh thoảng hãy đọc lại cả file và xoá những dòng đã lỗi thời.
- Nếu code của dự án vốn tệ thì file sinh ra cũng sẽ đi theo cái tệ đó. Trường hợp đó nên tìm một boilerplate tốt để làm mẫu.

Việc biến mỗi lỗi lặp lại thành một rule được bàn kỹ hơn ở [Bài 10](10-tong-ket-poc-va-kinh-nghiem.md).

---

## Giữ context gọn trong một phiên dài

Master context lo phần "đầu vào". Trong lúc làm việc, lịch sử hội thoại vẫn dài ra, nhất là khi sửa một lỗi dính đến nhiều file: muốn sửa file nào thì agent phải đọc file đó, và phần đầu hội thoại dần bị đẩy vào vùng sẽ bị tóm tắt.

### Prompt summary

Khi agent đã chạy được một đoạn dài, hãy yêu cầu nó tóm tắt:

```text
Summarize what you have done, what is not done, and issues (if any).
```

Bản tóm tắt nằm ở phần mới nhất của context, nên từ đó trở đi agent dựa vào nó thay vì phải nhớ lại phần phía trước. Cách này chạy ở mọi công cụ và các bạn quyết định được nội dung cần giữ.

### Ghi bản tóm tắt ra file rồi mở hội thoại mới

Một biến thể mình dùng nhiều hơn: yêu cầu agent ghi bản tóm tắt vào một file, ví dụ `ai-doc/notes.md`, rồi mở hội thoại mới và đính kèm file đó. Bản tóm tắt khi ấy nằm ngoài hội thoại, không mất khi công cụ làm gọn lịch sử, và phiên mới bắt đầu với context sạch.

```text
Write a handoff note to ai-doc/notes.md: what is done, what is not done,
open issues, and the files involved. No code.
```

### Lệnh có sẵn của công cụ

Nhiều công cụ có lệnh riêng cho việc này. Trong Claude Code, `/compact` thay hội thoại bằng một bản tóm tắt và nhận thêm chỉ dẫn về thứ cần giữ (ví dụ `/compact focus on the auth bug fix`), `/clear` xoá context khi chuyển sang việc không liên quan; [Bài 7](07-claude-code-co-ban.md) dạy kỹ nhóm lệnh này. Cursor có lệnh `/summarize` và cũng tự tóm tắt khi hội thoại dài.

> **Lưu ý:** Tóm tắt tự động luôn là một sự đánh đổi: context ngắn lại nhưng mất chi tiết, nhất là code snippet. Vì vậy những quy ước mà agent phải nhớ suốt dự án không nên chỉ tồn tại trong hội thoại. Hãy ghi chúng vào `AGENTS.md` hoặc master context, nơi công cụ nạp lại nguyên văn.

---

## Chia nhỏ context và nạp theo nhu cầu

Khi dự án có nhiều loại việc khác nhau, các bạn không nên dồn tất cả vào một file, mà chia ra và để agent **cần gì thì nạp nấy**. Trong thực tế mình hay chia theo kiểu implement ở đâu thì xem file ở đó.

### Frontend: file context cho component và thư mục template

Tình huống hay gặp: một tính năng có nhiều screen, mỗi screen có nhiều form, mỗi form có nhiều input, mỗi input lại có yêu cầu riêng. Một cách tổ chức:

1. Frontend có master context riêng, mô tả kiến trúc frontend và các thư mục con như component.
2. Tạo thêm một file context cho việc implement component, ví dụ `ai-doc/component-implement-context.md`. File này các bạn gõ tay cũng được, trong đó quy định các rule mà agent phải tuân thủ.
3. Tạo thư mục `ai-doc/templates/`, trong đó có một file kiểu "master form": một form mẫu chứa các loại input có tính đặc thù (email xử lý ra sao, ô tiền tệ xử lý ra sao…). Không cần làm đủ mọi trường hợp, vì mục tiêu vẫn là tiết kiệm context.
4. Trong `AGENTS.md` hoặc trong file context, viết con trỏ có điều kiện:

   ```text
   Rules to generate code for UI:
   - Follow ai-doc/component-implement-context.md
   - If you generate a form, follow ai-doc/templates/master-form.md
   ```

Như vậy chỉ khi sinh một form, agent mới đi đọc file template và làm theo. Các bạn làm tương tự cho những loại component khác: bảng dữ liệu, những section đặc biệt, hay khi cần ảnh thì phải làm gì.

> **Lưu ý:** Khi gõ đường dẫn trong file chỉ dẫn, tính năng autocomplete của editor có thể tự gợi ý ra một đường dẫn không tồn tại. Một con trỏ tới file không có thật còn tệ hơn không có con trỏ, vì agent sẽ mất vài lượt đi tìm. Các bạn kiểm tra lại đường dẫn trước khi lưu.

### Trỏ bằng lời hay dùng cơ chế của công cụ

Có hai cách để "nạp theo nhu cầu", và các bạn nên hiểu điểm yếu của từng cách:

| Cách | Hoạt động thế nào | Điểm mạnh | Điểm yếu |
|---|---|---|---|
| Con trỏ bằng lời trong `AGENTS.md` ("nếu sinh form thì đọc file X") | Agent tự quyết định mở file | Chạy ở mọi công cụ, chỉ là Markdown | Phụ thuộc vào việc agent có chịu mở file hay không |
| Import `@đường/dẫn` trong `CLAUDE.md` | File được nạp cùng lúc với `CLAUDE.md` | Chắc chắn có trong context | Không tiết kiệm context, vì nạp ở mọi phiên |
| Rule có điều kiện của công cụ (Cursor: "Apply to Specific Files", "Apply Intelligently"; Claude Code: rule có trường `paths`) | Công cụ tự nạp khi file đang làm việc khớp mẫu đường dẫn, hoặc khi mô tả của rule khớp task | Tự động, không phụ thuộc agent nhớ | Gắn với từng công cụ |

Bài này dùng cách thứ nhất vì nó đơn giản và mang đi được. Cách thứ ba là nội dung của [Bài 5](05-kien-truc-code-va-rules.md).

### Frontend gọi API: cho agent đọc OpenAPI, đừng đọc source backend

Tình huống: workspace có cả thư mục frontend và backend. Các bạn prompt "hãy tạo màn hình sản phẩm gồm filter và listing có phân trang, phần API thì tự vào backend mà đọc". Dù đã chỉ rõ module product nằm ở đâu, agent vẫn tốn rất nhiều token để đọc code backend.

Cách làm đúng: có file **OpenAPI** cho backend, đặt trong thư mục tài liệu, và cho agent đọc file đó khi cần gọi API. Cách tổ chức file cũng quan trọng: nếu dồn hết vào một file thì file rất to, agent đọc lên là tốn một khoảng lớn. Nên để file chính chỉ là một index nhỏ chứa các `$ref`, còn mỗi nhóm endpoint nằm trong một file con.

```mermaid
flowchart TB
    I["File index OpenAPI<br/>nhỏ, chỉ chứa các ref"] --> S["components/schemas/*"]
    I --> P1["paths/nhóm endpoint A"]
    I --> P2["paths/nhóm endpoint B"]
    AG["Agent cần gọi API của nhóm A"] -.->|"chỉ đọc file này"| P1
```

Khi cần làm việc với API nào, agent chỉ đọc đúng file của API đó. Một điểm cần cẩn thận khi đính kèm trực tiếp file con: agent có thể không biết phần prefix của path được khai báo ở file index (mục `servers`). Khi đó các bạn ghi luôn prefix vào prompt. Cách viết và tách tài liệu OpenAPI bằng rule được làm từng bước ở [Bài 5](05-kien-truc-code-va-rules.md).

### Làm sao biết cách tổ chức context đang hiệu quả

Các bạn không cần đo đạc cầu kỳ, chỉ cần để ý **chỉ số context** mà công cụ hiển thị:

- Dự án frontend thường tốn context hơn backend nhiều, vì phải sinh HTML và CSS. Chỉ số tăng rất nhanh.
- So sánh cùng một loại task trước và sau khi có master context: số file agent phải đọc và mức context khi nó bắt đầu sinh code. Nếu hai con số không giảm, master context đang thiếu thông tin hoặc agent không đọc nó.
- Nếu mới sinh code xong, chưa test gì, mà context đã dùng phần lớn cửa sổ thì các bạn đang tiêu thụ quá nhiều. Lúc đó cần ghi lại những thứ quan trọng vào file, để phiên sau agent không lặp lại lỗi và không phải tìm hiểu lại.

---

## Hai nguyên tắc khi viết master context và rule

**Nguyên tắc 1: Đừng dùng nguyên bộ rule có sẵn của người khác. Rule nên là của chính các bạn.**

Trên mạng có nhiều trang tổng hợp rule và file `AGENTS.md` mẫu theo từng stack. Chúng là các best practice, nhưng chưa chắc khớp với thứ các bạn đang dùng: chúng có thể nhắc tới những thư viện, công cụ mà dự án của các bạn không hề có. Mình đã thử các bộ rule như vậy và thấy không hiệu quả bằng một file ngắn rút ra từ code thật.

**Nguyên tắc 2: Đừng dùng AI để sinh rule "khống".**

Cách nên làm là: có source code, rồi lập rule dựa trên chính source code đó. Cách không nên làm là: tạo một thư mục rỗng rồi prompt "hãy search trên internet và tổng hợp cho tôi một bộ rule thật xịn, thật best practice cho dự án". AI vẫn làm được, nhưng nó nhét vào những thứ các bạn không dùng, không liên quan, và nhiều khi khiến dự án phức tạp hơn cần thiết.

Hai nguyên tắc này rút từ kinh nghiệm cá nhân của mình, và không có nghĩa là các bộ rule cộng đồng vô dụng: chúng có ích như tài liệu tham khảo, nhất là khi dự án chưa có dòng code nào để phân tích. Nếu dùng, các bạn đọc từng dòng, bỏ những gì không khớp stack của mình, và coi đó là bản nháp để sửa dần theo code thật.

---

## Demo 3: Nghiên cứu giải pháp cho dự án mới

Nửa sau của bài chuyển sang tình huống dự án mới, chưa có dòng code nào. Ví dụ là một MVP mạng xã hội, quản lý cả frontend lẫn backend trong cùng một thư mục. Ở đây chưa có module mẫu để phân tích, nên thứ thay cho master context là một **bản plan** được nghiên cứu cẩn thận.

Bước đầu là nghiên cứu giải pháp bằng một công cụ nghiên cứu dạng agent: nó tự search, mở website, đọc, rồi tổng hợp thành báo cáo có nguồn. Mình hay dùng **Manus** cho bước này. Manus cho mỗi agent làm việc trong một máy ảo riêng có công cụ và kết nối internet, và có tính năng Wide Research chia một yêu cầu lớn cho nhiều agent con chạy song song. Nếu các bạn đã quen **Research mode của Perplexity** từ [Bài 1](01-llm-va-prompting-co-ban.md) thì dùng nó cũng được. Gói cước và hạn mức của các công cụ này thay đổi thường xuyên, các bạn xem [trang giá của Manus](https://manus.im/pricing) và trang giá của công cụ mình chọn trước khi đăng ký.

### Prompt

Prompt được viết cố ý dài và chi tiết để kết quả đầy đủ:

```text
I am building a simple MVP for a social network like <tên một mạng xã hội quen thuộc>,
to focus on post and photo.
I want to build a story feature (photo or video).

Help me generate a plan (without source code) to implement:
- database structure
- solution to store and stream short video (under 60 seconds, HD format)
  for web and mobile (iOS)
- cloud and video encoding solution suitable for my project

Output: one Markdown file for the overall implementation plan,
with phases and a list of sources.
```

Ba chi tiết đáng chú ý:

- Ghi rõ "simple MVP" để công cụ không thiết kế một hệ thống quá cỡ, và cũng để tiết kiệm hạn mức.
- Yêu cầu plan **không kèm source code**. Code trong bản plan vừa tốn hạn mức, vừa làm file dài, và đến lúc implement agent cũng sẽ viết lại.
- Nêu rõ định dạng đầu ra là Markdown. Nếu công cụ chỉ xuất được PDF hoặc tài liệu văn phòng, các bạn copy nội dung báo cáo rồi dán vào một file `.md`.

### Kết quả cần có

Một lần nghiên cứu tốt cho đề bài này thường trả về:

- Database schema, có các bảng như like, comment, follow. Các bạn có thể nhờ vẽ thêm diagram.
- So sánh các lựa chọn video encoding, lưu trữ, streaming và CDN, kèm khuyến nghị.
- Gợi ý tech stack cho web, mobile và backend.
- Plan implement tổng, chia phase (ví dụ phase 1 làm user và post trước), và danh sách nguồn tham khảo.

Các bạn hãy đọc bản plan như đọc đề xuất của một đồng nghiệp: kiểm tra những kết luận quan trọng bằng nguồn gốc. Ví dụ nếu plan khuyên dùng codec H.264 vì tương thích rộng hơn H.265, các bạn mở bảng hỗ trợ trình duyệt trên [caniuse](https://caniuse.com/) để xác nhận trước khi chốt. Cho các bước sau, các bạn chỉ cần một file: plan tổng dưới dạng Markdown.

### Dùng công cụ nghiên cứu cho câu hỏi sâu hơn

Câu hỏi trong demo còn đơn giản. Công cụ nghiên cứu dạng agent làm được những yêu cầu sâu hơn nhiều, ví dụ: "Tôi đang tìm ý tưởng làm một app có business model đủ nhỏ để có doanh thu subscription vài trăm đô la mỗi tháng; hãy nghiên cứu và chứng minh vì sao app đó đạt được, dựa vào đâu, và nên thực hiện thế nào." Những câu hỏi cần research thị trường như vậy chạy lâu và tốn hạn mức hơn hẳn, nên các bạn theo dõi mức tiêu thụ trong lúc task đang chạy.

Một cách dùng khác cho người đang học một framework mới: lấy chính prompt trên, đổi sang framework mình đang học, và yêu cầu sinh kèm một lộ trình học dựa trên dự án đó.

---

## Demo 4: Làm slide roadmap từ file plan

Bản plan Markdown phù hợp cho agent, nhưng khi cần trình bày với người khác thì các bạn cần slide. Bước này không bắt buộc với việc lập trình; mình đưa vào vì nó dùng lại đúng file plan vừa có.

Ví dụ với **Gamma**:

1. Mở Gamma, bấm **Create New AI**.
2. Chọn **Paste** rồi dán nội dung file plan, hoặc chọn **Import** để tải file lên.
3. Thêm chỉ dẫn:

   ```text
   Make a roadmap presentation to implement this project. Under 15 slides.
   Do not generate illustration images; use diagrams and tables instead.
   Presenter: <tên người trình bày>. Project name: <tên dự án>.
   ```

4. Xem dàn ý Gamma đề xuất, sửa nếu cần, rồi cho nó sinh slide.
5. Xuất file qua **Share → Export**. Gamma xuất được PDF, PNG, PowerPoint (PPTX) và Google Slides; với gói Free, file PDF và PPTX có gắn nhãn "Made by Gamma".

Một bộ slide roadmap từ plan này thường có: kiến trúc kỹ thuật, database schema, tech stack, giải pháp lưu trữ video, feature roadmap theo phase, rủi ro, và success metrics (ví dụ số post mỗi user mỗi ngày, daily active user, tỉ lệ phát video thành công, thời gian phản hồi API, retention sau 7 ngày). Phần success metrics là góc nhìn của phía business, và các con số mục tiêu trong đó do công cụ tự đề xuất, các bạn phải tự đặt lại cho dự án thật.

Mấy điều mình rút ra khi làm slide bằng AI, đúng với mọi công cụ:

- Nên dặn trước là không sinh ảnh minh hoạ, và dùng sơ đồ thay cho ảnh. Ảnh do công cụ tự sinh thường không ăn nhập với nội dung kỹ thuật.
- Nên cung cấp sẵn tên người trình bày, tên dự án và logo. Không có thì slide đầu sẽ còn nguyên các chỗ giữ chỗ.
- Luôn rà lại từng slide: nội dung tràn khung là lỗi hay gặp nhất.
- Chất lượng khá hên xui, trừ khi các bạn đưa cho công cụ một bộ quy tắc trình bày. Đây lại là context engineering: muốn đầu ra theo khuôn thì phải đưa khuôn.

Manus cũng có tính năng làm slide, nên các bạn có thể làm cả Demo 3 và Demo 4 trong cùng một công cụ. Tài liệu tham khảo: [cách tạo bài trình bày bằng AI trong Gamma](https://help.gamma.app/en/articles/7838093-how-to-create-a-new-presentation-document-or-webpage-with-gamma-ai), [cách export](https://help.gamma.app/en/articles/8022861-how-do-i-export-my-gamma).

---

## Demo 5: Từ plan tổng đến plan frontend

Quay lại coding agent với file plan tổng vừa có.

1. Tạo thư mục `ai-doc` trong project mới, đưa file plan vào và đặt lại tên cho gọn, ví dụ `master-implement-plan.md`.
2. Xoá phần danh sách link tham khảo ở cuối file, để agent không bị loãng hoặc đi đọc các link đó. Nếu muốn giữ nguồn, chuyển chúng sang một file riêng.
3. Mở preview Markdown của editor để đọc file cho dễ (trong VS Code và các editor xây trên nền VS Code là `Ctrl+Shift+V`, trên macOS là `Shift+Cmd+V`).

> **Lưu ý:** Đừng lấy nguyên file plan tổng này rồi bảo agent implement. Agent sẽ chạy rất lâu và sai rất nhiều, vì plan tổng nói về mọi thứ ở mức khái quát và không đủ chi tiết cho bất kỳ phần nào. File này mang vào chỉ để tổ chức lại.

4. Bước đầu tiên là **tách** file tổng thành plan cho từng phần. Ví dụ tạo plan cho frontend:

   ```text
   Analyze @ai-doc/master-implement-plan.md and create a frontend plan file
   at ai-doc/frontend-plan.md.
   Stack: React, Vite, Tailwind CSS v4, pnpm, Zustand.
   Plan only, no source code.
   ```

5. Đọc kết quả.

Vài điểm cần để ý:

- **Ghi rõ stack và phiên bản các bạn muốn.** Không ghi thì agent chọn theo thói quen của nó. Nếu code agent sinh ra về sau không khớp tài liệu hiện hành của thư viện (với Tailwind CSS v4, cấu hình đúng là plugin `@tailwindcss/vite` và dòng `@import "tailwindcss";` trong file CSS), hãy cho nó đọc tài liệu chính thức; [Bài 4](04-mcp-noi-agent-voi-cong-cu.md) hướng dẫn cách làm việc này qua MCP.
- **Ghi rõ tên file đầu ra.** Prompt chỉ viết "create frontend plan" thì một model mạnh có thể hiểu là cần nhiều file, và tự tạo thêm file về component library, file hướng dẫn tích hợp, file implementation guide. Đó là mức độ agentic của model: nó thấy cần gì thì tạo thêm. Nhưng nhiều file plan quá lại bất lợi cho các bước sau. Muốn đúng một file thì ghi rõ tên.
- **Kiểm tra convention đặt tên** mà plan đề xuất (camelCase hay gạch ngang). Nếu không hợp, yêu cầu đổi ngay ở bước plan, đừng đợi đến lúc đã có code.
- **Dùng model mạnh nhất mà các bạn có cho bước lập plan**, và nếu công cụ cho chọn mức suy luận (effort) thì tăng lên. Plan sai thì mọi task phía sau sai theo, nên đây là chỗ đáng tiêu token.

Nếu công cụ của các bạn có plan mode (ví dụ Claude Code, xem [Bài 7](07-claude-code-co-ban.md)), các bạn có thể bật nó để agent chỉ đọc và đề xuất, không sửa file nào ngoài file plan.

---

## Demo 6: Chia plan thành task bằng template và workflow

Từ plan, bước tiếp theo là tạo ra các **task** để agent implement từng phần. Đây là cách làm cơ bản, chỉ dùng thuần coding agent và file Markdown, chưa cài thêm công cụ hỗ trợ nào.

### Bước 1: Tạo thư mục tasks

Tạo `ai-doc/tasks/`. Thư mục này chứa các file task, mỗi file mô tả một việc cần làm.

### Bước 2: Tạo template cho task

Nguyên tắc chung: **khi các bạn muốn AI tuân thủ một cái khung, hãy tạo template cho nó**. Template đặt trong `ai-doc/templates/`, ví dụ `task-tpl.md`:

````markdown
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
````

Giải thích:

- **Todo không chứa code**, vì chứa code thì file rất dài.
- **Context** chứa một ít context nhỏ riêng cho task đó: file plan nào, file OpenAPI nào, template nào cần đọc.
- **Handoff** là ghi chú bàn giao cho task tiếp theo, để một phiên khác hoặc một agent khác chạy tiếp thì biết task trước đã làm gì. Lúc mới tạo task thì để trống.

### Bước 3: Tạo workflow chia task

Để không phải lặp lại cùng một lời dặn mỗi lần chia task, các bạn viết nó thành một file workflow trong `ai-doc/workflows/`:

````markdown
# Instruction to break down a requirement / project plan into tasks (one or many)

1. Read the requirement / plan carefully.
2. Follow the template in `ai-doc/templates/task-tpl.md` to break down
   the requirement into tasks.
3. Put task files in `ai-doc/tasks/`.
   File name: `<number>-<task-name>.md`
4. Task dependencies (if any): link to the task file.
````

Các bạn có thể thêm bước riêng cho từng loại việc, ví dụ nếu là frontend thì agent cần lưu ý những gì.

**Mẹo đặt tên:** đặt tiền tố loại file lên đầu, ví dụ `wf-break-task.md` thay vì `break-task-wf.md`. Khi gõ `@wf` trong ô chat, tất cả workflow hiện ra ngay.

Template và workflow đều là kỹ thuật prompting được lưu thành file. Viết bằng tiếng Việt cũng được.

### Bước 4: Chạy workflow

Mở một hội thoại mới để không dính context cũ, rồi prompt:

```text
Follow @ai-doc/workflows/wf-break-task.md to process @ai-doc/frontend-plan.md
```

Sau khi quen, các bạn thêm một dòng vào mục "Read before you work" của `AGENTS.md` ("Breaking a plan into tasks: follow `ai-doc/workflows/wf-break-task.md`") để chỉ cần nói "break this plan into tasks".

### Bước 5: Sửa workflow khi phát hiện thiếu sót

Giả sử bản workflow đầu tiên quên yêu cầu đánh số thứ tự, và agent tạo các file task không có số. Cách xử lý:

1. Dừng agent.
2. Sửa file workflow: thêm tiền tố số vào quy tắc đặt tên.
3. Báo cho agent biết:

   ```text
   I updated the workflow. Update how tasks are named.
   ```

Agent đọc lại workflow, hiểu là có thêm tiền tố số, tự đổi tên các file task đã tạo rồi làm tiếp. Nguyên tắc ở đây giống hệt việc bảo trì master context: **sửa ở nguồn (workflow), không sửa tay từng file đầu ra**.

### Kết quả

Từ file plan frontend, agent tạo ra một loạt task đúng theo template: task đầu thường là thiết lập nền tảng cho project, task tiếp theo là authentication, rồi tới từng nhóm màn hình. Muốn chia tiếp phần khác của plan, các bạn chạy lại workflow với file plan tương ứng.

Nếu nội dung task còn chung chung, nguyên nhân thường là file plan đầu vào chỉ chi tiết đến mức đó. Hãy bổ sung plan trước rồi chia lại, đừng cố viết tay cho từng task.

```mermaid
flowchart TB
    R["Nghiên cứu giải pháp<br/>(công cụ nghiên cứu)"] --> MP["ai-doc/master-implement-plan.md"]
    MP --> FP["Plan theo từng phần<br/>ví dụ ai-doc/frontend-plan.md"]
    TPL["ai-doc/templates/task-tpl.md"] --> WF["ai-doc/workflows/wf-break-task.md"]
    FP --> WF
    WF --> TK["ai-doc/tasks/<br/>1-..., 2-..., 3-..."]
    TK --> IM["Implement từng task<br/>mỗi task một hội thoại mới"]
    IM --> MC["Khi đã có module đầu tiên tốt:<br/>tạo master context từ nó (Demo 1)"]
```

Mũi tên cuối cùng nối hai nửa của bài: dự án mới bắt đầu bằng plan và task, và ngay khi có module đầu tiên được làm tốt, các bạn quay lại Demo 1 để rút ra master context từ chính nó.

Đây là cách mình triển khai một dự án không có nhiều ràng buộc. Khi còn trong giai đoạn tập, các bạn chỉ cần làm theo cách này, không cần cài thêm phần mềm nào: mọi thứ đơn giản, dễ quản lý, và các bạn tự chỉnh dần lên. File task trong `ai-doc/tasks/` nằm trong Git, đọc được bằng mọi công cụ, và giữ được phần handoff giữa các phiên; danh sách to-do trong phiên của agent thì chỉ sống trong phiên đó. Khi đã quen với luồng plan → task, các bạn sẽ thấy [Bài 9](09-spec-driven-development-voi-spec-kit.md) về spec-driven development là bản có công cụ hỗ trợ của cùng ý tưởng này.

---

## Toàn cảnh thư mục ai-doc

Gom lại những gì đã xuất hiện trong bài. Tên file là ví dụ, các bạn đặt theo ý mình.

```text
<project>/
├── AGENTS.md                           # lớp 1: agent tự nạp ở mọi phiên
├── CLAUDE.md                           # tuỳ chọn: chỉ một dòng @AGENTS.md và phần riêng cho Claude
└── ai-doc/                             # lớp 2: nạp theo nhu cầu
    ├── master-context.md               # cấu trúc module, layer, convention, rule, snippet
    ├── component-implement-context.md  # rule khi implement component (frontend)
    ├── master-implement-plan.md        # plan tổng của dự án mới
    ├── frontend-plan.md                # plan theo từng phần
    ├── notes.md                        # ghi chú bàn giao giữa các phiên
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
| `AGENTS.md` / `CLAUDE.md` | Mọi phiên, công cụ tự nạp | Các bạn viết ngắn, hoặc AI sinh rồi các bạn cắt bớt |
| Master context | Mỗi lần implement module hoặc tính năng mới | AI phân tích từ module mẫu, các bạn kiểm tra và bảo trì |
| Context theo chủ đề (component, API…) | Khi task đụng tới chủ đề đó | Gõ tay hoặc nhờ AI, dựa trên code thật |
| Template | Khi muốn AI sinh ra thứ gì đó theo một khung cố định | Các bạn |
| Workflow | Khi một chuỗi chỉ dẫn được lặp lại nhiều lần | Các bạn |
| Plan | Dự án mới hoặc tính năng lớn | Công cụ nghiên cứu và agent, các bạn duyệt |
| Task | Đầu vào cho từng lần implement | AI sinh theo workflow và template |

---

## Lỗi thường gặp và mẹo

- **Giao việc khi chưa có context.** Agent sẽ đọc full rất nhiều file ở mỗi phiên, và mỗi lần rút ra một cách hiểu hơi khác.
- **Ngồi prompt liên tục trong một hội thoại để sửa lỗi.** Đây là cách nhanh nhất để gặp ba triệu chứng: nhầm stack, lặp giải pháp cũ, quên yêu cầu. Hãy cho agent tóm tắt, hoặc ghi handoff ra file rồi mở hội thoại mới.
- **Không tách hội thoại giữa việc phân tích và việc implement.** Sau khi tạo master context, mở hội thoại mới rồi mới implement. Ngược lại, khi chỉ sửa một chỗ nhỏ và cập nhật master context ngay sau đó thì cứ giữ hội thoại hiện tại.
- **Cho agent analyze toàn bộ một codebase lớn.** Chỉ chọn module tốt nhất làm mẫu.
- **`AGENTS.md` phình to.** File này được nạp ở mọi phiên. Thứ gì chỉ cần cho một loại việc thì chuyển sang `ai-doc` và để lại một dòng trỏ tới.
- **Master context thiếu snippet.** Agent biết "phải làm gì" mà không biết "làm như thế nào".
- **Tạo master context một lần rồi bỏ đó.** Mỗi lần agent làm sai một chi tiết, hãy sửa code và cập nhật file. Thỉnh thoảng đọc lại để xoá dòng mâu thuẫn hoặc đã lỗi thời.
- **Có cả `CLAUDE.md` lẫn `AGENTS.md` mà không import.** Claude Code khi đó chỉ đọc `CLAUDE.md`. Thêm dòng `@AGENTS.md` vào đầu `CLAUDE.md`.
- **Tin rằng agent chắc chắn sẽ mở file được trỏ tới.** Con trỏ bằng lời phụ thuộc vào agent. Hãy quan sát xem nó có đọc không; với task quan trọng, gọi tên file ngay trong prompt.
- **Cho agent đọc source backend để biết API.** Dùng file OpenAPI đã chia nhỏ theo nhóm endpoint.
- **Đưa nguyên file plan tổng cho agent implement.** Agent không đủ chi tiết, chạy rất lâu và sai nhiều. Hãy tách plan, rồi chia task.
- **Prompt tạo file mà không ghi tên file.** Agent mạnh sẽ tự tạo nhiều file. Muốn đúng một file thì ghi rõ tên.
- **Sửa tay từng file task khi workflow thiếu sót.** Sửa workflow rồi báo agent cập nhật; nó sẽ tự chỉnh các file đã tạo.
- **Coi file ignore là lớp bảo mật.** Nó giúp tiết kiệm context và giảm rủi ro, nhưng agent chạy lệnh trong terminal vẫn có thể đọc được file. Secret thật không nên nằm trong thư mục làm việc của agent.
- **Kiểm tra đường dẫn do editor tự gợi ý** khi gõ file chỉ dẫn: autocomplete có thể chế ra đường dẫn tới file không tồn tại.
- **Luôn commit trước khi cho agent chạy.** Thử xong không ưng thì bỏ thay đổi và quay lại trạng thái cũ.

---

## Câu hỏi thường gặp

**Nên dùng `AGENTS.md` hay `CLAUDE.md`?**
Nếu cả nhóm chỉ dùng Claude Code thì `CLAUDE.md` là đủ. Nếu trong nhóm có người dùng công cụ khác, hoặc các bạn muốn giữ đường lui, hãy viết nội dung vào `AGENTS.md`. Claude Code đọc thẳng file này khi project không có `CLAUDE.md`; khi cần thêm chỉ dẫn riêng cho Claude thì tạo `CLAUDE.md` với dòng đầu là `@AGENTS.md`.

**Đã có `AGENTS.md` rồi thì cần thư mục `ai-doc` làm gì?**
Vì `AGENTS.md` được nạp ở mọi phiên nên phải ngắn. Snippet cho từng layer, form mẫu, khung task, workflow chia task đều là những thứ chỉ cần ở một loại việc. Để chúng trong `ai-doc` và trỏ tới từ `AGENTS.md` thì các phiên không liên quan không phải trả token cho chúng.

**Tính năng có nhiều screen, mỗi screen nhiều form, mỗi form nhiều input có yêu cầu riêng. Nên chia cấu trúc context thế nào?**
Ngoài master context về kiến trúc, tạo một file context riêng cho việc implement component, và một thư mục template chứa form mẫu với các input đặc thù. Viết con trỏ có điều kiện: nếu sinh form thì làm theo file template. Agent chỉ đọc template khi task đụng tới form.

**Project frontend có component nằm rải rác, vừa ở thư mục component chung vừa ở trong từng feature module. Analyze thư mục chung thì thiếu các component bên trong. Làm sao tạo được file context đầy đủ?**
Đây là trường hợp nên dùng một model có context window lớn và cho nó đọc rộng hơn một module. Các model Claude hiện hành và dòng Gemini 4 đều có cửa sổ 1M token theo tài liệu chính thức, đủ để phân tích một phần lớn codebase trong một phiên. Hai điều cần nhớ: nạp nhiều thì tốn tiền hơn, và context càng dài model càng dễ bỏ sót, nên hãy đọc kỹ file sinh ra. File có thể còn thiếu chỗ này chỗ kia; cứ có bản cơ bản trước rồi dùng và cập nhật dần. Cũng không cần quá lo: file context chỉ là thứ dẫn đường. Khi cần, agent vẫn tự đi đọc source code, và file giúp nó biết nên đọc ở đâu.

**Làm sao biết cách tổ chức context của mình đang hiệu quả?**
Theo dõi chỉ số context của công cụ. So sánh cùng một loại task trước và sau khi có master context: số file agent đọc và mức context khi nó bắt đầu sinh code. Nếu mới sinh code xong, chưa test gì mà đã dùng phần lớn cửa sổ thì đang tiêu thụ quá nhiều.

**Công cụ đã tự động tóm tắt context khi gần đầy, vậy có cần master context nữa không?**
Vẫn cần. Tóm tắt tự động làm context ngắn lại nhưng mất chi tiết, nhất là code snippet. Agent còn nhớ "phải làm gì" nhưng không còn thông tin "làm như thế nào". Nội dung nằm trong file chỉ dẫn thì được nạp lại nguyên văn.

**Có nên lấy các bộ rule hoặc file `AGENTS.md` có sẵn trên mạng về dùng không?**
Không nên dùng ngay. Chúng là best practice chung, thường nhắc tới những thứ dự án của các bạn không có. Hãy lập từ chính source code của mình và bồi đắp mỗi khi agent làm sai; bộ có sẵn chỉ nên là tài liệu tham khảo hoặc bản nháp.

**Dự án mới chưa có code thì master context lấy từ đâu?**
Chưa có. Ở giai đoạn đầu, bản plan và các file task đóng vai trò đó, còn `AGENTS.md` chỉ ghi stack, lệnh chạy và vài rule các bạn đã quyết. Khi module đầu tiên được làm xong và các bạn đã sửa cho thật ưng, hãy chạy Demo 1 trên chính module đó.

**Slide do AI sinh bị tràn nội dung ra ngoài khung, phải ngồi chỉnh thủ công. Có cách nào không?**
Chất lượng slide do AI sinh khá hên xui. Muốn ổn định hơn thì đưa cho công cụ một bộ quy tắc trình bày (số ý tối đa mỗi slide, không sinh ảnh, dùng bảng cho số liệu) ngay trong prompt.

---

## Bài tập thực hành

Các bài tập dùng một source code bất kỳ của các bạn và một coding agent bất kỳ. Trước mỗi bài, hãy commit trạng thái hiện tại để bỏ kết quả đi khi cần.

1. **Đo context khi chưa có gì.** Khai báo file ignore hoặc deny rule cho project. Mở hội thoại mới, prompt một tính năng ngắn kiểu "Implement a new module for …" và để agent chạy đến khi bắt đầu sinh code thì dừng. Ghi lại: agent đã đọc những file nào, context đã dùng bao nhiêu. Sau đó bỏ toàn bộ thay đổi bằng Git.
   *Tiêu chí đạt:* có một bảng ghi số file đã đọc và mức context, và working tree sạch trở lại.
2. **Tạo master context và đo lại.** Chọn module tốt nhất của project, dùng prompt ở Demo 1 để sinh `ai-doc/master-context.md`, bổ sung phần dùng chung và snippet. Viết `AGENTS.md` ngắn trỏ tới nó. Mở hội thoại mới và giao đúng tính năng ở bài 1, không nhắc tên file nào.
   *Tiêu chí đạt:* `AGENTS.md` dưới 60 dòng; agent tự mở master context; số file agent đọc và mức context đều thấp hơn kết quả bài 1.
3. **Bảo trì một vòng.** Đọc kỹ module vừa sinh ở bài 2 và tìm ít nhất một chỗ lệch so với module mẫu (đặt tên, khai báo lỗi, cách inject…). Prompt để agent sửa code và cập nhật master context. Mở hội thoại mới và cho implement một module khác.
   *Tiêu chí đạt:* chỗ lệch đó không lặp lại ở module thứ hai, và diff của master context chỉ thêm đúng quy tắc liên quan.
4. **Con trỏ có điều kiện.** Chọn một loại việc lặp lại trong project (form, bảng dữ liệu, gọi API…). Tạo một file template trong `ai-doc/templates/` và thêm một dòng "If you generate …, follow …". Giao một task có đụng tới loại việc đó và một task không đụng tới, mỗi task một hội thoại mới.
   *Tiêu chí đạt:* agent đọc template ở task thứ nhất và không đọc ở task thứ hai.
5. **Từ plan đến task.** Viết (hoặc nhờ AI viết) một plan ngắn khoảng một trang cho một tính năng. Tạo `ai-doc/templates/task-tpl.md` và `ai-doc/workflows/wf-break-task.md` theo Demo 6, rồi cho agent chia plan thành task trong một hội thoại mới.
   *Tiêu chí đạt:* tên file có đánh số; phần Todo không lẫn code; phần Handoff để trống; nếu có lỗi, các bạn sửa workflow chứ không sửa tay từng file task.

---

## Tóm tắt

- **Context window** là không gian có giới hạn, chứa phần nạp sẵn (system prompt, định nghĩa tool, file chỉ dẫn), prompt của các bạn, kết quả tool và output của model. Phần tốn nhất là kết quả tool, nhất là khi agent đọc full file.
- Context dài làm model kém đi: **sai stack, lặp giải pháp cũ, quên yêu cầu**. Khi gần hết chỗ, công cụ tóm tắt phần cũ và chi tiết bị mất. Cửa sổ 1M token không xoá được hai chuyện này.
- **Context engineering** là các kỹ thuật quản lý context sao cho **ngắn gọn, đúng, đủ**.
- **Chỉ dẫn nằm trong file bền hơn chỉ dẫn nằm trong hội thoại**, vì công cụ nạp lại file nguyên văn.
- **Master context** mô tả project structure, layer, convention, rule, kèm snippet, được lập bằng cách cho agent phân tích một module mẫu tốt. Nó được nối vào các file agent tự nạp: `AGENTS.md` (định dạng mở, nhiều công cụ đọc), `CLAUDE.md` (Claude Code), rule của editor ([Bài 5](05-kien-truc-code-va-rules.md)).
- **Hai lớp:** `AGENTS.md` ngắn, luôn nạp; thư mục `ai-doc` chứa master context chi tiết, template, workflow, task và chỉ được đọc khi task cần.
- Quy trình cho dự án có sẵn: dọn context → prompt phân tích → bổ sung phần shared và snippet → viết `AGENTS.md` → hội thoại mới → implement → đọc kỹ kết quả → sai thì sửa code và **cập nhật master context**.
- Trong phiên dài: **prompt summary**, ghi handoff ra file rồi mở hội thoại mới, hoặc dùng lệnh tóm tắt của công cụ.
- **Nạp theo nhu cầu:** con trỏ có điều kiện tới template, file context theo chủ đề, OpenAPI chia nhỏ thay cho việc đọc source backend.
- **Hai nguyên tắc:** không dùng nguyên rule có sẵn của người khác; không để AI sinh rule khống. Mọi thứ phải lập từ source code của chính các bạn.
- **Dự án mới:** nghiên cứu giải pháp → plan tổng dạng Markdown, không kèm code → tách plan theo từng phần → dùng **template** và **workflow** để chia thành các file **task** có đánh số. Không đưa nguyên plan tổng cho agent implement.
- Bài tiếp theo giới thiệu **MCP**, cách nối coding agent với tài liệu mới, database và công cụ bên ngoài, tức là thêm một nguồn context nữa mà các bạn cần quản lý.

---

[← Bài trước](02-coding-agent-va-cach-giao-viec.md) · [Mục lục](README.md) · [Bài tiếp →](04-mcp-noi-agent-voi-cong-cu.md)
