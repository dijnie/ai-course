# Bài 5: Kiến trúc code cho AI, Rules, AGENTS.md và Agent Skills

[← Bài trước](04-mcp-noi-agent-voi-cong-cu.md) · [Mục lục](README.md) · [Bài tiếp →](06-tro-ly-ai-tu-chu-openclaw-hermes.md)

Bài này có hai nửa nối với nhau bằng một ý chung: **cho agent đúng thứ nó cần đọc, vào đúng lúc nó cần**. Nửa đầu nhìn kiến trúc code (hexagonal, cách chia module) dưới góc độ đó: source code tổ chức tốt thì agent tự tìm được đúng file. Nửa sau nói về những chỉ dẫn các bạn viết cho agent: **rule** của coding agent (bài này dùng `CLAUDE.md` và thư mục `.claude/rules/` của Claude Code), file **AGENTS.md** dùng chung giữa các agent, và **Agent Skills**. Ba thứ này khác nhau ở thời điểm được nạp vào context, và chọn đúng loại là một quyết định về context chứ không phải về sở thích. Cuối bài là hai demo viết và tách tài liệu OpenAPI để các bạn thấy kiến trúc và rule phối hợp với nhau thế nào.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Vì sao kiến trúc code quan trọng với AI](#vì-sao-kiến-trúc-code-quan-trọng-với-ai)
- [Hexagonal architecture nhìn nhanh](#hexagonal-architecture-nhìn-nhanh)
- [Tổ chức một module trong thực tế](#tổ-chức-một-module-trong-thực-tế)
- [Master context có link file](#master-context-có-link-file)
- [Rule là gì và quan hệ với system prompt](#rule-là-gì-và-quan-hệ-với-system-prompt)
- [Rule trong Claude Code](#rule-trong-claude-code)
- [Claude Code nạp chỉ dẫn theo những cách nào](#claude-code-nạp-chỉ-dẫn-theo-những-cách-nào)
- [Chỉ dẫn cá nhân và bộ rule mình đang dùng](#chỉ-dẫn-cá-nhân-và-bộ-rule-mình-đang-dùng)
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
- Viết được chỉ dẫn cho Claude Code: `CLAUDE.md` ở ba phạm vi (user, project, local), rule trong `.claude/rules/` có và không có trường `paths`, import file bằng `@`, và biết cách kiểm tra một rule đã được nạp hay chưa.
- Viết được một file `AGENTS.md` dùng chung cho nhiều agent, và một Agent Skill theo chuẩn mở, hiểu vì sao skill là cơ chế "agent tự quyết định nạp dựa trên mô tả".
- Chọn đúng cơ chế cho từng loại chỉ dẫn: luôn nạp, gắn theo file, hay chỉ nạp khi cần.
- Dùng rule gắn theo đường dẫn để agent viết, tách và cập nhật tài liệu OpenAPI.

## Chuẩn bị

- Kiến thức các bài trước: context window và master context ([Bài 3](03-context-engineering-cho-du-an.md)), MCP và đặc biệt là vai trò của description ([Bài 4](04-mcp-noi-agent-voi-cong-cu.md)).
- **Claude Code** đã cài và đăng nhập. Cách cài tối thiểu nằm ở bước 2 của demo 1 trong [Bài 2](02-coding-agent-va-cach-giao-viec.md); phần đầy đủ ở [Bài 7](07-claude-code-co-ban.md#cài-đặt-và-đăng-nhập). Bài này chỉ cần biết ba thao tác: mở terminal (mình dùng terminal tích hợp của VS Code), `cd` vào thư mục project rồi gõ `claude` để mở phiên, và gõ `/clear` để bắt đầu lại với context trống. Phần rule bám theo [tài liệu Memory của Claude Code](https://code.claude.com/docs/en/memory). Nếu các bạn dùng công cụ khác, bảng ở phần [Khi nào dùng cái nào](#khi-nào-dùng-cái-nào) chỉ ra cơ chế tương đương.
- Một project backend có ít nhất hai module. Ví dụ trong bài dùng một project NestJS với TypeORM, có module `todo` và `user`. Chưa có thì các bạn nhờ agent dựng một project như vậy bằng prompt ở đầu [Demo 1](#demo-1-viết-openapi-doc-với-project-rule).
- Git đã khởi tạo trong project, để xem diff và quay lui sau mỗi lượt agent chạy.
- Một extension xem trước tài liệu OpenAPI trong VS Code. Các bạn tìm chữ "OpenAPI" hoặc "Swagger" trong kho extension và chọn một cái có lượt cài cao.

---

## Vì sao kiến trúc code quan trọng với AI

Kiến trúc vốn giúp developer viết phần mềm dễ bảo trì và dễ scale. Khi làm việc với coding agent, kiến trúc có thêm một tác dụng nữa: **giúp agent nắm source code mà không tốn context**.

Theo kinh nghiệm của mình, thứ hỗ trợ agent nhiều nhất chưa hẳn là bản thân kiến trúc, mà là **cách chia file**. File càng ngắn và càng đơn nhiệm thì agent làm việc càng tốt.

| Cách tổ chức | Điều xảy ra khi agent làm việc |
|---|---|
| Một class service lớn, nhiều method, file dài vài trăm đến cả nghìn dòng | Agent phải đọc rất nhiều mới biết trong file có gì. Dù chỉ sửa một luồng, nó vẫn phải lội qua toàn bộ file. |
| Mỗi luồng nghiệp vụ một file ngắn, tên file nói rõ nhiệm vụ | Agent nhìn tên file là biết cần đọc file nào, nạp đúng phần context cần thiết. |

![Một cuốn sách nghìn trang dày cộm bên trái, bên phải là ngăn thẻ mỏng và kính lúp nhấc đúng một thẻ ra](hinh/05-file-nho.webp)

Các tool tìm kiếm của agent (tìm theo tên file, grep theo nội dung) giúp nó tìm ra file nhanh, nhưng không giúp gì khi file quá lớn: tìm ra rồi thì agent vẫn phải đọc. Một file nghìn dòng được đọc ba lần trong một phiên là ba lần chiếm chỗ trong context.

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

![Khối lục giác chứa bánh răng nghiệp vụ, các adapter như trình duyệt, terminal, hàng đợi, database, search, SMS cắm vào các ổ trên cạnh lục giác, mũi tên hướng vào tâm](hinh/05-hexagonal.webp)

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

> **Lưu ý:** Hãy viết đường dẫn dạng chữ thường trong backtick như trên. Trong `CLAUDE.md` của Claude Code, `@đường/dẫn` đứng ngoài backtick là lệnh **import**: nội dung file được nạp ngay từ đầu phiên. Đường dẫn nằm trong backtick thì Claude Code để nguyên là chữ. Dùng cú pháp import cho mọi pattern thì các bạn quay lại đúng vấn đề muốn tránh: nạp tất cả vào mọi phiên.

Kỹ thuật này là hạt nhân của mọi thứ ở nửa sau bài: ghi ít ở chỗ luôn được nạp, để phần chi tiết ở chỗ chỉ được đọc khi cần.

---

## Rule là gì và quan hệ với system prompt

**Rule cũng chỉ là prompt.** Đó là những chỉ dẫn các bạn viết một lần để công cụ tự đưa vào context, khỏi phải gõ lại ở mỗi cuộc chat.

Mỗi coding agent có một system prompt điều khiển hành vi, và context của nó có nhiều lớp:

```mermaid
flowchart TB
    A["System prompt của hãng<br/>(cách dùng tool, hành vi agentic)"]
    B["Chỉ dẫn của các bạn<br/>(CLAUDE.md, rule, AGENTS.md, mô tả của các skill)"]
    C["Hội thoại: prompt, file đính kèm, kết quả tool"]
    A --> B --> C
```

- **Lớp trên cùng** do hãng viết và các bạn không sửa được.
- **Lớp chỉ dẫn** là phần các bạn được phép viết. Công cụ đặt nó ở đầu context, ngay sau system prompt. Claude Code chẳng hạn gửi nội dung `CLAUDE.md` thành một tin nhắn đứng ngay sau system prompt, chứ không chèn vào chính system prompt.

Hai lớp cùng bản chất, khác nhau ở **mức ưu tiên**. System prompt của hãng mạnh nhất, nên có những trường hợp agent không tuân thủ rule của các bạn. Rule là lời hướng dẫn, không phải cơ chế cưỡng chế: thứ gì bắt buộc phải đúng (không commit secret, test phải pass) thì cần một lớp kiểm tra thật như lint, test hay CI.

Vì sao rule "bám" hơn một câu dặn trong prompt? Như đã thấy ở vòng lặp agent trong [Bài 2](02-coding-agent-va-cach-giao-viec.md), mỗi lần gọi LLM thì toàn bộ phần đầu context lại được gửi đi. Rule nằm ở đó nên liên tục được nhắc lại, còn một câu dặn giữa hội thoại thì trôi dần ra xa.

Mặt trái cũng từ đó mà ra: rule **làm dày context ở mọi lượt gọi**. Prompt caching (cũng ở Bài 2) giảm tiền cho phần lặp lại, nhưng rule vẫn nằm trong context và vẫn chia sự chú ý của model với những thứ khác. Viết rule ngắn là nguyên tắc số một của cả bài này.

---

## Rule trong Claude Code

Claude Code không có một loại file riêng tên là "rule". Chỉ dẫn của các bạn nằm trong các file Markdown thường, và **vị trí của file** quyết định ai thấy nó và nó được nạp lúc nào. Theo [tài liệu chính thức](https://code.claude.com/docs/en/memory), có các nguồn sau:

| Nguồn | Vị trí | Phạm vi | Ai quản lý |
|---|---|---|---|
| **Project** | `./CLAUDE.md` hoặc `./.claude/CLAUDE.md` | Một project | Cả team, qua Git và code review |
| **Project rule** | Các file `.md` trong `.claude/rules/` | Một project, có thể gắn theo đường dẫn | Cả team, qua Git |
| **Local** | `./CLAUDE.local.md`, thêm vào `.gitignore` | Một project, chỉ trên máy các bạn | Cá nhân |
| **User** | `~/.claude/CLAUDE.md` và các file trong `~/.claude/rules/` | Mọi project trên máy các bạn | Cá nhân |
| **Managed policy** | `/etc/claude-code/CLAUDE.md` (Linux, WSL), `/Library/Application Support/ClaudeCode/CLAUDE.md` (macOS), `C:\Program Files\ClaudeCode\CLAUDE.md` (Windows) | Mọi người dùng trên máy | Bộ phận IT, triển khai bằng công cụ quản lý máy |
| **AGENTS.md** | `./AGENTS.md` | Một project | Cả team. Claude Code chỉ đọc khi project không có `CLAUDE.md`, xem [phần AGENTS.md](#agentsmd-chuẩn-chung-giữa-các-agent) |

Bài 7 có giải thích chi tiết hơn ở phần [Các phạm vi của CLAUDE.md](07-claude-code-co-ban.md#các-phạm-vi-của-claudemd). Ba điều cần nắm ngay cho bài này:

- **Các file được nối vào nhau, không file nào ghi đè file nào.** Claude Code đọc từ rộng tới hẹp: managed, user, project, rồi local, nên chỉ dẫn của project đứng sau chỉ dẫn của user trong context. Không có quy tắc "file đứng sau thắng". Nếu hai file mâu thuẫn, Claude có thể theo bất kỳ bên nào, nên việc của các bạn là giữ chúng nhất quán.
- **`CLAUDE.md` ở thư mục làm việc và các thư mục cha được nạp lúc mở phiên.** `CLAUDE.md` đặt trong thư mục con chỉ được nạp khi Claude đọc hoặc sửa file trong thư mục con đó. Vì vậy các bạn nên chạy `claude` từ gốc project.
- **Managed policy là chỗ của quy định tổ chức.** Người dùng không loại riêng file này ra được như với các file `CLAUDE.md` khác, nhưng nó vẫn chỉ là lời dặn. Thứ cần cưỡng chế thật thì đặt vào managed settings (ví dụ `permissions.deny`), không đặt vào `CLAUDE.md`.

### Tạo một project rule

Rule chỉ là một file Markdown, nên tạo bằng tay là nhanh nhất. Ở gốc project, trong terminal:

```bash
mkdir -p .claude/rules
touch .claude/rules/openapi.md
```

Rồi mở file trong VS Code để viết nội dung. Các bạn cũng có thể nhờ Claude viết, ví dụ gõ trong phiên Claude Code `Create a rule in .claude/rules/openapi.md for writing OpenAPI docs in docs/`, rồi đọc lại file nó tạo trước khi commit.

Vài điều về thư mục này:

- Claude Code tìm mọi file `.md` trong `.claude/rules/`, kể cả trong thư mục con, nên các bạn chia được thành `.claude/rules/backend/openapi.md`, `.claude/rules/frontend/forms.md`.
- Mỗi file một chủ đề, tên file nói rõ chủ đề (`testing.md`, `openapi.md`).
- Rule cá nhân dùng cho mọi project đặt ở `~/.claude/rules/`.
- Với `CLAUDE.md` có thêm hai lối tắt: `/init` sinh bản đầu từ codebase, còn `/memory` liệt kê các file `CLAUDE.md` của phạm vi user và project, chọn một file là mở nó trong editor (file chưa có thì được tạo). Cả hai được giải thích kỹ ở [Bài 7](07-claude-code-co-ban.md#claudemd-và-memory).

> **Lưu ý:** Chỉ file đuôi `.md` nằm trong `.claude/rules/` mới được nhận. File đặt sai chỗ, ví dụ `.claude/openapi.md` hay `rules/openapi.md` ở gốc project, thì Claude Code không đọc, và cũng không báo gì. Đây là lý do phổ biến nhất khiến rule "không ăn" khi các bạn tự tạo file bằng tay.

### Cấu tạo của một file rule

Rule là Markdown, có thể có thêm khối **frontmatter** ở đầu file (phần nằm giữa hai dòng `---`). Frontmatter của rule chỉ có **một** trường:

| Trường | Ý nghĩa |
|---|---|
| `paths` | Danh sách glob pattern, viết dạng list YAML hoặc một chuỗi các pattern cách nhau bằng dấu phẩy. Có trường này thì rule chỉ được nạp khi Claude làm việc với file khớp pattern. Không có thì rule được nạp lúc mở phiên, giống `CLAUDE.md`. |

`paths` là trường duy nhất Claude Code đọc trong rule. Mọi trường khác, chẳng hạn một `description` hay một cờ bật tắt mang từ công cụ khác sang, đều bị bỏ qua mà không báo lỗi. Claude Code cũng cắt frontmatter ra trước khi đưa rule vào context.

Đây là file `.claude/rules/openapi.md` hoàn chỉnh dùng cho hai demo cuối bài. Các bạn chép nguyên vào là chạy được:

````markdown
---
paths:
  - "docs/**/*.yaml"
  - "docs/**/*.yml"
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

Hãy đặt pattern trong dấu nháy kép như trên. Trong YAML, ký tự `*` đứng đầu một giá trị có nghĩa riêng, nên một pattern như `**/*.ts` không có nháy sẽ làm hỏng cả khối frontmatter.

> **Lưu ý:** Nếu YAML trong frontmatter sai cú pháp, Claude Code bỏ qua cả khối frontmatter và nạp rule **như thể không có `paths`**. Rule gắn theo file lặng lẽ biến thành rule luôn nạp và tốn context ở mọi phiên. Chạy `claude --debug` để xem lỗi parse.

### Import file bằng `@`

`CLAUDE.md` có thể kéo thêm file khác vào bằng cú pháp `@đường/dẫn`:

```markdown
See @README.md for project overview and @package.json for available npm commands.

# Additional instructions
- Git workflow: @docs/git-instructions.md
```

- Đường dẫn tương đối được tính từ file chứa dòng import, không phải từ thư mục các bạn đang đứng. Đường dẫn tuyệt đối và `~/...` cũng dùng được.
- File được import có thể import tiếp, tối đa bốn cấp.
- Lần đầu gặp import trỏ ra ngoài thư mục project, Claude Code hiện hộp thoại xin phép. Các bạn từ chối thì các import đó bị tắt.
- `@` nằm trong backtick hoặc trong code block không phải import.

Import giúp chia file cho gọn nhưng **không giảm** chi phí context, vì file được import vẫn nạp cùng lúc với `CLAUDE.md`. Đó là lý do phần pattern ở trên viết đường dẫn trong backtick chứ không import. Công dụng hay gặp nhất của import là dòng `@AGENTS.md`, sẽ gặp ở [phần AGENTS.md](#agentsmd-chuẩn-chung-giữa-các-agent).

Đừng nhầm với `@` trong ô prompt: gõ `@docs/openapi.yaml` khi đang chat là đưa nội dung file đó vào hội thoại ngay lượt này, như đã nói ở phần [Nhắc file bằng `@`](07-claude-code-co-ban.md#nhắc-file-bằng-) của Bài 7.

---

## Claude Code nạp chỉ dẫn theo những cách nào

Nhìn từ phía nhu cầu, một chỉ dẫn có thể cần có mặt theo bốn kiểu: luôn có mặt, có mặt khi agent chạm vào một nhóm file, có mặt khi agent tự thấy cần, và có mặt khi các bạn gọi. Một số công cụ gom cả bốn kiểu vào một loại file rule. Claude Code thì không: rule của nó chỉ có hai chế độ (có hoặc không có `paths`), hai nhu cầu còn lại do skill và cú pháp `@` đảm nhận.

| Nhu cầu | Cơ chế trong Claude Code | Được nạp khi nào | Nhận xét |
|---|---|---|---|
| **Luôn có mặt** | `CLAUDE.md`, rule không có `paths`, file được import bằng `@` | Lúc mở phiên | Chỉ hợp với chỉ dẫn thật sự chung. Rule viết doc mà luôn nạp là tốn token vô ích. |
| **Gắn theo đường dẫn** | Rule có `paths`; `CLAUDE.md` đặt trong thư mục con | Khi Claude đọc, ghi hoặc sửa file khớp pattern (hoặc file nằm trong thư mục con đó) | Dễ đoán nhất, vì điều kiện nạp là đường dẫn chứ không phải phán đoán của model. Mình dùng nhiều nhất. |
| **Agent tự quyết dựa trên mô tả** | Skill, với trường `description` | Mô tả luôn nằm trong context; nội dung chỉ nạp khi Claude thấy yêu cầu khớp mô tả | Rule không có trường mô tả, nên muốn kiểu này thì viết skill. Phụ thuộc hoàn toàn vào chất lượng mô tả. |
| **Các bạn chủ động gọi** | Gõ `/tên-skill` ở đầu tin nhắn, hoặc nhắc file bằng `@` trong prompt | Ngay lượt đó | Skill chỉ cho gọi tay thì thêm `disable-model-invocation: true`. Với một file chỉ dẫn lẻ, gõ `@.claude/rules/openapi.md` trong prompt là đủ. |

```mermaid
flowchart TD
    S["Một chỉ dẫn cho project"] --> Q1{"Cần ở mọi phiên?"}
    Q1 -->|"Có"| A["CLAUDE.md hoặc rule không có paths<br/>nạp lúc mở phiên"]
    Q1 -->|"Không"| Q2{"Gắn với một nhóm file<br/>xác định bằng đường dẫn?"}
    Q2 -->|"Có"| C["Rule có paths<br/>nạp khi Claude chạm file khớp pattern"]
    Q2 -->|"Không"| Q3{"Muốn Claude tự nhận ra<br/>lúc nào cần?"}
    Q3 -->|"Có"| B["Skill có description<br/>Claude đọc mô tả rồi tự quyết định"]
    Q3 -->|"Không, mình tự gọi"| D["Gõ /tên-skill<br/>hoặc nhắc file bằng @ trong prompt"]
```

Với skill, mô tả đóng đúng vai trò của description trong tool MCP ở Bài 4: nó là thứ duy nhất agent thấy trước khi quyết định. Hãy viết mô tả nói rõ **khi nào** dùng ("dùng khi viết hoặc sửa tài liệu OpenAPI, Swagger, file YAML trong docs"), không chỉ nói nó **là gì**. Skill được giới thiệu ở [phần Agent Skills](#agent-skills) bên dưới.

### Viết pattern cho trường `paths`

Pattern của project rule được tính từ thư mục chứa thư mục `.claude` của rule, tức gốc project. Pattern của rule trong `~/.claude/rules/` được tính từ thư mục các bạn mở phiên.

| Pattern | Ý nghĩa |
|---|---|
| `docs/*.yaml` | Các file YAML nằm ngay trong `docs`, không tính thư mục con |
| `docs/**/*.yaml` | Các file YAML trong `docs` và mọi thư mục con |
| `src/**/*.dto.ts` | Mọi file DTO trong `src` |
| `**/*.test.ts` | Mọi file test ở bất kỳ đâu trong project |
| `docs/**/*.{yaml,yml}` | Hai đuôi file trong một pattern |

Cú pháp này gọi là glob: `*` khớp một đoạn tên bất kỳ trong một cấp thư mục, `**` khớp số cấp thư mục bất kỳ, `{yaml,yml}` khớp một trong các lựa chọn trong ngoặc. Nhớ kiểm tra đuôi file thật của các bạn: pattern `*.yaml` không khớp file `.yml`.

### Mẹo kiểm tra rule có ăn hay không

Thêm tạm vào cuối rule một chỉ dẫn mà kết quả nhìn thấy ngay:

```text
First, say hello as "Doc Bot, API documentation engineer".
```

Rồi kiểm tra:

1. Tạo một file khớp pattern, ví dụ `docs/openapi.yaml`. Bắt đầu phiên mới (gõ `/clear`, hoặc thoát rồi chạy lại `claude` ở gốc project) và giao một việc buộc Claude mở file đó, ví dụ `Read docs/openapi.yaml and tell me what is in it.`
2. Câu chào xuất hiện ở đầu câu trả lời nghĩa là rule đã được nạp.
3. Thử với một file trong thư mục con, ví dụ `docs/a/test.yaml`. Rule vẫn phải được nạp.
4. Gõ `/clear`, rồi hỏi một câu không đụng tới `docs`, ví dụ `What does src/main.ts do?`. Lần này **không** được có câu chào. Nếu vẫn có, rule đang bị nạp ở mọi phiên, thường do frontmatter hỏng.
5. Không thấy câu chào ở bước 2 thì kiểm tra theo thứ tự: file có nằm trong `.claude/rules/` với đuôi `.md` không; frontmatter có nằm ở đầu file và đủ hai dòng `---` không; pattern có khớp đường dẫn thật không; các bạn có chạy `claude` từ gốc project không. Nhấn `Ctrl+O` để xem Claude đã thật sự mở những file nào. Rule gắn theo đường dẫn chỉ được nạp khi Claude chạm tới file khớp pattern; nếu nó trả lời mà không mở file nào trong `docs`, rule chưa có dịp được nạp.

Ngoài câu chào còn hai công cụ để nhìn tận nơi:

- `/context all` cho biết context đang chứa những gì; mục **Memory files** liệt kê các file `CLAUDE.md` đã nạp lúc mở phiên. Cách đọc lệnh này nằm ở [Bài 7](07-claude-code-co-ban.md#quản-lý-context-và-phiên-làm-việc).
- Hook `InstructionsLoaded` ghi lại file `CLAUDE.md` và rule nào được nạp, lúc nào, vì sao. Hook được dạy ở [Bài 8](08-claude-code-skills-subagent-hooks.md#hooks).

Kiểm tra xong thì xoá dòng chào đi. Cách này dùng được cho mọi cơ chế ở phần sau, kể cả AGENTS.md và skill.

---

## Chỉ dẫn cá nhân và bộ rule mình đang dùng

Chỉ dẫn cá nhân áp dụng cho mọi project nằm ở `~/.claude/CLAUDE.md`, hoặc chia thành nhiều file trong `~/.claude/rules/`. Cách nhanh nhất để mở file là gõ `/memory` trong một phiên Claude Code rồi chọn file `CLAUDE.md` ở phạm vi user; file chưa có thì Claude Code tạo cho các bạn. Ở Windows, `~/.claude` là `%USERPROFILE%\.claude`.

Những file này không nằm trong project nên không vào Git: đồng nghiệp của các bạn không thấy chúng. Vì vậy chỉ dẫn cá nhân chỉ nên chứa **sở thích cá nhân**, còn quy ước của project phải nằm trong `CLAUDE.md`, `.claude/rules/` hoặc `AGENTS.md` của project. Ghi chú riêng cho một project (URL môi trường thử của các bạn, dữ liệu test ưa dùng) thì đặt vào `CLAUDE.local.md` ở gốc project và thêm file này vào `.gitignore`.

Đừng nhầm các file này với **auto memory**, nơi Claude tự ghi lại những điều nó học được trong lúc làm việc. Auto memory được giới thiệu ở [Bài 7](07-claude-code-co-ban.md#auto-memory-và-lệnh-memory).

Đây là bộ chỉ dẫn cá nhân mình dùng cho mọi project, các bạn chép vào `~/.claude/CLAUDE.md` rồi sửa theo ý:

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
| Câu chào cố định | Mẹo kiểm tra: thấy câu chào tức là file chỉ dẫn cá nhân đang được nạp |
| Không sinh comment | Comment do AI viết thường chỉ lặp lại code, tốn token output và làm file dài thêm |
| Tách dữ liệu khỏi logic | File logic ngắn hơn, agent khỏi đọc cả khối dữ liệu khi sửa logic |
| Code clean, xoá code thừa | Khi đổi giải pháp, agent hay để nguyên các hàm cũ không còn dùng |
| **Tóm tắt việc đã xong và chưa xong** | Xem bên dưới |

Theo kinh nghiệm của mình, rule cuối cùng là rule **hữu ích nhất**. Bản tóm tắt cuối mỗi task để lại trong context một mục ghi rõ việc đã làm và việc còn lại. Agent dùng nó để đi tiếp mà không phải suy lại từ cả chuỗi tool call phía trên, còn các bạn dùng nó để quyết định có bắt đầu phiên mới hay không.

Hai điều cần nhớ khi viết rule:

- Rule dài chưa chắc tốt hơn. Mỗi dòng đều chiếm context ở mọi lượt gọi.
- Bộ rule xin về từ nơi khác thường không hợp với project và model của các bạn, mang về chỉ làm tăng context. Tham khảo ý tưởng thì được, chép nguyên thì không nên.

---

## AGENTS.md chuẩn chung giữa các agent

`CLAUDE.md` và `.claude/rules/` chỉ Claude Code đọc. Khi team có người dùng Claude Code, người dùng Codex, người dùng GitHub Copilot, các bạn cần một chỗ ghi chỉ dẫn mà agent nào cũng đọc. Đó là **AGENTS.md**.

[AGENTS.md](https://agents.md/) là một định dạng mở, do Agentic AI Foundation thuộc Linux Foundation bảo trợ. Trang chủ mô tả nó là "README dành cho agent": README viết cho người, AGENTS.md chứa những chi tiết agent cần mà đặt vào README thì rối (lệnh build và test, quy ước code, điều cấm). Nó là Markdown thuần:

- **Không có frontmatter, không có trường bắt buộc.** Heading nào cũng được, agent đọc toàn bộ văn bản.
- **Đặt ở gốc project.** Agent tự đọc khi bắt đầu phiên, các bạn không cần nhắc.
- **Có thể đặt thêm trong thư mục con.** File gần với file đang sửa nhất được ưu tiên. Cách này hợp với monorepo: `apps/web/AGENTS.md` cho frontend, `apps/api/AGENTS.md` cho backend.
- **Lời các bạn nói trong chat vẫn thắng** mọi thứ ghi trong file.

Trang agents.md liệt kê các công cụ đọc định dạng này, trong đó có Codex, GitHub Copilot coding agent, VS Code, Zed, Devin, Jules, Aider. Cách từng công cụ xử lý file lồng nhau khác nhau đôi chút.

**Codex** coi `AGENTS.md` là file chỉ dẫn gốc của nó. Theo [tài liệu Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md), Codex đọc một file cá nhân trong `~/.codex`, rồi nối các file từ gốc project xuống thư mục đang đứng. File càng gần thư mục hiện tại càng đứng sau, nên chỉ dẫn của nó ghi đè được file phía trên. Codex ngừng nạp khi tổng dung lượng chạm giới hạn, mặc định 32 KiB.

**Claude Code** dùng `CLAUDE.md` làm file chính, và [đọc `AGENTS.md`](https://code.claude.com/docs/en/memory) theo quy tắc sau:

| Trong project có | Claude Code đọc |
|---|---|
| `AGENTS.md`, không có `CLAUDE.md` hay `CLAUDE.local.md` ở thư mục làm việc và các thư mục cha | `AGENTS.md` |
| Cả `AGENTS.md` lẫn `CLAUDE.md` | Chỉ `CLAUDE.md` |
| `CLAUDE.md` có dòng `@AGENTS.md` | `CLAUDE.md`, kèm nội dung `AGENTS.md` qua import |

Hàng thứ hai là cái bẫy hay gặp: chỉ cần thêm một `CLAUDE.md` (kể cả một `CLAUDE.local.md` ghi chú riêng) là Claude Code thôi đọc `AGENTS.md`. Cách chắc chắn nhất khi team dùng nhiều công cụ là giữ `AGENTS.md` làm nguồn chung và để `CLAUDE.md` import nó, phần dành riêng cho Claude Code viết bên dưới dòng import:

```markdown
@AGENTS.md

## Claude Code

- Rule theo loại file nằm trong `.claude/rules/`.
```

Các bạn kiểm tra bằng `/memory`: đường dẫn của `AGENTS.md` (hoặc `CLAUDE.md` có import) phải nằm trong danh sách. Chi tiết về `CLAUDE.md` nằm ở [Bài 7](07-claude-code-co-ban.md#claudemd-và-memory).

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

Rule gắn theo file và `CLAUDE.md` hay AGENTS.md giải quyết được chỉ dẫn ngắn. Còn một loại nữa: **quy trình dài chỉ thỉnh thoảng mới dùng**, ví dụ "tạo một module mới đúng kiến trúc" gồm mười bước, kèm template và script. Đặt nó vào `CLAUDE.md` hay AGENTS.md thì phiên nào cũng trả tiền cho nó; đặt vào rule có `paths` thì không có đường dẫn nào đại diện cho "lúc cần tạo module mới".

**Agent Skills** sinh ra cho loại này, và trong Claude Code đây cũng là cơ chế duy nhất cho kiểu "agent đọc mô tả rồi tự quyết định có nạp hay không". Đây là một [chuẩn mở](https://agentskills.io/specification): mỗi skill là một thư mục chứa file `SKILL.md`, có thể kèm script, tài liệu và template.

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

Từng công cụ có thể thêm trường riêng. Claude Code chẳng hạn có thêm `when_to_use` (bổ sung câu mẫu và tình huống kích hoạt, nối vào sau `description`), `disable-model-invocation` (đặt `true` thì Claude không tự gọi, skill chỉ chạy khi các bạn gõ `/tên-skill`), `user-invocable` (đặt `false` thì chỉ Claude gọi được) và `paths` (giới hạn skill theo glob, viết giống trường `paths` của rule), theo [tài liệu Skills của Claude Code](https://code.claude.com/docs/en/skills). Claude Code cũng không bắt buộc `name`: bỏ trống thì tên thư mục được dùng làm tên lệnh. Bảng đầy đủ nằm ở phần [Cấu trúc của SKILL.md](08-claude-code-skills-subagent-hooks.md#cấu-trúc-của-skillmd) của Bài 8. Một skill chỉ dùng các trường của chuẩn thì chạy được trên nhiều công cụ; dùng trường riêng của Claude Code thì công cụ khác bỏ qua hoặc báo lỗi.

### Một skill hoàn chỉnh

File `.claude/skills/new-module/SKILL.md`:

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

Claude Code tìm skill ở các thư mục sau (danh sách đầy đủ, kể cả skill của plugin, ở phần [Vị trí đặt skill](08-claude-code-skills-subagent-hooks.md#vị-trí-đặt-skill) của Bài 8):

| Phạm vi | Thư mục | Lệnh để gọi |
|---|---|---|
| Project, commit lên Git cho cả team | `.claude/skills/<tên-skill>/SKILL.md` | `/tên-skill` |
| Cá nhân, mọi project trên máy | `~/.claude/skills/<tên-skill>/SKILL.md` | `/tên-skill` |

Một số agent khác đọc skill ở thư mục trung lập `.agents/skills/`, nhưng tài liệu của Claude Code không liệt kê thư mục này. Khi dùng Claude Code, các bạn đặt skill trong `.claude/skills/`; công cụ khác thì xem tài liệu của chính công cụ đó.

Có hai cách kích hoạt một skill trong Claude Code:

- **Tự động:** Claude thấy yêu cầu khớp `description` thì tự nạp skill. Vì vậy mô tả phải chứa những từ người dùng thật sự gõ ("thêm module", "scaffold CRUD").
- **Chủ động:** gõ `/new-module` ở **đầu** tin nhắn, có thể kèm yêu cầu phía sau, ví dụ `/new-module invoice with fields number, amount, dueDate`. Gõ `/` là thấy danh sách skill để chọn.

Gõ `/skills` để xem các skill Claude Code đã nhận. Skill vừa tạo mà chưa hiện thì chạy `/reload-skills`. Skill có tác dụng phụ (deploy, gửi tin nhắn) thì thêm `disable-model-invocation: true` để chỉ các bạn mới gọi được; quy tắc chọn nằm ở phần [Ai được gọi skill](08-claude-code-skills-subagent-hooks.md#ai-được-gọi-skill) của Bài 8.

> **Lưu ý:** Skill có thể chứa script và agent sẽ chạy script đó trên máy các bạn. Skill tải từ nơi khác về cần được đọc kỹ như đọc một dependency lạ: mở `SKILL.md` và mọi file trong `scripts/` trước khi dùng. Nguyên tắc an toàn với MCP server ở Bài 4 áp dụng y nguyên cho skill.

---

## Khi nào dùng cái nào

Câu hỏi để chọn là: **chỉ dẫn này cần có mặt trong context lúc nào?**

```mermaid
flowchart TD
    Q0{"Chỉ dẫn của riêng mình<br/>hay của project?"}
    Q0 -->|"Riêng mình, mọi project"| U["~/.claude/CLAUDE.md"]
    Q0 -->|"Của project"| Q1{"Cần ở mọi phiên làm việc?"}
    Q1 -->|"Có, và ngắn"| AG["CLAUDE.md<br/>(import @AGENTS.md nếu team<br/>dùng nhiều công cụ)"]
    Q1 -->|"Không"| Q2{"Gắn với một nhóm file<br/>xác định bằng đường dẫn?"}
    Q2 -->|"Có"| GL["Rule trong .claude/rules/<br/>có paths"]
    Q2 -->|"Không"| Q3{"Quy trình nhiều bước,<br/>có file kèm theo?"}
    Q3 -->|"Có"| SK["Agent Skill"]
    Q3 -->|"Không, chỉ vài dòng"| RI["Skill ngắn chỉ có SKILL.md<br/>hoặc một dòng trong CLAUDE.md"]
```

| Cơ chế | Được nạp khi nào | Dùng chung giữa các công cụ | Hợp với |
|---|---|---|---|
| **AGENTS.md** | Mọi phiên. Claude Code đọc khi không có `CLAUDE.md`, hoặc qua dòng `@AGENTS.md` | Có, đây là chuẩn mở | Lệnh build và test, bản đồ kiến trúc, ranh giới, link tới pattern |
| **`CLAUDE.md` của project** | Mọi phiên | Không, chỉ Claude Code | Như AGENTS.md. Team dùng nhiều công cụ thì để nội dung chung ở AGENTS.md và import vào |
| **Rule không có `paths`** | Mọi phiên | Không | Tách một `CLAUDE.md` dài thành từng chủ đề cho dễ bảo trì. Không tiết kiệm context |
| **Rule có `paths`** | Khi Claude chạm file khớp pattern | Không, mỗi công cụ một định dạng | Quy ước của một loại file: tài liệu OpenAPI, test, migration, DTO |
| **`CLAUDE.md` trong thư mục con** | Khi Claude chạm file trong thư mục đó | Không | Quy ước của một vùng code, ví dụ `apps/web/` trong monorepo |
| **`~/.claude/CLAUDE.md`, `CLAUDE.local.md`** | Mọi phiên (mọi project, hoặc một project) | Không | Sở thích cá nhân: ngôn ngữ trả lời, cách tóm tắt, URL môi trường thử của riêng mình |
| **Managed policy `CLAUDE.md`** | Mọi phiên của mọi người dùng trên máy | Không | Quy định của tổ chức do bộ phận IT triển khai |
| **Agent Skill** | Mô tả luôn có mặt, nội dung chỉ nạp khi Claude thấy cần hoặc khi các bạn gõ `/tên-skill` | Có, đây là chuẩn mở | Quy trình dài, có script hoặc template: tạo module, release, viết migration |

Rule gắn theo đường dẫn là khái niệm chung, chỉ khác định dạng ở từng công cụ:

| Công cụ | Chỉ dẫn luôn nạp | Chỉ dẫn gắn theo đường dẫn |
|---|---|---|
| Claude Code | `CLAUDE.md`, `.claude/rules/*.md` không có `paths` | `.claude/rules/*.md` với `paths`, `CLAUDE.md` trong thư mục con |
| Codex | `AGENTS.md` | `AGENTS.md` đặt trong thư mục con |
| GitHub Copilot | `.github/copilot-instructions.md`, `AGENTS.md` | `.github/instructions/*.instructions.md` với `applyTo` |
| Devin Desktop | `AGENTS.md`, rule có `trigger: always_on` | `.devin/rules/*.md` với `trigger: glob` và `globs` |

Nguồn: [Claude Code](https://code.claude.com/docs/en/memory), [Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions), [Devin Desktop](https://docs.devin.ai/desktop/cascade/memories). Tên trường và vị trí file thay đổi theo phiên bản, các bạn đối chiếu với tài liệu trước khi dùng.

Cách mình phối hợp trong một project: một `AGENTS.md` ngắn làm bản đồ, được `CLAUDE.md` import; vài rule có `paths` cho những loại file mà agent hay làm sai; một hai skill cho quy trình lặp lại; còn `~/.claude/CLAUDE.md` chỉ có sáu dòng ở trên. Đừng ghi cùng một chỉ dẫn ở hai nơi: khi sửa một nơi mà quên nơi kia, agent nhận hai chỉ dẫn mâu thuẫn và các bạn không biết nó theo bên nào.

---

## Demo 1: viết OpenAPI doc với project rule

Mục tiêu: dùng rule `openapi` (rule trong `.claude/rules/` có `paths` trỏ vào `docs`) để agent viết tài liệu OpenAPI cho project.

Nếu chưa có project, các bạn tạo một thư mục trống, chạy `git init`, mở thư mục đó trong VS Code, mở terminal tích hợp (`` Ctrl+` ``), gõ `claude` rồi dựng nhanh bằng prompt sau. Claude Code sẽ hỏi quyền trước khi tạo file và chạy lệnh như `npm install`; các bạn đọc và duyệt từng bước (các chế độ quyền được giải thích ở [Bài 7](07-claude-code-co-ban.md#quyền-và-permission-mode)). Xong thì commit kết quả:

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

1. Ở gốc project, tạo file rule và một file tài liệu trống:

```bash
mkdir -p .claude/rules docs
touch .claude/rules/openapi.md docs/openapi.yaml
```

2. Mở `.claude/rules/openapi.md` trong VS Code, dán nội dung ở phần [Cấu tạo của một file rule](#cấu-tạo-của-một-file-rule), rồi thêm tạm dòng chào ở phần [Mẹo kiểm tra rule có ăn hay không](#mẹo-kiểm-tra-rule-có-ăn-hay-không) vào cuối file.

File `docs/openapi.yaml` trống có một vai trò: rule gắn theo đường dẫn chỉ được nạp khi Claude đọc, ghi hoặc sửa một file khớp pattern. Có sẵn `docs/openapi.yaml` thì ngay từ đầu Claude đã có một file khớp để mở, và rule vào context trước khi nó viết phần lớn tài liệu.

### Bước 2: viết doc cho module todo

Ở gốc project, chạy `claude` (hoặc gõ `/clear` nếu đang ở trong một phiên) để bắt đầu với context trống, rồi prompt:

```text
Write OpenAPI docs for the todo module, starting from docs/openapi.yaml.
```

Các bạn không cần nhắc tới rule. Những điều cần quan sát:

- Câu chào xuất hiện, nghĩa là rule đã được nạp. Câu chào có thể xuất hiện sau vài bước đọc code chứ không phải ngay dòng đầu, vì rule chỉ vào context lúc Claude chạm tới file trong `docs`.
- Danh sách file agent đọc, xem bằng `Ctrl+O`. Với cách chia file ở phần kiến trúc, agent chỉ cần mở controller, các DTO và entity của `todo`, không lấn sang module khác. Nếu nó đọc lan man, đó là tín hiệu tên file hoặc ranh giới module chưa rõ.
- Lượng context đã dùng sau lượt chạy: gõ `/context` và ghi lại con số này để so với Demo 2.

Mở file trong VS Code bằng extension xem OpenAPI để xem giao diện tài liệu. Agent viết phần schema dựa trên DTO, nên DTO càng gọn thì schema càng chuẩn.

**Vì sao DTO nhỏ có lợi.** Nếu API create nhận nguyên một object khổng lồ thay vì một DTO chỉ gồm những trường cần thiết, thì agent tốn context để đọc, còn tài liệu thì khó dùng. DTO nhỏ có lợi cho cả tài liệu lẫn người đọc tài liệu.

### Bước 3: viết tiếp cho module user

Trong cùng phiên:

```text
Continue for the user module.
```

Agent đọc các file của `user` rồi viết thêm. Lượt này có thể không có câu chào, vì chỉ dẫn "first, say hello" đã được thực hiện ở lượt đầu. Muốn lượt nào cũng chào thì ghi rõ trong rule: `Every time you respond, first say hello...`. Chi tiết nhỏ này cho thấy model đọc rule theo đúng nghĩa đen của câu chữ.

Nếu rule không tự được nạp, các bạn đưa nó vào bằng tay: nhắc file rule bằng `@` ở đầu prompt, ví dụ `@.claude/rules/openapi.md Continue for the user module.` Nội dung file được đưa thẳng vào hội thoại ở lượt đó. Đây là cách "chủ động gọi" ở phần [Claude Code nạp chỉ dẫn theo những cách nào](#claude-code-nạp-chỉ-dẫn-theo-những-cách-nào). Sau đó các bạn vẫn nên quay lại tìm vì sao rule không tự nạp, theo các bước ở phần mẹo kiểm tra.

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

Để làm lại demo này từ kết quả Demo 1, các bạn yêu cầu agent gộp mọi thứ về một file `docs/openapi.yaml` trước, commit, rồi bắt đầu. Rule `openapi` sẽ được nạp khi agent chạm vào `docs` và nó yêu cầu tách file theo module, nên trong prompt gộp các bạn nói rõ là tạm bỏ qua dòng đó:

```text
Merge all files in docs/ into a single docs/openapi.yaml and delete the others.
For this task only, ignore the file layout line in the OpenAPI rule.
```

### Bước 1: bắt đầu phiên mới

Gõ `/clear` để bỏ hết context cũ. Phiên mới vẫn có `CLAUDE.md` và các rule, vì chúng được nạp lại từ file.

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

Sửa entity và DTO của user: thêm trường `avatar` (chuỗi URL, không bắt buộc), có ở cả thao tác update. Sau đó gõ `/clear` để có một phiên hoàn toàn trống, không nhắc file nào bằng `@`, và prompt:

```text
I have updated some fields in the user model. Update OpenAPI docs.
```

Agent đọc entity và DTO của user, rồi chỉ mở và sửa `docs/schemas/user.yaml` và `docs/paths/user.yaml`. Rule `openapi` tự được nạp khi agent chạm tới file trong `docs`, và dòng "chỉ sửa các file tài liệu của module liên quan" trong rule giữ cho nó không đụng tới `todo`.

Gõ `/context` và so lượng context đã dùng với con số các bạn ghi ở Demo 1. Lượt cập nhật trên file đã tách phải nhỏ hơn rõ rệt so với việc đọc lại cả một file gộp. Cách này cũng tránh một kiểu lỗi hay gặp với file lớn: agent chỉ đọc một khúc, tưởng là đủ, hiểu sai rồi sửa sai.

Bài học từ hai demo: kiến trúc tốt (cho cả code lẫn tài liệu) cộng vài dòng rule đúng chỗ thì agent làm rất gọn. Nhưng **đừng lạm dụng rule**. Rule dài gây hại cho context, và context càng đầy thì model càng dễ bỏ sót chỉ dẫn, kể cả chính những rule đó.

---

## Lỗi thường gặp và mẹo

- **File service quá lớn.** Một class nhiều method dài cả nghìn dòng buộc agent đọc toàn bộ dù chỉ sửa một luồng. Chia theo luồng, mỗi file một nhiệm vụ, tên file nói rõ việc nó làm.
- **Master context phình to.** Đừng chép code mẫu của mọi pattern vào. Ghi tên pattern và link sang file.
- **Dùng cú pháp import thay cho link.** Trong `CLAUDE.md`, `@path` nạp nguyên file vào context ngay từ đầu phiên. Muốn agent chỉ đọc khi cần thì viết đường dẫn dạng chữ thường trong backtick.
- **Nghĩ rule càng dài càng tốt.** Rule được gửi lại ở mọi lượt gọi; rule dài làm dày context và làm loãng chính nó.
- **Bê nguyên bộ rule của người khác.** Thường không hợp và chỉ làm tăng context. Kiểm tra năng lực nội tại của model trước, sai đâu thêm rule đó.
- **Để rule chuyên biệt luôn nạp.** Rule viết doc mà không có `paths` thì bị nạp vào mọi phiên, tốn token vô ích. Thêm `paths` để nó chỉ nạp khi agent chạm vào `docs`.
- **Rule không được nạp.** Kiểm tra lần lượt: file nằm trong `.claude/rules/` với đuôi `.md`, frontmatter ở đầu file và đủ hai dòng `---`, pattern khớp đường dẫn thật (`.yaml` khác `.yml`, `docs` khác `doc`), `claude` được chạy từ gốc project, và agent có thật sự mở file khớp pattern hay không (`Ctrl+O`). Cần thì nhắc file rule bằng `@` trong prompt để đưa vào bằng tay.
- **Rule gắn theo file lại nạp ở mọi phiên.** Thường do YAML của frontmatter hỏng, ví dụ pattern bắt đầu bằng `*` mà không đặt trong dấu nháy. Claude Code khi đó bỏ qua `paths` mà không báo gì; chạy `claude --debug` để xem lỗi.
- **Mang rule từ công cụ khác sang mà giữ nguyên frontmatter.** Các trường như `description`, `globs` hay một cờ "always apply" không có nghĩa gì với Claude Code và bị bỏ qua, nên rule thành luôn nạp. Đổi sang `paths`, hoặc chuyển thành skill nếu các bạn cần agent tự quyết định dựa trên mô tả.
- **Thêm `CLAUDE.md` rồi thấy Claude Code "quên" AGENTS.md.** Có `CLAUDE.md` (kể cả `CLAUDE.local.md`) thì Claude Code thôi đọc `AGENTS.md`. Thêm dòng `@AGENTS.md` vào `CLAUDE.md`.
- **Đặt quy ước của project vào `~/.claude/CLAUDE.md`.** Đồng nghiệp không có file cá nhân của các bạn, nên agent của họ làm khác. Quy ước chung phải nằm trong Git.
- **Ghi cùng một chỉ dẫn ở nhiều nơi.** AGENTS.md nói một kiểu, rule nói kiểu khác, skill nói kiểu thứ ba. Mỗi chỉ dẫn một chỗ.
- **Mô tả skill hoặc rule quá chung chung.** "Helps with docs" không giúp agent quyết định. Viết rõ làm gì và dùng khi nào, có những từ người dùng thật sự gõ.
- **Tên skill không trùng tên thư mục.** Đặc tả yêu cầu `name` trùng tên thư mục chứa `SKILL.md`.
- **Coi rule là hàng rào bảo mật.** Rule là lời dặn, model có thể không theo. Thứ bắt buộc phải đúng cần lint, test, CI hoặc quyền truy cập thật.
- **Tin tuyệt đối vào tài liệu do AI viết.** Luôn dò lại ràng buộc, enum, danh sách trường với source code.
- **Tách file khi đã quá lớn.** Lệnh refactor buộc agent đọc toàn bộ nên rất hao token và dễ sai. Tách sớm.
- **Mẹo: thêm câu chào cố định** để biết rule có đang chạy hay không, xong thì xoá.
- **Mẹo: thêm rule "tóm tắt việc đã xong và chưa xong sau mỗi task".** Đây là rule mình thấy hữu ích nhất để giữ mạch công việc.
- **Mẹo: gõ `/clear` khi đổi việc**, và để `CLAUDE.md`, rule cùng AGENTS.md mang lại phần context cần thiết thay vì kéo theo cả hội thoại cũ.

---

## Câu hỏi thường gặp

**Rule có phải là system prompt không?**
Về bản chất thì cùng loại: đều là chỉ dẫn đặt ở đầu context và được gửi lại ở mỗi lượt gọi model. Điểm khác là system prompt của hãng các bạn không sửa được và có mức ưu tiên cao hơn, nên đôi khi agent không tuân thủ rule.

**Rule khác gì một câu dặn trong prompt thông thường?**
Câu dặn trong prompt nằm ở một vị trí trong hội thoại và trôi dần ra xa khi hội thoại dài, hoặc mất khi hội thoại bị tóm tắt. Rule nằm ở đầu context nên được gửi lại ở mỗi lượt, và được nạp lại từ file ở mỗi phiên mới.

**Nên để rule luôn nạp hay gắn theo đường dẫn?**
Mình dùng rule có `paths` nhiều nhất vì điều kiện nạp là đường dẫn, dễ đoán và dễ kiểm tra. Rule không có `paths` thì tốn context như `CLAUDE.md`, chỉ đáng dùng cho chỉ dẫn thật sự chung mà các bạn muốn tách khỏi `CLAUDE.md` cho dễ bảo trì. Khi không có đường dẫn nào đại diện cho tình huống, các bạn viết skill với mô tả viết kỹ. Muốn tự đưa một chỉ dẫn vào đúng lúc thì gõ `/tên-skill` hoặc nhắc file bằng `@`.

**Đã có AGENTS.md thì có cần `.claude/rules/` nữa không?**
AGENTS.md luôn được nạp nên chỉ hợp với nội dung ngắn và chung. Thứ chỉ liên quan tới một loại file (quy ước OpenAPI, quy ước viết test) nên nằm trong rule gắn theo glob để không chiếm context ở những phiên không liên quan. Nếu project nhỏ và chỉ có vài chục dòng chỉ dẫn, một file AGENTS.md là đủ.

**Team dùng nhiều công cụ khác nhau thì tổ chức thế nào?**
Đặt phần chung vào AGENTS.md và các file pattern mà AGENTS.md link tới, vì đó là thứ agent nào cũng đọc. Quy trình dài thì viết thành Agent Skill. Rule theo định dạng riêng của từng công cụ chỉ dùng cho phần thật sự cần cơ chế gắn theo đường dẫn, và giữ chúng ngắn để việc duy trì song song không thành gánh nặng.

**Sao rule của Claude Code không có trường mô tả như skill?**
Vì Claude Code chia việc rõ ràng: rule trả lời câu hỏi "nạp lúc nào" bằng thời điểm (mở phiên) hoặc đường dẫn (`paths`), không bằng phán đoán của model. Kiểu "agent đọc mô tả rồi tự quyết định" thuộc về skill. Một skill không nhất thiết phải dài: một `SKILL.md` vài dòng với `description` viết kỹ là đủ cho chỉ dẫn ngắn mà không gắn được với đường dẫn nào. Khi cần thêm script, template hay tài liệu tham chiếu, skill mang theo được, và theo chuẩn mở nên dùng lại được ở công cụ khác.

**Vì sao lượt sau trong cùng phiên agent không chào theo rule nữa?**
Vì chỉ dẫn "first, say hello" đã được thực hiện ở lượt đầu. Muốn lượt nào cũng chào thì ghi rõ "every time" trong rule.

**Có nên đặt rule "mỗi file không quá N dòng" không?**
Ý tưởng giữ file ngắn là đúng, nhưng một con số trong rule không đảm bảo được điều đó: agent đang viết dở thì vẫn vượt. Cách chắc hơn là kiến trúc: mỗi use case một file thì file tự ngắn. Nếu muốn có giới hạn cứng, đặt nó vào lint.

**AGENTS.md nên dài bao nhiêu?**
Chuẩn không quy định. Vì file được nạp ở mọi phiên, mình giữ nó trong khoảng một màn hình rưỡi và đẩy mọi thứ chi tiết sang file được link. Tài liệu Claude Code khuyên mỗi file `CLAUDE.md` dưới 200 dòng; đó là trần, không phải mục tiêu.

---

## Bài tập thực hành

**Bài 1: tạo một project rule gắn theo file và kiểm tra nó có ăn.**
Trong một project bất kỳ, tạo `.claude/rules/openapi.md` theo ví dụ ở phần [Cấu tạo của một file rule](#cấu-tạo-của-một-file-rule) và thêm tạm dòng chào. Tạo `docs/openapi.yaml` và `docs/a/test.yaml`, lần lượt yêu cầu agent sửa từng file, mỗi lần trong một phiên mới (`/clear`). Sau đó cố ý làm hỏng rule theo ba cách, mỗi lần một cách, và với mỗi cách thử cả một việc trong `docs` lẫn một câu hỏi không liên quan tới `docs`: đổi pattern thành `doc/**/*.yaml`; chuyển file ra `.claude/openapi.md`; làm hỏng YAML bằng cách bỏ dấu nháy đóng của pattern đầu tiên. Tiêu chí đạt: một bảng năm dòng (hai trường hợp đúng, ba trường hợp hỏng) ghi rule có được nạp hay không, nạp ở những phiên nào, và lời giải thích của các bạn cho từng dòng. Gợi ý: không phải lỗi nào cũng khiến rule "không ăn"; có lỗi khiến rule ăn ở khắp nơi.

**Bài 2: viết AGENTS.md cho project của các bạn.**
Viết một file `AGENTS.md` không quá 60 dòng cho một project thật, gồm ít nhất: lệnh build, test, lint; bản đồ thư mục; ba ranh giới (điều không được làm); và ít nhất hai pattern viết theo kiểu link file. Mở phiên mới, không nhắc file nào bằng `@`, giao một task nhỏ (thêm một endpoint hoặc một hàm). Tiêu chí đạt: agent tự chạy đúng lệnh test các bạn ghi, tự mở đúng file pattern liên quan và không mở file pattern không liên quan. Ghi lại danh sách file agent đã đọc làm bằng chứng.

**Bài 3: viết OpenAPI doc, rà lỗi, rồi bổ sung rule.**
Dùng rule ở Bài 1 để agent viết tài liệu OpenAPI cho một module. Chọn ba chi tiết trong tài liệu (một ràng buộc độ dài, một enum, danh sách trường của một request body) và đối chiếu với source code. Với mỗi chỗ sai, thêm đúng một dòng rule nhắm vào kiểu lỗi đó rồi chạy lại trong một phiên mới. Tiêu chí đạt: danh sách lỗi tìm được kèm dòng rule tương ứng, và kết quả lần chạy lại. Không tìm ra lỗi nào cũng là một kết quả hợp lệ, miễn là các bạn ghi rõ đã đối chiếu những gì.

**Bài 4: đo lợi ích của việc tách file.**
Bắt đầu từ một file OpenAPI gộp có ít nhất hai module. Thêm một trường vào một model, mở phiên mới rồi prompt "I have updated some fields in ... model. Update OpenAPI docs." Ghi lại agent đọc những file nào (`Ctrl+O`) và lượng context đã dùng (`/context`). Quay lui bằng Git, tách file như Demo 2, rồi lặp lại đúng thao tác đó trong một phiên mới. Tiêu chí đạt: một bảng so sánh hai lần chạy (file đã đọc, context đã dùng, có sửa nhầm chỗ nào không) và một câu kết luận.

**Bài 5: đóng gói một quy trình thành Agent Skill.**
Chọn một việc các bạn làm lặp lại trong project (tạo module mới, thêm migration, viết test cho một service). Viết skill trong `.claude/skills/<tên>/` gồm `SKILL.md` và ít nhất một file trong `references/`. Thử hai cách kích hoạt, mỗi cách trong một phiên mới: gõ `/<tên>` ở đầu tin nhắn, và mô tả task bằng lời thường mà không nhắc tên skill. Tiêu chí đạt: skill hiện trong `/skills`; cả hai cách kích hoạt đều chạy đúng quy trình; và các bạn chỉ ra được file reference nào chỉ được đọc khi tới bước cần nó. Nếu cách thứ hai không kích hoạt, sửa `description` cho tới khi được và ghi lại bản mô tả trước và sau.

---

## Tóm tắt

- **Kiến trúc phục vụ cả AI.** File ngắn, đơn nhiệm, tên rõ ràng giúp agent đọc đúng file và không loãng context.
- **Hexagonal** có hai lớp: lõi bên trong (domain, service) và bên ngoài (controller ở phía driving, repository và adapter ở phía driven). Hai lớp nối qua interface (port), dependency hướng vào tâm. Thứ tự làm: domain, service, rồi infra. Service chia command và query. DTO chỉ chứa thứ thao tác cần.
- **Master context nên ngắn:** ghi tên pattern và link sang file thay vì chép code. Phân biệt link (đọc khi cần) với import (nạp ngay).
- **Rule là prompt nằm ở đầu context,** được gửi lại ở mọi lượt gọi nên bám hơn câu dặn trong chat, và cũng vì vậy mà rule dài rất tốn context. Rule đứng sau system prompt của hãng về mức ưu tiên và không phải cơ chế cưỡng chế.
- **Rule trong Claude Code:** `CLAUDE.md` có các phạm vi user (`~/.claude/CLAUDE.md`), project (`./CLAUDE.md`), local (`./CLAUDE.local.md`) và managed policy của tổ chức; các file được nối vào nhau, không file nào ghi đè file nào. Rule trong `.claude/rules/*.md` chỉ có một trường frontmatter là `paths`: không có thì luôn nạp, có thì nạp khi Claude chạm file khớp pattern. `@path` trong `CLAUDE.md` là import, nạp ngay từ đầu phiên. Kiểu "agent tự quyết dựa trên mô tả" là việc của skill; muốn tự gọi thì gõ `/tên-skill` hoặc nhắc file bằng `@` trong prompt. Kiểm tra bằng câu chào tạm, `Ctrl+O`, `/context all` và `/memory`.
- **AGENTS.md** là Markdown thuần ở gốc project, chuẩn mở mà nhiều agent cùng đọc, có thể đặt thêm trong thư mục con. Đây là file gốc của Codex; Claude Code chỉ đọc nó khi không có `CLAUDE.md`, nên khi có cả hai thì viết `@AGENTS.md` trong `CLAUDE.md`. Dùng cho lệnh, bản đồ kiến trúc, ranh giới và link tới pattern.
- **Agent Skills** là thư mục có `SKILL.md` (`name`, `description`) kèm script và tài liệu, nạp theo ba mức: mô tả, chỉ dẫn, tài nguyên. Dùng cho quy trình dài chỉ thỉnh thoảng mới cần.
- **Chọn theo thời điểm cần nạp:** mọi phiên thì `CLAUDE.md` hoặc AGENTS.md; theo loại file thì rule có `paths`; theo loại việc thì skill; sở thích cá nhân thì `~/.claude/CLAUDE.md`. Mỗi chỉ dẫn chỉ ở một chỗ.
- **Viết rule theo lỗi thực tế:** kiểm tra năng lực nội tại của model trước, sai đâu thêm rule đó. Rule mình thấy hữu ích nhất: tóm tắt việc đã xong và chưa xong sau mỗi task.
- **Tài liệu cũng cần kiến trúc.** File OpenAPI nên tách theo module và theo loại (path, schema) khi còn nhỏ. Sau khi tách, agent chỉ đọc và sửa đúng file liên quan. Luôn rà lại tài liệu do AI viết.

Các bạn vừa viết chỉ dẫn cho agent làm việc trong một repo. Sang [Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md), các bạn sẽ viết chỉ dẫn cho một trợ lý vẫn nhận việc sau khi đóng cửa sổ chat, rồi kiểm tra xem nó nhớ gì ở phiên sau và được phép gửi kết quả đi đâu.

---

[← Bài trước](04-mcp-noi-agent-voi-cong-cu.md) · [Mục lục](README.md) · [Bài tiếp →](06-tro-ly-ai-tu-chu-openclaw-hermes.md)
