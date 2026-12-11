# Bài 8: Mở rộng Claude Code bằng skills, subagent, hooks và plugin

[← Bài trước](07-claude-code-co-ban.md) · [Mục lục](README.md) · [Bài tiếp →](09-spec-driven-development-voi-spec-kit.md)

Ở [Bài 7](07-claude-code-co-ban.md), các bạn đã cài Claude Code, viết `CLAUDE.md`, làm quen với permission, quản lý context và dựng xong frontend cho một mạng xã hội nhỏ. Bài này dạy bốn cách mở rộng Claude Code: **skill** (đóng gói một prompt hoặc quy trình thành lệnh gõ được), **subagent** (giao việc cho một agent con có context riêng), **hook** (gắn script vào các sự kiện trong vòng đời của agent) và **plugin** (đóng gói cả ba thứ trên để chia sẻ). Xen giữa là các kinh nghiệm về prompt caching và giữ context sạch. Cuối bài, các bạn cho Claude Code sinh backend NestJS + MySQL cho chính project mạng xã hội đó.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Slash command và skill](#slash-command-và-skill)
- [Tạo một skill](#tạo-một-skill)
- [Truyền tham số cho skill](#truyền-tham-số-cho-skill)
- [Demo skill fe-implement cho frontend](#demo-skill-fe-implement-cho-frontend)
- [Prompt caching và vị trí của tham số](#prompt-caching-và-vị-trí-của-tham-số)
- [Quan sát agent để tối ưu context](#quan-sát-agent-để-tối-ưu-context)
- [Vì sao cần subagent](#vì-sao-cần-subagent)
- [Demo lập kế hoạch backend trong context chính](#demo-lập-kế-hoạch-backend-trong-context-chính)
- [Đặc điểm của subagent](#đặc-điểm-của-subagent)
- [Demo tạo và chạy subagent code-reviewer](#demo-tạo-và-chạy-subagent-code-reviewer)
- [Hand-off giữa subagent và main agent](#hand-off-giữa-subagent-và-main-agent)
- [Hooks](#hooks)
- [Plugin](#plugin)
- [Demo sinh backend NestJS và MySQL qua MCP](#demo-sinh-backend-nestjs-và-mysql-qua-mcp)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Tự viết được một skill có frontmatter, tham số và file phụ, và hiểu khi nào Claude tự gọi skill, khi nào chỉ các bạn gọi được.
- Hiểu prompt caching hoạt động theo prefix thế nào, cache rẻ hơn bao nhiêu, và việc đặt tham số ở cuối prompt có lợi thật ở đâu.
- Biết quan sát những gì agent đọc và chạy để cắt bớt context thừa (output của lệnh, file dài, ảnh chụp màn hình).
- Hiểu vì sao cần subagent, subagent khác main agent ở đâu, và phải trả giá gì khi dùng.
- Tạo được một subagent, gọi nó chạy, theo dõi nó, và thiết kế phần hand-off về main agent.
- Cấu hình được một hook: chọn sự kiện, viết matcher, đọc dữ liệu từ stdin, trả kết quả bằng exit code.
- Biết plugin là gì, cài từ đâu, và cần xem gì trước khi cài.

## Chuẩn bị

- Claude Code đã cài và đăng nhập, cùng các kiến thức của [Bài 7](07-claude-code-co-ban.md): `CLAUDE.md`, permission mode, plan mode, `/context`, `/compact`, `/clear`, `/resume`, cách gắn MCP.
- Mở lại repo Mini Social của Bài 7 tại thư mục gốc. Chạy app trong `frontend/` và kiểm tra trang `/u/:username` vẫn hiển thị các bài của đúng người. Chuẩn bị sẵn `docs/social-plan.md` và `.claude/rules/frontend.md` để dùng trong skill đầu tiên.
- Project đã nằm trong Git và đã commit. Các demo trong bài cho agent sửa và tạo rất nhiều file.
- Cho demo backend: Node.js, MySQL chạy ở local, và một MCP server kết nối MySQL (server các bạn tự viết ở [Bài 4](04-mcp-noi-agent-voi-cong-cu.md) là đủ). Redis là tuỳ chọn.
- Cho phần hooks: công cụ `jq` để đọc JSON trong shell (`brew install jq` trên macOS, `apt-get install jq` trên Debian và Ubuntu).

---

## Slash command và skill

Trong Claude Code, mọi lệnh bắt đầu bằng dấu `/` là **slash command**. Một số lệnh là built-in, các bạn đã dùng ở Bài 7: `/clear`, `/compact`, `/context`, `/resume`, `/mcp`. Bài này dùng thêm vài lệnh nữa:

| Lệnh | Dùng để |
|---|---|
| `/skills` | Liệt kê các skill đang có, lọc theo tên, xem skill nào tốn bao nhiêu token |
| `/reload-skills` | Quét lại thư mục skill khi skill mới tạo chưa hiện ra |
| `/tasks` | Xem và dừng các việc đang chạy nền trong phiên (shell và subagent) |
| `/hooks` | Xem các hook đang được cấu hình |
| `/plugin` | Mở trình quản lý plugin |
| `/usage` | Xem chi phí của phiên, hạn mức của gói và tỷ lệ cache hit |

Danh sách đầy đủ nằm ở trang [Commands](https://code.claude.com/docs/en/commands); trong Claude Code các bạn gõ `/` để xem.

Phần còn lại của danh sách `/` là **skill**. Một skill là một thư mục chứa file `SKILL.md`, trong đó các bạn viết chỉ dẫn cho Claude. Tên thư mục trở thành tên lệnh: thư mục `fe-implement` cho các bạn lệnh `/fe-implement`. Bản chất của nó rất đơn giản: một đoạn prompt được lưu lại để khỏi phải gõ đi gõ lại.

Skill khác một đoạn prompt lưu sẵn ở hai điểm:

- **Claude có thể tự gọi skill.** Claude Code đưa tên và phần mô tả (`description`) của mọi skill vào context. Khi yêu cầu của các bạn khớp với mô tả, Claude tự nạp skill đó mà không cần các bạn gõ lệnh.
- **Nội dung skill chỉ được nạp khi dùng.** Trong context chỉ có phần mô tả ngắn; toàn bộ `SKILL.md` chỉ vào context lúc skill được gọi. Nhờ vậy một quy trình dài gần như không tốn gì cho tới khi các bạn cần nó. Đây là điểm khác với `CLAUDE.md`, vốn được nạp trọn vào mọi phiên.

```mermaid
flowchart TB
    A["Khởi động phiên"] --> B["Claude Code nạp tên và description<br/>của mọi skill vào context"]
    B --> C{"Skill được gọi bằng cách nào?"}
    C -->|"Các bạn gõ /ten-skill"| D["Nạp toàn bộ SKILL.md<br/>thành một tin nhắn trong hội thoại"]
    C -->|"Claude thấy yêu cầu khớp description"| D
    D --> E["Claude làm theo chỉ dẫn,<br/>đọc thêm file phụ khi cần"]
```

Claude Code cũng có sẵn một số skill đi kèm (bundled skill), ví dụ `/code-review` và `/doctor`. Chúng được viết theo đúng cơ chế mà các bạn sắp học. Định dạng skill của Claude Code theo chuẩn mở [Agent Skills](https://agentskills.io) đã giới thiệu ở [Bài 5](05-kien-truc-code-va-rules.md), nên một skill chỉ dùng các trường của chuẩn này sẽ chạy được trên nhiều công cụ.

Khi nào nên viết skill:

- Các bạn cứ phải dán lại cùng một đoạn chỉ dẫn, một checklist, một quy trình nhiều bước.
- Một mục trong `CLAUDE.md` đã phình thành cả một quy trình, trong khi `CLAUDE.md` nên chỉ chứa các sự thật ngắn về project.
- Quy trình sửa lỗi cần các bước cố định: tìm root cause trước, đọc lại tài liệu của thư viện liên quan (qua Context7 đã cài ở [Bài 4](04-mcp-noi-agent-voi-cong-cu.md)), rồi mới sửa.

Không nên viết skill cho việc quá ngắn hoặc chỉ làm một lần. Gõ thẳng prompt còn nhanh hơn.

---

## Tạo một skill

### Vị trí đặt skill

Nơi các bạn lưu skill quyết định phiên nào nạp nó:

| Loại | Đường dẫn | Có hiệu lực ở đâu |
|---|---|---|
| Cá nhân | `~/.claude/skills/<tên-skill>/SKILL.md` | Mọi project trên máy của các bạn |
| Project | `.claude/skills/<tên-skill>/SKILL.md` | Project đó. Commit lên Git thì cả nhóm cùng dùng |
| Plugin | `<plugin>/skills/<tên-skill>/SKILL.md` | Nơi plugin được bật, gọi bằng `/tên-plugin:tên-skill` |

Trong một project, cấu trúc trông như sau:

```text
.claude/
├── settings.json
└── skills/
    ├── fe-implement/
    │   ├── SKILL.md            → /fe-implement
    │   └── form-patterns.md    (file phụ, chỉ đọc khi cần)
    └── fix-bug/
        └── SKILL.md            → /fix-bug
```

Tên skill gồm nhiều từ thì nối bằng dấu gạch ngang. Nếu một skill cá nhân và một skill project trùng tên, lệnh `/tên` chạy skill cá nhân.

### Cấu trúc của SKILL.md

File `SKILL.md` có hai phần: **frontmatter** viết bằng YAML đặt giữa hai dòng `---` ở đầu file, và phần nội dung Markdown là chỉ dẫn cho Claude.

````markdown
---
description: Summarizes uncommitted changes and flags anything risky. Use when the user asks what changed or wants a commit message.
---

## Current changes

!`git diff HEAD`

## Instructions

Summarize the changes above in two or three bullet points, then list any risks
such as missing error handling or hardcoded values.
````

Đây là ví dụ rút gọn từ [tài liệu chính thức](https://code.claude.com/docs/en/skills). Dòng `` !`git diff HEAD` `` là cú pháp chèn context động: Claude Code chạy lệnh đó **trước**, thay dòng ấy bằng output, rồi mới gửi nội dung skill cho Claude. Claude nhận được diff thật thay vì phải tự đi chạy lệnh.

Mọi trường trong frontmatter đều là tuỳ chọn. Các trường các bạn sẽ dùng nhiều nhất:

| Trường | Ý nghĩa |
|---|---|
| `description` | Skill làm gì và khi nào nên dùng. Claude dựa vào đây để quyết định có tự gọi skill hay không. Đặt trường hợp dùng chính lên đầu, vì phần mô tả bị cắt ở 1.536 ký tự. Bỏ trống thì Claude Code lấy dòng đầu tiên của nội dung. |
| `name` | Tên lệnh hiện trong danh sách `/`. Bỏ trống thì dùng tên thư mục. |
| `argument-hint` | Gợi ý cú pháp tham số, hiện ra khi gõ lệnh. Ví dụ `[issue-number]`. |
| `arguments` | Đặt tên cho các tham số theo vị trí (xem phần sau). |
| `disable-model-invocation` | Đặt `true` thì Claude không tự gọi skill; chỉ các bạn gọi được bằng `/tên`. |
| `user-invocable` | Đặt `false` thì chỉ Claude gọi được; skill bị ẩn khỏi danh sách `/`. Dùng cho kiến thức nền. |
| `allowed-tools` | Các tool Claude được dùng **mà không phải hỏi xin phép** trong lượt gọi skill. |
| `model` | Model cho lượt chạy khi **các bạn** gọi skill bằng `/tên`. Nhận các giá trị của lệnh `/model` (alias như `sonnet`, `opus`, `haiku`, hoặc model ID đầy đủ) hoặc `inherit`. |
| `context` | Đặt `fork` thì skill chạy trong một subagent riêng (xem phần subagent). |

> **Lưu ý:** Claude Code bỏ qua trường nó không nhận ra mà không báo lỗi. Gõ sai `disable-model-invocation` thành `disable_model_invocation` thì skill vẫn nạp bình thường và Claude vẫn tự gọi được. Nếu YAML của frontmatter sai cú pháp, skill vẫn chạy bằng `/tên` nhưng mất hết metadata, nên Claude không tự gọi được nữa. Chạy `claude plugin validate .claude/skills` để tìm các file có frontmatter hỏng.

Hai điều dễ hiểu sai về `allowed-tools`:

- Nó **cấp thêm quyền**, không thu hẹp bộ tool. Mọi tool khác vẫn gọi được và vẫn theo permission của phiên. Muốn bỏ hẳn một tool trong lúc skill chạy thì dùng trường `disallowed-tools`.
- Quyền này chỉ có hiệu lực trong lượt gọi skill, và hết khi các bạn gửi tin nhắn kế tiếp. Muốn cho phép cả phiên thì thêm allow rule trong phần permission đã học ở Bài 7.

Một skill commit trong repo có thể tự cấp cho mình quyền rất rộng qua `allowed-tools`. Khi clone một repo lạ, các bạn hãy đọc các file trong `.claude/skills/` trước khi chạy Claude Code ở đó.

### Ai được gọi skill

| Frontmatter | Các bạn gọi được | Claude tự gọi được | Phần mô tả có nằm trong context |
|---|---|---|---|
| (mặc định) | Có | Có | Có |
| `disable-model-invocation: true` | Có | Không | Không |
| `user-invocable: false` | Không | Có | Có |

Quy tắc chọn: skill là **kiến thức** (quy ước API, style guide) thì để Claude tự gọi. Skill là **hành động có tác dụng phụ** (commit, deploy, gửi tin nhắn) thì đặt `disable-model-invocation: true`, vì các bạn không muốn Claude tự quyết định deploy chỉ vì code trông có vẻ đã xong.

Để chạy skill trực tiếp, đặt tên skill ở **đầu tin nhắn** (`/fe-implement ...`). Nếu `/tên` nằm giữa câu, Claude Code không chạy ngay; Claude đọc cả câu rồi tự quyết định có chạy skill hay không.

### Skill sống trong hội thoại thế nào

Khi skill được gọi, nội dung `SKILL.md` đi vào hội thoại như một tin nhắn và nằm lại đó ở các lượt sau. Claude Code không đọc lại file ở mỗi lượt. Từ đây có ba hệ quả:

- Viết skill càng dài thì mỗi lượt sau càng tốn token. Tài liệu khuyên giữ `SKILL.md` dưới 500 dòng và đẩy phần chi tiết sang file phụ.
- Chỉ dẫn nào cần áp dụng suốt task thì viết thành quy tắc thường trực ("chạy build sau mỗi lần sửa"), không viết như một bước làm một lần ("chạy build").
- Sau khi hội thoại bị compact, Claude Code gắn lại lần gọi gần nhất của mỗi skill nhưng chỉ giữ 5.000 token đầu. Chỉ dẫn quan trọng nhất nên nằm ở đầu file.

### Sửa skill trong lúc đang làm việc

Claude Code theo dõi các thư mục skill. Thêm, sửa hay xoá một skill thì thay đổi được nhận ngay trong phiên đang chạy. Nếu skill mới chưa hiện khi gõ `/`, các bạn chạy `/reload-skills`.

---

## Truyền tham số cho skill

Trong nội dung skill, các bạn đặt biến `$ARGUMENTS`. Khi gọi skill, toàn bộ chuỗi gõ phía sau tên lệnh được thế vào chỗ đó.

```markdown
---
name: fix-issue
description: Fix a GitHub issue
disable-model-invocation: true
---

Fix GitHub issue $ARGUMENTS following our coding standards.
```

Chạy `/fix-issue 123` thì Claude nhận được `Fix GitHub issue 123 following our coding standards.`

Các dạng biến:

| Biến | Nhận giá trị gì |
|---|---|
| `$ARGUMENTS` | Toàn bộ chuỗi tham số, đúng như các bạn gõ |
| `$ARGUMENTS[N]` | Tham số thứ N, **đánh số từ 0** |
| `$N` | Cách viết tắt của `$ARGUMENTS[N]`: `$0` là tham số đầu tiên, `$1` là tham số thứ hai |
| `$tên` | Tham số có tên, khai báo ở trường `arguments` của frontmatter |

Ví dụ với tham số theo vị trí:

```markdown
---
name: migrate-component
description: Migrate a component from one language to another
---

Migrate the $0 component from $1 to $2.
Preserve all existing behavior and tests.
```

Chạy `/migrate-component SearchBar JavaScript TypeScript` thì `$0` là `SearchBar`, `$1` là `JavaScript`, `$2` là `TypeScript`. Tham số có dấu cách phải đặt trong dấu nháy: `/my-skill "hello world" second` cho `$0` là `hello world`.

Nếu thích tên rõ nghĩa hơn số, các bạn khai báo `arguments: [issue, branch]` trong frontmatter rồi dùng `$issue` và `$branch` trong nội dung.

> **Lưu ý:** Chỉ số bắt đầu từ 0, khác với shell script (nơi `$1` là tham số đầu tiên và `$0` là tên script). Viết `$1` với ý "tham số đầu tiên" là lỗi rất dễ mắc: skill vẫn chạy, chỉ là nhận nhầm giá trị.

Hai chi tiết nữa:

- Nếu các bạn gõ tham số mà nội dung skill không có biến nào nhận, Claude Code tự nối thêm dòng `ARGUMENTS: <nội dung đã gõ>` vào cuối, nên Claude vẫn thấy.
- Claude cũng truyền được tham số khi nó tự gọi skill.

---

## Demo skill fe-implement cho frontend

Mỗi lần muốn agent làm một tính năng frontend, các bạn đều phải nhắc nó: xem cấu trúc project, làm theo file rule, làm xong thì build để kiểm tra, rồi mới tới yêu cầu cụ thể. Demo này gom các bước đó thành một skill.

**Bước 1.** Tạo thư mục skill trong project:

```bash
mkdir -p .claude/skills/fe-implement
```

**Bước 2.** Tạo file `.claude/skills/fe-implement/SKILL.md`:

```markdown
---
name: fe-implement
description: Implement a feature in the frontend project following the project rules. Use when the user asks to build or change a page or component in the `frontend` folder.
argument-hint: "[feature description]"
allowed-tools: Bash(pnpm run build) Bash(pnpm run lint)
---

Check the structure of the `frontend` project to understand the codebase.
Follow the rules in `.claude/rules/frontend.md` when writing code.
For forms and inputs, read [form-patterns.md](form-patterns.md) first.
After the change, run `pnpm run build` and `pnpm run lint` inside `frontend/`. Fix any errors before reporting.

Implement this request: $ARGUMENTS
```

Vài điểm đáng chú ý khi viết:

- Thư mục gốc chứa cả frontend lẫn (sắp tới) backend, nên phải ghi rõ tên thư mục `frontend` để agent không phải đi dò.
- Đừng bỏ dòng yêu cầu build. Thiếu nó, agent báo xong trong khi trang còn lỗi import, và các bạn phải dán lỗi vào cho nó sửa. Có nó, agent tự build, tự thấy lỗi và tự sửa. Câu này được viết thành quy tắc thường trực ("after every change"), vì skill nằm lại trong hội thoại ở các lượt sau.
- `allowed-tools` cho phép chạy build và lint mà không hỏi lại ở lượt gọi skill. Ví dụ dùng pnpm; các bạn đổi theo package manager của project.
- `$ARGUMENTS` nằm ở cuối. Phần kế tiếp sẽ bàn về chuyện này.

**Bước 3.** Tạo file phụ `.claude/skills/fe-implement/form-patterns.md`, mô tả ngắn cách project dựng form: dùng component input nào, validate ở đâu, hiển thị lỗi thế nào. File này không vào context khi skill được gọi; Claude chỉ mở nó khi task có liên quan tới form. Lý do cần file này nằm ở phần [Quan sát agent để tối ưu context](#quan-sát-agent-để-tối-ưu-context).

**Bước 4.** Trong Claude Code, gõ `/fe` và kiểm tra `fe-implement` có hiện trong danh sách gợi ý không. Chưa hiện thì chạy `/reload-skills`; vẫn chưa hiện thì file đang đặt sai chỗ hoặc sai tên (phải đúng là `SKILL.md`).

**Bước 5.** Chạy skill kèm yêu cầu:

```text
/fe-implement On the existing profile page, add a filter for liked posts. Show an empty state when no post matches.
```

Mở hồ sơ từ Bài 7, đánh dấu thích một bài rồi bật bộ lọc. Bài vừa thích phải còn trên trang, bài chưa thích phải ẩn. Tắt bộ lọc để kiểm tra cả hai bài hiện lại. Xem log để xác nhận skill đã đọc rule của frontend và chạy build.

**Bước 6.** Thử để Claude tự gọi. Mở hội thoại mới bằng `/clear` rồi gõ một câu bình thường:

```text
Add an edit profile page to the frontend.
```

Vì câu này khớp với `description`, Claude tự nạp skill `fe-implement`. Nếu nó không nạp, các bạn sửa `description` cho có những từ người dùng hay nói. Nếu nó nạp cả những lúc các bạn không muốn, thêm `disable-model-invocation: true`.

**Bước 7.** Làm tiếp trong cùng hội thoại. Khi trang báo lỗi, các bạn chỉ cần dán lỗi vào và để agent sửa, không cần gọi lại `/fe-implement`. Chỉ dẫn của skill đã nằm trong hội thoại rồi. Khi Claude gọi lại một skill mà nội dung sau khi thế tham số giống hệt bản đang có trong hội thoại, Claude Code chỉ ghi chú rằng skill đã được nạp; nếu tham số khác đi thì nội dung skill được chèn thêm một lần nữa.

Có một trường hợp nên gọi lại: hội thoại đã bị compact và agent bắt đầu bỏ qua chỉ dẫn. Gọi lại skill sẽ nạp lại toàn bộ nội dung.

---

## Prompt caching và vị trí của tham số

Có một lời khuyên phổ biến khi viết prompt dùng lại nhiều lần: phần cố định đặt trước, phần thay đổi (như `$ARGUMENTS`) đặt cuối. Lời khuyên này đúng, nhưng các bạn cần hiểu cơ chế để biết nó có lợi ở đâu và không có lợi ở đâu.

### Cache hoạt động theo prefix

[Bài 2](02-coding-agent-va-cach-giao-viec.md) đã giới thiệu prompt caching. Nhắc lại ý chính: model không nhớ gì giữa các request, nên mỗi lần gọi, agent gửi lại **toàn bộ** context. Để khỏi xử lý lại từ đầu, API lưu tạm phần đã xử lý và so khớp **phần đầu** (prefix) của request mới với những gì vừa xử lý. Phép so khớp là chính xác tuyệt đối: thay đổi ở bất kỳ đâu trong prefix thì mọi thứ phía sau phải tính lại.

Claude Code xếp request theo thứ tự từ ít thay đổi đến hay thay đổi:

| Lớp | Nội dung | Thay đổi khi nào |
|---|---|---|
| System prompt | Chỉ dẫn lõi, định nghĩa tool | Bộ tool được nạp thay đổi |
| Context của project | `CLAUDE.md`, auto memory, rule | Bắt đầu phiên, sau `/clear` hoặc `/compact` |
| Hội thoại | Tin nhắn của các bạn, câu trả lời, kết quả tool | Mỗi lượt |

```mermaid
flowchart LR
    subgraph T1["Lượt 1"]
        direction LR
        A1["System + tool"] --> A2["CLAUDE.md"] --> A3["Tin nhắn 1"]
    end
    subgraph T2["Lượt 2"]
        direction LR
        B1["System + tool"] --> B2["CLAUDE.md"] --> B3["Tin nhắn 1"] --> B4["Tin nhắn 2"]
    end
    T1 --> N1["Ghi cache toàn bộ"]
    T2 --> N2["Đọc cache phần giống lượt 1,<br/>chỉ xử lý mới Tin nhắn 2"]
```

Nội dung mới luôn được nối vào cuối, nên ở một lượt bình thường, gần như toàn bộ request là prefix đã có trong cache.

### Cache rẻ hơn bao nhiêu

Theo trang [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) của Claude API, giá tính theo hệ số so với giá input thường:

| Loại token | Hệ số so với input thường |
|---|---|
| Ghi cache (cache write), sống 5 phút | 1,25 lần |
| Ghi cache, sống 1 giờ | 2 lần |
| Đọc cache (cache read) | 0,05 lần với Opus 5.5 và Sonnet 5.5, 0,025 lần với Fable 5.2, 0,1 lần với Haiku 5.5 |

Giá cho một triệu token của hai model các bạn hay dùng nhất trong Claude Code:

| Model | Input thường | Ghi cache 5 phút | Ghi cache 1 giờ | Đọc cache |
|---|---|---|---|---|
| Claude Opus 5.5 | 4 USD | 5 USD | 8 USD | 0,20 USD |
| Claude Sonnet 5.5 | 2 USD | 2,50 USD | 4 USD | 0,10 USD |

Ba chi tiết cần nhớ:

- Ghi cache **đắt hơn** input thường. Cache chỉ có lời khi phần đó được đọc lại.
- Cache hết hạn sau một khoảng không hoạt động, và mỗi lần được đọc thì được gia hạn. Trên API, mặc định là 5 phút. Trong Claude Code, hội thoại chính của người dùng gói subscription (khi còn trong hạn mức của gói) được dùng cache 1 giờ; subagent và các trường hợp trả tiền theo token dùng 5 phút. Bỏ máy quá lâu rồi quay lại thì lượt đầu tiên phải ghi cache lại từ đầu, nên chậm và tốn hơn.
- Prompt phải đủ dài mới cache được: tối thiểu 512 token với Claude Opus 5.5, Sonnet 5.5, Haiku 5.5 và Fable 5.2. Ngắn hơn thì request vẫn chạy bình thường, chỉ là không có gì được cache.

Giá thay đổi theo thời gian, các bạn xem bảng hiện hành ở [trang giá của Claude API](https://platform.claude.com/docs/en/about-claude/pricing).

### Đặt tham số ở cuối có lợi thật ở đâu

**Khi các bạn tự gọi API.** Giả sử các bạn viết một ứng dụng gọi Claude Sonnet 5.5, mỗi request gồm 3.000 token chỉ dẫn cố định và một câu hỏi ngắn thay đổi theo từng lần, gọi 100 lần liên tiếp trong thời gian cache còn sống, và đặt cache breakpoint ở cuối phần cố định. Chỉ tính riêng 3.000 token cố định:

| Cách xếp prompt | Phép tính | Chi phí |
|---|---|---|
| Phần cố định ở đầu, câu hỏi ở cuối | 1 lần ghi: 3.000 × 2,50 / 1.000.000 = 0,0075 USD. 99 lần đọc: 99 × 3.000 × 0,10 / 1.000.000 = 0,0297 USD | Khoảng 0,037 USD |
| Mốc so sánh khi tắt cache | 100 lần tính giá input thường: 100 × 3.000 × 2 / 1.000.000 | 0,60 USD |

Trong ví dụ này, riêng phần cố định tốn ít hơn khoảng 16 lần so với tắt cache. Nếu vẫn yêu cầu ghi cache 5 phút nhưng đưa câu hỏi khác nhau lên đầu mỗi lần, cả 100 lượt có thể phải ghi lại. Khi ấy chi phí cho 3.000 token mỗi lượt là 100 × 3.000 × 2,50 / 1.000.000 = 0,75 USD.

**Trong một skill của Claude Code.** Ở đây mức lợi gần như bằng không, và các bạn nên biết rõ vì sao:

- Nội dung skill được chèn vào hội thoại như một tin nhắn **ở cuối**, đúng lúc skill được gọi. Mọi thứ đứng trước nó (system prompt, tool, `CLAUDE.md`, lịch sử hội thoại) đã nằm trong cache và không đổi, dù các bạn viết skill thế nào.
- Bản thân tin nhắn skill là nội dung mới ở lượt đó, nên được xử lý mới dù `$ARGUMENTS` nằm đầu hay cuối. Từ lượt kế tiếp, cả tin nhắn ấy trở thành một phần của prefix và được đọc từ cache.
- Hai lần gọi cùng một skill ở hai phiên khác nhau không dùng chung được phần cố định của skill, vì lịch sử hội thoại đứng trước nó đã khác nhau.

Vậy các bạn vẫn nên đặt `$ARGUMENTS` ở cuối skill, vì hai lý do khác: skill đọc mạch lạc hơn (bối cảnh và quy tắc trước, yêu cầu cụ thể sau), và các bạn giữ được một thói quen đúng cho những lúc viết prompt gọi API. Model không hiểu sai yêu cầu vì nó nằm cuối.

### Thứ thật sự làm mất cache trong Claude Code

Theo trang [How Claude Code uses prompt caching](https://code.claude.com/docs/en/prompt-caching), những việc sau khiến lượt kế tiếp phải tính lại phần lớn hoặc toàn bộ request:

- **Đổi model giữa phiên** bằng `/model`. Mỗi model có cache riêng.
- **Skill có trường `model` khác model của phiên.** Lượt chạy skill đó là một lần đổi model, toàn bộ lịch sử hội thoại bị đọc lại không qua cache. Đây là lý do không nên khai báo `model` cho skill trừ khi thật sự cần.
- **Chạy `/compact`.** Hội thoại được thay bằng bản tóm tắt, nên prefix đổi.
- **Bật hoặc tắt một plugin có kèm MCP server**, khi việc đó làm đổi bộ tool được nạp. Claude Code cảnh báo trước khi áp dụng. Skill, subagent và hook của plugin thì không làm mất cache.

Ngược lại, sửa file trong repo, gọi skill, đổi permission mode và gọi subagent đều giữ nguyên cache, vì chúng chỉ nối thêm vào cuối hội thoại.

Để kiểm tra, các bạn chạy `/usage`: trong khối Session có dòng `Prompt cache (main)` cho biết tỷ lệ trúng cache của phiên và nguyên nhân có khả năng nhất của lần trượt gần nhất.

Nếu dùng gói subscription, các bạn không trả tiền theo token nhưng vẫn có hạn mức sử dụng, và các lượt trượt cache vừa chậm hơn vừa ăn hạn mức nhiều hơn. Lời khuyên thực dụng: chọn model và effort ngay từ đầu phiên, và để dành `/compact` cho lúc chuyển giữa hai task.

---

## Quan sát agent để tối ưu context

Mình có thói quen nhìn xem agent đang đọc gì, chạy gì, rồi tìm cách giảm lượng context nó tiêu thụ. Dưới đây là các kinh nghiệm rút ra từ thói quen đó.

### Đọc log làm việc để biết agent thiếu thông tin gì

Khi làm trang sửa hồ sơ, thử xem agent tìm ví dụ cho ô nhập bio ở đâu. Mini Social đã có form đăng bài với giới hạn 280 ký tự. Agent có thể đọc form đó để học cách hiển thị số ký tự và lỗi, nhưng giới hạn cho bio vẫn phải lấy từ yêu cầu của tính năng mới.

Bài học: agent phải đi dò nghĩa là project thiếu một chỗ mô tả điều đó. Các bạn viết sẵn nó ra (trong rule, hoặc trong một file phụ của skill như `form-patterns.md` ở demo trên), lần sau agent biết ngay, chạy nhanh hơn và đúng hơn.

Nhấn `Ctrl+O` để mở chế độ xem chi tiết, nơi hiện từng lượt dùng tool và output mà agent nhận được; nhấn lại để đóng.

### Hạn chế output của lệnh đổ vào context

Output của lệnh build, lint, test có thể rất dài, và toàn bộ sẽ nằm trong context. Các model hiện nay thường tự biết giới hạn (ví dụ tự thêm `| head -30` hoặc `| tail -20` vào lệnh), nhưng không phải lúc nào cũng vậy. Nếu thấy agent in cả nghìn dòng log, các bạn thêm rule:

```markdown
- Với file dài hơn vài trăm dòng, dùng lệnh tìm kiếm (grep) để định vị đoạn cần xem rồi chỉ đọc đoạn đó, không đọc lại cả file.
- Khi chạy build, lint, test: chỉ in phần lỗi hoặc vài chục dòng cuối, không in toàn bộ log ra terminal.
```

Với những việc sinh output lớn mà các bạn chỉ cần kết luận, cách gọn hơn là giao cho subagent (phần sau): toàn bộ log nằm trong context của subagent, chỉ bản tóm tắt quay về.

### Để agent dùng lệnh thay vì đọc lại cả file

Khi cần kiểm tra các sơ đồ mermaid bị lỗi trong một file tài liệu dài, agent không cần mở cả file ra đọc lại; nó dùng lệnh tìm kiếm để biết những dòng nào chứa mermaid. Dùng lệnh nhanh hơn và tốn ít context hơn nhiều so với đọc ngược cả file. Nếu agent của các bạn chưa tự làm vậy, dòng rule đầu tiên ở trên là đủ.

### Giảm kích thước ảnh chụp màn hình

Ảnh là input tốn token. Khi cần gửi ảnh cho agent (ví dụ chụp chỗ giao diện sai màu để nhờ sửa CSS):

- Thu nhỏ cửa sổ trình duyệt rồi mới chụp, và chỉ chụp vùng cần thiết.
- Hạn chế chụp toàn màn hình. Màn hình 4K cho ra ảnh rất lớn.
- Ảnh chỉ cần đủ nhìn rõ. Kỹ hơn nữa thì scale ảnh xuống trước khi gửi.
- Kéo thả ảnh vào Claude Code, hoặc lưu ảnh ra file trong thư mục project rồi dùng `@` để trỏ tới.

Nhiều ảnh tích tụ trong một hội thoại dài cũng là một trong các nguyên nhân làm mất cache mà tài liệu liệt kê. Xong việc với ảnh thì nên mở hội thoại mới.

---

## Vì sao cần subagent

Hãy hình dung một task lớn. Project mạng xã hội đã xong frontend, giờ cần backend. Muốn viết backend thì phải có cấu trúc database khớp với frontend hiện tại và file kế hoạch, và phải theo một số best practice. Nếu phần xác thực không tự code mà dùng dịch vụ ngoài như Clerk, SuperTokens hay Keycloak thì agent lại phải đi nghiên cứu thêm.

Nếu làm tất cả trên **main agent** (agent các bạn đang trò chuyện), context chính sẽ phải gánh hết:

- Agent đọc website, đọc tài liệu, đọc code, mỗi lần hàng chục đến hàng trăm dòng, tất cả đổ vào context.
- Cuối cùng nó tổng hợp ra một file kết quả. Thứ các bạn thật sự muốn main agent giữ chỉ là file này, không phải toàn bộ quá trình nghiên cứu.
- Phần nghiên cứu còn lại trong context trở thành nhiễu. Có thể agent đã đọc phải những trang có nội dung sai. Khi làm tiếp, context đầy dần và độ chính xác giảm.

Vì vậy những việc như research nên được giao cho một **subagent**: agent con làm toàn bộ phần nghiên cứu trong context riêng, rồi chỉ bàn giao lại bản kết luận.

![Bàn chính gọn gàng chỉ nhận một mẩu tóm tắt qua ô cửa, phòng bên cạnh ngập sách, trang web và bản in code](hinh/08-subagent.webp)

```mermaid
flowchart LR
    subgraph M["Main agent (context chính)"]
        M1["Nhận yêu cầu"] --> M2["Viết lời giao việc"]
        M4["Nhận bản tóm tắt"] --> M5["Làm tiếp các bước sau"]
    end
    subgraph S["Subagent (context riêng)"]
        S1["Đọc website"] --> S2["Đọc tài liệu"] --> S3["Phân tích source code"] --> S4["Tổng hợp kết luận"]
    end
    M2 --> S1
    S4 --> M4
```

---

## Demo lập kế hoạch backend trong context chính

Để thấy vấn đề, các bạn cho main agent tự làm một task lập kế hoạch có kèm research. File thiết kế sinh ra ở đây cũng là đầu vào cho demo cuối bài.

**Bước 1.** Gõ `/clear` để bắt đầu context sạch, rồi gõ `/context` và ghi lại mức đang dùng.

**Bước 2.** Nhập prompt:

```text
Based on docs/social-plan.md and the current frontend implementation,
design the system and the backend (NestJS + MySQL).
Put your plan into docs/backend-design.md. The plan should have:
- Intro
- Overview diagram (use mermaid)
- Database: SQL + ER diagram, tables
- API list
Research event-driven architecture to use for cases like:
user likes a post, user comments on a post.
Do not write any code in the plan. ultrathink
```

Vài điều về prompt này:

- Nó chỉ yêu cầu lập kế hoạch, và dặn rõ không đưa code vào plan.
- Dòng yêu cầu research event-driven architecture được thêm có chủ ý, để các bạn thấy context phình ra thế nào khi agent phải đi đọc.
- Từ khoá `ultrathink` yêu cầu model suy luận sâu hơn cho riêng lượt này. Muốn chỉnh mức suy luận cho cả phiên thì dùng lệnh `/effort`.
- Một prompt dài và có khả năng dùng lại như thế này là ứng viên tốt để gom thành skill.

**Bước 3.** Quan sát. Agent đọc lại plan, đọc code frontend, có thể tìm thêm trên web, rồi viết ra một file thiết kế dài gồm kiến trúc tổng thể, các bảng, ER diagram, các flow. Chạy `/context` lần nữa và so với con số ở bước 1: toàn bộ những gì agent đọc và viết đều đang nằm trong context chính.

**Bước 4.** Review tài liệu. Các bạn phải tự đọc bản thiết kế, vì đây là chỗ AI hay mắc lỗi mà trông vẫn rất thuyết phục. Hai chỗ nên soi:

*Sơ đồ mermaid.* Mở file ở chế độ preview. Sơ đồ nào không render được thì yêu cầu agent kiểm tra lại.

*Command và event.* Với flow "like bài viết", agent hay cho API đẩy sang message broker một message đặt tên theo kiểu sự việc đã xảy ra (`post.liked`), trong khi lúc đó việc like chưa được xử lý. Cách đúng là phân biệt hai thứ:

```mermaid
sequenceDiagram
    participant API as API
    participant B as Message broker
    participant W as Consumer
    API->>B: Gửi command "like" (yêu cầu thực hiện)
    B->>W: Consumer nhận command
    W->>W: Xử lý xong việc like
    W->>B: Publish event "liked" (việc đã xảy ra)
```

Event chỉ được phát sau khi hành động đã diễn ra xong. Thứ gửi đi trước đó là command.

Một chỗ khác đáng để ý là khoá chính. Agent hay chọn UUID v4 cho mọi bảng. UUID v4 hoàn toàn ngẫu nhiên nên làm index của khoá chính bị phân mảnh khi bảng lớn; ID tự tăng hoặc UUID v7 (có phần đầu tăng theo thời gian) chèn vào index thuận hơn. Nếu các bạn có quan điểm về chuyện này, hãy ghi nó vào rule để khỏi phải sửa ở mỗi bản thiết kế.

**Bước 5.** Đơn giản hoá. Kiến trúc event-driven với broker ngoài (ví dụ Redis Streams) sẽ tốn nhiều công implement. Với một project học tập, các bạn yêu cầu agent bỏ phần đó:

```text
Simplify the design: drop the external message broker.
Use the built-in NestJS event emitter for like and comment notifications.
Keep Redis only as an optional cache. Update docs/backend-design.md.
```

Bản thiết kế sửa lại gọn hơn nhiều. Các bạn commit file `docs/backend-design.md` lại.

Toàn bộ quá trình trên diễn ra trong context chính. Phần research ở bước 2 chính là loại việc nên giao cho subagent. Các bạn có thể thử lại bằng một câu:

```text
Use a subagent to research event-driven patterns for like and comment
notifications in NestJS, and report back a one-page recommendation.
```

Rồi so sánh `/context` giữa hai cách.

---

## Đặc điểm của subagent

| Đặc điểm | Giải thích |
|---|---|
| Nhiệm vụ chuyên trách | Mỗi subagent tập trung vào một loại việc: review code, research, chạy test, vẽ diagram theo một chuẩn trình bày. |
| Context window riêng | Subagent bắt đầu với context mới, tách khỏi main agent. Nó không thấy lịch sử hội thoại của các bạn, không thấy các skill đã gọi hay các file main agent đã đọc. |
| System prompt riêng | Phần nội dung của file subagent là system prompt của nó, thay cho system prompt mặc định của Claude Code. |
| Tool và quyền riêng | Các bạn giới hạn được subagent chỉ dùng một số tool, ví dụ chỉ đọc và tìm kiếm. |
| Model riêng | Subagent có thể chạy model khác main agent, ví dụ một model rẻ hơn cho việc tìm kiếm. |

Lúc khởi động, một subagent nhận được: system prompt của nó, **lời giao việc do main agent viết**, các file `CLAUDE.md` của project, và một ảnh chụp trạng thái Git. Hết. Thứ duy nhất nối nó với hội thoại của các bạn là lời giao việc. Giao việc mơ hồ thì kết quả mơ hồ, giống hệt khi giao việc cho người.

**Cái giá phải trả:** tổng lượng token tăng lên. Subagent gửi request của riêng nó, và các request đó tính vào cùng hạn mức với hội thoại chính. Cái được là phần việc ấy không nằm trong context của main agent.

Một cách hình dung: main agent là trưởng nhóm, subagent là chuyên viên được giao một việc trọn gói. Chuyên viên tự đọc tài liệu, tự thử, rồi nộp một bản báo cáo. Trưởng nhóm chỉ đọc bản báo cáo, không đọc hàng trăm trang chuyên viên đã lật qua.

### Các subagent có sẵn

Claude Code có sẵn một số subagent và tự dùng khi thấy phù hợp:

| Subagent | Tool | Dùng khi |
|---|---|---|
| `Explore` | Chỉ đọc (không có Write và Edit) | Tìm file, tìm code, tìm hiểu codebase mà không sửa gì |
| `Plan` | Chỉ đọc | Thu thập thông tin trong plan mode trước khi trình bày kế hoạch |
| `general-purpose` | Đầy đủ | Việc nhiều bước, vừa tìm hiểu vừa sửa |
| `claude` | Đầy đủ | Việc không khớp với subagent chuyên biệt nào |
| `statusline-setup`, `claude-code-guide`, `web-fetch` | Tuỳ loại | Các việc phụ trợ: cấu hình status line, trả lời câu hỏi về Claude Code, đọc trang web |

`Explore` và `Plan` khởi động không kèm `CLAUDE.md` và trạng thái Git để chạy nhanh và rẻ. Đây là lý do các bạn hay thấy Claude Code tự "Explore" codebase ở đầu một task: nó đang giữ kết quả tìm kiếm ở ngoài context chính.

### Khi nào giao cho subagent

| Câu hỏi | Nếu "có" |
|---|---|
| Việc này có phải đọc rất nhiều (web, tài liệu, log, nhiều file) để rồi chỉ cần giữ lại một bản kết luận ngắn không? | Hợp với subagent. |
| Việc này có tách bạch được, giao trọn gói mà không cần hỏi qua hỏi lại không? | Hợp với subagent. |
| Bước kế tiếp có cần chính những chi tiết đã đọc (ví dụ đọc code xong sửa ngay code đó) không? | Nên để main agent tự làm. |
| Các bạn chỉ muốn hỏi nhanh về thứ đã có trong hội thoại? | Dùng `/btw`, không cần subagent. |

---

## Demo tạo và chạy subagent code-reviewer

### File subagent

Một subagent là một file Markdown có frontmatter YAML, đặt ở một trong hai nơi:

| Vị trí | Phạm vi |
|---|---|
| `.claude/agents/` | Project hiện tại. Commit lên Git để cả nhóm dùng |
| `~/.claude/agents/` | Mọi project của các bạn |

Khi hai nơi có subagent trùng tên, bản trong project được ưu tiên. Ví dụ tối thiểu trong [tài liệu chính thức](https://code.claude.com/docs/en/sub-agents):

```markdown
---
name: code-reviewer
description: Reviews code for quality and best practices
tools: Read, Glob, Grep
model: sonnet
---

You are a code reviewer. When invoked, analyze the code and provide
specific, actionable feedback on quality, security, and best practices.
```

Frontmatter là cấu hình; phần thân là system prompt. Các trường chính:

| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `name` | Có | Định danh của subagent. Tên file không cần trùng với `name`. |
| `description` | Có | Khi nào Claude nên giao việc cho subagent này. |
| `tools` | Không | Danh sách tool, cách nhau bằng dấu phẩy, viết đúng tên Claude Code đặt (`Read`, `Grep`, `Glob`, `Bash`, `Edit`, `Write`…). Bỏ trống thì subagent được dùng mọi tool dành cho subagent. |
| `disallowedTools` | Không | Các tool bị loại khỏi danh sách. |
| `model` | Không | `sonnet`, `opus`, `haiku`, `fable`, một model ID đầy đủ như `claude-opus-5-5`, hoặc `inherit`. Bỏ trống thì subagent chạy cùng model với hội thoại gọi nó. |
| `color` | Không | Màu hiển thị: `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink` hoặc `cyan`. |
| `skills` | Không | Các skill được nạp sẵn toàn bộ nội dung vào context của subagent lúc khởi động. |

Ngoài ra còn `permissionMode`, `maxTurns`, `mcpServers`, `hooks`, `memory`, `effort`, `isolation: worktree` (chạy trong một git worktree tạm) và vài trường khác; các bạn xem bảng đầy đủ trong tài liệu khi cần.

> **Lưu ý:** Trường `model` chỉ nhận ba dạng giá trị: alias (`sonnet`, `opus`, `haiku`, `fable`), model ID đầy đủ, hoặc `inherit`. Một chuỗi tự do kiểu `sonnet 5.5` không thuộc dạng nào. Nên ghi alias: alias tự trỏ sang phiên bản mới theo thời gian, các bạn không phải sửa file khi model đổi đời. Tên trường nhiều từ trong file subagent viết kiểu camelCase (`disallowedTools`, `maxTurns`), khác với skill (dùng gạch ngang, `allowed-tools`). Viết sai kiểu thì trường bị bỏ qua mà không báo gì.

Ở ví dụ trên, subagent chỉ có `Read`, `Glob`, `Grep`, nên nó review được mà không thể sửa code. Nếu các bạn cho nó thêm `Bash` để chạy `git diff`, hãy nhớ rằng qua Bash nó vẫn sửa được file.

### Các bước

**Bước 1.** Nhờ Claude tạo subagent. Đây là cách tài liệu khuyên dùng: mô tả subagent các bạn muốn và nơi lưu.

```text
Create a project subagent named code-reviewer in .claude/agents/.
It reviews frontend code for type safety, security, performance,
accessibility and maintainability, and reports each issue with file path
and line number. Make it read-only (Read, Grep, Glob) and have it use Sonnet.
```

Claude viết file `.claude/agents/code-reviewer.md` với `name`, `description`, `tools`, `model` và system prompt. Các bạn cũng có thể tự tạo file bằng tay theo ví dụ ở trên. Lệnh `/agents` chỉ in lời nhắc về hai cách này.

**Bước 2.** Mở file ra đọc. Kiểm tra `tools` có đúng là chỉ đọc không, `description` có nói rõ khi nào nên gọi không, và system prompt có đúng những gì các bạn muốn review không. Sửa trực tiếp trong file nếu cần.

Claude Code theo dõi hai thư mục agents: file mới thêm hoặc vừa sửa được nhận trong vài giây, lần giao việc kế tiếp là dùng được. Nếu Claude báo không tìm thấy subagent, các bạn thoát Claude Code rồi mở lại.

**Bước 3.** Gọi subagent. Có ba cách, từ gợi ý đến chắc chắn:

| Cách gọi | Làm thế nào |
|---|---|
| Để Claude tự chọn | Không nhắc tên. Claude dựa vào `description` của subagent và yêu cầu của các bạn để quyết định. Thêm cụm "use proactively" vào `description` nếu muốn nó được gọi chủ động hơn. |
| Nhắc tên trong prompt | Viết "Use the code-reviewer subagent to…". Claude thường sẽ giao việc. |
| @-mention | Gõ `@` rồi chọn subagent trong danh sách gợi ý, hoặc gõ tay `@agent-code-reviewer`. Cách này yêu cầu Claude chạy đúng subagent đó cho task. |

Prompt cho demo:

```text
Use the code-reviewer subagent to review the profile pages in the frontend
project, summarize critical issues, and hand off to the main agent
to write the report to docs/code-review-profile.md.
```

Có hai chỗ viết có chủ ý: prompt chỉ cho review **một phần** của frontend chứ không phải cả project, và vế cuối để lại việc cho main agent (ghi báo cáo ra file). Phần hand-off sẽ giải thích lý do.

**Bước 4.** Quan sát. Trong hội thoại, lần giao việc hiện thành một dòng dạng `code-reviewer(Review profile pages)`. Trong phiên tương tác, subagent mặc định chạy **nền**: nó hiện ở bảng subagent phía dưới ô nhập, các bạn vẫn gõ tiếp được, và khi nó xong thì kết quả về hội thoại chính dưới dạng một thông báo. Trong lúc chờ:

- Gõ `/tasks` để xem danh sách việc đang chạy nền. Mỗi dòng subagent ghi cả model nó đang dùng. Chọn một dòng rồi nhấn `Enter` để xem toàn bộ nhật ký làm việc của nó.
- Khi subagent cần một quyền nó chưa có, Claude Code hiện câu hỏi xin phép ở phiên chính và ghi rõ subagent nào đang hỏi.
- Mọi lượt đọc file và chạy tool của subagent tính vào context của nó, không ăn vào context của main agent. Tổng token của tài khoản thì vẫn tăng.

**Bước 5.** Đọc báo cáo. Khi subagent xong, main agent nhận bản tóm tắt và ghi ra `docs/code-review-profile.md`: các vấn đề theo từng hạng mục (type safety, security, performance, accessibility, testing), có chỉ rõ file và dòng. Các bạn cầm file này, yêu cầu main agent tạo task rồi sửa lần lượt.

Muốn subagent làm tiếp chứ không bắt đầu lại, các bạn nói rõ: "Continue that code review and now look at the feed components". Claude sẽ tiếp tục đúng subagent đó, với toàn bộ lịch sử của nó.

### Nhận xét về subagent code review

Subagent review tốn nhiều token vì nó phải nạp và đọc rất nhiều code. Mình thường cho nó review từng phần (một thư mục, hoặc các file vừa sửa) chứ không cả project. Với project lớn, hoặc khi nối nhiều subagent kiểu plan rồi implement rồi review, một lượt chạy có thể kéo dài rất lâu và ăn một phần đáng kể hạn mức. Cho các subagent chỉ đọc và tìm kiếm chạy bằng `haiku` hoặc `sonnet` là cách bớt chi phí đơn giản nhất.

> **Lưu ý:** Trên mạng có nhiều bộ sưu tập subagent và skill viết sẵn. Trước khi chép một file về, hãy đọc hết nó. Frontmatter có thể khai báo những tool hoặc MCP server các bạn không có, và system prompt là thứ quyết định agent sẽ làm gì trên máy các bạn với quyền của các bạn.

---

## Hand-off giữa subagent và main agent

Nhiều người rất thích subagent và dựng cả một workflow gồm toàn subagent chạy nối đuôi nhau, mỗi con một màu. Làm vậy được, nhưng các bạn cần nhớ vấn đề cố hữu của subagent:

- Vì context bị tách ra, **main agent không biết subagent đã làm gì bên trong**. Nó chỉ thấy kết quả cuối cùng mà subagent trả về.
- Main agent thiếu thông tin, nên đôi khi làm lại những bước subagent đã làm rồi. Kết quả là tốn thêm token.

```mermaid
flowchart LR
    S["Subagent làm việc<br/>trong context riêng"] --> H{"Hand-off về main agent"}
    H -->|"Đầy đủ, rõ ràng"| OK["Main agent làm tiếp<br/>đúng việc"]
    H -->|"Sơ sài"| BAD["Main agent thiếu thông tin,<br/>làm lại bước đã làm, tốn thêm token"]
```

Hai nguyên tắc khi thiết kế:

1. **Phần hand-off phải đủ để main agent làm tiếp.** Subagent đã xem những gì, bỏ qua những gì, đã chạy lệnh nào và kết quả ra sao.
2. **Main agent vẫn là một agent, nên nó cần có việc để làm.** Nếu subagent làm hết mọi thứ và chỉ trả về "xong rồi", main agent không có thông tin lẫn nhiệm vụ để đi tiếp.

Cách làm cụ thể nhất là viết yêu cầu hand-off ngay trong system prompt của subagent, để lần nào nó cũng báo cáo theo cùng một khuôn. Thêm đoạn sau vào cuối file `code-reviewer.md`:

```markdown
## Hand-off

When you finish, reply to the main agent with:
1. What you reviewed (folders, number of files) and what you skipped.
2. Critical issues, each with file path, line number, and a one-line reason.
3. Commands you already ran and their results (build, lint, test).
4. Suggested next steps for the main agent, in priority order.
Do not paste full file contents. Keep the report under 300 lines.
```

Mục 1 và mục 3 giúp main agent khỏi làm lại việc đã làm. Mục 4 cho nó việc để làm tiếp. Giới hạn độ dài ở dòng cuối giữ cho bản bàn giao không biến thành một cục context mới: kết quả của subagent quay về context chính, nên nhiều subagent cùng trả báo cáo dài thì context chính vẫn đầy.

Chiều ngược lại cũng cần chú ý. Subagent chỉ biết những gì main agent ghi trong lời giao việc. Quy tắc nào bắt buộc subagent phải theo (ví dụ "bỏ qua thư mục `vendor/`") thì các bạn nói rõ trong prompt, hoặc viết vào system prompt của subagent.

### Ba biến thể đáng biết

- **Skill chạy trong subagent.** Thêm `context: fork` vào frontmatter của một skill thì nội dung skill trở thành lời giao việc cho một subagent mới; trường `agent` chọn loại subagent (`Explore`, `Plan`, `general-purpose` hoặc subagent của các bạn). Tức là các bạn kết hợp hai ý của bài: quy trình đóng gói sẵn và context riêng. Skill kiểu này phải chứa một nhiệm vụ cụ thể và tự đủ thông tin, vì subagent không thấy hội thoại.
- **Fork hội thoại.** Lệnh `/subtask <việc cần làm>` tạo một subagent **thừa hưởng toàn bộ hội thoại hiện tại** thay vì bắt đầu từ context trống. Dùng khi việc phụ cần quá nhiều bối cảnh để có thể giao bằng một lời nhắn.
- **Subagent gọi subagent.** Mặc định một subagent có thể tự giao việc cho subagent khác, tối đa ba tầng dưới hội thoại chính. Muốn một subagent không được làm vậy thì bỏ `Agent` khỏi danh sách `tools` của nó, như subagent chỉ đọc ở demo trên.

---

## Hooks

### Hook là gì và khác rule ở đâu

Rule, skill và `CLAUDE.md` đều là **lời nhắn cho model**: model đọc, và thường làm theo, nhưng không có gì bảo đảm. **Hook** là lệnh shell do các bạn viết, được chính Claude Code chạy tại một thời điểm xác định trong vòng đời của agent. Model có muốn hay không thì hook vẫn chạy.

Từ đó có quy tắc chọn: điều gì **phải** xảy ra mọi lần (format file sau khi sửa, chặn sửa file `.env`, báo cho các bạn khi agent chờ) thì dùng hook. Điều gì cần phán đoán thì viết thành rule hoặc skill.

![Tờ giấy nhắc dán ở mép màn hình bên trái, bên phải băng chuyền tự động đóng dấu mọi tấm thẻ file và chặn tấm có biểu tượng ổ khoá](hinh/08-hook.webp)

```mermaid
flowchart TB
    U["Các bạn gửi prompt"] --> E1["UserPromptSubmit"]
    E1 --> T["Claude quyết định dùng tool"]
    T --> E2["PreToolUse<br/>(có thể chặn)"]
    E2 -->|"exit 0"| R["Tool chạy"]
    E2 -->|"exit 2"| X["Tool bị chặn,<br/>stderr gửi cho Claude"]
    R --> E3["PostToolUse"]
    E3 --> D{"Còn việc?"}
    X --> D
    D -->|"Còn"| T
    D -->|"Hết"| E4["Stop"]
```

### Các sự kiện hay dùng

| Sự kiện | Thời điểm chạy |
|---|---|
| `SessionStart` | Khi phiên bắt đầu hoặc được resume |
| `UserPromptSubmit` | Khi các bạn gửi prompt, trước khi Claude xử lý |
| `PreToolUse` | Trước khi một tool chạy. Có thể chặn |
| `PostToolUse` | Sau khi một tool chạy thành công |
| `PermissionRequest` | Khi một lời gọi tool cần quyết định về quyền |
| `Notification` | Khi Claude Code phát thông báo (đang chờ các bạn trả lời hoặc cấp quyền) |
| `SubagentStart`, `SubagentStop` | Khi subagent được tạo, khi nó kết thúc |
| `Stop` | Mỗi khi Claude trả lời xong một lượt |
| `PreCompact`, `PostCompact` | Trước và sau khi compact context |
| `SessionEnd` | Khi phiên kết thúc |

Còn khoảng hai chục sự kiện khác (`PostToolUseFailure`, `FileChanged`, `ConfigChange`, `InstructionsLoaded`…). Bảng đầy đủ nằm ở [Automate actions with hooks](https://code.claude.com/docs/en/hooks-guide).

### Cấu hình một hook

Hook được khai báo trong file settings, dưới khoá `hooks`:

| File | Phạm vi |
|---|---|
| `~/.claude/settings.json` | Mọi project của các bạn |
| `.claude/settings.json` | Một project, commit được cho cả nhóm |
| `.claude/settings.local.json` | Một project, riêng của các bạn |

Hook cũng có thể nằm trong plugin, trong frontmatter của skill và của subagent.

Ví dụ dưới đây (theo tài liệu) tự chạy Prettier lên mỗi file ngay sau khi agent sửa. Đặt vào `.claude/settings.json` của project:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "f=$(jq -r '.tool_input.file_path') && npx prettier --write --ignore-unknown \"$f\""
          }
        ]
      }
    ]
  }
}
```

Cách đọc cấu hình:

- Tên sự kiện (`PostToolUse`) là khoá. Mỗi sự kiện là một khoá trong cùng một object `hooks`; thêm sự kiện thứ hai thì thêm khoá bên cạnh, đừng ghi đè cả object.
- Bên trong là danh sách các nhóm. Mỗi nhóm có một `matcher` và danh sách lệnh sẽ chạy.
- `matcher` lọc theo một trường tuỳ sự kiện. Với `PreToolUse` và `PostToolUse`, nó lọc theo **tên tool**: `Bash` là mọi lệnh shell, `Edit|Write` là hai tool sửa file, `mcp__.*` là mọi tool MCP. Matcher phân biệt chữ hoa chữ thường. Bỏ trống thì hook chạy cho mọi lần sự kiện xảy ra.
- `"type": "command"` là chạy một lệnh shell. Còn các kiểu `http`, `mcp_tool`, `prompt` và `agent` cho những nhu cầu nâng cao.

Các bạn cũng có thể mô tả hook mình muốn và nhờ Claude viết cấu hình giúp.

### Dữ liệu vào và kết quả trả về

Khi sự kiện xảy ra, Claude Code đưa thông tin về sự kiện cho lệnh của các bạn dưới dạng JSON qua **stdin**. Với một hook `PreToolUse` khi Claude chuẩn bị chạy `npm test`:

```json
{
  "session_id": "abc123",
  "cwd": "/Users/sarah/myproject",
  "hook_event_name": "PreToolUse",
  "tool_name": "Bash",
  "tool_input": {
    "command": "npm test"
  }
}
```

`tool_input` chính là các tham số Claude truyền cho tool. Lệnh `jq -r '.tool_input.file_path'` trong ví dụ Prettier dùng để rút đường dẫn file ra khỏi JSON này.

Script báo kết quả lại bằng **exit code**:

| Exit code | Ý nghĩa |
|---|---|
| `0` | Không ý kiến. Mọi thứ chạy tiếp theo luồng bình thường. |
| `2` | Chặn hành động. Nội dung in ra stderr được gửi cho Claude làm phản hồi để nó đổi cách làm. |
| Khác | Hook bị coi là lỗi; ở phần lớn sự kiện, hành động vẫn tiếp tục. |

Ví dụ một hook `PreToolUse` trên tool `Bash`, chặn lệnh xoá bảng:

```bash
#!/bin/bash
INPUT=$(cat)
COMMAND=$(echo "$INPUT" | jq -r '.tool_input.command')

if echo "$COMMAND" | grep -qi "drop table"; then
  echo "Blocked: dropping tables is not allowed" >&2
  exit 2
fi

exit 0
```

Lưu script vào `.claude/hooks/`, cấp quyền chạy bằng `chmod +x`, rồi trỏ tới nó trong settings bằng `"command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/ten-script.sh"`.

Hai điều dễ hiểu sai:

- Exit 0 ở `PreToolUse` **không** phải là phê duyệt. Lời gọi tool vẫn đi qua luồng permission bình thường.
- Một hook trả về deny thì có hiệu lực ở mọi permission mode, kể cả khi các bạn đã bật chế độ bỏ qua hỏi quyền.

Nếu cần điều khiển tinh hơn chặn hoặc im lặng (ví dụ chuyển quyết định cho người dùng, hoặc chèn thêm context vào prompt), hook có thể exit 0 và in ra một object JSON theo cấu trúc mô tả trong [Hooks reference](https://code.claude.com/docs/en/hooks).

### Kiểm tra bằng lệnh /hooks

Gõ `/hooks` trong Claude Code để mở trình xem hook. Đây là màn hình chỉ đọc: nó liệt kê các hook theo sự kiện, ghi rõ mỗi hook đến từ đâu (user settings, project settings, plugin…), và cho xem nguyên văn lệnh sẽ chạy. Sửa hook thì các bạn sửa trong file settings; Claude Code thường tự nhận thay đổi mà không cần khởi động lại.

Khi hook không chạy, kiểm tra theo thứ tự: hook có hiện trong `/hooks` dưới đúng sự kiện không; JSON có hợp lệ không (không được có dấu phẩy thừa và comment); matcher có khớp đúng tên tool không. Để thử script, các bạn tự đưa JSON mẫu vào:

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"ls"}}' | ./my-hook.sh
echo $?
```

### Ba hook đáng dùng ngay

- **Thông báo khi agent chờ.** Hook hữu ích nhất với người mới: giao việc rồi chuyển sang cửa sổ khác, khi Claude cần hỏi hoặc xin quyền thì máy báo. Khai báo dưới sự kiện `Notification` với matcher để trống, trong `~/.claude/settings.json`. Lệnh trên Linux là `notify-send 'Claude Code' 'Claude Code needs your attention'`; trên macOS là `osascript -e 'display notification "Claude Code needs your attention" with title "Claude Code"'`; lệnh cho Windows có trong tài liệu.
- **Format sau khi sửa.** Hook Prettier ở trên. Thay bằng formatter của ngôn ngữ các bạn dùng.
- **Chặn sửa file nhạy cảm.** Hook `PreToolUse` với matcher `Edit|Write` gọi một script kiểm tra đường dẫn; nếu file thuộc danh sách cần bảo vệ (`.env`, `package-lock.json`, thư mục `.git/`) thì thoát với mã 2. Script mẫu đầy đủ có trong tài liệu.

> **Lưu ý:** Hook với matcher `Edit|Write` chỉ thấy hai tool đó. Claude vẫn tạo và sửa được file bằng lệnh shell (`echo ... > .env`, `sed -i`), và hook này không hề chạy trong trường hợp đó. Đừng coi một hook chặn file là hàng rào bảo mật hoàn chỉnh; kết hợp thêm deny rule trong permission và sandbox nếu file thật sự quan trọng.

### Hook không lấy lại được token model đã tiêu

Một ý tưởng hay gặp: bắt agent ghi log sau mỗi task thì tốn token, vậy viết hook `PreToolUse` để khi agent chuẩn bị ghi file log thì chuyển việc đó cho một model rẻ hơn. Ý tưởng này không tiết kiệm được gì, vì `PreToolUse` chạy **sau khi** model đã sinh xong lời gọi tool, mà với tool ghi file thì tham số của lời gọi đã chứa toàn bộ nội dung file. Lúc hook kịp chặn, số token output đã tiêu rồi.

Muốn tiết kiệm thật thì đừng yêu cầu model chính viết log nữa. Gắn một hook vào sự kiện `Stop` để chạy script tự gom thông tin (ví dụ lấy `git diff --stat` rồi ghi vào file log). Cần nhớ `Stop` chạy mỗi khi Claude trả lời xong một lượt, không chỉ khi xong cả task, nên script phải nhẹ và chạy nhiều lần vẫn cho kết quả đúng.

---

## Plugin

Skill, subagent, hook và MCP server đều dùng được riêng lẻ. **Plugin** là một thư mục gom nhiều thứ đó lại thành một đơn vị cài đặt, kèm một file manifest.

```text
my-plugin/
├── .claude-plugin/
│   └── plugin.json        (manifest: tên, phiên bản, mô tả)
├── skills/
│   └── review/SKILL.md    → /my-plugin:review
├── agents/
│   └── reviewer.md        (subagent)
├── hooks/
│   └── hooks.json         (hook)
└── .mcp.json              (MCP server)
```

Skill của plugin luôn mang tiền tố tên plugin (`/my-plugin:review`), nên không đụng tên với skill của các bạn.

Khi nào cần plugin: khi các bạn muốn **nhận** một bộ cấu hình người khác đã dựng bằng một lệnh và được cập nhật theo, hoặc muốn **chia sẻ** bộ skill, subagent, hook của mình cho nhiều project hay nhiều người. Nếu chỉ dùng trong một project thì cứ để trong `.claude/` và commit lên Git là đủ.

### Cài plugin từ marketplace

Plugin được phân phối qua **marketplace**: một repository có file danh mục liệt kê các plugin. Claude Code tự thêm marketplace chính thức của Anthropic (`claude-plugins-official`) ở lần chạy đầu tiên.

**Bước 1.** Gõ `/plugin` để mở trình quản lý. Tab **Discover** liệt kê plugin từ các marketplace đã thêm; gõ chữ để tìm. Hoặc mở thẳng trang chi tiết của một plugin:

```text
/plugin install commit-commands@claude-plugins-official
```

Lệnh này chưa cài ngay. Nó mở trang chi tiết để các bạn xem trước.

**Bước 2.** Đọc trang chi tiết. Mục **Will install** liệt kê các command, agent, skill, hook, MCP server mà plugin sẽ thêm. Với plugin trong marketplace chính thức còn có ước lượng **Context cost**: plugin thêm bao nhiêu token vào mỗi lượt, và bao nhiêu khi skill của nó được gọi.

**Bước 3.** Chọn scope:

| Scope | Ai dùng được |
|---|---|
| User | Các bạn, trong mọi project trên máy này |
| Project | Mọi người làm việc trong repo, qua file `.claude/settings.json` được commit (mỗi người vẫn phải tự cài trên máy mình) |
| Local | Chỉ các bạn, chỉ trong repo này |

Tab **Installed** của `/plugin` là nơi bật, tắt, cập nhật và gỡ plugin. Marketplace của bên thứ ba thì thêm bằng `/plugin marketplace add <owner/repo>` trước khi cài.

> **Lưu ý:** Một plugin có thể chạy hook và MCP server, tức là chạy code **với quyền của chính các bạn** trên máy các bạn. Plugin nào cũng vậy, kể cả plugin từ marketplace chính thức. Đọc mục Will install trước khi cài, và chỉ cài plugin từ nguồn các bạn tin. Ngoài ra, plugin đang bật góp tên và mô tả của mọi skill, agent của nó vào context ở **mọi lượt**, kể cả những phiên không dùng tới. Plugin nào lâu không dùng thì tắt đi.

Các bộ công cụ cài sẵn skill vào project cũng hoạt động theo đúng cơ chế của bài này. [Bài 9](09-spec-driven-development-voi-spec-kit.md) sẽ dùng một bộ như vậy: GitHub Spec Kit.

---

## Demo sinh backend NestJS và MySQL qua MCP

Ở demo cuối, các bạn cho Claude Code implement backend cho project mạng xã hội, dựa trên file `docs/backend-design.md` đã lập ở demo trước. Các bước dưới đây viết theo tài liệu của các công cụ; kết quả cụ thể (tên bảng, cấu trúc thư mục, lỗi gặp phải) sẽ khác nhau giữa các lần chạy.

```mermaid
flowchart LR
    D["docs/backend-design.md"] --> C["Claude Code"]
    C -->|"Sinh code"| B["backend/ (NestJS + TypeORM)"]
    C -->|"Tool của MCP"| M["MCP server MySQL"]
    M --> DB[("MySQL local<br/>database thử nghiệm")]
    B -->|"Kết nối qua .env"| DB
```

**Bước 1. Tạo database dành riêng cho Mini Social.** Vào MySQL bằng tài khoản quản trị như ở Bài 4. Tạo hai tài khoản với mật khẩu riêng. Một tài khoản giúp MCP tạo bảng, tài khoản kia để ứng dụng đọc và cập nhật bài đăng.

```sql
CREATE DATABASE social_dev;
CREATE USER 'social_schema'@'localhost' IDENTIFIED BY 'YOUR_SCHEMA_PASSWORD';
GRANT SELECT, CREATE, ALTER, INDEX, REFERENCES ON social_dev.* TO 'social_schema'@'localhost';
CREATE USER 'social_app'@'localhost' IDENTIFIED BY 'YOUR_APP_PASSWORD';
GRANT SELECT, INSERT, UPDATE, DELETE ON social_dev.* TO 'social_app'@'localhost';
```

Nếu dùng MySQL trong Docker như ở Bài 4, thay `'localhost'` bằng `'%'` trong cả bốn dòng khai báo tài khoản và quyền. Chỉ công bố cổng MySQL trên loopback của máy thực hành.

**Bước 2. Kết nối server ở Bài 4.** Trên máy chạy Claude Code, tự tạo một file `.env.mcp-social` riêng cạnh `src/` của project `mysql-mcp`. File này dùng năm biến `MYSQL_*` của Bài 4, với host `127.0.0.1`, cổng `3306`, database `social_dev`, user `social_schema` và mật khẩu tương ứng. Đưa tên file vào `.gitignore` của project đó. Trên macOS hoặc Linux, đặt quyền đọc/ghi cho chủ file bằng `chmod 600 .env.mcp-social`.

Trong terminal ở thư mục gốc Mini Social, thay hai đường dẫn bên dưới bằng đường dẫn tuyệt đối trên máy. Node nạp biến từ file khi khởi động tiến trình MCP. Claude Code chỉ cần biết đường dẫn.

```bash
claude mcp add --transport stdio --scope local mysql-local -- node \
  --env-file="/duong/dan/mysql-mcp/.env.mcp-social" \
  "/duong/dan/mysql-mcp/src/index.ts"
```

Mở Claude Code tại Mini Social, gõ `/mcp` và kiểm tra trạng thái của `mysql-local`. Gọi `list-tables`. Với database vừa tạo, danh sách rỗng là kết quả đúng. Nếu thấy bảng `users` mẫu của Bài 4, kiểm tra lại tên database và đường dẫn file cấu hình.

**Bước 3. Bổ sung quy ước backend vào `CLAUDE.md`.** File gốc ở Bài 7 đã quy định dùng pnpm. Thêm các quyết định dành riêng cho backend.

```markdown
## Backend
- Backend lives in `backend/` (NestJS + TypeORM + MySQL). Design doc: `docs/backend-design.md`.
- Declare explicit types. Keep TypeORM schema synchronization disabled.
- Load MYSQL_HOST, MYSQL_PORT, MYSQL_DATABASE, MYSQL_USER and MYSQL_PASSWORD
  from the runtime environment. Document the names in docs/backend-config.md.
  The developer supplies their values privately in backend/.env.
```

**Bước 4. Lập kế hoạch rồi mới cho implement.** Gõ `/clear`, chuyển sang plan mode (đã học ở Bài 7) và nhập:

```text
Follow docs/backend-design.md to implement the backend in a new folder
named `backend`. Split the work into phases (project setup, auth, users,
posts, likes and comments) and implement one phase at a time.
After each phase, build the project and fix errors before moving on.
```

"Implement toàn bộ backend" là một yêu cầu rất lớn. Bình thường mình luôn chia nhỏ như trong prompt trên, để sau mỗi phase có một điểm dừng mà các bạn xem được kết quả và commit. Duyệt plan xong thì cho agent chạy phase đầu tiên.

**Bước 5. Cấp thông tin kết nối cho ứng dụng.** Sau khi có thư mục `backend/`, tự tạo `backend/.env`. Điền cùng host, cổng và database như ở bước 2, nhưng dùng user `social_app` và mật khẩu của tài khoản đó. Chạy `git check-ignore backend/.env` từ gốc repo. Nếu lệnh chưa in ra đường dẫn, thêm `backend/.env` vào `.gitignore` trước khi tiếp tục.

Agent đọc danh sách tên biến trong `docs/backend-config.md` để viết cấu hình. Khi chạy từ `backend/`, NestJS nạp file bằng `ConfigModule.forRoot()` của `@nestjs/config`. Quyền đọc file trong phiên Claude Code vẫn dùng cấu hình của Bài 7.

**Bước 6. Tạo bảng qua MCP và viết tầng repository.**

```text
Use the mysql-local MCP to create the tables from the design doc,
inspect their columns with describe-table, then implement the repositories with TypeORM.
When finished, build and run the server, and call the health endpoint.
```

Duyệt từng câu DDL trong lời gọi `execute-sql`. Đối chiếu tên bảng, khoá chính và khoá ngoại với `docs/backend-design.md` trước khi cho chạy. Sau đó dùng `list-tables` và `describe-table` kiểm tra schema thật.

Trong demo, MySQL giới hạn `social_schema` ở việc đọc và thay đổi cấu trúc trong `social_dev`. Backend dùng `social_app` để ghi dữ liệu. Có thể kiểm tra quyền thực tế bằng `SHOW GRANTS` khi đăng nhập từng tài khoản.

Trong lúc agent chạy, nhấn `Ctrl+O` để xem từng lệnh và kết quả. Gõ `/tasks` để xem tiến trình server đang chạy nền.

**Bước 7. Xử lý lỗi khi chạy.** Agent build, gặp lỗi và tự sửa dần. Nếu code phụ thuộc Redis trong khi thiết kế ghi Redis là tuỳ chọn, yêu cầu agent kiểm tra cấu hình và thử luồng đăng bài với Redis tắt. Gọi health endpoint trên cổng của backend, sau đó tạo và đọc lại một bài thử để kiểm tra cả kết nối MySQL.

**Bước 8. Dọn việc chạy nền.** Khi agent chạy server, nó để lại một lệnh chạy nền. Gõ `/tasks` để xem danh sách và dừng những cái không cần nữa. Nên làm việc này trước khi kết thúc: server còn chạy thì cổng 3000 còn bị giữ, và lần sau agent gặp lỗi "address in use" có thể tự đổi sang cổng khác thay vì tắt process đang giữ cổng.

### Review nhanh kết quả

Ba chỗ các bạn nên tự kiểm tra, vì đây là những chỗ agent hay làm theo cách nhanh nhất:

- **Kiến trúc.** Nếu các bạn không đưa tài liệu kiến trúc backend (kiểu hexagonal ở [Bài 5](05-kien-truc-code-va-rules.md)), agent sẽ theo cấu trúc mặc định của NestJS. Cấu trúc đó đủ chặt để kết quả chấp nhận được, nhưng không phải kiến trúc các bạn chọn.
- **Entity và decorator.** Agent thường gắn thẳng decorator của TypeORM lên entity nghiệp vụ. Xét về kiến trúc thì entity thuộc tầng business không nên biết gì về tầng hạ tầng. Với một demo thì chấp nhận được; với project thật thì các bạn nên có rule cho việc này.
- **Kiểu dữ liệu.** Khi gặp lỗi type, agent có xu hướng dùng `any` cho qua. Tìm `any` trong thư mục `backend` và yêu cầu nó khai báo đúng.

Nếu dùng lại `code-reviewer`, hãy mở rộng mô tả từ frontend sang backend và bổ sung tiêu chí cho kiểu dữ liệu, tầng repository và quyền MySQL. Giao cho nó một module mỗi lượt. Main agent nhận báo cáo rồi ghi các phát hiện có đường dẫn file và số dòng.

### Các bước tiếp theo

1. Yêu cầu agent đọc mock data bên frontend rồi đổ vào database làm dữ liệu ban đầu.
2. Yêu cầu backend mô tả API theo chuẩn OpenAPI để có trang Swagger.
3. Thay phần đọc mock trong `frontend/src/data/api.ts` bằng lời gọi HTTP theo OpenAPI. Giữ chữ ký các hàm mà trang feed và hồ sơ đang gọi. Tạo một bài có nội dung dễ nhận ra, tải lại trang và mở hồ sơ tác giả. Cùng một bài phải xuất hiện ở cả hai nơi. Dùng MCP truy vấn bảng bài đăng theo ID để kiểm tra chỉ có một bản ghi.

Làm xong ba bước này, các bạn có một trang mạng xã hội cơ bản chạy được từ giao diện tới database.

---

## Lỗi thường gặp và mẹo

- **Gõ `/` không thấy skill mới.** Kiểm tra đường dẫn đúng là `.claude/skills/<tên>/SKILL.md` (tên file viết hoa đúng như vậy), rồi chạy `/reload-skills`.
- **Claude không tự gọi skill.** Phần `description` thiếu những từ người dùng hay nói, hoặc YAML của frontmatter bị lỗi. Hỏi thử "What skills are available?" để xem Claude có thấy skill không.
- **Claude gọi skill khi các bạn không muốn.** Viết `description` cụ thể hơn, hoặc thêm `disable-model-invocation: true`.
- **Dùng `$1` cho tham số đầu tiên.** Chỉ số bắt đầu từ 0: tham số đầu tiên là `$0`.
- **Tưởng `allowed-tools` giới hạn tool.** Nó cấp quyền không cần hỏi cho các tool được liệt kê, trong đúng lượt gọi skill. Tool khác vẫn dùng được.
- **Khai báo `model` cho skill mà không cần.** Lượt chạy skill thành một lần đổi model và mất cache của cả hội thoại.
- **Skill không yêu cầu build.** Agent báo xong nhưng trang lỗi import. Viết yêu cầu build thành quy tắc thường trực trong skill.
- **Agent quên chỉ dẫn của skill sau một hội thoại dài.** Hội thoại đã bị compact. Gọi lại skill, và đưa chỉ dẫn quan trọng nhất lên đầu `SKILL.md`.
- **Chụp toàn màn hình 4K gửi cho agent.** Rất tốn token. Thu nhỏ cửa sổ, chụp đúng vùng cần.
- **Tưởng dùng subagent là tiết kiệm token.** Tổng token tăng lên. Subagent chỉ giữ cho context chính sạch.
- **Cho subagent review cả project.** Rất tốn. Review từng thư mục hoặc từng nhóm file vừa sửa.
- **Subagent trả kết quả sơ sài.** Main agent sẽ làm lại việc đã làm. Viết khuôn hand-off vào system prompt của subagent và luôn để lại việc cho main agent.
- **Giao việc cho subagent mà quên nó không thấy hội thoại.** Mọi ràng buộc cần thiết phải nằm trong lời giao việc hoặc trong system prompt của subagent.
- **Ghi tên model tự do trong frontmatter.** Dùng alias (`sonnet`, `opus`, `haiku`, `fable`), model ID đầy đủ hoặc `inherit`.
- **Hook không chạy.** Mở `/hooks` xem hook có nằm dưới đúng sự kiện không; kiểm tra JSON hợp lệ, matcher đúng chữ hoa chữ thường, script đã `chmod +x`.
- **Hook báo `jq: command not found`.** Cài `jq`, hoặc viết script bằng Python hay Node.js để đọc JSON.
- **Thêm MCP xong mà `/mcp` không thấy.** Thoát Claude Code, mở lại, rồi `/resume` về hội thoại đang làm.
- **AI nhầm command với event khi thiết kế event-driven.** Event chỉ phát sau khi hành động đã hoàn tất. Luôn tự review flow mà AI vẽ ra.
- **Để sót process chạy nền.** Sau khi agent chạy server, mở `/tasks` và dừng những cái không cần.

---

## Câu hỏi thường gặp

**Skill khác gì so với việc gõ thẳng prompt?**
Về nội dung thì không khác: skill là một đoạn prompt lưu sẵn kèm tham số. Khác ở chỗ Claude có thể tự nạp nó khi thấy phù hợp, nó kèm được file phụ và script, và nó chia sẻ được qua Git hoặc plugin. Sau khi skill được gọi, các bạn cứ trò chuyện tiếp bình thường.

**Mình thấy có project để file lệnh trong `.claude/commands/`. Cái đó là gì?**
Đó là dạng một file Markdown cho một lệnh, Claude Code vẫn đọc: `.claude/commands/deploy.md` cho lệnh `/deploy`, dùng được cùng các trường frontmatter (trừ `name` và `paths`). Khi làm mới, các bạn nên tạo skill, vì skill kèm được file phụ. Nếu một skill và một file command trùng tên thì skill được chạy.

**Nên đưa một chỉ dẫn vào `CLAUDE.md`, vào skill, hay vào hook?**
Sự thật ngắn về project mà phiên nào cũng cần (dùng pnpm, thư mục nào chứa gì) thì vào `CLAUDE.md`. Quy trình dài chỉ cần ở một số task thì vào skill. Điều bắt buộc phải xảy ra mọi lần, không phụ thuộc model có nhớ hay không, thì vào hook.

**Vị trí của `$ARGUMENTS` trong skill có làm AI hiểu sai yêu cầu không?**
Không. Đặt ở cuối giúp skill dễ đọc và là thói quen đúng khi viết prompt cho API. Riêng trong Claude Code, vị trí này gần như không ảnh hưởng tới cache.

**Đang dùng gói subscription thì có cần quan tâm tới cache không?**
Có. Gói subscription có hạn mức sử dụng, và các lượt trượt cache vừa chậm hơn vừa ăn hạn mức nhiều hơn. Tránh đổi model và compact giữa chừng một task.

**Subagent có giúp tiết kiệm token không?**
Không. Tổng token tăng, vì subagent tiêu thụ token trong context riêng của nó. Lợi ích là context của main agent không bị lấp đầy bởi quá trình nghiên cứu, nhờ đó giữ được độ chính xác cho các bước sau. Muốn giảm chi phí thì cho subagent chạy model rẻ hơn.

**Có cần khai báo `model` cho subagent không?**
Không bắt buộc. Bỏ trống thì subagent chạy cùng model với hội thoại gọi nó. Khai báo khi các bạn muốn một subagent cụ thể chạy model khác, phổ biến nhất là `haiku` hoặc `sonnet` cho việc đọc và tìm kiếm.

**Làm sao để Claude tự gọi subagent mà không cần nhắc tên?**
Viết `description` nói rõ nó làm gì và khi nào nên được gọi, có thể thêm "use proactively". Cách chắc chắn hơn là nhắc tên hoặc @-mention.

**Skill với `context: fork` khác gì một subagent?**
Cả hai đều chạy trong context riêng. Với skill dạng fork, các bạn viết sẵn **nhiệm vụ** trong skill và chọn loại agent thực hiện. Với subagent, các bạn viết sẵn **system prompt**, còn nhiệm vụ do Claude viết mỗi lần giao việc.

**Có nhất thiết phải học hooks ngay không?**
Skill và subagent là hai thứ các bạn dùng hằng ngày. Hook thì nên có ít nhất một cái: hook thông báo. Các hook còn lại, các bạn thêm khi gặp một việc mà model cứ thỉnh thoảng quên làm.

---

## Bài tập thực hành

**Bài 1. Viết skill `fe-implement` cho project của các bạn.**
Tạo `.claude/skills/fe-implement/SKILL.md` theo demo, thay tên thư mục frontend, đường dẫn file rule và lệnh build cho đúng project. Chạy với một yêu cầu nhỏ (ví dụ thêm một trang tĩnh). Tiêu chí đạt: lệnh hiện ra khi gõ `/fe`; agent tự chạy build sau khi implement mà các bạn không phải nhắc; ở một hội thoại mới, một câu yêu cầu bình thường về frontend cũng làm Claude tự nạp skill.

**Bài 2. Viết skill `fix-bug` có quy trình cố định và tham số.**
Skill nhận mô tả lỗi qua `$ARGUMENTS` và yêu cầu agent lần lượt: tìm root cause trước khi sửa, đọc lại tài liệu chính thức của thư viện liên quan (qua Context7 nếu đã cài), sửa, rồi build để kiểm tra. Thêm `argument-hint` và `disable-model-invocation: true`. Tiêu chí đạt: gõ `/fix-bug` thấy gợi ý tham số; với cùng một lỗi thật trong project, các bạn ghi lại được ít nhất một bước mà agent bỏ qua khi chỉ gõ "fix lỗi này" nhưng có làm khi dùng skill.

**Bài 3. Quan sát và cắt giảm context.**
Giao cho agent một tính năng frontend, mở `Ctrl+O` để xem nó đọc những file nào. Ghi lại ba file agent phải đọc chỉ để tìm hiểu cách project làm. Viết phần đó thành một file phụ trong skill hoặc một đoạn rule, mở hội thoại mới và giao một tính năng tương tự. Tiêu chí đạt: ở lần hai, agent không còn mở ba file đó, và con số trong `/context` ở cuối lần hai thấp hơn lần một.

**Bài 4. Tạo subagent review chỉ có quyền đọc.**
Tạo `.claude/agents/code-reviewer.md` với `tools: Read, Glob, Grep`, thêm mục hand-off theo khuôn trong bài. Gọi nó review **một thư mục** của frontend và yêu cầu main agent ghi kết quả ra file. Tiêu chí đạt: thấy dòng giao việc `code-reviewer(...)` trong hội thoại và subagent trong `/tasks`; báo cáo chỉ rõ file và dòng cho từng vấn đề; main agent không đọc lại các file mà subagent đã review. Câu hỏi suy nghĩ: bỏ mục hand-off đi và chạy lại, báo cáo và hành vi của main agent thay đổi thế nào?

**Bài 5. Hai hook đầu tiên.**
Thêm hook `Notification` vào `~/.claude/settings.json` cho hệ điều hành của các bạn, và hook `PreToolUse` chặn sửa file `.env` vào `.claude/settings.json` của project. Tiêu chí đạt: cả hai hook hiện trong `/hooks` dưới đúng sự kiện; khi Claude Code chờ xin quyền và các bạn đang ở cửa sổ khác thì máy hiện thông báo; khi yêu cầu Claude thêm một dòng comment vào `.env`, lần sửa bị chặn và Claude nêu lại lý do mà script in ra.

---

## Tóm tắt

- **Skill** là một thư mục có file `SKILL.md` (frontmatter YAML và chỉ dẫn Markdown), đặt ở `.claude/skills/<tên>/` cho project hoặc `~/.claude/skills/<tên>/` cho cá nhân. Tên thư mục là tên lệnh. Chỉ phần `description` nằm sẵn trong context; nội dung được nạp khi các bạn gõ `/tên` hoặc khi Claude thấy yêu cầu khớp mô tả.
- **Frontmatter của skill:** `description` để Claude biết khi nào dùng; `disable-model-invocation: true` cho hành động có tác dụng phụ; `allowed-tools` cấp quyền không cần hỏi trong lượt gọi, không thu hẹp bộ tool; `model` chỉ nên dùng khi thật cần. Trường viết sai tên bị bỏ qua mà không báo lỗi.
- **Tham số:** `$ARGUMENTS` nhận cả chuỗi; `$0`, `$1` nhận theo vị trí và đánh số từ 0; có thể đặt tên qua trường `arguments`. Skill mới được nhận ngay trong phiên; chưa thấy thì chạy `/reload-skills`.
- **Prompt caching** so khớp theo prefix: tool, system prompt, rồi hội thoại. Với Sonnet 5.5, giá đọc bằng 0,05 lần giá input, giá ghi bằng 1,25 lần (5 phút) hoặc 2 lần (1 giờ). Prefix phải đạt ít nhất 512 token. Đặt phần tĩnh trước, phần động sau là thói quen quyết định chi phí khi tự gọi API; trong một skill của Claude Code thì gần như không đổi gì. Thứ làm mất cache trong Claude Code là đổi model, skill có `model` riêng, `/compact`, và bật tắt plugin có kèm MCP server.
- **Tối ưu context:** xem agent đọc gì (`Ctrl+O`) để bổ sung tài liệu còn thiếu; hạn chế output của lệnh; dùng lệnh tìm kiếm thay vì đọc lại cả file; thu nhỏ ảnh trước khi gửi.
- **Subagent** có context, system prompt, tool và model riêng. Nó không thấy hội thoại của các bạn, chỉ nhận lời giao việc. Dùng cho việc đọc nhiều mà chỉ cần kết luận ngắn. Tổng token tăng, context chính sạch hơn. Claude Code có sẵn `Explore`, `Plan`, `general-purpose` và vài subagent phụ trợ.
- **Tạo subagent:** file Markdown trong `.claude/agents/` hoặc `~/.claude/agents/`, bắt buộc có `name` và `description`; nhờ Claude viết hoặc tự viết. `model` nhận alias, model ID đầy đủ hoặc `inherit`. Gọi bằng cách nhắc tên, @-mention, hoặc để Claude tự chọn theo `description`. Theo dõi bằng `/tasks`.
- **Hand-off:** main agent chỉ thấy kết quả subagent trả về. Viết khuôn báo cáo vào system prompt của subagent, giới hạn độ dài, và để lại việc cho main agent.
- **Hooks** là lệnh shell Claude Code chạy tại các sự kiện (`PreToolUse`, `PostToolUse`, `Notification`, `Stop`…), khai báo dưới khoá `hooks` trong file settings, lọc bằng `matcher`. Script nhận JSON qua stdin; exit 0 là không ý kiến, exit 2 là chặn và gửi stderr cho Claude. Kiểm tra bằng `/hooks`. Dùng hook cho những việc phải xảy ra mọi lần.
- **Plugin** gom skill, subagent, hook và MCP server thành một đơn vị cài qua `/plugin` từ một marketplace. Đọc mục Will install và Context cost trước khi cài, vì plugin chạy với quyền của các bạn và góp vào context ở mọi lượt.
- **Demo backend:** từ file thiết kế, Claude Code sinh backend NestJS theo từng phase, tạo bảng MySQL qua MCP, build, tự sửa lỗi và chạy server. Ghi quy ước vào `CLAUDE.md`, chia nhỏ việc lớn, chỉ nối MCP với database thử nghiệm bằng tài khoản giới hạn quyền, tự review kiến trúc, và dọn việc chạy nền bằng `/tasks`.

---

[← Bài trước](07-claude-code-co-ban.md) · [Mục lục](README.md) · [Bài tiếp →](09-spec-driven-development-voi-spec-kit.md)
