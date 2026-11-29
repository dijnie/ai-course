# Bài 5: Kiến trúc code cho AI, Rules trong Cursor và demo AI agent, RAG trên n8n

[← Bài trước](04-mcp-va-demo.md) · [Mục lục](README.md) · [Bài tiếp →](08-claude-code-commands-va-subagents.md)

Bài này gồm ba phần nối với nhau bằng một sợi chỉ chung: **quản lý context cho AI**. Phần đầu nhìn lại kiến trúc code (clean architecture, hexagonal) dưới một góc mới: kiến trúc tốt giúp AI đọc đúng file cần đọc. Phần hai nói về **rule** trong Cursor và Windsurf, tức phần system prompt mà các bạn được phép viết thêm, kèm demo viết tài liệu OpenAPI. Phần ba dùng **n8n** để nhìn tận mắt một AI agent chạy thế nào (model, memory, system message, tool), rồi dựng một luồng **RAG** cơ bản với vector database để hiểu vì sao RAG giúp giảm lượng token.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Vì sao kiến trúc code quan trọng với AI](#vì-sao-kiến-trúc-code-quan-trọng-với-ai)
- [Hexagonal architecture nhìn nhanh](#hexagonal-architecture-nhìn-nhanh)
- [Tổ chức một module trong thực tế](#tổ-chức-một-module-trong-thực-tế)
- [File master context và kỹ thuật link file](#file-master-context-và-kỹ-thuật-link-file)
- [Rule là gì và nằm ở đâu](#rule-là-gì-và-nằm-ở-đâu)
- [Bộ global rule mình đang dùng](#bộ-global-rule-mình-đang-dùng)
- [Rule và các lớp system prompt](#rule-và-các-lớp-system-prompt)
- [Project rule trong Cursor và bốn kiểu áp dụng](#project-rule-trong-cursor-và-bốn-kiểu-áp-dụng)
- [Demo 1: viết OpenAPI doc với project rule](#demo-1-viết-openapi-doc-với-project-rule)
- [Demo 2: tách file tài liệu lớn thành nhiều file nhỏ](#demo-2-tách-file-tài-liệu-lớn-thành-nhiều-file-nhỏ)
- [n8n và cấu tạo của một AI agent](#n8n-và-cấu-tạo-của-một-ai-agent)
- [Demo 3: chat model qua OpenRouter](#demo-3-chat-model-qua-openrouter)
- [Demo 4: memory hoạt động thế nào](#demo-4-memory-hoạt-động-thế-nào)
- [Demo 5: system message điều chỉnh hành vi](#demo-5-system-message-điều-chỉnh-hành-vi)
- [Demo 6: gắn tool cho agent](#demo-6-gắn-tool-cho-agent)
- [Vì sao cần RAG](#vì-sao-cần-rag)
- [Demo 7: dựng RAG với Pinecone trên n8n](#demo-7-dựng-rag-với-pinecone-trên-n8n)
- [Vector search hoạt động thế nào](#vector-search-hoạt-động-thế-nào)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu vì sao chia file nhỏ, mỗi file một nhiệm vụ, giúp AI coding agent làm việc tốt hơn, và nắm ý chính của hexagonal architecture (lõi bên trong, adapter bên ngoài, dependency hướng vào tâm).
- Biết cách giữ file master context ngắn bằng kỹ thuật link sang file pattern thay vì chép nội dung.
- Phân biệt global rule và project rule, hiểu rule thực chất là phần system prompt bổ sung, và biết bốn kiểu áp dụng project rule trong Cursor.
- Tự tạo và kiểm tra được một project rule gắn theo đường dẫn file, dùng nó để viết và cập nhật tài liệu OpenAPI.
- Nhìn được bằng n8n cách một agent ghép từ chat model, memory, system message và tool, và mỗi lượt gọi LLM thực sự gửi đi những gì.
- Hiểu lý do tồn tại của RAG, các bước nạp tài liệu vào vector database (chunk, embedding, lưu) và truy xuất khi hỏi, cùng sự khác nhau giữa vector search và full-text search.

## Chuẩn bị

- Kiến thức các bài trước: prompt, context window, file master context của project, MCP (đặc biệt là phần description của tool).
- Cursor (hoặc Windsurf) và một project mẫu có vài module. Demo trong bài dùng project mẫu của khoá học viết bằng NestJS và TypeORM, có module `todo` và `user`.
- Extension xem trước tài liệu OpenAPI trong editor. Mình dùng một extension tên dạng "OpenAPI (Swagger) Editor"; các bạn tìm chữ "swagger" trong kho extension là thấy.
- Cho phần n8n: một instance n8n, tài khoản OpenRouter có sẵn credit, tài khoản Pinecone (gói miễn phí) và một API key của OpenAI để chạy embedding. Giá và hạn mức nêu trong bài là số liệu khoảng tháng 10/2025.

---

## Vì sao kiến trúc code quan trọng với AI

Trước đây, kiến trúc giúp developer viết phần mềm dễ bảo trì và dễ scale. Với AI, kiến trúc có thêm một tác dụng khác: **giúp AI nắm được source code và tối ưu context**.

Theo kinh nghiệm của mình, thứ hỗ trợ AI nhiều nhất chưa hẳn là bản thân kiến trúc, mà là **cách chia file**. File càng ngắn và càng đơn nhiệm thì AI hoạt động càng tốt, thậm chí tốt hơn rất nhiều.

So sánh hai cách tổ chức:

| Cách tổ chức | Điều xảy ra khi AI làm việc |
|---|---|
| Một class service lớn, nhiều method, file dài vài trăm đến cả nghìn dòng | AI phải đọc rất nhiều mới biết trong file có gì. Dù chỉ cần sửa một luồng hay refactor nhẹ, nó vẫn phải lội qua toàn bộ file, nên kém hiệu quả. |
| Mỗi luồng nghiệp vụ một file ngắn, tên file nói rõ nhiệm vụ | AI nhìn tên file là biết cần đọc file nào, nạp đúng phần context cần thiết và không bị loãng context. |

Các công cụ như Cursor có bộ index code, nhưng bộ index này không giúp được nhiều trong trường hợp file quá lớn: AI vẫn phải đọc.

Tóm lại, dùng AI không có gì rườm rà hay "múa may" cả. Source code tổ chức tốt thì AI cũng làm việc ổn.

---

## Hexagonal architecture nhìn nhanh

Kiến trúc mình dùng là **clean architecture**, trong bài này gọi luôn là **hexagonal**. Nói cho chính xác thì đây là hai kiến trúc cùng họ chứ không trùng nhau hoàn toàn: hexagonal (tên đầy đủ là ports and adapters) và clean architecture do hai tác giả khác nhau đề xuất, khác nhau ở số lớp và cách đặt tên, nhưng chung một nguyên tắc cốt lõi là dependency hướng vào trong. Với mục đích của bài này, các bạn coi chúng như nhau cũng không sao. Cách tổ chức trong bài nghiêng về **DDD** (domain-driven design) nên có thư mục `domain`, nhưng khoá học không đi sâu vào DDD.

### Chỉ có hai lớp

Nhìn hình vẽ kinh điển của hexagonal thì thấy nhiều lớp, nhưng thực chất chỉ có hai:

- **Lớp bên trong (core, cái lõi).** Gồm phần khai báo model (class chứa dữ liệu, hoặc cao hơn là domain model có logic và gom nhiều entity) và phần **service**, nơi các bạn viết business logic: một luồng nghiệp vụ làm gì thì nằm ở đây.
- **Lớp bên ngoài.** Gồm mọi thứ giao tiếp với thế giới: controller, repository, các adapter gọi dịch vụ khác.

Mục tiêu: khi viết business logic, các bạn không cần quan tâm database là gì, cũng không cần biết lời gọi đi vào bằng HTTP, WebSocket hay webhook.

Lưu ý về chữ **controller**: ở đây không phải controller theo nghĩa MVC. Bất cứ thứ gì tiếp nhận một request, hoặc consume message từ message broker hay hàng đợi, đều được gọi là controller.

Nếu các bạn làm app có giao diện thì tương quan như sau: phần bên ngoài là presenter (thứ render và hiển thị cho người dùng) cùng phần lấy dữ liệu; phần bên trong là các store, hoặc BLoC nếu các bạn dùng BLoC pattern.

### Bên trái và bên phải

Hexagonal chia lớp bên ngoài thành hai phía:

| Phía | Tên gọi | Gồm những gì |
|---|---|---|
| Bên trái | primary, hay driving | Mọi thứ **gọi vào**: HTTP, web, CLI, consumer |
| Bên phải | secondary, hay driven | Mọi thứ **gọi ra hoặc lưu ra**: dịch vụ SMS, message broker, search engine, database qua ORM |

```mermaid
flowchart LR
    subgraph L["Bên trái: primary (driving)"]
        H["HTTP controller"]
        C["CLI"]
        Q["Consumer"]
    end
    subgraph CORE["Lõi bên trong"]
        S["Service: business logic"]
        D["Domain: entity, model"]
        I["Interface: repository, search..."]
        S --> D
        S --> I
    end
    subgraph R["Bên phải: secondary (driven)"]
        DB["Repository dùng ORM"]
        SE["Search engine adapter"]
        SMS["SMS, message broker"]
    end
    H --> S
    C --> S
    Q --> S
    DB -. "implement" .-> I
    SE -. "implement" .-> I
    SMS -. "implement" .-> I
```

### Dependency hướng vào tâm

Lõi và adapter nối với nhau qua **interface** (interface của lập trình hướng đối tượng, không phải giao diện người dùng). Lõi chỉ nói chuyện với interface; lúc runtime adapter thật mới được gắn vào. Trong tài liệu về hexagonal, interface này được gọi là **port**, còn class implement nó ở lớp ngoài là **adapter**; tên "ports and adapters" từ đó mà ra.

Ví dụ: các bạn có một service search. Bên trong chỉ thấy một interface nhận từ khoá và trả về kết quả. Đứng từ bên trong, các bạn không biết và không cần biết phía sau là Solr, Elasticsearch hay thứ gì khác. Viết xong tầng bên trong rồi mới viết adapter và gắn vào cho chạy.

Mũi tên "dependencies go inward" trên hình chính là **nguyên lý dependency inversion** (nghịch đảo sự lệ thuộc):

- **Cách thông thường:** viết tầng database trước, rồi tầng bên trong import vào dùng. Như vậy tầng bên trong lệ thuộc tầng bên ngoài.
- **Cách của hexagonal:** viết phần bên trong trước và khai báo interface. Tầng bên ngoài khi viết bắt buộc phải implement interface của bên trong. Sự lệ thuộc bị đảo lại: bên ngoài lệ thuộc bên trong.

---

## Tổ chức một module trong thực tế

### Chia module

Source code được tổ chức theo **module**: trong thư mục source có một thư mục `modules` chứa tất cả. Cách chia dễ nhất là theo **entity lớn** (ví dụ `user`, `todo`). Một số trường hợp chia theo **domain**, tức theo tên của luồng nghiệp vụ, sẽ hợp lý hơn.

Mỗi module gồm ba phần: domain, service và infrastructure. Sơ đồ dưới đây minh hoạ cách tổ chức đó; tên thư mục cụ thể trong project mẫu có thể khác đôi chút.

```text
src/
└── modules/
    ├── user/
    └── todo/
        ├── domain/              # entity, error, interface của repository
        ├── services/            # business logic, chia command và query
        └── infra/
            ├── controllers/     # nhận request, kèm các DTO
            └── repositories/    # implement interface bằng TypeORM
```

Controller (bên trái) và repository (bên phải) cùng thuộc lớp bên ngoài nên được gom chung vào một thư mục `infra`.

### Thứ tự tạo một module mới

1. Tạo **domain** trước.
2. Tạo **service**. Tới bước này vẫn chưa biết bên ngoài dùng gì; service chỉ dùng interface.
3. Sau cùng mới viết **phần bên ngoài**: controller và repository.

Phần service được chia thành hai loại:

- **Command:** các thao tác thêm, sửa, xoá dữ liệu (create, update, delete).
- **Query:** các thao tác chỉ truy vấn dữ liệu.

Cách tách này là ý tưởng command-query separation (ở quy mô lớn hơn người ta gọi là CQRS). Với AI, lợi ích trước mắt là tên file nói ngay nó đọc hay ghi dữ liệu, ví dụ `create-todo` so với `list-todo`.

### Dependency injection lúc runtime

Trong project mẫu, service tạo user dùng một interface kiểu "user command repository" có ba hàm create, update, delete. Bên trong service không có bất kỳ thứ gì liên quan đến ORM, database hay remote service; các bạn viết logic bình thường.

Khi chạy, framework lo việc inject. Project mẫu dùng NestJS: ở phần khai báo module có một **injection token** ứng với interface, trỏ tới class repository viết bằng TypeORM lấy từ `infra`. Lúc runtime, class này (đã implement interface) được nhét vào service và mọi thứ chạy được. Các bạn không bắt buộc phải dùng NestJS; viết tay thuần cũng làm được như vậy.

### Ví dụ thứ hai: module voucher viết bằng Go

Dự án mẫu thứ hai là một service thật viết bằng Go, có module coupon và voucher. Thoạt nhìn thấy rất nhiều file và hơi đáng sợ, nhưng tổ chức vẫn đúng như trên:

- `domain`: đủ các entity và các error.
- `dto`: các lớp mang dữ liệu truyền vào. Ví dụ DTO cho việc redeem voucher chỉ chứa đúng những thông tin cần cho thao tác đó; DTO đăng nhập chỉ cần email và password. Càng nhiều thông tin thì càng phải lo thêm về bảo mật.
- `infra`: chia rõ hai phía controller và repository.

Mỗi file vẫn có thể tương đối dài (một file trong dự án mẫu dài khoảng 224 dòng, và Go vốn dài hơn TypeScript một chút), nhưng mỗi file làm đúng một nhiệm vụ. Từng tên file giống như một ám hiệu cho AI: khi prompt, AI biết ngay cần đọc những file nào và nạp đúng context từ các file đó.

---

## File master context và kỹ thuật link file

Ở các bài trước các bạn đã lập **file master context** cho project: file mô tả kiến trúc và các quy ước để AI đọc trước khi làm việc. Mình duy trì file này theo hai nguyên tắc:

- Mỗi lần AI làm sai một điều gì đó, prompt tiếp để bổ sung quy ước tương ứng vào file. File đầy đủ dần và mang theo mọi rule, mọi mong muốn của mình.
- Luôn giữ file **cực kỳ ngắn gọn**.

Có hai cách viết phần pattern trong file này:

| Cách | Ưu điểm | Nhược điểm |
|---|---|---|
| Chép luôn code mẫu vào file master context | Có code nên AI làm rất chuẩn | File dài. Nếu pattern nào cũng chép một ít thì file dễ lên hơn 1000 dòng, và lần nào cũng bị nạp toàn bộ. |
| Chỉ ghi tên pattern và **link sang file** chứa pattern đầy đủ | File master ngắn. Khi cần pattern nào, AI dựa vào tên và tự đi đọc đúng file đó | AI phải đọc thêm một file khi cần |

Mình hay dùng cách thứ hai trong công việc hằng ngày: trong file có dòng kiểu "for complete pattern" kèm link file, không chứa nội dung file. Phiên bản chép code được dùng trong project mẫu của khoá học vì tiện và đơn giản.

Một đoạn của file master context viết theo cách thứ hai có thể trông như sau (ví dụ minh hoạ, tên file do các bạn tự đặt theo project của mình):

```markdown
## Patterns

- Command service: mỗi use case một file trong `services/commands/`.
  For complete pattern, see `docs/patterns/command-service.md`.
- Repository: interface nằm ở `domain/`, implement ở `infra/repositories/`.
  For complete pattern, see `docs/patterns/repository.md`.
- Controller và DTO: for complete pattern, see `docs/patterns/controller.md`.
```

Mỗi dòng chỉ tốn vài chục token nhưng đủ để AI biết pattern nào tồn tại và phải mở file nào khi cần. Tên pattern càng rõ thì AI càng chọn đúng file.

---

## Rule là gì và nằm ở đâu

Nói trước để các bạn nắm: so với cách mình làm hiện tại, rule **đã hơi outdated**, nhưng vẫn là kiến thức nền cần biết. Trước khi dùng kỹ thuật master context có link file ở trên, mình dùng rule để giải quyết cùng một nhu cầu: không phải lúc nào cũng muốn nạp toàn bộ master context. Có lúc chỉ cần hướng dẫn cho đúng một layer hay một loại việc.

**Rule cũng chỉ là prompt.** Trong Cursor, rule nằm ở phần cài đặt "Rules and Memory" và có hai loại:

| Loại | Phạm vi | Nơi lưu |
|---|---|---|
| Global rule | Mọi project | Trong phần cài đặt của Cursor |
| Project rule | Riêng từng project | Thư mục `.cursor/rules/` của project, mỗi rule một file `.mdc` |

Các công cụ khác có khái niệm tương đương:

- **Windsurf:** rule nằm trong phần customization, cũng có rule chung và rule của workspace. Khi tạo rule cho workspace, Windsurf tạo một thư mục riêng của nó trong project và bỏ rule vào đó, giống hệt Cursor.
- Có công cụ không dùng chữ "rule" mà gọi là **instruction**. Mỗi công cụ một cách gọi, bản chất giống nhau. Ví dụ GitHub Copilot gọi khái niệm này là custom instructions và đặt ở file `.github/copilot-instructions.md`.

> **Lưu ý:** Bảng và mô tả trên là giao diện năm 2025. Tính đến tháng 11/2026, khái niệm vẫn còn nguyên, nhưng tên gọi và vị trí đã đổi.
>
> - **Cursor:** theo tài liệu chính thức, rule được quản lý ở trang **Customize → Rules**. Global rule nay gọi là **User Rules**, project rule vẫn là các file `.mdc` trong `.cursor/rules/` (cho phép chia thư mục con). Có thêm **Team Rules** do admin quản lý trên dashboard của gói Team và Enterprise. Khi các lớp chồng nhau, thứ tự ưu tiên là Team Rules, rồi Project Rules, rồi User Rules.
> - **AGENTS.md:** một file Markdown thuần đặt ở gốc project (và có thể đặt thêm trong thư mục con), không cần frontmatter. Đây là định dạng mở do Agentic AI Foundation thuộc Linux Foundation bảo trợ, được Cursor, GitHub Copilot, Codex, Gemini CLI, Windsurf và nhiều công cụ khác cùng đọc. Nếu các bạn chỉ cần một bộ chỉ dẫn luôn bật cho cả project và muốn nó dùng được ở nhiều công cụ, AGENTS.md là lựa chọn đơn giản nhất.
> - **Windsurf:** trang tài liệu của Windsurf nay chuyển hướng sang tài liệu Devin Desktop của Cognition. Ở đó rule nằm trong `.devin/rules/*.md`, còn `.windsurf/rules/` cũ vẫn được đọc. Mỗi rule có một trong bốn kiểu kích hoạt `always_on`, `glob`, `model_decision`, `manual`, tương ứng một-một với bốn kiểu của Cursor ở phần dưới.
>
> Giao diện các công cụ này đổi rất nhanh, nên các bạn hãy xem [tài liệu Rules của Cursor](https://cursor.com/docs/rules), [agents.md](https://agents.md/) và [tài liệu rule của Devin Desktop](https://docs.devin.ai/desktop/cascade/memories) trước khi làm theo từng bước bấm trong bài.

---

## Bộ global rule mình đang dùng

Đây là bộ rule mình dùng từ rất lâu và gần như không đổi, áp dụng cho mọi project. Bảng dưới đây tóm tắt ý của từng rule.

| Rule | Lý do | Còn hiệu lực không |
|---|---|---|
| Luôn trả lời bằng tiếng Anh, kể cả khi prompt bằng tiếng Việt | Thói quen làm việc của mình | Còn |
| Mở đầu câu trả lời bằng một câu chào cố định (kiểu "Hi boss...") | Mẹo để kiểm tra rule đã được nạp hay chưa: thấy câu chào tức là rule đang chạy | Còn |
| Tạo file đúng bên trong project | AI đời trước hay tạo file sai vị trí, ra ngoài thư mục project | Đã vô dụng với model hiện tại, nhưng mình vẫn để |
| Không sinh comment trong source code | Bắt nguồn từ thời dùng API key, token đắt, bỏ comment để tiết kiệm token | Còn |
| Tách phần dữ liệu ra khỏi source code | Muốn dữ liệu nằm riêng | Còn |
| Giữ mỗi file dưới 250 dòng | Trước đây Windsurf đọc file theo từng chunk 250 dòng, nên file dưới 250 dòng là tối ưu | Hồi đầu rất hiệu quả. Về sau cả Windsurf lẫn Cursor đều không tuân thủ nữa: AI đang tạo file thì vượt luôn. |
| Code phải clean; xoá code thừa | Khi đổi giải pháp hay sửa lại, AI hay để nguyên các hàm cũ không còn dùng | Còn |
| **Mỗi khi xong task, summarize những gì đã xong và những gì chưa xong** | Xem bên dưới | Còn, và là rule hữu ích nhất |

Theo kinh nghiệm của mình, rule cuối cùng là rule **mạnh và hữu ích nhất từ trước đến giờ**. Bản tóm tắt cuối mỗi task giữ cho context luôn có một mục ghi rõ việc đang làm và việc còn phải làm, đồng thời thu gọn lại những gì AI đã chạy trước đó.

Hai lưu ý khi viết rule:

- Rule được nhét vào system prompt, nghĩa là **làm dày context**. Rule càng dài chưa chắc càng tốt; hãy viết ngắn gọn.
- Các bạn có thể lấy rule ở đâu đó về dùng, nhưng mình thấy những bộ rule đi xin về thường không hợp, mang về chỉ làm tăng context.

---

## Rule và các lớp system prompt

Mỗi AI agent có một system prompt điều khiển hành vi. Trong Cursor và Windsurf, system prompt có nhiều lớp:

```mermaid
flowchart TB
    A["System prompt gốc của hãng<br/>(viết riêng cho từng model, quy định cách dùng tool, hành vi agentic)"]
    B["Rule của các bạn<br/>(global rule và project rule)"]
    C["Hội thoại: prompt, file đính kèm, kết quả tool"]
    A --> B --> C
```

- **Lớp gốc** do hãng viết và các bạn không đụng vào được.
- **Rule** là lớp system prompt phía trên mà các bạn được phép viết.

Hai lớp cùng bản chất, chỉ khác **cấp bậc và mức độ ưu tiên**. System prompt của hãng luôn mạnh nhất, nên có những trường hợp AI không tuân thủ rule của các bạn.

Vì sao rule "bám" hơn một câu dặn trong prompt? Khi AI chạy theo kiểu agent, mỗi lần gọi LLM thì system prompt lại được nạp vào. Rule nằm trong system prompt nên liên tục được nhắc lại. Các bạn sẽ thấy rõ điều này trong [Demo 5](#demo-5-system-message-điều-chỉnh-hành-vi).

Nói thêm về chi phí của phần lặp lại này: nhiều nhà cung cấp có **prompt caching**, tức phần đầu prompt giống hệt lượt trước (system prompt, rule) được tính với giá thấp hơn nhiều so với input thường. Caching chỉ giảm tiền; phần rule đó vẫn nằm trong context và vẫn chia sự chú ý của model với những thứ khác. Lời khuyên viết rule ngắn vì thế vẫn giữ nguyên giá trị.

Các hãng không công bố system prompt hay cách họ tối ưu chi phí, nên phần này chỉ là nhận định của mình: hãng thiết kế system prompt rất dài và đầy đủ cho việc coding, đồng thời điều chỉnh sao cho dùng ít token nhất mà vẫn làm được việc, vì như vậy họ mới có lời. Đó có thể là lý do đôi khi các bạn cảm thấy sức mạnh của model trong các công cụ này không được như mong đợi.

---

## Project rule trong Cursor và bốn kiểu áp dụng

### Tạo project rule

Với giao diện Cursor năm 2025, các bạn làm như sau:

1. Vào phần Rules trong cài đặt và bấm nút thêm project rule, hoặc mở command palette rồi gõ `New Cursor Rule`.
2. Nhập tên rule, ví dụ `swagger`.
3. Cursor tạo thư mục `.cursor/rules/` (nếu chưa có) và file `swagger.mdc` trong đó. Thư mục `.cursor` chính là thư mục các bạn đã gặp ở bài MCP.

> **Lưu ý:** Tính đến tháng 11/2026, theo tài liệu của Cursor, có hai cách tạo rule: gõ `/create-rule` trong khung chat của Agent rồi mô tả rule mình muốn, hoặc mở **Customize → Rules** và bấm **Add Rule**. Kết quả vẫn là một file `.mdc` trong `.cursor/rules/`. File phải có đuôi `.mdc`; một file `.md` thường đặt trong thư mục này bị hệ thống rule bỏ qua. Nguồn: [cursor.com/docs/rules](https://cursor.com/docs/rules).

### Cấu tạo của một file rule

File `.mdc` là Markdown có thêm một khối **frontmatter** ở đầu (phần nằm giữa hai dòng `---`). Frontmatter có ba trường, và chính tổ hợp của ba trường này quyết định kiểu áp dụng:

| Trường | Ý nghĩa |
|---|---|
| `description` | Mô tả ngắn rule dùng để làm gì. Agent đọc mô tả này khi phải tự quyết định có dùng rule hay không. |
| `globs` | Pattern đường dẫn file. Rule được đính vào khi có file khớp pattern nằm trong context. |
| `alwaysApply` | `true` thì rule luôn được nạp; khi đó `globs` và `description` không còn tác dụng. |

Ví dụ một file `.cursor/rules/swagger.mdc` hoàn chỉnh cho việc viết tài liệu OpenAPI trong bài này:

```markdown
---
description: Quy ước viết và cập nhật tài liệu OpenAPI (Swagger) của project
globs: docs/**/*.yaml
alwaysApply: false
---

# OpenAPI docs

- Read DTO carefully to understand flow and validation rules.
- Chỉ mô tả những field, enum và ràng buộc có thật trong source code. Không tự thêm.
- Tách tài liệu theo module: mỗi module một file path và một file schema riêng.
- Khi sửa model, chỉ cập nhật các file tài liệu của module liên quan.
```

Bốn dòng chỉ dẫn là đủ để bắt đầu. Các bạn thêm dòng mới mỗi khi bắt gặp AI làm sai một kiểu lỗi cụ thể.

### Bốn kiểu áp dụng

Bảng dưới dùng tên hiển thị trong giao diện Cursor; cột thứ hai cho biết kiểu đó ứng với frontmatter nào (theo tài liệu chính thức của Cursor).

| Kiểu | Frontmatter | Hoạt động | Nhận xét |
|---|---|---|---|
| **Always Apply** | `alwaysApply: true` | Rule được gắn vào mọi cuộc chat, giống hệt system prompt bổ sung | Tốn token không cần thiết với các rule chuyên biệt. Đâu phải lúc nào cũng viết doc. |
| **Apply Intelligently** | `alwaysApply: false`, có `description`, không có `globs` | Agent dựa vào phần mô tả rule, công việc hiện tại và prompt để tự quyết định có dùng rule hay không | Tiết kiệm token nhưng "ngáo ngơ". Phải mô tả thật chuẩn (kiểu "cứ đụng tới Swagger thì dùng rule này") mà vẫn không phải lúc nào cũng ăn, vì mô tả cũng chỉ là một phần của context và AI bỏ qua rất dễ. Mình ít dùng. |
| **Apply to Specific Files** | `alwaysApply: false`, có `globs` | Khai báo pattern đường dẫn; hễ làm việc với file khớp pattern thì rule được nạp | Đáng tin cậy và "tỉnh" hơn. Mình dùng nhiều nhất. |
| **Apply Manually** | `alwaysApply: false`, không có `description` lẫn `globs` | Các bạn tự gõ `@` trong chat và chọn rule (ví dụ `@swagger`) | Dùng khi muốn chủ động, hoặc khi rule không tự được nạp |

Nhận xét "ngáo ngơ" về Apply Intelligently là trải nghiệm của mình với các model năm 2025. Cơ chế "agent đọc mô tả rồi tự quyết định" về sau lại trở thành nền của một tính năng khác, xem khối lưu ý bên dưới; các bạn nên tự thử với model mình đang dùng thay vì loại hẳn kiểu này.

> **Lưu ý:** Tính đến tháng 11/2026, Cursor có thêm **Agent Skills**: mỗi skill là một thư mục (trong `.cursor/skills/` hoặc `.agents/skills/`) chứa file `SKILL.md` với hai trường bắt buộc `name` và `description`. Agent chỉ thấy phần mô tả, khi thấy liên quan mới nạp nội dung, và các tài liệu chi tiết đặt ở file riêng chỉ được đọc khi cần. Đây chính là ý tưởng "ghi tên pattern rồi link sang file" ở phần master context, được đóng gói thành tính năng. Rule vẫn tồn tại song song: rule hợp với chỉ dẫn luôn bật hoặc gắn theo file, skill hợp với quy trình dài chỉ thỉnh thoảng mới dùng. Nguồn: [cursor.com/docs/context/skills](https://cursor.com/docs/context/skills).

```mermaid
flowchart TD
    S["Một project rule"] --> Q1{"Kiểu áp dụng?"}
    Q1 -->|"Always Apply"| A["Nạp vào mọi cuộc chat"]
    Q1 -->|"Apply Intelligently"| B["Agent đọc mô tả rồi tự quyết định"]
    Q1 -->|"Apply to Specific Files"| C["Nạp khi file liên quan khớp pattern"]
    Q1 -->|"Apply Manually"| D["Nạp khi các bạn gõ @ và chọn rule"]
```

### Viết pattern cho kiểu Apply to Specific Files

Ví dụ các bạn để tài liệu OpenAPI trong thư mục `docs`:

| Pattern | Ý nghĩa |
|---|---|
| `docs/*.yaml` | Các file YAML nằm ngay trong `docs` |
| `docs/**/*.yaml` | Các file YAML trong `docs` và mọi thư mục con |

Cú pháp này gọi là glob: `*` khớp với một đoạn tên bất kỳ trong một cấp thư mục, còn `**` khớp với số cấp thư mục bất kỳ. Nhớ kiểm tra đuôi file thật của các bạn: pattern `*.yaml` không khớp với file `.yml`.

### Mẹo kiểm tra rule có ăn hay không

Để thử, các bạn viết tạm một rule rất đơn giản: khai báo một profile gồm tên và vai trò (ví dụ software engineer), kèm chỉ dẫn:

```text
First, say hello with your name and role.
```

Sau đó kiểm tra theo các bước:

1. Tạo một file khớp pattern, ví dụ `docs/openapi.yaml`, và mở file đó.
2. Nhìn vào khung chat: Cursor hiện ký hiệu cho biết có project rule được đính kèm, với tên rule (`swagger`). Như vậy là pattern đúng.
3. Thử thêm một file trong thư mục con, ví dụ `docs/a/p.yaml`. Rule vẫn phải được đính kèm.
4. Nếu rule không hiện, khả năng cao là **pattern sai**. Pattern sai thì rule không được tính.

Khi chạy prompt thật, câu chào theo profile xuất hiện ở đầu câu trả lời cũng là một dấu hiệu rule đã được nạp.

---

## Demo 1: viết OpenAPI doc với project rule

Mục tiêu: dùng rule `swagger` (kiểu Apply to Specific Files, pattern trỏ vào `docs`) để AI viết tài liệu OpenAPI cho project mẫu.

### Bước 1: viết doc cho module todo

Đứng ở file `docs/openapi.yaml` và prompt:

```text
Write OpenAPI Swagger for todo module.
```

Các bạn không cần kẹp pattern hay nhắc tới rule; Cursor tự quét và đính rule vào. Kết quả với project mẫu:

- AI chào theo profile trong rule, chứng tỏ rule đã ăn.
- AI đọc module `todo` rất chính xác: đúng các file cần đọc (create todo, list todo...), không lấn sang file khác. Đây là kết quả của việc chia file nhỏ.
- Kết quả là một file OpenAPI specification **392 dòng**, tốn khoảng **39k token**.

Demo này chạy bằng một model Claude 4. Khi viết document, các bạn nên chọn model có context rộng, ví dụ Gemini 2.5 (các model nêu ở đây là của cuối năm 2025).

Mở file bằng extension xem OpenAPI để xem giao diện tài liệu. AI đọc theo các DTO nên phần schema ra khá chuẩn.

**Vì sao DTO nhỏ có lợi.** Nếu API create của các bạn nhận nguyên một object khổng lồ thay vì một DTO chỉ gồm những trường cần thiết, thì vừa tốn context khi AI đọc, vừa làm tài liệu khó dùng. DTO nhỏ có lợi cho document và giúp người đọc tập trung hơn.

### Bước 2: viết tiếp cho module user

```text
Continue for user module.
```

AI đọc các file của module `user` rồi viết thêm vào file cũ (một đợt 217 dòng, một đợt 130 dòng). Lần này không có câu chào vì đây là lượt tiếp tục trong cùng cuộc chat. Muốn lượt nào AI cũng chào thì các bạn ghi rõ "every time" trong rule, ví dụ `Every time you respond, first say hello with your name and role.`

Nếu rule không tự được nạp, các bạn gõ `@`, chọn rule và đính bằng tay. Đó chính là kiểu Apply Manually.

### Bước 3: rà lại kết quả

**AI rất hay "chế" khi viết document**, tức viết ra những thứ không có thật. Các bạn phải dò lại bằng cách đối chiếu với source code:

- Ràng buộc của password (min 6, max 100) có khớp với entity và DTO không.
- Các giá trị của role và status.
- Body của API tạo user có đúng các trường của DTO không (name, email, password...).

Với project mẫu, AI làm đúng hết, một phần vì code còn ít nên không có nhiều chỗ để sai.

### Bước 4: bổ sung rule khi thấy AI sai

Khi thấy AI có dấu hiệu bỏ qua chi tiết, các bạn thêm rule tương ứng. Một câu mình hay dùng:

```text
Read DTO carefully to understand flow and validation rules.
```

Nguyên tắc: **thấy AI sai ở đâu thì thêm rule ở đó, thêm từ từ**. Đừng paste nguyên một bộ rule khổng lồ vào ngay từ đầu.

Các bạn có thể tham khảo rule có sẵn trên trang cursor.directory. Vào tháng 10/2025, trang này chưa có rule cho Swagger hay OpenAPI. Trong các bộ sub-agent có sẵn thì có một agent kiểu "API documenter" mà các bạn có thể lấy nội dung, nhưng nó cực kỳ dài.

Mình không đi theo trường phái bê nguyên các bộ rule dài. Mình luôn **kiểm tra năng lực nội tại của AI trước**. Khi năng lực nội tại có vấn đề thì mới viết rule cho đúng chỗ đó. Rule viết theo cách này vừa chính xác vừa hợp với chính model đang dùng.

---

## Demo 2: tách file tài liệu lớn thành nhiều file nhỏ

File OpenAPI mới có hai module đã dài như trên. Một module thực tế có thể có vài chục API, nên file sẽ phình rất nhanh và hao context khủng khiếp mỗi lần AI đọc lại. Cách xử lý là áp dụng đúng tư duy kiến trúc cho tài liệu: chia nhỏ.

### Bước 1: mở chat mới

Bấm dấu `+` để tạo cuộc chat mới, bỏ hết context cũ. File `openapi.yaml` vẫn đang mở nên Cursor coi nó là active tab.

### Bước 2: yêu cầu tách file

Prompt mẫu:

```text
Refactor this file. Separate it into smaller files: paths, schemas, components.
Group paths by module.
```

AI tạo các thư mục và tách file: phần path chia theo module (todo, user), phần schema cũng tách riêng, file gốc chỉ còn ngắn và trỏ tới các file con. Với project mẫu, AI còn tự sinh thêm một file README. Lượt này tốn khoảng **48k token**.

Những điều cần biết về loại lệnh này:

- Để tách được, AI **bắt buộc phải đọc toàn bộ file**, rồi còn tốn token để viết lại. Đây là loại lệnh hao token nhất; chỉ vài lệnh như vậy trong project là hạn mức usage của các bạn tụt rất nhanh.
- **Hãy tách khi file còn nhỏ.** Với file khoảng 10.000 dòng, AI rất dễ rớt: vượt context, ảo giác, làm một hồi thì lệch hết. Lúc đó các bạn phải hỗ trợ nó nhiều.
- Trên giao diện, mỗi lần AI đụng tới file khớp pattern thì ký hiệu rule lại hiện lên. Không rõ ở các bước trung gian rule có thật sự được nạp lại hay không; các phiên bản trước có làm vậy để ép AI tuân thủ. Dù cơ chế chính xác là gì, rule dài thì phần chiếm chỗ trong context càng lớn.

### Bước 3: thử cập nhật sau khi tách

Các bạn sửa domain của user: thêm trường `avatar`, có cả ở thao tác update. Sau đó mở một chat mới hoàn toàn trống và prompt, không kéo file nào vào:

```text
I have updated some fields in user model. Update OpenAPI docs.
```

AI đọc file model của user, rồi chỉ đọc và sửa đúng các file tài liệu của user: thêm `avatar` vào schema user và vào request update user. Rule `swagger` lại tự được đính vào khi AI chạm tới các file trong `docs`.

So với việc đọc lại một file khổng lồ, cách này tốn ít token hơn hẳn. Nó cũng tránh được một kiểu lỗi hay gặp với file lớn: AI chỉ đọc một khúc, tưởng là đủ, hiểu sai rồi sửa sai.

Bài học từ hai demo: chia nhỏ kết hợp với vài rule hỗ trợ thì AI làm rất gọn. Nhưng **đừng lạm dụng rule**. Rule là trợ thủ đắc lực, song rule dài sẽ gây hại cho context. Context có thể lên 80k đến 100k token rất nhanh, và ở ngưỡng context lớn AI trở nên kém hẳn.

---

## n8n và cấu tạo của một AI agent

### Vì sao dùng n8n ở đây

n8n không phải trọng tâm của khoá học, vì hai lý do: n8n rất dễ, và nó không hợp với developer. Các luồng automation và workflow kiểu n8n hay Make chủ yếu dành cho low-code và no-code, còn khoá học muốn developer dùng AI để hỗ trợ việc lập trình. Bản thân mình cũng ít dùng n8n.

Tuy vậy, n8n rất **trực quan** nếu các bạn muốn hiểu AI agent chạy thế nào: mỗi bước chạy đều hiện ra dữ liệu vào và ra để xem.

### Dựng khung agent

1. Một workflow n8n bắt đầu bằng một **trigger node**. Có nhiều loại trigger: form, click thủ công, hẹn giờ...
2. Thêm node **AI Agent**. n8n tự thêm luôn trigger nhận tin nhắn chat ở phía trước.
3. Node AI Agent có ba chân để gắn thêm thành phần:

| Thành phần | Vai trò | Bắt buộc |
|---|---|---|
| Chat Model | Bộ não của agent | Có (đánh dấu sao) |
| Memory | Nhớ các lượt chat trước | Không |
| Tool | Công cụ để agent làm được việc: gọi HTTP, chạy code, truy vấn vector database, MCP... | Không |

```mermaid
flowchart LR
    T["Chat trigger<br/>(tin nhắn và session ID)"] --> AG["AI Agent<br/>(system message)"]
    AG --- M["Chat Model"]
    AG --- ME["Memory"]
    AG --- TO["Tool"]
```

Khi dùng Cursor hay Windsurf, model đã được gắn sẵn và các bạn chỉ việc chọn. Sang n8n, các bạn phải tự gắn từng thứ, và nhờ vậy thấy rõ từng thứ làm gì.

---

## Demo 3: chat model qua OpenRouter

Mình hay dùng **OpenRouter** làm cổng gọi model vì nạp tiền một lần là dùng được mọi model, khỏi phải nạp ở nhiều nơi.

Vài thông tin về OpenRouter (model và giá là của tháng 10/2025):

- Các model đuôi `:free` có hạn mức theo ngày. Theo tài liệu của OpenRouter (tính đến tháng 11/2026 vẫn đúng), nếu tổng số credit **đã từng mua** của tài khoản đạt ít nhất 10 thì các model này được 1000 request mỗi ngày, chưa đạt thì chỉ 50 request mỗi ngày. Điều kiện là số credit đã mua, không phải số dư đang duy trì như nhiều người vẫn hiểu. Cả hai trường hợp đều bị giới hạn 20 request mỗi phút.
- Model mình thích: dòng GLM (4.5, 4.6), mạnh mà giá mềm; và DeepSeek V3.1, khoảng 0,8 USD cho 1 triệu token output, hợp với các task chat. Cả hai có bản free để thử.
- Model có reasoning sẽ suy nghĩ trước khi trả lời nên phản hồi chậm hơn.

Tên model và giá ở trên thay đổi theo từng tháng. Khi làm theo, các bạn mở trang danh sách model của OpenRouter, lọc theo giá và chọn một model chat rẻ đang có; các bước bên dưới không phụ thuộc vào model cụ thể nào.

### Các bước

1. Trên OpenRouter, vào phần API key và tạo một key mới. Nên đặt **credit limit** cho key (ví dụ 1 đến 2 USD khi chỉ để test) để không vượt hạn mức.
2. Trong n8n, gắn node chat model của OpenRouter vào chân Chat Model của AI Agent.
3. Nếu chưa có credential, tạo credential mới và paste API key vào.
4. Chọn model, ví dụ một bản DeepSeek.
5. Mở khung chat của workflow và gửi thử "Xin chào".

Model free hay bị **rate limit** (có thể do nhiều người đang dùng). Nếu gặp, cách xử lý đơn giản là đổi sang model khác.

---

## Demo 4: memory hoạt động thế nào

### Khi chưa có memory

1. Gửi: "Tôi tên là ..." (tên của các bạn).
2. Gửi tiếp: "Tôi tên gì?"

Agent không trả lời được, dù các bạn vừa nói ở câu trước. Lý do: mỗi lượt gọi, context gửi lên model chỉ có đúng câu hiện tại. Model không có bộ nhớ.

### Gắn memory

1. Bấm vào chân Memory của AI Agent. n8n có nhiều loại memory, trong đó có các loại lưu vào database (MongoDB, Postgres, Motorhead...).
2. Chọn loại đơn giản nhất: **Simple Memory**. Loại này giữ lịch sử ngay trong dữ liệu của workflow trên n8n, không cần database. Nó chỉ hợp để học và thử: tài liệu n8n cảnh báo không dùng Simple Memory khi chạy n8n ở queue mode, vì các lượt gọi có thể rơi vào những worker khác nhau. Chatbot chạy thật nên dùng loại memory lưu vào database.
3. Đặt số lượt chat cần nhớ ở tham số **Context Window Length**, ví dụ 10 lượt gần nhất.
4. Xoá khung chat để bắt đầu session mới, rồi lặp lại hai câu ở trên. Lần này agent trả lời đúng tên.

### Nhìn vào bên trong

- Mỗi cuộc chat có một **session ID** do chat trigger phát sinh mỗi khi bắt đầu session mới. Memory dùng nó làm key để phân biệt cuộc hội thoại nào với cuộc hội thoại nào.
- Phần prompt (user message) của agent lấy nội dung tin nhắn từ chat trigger.
- Trong một lượt chạy, node memory sáng lên **hai lần**:
  - Lần một: agent đọc lịch sử. Ở tin nhắn đầu tiên, kết quả trống.
  - Lần hai: agent ghi lại lượt vừa xong, gồm câu của người dùng và câu trả lời của model.

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant A as AI Agent
    participant M as Memory
    participant L as Chat Model
    U->>A: Tin nhắn mới kèm session ID
    A->>M: Đọc lịch sử theo session ID
    M-->>A: Tối đa 10 lượt gần nhất
    A->>L: System message, lịch sử, tin nhắn mới
    L-->>A: Câu trả lời
    A->>M: Ghi lại câu hỏi và câu trả lời
    A-->>U: Câu trả lời
```

**Memory không phải phép màu.** Agent chỉ đơn giản lấy các lượt chat cũ và nhét lại vào context ở mỗi lần gọi. Hệ quả: nếu các câu chat dài, những lượt sau sẽ tốn context rất nhiều. Lúc đầu không sao, nhưng càng về sau context càng lớn và chi phí càng cao. Đây chính là cách mọi AI chat và AI agent vận hành.

---

## Demo 5: system message điều chỉnh hành vi

Trong phần tuỳ chọn của node AI Agent có mục **System Message**. Đây chính là system prompt, nơi các bạn điều chỉnh hành vi của model bằng những gì đã học về prompt.

Các bạn viết một system message đơn giản, ví dụ:

```text
Bạn là một trợ lý dễ thương.
Bạn trả lời các câu hỏi một cách ngắn gọn và tử tế, sử dụng các từ như "dạ", "thưa".
Đầu tiên, hãy hỏi anh/chị tên gì, sau đó sử dụng tên người dùng cung cấp để tiếp tục cuộc trò chuyện.
```

Xoá chat để tạo session mới rồi gửi "Alo". Agent hỏi tên các bạn trước, sau đó xưng hô theo tên đó. Các bạn gõ sai chính tả cũng không sao, model vẫn hiểu.

**Đây chính là tác dụng của rule.** Mở log của từng lượt chạy, các bạn sẽ thấy nguyên system message được gửi kèm ở **mọi** lần gọi model, lượt nào cũng vậy, kể cả khi agent gọi model nhiều lần trong một lượt chat. Vì được nhắc lại liên tục như thế nên chỉ dẫn trong system prompt bám hơn chỉ dẫn trong một câu chat.

---

## Demo 6: gắn tool cho agent

Để AI thực sự là agent, nó phải **làm được việc**. Gặp thứ không biết, nó cần công cụ để đi tìm rồi mới trả lời. Phần đó nằm ở tool.

### Khi chưa có tool

Hỏi: "Bài viết mới nhất của VnExpress là gì?"

Agent trả lời rằng nó không thể truy cập trực tiếp vào VnExpress. Nó biết VnExpress có domain gì (kiến thức nội tại của model), và ít ra model này không bịa thông tin. Có những model sẽ bịa luôn một câu trả lời.

### Gắn HTTP Request tool

1. Bấm vào chân Tool của AI Agent và chọn **HTTP Request**. (Gắn MCP vào cũng được; ở đây chọn cách đơn giản nhất.)
2. Ở trường URL, bấm nút cho phép **model tự định nghĩa giá trị**. Nhờ đó agent tự quyết định gọi URL nào.
3. Hỏi lại câu trên.

Agent giờ có thể tải dữ liệu từ bất kỳ trang nào. Lưu ý: lấy trang web thì kết quả trả về là HTML, **rất tốn token**. Nếu trang tin có API thì nên đưa API cho agent.

Kết quả chạy thử có vài điểm thú vị:

- Model tự biết đi qua đường **RSS** của VnExpress thay vì tải HTML trang chủ. Đây lại là kiến thức nội tại của model.
- Thứ tự bài mà agent trả về không trùng hoàn toàn với thứ tự trên trang, có thể do model lấy vài bài mới rồi tự sắp xếp lại.
- Khi được yêu cầu tóm tắt nội dung một bài cụ thể, lời gọi HTTP tới trang bài viết thất bại (có thể trang chặn bot). Agent vẫn trả lời được nhờ phần thông tin đã có trong dữ liệu RSS ở lượt trước.

Đây cũng là chỗ nhìn ra vòng lặp của agent: model đọc câu hỏi, quyết định gọi tool, nhận kết quả, rồi lại được gọi thêm một lần nữa để quyết định trả lời hay gọi tool tiếp. Mỗi vòng là một lần gọi LLM mang theo toàn bộ system message, lịch sử và kết quả tool. Node AI Agent có tuỳ chọn **Max Iterations** (mặc định 10 theo tài liệu n8n) để chặn agent lặp vô hạn.

---

## Vì sao cần RAG

### Thí nghiệm: nhét cả tài liệu vào một tool

Để mô phỏng một nguồn tri thức riêng, các bạn copy toàn bộ nội dung một bài báo (ví dụ trong bài là một bài về cơn bão Matmo) rồi tạo một **Code tool** (JavaScript) chỉ làm một việc: trả về nguyên văn nội dung đó.

1. Gắn thêm tool **Code**, chọn JavaScript, khai báo một biến chứa toàn bộ nội dung bài và `return` nó. Ví dụ một phiên bản tối thiểu (Code tool trả kết quả cho model nên giá trị trả về là một chuỗi):

```javascript
const content = `Dán toàn bộ nội dung bài báo vào đây.
Dùng dấu backtick để chuỗi được phép xuống dòng.`;

return content;
```

2. Viết **description** cho tool. Nhớ lại bài MCP: description là thứ giúp model biết khi nào nên gọi tool.

```text
Sử dụng công cụ này để truy xuất các thông tin về bão Matmo.
```

3. Hỏi: "Sức gió mạnh nhất của bão Matmo khi vào Việt Nam?"

Agent gọi đúng tool, nhận nguyên bài viết, trích thông tin và trả lời đúng theo bài (lúc đổ bộ vào Móng Cái bão đạt cấp 11). LLM vốn rất giỏi trích xuất thông tin từ văn bản.

### Vấn đề: token

Nhìn log của lượt gọi đó: phần trả lời chỉ khoảng **277 token**, nhưng prompt lên tới khoảng **2.334 token**, vì nó chứa cả bài viết. Và đây mới chỉ là một bài báo ngắn.

Tài liệu thật lớn hơn rất nhiều: toàn bộ document và knowledge của một công ty, hay cả một trang web, có thể lên tới con số token khổng lồ. Không thể nhét từng đó vào một lời gọi: sẽ tràn context, tốn tiền, và làm giảm độ chính xác của model.

### Ý tưởng của RAG

**RAG** là viết tắt của retrieval-augmented generation. Mục tiêu: khi người dùng hỏi về sức gió, hệ thống biết lấy ra **đúng đoạn** nói về sức gió để đưa cho model, không phải lấy toàn bộ tài liệu. Cơ chế dùng để làm việc này là **vector database**.

```mermaid
flowchart LR
    subgraph ING["Nạp tài liệu (làm một lần)"]
        D["Tài liệu"] --> CH["Chia thành các chunk"]
        CH --> E1["Embedding model"]
        E1 --> V[("Vector database")]
    end
    subgraph QRY["Mỗi lần hỏi"]
        Q["Câu hỏi"] --> E2["Embedding model"]
        E2 --> S["Tìm các vector gần nhất"]
        S --> K["Vài chunk liên quan"]
        K --> LLM["LLM trả lời"]
    end
    V --> S
```

---

## Demo 7: dựng RAG với Pinecone trên n8n

Các bước dưới đây đi theo đường đi đúng; những chỗ dễ vấp được ghi thành lưu ý vì chúng là lỗi các bạn rất dễ gặp.

### Bước 1: tạo index trên Pinecone

1. Đăng ký **Pinecone**. Gói miễn phí cho tạo một vài index. Trong Pinecone, **index** là đơn vị chứa vector, vai trò tương tự một bảng trong database quan hệ.
2. Lấy **API key** của Pinecone.
3. Tạo một index mới. Có thể tạo index trống rồi tự khai báo, hoặc chọn sẵn cấu hình theo một embedding model. Bài này chọn theo model **text-embedding-3-small** của OpenAI vì rẻ.
4. Chọn **dimension**. Dimension là số chiều của vector: dimension 512 nghĩa là mỗi embedding là một vector gồm 512 con số. Model này cho chọn 512 hoặc 1536, và nhận input tối đa 8.191 token.

Lưu ý quan trọng: **dimension của index phải khớp với dimension mà embedding model thực sự trả về**. Nếu các bạn tạo index 512 chiều trong khi node embedding trả về vector 1536 chiều, lúc ghi dữ liệu sẽ bị lỗi. Cách sửa là tạo index mới với dimension 1536.

Vì sao lại lệch? Theo tài liệu của OpenAI, `text-embedding-3-small` mặc định trả về vector **1536** chiều. Con số 512 chỉ có được khi lời gọi API gửi kèm tham số `dimensions` để yêu cầu vector rút gọn. Node embedding của n8n trong demo này không gửi tham số đó nên kết quả là 1536. Quy tắc an toàn: nếu các bạn không chủ động cấu hình rút gọn ở phía embedding thì cứ tạo index theo dimension mặc định của model.

> **Lưu ý:** Tính đến tháng 11/2026, theo trang giá của Pinecone, gói miễn phí Starter cho tối đa 5 index, 2 GB lưu trữ, 1 project, chỉ ở vùng AWS us-east-1, kèm hạn mức đọc ghi hằng tháng. Hạn mức gói miễn phí hay thay đổi, các bạn xem [pinecone.io/pricing](https://www.pinecone.io/pricing/) trước khi dùng cho việc gì lớn hơn bài tập.

### Bước 2: dựng luồng nạp tài liệu

Tạo một luồng riêng trong workflow:

```mermaid
flowchart LR
    T["Manual Trigger"] --> C["Code node<br/>(trả về nội dung tài liệu)"]
    C --> P["Pinecone Vector Store<br/>(add documents)"]
    P --- E["Embeddings<br/>(text-embedding-3-small)"]
    P --- DL["Default Data Loader"]
    DL --- SP["Recursive Character Text Splitter"]
```

1. **Manual Trigger:** bấm tay để chạy.
2. **Code node (JavaScript):** trả về một object chứa nội dung tài liệu, khác với Code tool ở phần trước vốn trả về chuỗi. Node thường của n8n truyền dữ liệu cho nhau dưới dạng danh sách item, mỗi item có khoá `json`, nên phiên bản tối thiểu là `return [{ json: { content } }];` với `content` là biến chứa bài viết. Demo này dán thẳng bài báo vào cho nhanh. Ở chỗ này các bạn có thể thay bằng node đọc Google Docs, đọc file PDF, hoặc bất kỳ nguồn nào; cũng có thể đặt trigger hẹn giờ hay trigger khi có file mới để tự động hoá.
3. **Pinecone Vector Store**, chọn thao tác thêm document vào vector store:
   - Tạo credential bằng API key của Pinecone. Nếu lần kiểm tra kết nối đầu tiên báo lỗi, thử lại.
   - Chọn index vừa tạo.
   - Batch size là số document xử lý trong một lượt; giá trị 200 là rất thoải mái.
4. Gắn node **Embeddings** vào Pinecone Vector Store và chọn model `text-embedding-3-small`.
5. Gắn **Default Data Loader** làm document loader. Chọn kiểu dữ liệu nguồn (JSON hoặc binary) và để nó nạp toàn bộ dữ liệu đầu vào.
6. Ở phần **text splitting** của data loader:
   - Chế độ đơn giản (Simple): tự cắt mỗi 1000 ký tự. Theo tài liệu n8n, chế độ này dùng sẵn Recursive Character Text Splitter với chunk size 1000 và overlap 200, là điểm khởi đầu hợp lý cho đa số tài liệu.
   - Chế độ custom: tự gắn một node text splitter. Các bạn **không nên cắt cứng theo ký tự** mà hãy dùng **Recursive Character Text Splitter**.

Về credential cho embedding: node embedding của n8n yêu cầu credential của OpenAI, nên demo này dùng API key của chính OpenAI. Nhớ rằng API key của OpenAI chỉ hiện để copy đúng một lần lúc tạo.

> **Lưu ý:** Vào tháng 10/2025, OpenRouter chưa có embedding model: đổi base URL của credential OpenAI sang OpenRouter thì bước kiểm tra credential qua được, nhưng khi chạy sẽ báo model embedding không được hỗ trợ. Tính đến tháng 11/2026, OpenRouter đã có API embedding riêng (`POST https://openrouter.ai/api/v1/embeddings`) với nhiều model, trong đó có `openai/text-embedding-3-small`; danh sách đầy đủ lấy ở `https://openrouter.ai/api/v1/embeddings/models`. API này xuất hiện sớm nhất là từ đầu tháng 12/2025. Về phía n8n, chưa có node embedding chính thức dành cho OpenRouter. Trên diễn đàn n8n, cách đổi Base URL của node Embeddings OpenAI thành `https://openrouter.ai/api/v1` rồi tự gõ tên model cho kết quả không đồng nhất: có người chạy được, có người vẫn gặp lỗi `MODEL_NOT_FOUND` (báo cáo gần nhất là tháng 7/2026). Nếu các bạn muốn chắc chắn chạy được ngay thì vẫn dùng API key của OpenAI như trong demo. Nguồn: [tài liệu embeddings của OpenRouter](https://openrouter.ai/docs/api/reference/embeddings), [thảo luận trên diễn đàn n8n](https://community.n8n.io/t/openrouter-embeddings-model-node/217612).

### Bước 3: chọn chunk size và overlap

Text splitter có hai tham số:

- **Chunk size:** độ dài tối đa của mỗi chunk.
- **Chunk overlap:** phần gối đầu giữa hai chunk liền nhau.

Để các bạn dễ quan sát, demo này cố ý đặt rất nhỏ: chunk size 60 và overlap 10.

**Đơn vị là ký tự.** Nhiều người hay nhầm con số này là "60 từ" hoặc "60 token", nhưng tài liệu n8n ghi rõ chunk size của node này là số **ký tự** (character) trong mỗi chunk. Con số trong demo cũng xác nhận điều đó: bài báo dài khoảng hai nghìn token mà chia ra tới 88 chunk, tức mỗi chunk chỉ chừng 50 đến 60 ký tự; nếu là 60 từ mỗi chunk thì chỉ ra khoảng hai chục chunk. Trong tiếng Việt, 60 ký tự chỉ là khoảng 12 đến 13 tiếng, chưa trọn một câu. Điều này giải thích vì sao kết quả ở Bước 6 kém.

Overlap hoạt động như sau:

```mermaid
flowchart LR
    A["Chunk 1<br/>ký tự 1 đến 60"] --> B["Chunk 2<br/>ký tự 51 đến 110"] --> C["Chunk 3<br/>ký tự 101 đến 160"]
```

Mỗi chunk lặp lại 10 ký tự cuối của chunk trước, để nội dung giữa các chunk nối được với nhau và không bị đứt ý ở chỗ cắt.

Sơ đồ trên là trường hợp lý tưởng. Chữ "recursive" trong tên node nghĩa là nó không cắt đúng tại ký tự thứ 60 mà cố giữ nguyên đoạn văn, rồi tới câu, rồi tới từ càng lâu càng tốt: nó thử tách theo ranh giới lớn trước, phần nào còn dài quá chunk size mới tách tiếp theo ranh giới nhỏ hơn. Vì vậy chunk thực tế thường ngắn hơn 60 ký tự và không bị cắt giữa một từ. Đó là lý do nên dùng node này thay cho kiểu cắt cứng theo ký tự.

### Bước 4: chạy luồng nạp

Bấm chạy. Với bài báo trong demo:

- Text splitter chia ra **88 chunk** (đánh số 0 đến 87).
- Mỗi chunk đi qua embedding model và trở thành một vector toàn số. Các bạn mở ra xem được nhưng không đọc được bằng mắt.
- Các vector được lưu lên index của Pinecone.

Về chi phí: một hiểu lầm phổ biến là embedding khá đắt, vì đây là phần có giá trị của hệ thống. Thực tế **embedding rất rẻ**:

- Theo bảng giá của OpenAI, `text-embedding-3-small` có giá **0,02 USD cho 1 triệu token**. Bài báo trong demo khoảng hai nghìn token, tính cả phần overlap thì lượt nạp tốn chưa tới 0,0001 USD. Tài liệu của OpenAI ước lượng 1 USD embedding được khoảng 62.500 trang văn bản với model này.
- So với sinh văn bản thì embedding rẻ hơn nhiều: model chat giá mềm dùng trong bài đã là 0,8 USD cho 1 triệu token output, gấp 40 lần.
- Hiểu lầm thường đến từ việc đọc nhầm trang usage của OpenAI. Trang này hiện tổng chi trong ngày, ví dụ 0,52 USD, và con số đó không đổi sau khi chạy thêm lượt nạp: nó nhiều khả năng là chi phí của những việc khác trước đó, còn lượt nạp có thể chưa được tính vào.

Chi phí thật sự của một hệ thống RAG thường nằm ở chỗ khác: token của LLM ở mỗi câu hỏi (system message, lịch sử, các chunk truy xuất được), phí lưu trữ và truy vấn của vector database khi dữ liệu lớn, và việc phải embedding lại toàn bộ kho tài liệu mỗi khi đổi embedding model hay đổi cách chia chunk.

Các bạn vẫn nên cân nhắc embedding model khác, nhưng lý do chính nên là **chất lượng với tiếng Việt** chứ không phải giá: các bạn nên thử vài model đa ngôn ngữ trên chính dữ liệu của mình rồi so kết quả truy xuất.

### Bước 5: gắn vector store làm tool cho agent

1. Gỡ Code tool ở phần trước ra khỏi agent.
2. Gắn **Pinecone Vector Store** vào chân Tool của AI Agent, chọn đúng index vừa nạp. Trong tài liệu n8n, chế độ này của node có tên "Retrieve Documents (As Tool for AI Agent)"; luồng nạp ở Bước 2 dùng chế độ "Insert Documents".
3. Tăng **limit** (số chunk trả về mỗi lần truy vấn), ví dụ 5.
4. Gắn node Embeddings cho vector store này và chọn **đúng model đã dùng lúc nạp**. Khác model thì vector lệch nhau và tìm không ra.
5. Viết description cho tool (thiếu description thì n8n báo lỗi):

```text
Dùng để tìm các thông tin về bão Matmo.
```

### Bước 6: hỏi thử và đọc log

Hỏi thử: "Kịch bản thứ hai khi di chuyển của bão Matmo là gì?"

Những gì diễn ra, nhìn theo log:

1. Agent kiểm tra memory.
2. Agent gọi tool vector store. Câu truy vấn được embedding thành vector, Pinecone trả về 5 chunk gần nhất.
3. Thấy thông tin chưa đủ, agent **tự viết lại câu truy vấn cho rõ hơn và gọi tool thêm một lần nữa**.
4. Agent tổng hợp và trả lời.

Về token: thay vì hơn 2.300 token cho cả bài viết như ở thí nghiệm trước, mỗi lần gọi model giờ chỉ mang theo vài chunk nhỏ, nên số prompt token giảm. Với tài liệu càng lớn thì mức tiết kiệm càng rõ. Chiều ngược lại cũng cần biết: với một tài liệu ngắn cỡ bài báo này, RAG chưa chắc rẻ hơn, vì mỗi lần agent gọi tool là thêm một lần gọi LLM mang theo toàn bộ system message và lịch sử. RAG có lợi khi kho tài liệu lớn hơn nhiều so với lượng thông tin một câu hỏi cần.

Về chất lượng: **câu trả lời trong demo chưa đúng**, agent báo chưa tìm thấy chi tiết về kịch bản thứ hai. Có ba nguyên nhân:

- Sức mạnh của model đang dùng.
- Chunk quá nhỏ (60 ký tự) nên mỗi chunk không chứa đủ thông tin, agent phải truy vấn nhiều lần mà vẫn không gom đủ.
- Limit thấp: mỗi lần truy vấn chỉ lấy 5 chunk. Năm chunk 60 ký tự cộng lại mới khoảng 300 ký tự, tức vài câu.

Câu hỏi thử này cũng chưa hay: nó dùng gần như nguyên chữ trong tài liệu, nên chưa cho thấy điểm mạnh của vector search là tìm theo ngữ nghĩa. Một câu hỏi thử tốt hơn là câu diễn đạt lại bằng từ khác, ví dụ hỏi "bão có thể đi theo những hướng nào" thay vì lặp lại chữ "kịch bản".

### Chọn chunk size thế nào

Không có con số đúng cho mọi trường hợp; các bạn quyết định theo loại dữ liệu:

| Chunk | Hậu quả |
|---|---|
| Quá lớn (ví dụ khoảng 500 từ mỗi chunk) | Mỗi lần truy xuất mang theo nhiều nội dung thừa, không tối ưu token |
| Quá nhỏ | Mỗi chunk quá ngắn, mất rất nhiều thông tin, khó trả lời đúng |

Con số "500 từ là quá lớn" là ước lượng theo kinh nghiệm của mình, không phải một ngưỡng chuẩn. Để có mốc so sánh: mặc định của n8n là 1000 ký tự với overlap 200, tức mỗi chunk dài cỡ một đoạn văn. Cách làm thực tế là bắt đầu từ mặc định này, chuẩn bị sẵn khoảng mười câu hỏi mà các bạn biết đáp án, rồi đổi chunk size, overlap và limit và xem cấu hình nào truy xuất đúng đoạn nhiều nhất. Một nguyên tắc dễ nhớ: một chunk nên đủ dài để tự nó mang trọn một ý, đọc riêng vẫn hiểu.

---

## Vector search hoạt động thế nào

Tóm lại, cơ chế của RAG gồm bốn bước:

1. **Lúc nạp:** thông tin được chia nhỏ. Mỗi đoạn đi qua **text embedding** để đổi từ text thành vector, rồi được lưu vào vector database.
2. **Lúc hỏi:** câu truy vấn cũng được đổi thành vector bằng **cùng embedding model**.
3. Vector database dùng một công thức toán học để tính hai vector có gần nhau hay không (phép tính cosine giữa hai vector). Hai vector cùng hướng nghĩa là đoạn văn bản đó khớp với nội dung đang tìm.
4. Các đoạn khớp nhất được đưa cho LLM. LLM xử lý ngôn ngữ tự nhiên rất tốt, nên chỉ cần có đúng thông tin là nó trích xuất và trả lời được.

Điểm cốt lõi: so sánh vector là so sánh theo **ngữ nghĩa**, không phải theo từng chữ.

Để hình dung: embedding model được huấn luyện sao cho những câu gần nghĩa cho ra vector gần nhau. Lấy ba câu "bão mạnh cấp 11 khi đổ bộ", "sức gió lúc vào đất liền rất lớn" và "giá vàng hôm nay tăng". Hai câu đầu gần như không chung chữ nào nhưng vector của chúng chỉ về gần cùng một hướng; câu thứ ba chỉ về hướng khác hẳn. Phép đo ở bước 3 có tên đầy đủ là **cosine similarity**: cosine của góc giữa hai vector, càng gần 1 thì hai vector càng cùng hướng, tức hai đoạn văn càng gần nghĩa. Vector database tính điểm này giữa vector của câu hỏi với các vector đã lưu rồi trả về những chunk có điểm cao nhất, số lượng bằng limit các bạn đặt.

### Vector search, full-text search và hybrid search

Một câu hỏi hay gặp là có dùng full-text search thay cho vector search được không (xem thêm ở phần [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)). Điểm yếu của full-text là nó không tìm ra câu cùng nghĩa khác chữ, nhưng mỗi cách có chỗ mạnh riêng:

| Cách tìm | So khớp theo | Mạnh ở | Yếu ở |
|---|---|---|---|
| Full-text search (BM25, ví dụ Elasticsearch) | Từ xuất hiện trong văn bản | Từ khoá chính xác: mã sản phẩm, tên riêng, mã lỗi, số hiệu văn bản | Câu hỏi diễn đạt bằng từ khác với tài liệu |
| Vector search | Ngữ nghĩa qua embedding | Câu hỏi tự nhiên, từ đồng nghĩa, diễn đạt lại | Chuỗi ký tự cần khớp chính xác, thuật ngữ hiếm mà embedding model không nắm được |
| Hybrid search | Kết hợp cả hai rồi trộn kết quả | Bù điểm yếu của từng cách | Phức tạp hơn khi dựng và tinh chỉnh |

Tài liệu của Pinecone tóm lại rằng mỗi phương pháp bỏ sót những thứ phương pháp kia bắt được, và hybrid search sinh ra để lấp khoảng trống đó. Trong các hệ thống RAG chạy thật, hybrid search (thường kèm thêm một bước rerank để sắp lại kết quả) là lựa chọn phổ biến; vector search thuần như trong demo là điểm bắt đầu để hiểu cơ chế. Cũng cần biết ranh giới giữa hai loại công cụ đã mờ đi: các search engine full-text nay hỗ trợ cả vector search, và các vector database cũng hỗ trợ tìm theo từ khoá.

Hai liên hệ thực tế:

- **Các công cụ AI coding cũng có RAG bên trong.** Chúng index source code của các bạn để biết đoạn code từ dòng nào đến dòng nào nói về cái gì, rồi dùng bộ index đó giúp AI nắm context. Source code tổ chức chuẩn thì phần này càng hiệu quả.
- **Chatbot doanh nghiệp.** Các công ty đang dựng rất nhiều agent chatbot bằng cách nạp tài liệu quy trình bán hàng, chăm sóc khách hàng và nói chung là mọi thông tin mà AI không có sẵn vào vector database, để AI truy xuất rồi trả lời.

Phần RAG trong bài này chỉ ở mức cơ bản. Mục đích là để các bạn hiểu cơ chế; tự dựng một vector store như trên không khó.

---

## Lỗi thường gặp và mẹo

- **File service quá lớn.** Một class nhiều method dài cả nghìn dòng buộc AI đọc toàn bộ dù chỉ sửa một luồng. Hãy chia theo luồng, mỗi file một nhiệm vụ, đặt tên file nói rõ việc nó làm.
- **File master context phình to.** Đừng chép code mẫu của mọi pattern vào. Ghi tên pattern và link sang file, để AI chỉ đọc khi cần.
- **Rule càng dài càng tốt là hiểu sai.** Rule nằm trong system prompt và được nạp lại liên tục; rule dài làm dày context ở mọi lượt gọi.
- **Bê nguyên bộ rule của người khác.** Thường không hợp và chỉ làm tăng context. Hãy kiểm tra năng lực nội tại của AI trước, thấy sai ở đâu thì thêm rule ở đó, từng chút một.
- **Để Always Apply cho rule chuyên biệt.** Rule viết doc mà gắn vào mọi cuộc chat là tốn token vô ích. Dùng Apply to Specific Files với pattern đường dẫn.
- **Rule không được nạp.** Kiểm tra pattern trước tiên. Mở một file khớp pattern và xem ký hiệu rule có hiện trong khung chat không. Cần thì gõ `@` để đính rule bằng tay.
- **Thêm câu chào cố định vào rule** để biết ngay rule có đang chạy hay không.
- **Thêm rule "summarize việc đã xong và chưa xong sau mỗi task".** Đây là rule mình thấy hữu ích nhất để giữ mạch công việc trong context.
- **Tin tuyệt đối vào document do AI viết.** AI hay bịa chi tiết khi viết tài liệu. Luôn dò lại ràng buộc, enum, danh sách trường với source code.
- **Tách file khi đã quá lớn.** Lệnh refactor và tách file buộc AI đọc toàn bộ nên rất hao token, và file cỡ 10.000 dòng rất dễ làm AI ảo giác. Tách sớm, khi file còn nhỏ.
- **Mở chat mới khi đổi việc.** Bấm `+` để bỏ context cũ. Ở ngưỡng context lớn (80k đến 100k token) AI kém đi rõ rệt.
- **Chọn model context rộng khi viết document.**
- **Đặt credit limit cho API key** trên OpenRouter khi chỉ để thử nghiệm.
- **Model free bị rate limit.** Đổi sang model khác.
- **HTTP tool tải HTML rất tốn token.** Có API hoặc RSS thì ưu tiên dùng.
- **Memory làm context lớn dần.** Mỗi lượt chat gửi lại các lượt trước; hội thoại càng dài càng tốn tiền.
- **Dimension không khớp.** Dimension của index trong vector database phải bằng dimension embedding model trả về, nếu không sẽ lỗi khi ghi.
- **Embedding model lúc hỏi khác lúc nạp.** Kết quả tìm kiếm sẽ lệch, không ra đúng đoạn.
- **Chunk quá nhỏ hoặc quá lớn.** Quá nhỏ thì mất thông tin, quá lớn thì thừa token. Thử và điều chỉnh theo loại dữ liệu.
- **Nhầm đơn vị của chunk size.** Trong Recursive Character Text Splitter của n8n, chunk size tính bằng ký tự, không phải từ hay token. Chunk size 60 nghĩa là mỗi chunk chưa trọn một câu.
- **Tưởng embedding là phần đắt.** Embedding rẻ hơn sinh văn bản rất nhiều (0,02 USD cho 1 triệu token với `text-embedding-3-small`). Khi xem trang usage, hãy lọc theo model và theo thời điểm để không nhầm với chi phí của việc khác.
- **Tool thiếu description.** Model dựa vào description để quyết định gọi tool; viết rõ tool dùng để tìm thông tin gì.

---

## Câu hỏi thường gặp

**Rule có phải là system prompt không?**
Đúng. Rule được nhét vào system prompt. Điểm khác là trong Cursor và Windsurf còn có lớp system prompt gốc của hãng mà các bạn không sửa được. Rule của các bạn là lớp phía trên, có mức ưu tiên thấp hơn, nên đôi khi AI không tuân thủ.

**System prompt khác gì một câu dặn trong prompt thông thường?**
System prompt giống một lời nhắc được nạp lại ở mỗi lần gọi LLM trong vòng lặp của agent. Vì liên tục được nhắc lại nên nó bám hơn một câu nói một lần trong hội thoại.

**Nên dùng kiểu áp dụng nào cho project rule?**
Mình hay dùng Apply to Specific Files nhất vì đáng tin cậy. Apply Intelligently tiết kiệm token nhưng AI bỏ qua rất dễ. Always Apply chỉ hợp với rule thật sự chung. Apply Manually dùng khi các bạn muốn chủ động đính rule.

**Vì sao trong cùng một cuộc chat, lượt sau AI không chào theo rule nữa?**
Vì đó là lượt tiếp tục công việc. Chỉ dẫn "đầu tiên hãy chào" đã được thực hiện ở lượt đầu. Nếu muốn lượt nào cũng chào, các bạn ghi rõ "every time" trong rule.

**Rule "mỗi file dưới 250 dòng" có còn nên dùng?**
Rule này từng rất hiệu quả khi Windsurf đọc file theo chunk 250 dòng, nhưng về sau các công cụ không còn tuân thủ. Ý tưởng giữ file ngắn thì vẫn đúng; cách đảm bảo nó bây giờ là kiến trúc và cách chia file.

**Vì sao n8n không phải là một phần chính của khoá?**
Vì n8n rất dễ và chủ yếu phục vụ nhóm low-code, no-code. Khoá học hướng tới developer dùng AI cho việc lập trình. n8n được dùng trong bài này như một công cụ trực quan để nhìn thấy agent chạy.

**Memory của agent thực chất là gì?**
Là việc lấy lại các lượt chat cũ (theo session ID) và nhét vào context ở mỗi lần gọi. Model không tự nhớ gì cả.

**Vì sao không đưa luôn cả tài liệu vào context cho đơn giản?**
Với tài liệu nhỏ thì được, và model trả lời đúng. Nhưng mỗi câu hỏi sẽ phải trả tiền cho toàn bộ tài liệu, và với kho tri thức thật thì vượt xa context window, đồng thời làm giảm độ chính xác. RAG chỉ lấy vài đoạn liên quan.

**Dùng full-text search (ví dụ Elasticsearch, hoặc truy vấn MySQL) để làm RAG được không?**
Được, nhưng "đúng mà không đúng". Full-text search không phải vector search. Full-text vẫn ra kết quả khi câu truy vấn thiếu vài chữ ở giữa hoặc sai thứ tự chữ so với văn bản gốc, vì nó khớp theo từ. Nhưng nếu người dùng hỏi một câu **cùng nghĩa mà dùng từ khác** thì full-text không ra. Ví dụ tài liệu viết về việc dùng MCP truy xuất vào MySQL để làm RAG, còn người dùng hỏi "dùng database để làm RAG được không": full-text sẽ không tìm ra đoạn đó. Các bạn không thể bắt người dùng hỏi đúng từng chữ trong tài liệu, nên cần phép so khớp theo ngữ nghĩa của vector. Ngược lại, full-text mạnh hơn vector khi cần khớp chính xác mã, tên riêng hay thuật ngữ hiếm. Vì vậy nhiều hệ thống RAG dùng hybrid search, kết hợp cả hai; xem bảng so sánh ở phần [Vector search hoạt động thế nào](#vector-search-hoạt-động-thế-nào).

**Vì sao câu trả lời RAG trong demo lại sai?**
Có ba lý do: model dùng trong demo không mạnh, chunk size đặt quá nhỏ (cố ý, để minh hoạ) nên mỗi chunk thiếu thông tin, và limit thấp nên agent phải truy vấn nhiều lần. Tăng chunk size lên có thể sẽ ổn.

**Embedding có đắt không?**
Không. Nhiều người nghĩ embedding khá tốn tiền vì nhìn tổng chi trên trang usage, nhưng con số đó nhiều khả năng không phải của lượt nạp vừa chạy. Theo bảng giá của OpenAI, `text-embedding-3-small` giá 0,02 USD cho 1 triệu token, nên nạp một bài báo chỉ tốn một phần rất nhỏ của một cent. Chi tiết ở [Bước 4 của Demo 7](#bước-4-chạy-luồng-nạp).

---

## Bài tập thực hành

**Bài 1: tạo một project rule gắn theo file và kiểm tra nó có ăn.**
Trong một project bất kỳ, tạo file `.cursor/rules/swagger.mdc` theo ví dụ ở phần [Cấu tạo của một file rule](#cấu-tạo-của-một-file-rule), với `globs: docs/**/*.yaml`. Thêm tạm một dòng yêu cầu AI chào theo một tên và vai trò các bạn tự đặt. Tạo `docs/openapi.yaml` và `docs/a/test.yaml`, mở từng file và xác nhận rule được đính vào khung chat. Sau đó cố ý sửa pattern cho sai (ví dụ đổi thành `doc/**/*.yaml`) và quan sát rule biến mất. Kết quả cần có: các bạn giải thích được vì sao rule ăn hoặc không ăn trong từng trường hợp. Nếu công cụ của các bạn không phải Cursor, làm bài tương đương bằng cơ chế rule theo glob của công cụ đó.

**Bài 2: viết OpenAPI doc, rà lỗi, rồi bổ sung rule.**
Dùng rule ở Bài 1 để AI viết tài liệu OpenAPI cho một module trong project của các bạn. Chọn ba chi tiết trong tài liệu (một ràng buộc độ dài, một enum, danh sách trường của một request body) và đối chiếu với source code. Với mỗi chỗ sai tìm được, thêm đúng một dòng rule nhắm vào kiểu lỗi đó rồi chạy lại trong một chat mới. Kết quả cần có: danh sách lỗi tìm được và dòng rule tương ứng. Nếu không tìm ra lỗi nào, ghi lại điều đó; nó cũng là một kết quả, đúng với cách "kiểm tra năng lực nội tại trước" ở Demo 1.

**Bài 3: đo lợi ích của việc tách file.**
Yêu cầu AI tách file OpenAPI ở Bài 2 theo module như Demo 2. Trước và sau khi tách, mở một chat mới, thêm một trường vào model rồi dùng cùng một prompt "I have updated some fields in ... model. Update OpenAPI docs." Ghi lại ở mỗi lần: AI đọc những file nào và lượt chạy tốn bao nhiêu token. Kết quả cần có: một bảng so sánh hai lần chạy và một câu kết luận của các bạn.

**Bài 4: dựng agent trên n8n và đọc log.**
Dựng lại agent ở Demo 3 đến Demo 5: chat model qua OpenRouter (nhớ đặt credit limit cho API key), Simple Memory với 10 lượt, system message do các bạn tự viết. Chat ba lượt rồi mở log của lượt thứ ba. Kết quả cần có: các bạn chỉ ra được trong dữ liệu gửi lên model đâu là system message, đâu là lịch sử lấy từ memory, đâu là tin nhắn mới, và giải thích vì sao số prompt token tăng dần qua từng lượt.

**Bài 5: thử nghiệm chunk size trong RAG.**
Dựng luồng nạp và luồng hỏi như Demo 7 với một tài liệu tiếng Việt dài khoảng một đến hai trang. Soạn năm câu hỏi mà các bạn biết đáp án, trong đó ít nhất hai câu diễn đạt bằng từ khác với tài liệu. Chạy ba cấu hình chunk size và overlap (theo ký tự): 60 và 10, 300 và 50, 1000 và 200. Mỗi lần đổi cấu hình phải nạp vào một index mới hoặc xoá dữ liệu cũ trước khi nạp lại. Kết quả cần có: bảng ghi số chunk tạo ra và số câu trả lời đúng của từng cấu hình, kèm nhận xét cấu hình nào hợp với tài liệu của các bạn và vì sao.

---

## Tóm tắt

- **Kiến trúc phục vụ cả AI.** File ngắn, đơn nhiệm, tên rõ ràng giúp AI đọc đúng file và không loãng context. Đây là tác dụng mới của kiến trúc, bên cạnh dễ bảo trì và dễ scale.
- **Hexagonal** chỉ có hai lớp: lõi bên trong (domain, service) và bên ngoài (controller ở phía driving, repository và các adapter ở phía driven). Hai lớp nối qua interface (port), dependency hướng vào tâm theo nguyên lý dependency inversion. Thứ tự làm: domain, service, rồi mới tới infra. Service chia command và query.
- **File master context** nên ngắn: ghi tên pattern và link sang file thay vì chép code. Bổ sung dần mỗi khi AI làm sai.
- **Rule là prompt nằm trong system prompt.** Có global rule và project rule. Rule của các bạn đứng sau system prompt gốc của hãng về mức ưu tiên. Rule được nạp lại liên tục nên bám, nhưng cũng vì vậy mà rule dài rất tốn context.
- **Bốn kiểu áp dụng project rule trong Cursor:** Always Apply, Apply Intelligently, Apply to Specific Files, Apply Manually. Kiểu theo pattern file đáng tin cậy nhất. Kiểu áp dụng được quyết định bởi ba trường frontmatter `description`, `globs`, `alwaysApply` trong file `.mdc`. Tính đến 11/2026 còn có AGENTS.md là lựa chọn Markdown thuần dùng chung được cho nhiều công cụ.
- **Viết rule theo lỗi thực tế:** kiểm tra năng lực nội tại của AI trước, sai đâu thêm rule đó. Rule mình thấy hữu ích nhất: summarize việc đã xong và chưa xong sau mỗi task.
- **Tài liệu cũng cần kiến trúc.** File OpenAPI nên tách theo module và theo loại (path, schema) khi còn nhỏ. Sau khi tách, AI chỉ đọc và sửa đúng file liên quan. Luôn rà lại document do AI viết.
- **Một agent trên n8n** gồm chat model (bắt buộc), memory và tool, cộng với system message. Mỗi lần gọi model đều gửi kèm system message và lịch sử chat lấy từ memory.
- **Tool** cho agent khả năng làm việc: HTTP Request, Code, vector store, MCP. Description quyết định model có gọi đúng tool hay không.
- **RAG** tồn tại vì không thể nhét cả kho tri thức vào context. Nạp: chia chunk, embedding, lưu vào vector database. Hỏi: embedding câu hỏi bằng cùng model, tìm vector gần nhất theo cosine, đưa vài chunk cho LLM.
- **Các điểm dễ sai khi làm RAG:** dimension của index phải khớp embedding model; lúc nạp và lúc hỏi dùng cùng một embedding model; chunk size phải hợp với dữ liệu và trong n8n được tính bằng ký tự.
- **Embedding rẻ.** Giá embedding thấp hơn nhiều so với sinh văn bản; chi phí của RAG chủ yếu nằm ở token LLM mỗi lượt hỏi và ở vector database khi dữ liệu lớn.
- **Vector search so theo ngữ nghĩa, full-text search so theo từ.** Full-text không tìm ra câu cùng nghĩa khác chữ, còn vector search kém ở chỗ cần khớp chính xác từ khoá. Hybrid search kết hợp cả hai.

---

[← Bài trước](04-mcp-va-demo.md) · [Mục lục](README.md) · [Bài tiếp →](08-claude-code-commands-va-subagents.md)
