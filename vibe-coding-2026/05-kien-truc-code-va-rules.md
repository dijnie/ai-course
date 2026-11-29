# Bài 5: Kiến trúc code cho AI, Rules, AGENTS.md và Agent Skills

[← Bài trước](04-mcp-noi-agent-voi-cong-cu.md) · [Mục lục](README.md) · [Bài tiếp →](06-tro-ly-ai-tu-chu-openclaw-hermes.md)

Bài này có hai nửa nối với nhau bằng một ý chung: **cho agent đúng thứ nó cần đọc, vào đúng lúc nó cần**. Nửa đầu nhìn kiến trúc code (hexagonal, cách chia module) dưới góc độ đó: source code tổ chức tốt thì agent tự tìm được đúng file. Nửa sau nói về những chỉ dẫn các bạn viết cho agent: **rule** của AI editor, file **AGENTS.md** dùng chung giữa các agent, và **Agent Skills**. Ba thứ này khác nhau ở thời điểm được nạp vào context, và chọn đúng loại là một quyết định về context chứ không phải về sở thích. Cuối bài là hai demo viết và tách tài liệu OpenAPI để các bạn thấy kiến trúc và rule phối hợp với nhau thế nào.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Vì sao kiến trúc code quan trọng với AI](#vì-sao-kiến-trúc-code-quan-trọng-với-ai)
- [Hexagonal architecture nhìn nhanh](#hexagonal-architecture-nhìn-nhanh)
- [Tổ chức một module trong thực tế](#tổ-chức-một-module-trong-thực-tế)
- [Master context có link file](#master-context-có-link-file)
- [Rule là gì và quan hệ với system prompt](#rule-là-gì-và-quan-hệ-với-system-prompt)
- [Rule trong Cursor](#rule-trong-cursor)
- [Bốn kiểu áp dụng project rule](#bốn-kiểu-áp-dụng-project-rule)
- [User rule và bộ rule mình đang dùng](#user-rule-và-bộ-rule-mình-đang-dùng)
- [AGENTS.md chuẩn chung giữa các agent](#agentsmd-chuẩn-chung-giữa-các-agent)
- [Agent Skills](#agent-skills)
- [Khi nào dùng cái nào](#khi-nào-dùng-cái-nào)
- [Demo 1: viết OpenAPI doc với project rule](#demo-1-viết-openapi-doc-với-project-rule)
- [Demo 2: tách file tài liệu lớn thành nhiều file nhỏ](#demo-2-tách-file-tài-liệu-lớn-thành-nhiều-file-nhỏ)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu vì sao chia file nhỏ, mỗi file một nhiệm vụ, giúp coding agent làm việc tốt hơn, và nắm ý chính của hexagonal architecture: lõi bên trong, adapter bên ngoài, dependency hướng vào tâm.
- Giữ được master context ngắn bằng kỹ thuật ghi tên pattern rồi link sang file, thay vì chép nội dung.
- Hiểu rule thực chất là phần chỉ dẫn các bạn được viết thêm bên cạnh system prompt của hãng, và vì sao rule dài gây hại cho context.
- Viết được project rule cho Cursor (file `.mdc`, ba trường frontmatter, bốn kiểu áp dụng), phân biệt project rule, user rule và team rule.
- Viết được một file `AGENTS.md` dùng chung cho nhiều agent, và một Agent Skill theo chuẩn mở.
- Chọn đúng cơ chế cho từng loại chỉ dẫn: luôn bật, gắn theo file, hay chỉ nạp khi cần.
- Dùng rule gắn theo đường dẫn để agent viết, tách và cập nhật tài liệu OpenAPI.

## Chuẩn bị

- Kiến thức các bài trước: context window và master context ([Bài 3](03-context-engineering-cho-du-an.md)), MCP và đặc biệt là vai trò của description ([Bài 4](04-mcp-noi-agent-voi-cong-cu.md)).
- **Cursor** đã đăng nhập. Phần rule của bài bám theo [tài liệu Rules của Cursor](https://cursor.com/docs/rules). Nếu các bạn dùng công cụ khác, bảng ở phần [Khi nào dùng cái nào](#khi-nào-dùng-cái-nào) chỉ ra cơ chế tương đương.
- Một project backend có ít nhất hai module. Ví dụ trong bài dùng một project NestJS với TypeORM, có module `todo` và `user`. Chưa có thì các bạn nhờ agent dựng một project như vậy bằng prompt ở đầu [Demo 1](#demo-1-viết-openapi-doc-với-project-rule).
- Git đã khởi tạo trong project, để xem diff và quay lui sau mỗi lượt agent chạy.
- Một extension xem trước tài liệu OpenAPI trong editor. Các bạn tìm chữ "OpenAPI" hoặc "Swagger" trong kho extension và chọn một cái có lượt cài cao.

---

## Vì sao kiến trúc code quan trọng với AI

Kiến trúc vốn giúp developer viết phần mềm dễ bảo trì và dễ scale. Khi làm việc với coding agent, kiến trúc có thêm một tác dụng nữa: **giúp agent nắm source code mà không tốn context**.

Theo kinh nghiệm của mình, thứ hỗ trợ agent nhiều nhất chưa hẳn là bản thân kiến trúc, mà là **cách chia file**. File càng ngắn và càng đơn nhiệm thì agent làm việc càng tốt.

| Cách tổ chức | Điều xảy ra khi agent làm việc |
|---|---|
| Một class service lớn, nhiều method, file dài vài trăm đến cả nghìn dòng | Agent phải đọc rất nhiều mới biết trong file có gì. Dù chỉ sửa một luồng, nó vẫn phải lội qua toàn bộ file. |
| Mỗi luồng nghiệp vụ một file ngắn, tên file nói rõ nhiệm vụ | Agent nhìn tên file là biết cần đọc file nào, nạp đúng phần context cần thiết. |

Công cụ tìm kiếm trong codebase của editor giúp agent tìm ra file nhanh, nhưng không giúp gì khi file quá lớn: tìm ra rồi thì agent vẫn phải đọc. Một file nghìn dòng được đọc ba lần trong một phiên là ba lần chiếm chỗ trong context.

Dùng AI vì vậy không cần mẹo gì cầu kỳ. Source code tổ chức tốt thì agent làm việc ổn, và phần còn lại của bài chỉ là cách tổ chức cho tốt.

---

## Hexagonal architecture nhìn nhanh

Kiến trúc mình dùng thuộc họ **clean architecture**, trong bài này gọi là **hexagonal**. Nói cho chính xác thì hexagonal (tên đầy đủ là ports and adapters) và clean architecture là hai kiến trúc do hai tác giả khác nhau đề xuất, khác nhau ở số lớp và cách đặt tên, nhưng chung một nguyên tắc cốt lõi: dependency hướng vào trong. Với mục đích của bài, các bạn coi chúng như nhau cũng được. Cách tổ chức ở đây nghiêng về **DDD** (domain-driven design) nên có thư mục `domain`, nhưng bài không đi sâu vào DDD.

### Chỉ có hai lớp

Hình vẽ kinh điển của hexagonal có nhiều vòng, nhưng thực chất chỉ có hai lớp:

- **Lớp bên trong (core).** Gồm phần khai báo model (class chứa dữ liệu, hoặc cao hơn là domain model có logic và gom nhiều entity) và phần **service**, nơi các bạn viết business logic.
- **Lớp bên ngoài.** Gồm mọi thứ giao tiếp với thế giới: controller, repository, các adapter gọi dịch vụ khác.

Mục tiêu là khi viết business logic, các bạn không cần quan tâm database là gì, cũng không cần biết lời gọi đi vào bằng HTTP, WebSocket hay webhook.

Trong NestJS, HTTP controller là một ví dụ về **adapter đầu vào**. Một consumer nhận message từ hàng đợi cũng có thể gọi cùng use case. Hai adapter này xử lý hai giao thức khác nhau còn quy tắc nghiệp vụ nằm ở bên trong.

Nếu các bạn làm app có giao diện thì tương quan như sau: phần bên ngoài là presenter (thứ render cho người dùng) cùng phần lấy dữ liệu; phần bên trong là các store, hoặc BLoC nếu các bạn dùng BLoC pattern.

### Bên trái và bên phải

| Phía | Tên gọi | Gồm những gì |
|---|---|---|
| Bên trái | primary, hay driving | Mọi thứ **gọi vào**: HTTP, CLI, consumer |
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
        I["Interface (port): repository, search..."]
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

Lõi và adapter nối với nhau qua **interface** (interface của lập trình hướng đối tượng, không phải giao diện người dùng). Lõi chỉ nói chuyện với interface; lúc runtime adapter thật mới được gắn vào. Trong tài liệu về hexagonal, interface này gọi là **port**, class implement nó ở lớp ngoài gọi là **adapter**.

Ví dụ các bạn có một service search. Bên trong chỉ thấy một interface nhận từ khoá và trả về kết quả. Đứng từ bên trong, các bạn không biết và không cần biết phía sau là Solr, Elasticsearch hay thứ gì khác.

Mũi tên "dependencies go inward" trên hình chính là **nguyên lý dependency inversion**:

- **Cách thông thường:** viết tầng database trước, rồi tầng bên trong import vào dùng. Tầng bên trong lệ thuộc tầng bên ngoài.
- **Cách của hexagonal:** viết phần bên trong trước và khai báo interface. Tầng bên ngoài khi viết bắt buộc phải implement interface của bên trong. Sự lệ thuộc bị đảo lại.

Với agent, lợi ích là ranh giới rõ: khi các bạn giao "đổi cách lưu todo sang một bảng khác", agent chỉ cần đọc interface và một file repository, không phải đọc service.

---

## Tổ chức một module trong thực tế

### Chia module

Source code được tổ chức theo **module**: trong thư mục source có một thư mục `modules` chứa tất cả. Cách chia dễ nhất là theo **entity lớn** (ví dụ `user`, `todo`). Một số trường hợp chia theo **domain**, tức theo tên của luồng nghiệp vụ, sẽ hợp lý hơn.

Mỗi module gồm ba phần: domain, service và infrastructure.

```text
src/
└── modules/
    ├── user/
    └── todo/
        ├── domain/                    # entity, error, interface của repository
        │   ├── todo.entity.ts
        │   └── todo.repository.ts
        ├── services/                  # business logic
        │   ├── commands/
        │   │   ├── create-todo.service.ts
        │   │   └── update-todo.service.ts
        │   └── queries/
        │       └── list-todo.service.ts
        └── infra/
            ├── controllers/           # nhận request, kèm các DTO
            │   ├── todo.controller.ts
            │   └── dto/create-todo.dto.ts
            └── repositories/          # implement interface bằng TypeORM
                └── todo.typeorm-repository.ts
```

Controller (bên trái) và repository (bên phải) cùng thuộc lớp bên ngoài nên được gom chung vào thư mục `infra`.

### Thứ tự tạo một module mới

1. Tạo **domain** trước.
2. Tạo **service**. Tới bước này vẫn chưa biết bên ngoài dùng gì; service chỉ dùng interface.
3. Sau cùng mới viết **phần bên ngoài**: controller và repository.

Phần service chia thành hai loại:

- **Command:** các thao tác thêm, sửa, xoá dữ liệu.
- **Query:** các thao tác chỉ truy vấn dữ liệu.

Cách tách này là ý tưởng command-query separation (ở quy mô lớn hơn gọi là CQRS). Với agent, lợi ích trước mắt là tên file nói ngay nó đọc hay ghi dữ liệu: `create-todo` so với `list-todo`.

### Dependency injection lúc runtime

Trong project ví dụ, service tạo user dùng một interface kiểu "user command repository" có ba hàm create, update, delete. Bên trong service không có thứ gì liên quan đến ORM, database hay remote service.

Khi chạy, framework lo việc inject. Với NestJS, phần khai báo module có một **injection token** ứng với interface, trỏ tới class repository viết bằng TypeORM trong `infra`. Lúc runtime, class này được đưa vào service. Các bạn không bắt buộc phải dùng NestJS; viết tay thuần cũng làm được như vậy.

### DTO nhỏ và tên file là tín hiệu

Cùng cách tổ chức này áp dụng cho mọi ngôn ngữ. Một service viết bằng Go có module voucher chẳng hạn sẽ có `domain` (entity và error), `dto` (các lớp mang dữ liệu truyền vào) và `infra` (chia rõ controller và repository). Thoạt nhìn thấy rất nhiều file, nhưng mỗi file làm đúng một việc.

Hai điều đáng giữ:

- **DTO chỉ chứa đúng thứ thao tác cần.** DTO redeem voucher chỉ có thông tin cần để redeem; DTO đăng nhập chỉ có email và password. Càng nhiều trường thì càng phải lo thêm về bảo mật, và agent càng tốn context để đọc.
- **Tên file là tín hiệu cho agent.** Một file có thể dài hai ba trăm dòng mà vẫn ổn, miễn là nó làm một nhiệm vụ và tên nói đúng nhiệm vụ đó. Khi các bạn prompt, agent dựa vào tên để quyết định mở file nào.

---

## Master context có link file

[Bài 3](03-context-engineering-cho-du-an.md) đã hướng dẫn lập **master context**: file mô tả kiến trúc và quy ước của project để agent đọc trước khi làm việc. Bài này chỉ thêm một kỹ thuật để file đó không phình ra.

Có hai cách viết phần pattern trong master context:

| Cách | Ưu điểm | Nhược điểm |
|---|---|---|
| Chép code mẫu vào file | Có code nên agent làm rất chuẩn | File dài. Pattern nào cũng chép một ít thì file vượt nghìn dòng, và phiên nào cũng bị nạp toàn bộ. |
| Ghi tên pattern và **link sang file** chứa pattern đầy đủ | File ngắn. Cần pattern nào, agent dựa vào tên rồi tự mở đúng file đó | Agent phải đọc thêm một file khi cần |

Mình dùng cách thứ hai trong công việc hằng ngày. Một đoạn master context viết theo cách này:

```markdown
## Patterns

- Command service: mỗi use case một file trong `services/commands/`.
  For complete pattern, see `ai-doc/patterns/command-service.md`.
- Repository: interface nằm ở `domain/`, implement ở `infra/repositories/`.
  For complete pattern, see `ai-doc/patterns/repository.md`.
- Controller và DTO: for complete pattern, see `ai-doc/patterns/controller.md`.
```

Mỗi dòng chỉ tốn vài chục token nhưng đủ để agent biết pattern nào tồn tại và phải mở file nào khi cần. Tên pattern càng rõ thì agent càng chọn đúng file. Thư mục `ai-doc` là thư mục tài liệu cho agent đã lập ở Bài 3; các bạn đặt file pattern ở đâu cũng được, miễn đường dẫn trong master context đúng.

> **Lưu ý:** Hãy viết đường dẫn dạng chữ thường trong backtick như trên. Một số công cụ có cú pháp `@đường-dẫn` với ý nghĩa riêng: trong rule của Cursor, `@file` chỉ báo cho agent biết nơi cần đọc và nội dung không bị chèn vào prompt; còn trong `CLAUDE.md` của Claude Code, `@path` là lệnh import, nội dung file được nạp ngay từ đầu phiên. Dùng nhầm cú pháp import cho mọi pattern thì các bạn quay lại đúng vấn đề muốn tránh: nạp tất cả vào mọi phiên.

Kỹ thuật này là hạt nhân của mọi thứ ở nửa sau bài: ghi ít ở chỗ luôn được nạp, để phần chi tiết ở chỗ chỉ được đọc khi cần.

---

## Rule là gì và quan hệ với system prompt

**Rule cũng chỉ là prompt.** Đó là những chỉ dẫn các bạn viết một lần để công cụ tự đưa vào context, khỏi phải gõ lại ở mỗi cuộc chat.

Mỗi coding agent có một system prompt điều khiển hành vi, và context của nó có nhiều lớp:

```mermaid
flowchart TB
    A["System prompt của hãng<br/>(cách dùng tool, hành vi agentic)"]
    B["Chỉ dẫn của các bạn<br/>(rule, AGENTS.md, mô tả của các skill)"]
    C["Hội thoại: prompt, file đính kèm, kết quả tool"]
    A --> B --> C
```

- **Lớp trên cùng** do hãng viết và các bạn không sửa được.
- **Lớp chỉ dẫn** là phần các bạn được phép viết. Công cụ đặt nó ở đầu context, cùng chỗ với system prompt.

Hai lớp cùng bản chất, khác nhau ở **mức ưu tiên**. System prompt của hãng mạnh nhất, nên có những trường hợp agent không tuân thủ rule của các bạn. Rule là lời hướng dẫn, không phải cơ chế cưỡng chế: thứ gì bắt buộc phải đúng (không commit secret, test phải pass) thì cần một lớp kiểm tra thật như lint, test hay CI.

Vì sao rule "bám" hơn một câu dặn trong prompt? Như đã thấy ở vòng lặp agent trong [Bài 2](02-coding-agent-va-cach-giao-viec.md), mỗi lần gọi LLM thì toàn bộ phần đầu context lại được gửi đi. Rule nằm ở đó nên liên tục được nhắc lại, còn một câu dặn giữa hội thoại thì trôi dần ra xa.

Mặt trái cũng từ đó mà ra: rule **làm dày context ở mọi lượt gọi**. Prompt caching (cũng ở Bài 2) giảm tiền cho phần lặp lại, nhưng rule vẫn nằm trong context và vẫn chia sự chú ý của model với những thứ khác. Viết rule ngắn là nguyên tắc số một của cả bài này.

---

## Rule trong Cursor

Cursor có bốn nguồn chỉ dẫn, theo [tài liệu chính thức](https://cursor.com/docs/rules):

| Loại | Phạm vi | Nơi lưu | Ai quản lý |
|---|---|---|---|
| **Project Rules** | Một project | File `.mdc` trong `.cursor/rules/`, nằm trong Git | Cả team, qua code review |
| **User Rules** | Mọi project trên máy các bạn | Trang **Customize → Rules** của Cursor | Cá nhân |
| **Team Rules** | Mọi thành viên của tổ chức | Dashboard của Cursor, có ở gói Team và Enterprise | Admin |
| **AGENTS.md** | Một project hoặc một thư mục | File Markdown ở gốc project hoặc thư mục con | Cả team |

Khi các nguồn cùng áp dụng, Cursor gộp tất cả lại. Nếu chúng mâu thuẫn, thứ tự ưu tiên là **Team Rules, rồi Project Rules, rồi User Rules**. Admin còn có thể đánh dấu một team rule là bắt buộc; khi đó thành viên không tắt được nó.

Rule chỉ tác động tới Agent (khung chat). Tính năng gợi ý khi gõ (Cursor Tab) không đọc rule.

### Tạo một project rule

Có hai cách:

1. Trong khung chat của Agent, gõ `/create-rule` rồi mô tả rule các bạn muốn. Agent viết file và lưu vào `.cursor/rules/`.
2. Mở **Customize** ở thanh bên, vào **Rules**, bấm **Add Rule**.

Các bạn cũng có thể tự tạo file bằng tay, vì rule chỉ là một file văn bản. Thư mục `.cursor` chính là thư mục chứa `mcp.json` các bạn đã gặp ở Bài 4. Rule có thể chia thư mục con, ví dụ `.cursor/rules/backend/openapi.mdc`.

> **Lưu ý:** Project rule phải có đuôi `.mdc`. Một file `.md` thường đặt trong `.cursor/rules/` bị bỏ qua vì không có frontmatter. Đây là lý do phổ biến nhất khiến rule "không ăn" khi các bạn tự tạo file bằng tay.

### Cấu tạo của một file rule

File `.mdc` là Markdown có thêm khối **frontmatter** ở đầu (phần nằm giữa hai dòng `---`). Frontmatter có ba trường, và tổ hợp của chúng quyết định kiểu áp dụng:

| Trường | Ý nghĩa |
|---|---|
| `description` | Mô tả ngắn rule dùng để làm gì. Agent đọc mô tả này khi phải tự quyết định có dùng rule hay không. |
| `globs` | Pattern đường dẫn file, nhiều pattern cách nhau bằng dấu phẩy. Rule được nạp khi agent làm việc với file khớp pattern. |
| `alwaysApply` | `true` thì rule luôn được nạp; khi đó `globs` và `description` bị bỏ qua. |

Đây là file `.cursor/rules/openapi.mdc` hoàn chỉnh dùng cho hai demo cuối bài. Các bạn chép nguyên vào là chạy được:

````markdown
---
description: Quy ước viết và cập nhật tài liệu OpenAPI của project
globs: docs/**/*.yaml, docs/**/*.yml
alwaysApply: false
---

# OpenAPI docs

- Tài liệu nằm trong `docs/`, viết theo OpenAPI 3.1, định dạng YAML.
- Read DTO carefully to understand flow and validation rules.
- Chỉ mô tả field, enum và ràng buộc có thật trong source code. Không tự thêm.
  Không chắc thì ghi `TODO: verify` thay vì đoán.
- Mỗi module một file path (`docs/paths/<module>.yaml`) và một file schema
  (`docs/schemas/<module>.yaml`). File `docs/openapi.yaml` chỉ chứa `info`,
  `servers` và các `$ref` trỏ sang file con.
- Khi model hoặc DTO thay đổi, chỉ sửa các file tài liệu của module liên quan.
- Mọi response lỗi dùng chung schema `Error` trong `docs/schemas/common.yaml`.
````

Sáu dòng là đủ để bắt đầu. Các bạn thêm dòng mới mỗi khi bắt gặp agent sai một kiểu lỗi cụ thể.

---

## Bốn kiểu áp dụng project rule

Bảng dưới dùng tên hiển thị trong Cursor; cột thứ hai là frontmatter tương ứng.

| Kiểu | Frontmatter | Hoạt động | Nhận xét |
|---|---|---|---|
| **Always Apply** | `alwaysApply: true` | Rule được nạp vào mọi cuộc chat | Chỉ hợp với rule thật sự chung. Rule viết doc mà luôn bật là tốn token vô ích. |
| **Apply Intelligently** | `alwaysApply: false`, có `description`, không có `globs` | Agent đọc mô tả rồi tự quyết định có nạp rule hay không | Tiết kiệm token, nhưng phụ thuộc hoàn toàn vào chất lượng mô tả. Mô tả mơ hồ thì agent bỏ qua. |
| **Apply to Specific Files** | `alwaysApply: false`, có `globs` | Rule được nạp khi agent làm việc với file khớp pattern | Dễ đoán nhất, vì điều kiện nạp là đường dẫn chứ không phải phán đoán của model. Mình dùng nhiều nhất. |
| **Apply Manually** | `alwaysApply: false`, không có `description` lẫn `globs` | Các bạn gõ `@` trong chat và chọn rule, ví dụ `@openapi` | Dùng khi muốn chủ động |

```mermaid
flowchart TD
    S["Một project rule"] --> Q1{"alwaysApply: true?"}
    Q1 -->|"Có"| A["Always Apply<br/>nạp vào mọi cuộc chat"]
    Q1 -->|"Không"| Q2{"Có globs?"}
    Q2 -->|"Có"| C["Apply to Specific Files<br/>nạp khi file khớp pattern"]
    Q2 -->|"Không"| Q3{"Có description?"}
    Q3 -->|"Có"| B["Apply Intelligently<br/>agent đọc mô tả rồi tự quyết định"]
    Q3 -->|"Không"| D["Apply Manually<br/>nạp khi các bạn gõ @ và chọn rule"]
```

Với kiểu Apply Intelligently, mô tả đóng đúng vai trò của description trong tool MCP ở Bài 4: nó là thứ duy nhất agent thấy trước khi quyết định. Hãy viết mô tả nói rõ **khi nào** dùng rule ("dùng khi viết hoặc sửa tài liệu OpenAPI, Swagger, file YAML trong docs"), không chỉ nói rule **là gì**.

### Viết pattern cho kiểu Apply to Specific Files

| Pattern | Ý nghĩa |
|---|---|
| `docs/*.yaml` | Các file YAML nằm ngay trong `docs` |
| `docs/**/*.yaml` | Các file YAML trong `docs` và mọi thư mục con |
| `src/**/*.dto.ts` | Mọi file DTO trong `src` |
| `docs/**/*.yaml, docs/**/*.yml` | Hai pattern cùng lúc |

Cú pháp này gọi là glob: `*` khớp một đoạn tên bất kỳ trong một cấp thư mục, `**` khớp số cấp thư mục bất kỳ. Nhớ kiểm tra đuôi file thật của các bạn: pattern `*.yaml` không khớp file `.yml`.

### Mẹo kiểm tra rule có ăn hay không

Thêm tạm vào cuối rule một chỉ dẫn mà kết quả nhìn thấy ngay:

```text
First, say hello as "Doc Bot, API documentation engineer".
```

Rồi kiểm tra:

1. Tạo một file khớp pattern, ví dụ `docs/openapi.yaml`, mở chat mới và yêu cầu agent làm một việc trên file đó.
2. Câu chào xuất hiện ở đầu câu trả lời nghĩa là rule đã được nạp.
3. Thử với một file trong thư mục con, ví dụ `docs/a/test.yaml`. Rule vẫn phải được nạp.
4. Không thấy câu chào thì kiểm tra theo thứ tự: đuôi file có phải `.mdc` không, frontmatter có đủ hai dòng `---` không, pattern có khớp đường dẫn thật không. Trang **Customize → Rules** liệt kê các rule Cursor đã nhận; rule không có trong danh sách tức là file chưa được nhận diện.

Kiểm tra xong thì xoá dòng chào đi. Cách này dùng được cho mọi cơ chế ở phần sau, kể cả AGENTS.md và skill.

---

## User rule và bộ rule mình đang dùng

**User Rules** là chỉ dẫn cá nhân, áp dụng cho mọi project, khai báo ở **Customize → Rules**. Chúng không nằm trong project nên không vào Git: đồng nghiệp của các bạn không thấy chúng. Vì vậy user rule chỉ nên chứa **sở thích cá nhân**, còn quy ước của project phải nằm trong project rule hoặc AGENTS.md.

Đây là bộ user rule mình dùng cho mọi project, các bạn chép vào ô User Rules rồi sửa theo ý:

```text
- Always respond in English, even when I write in Vietnamese.
- Start every response with "Hi boss".
- Do not write comments in source code unless I ask.
- Keep data (constants, seed data, sample content) out of logic files.
- Keep code clean. When you change approach, delete the code that is no longer used.
- When a task is done, summarize what is finished and what is not finished yet.
```

| Rule | Lý do |
|---|---|
| Trả lời bằng tiếng Anh | Thói quen làm việc của mình. Các bạn đổi thành ngôn ngữ mình muốn. |
| Câu chào cố định | Mẹo kiểm tra: thấy câu chào tức là user rule đang được nạp |
| Không sinh comment | Comment do AI viết thường chỉ lặp lại code, tốn token output và làm file dài thêm |
| Tách dữ liệu khỏi logic | File logic ngắn hơn, agent khỏi đọc cả khối dữ liệu khi sửa logic |
| Code clean, xoá code thừa | Khi đổi giải pháp, agent hay để nguyên các hàm cũ không còn dùng |
| **Tóm tắt việc đã xong và chưa xong** | Xem bên dưới |

Theo kinh nghiệm của mình, rule cuối cùng là rule **hữu ích nhất**. Bản tóm tắt cuối mỗi task để lại trong context một mục ghi rõ việc đã làm và việc còn lại. Agent dùng nó để đi tiếp mà không phải suy lại từ cả chuỗi tool call phía trên, còn các bạn dùng nó để quyết định có mở chat mới hay không.

Hai điều cần nhớ khi viết rule:

- Rule dài chưa chắc tốt hơn. Mỗi dòng đều chiếm context ở mọi lượt gọi.
- Bộ rule xin về từ nơi khác thường không hợp với project và model của các bạn, mang về chỉ làm tăng context. Tham khảo ý tưởng thì được, chép nguyên thì không nên.

---

## AGENTS.md chuẩn chung giữa các agent

Project rule của Cursor chỉ Cursor đọc. Khi team có người dùng Cursor, người dùng Codex, người dùng Claude Code, các bạn cần một chỗ ghi chỉ dẫn mà agent nào cũng đọc. Đó là **AGENTS.md**.

[AGENTS.md](https://agents.md/) là một định dạng mở, do Agentic AI Foundation thuộc Linux Foundation bảo trợ. Trang chủ mô tả nó là "README dành cho agent": README viết cho người, AGENTS.md chứa những chi tiết agent cần mà đặt vào README thì rối (lệnh build và test, quy ước code, điều cấm). Nó là Markdown thuần:

- **Không có frontmatter, không có trường bắt buộc.** Heading nào cũng được, agent đọc toàn bộ văn bản.
- **Đặt ở gốc project.** Agent tự đọc khi bắt đầu phiên, các bạn không cần nhắc.
- **Có thể đặt thêm trong thư mục con.** File gần với file đang sửa nhất được ưu tiên. Cách này hợp với monorepo: `apps/web/AGENTS.md` cho frontend, `apps/api/AGENTS.md` cho backend.
- **Lời các bạn nói trong chat vẫn thắng** mọi thứ ghi trong file.

Trang agents.md liệt kê các công cụ đọc định dạng này, trong đó có Codex, Cursor, GitHub Copilot coding agent, VS Code, Zed, Devin, Jules, Aider. Cách từng công cụ xử lý file lồng nhau khác nhau đôi chút. Cursor gộp file ở thư mục con với file ở thư mục cha và ưu tiên chỉ dẫn cụ thể hơn. Codex nối các file từ gốc project xuống thư mục đang đứng, file càng gần càng đứng sau nên ghi đè được file phía trên, và ngừng nạp khi tổng dung lượng chạm giới hạn (mặc định 32 KiB, theo [tài liệu Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md)). Claude Code đọc `AGENTS.md` khi project không có `CLAUDE.md`; chi tiết về `CLAUDE.md` nằm ở [Bài 7](07-claude-code-co-ban.md).

### Một file AGENTS.md hoàn chỉnh

AGENTS.md chính là nơi đặt master context của Bài 3, viết theo kỹ thuật link file ở trên. Dưới đây là một file hoàn chỉnh cho project ví dụ; các bạn chép về rồi sửa tên lệnh và đường dẫn cho khớp project của mình:

````markdown
# AGENTS.md

## Project overview

REST API quản lý todo, viết bằng NestJS và TypeORM, database MySQL.
Kiến trúc hexagonal, source chia theo module trong `src/modules/`.

## Commands

- Install: `npm install`
- Dev server: `npm run start:dev`
- Unit test: `npm test`
- Lint: `npm run lint`
- Type check: `npx tsc --noEmit`

Chạy lint và unit test trước khi báo xong task.

## Architecture

Mỗi module có ba phần:

- `domain/`: entity, error, interface của repository. Không import gì từ `infra/`.
- `services/commands/` và `services/queries/`: mỗi use case một file.
  Service chỉ phụ thuộc interface trong `domain/`.
- `infra/controllers/` (kèm DTO) và `infra/repositories/` (TypeORM).

Thứ tự khi thêm tính năng: domain, service, rồi mới tới infra.

## Patterns

- Command service: see `ai-doc/patterns/command-service.md`.
- Repository và injection token: see `ai-doc/patterns/repository.md`.
- Controller và DTO: see `ai-doc/patterns/controller.md`.

Đọc file pattern tương ứng trước khi viết loại file đó. Không đọc khi không cần.

## Code style

- Mỗi file một nhiệm vụ. Tên file kebab-case, nói rõ việc file làm
  (`create-todo.service.ts`).
- DTO chỉ chứa field mà thao tác đó cần.
- Không viết comment trừ khi logic khó hiểu.

## Boundaries

- Không sửa file trong `src/migrations/` đã có. Cần đổi schema thì tạo migration mới.
- Không đọc, không in ra nội dung file `.env`.
- Không thêm dependency mới khi chưa hỏi.

## Docs

Tài liệu OpenAPI nằm trong `docs/`. Khi đổi DTO hoặc entity, cập nhật file
tài liệu của module tương ứng.
````

File này khoảng năm chục dòng và được nạp ở mọi phiên, nên mỗi dòng phải đáng chỗ của nó. Ba loại nội dung đáng chỗ nhất: **lệnh** (agent không đoán được các bạn dùng `npm` hay `pnpm`), **ranh giới** (điều không được làm), và **bản đồ** (thứ gì nằm ở đâu, pattern nào đọc ở file nào).

> **Lưu ý:** Nếu các bạn ghi lệnh test trong AGENTS.md, agent sẽ chạy chúng. Đừng ghi vào đó lệnh có tác dụng phụ nguy hiểm (xoá database, deploy) dưới dạng "lệnh thường dùng".

---

## Agent Skills

Rule gắn theo file và AGENTS.md giải quyết được chỉ dẫn ngắn. Còn một loại nữa: **quy trình dài chỉ thỉnh thoảng mới dùng**, ví dụ "tạo một module mới đúng kiến trúc" gồm mười bước, kèm template và script. Đặt nó vào AGENTS.md thì phiên nào cũng trả tiền cho nó; đặt vào rule gắn theo file thì không có đường dẫn nào đại diện cho "lúc cần tạo module mới".

**Agent Skills** sinh ra cho loại này. Đây là một [chuẩn mở](https://agentskills.io/specification): mỗi skill là một thư mục chứa file `SKILL.md`, có thể kèm script, tài liệu và template.

```text
new-module/
├── SKILL.md          # bắt buộc: metadata và chỉ dẫn
├── references/       # tuỳ chọn: tài liệu chi tiết, đọc khi cần
├── scripts/          # tuỳ chọn: code agent có thể chạy
└── assets/           # tuỳ chọn: template, file mẫu
```

Điểm cốt lõi là **progressive disclosure**, tức nạp dần theo ba mức:

```mermaid
flowchart LR
    A["Mức 1: name và description<br/>luôn nằm trong context<br/>(khoảng 100 token mỗi skill)"]
    B["Mức 2: toàn bộ SKILL.md<br/>nạp khi skill được kích hoạt"]
    C["Mức 3: file trong references,<br/>scripts, assets<br/>đọc khi bước đang làm cần tới"]
    A -->|"task khớp mô tả"| B -->|"chỉ dẫn trỏ tới file"| C
```

Các bạn sẽ nhận ra đây chính là kỹ thuật "ghi tên pattern rồi link sang file" ở phần master context, được đóng gói thành một định dạng mà nhiều công cụ cùng hiểu. Con số 100 token và khuyến nghị giữ `SKILL.md` dưới 500 dòng (phần chỉ dẫn dưới khoảng 5.000 token) lấy từ bản đặc tả.

### Frontmatter của SKILL.md

| Trường | Bắt buộc | Ràng buộc theo đặc tả |
|---|---|---|
| `name` | Có | Tối đa 64 ký tự, chỉ gồm chữ thường, số và dấu gạch nối, không bắt đầu hay kết thúc bằng gạch nối, **phải trùng tên thư mục** |
| `description` | Có | Tối đa 1024 ký tự. Nói skill làm gì **và khi nào dùng** |
| `license`, `compatibility`, `metadata` | Không | Thông tin bổ sung |

Từng công cụ có thể thêm trường riêng. Cursor chẳng hạn có `paths` (giới hạn skill theo glob) và `disable-model-invocation` (đặt `true` thì skill chỉ chạy khi các bạn gõ `/tên-skill`), theo [tài liệu Skills của Cursor](https://cursor.com/docs/context/skills).

### Một skill hoàn chỉnh

File `.agents/skills/new-module/SKILL.md`:

````markdown
---
name: new-module
description: Tạo một module backend mới theo kiến trúc hexagonal của project (domain, service command và query, controller, repository TypeORM). Dùng khi người dùng yêu cầu thêm module, thêm entity mới, hoặc scaffold CRUD cho một đối tượng nghiệp vụ.
---

# Tạo module mới

Làm theo đúng thứ tự. Không viết bước sau khi bước trước chưa xong.

1. Hỏi lại tên module và danh sách field nếu người dùng chưa nêu rõ.
2. Tạo `src/modules/<name>/domain/`: entity, error, interface repository.
   Đọc `references/domain.md` trước khi viết.
3. Tạo service. Mỗi use case một file trong `services/commands/` hoặc
   `services/queries/`. Đọc `references/service.md`.
4. Tạo `infra/repositories/` implement interface bằng TypeORM và
   `infra/controllers/` kèm DTO. Đọc `references/infra.md`.
5. Đăng ký module trong `src/app.module.ts`, khai báo injection token.
6. Tạo migration mới. Không sửa migration đã có.
7. Chạy `npm run lint` và `npm test`. Sửa tới khi pass.
8. Cập nhật tài liệu OpenAPI của module trong `docs/`.
9. Tóm tắt các file đã tạo và việc chưa làm.

## Ràng buộc

- `domain/` và `services/` không import từ `infra/`.
- DTO chỉ chứa field mà thao tác cần.
````

Ba file trong `references/` chính là các file pattern của các bạn (có thể chuyển từ `ai-doc/patterns/` sang, hoặc để file reference trỏ tới đó). Đặc tả khuyên tham chiếu file bằng đường dẫn tương đối tính từ gốc skill và chỉ sâu một cấp.

### Skill nằm ở đâu và chạy thế nào

Cursor tự tìm skill ở các thư mục sau:

| Phạm vi | Thư mục |
|---|---|
| Project | `.agents/skills/`, `.cursor/skills/` |
| Cá nhân (mọi project trên máy) | `~/.agents/skills/`, `~/.cursor/skills/` |

`.agents/skills/` là vị trí trung lập, một số agent khác cũng đọc; mỗi công cụ còn có thư mục riêng, các bạn xem tài liệu của công cụ mình dùng. Skills của Claude Code (thư mục, slash command, tham số) được dạy kỹ ở [Bài 8](08-claude-code-skills-subagent-hooks.md).

Có hai cách kích hoạt một skill trong Cursor:

- **Tự động:** agent thấy task khớp `description` thì tự nạp skill. Vì vậy mô tả phải chứa những từ người dùng thật sự gõ ("thêm module", "scaffold CRUD").
- **Chủ động:** gõ `/` trong khung chat của Agent và chọn skill.

Danh sách skill đã được nhận nằm ở **Customize → Skills**. Lệnh có sẵn `/create-skill` nhờ agent viết skill cho các bạn, và `/migrate-to-skills` chuyển các rule kiểu Apply Intelligently thành skill.

> **Lưu ý:** Skill có thể chứa script và agent sẽ chạy script đó trên máy các bạn. Skill tải từ nơi khác về cần được đọc kỹ như đọc một dependency lạ: mở `SKILL.md` và mọi file trong `scripts/` trước khi dùng. Nguyên tắc an toàn với MCP server ở Bài 4 áp dụng y nguyên cho skill.

---

## Khi nào dùng cái nào

Câu hỏi để chọn là: **chỉ dẫn này cần có mặt trong context lúc nào?**

```mermaid
flowchart TD
    Q0{"Chỉ dẫn của riêng mình<br/>hay của project?"}
    Q0 -->|"Riêng mình, mọi project"| U["User rule"]
    Q0 -->|"Của project"| Q1{"Cần ở mọi phiên làm việc?"}
    Q1 -->|"Có, và ngắn"| AG["AGENTS.md"]
    Q1 -->|"Không"| Q2{"Gắn với một nhóm file<br/>xác định bằng đường dẫn?"}
    Q2 -->|"Có"| GL["Rule gắn theo glob"]
    Q2 -->|"Không"| Q3{"Quy trình nhiều bước,<br/>có file kèm theo?"}
    Q3 -->|"Có"| SK["Agent Skill"]
    Q3 -->|"Không, chỉ vài dòng"| RI["Rule kiểu Apply Intelligently<br/>hoặc một dòng trong AGENTS.md"]
```

| Cơ chế | Được nạp khi nào | Dùng chung giữa các công cụ | Hợp với |
|---|---|---|---|
| **AGENTS.md** | Mọi phiên | Có, đây là chuẩn mở | Lệnh build và test, bản đồ kiến trúc, ranh giới, link tới pattern |
| **Project rule gắn theo glob** | Khi agent chạm file khớp pattern | Không, mỗi công cụ một định dạng | Quy ước của một loại file: tài liệu OpenAPI, test, migration, DTO |
| **Project rule luôn bật** | Mọi phiên | Không | Giống AGENTS.md. Nếu team dùng nhiều công cụ, ưu tiên AGENTS.md |
| **User rule** | Mọi phiên, mọi project | Không | Sở thích cá nhân: ngôn ngữ trả lời, cách tóm tắt |
| **Team rule** | Theo cấu hình của admin | Không | Quy định của tổ chức cần áp cho mọi người |
| **Agent Skill** | Mô tả luôn có mặt, nội dung chỉ nạp khi cần | Có, đây là chuẩn mở | Quy trình dài, có script hoặc template: tạo module, release, viết migration |

Rule gắn theo đường dẫn là khái niệm chung, chỉ khác định dạng ở từng công cụ:

| Công cụ | Chỉ dẫn luôn bật | Chỉ dẫn gắn theo đường dẫn |
|---|---|---|
| Cursor | `AGENTS.md`, rule có `alwaysApply: true` | `.cursor/rules/*.mdc` với `globs` |
| GitHub Copilot | `.github/copilot-instructions.md`, `AGENTS.md` | `.github/instructions/*.instructions.md` với `applyTo` |
| Devin Desktop | `AGENTS.md`, rule có `trigger: always_on` | `.devin/rules/*.md` với `trigger: glob` và `globs` |
| Claude Code | `CLAUDE.md` (xem Bài 7) | `.claude/rules/*.md` với `paths` (xem Bài 7) |
| Codex | `AGENTS.md` | `AGENTS.md` đặt trong thư mục con |

Nguồn: [Cursor](https://cursor.com/docs/rules), [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions), [Devin Desktop](https://docs.devin.ai/desktop/cascade/memories), [Claude Code](https://code.claude.com/docs/en/memory), [Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md). Tên trường và vị trí file thay đổi theo phiên bản, các bạn đối chiếu với tài liệu trước khi dùng.

Cách mình phối hợp trong một project: một `AGENTS.md` ngắn làm bản đồ; vài rule gắn theo glob cho những loại file mà agent hay làm sai; một hai skill cho quy trình lặp lại; còn user rule chỉ có sáu dòng ở trên. Đừng ghi cùng một chỉ dẫn ở hai nơi: khi sửa một nơi mà quên nơi kia, agent nhận hai chỉ dẫn mâu thuẫn và các bạn không biết nó theo bên nào.

---

## Demo 1: viết OpenAPI doc với project rule

Mục tiêu: dùng rule `openapi` (kiểu Apply to Specific Files, pattern trỏ vào `docs`) để agent viết tài liệu OpenAPI cho project.

Nếu chưa có project, các bạn mở một thư mục trống trong Cursor và dựng nhanh bằng prompt sau, rồi commit kết quả:

```text
Create a NestJS + TypeORM REST API with two modules: todo and user.
Use hexagonal architecture: each module has domain/ (entity, repository interface),
services/commands and services/queries (one use case per file),
infra/controllers (with DTOs using class-validator) and infra/repositories (TypeORM).
User has name, email, password (min 6, max 100), role (admin, member), status (active, inactive).
Todo has title, description, status (pending, done), dueDate, and belongs to a user.
Use SQLite for local development. Do not write OpenAPI docs yet.
```

### Bước 1: tạo rule và file tài liệu

1. Tạo file `.cursor/rules/openapi.mdc` với nội dung ở phần [Cấu tạo của một file rule](#cấu-tạo-của-một-file-rule). Thêm tạm dòng chào ở phần [Mẹo kiểm tra rule có ăn hay không](#mẹo-kiểm-tra-rule-có-ăn-hay-không).
2. Tạo file trống `docs/openapi.yaml` và mở nó trong editor.

### Bước 2: viết doc cho module todo

Mở chat mới, để file `docs/openapi.yaml` đang mở, và prompt:

```text
Write OpenAPI docs for the todo module into docs/.
```

Các bạn không cần nhắc tới rule. Những điều cần quan sát:

- Câu chào xuất hiện ở đầu câu trả lời, nghĩa là rule đã được nạp.
- Danh sách file agent đọc. Với cách chia file ở phần kiến trúc, agent chỉ cần mở controller, các DTO và entity của `todo`, không lấn sang module khác. Nếu nó đọc lan man, đó là tín hiệu tên file hoặc ranh giới module chưa rõ.
- Lượng context đã dùng sau lượt chạy, hiển thị trong khung chat. Ghi lại con số này để so với Demo 2.

Mở file bằng extension xem OpenAPI để xem giao diện tài liệu. Agent viết phần schema dựa trên DTO, nên DTO càng gọn thì schema càng chuẩn.

**Vì sao DTO nhỏ có lợi.** Nếu API create nhận nguyên một object khổng lồ thay vì một DTO chỉ gồm những trường cần thiết, thì agent tốn context để đọc, còn tài liệu thì khó dùng. DTO nhỏ có lợi cho cả tài liệu lẫn người đọc tài liệu.

### Bước 3: viết tiếp cho module user

Trong cùng cuộc chat:

```text
Continue for the user module.
```

Agent đọc các file của `user` rồi viết thêm. Lượt này có thể không có câu chào, vì chỉ dẫn "first, say hello" đã được thực hiện ở lượt đầu. Muốn lượt nào cũng chào thì ghi rõ trong rule: `Every time you respond, first say hello...`. Chi tiết nhỏ này cho thấy model đọc rule theo đúng nghĩa đen của câu chữ.

Nếu rule không tự được nạp, các bạn gõ `@`, chọn rule `openapi` và đính bằng tay. Đó là kiểu Apply Manually.

### Bước 4: rà lại kết quả

**Agent rất hay "chế" khi viết tài liệu**, tức viết ra những thứ không có trong code. Các bạn dò lại bằng cách đối chiếu với source:

- Ràng buộc của password (min 6, max 100) có khớp với DTO không.
- Các giá trị enum của role và status.
- Body của API tạo user có đúng các trường của DTO không, có trường nào bị thêm vào không.
- Mã lỗi và response lỗi có thật sự được controller trả về không.

Project nhỏ thì agent thường làm đúng, đơn giản vì không có nhiều chỗ để sai. Thói quen đối chiếu vẫn cần, vì lỗi loại này xuất hiện khi project lớn lên, đúng lúc các bạn bắt đầu tin tài liệu.

### Bước 5: bổ sung rule khi thấy agent sai

Thấy agent bỏ qua chi tiết nào thì thêm một dòng rule nhắm đúng vào kiểu lỗi đó. Dòng `Read DTO carefully to understand flow and validation rules.` trong rule mẫu ra đời đúng theo cách này.

Nguyên tắc: **thấy sai ở đâu thì thêm rule ở đó, thêm từ từ**. Mình không đi theo trường phái bê nguyên các bộ rule dài có sẵn trên mạng. Mình luôn kiểm tra **năng lực nội tại** của model trước: giao việc với rule tối thiểu, xem nó tự làm được tới đâu. Chỗ nào nó sai thì mới viết rule cho chỗ đó. Rule viết theo cách này ngắn, chính xác và hợp với đúng model các bạn đang dùng. Khi đổi sang model khác, các bạn làm lại phép thử và nhiều khả năng xoá bớt được vài dòng.

Xong demo, xoá dòng chào khỏi rule và commit.

---

## Demo 2: tách file tài liệu lớn thành nhiều file nhỏ

Giả sử ở Demo 1 các bạn không dùng rule tách file, hoặc nhận lại một project có sẵn một file `openapi.yaml` duy nhất. Mới hai module file đã dài vài trăm dòng. Một hệ thống thật có vài chục API mỗi module, file sẽ phình rất nhanh và mỗi lần agent đọc lại là một lần hao context. Cách xử lý là áp dụng đúng tư duy kiến trúc cho tài liệu: chia nhỏ.

Để làm lại demo này từ kết quả Demo 1, các bạn yêu cầu agent gộp mọi thứ về một file `docs/openapi.yaml` trước, commit, rồi bắt đầu.

### Bước 1: mở chat mới

Bấm tạo cuộc chat mới để bỏ hết context cũ. Để file `docs/openapi.yaml` đang mở.

### Bước 2: yêu cầu tách file

```text
Refactor docs/openapi.yaml. Separate it into smaller files: paths and schemas.
Group them by module. Keep docs/openapi.yaml as the entry point with $ref only.
```

Kết quả cần có:

```text
docs/
├── openapi.yaml          # info, servers, và các $ref
├── paths/
│   ├── todo.yaml
│   └── user.yaml
└── schemas/
    ├── common.yaml       # Error, phân trang
    ├── todo.yaml
    └── user.yaml
```

Kiểm tra các `$ref` còn trỏ đúng bằng một công cụ lint, ví dụ:

```bash
npx @redocly/cli lint docs/openapi.yaml
```

Extension xem trước có thể cần file đã gộp; khi đó các bạn chạy `npx @redocly/cli bundle docs/openapi.yaml -o dist/openapi.yaml` rồi mở file kết quả.

Những điều cần biết về loại lệnh này:

- Để tách được, agent **bắt buộc phải đọc toàn bộ file**, rồi tốn thêm token output để viết lại từng phần. Đây là loại lệnh hao token nhất; vài lệnh như vậy là hạn mức sử dụng của các bạn tụt thấy rõ.
- **Hãy tách khi file còn nhỏ.** Với file cả chục nghìn dòng, agent rất dễ rớt: đọc từng khúc, tưởng đã đủ, viết lại thiếu hoặc lệch. Lúc đó các bạn phải chia việc thành nhiều lượt, mỗi lượt một module, và lint sau từng lượt.
- Luôn commit trước khi chạy lệnh refactor lớn, và xem diff sau khi chạy.

### Bước 3: thử cập nhật sau khi tách

Sửa entity và DTO của user: thêm trường `avatar` (chuỗi URL, không bắt buộc), có ở cả thao tác update. Sau đó mở một chat mới hoàn toàn trống, không đính file nào, và prompt:

```text
I have updated some fields in the user model. Update OpenAPI docs.
```

Agent đọc entity và DTO của user, rồi chỉ mở và sửa `docs/schemas/user.yaml` và `docs/paths/user.yaml`. Rule `openapi` tự được nạp khi agent chạm tới file trong `docs`, và dòng "chỉ sửa các file tài liệu của module liên quan" trong rule giữ cho nó không đụng tới `todo`.

So sánh lượng context đã dùng với con số các bạn ghi ở Demo 1. Lượt cập nhật trên file đã tách phải nhỏ hơn rõ rệt so với việc đọc lại cả một file gộp. Cách này cũng tránh một kiểu lỗi hay gặp với file lớn: agent chỉ đọc một khúc, tưởng là đủ, hiểu sai rồi sửa sai.

Bài học từ hai demo: kiến trúc tốt (cho cả code lẫn tài liệu) cộng vài dòng rule đúng chỗ thì agent làm rất gọn. Nhưng **đừng lạm dụng rule**. Rule dài gây hại cho context, và context càng đầy thì model càng dễ bỏ sót chỉ dẫn, kể cả chính những rule đó.

---

## Lỗi thường gặp và mẹo

- **File service quá lớn.** Một class nhiều method dài cả nghìn dòng buộc agent đọc toàn bộ dù chỉ sửa một luồng. Chia theo luồng, mỗi file một nhiệm vụ, tên file nói rõ việc nó làm.
- **Master context phình to.** Đừng chép code mẫu của mọi pattern vào. Ghi tên pattern và link sang file.
- **Dùng cú pháp import thay cho link.** Cú pháp `@path` trong một số công cụ nạp nguyên file vào context ngay từ đầu phiên. Muốn agent chỉ đọc khi cần thì viết đường dẫn dạng chữ thường.
- **Nghĩ rule càng dài càng tốt.** Rule được gửi lại ở mọi lượt gọi; rule dài làm dày context và làm loãng chính nó.
- **Bê nguyên bộ rule của người khác.** Thường không hợp và chỉ làm tăng context. Kiểm tra năng lực nội tại của model trước, sai đâu thêm rule đó.
- **Để Always Apply cho rule chuyên biệt.** Rule viết doc mà gắn vào mọi cuộc chat là tốn token vô ích. Dùng kiểu gắn theo glob.
- **Rule không được nạp.** Kiểm tra lần lượt: đuôi `.mdc`, frontmatter đủ hai dòng `---`, pattern khớp đường dẫn thật (`.yaml` khác `.yml`, `docs` khác `doc`). Cần thì gõ `@` để đính bằng tay.
- **Đặt quy ước của project vào user rule.** Đồng nghiệp không có user rule của các bạn, nên agent của họ làm khác. Quy ước chung phải nằm trong Git.
- **Ghi cùng một chỉ dẫn ở nhiều nơi.** AGENTS.md nói một kiểu, rule nói kiểu khác, skill nói kiểu thứ ba. Mỗi chỉ dẫn một chỗ.
- **Mô tả skill hoặc rule quá chung chung.** "Helps with docs" không giúp agent quyết định. Viết rõ làm gì và dùng khi nào, có những từ người dùng thật sự gõ.
- **Tên skill không trùng tên thư mục.** Đặc tả yêu cầu `name` trùng tên thư mục chứa `SKILL.md`.
- **Coi rule là hàng rào bảo mật.** Rule là lời dặn, model có thể không theo. Thứ bắt buộc phải đúng cần lint, test, CI hoặc quyền truy cập thật.
- **Tin tuyệt đối vào tài liệu do AI viết.** Luôn dò lại ràng buộc, enum, danh sách trường với source code.
- **Tách file khi đã quá lớn.** Lệnh refactor buộc agent đọc toàn bộ nên rất hao token và dễ sai. Tách sớm.
- **Mẹo: thêm câu chào cố định** để biết rule có đang chạy hay không, xong thì xoá.
- **Mẹo: thêm rule "tóm tắt việc đã xong và chưa xong sau mỗi task".** Đây là rule mình thấy hữu ích nhất để giữ mạch công việc.
- **Mẹo: mở chat mới khi đổi việc**, và để rule cùng AGENTS.md mang lại phần context cần thiết thay vì kéo theo cả hội thoại cũ.

---

## Câu hỏi thường gặp

**Rule có phải là system prompt không?**
Về bản chất thì cùng loại: đều là chỉ dẫn đặt ở đầu context và được gửi lại ở mỗi lượt gọi model. Điểm khác là system prompt của hãng các bạn không sửa được và có mức ưu tiên cao hơn, nên đôi khi agent không tuân thủ rule.

**Rule khác gì một câu dặn trong prompt thông thường?**
Câu dặn trong prompt nằm ở một vị trí trong hội thoại và trôi dần ra xa khi hội thoại dài, hoặc mất khi hội thoại bị tóm tắt. Rule được công cụ đưa lại vào đầu context ở mỗi lượt, và có mặt ở cả những cuộc chat mới.

**Nên dùng kiểu áp dụng nào cho project rule?**
Mình dùng Apply to Specific Files nhiều nhất vì điều kiện nạp là đường dẫn, dễ đoán và dễ kiểm tra. Apply Intelligently hợp khi không có đường dẫn nào đại diện cho tình huống, và cần mô tả viết kỹ. Always Apply chỉ dành cho rule thật sự chung. Apply Manually dùng khi các bạn muốn tự đính.

**Đã có AGENTS.md thì có cần project rule của Cursor nữa không?**
AGENTS.md luôn được nạp nên chỉ hợp với nội dung ngắn và chung. Thứ chỉ liên quan tới một loại file (quy ước OpenAPI, quy ước viết test) nên nằm trong rule gắn theo glob để không chiếm context ở những phiên không liên quan. Nếu project nhỏ và chỉ có vài chục dòng chỉ dẫn, một file AGENTS.md là đủ.

**Team dùng nhiều công cụ khác nhau thì tổ chức thế nào?**
Đặt phần chung vào AGENTS.md và các file pattern mà AGENTS.md link tới, vì đó là thứ agent nào cũng đọc. Quy trình dài thì viết thành Agent Skill. Rule theo định dạng riêng của từng editor chỉ dùng cho phần thật sự cần cơ chế gắn theo glob, và giữ chúng ngắn để việc duy trì song song không thành gánh nặng.

**Rule Apply Intelligently và Agent Skill khác nhau thế nào?**
Cùng một cơ chế kích hoạt: agent đọc mô tả rồi tự quyết định nạp. Skill hơn ở chỗ là một thư mục, mang theo được script, template và tài liệu tham chiếu chỉ đọc khi cần, và theo chuẩn mở nên dùng lại được ở công cụ khác. Chỉ dẫn vài dòng thì rule là đủ; quy trình nhiều bước có file kèm theo thì dùng skill.

**Vì sao lượt sau trong cùng cuộc chat agent không chào theo rule nữa?**
Vì chỉ dẫn "first, say hello" đã được thực hiện ở lượt đầu. Muốn lượt nào cũng chào thì ghi rõ "every time" trong rule.

**Có nên đặt rule "mỗi file không quá N dòng" không?**
Ý tưởng giữ file ngắn là đúng, nhưng một con số trong rule không đảm bảo được điều đó: agent đang viết dở thì vẫn vượt. Cách chắc hơn là kiến trúc: mỗi use case một file thì file tự ngắn. Nếu muốn có giới hạn cứng, đặt nó vào lint.

**AGENTS.md nên dài bao nhiêu?**
Chuẩn không quy định. Vì file được nạp ở mọi phiên, mình giữ nó trong khoảng một màn hình rưỡi và đẩy mọi thứ chi tiết sang file được link. Tài liệu Cursor khuyên mỗi rule dưới 500 dòng; đó là trần, không phải mục tiêu.

---

## Bài tập thực hành

**Bài 1: tạo một project rule gắn theo file và kiểm tra nó có ăn.**
Trong một project bất kỳ, tạo `.cursor/rules/openapi.mdc` theo ví dụ ở phần [Cấu tạo của một file rule](#cấu-tạo-của-một-file-rule) và thêm tạm dòng chào. Tạo `docs/openapi.yaml` và `docs/a/test.yaml`, lần lượt yêu cầu agent sửa từng file trong một chat mới. Sau đó cố ý làm hỏng rule theo ba cách, mỗi lần một cách: đổi pattern thành `doc/**/*.yaml`, đổi đuôi file thành `.md`, xoá dòng `---` thứ hai. Tiêu chí đạt: một bảng năm dòng (hai trường hợp đúng, ba trường hợp hỏng) ghi rule có được nạp hay không và lời giải thích của các bạn cho từng dòng. Nếu không dùng Cursor, làm bài tương đương bằng cơ chế gắn theo đường dẫn của công cụ các bạn dùng.

**Bài 2: viết AGENTS.md cho project của các bạn.**
Viết một file `AGENTS.md` không quá 60 dòng cho một project thật, gồm ít nhất: lệnh build, test, lint; bản đồ thư mục; ba ranh giới (điều không được làm); và ít nhất hai pattern viết theo kiểu link file. Mở chat mới, không đính file nào, giao một task nhỏ (thêm một endpoint hoặc một hàm). Tiêu chí đạt: agent tự chạy đúng lệnh test các bạn ghi, tự mở đúng file pattern liên quan và không mở file pattern không liên quan. Ghi lại danh sách file agent đã đọc làm bằng chứng.

**Bài 3: viết OpenAPI doc, rà lỗi, rồi bổ sung rule.**
Dùng rule ở Bài 1 để agent viết tài liệu OpenAPI cho một module. Chọn ba chi tiết trong tài liệu (một ràng buộc độ dài, một enum, danh sách trường của một request body) và đối chiếu với source code. Với mỗi chỗ sai, thêm đúng một dòng rule nhắm vào kiểu lỗi đó rồi chạy lại trong chat mới. Tiêu chí đạt: danh sách lỗi tìm được kèm dòng rule tương ứng, và kết quả lần chạy lại. Không tìm ra lỗi nào cũng là một kết quả hợp lệ, miễn là các bạn ghi rõ đã đối chiếu những gì.

**Bài 4: đo lợi ích của việc tách file.**
Bắt đầu từ một file OpenAPI gộp có ít nhất hai module. Mở chat mới, thêm một trường vào một model rồi prompt "I have updated some fields in ... model. Update OpenAPI docs." Ghi lại agent đọc những file nào và lượng context đã dùng. Quay lui bằng Git, tách file như Demo 2, rồi lặp lại đúng thao tác đó trong một chat mới. Tiêu chí đạt: một bảng so sánh hai lần chạy (file đã đọc, context đã dùng, có sửa nhầm chỗ nào không) và một câu kết luận.

**Bài 5: đóng gói một quy trình thành Agent Skill.**
Chọn một việc các bạn làm lặp lại trong project (tạo module mới, thêm migration, viết test cho một service). Viết skill trong `.agents/skills/<tên>/` gồm `SKILL.md` và ít nhất một file trong `references/`. Thử hai cách kích hoạt: gõ `/` chọn skill, và mô tả task bằng lời thường mà không nhắc tên skill. Tiêu chí đạt: skill hiện trong danh sách skill của công cụ; cả hai cách kích hoạt đều chạy đúng quy trình; và các bạn chỉ ra được file reference nào chỉ được đọc khi tới bước cần nó. Nếu cách thứ hai không kích hoạt, sửa `description` cho tới khi được và ghi lại bản mô tả trước và sau.

---

## Tóm tắt

- **Kiến trúc phục vụ cả AI.** File ngắn, đơn nhiệm, tên rõ ràng giúp agent đọc đúng file và không loãng context.
- **Hexagonal** có hai lớp: lõi bên trong (domain, service) và bên ngoài (controller ở phía driving, repository và adapter ở phía driven). Hai lớp nối qua interface (port), dependency hướng vào tâm. Thứ tự làm: domain, service, rồi infra. Service chia command và query. DTO chỉ chứa thứ thao tác cần.
- **Master context nên ngắn:** ghi tên pattern và link sang file thay vì chép code. Phân biệt link (đọc khi cần) với import (nạp ngay).
- **Rule là prompt nằm ở đầu context,** được gửi lại ở mọi lượt gọi nên bám hơn câu dặn trong chat, và cũng vì vậy mà rule dài rất tốn context. Rule đứng sau system prompt của hãng về mức ưu tiên và không phải cơ chế cưỡng chế.
- **Rule trong Cursor:** project rule là file `.mdc` trong `.cursor/rules/` với ba trường `description`, `globs`, `alwaysApply`; bốn kiểu áp dụng là Always Apply, Apply Intelligently, Apply to Specific Files, Apply Manually. User rule cho sở thích cá nhân, team rule cho quy định của tổ chức. Ưu tiên khi mâu thuẫn: team, project, user.
- **AGENTS.md** là Markdown thuần ở gốc project, chuẩn mở mà nhiều agent cùng đọc, có thể đặt thêm trong thư mục con. Dùng cho lệnh, bản đồ kiến trúc, ranh giới và link tới pattern.
- **Agent Skills** là thư mục có `SKILL.md` (`name`, `description`) kèm script và tài liệu, nạp theo ba mức: mô tả, chỉ dẫn, tài nguyên. Dùng cho quy trình dài chỉ thỉnh thoảng mới cần.
- **Chọn theo thời điểm cần nạp:** mọi phiên thì AGENTS.md; theo loại file thì rule gắn glob; theo loại việc thì skill; sở thích cá nhân thì user rule. Mỗi chỉ dẫn chỉ ở một chỗ.
- **Viết rule theo lỗi thực tế:** kiểm tra năng lực nội tại của model trước, sai đâu thêm rule đó. Rule mình thấy hữu ích nhất: tóm tắt việc đã xong và chưa xong sau mỗi task.
- **Tài liệu cũng cần kiến trúc.** File OpenAPI nên tách theo module và theo loại (path, schema) khi còn nhỏ. Sau khi tách, agent chỉ đọc và sửa đúng file liên quan. Luôn rà lại tài liệu do AI viết.

Các bạn vừa viết chỉ dẫn cho agent làm việc trong một repo. Sang [Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md), các bạn sẽ viết chỉ dẫn cho một trợ lý vẫn nhận việc sau khi đóng cửa sổ chat, rồi kiểm tra xem nó nhớ gì ở phiên sau và được phép gửi kết quả đi đâu.

---

[← Bài trước](04-mcp-noi-agent-voi-cong-cu.md) · [Mục lục](README.md) · [Bài tiếp →](06-tro-ly-ai-tu-chu-openclaw-hermes.md)
