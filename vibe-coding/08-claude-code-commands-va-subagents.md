# Bài 8: Claude Code nâng cao — slash command, subagent, Spec Kit và hooks

[← Bài trước](05-rules-n8n-va-rag.md) · [Mục lục](README.md) · [Bài tiếp →](09-tong-ket-khoa-hoc.md)

Các bạn đã làm quen với Claude Code và dùng nó để sinh giao diện cho một mạng xã hội cơ bản. Bài này đi tiếp với hai tính năng quan trọng nhất của Claude Code: **slash command** (đóng gói prompt dài thành một lệnh ngắn) và **subagent** (giao việc cho một agent con có context riêng). Xoay quanh hai tính năng đó là rất nhiều kinh nghiệm thực tế về tiết kiệm token và giữ context sạch. Cuối bài, các bạn sẽ xem qua Spec Kit của GitHub, hooks, và một demo cho Claude Code sinh backend NestJS cho dự án mạng xã hội.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Dùng AI để dựng POC trước khi viết backend](#dùng-ai-để-dựng-poc-trước-khi-viết-backend)
- [Slash command là gì](#slash-command-là-gì)
- [Tạo custom command](#tạo-custom-command)
- [Demo: lệnh fe-implement cho frontend](#demo-lệnh-fe-implement-cho-frontend)
- [Đặt argument ở cuối để tận dụng prompt caching](#đặt-argument-ở-cuối-để-tận-dụng-prompt-caching)
- [Quan sát agent để tối ưu context](#quan-sát-agent-để-tối-ưu-context)
- [Vì sao cần subagent](#vì-sao-cần-subagent)
- [Demo: lập kế hoạch backend khi chưa có subagent](#demo-lập-kế-hoạch-backend-khi-chưa-có-subagent)
- [Đặc điểm của subagent](#đặc-điểm-của-subagent)
- [Demo: tạo và chạy subagent code-reviewer](#demo-tạo-và-chạy-subagent-code-reviewer)
- [Hand-off giữa subagent và main agent](#hand-off-giữa-subagent-và-main-agent)
- [Spec Kit và spec-driven development](#spec-kit-và-spec-driven-development)
- [Hooks và các tính năng khác](#hooks-và-các-tính-năng-khác)
- [Demo: sinh backend NestJS cho mạng xã hội](#demo-sinh-backend-nestjs-cho-mạng-xã-hội)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu slash command của Claude Code là gì, tự tạo được custom command có argument và phần header (frontmatter).
- Biết cách viết command sao cho tận dụng được prompt caching, và hiểu vì sao cache hit lại quan trọng với chi phí cũng như quota.
- Biết quan sát những gì agent đọc và chạy để tối ưu lượng context nó tiêu thụ (output của lệnh, ảnh chụp màn hình, file dài).
- Hiểu vì sao cần subagent, subagent có những đặc điểm gì, đổi lại phải trả giá gì.
- Tạo được một subagent, gọi nó chạy, và biết thiết kế phần hand-off về main agent.
- Nắm được ý tưởng của Spec Kit (spec-driven development) và hooks của Claude Code ở mức biết để dùng khi cần.

## Chuẩn bị

- Claude Code đã cài và đăng nhập (đã làm ở phần trước về Claude Code), có gói subscription đang dùng được.
- Project mạng xã hội của các bài trước: thư mục frontend đã có giao diện cơ bản, file kế hoạch của dự án (social plan) và file rule cho frontend.
- Nếu muốn làm lại demo backend: MySQL chạy ở local, một MCP server kết nối MySQL đã khai báo cho Claude Code. Redis là tuỳ chọn.
- Kiến thức về rule, context và MCP từ các bài trước.

---

## Dùng AI để dựng POC trước khi viết backend

Trước khi vào nội dung chính, mình muốn chia sẻ một kiểu việc mà mình dùng AI rất nhiều: dựng **POC** (proof of concept), tức một trang web chạy được để kiểm tra ý tưởng. Theo kinh nghiệm của mình, AI làm loại việc này khá tốt.

### Bài toán thực tế: hệ thống quản lý thông số sản phẩm

Bài toán lấy từ một dự án thực tế. Khách hàng là các siêu thị điện máy, cửa hàng thiết bị máy tính. Họ cần quản lý thông số kỹ thuật của sản phẩm (có nơi gọi là property, có nơi gọi là attribute, ở đây gọi là **spec**). Hệ thống cũ không phủ hết các trường hợp nên phải xây mới. Mình để AI đi khảo sát các cách lưu trữ, kết hợp với nghiệp vụ của khách, rồi thiết kế cấu trúc dữ liệu. Phần nghiên cứu được tổng hợp bằng Perplexity (trước đây mình dùng Manus nhiều hơn, nhưng đến cuối năm 2025 Manus không còn cho dùng miễn phí). Sau khi có cấu trúc database, mình cho AI sinh một trang để thử xem cấu trúc đó có ổn không.

Các ý chính của thiết kế:

| Thành phần | Giải quyết vấn đề gì |
|---|---|
| Đơn vị và nhóm đơn vị (phân cấp đơn vị theo class) | Người dùng hay nhập sai đơn vị: cùng là tần số nhưng người ghi GHz, người ghi MHz, chữ hoa chữ thường lẫn lộn. Hệ thống quản lý đơn vị theo nhóm (dung lượng: B, KB, MB…; trọng lượng: từ gam đến tấn; thời gian phản hồi; độ phân giải…), kèm công thức quy đổi. Ý tưởng này tham khảo từ các hệ thống ERP. |
| Spec theo danh mục (bộ base) | Mỗi ngành hàng có một bộ thông số cơ bản. Từng spec được đánh dấu có xuất hiện trong search, trong filter động, trong compare hay không. Các trang thương mại điện tử có cây filter khác nhau cho từng ngành hàng, và chỉ so sánh được các sản phẩm có chung spec. |
| Thông số tiêu biểu | Một số spec được trích ra để trưng bày nổi bật, ví dụ mức tiêu thụ điện năng. |
| Thông số trên thumbnail | Một số spec hiện ngay trên ảnh thumbnail của sản phẩm, ví dụ pin, đo nhịp tim. |
| Giá trị phổ biến (popular value) | Gợi ý các giá trị thường gặp để tránh nhập sai. |

Trên trang POC, người dùng kéo thả spec từ danh sách bên này sang bộ spec của danh mục bên kia, sắp xếp lại, đổi trạng thái, bật tắt các cờ search, filter, compare.

### POC giúp phát hiện chỗ thiếu trong thiết kế

Lúc đầu thiết kế không có "giá trị phổ biến". Chỉ khi nhìn trang POC chạy thật, mình mới nhận ra: tần số quét của màn hình có đơn vị Hz và là một con số, nhưng người dùng vẫn có thể lỡ tay nhập một số rất lạ như 77. Thực tế chỉ có các giá trị như 60, 120, 144. Kích thước màn hình cũng vậy, thường là 24 inch chứ không ai nhập số lẻ tuỳ ý. Từ đó giải pháp được bổ sung thêm popular value.

### Làm giao diện trước giúp thiết kế API đúng hơn

Giả sử các bạn chưa có backend, và trang POC chính là trang CMS để người dùng nhập liệu. Nếu làm theo chiều ngược lại (backend trước, rồi mới gắn CMS vào), các bạn rất hay gặp cảnh phía frontend quay lại nhờ sửa API. Ví dụ: người dùng kéo một loạt spec vào rồi mới bấm Lưu, nhưng backend lại chỉ có API thêm từng cái một. Frontend phải lặp qua danh sách và gọi N request, rất phí. Hoặc người dùng muốn tick vào một ô là tự lưu (auto save), và backend cần có API đúng cho thao tác đó.

Khi đã có giao diện, các bạn đưa cho AI và nó hiểu được chuyện này: một số API thêm và cập nhật cần xử lý theo lô (batch), và với từng thao tác thì API chỉ nên nhận những trường thông tin nào chứ không phải toàn bộ. Cách làm này tăng cả năng suất lẫn độ chính xác cho phía backend, và đỡ phải sửa đi sửa lại.

---

## Slash command là gì

Trong Claude Code, **slash command** là các lệnh bắt đầu bằng dấu `/`. Claude Code có sẵn (built-in) một số lệnh mà các bạn đã gặp, ví dụ:

| Lệnh | Dùng để |
|---|---|
| `/clear` | Xoá hội thoại hiện tại, bắt đầu context mới |
| `/mcp` | Kiểm tra các MCP server |
| `/context` | Xem context đang dùng (hiện thành một lưới màu cho biết phần nào đang chiếm bao nhiêu) |
| `/compact` | Tóm tắt hội thoại để giải phóng context mà vẫn làm tiếp cùng hội thoại. Khác với `/clear` là xoá hẳn |
| `/login` | Đăng nhập |
| `/agents` | Quản lý subagent (dùng ở phần sau) |
| `/resume` | Mở lại một hội thoại cũ (dùng ở demo cuối bài) |

Ngoài ra còn nhiều lệnh khác, các bạn gõ `/` để xem danh sách.

Bản chất của một **custom command** rất đơn giản: nó là một shortcut cho prompt. Thay vì phải gõ lại cùng một đoạn prompt hết lần này đến lần khác, các bạn lưu đoạn đó vào một file Markdown và gọi nó bằng tên.

> **Lưu ý:** Tính đến tháng 11/2026, theo tài liệu của Claude Code, custom command đã được gộp vào **skills**. Các file trong `.claude/commands/` vẫn chạy bình thường, nhưng đó là định dạng cũ; định dạng được khuyên dùng cho việc mới là `.claude/skills/<tên-lệnh>/SKILL.md` (tên thư mục là tên lệnh, nên các bạn vẫn gõ `/<tên-lệnh>`). Ba điểm khác đáng biết:
>
> - Skill là cả một thư mục, nên có thể kèm file phụ (template, script, tài liệu tham khảo) bên cạnh `SKILL.md`.
> - Claude có thể **tự gọi** skill (và cả file trong `.claude/commands/`) khi thấy `description` khớp với việc đang làm, không cần các bạn gõ lệnh. Muốn lệnh chỉ chạy khi chính các bạn gõ thì thêm `disable-model-invocation: true` vào header.
> - Nếu một skill và một file command trùng tên, skill được ưu tiên.
>
> Mọi thứ trong bài (nội dung prompt, `$ARGUMENTS`, header) áp dụng được cho cả hai định dạng. Xem [Extend Claude with skills](https://code.claude.com/docs/en/skills).

---

## Tạo custom command

### Vị trí và tên file

Trong thư mục `.claude` của project, các bạn tạo thêm thư mục `commands`. Mỗi file `.md` trong đó là một command, tên file là tên lệnh.

```text
.claude/
├── settings.local.json   (cấu hình riêng của các bạn, chứa cả các lệnh đã cho phép chạy không cần hỏi)
└── commands/
    ├── optimize.md       → /optimize
    └── fe-implement.md   → /fe-implement
```

Command đặt trong `.claude/commands` của project thì chỉ dùng được trong project đó (và chia sẻ được cho cả nhóm qua git). Command muốn dùng cho mọi project thì đặt ở thư mục cá nhân `~/.claude/commands`.

Ví dụ trong tài liệu của Claude Code: file `optimize.md` chỉ chứa đúng một câu prompt, đại ý:

```markdown
Analyze this code for performance issues and suggest optimizations
```

Sau đó các bạn gõ `/optimize` như một lệnh bình thường.

Tên lệnh gồm nhiều từ thì nối bằng dấu gạch ngang, ví dụ `fix-issue`, `fe-implement`.

### Truyền argument

Trong nội dung file, các bạn đặt biến `$ARGUMENTS` (viết hoa toàn bộ). Khi chạy lệnh, toàn bộ chuỗi gõ phía sau tên lệnh sẽ được thế vào vị trí đó.

Ví dụ file `fix-issue.md` có dòng:

```markdown
Fix issue #$ARGUMENTS
```

Khi chạy `/fix-issue 123 high-priority`, biến `$ARGUMENTS` nhận nguyên chuỗi `123 high-priority`. Dấu `#` chỉ là ký tự thường đứng trước biến, nên kết quả nối lại bắt đầu bằng `#123`.

Nếu muốn tách từng tham số theo vị trí, các bạn dùng `$1`, `$2`, `$3`. Ở các bản Claude Code cũ (cuối năm 2025), cách này giống hệt tham số trong shell script: `$1` là tham số đầu tiên.

> **Lưu ý:** Tính đến tháng 11/2026, tài liệu mô tả tham số theo vị trí là `$ARGUMENTS[N]` với chỉ số **bắt đầu từ 0**, và `$N` là cách viết tắt của nó. Ví dụ trong tài liệu: chạy `/my-skill "hello world" second` thì `$0` là `hello world` và `$1` là `second` (tham số có dấu cách phải đặt trong dấu nháy). Như vậy `$1` hiện là tham số thứ hai chứ không còn là tham số đầu tiên như ở các bản cũ. Ngoài ra, nếu các bạn gõ argument mà nội dung file không có chỗ nào nhận, Claude Code tự nối thêm dòng `ARGUMENTS: <nội dung đã gõ>` vào cuối. Trước khi dùng tham số theo vị trí, các bạn nên thử lại trên phiên bản đang cài.

### Phần header của file command

Một file command chuẩn có phần header ở đầu file chứa metadata:

```markdown
---
description: Implement a feature in the frontend project
argument-hint: [mô tả tính năng cần làm]
allowed-tools: (danh sách tool được phép dùng)
model: (model dùng riêng cho lệnh này)
---

Nội dung prompt của lệnh...
```

| Trường | Ý nghĩa |
|---|---|
| `description` | Mô tả lệnh làm gì. Bình thường các bạn chỉ cần ghi trường này là đủ. |
| `allowed-tools` | Danh sách tool Claude được dùng **mà không phải hỏi xin phép** trong lượt chạy lệnh đó. Nếu không khai báo, lệnh kế thừa toàn bộ tool đang được cho phép ở phiên làm việc bên ngoài. Một hiểu lầm phổ biến là trường này giới hạn những tool lệnh được dùng; thực ra nó cấp thêm quyền chứ không thu hẹp bộ tool, và quyền này hết hiệu lực khi các bạn gửi tin nhắn kế tiếp. |
| `argument-hint` | Gợi ý cú pháp argument, hiện ra khi gõ lệnh. Ví dụ trong tài liệu có dạng `add [tagId] \| remove [tagId] \| list`. |
| `model` | Chỉ định model riêng cho lệnh, ví dụ một số lệnh các bạn muốn chạy bằng Opus. |

Về trường `model`: cuối năm 2025, Claude Code có hai model là Claude Sonnet 4.5 và Claude Opus 4.1, trong đó Opus 4.1 chỉ có ở gói Max, gói 20 USD không hỗ trợ. Tính đến tháng 11/2026, danh sách model đã thay đổi nhiều. Theo trang [Model configuration](https://code.claude.com/docs/en/model-config), Claude Code có các alias `sonnet` (Sonnet 5.5), `opus` (Opus 5.5), `haiku` (Haiku 5.5) và `fable` (Fable 5.2) khi dùng qua Anthropic API; alias tự trỏ sang phiên bản mới theo thời gian, nên ghi alias thì không phải sửa file khi model đổi đời. Model mặc định của mọi gói, kể cả Pro, là Opus 5.5, nên gói 20 USD cũng đã dùng được Opus. Opus 4.1 đã bị ngừng trên nền tảng của Anthropic. Các bạn đổi model trong phiên bằng `/model`, và xem trang trên để biết danh sách đang áp dụng cho tài khoản của mình.

Một hiểu lầm phổ biến là không cần chép đúng model name trong bảng của tài liệu, cứ ghi tự do kiểu `sonnet 4.5` là Claude Code hiểu. Các bạn không nên ghi như vậy. Tài liệu chính thức chỉ nêu ba dạng giá trị hợp lệ cho trường `model`: một **alias** (`sonnet`, `opus`, `haiku`…), một **model ID đầy đủ** (ví dụ `claude-opus-5-5`), hoặc `inherit` (dùng model của phiên chính). Chuỗi có dấu cách như `sonnet 4.5` không thuộc dạng nào. Claude Code cũng không kiểm tra tên model từ trước: tên sai chỉ lộ ra khi request đầu tiên bị lỗi, còn trường nào Claude Code không nhận ra thì bị bỏ qua mà không báo gì. Cách an toàn nhất là ghi alias:

```markdown
---
description: Implement a feature in the frontend project
model: sonnet
---
```

### Khi nào nên và không nên tạo command

Nên tạo khi:

- Các bạn có một workflow hoặc một đoạn system prompt khá dài và không muốn nhập đi nhập lại.
- Quy trình fix bug cần lặp lại các bước cố định: tìm root cause, đọc lại tài liệu liên quan tới stack đang dùng. Có những trường hợp agent sửa mãi không xong một lỗi thư viện; với những ca như vậy, command có thể ghi sẵn yêu cầu dùng Context7 MCP hoặc vào đọc lại tài liệu chính thức.

Không nên tạo khi việc quá ngắn hoặc quá dễ. Gõ thẳng prompt còn nhanh hơn.

---

## Demo: lệnh fe-implement cho frontend

Trước đây, mỗi lần muốn agent làm một tính năng frontend, các bạn phải nhắc nó: đọc file kế hoạch để hiểu context, làm theo file rule khi sinh code frontend, rồi mới tới yêu cầu cụ thể. Demo này gom các bước đó thành một lệnh.

**Bước 1.** Tạo file `.claude/commands/fe-implement.md`.

**Bước 2.** Viết nội dung. Trong ví dụ dưới đây, `docs/frontend-rules.md` chỉ là tên ví dụ; các bạn thay bằng đường dẫn file rule thật của project mình:

```markdown
---
description: Implement a feature in the frontend project
---

Check structure of `frontend` project to understand the codebase.
Follow the rules in `docs/frontend-rules.md` to implement.
After implementing, build the project to check for errors.

Implement this request: $ARGUMENTS
```

Vài lưu ý khi viết:

- Thư mục gốc của project chứa cả frontend lẫn backend, nên cần ghi rõ tên thư mục frontend (đặt trong dấu backtick) để agent không phải đi dò.
- Đừng bỏ dòng yêu cầu build sau khi implement. Bản đầu tiên của command này không có dòng đó, hậu quả là trang sinh ra bị lỗi import và phải dán lỗi vào cho agent sửa. Thêm một câu "sau khi implement xong thì build để kiểm tra có lỗi phát sinh không" là agent tự chạy build, thấy lỗi và tự sửa.
- `$ARGUMENTS` nằm ở cuối cùng. Lý do ở phần kế tiếp.

**Bước 3.** Gõ `/fe` và kiểm tra lệnh `fe-implement` có hiện trong danh sách gợi ý không. Có hiện là đúng, không hiện là file đặt sai chỗ. Ở các bản Claude Code cũ, các bạn phải thoát Claude Code và mở lại thì nó mới nhận lệnh mới. Claude Code chạy được cả trong terminal lẫn trong panel của IDE, các bước giống nhau.

> **Lưu ý:** Tính đến tháng 11/2026, không bắt buộc phải khởi động lại. Claude Code theo dõi thư mục skills và tự nhận thay đổi ngay trong phiên; nếu lệnh mới chưa hiện, các bạn chạy `/reload-skills` để quét lại cả thư mục skills lẫn commands. Thoát rồi mở lại vẫn là cách chắc chắn nếu hai cách trên không được.

**Bước 4.** Chạy lệnh kèm yêu cầu:

```text
/fe-implement create view profile page
```

Agent đọc cấu trúc project, làm theo rule rồi sinh trang xem profile: phần thông tin profile, bio, vị trí, banner, avatar và danh sách bài đăng của người dùng.

**Bước 5.** Làm tiếp trong cùng context. Khi trang báo lỗi, các bạn chỉ cần dán lỗi vào (`error: ...`) và để agent sửa, không cần gọi lại `/fe-implement`. Command chỉ là một shortcut để nạp prompt, không phải thứ lúc nào cũng phải gọi.

Tương tự, khi làm tiếp trang edit profile, các bạn có thể gõ thẳng yêu cầu vì context đã có sẵn. Gọi lại command cũng được và có hai mặt:

| Gọi lại command trong cùng hội thoại | |
|---|---|
| Lợi | Nếu hội thoại đã dài và agent lỡ quên instruction của command, gọi lại sẽ nạp lại phần đó. |
| Hại | Agent thực hiện lại bước phân tích source code, nên hơi thừa. |

---

## Đặt argument ở cuối để tận dụng prompt caching

Một lời khuyên khi viết command: sắp xếp nội dung sao cho `$ARGUMENTS` **luôn nằm ở cuối cùng**.

Các bạn không cần lo AI hiểu sai vì vị trí. Model không quan tâm yêu cầu nằm trước hay sau phần hướng dẫn, trừ khi các bạn viết instruction dạng bước 1, 2, 3, 4 bắt buộc theo đúng thứ tự. Điều cần tránh là viết kiểu "implement cái này" trước rồi mới tới đoạn system prompt dài.

Lý do nằm ở **prompt caching**. Mỗi lần agent gọi model, nó gửi lại toàn bộ context từ đầu: định nghĩa tool, system prompt, rồi lịch sử hội thoại. Để khỏi xử lý lại từ đầu, nhà cung cấp lưu tạm (cache) phần đã xử lý ở lần gọi trước và so khớp **từ đầu trở xuống**. Khi phần đầu (prefix) của prompt không đổi giữa các lần gọi, phần đó được tính là cache hit. Nếu các bạn đưa phần động lên đầu, toàn bộ phần phía sau bị invalidate cache và bị tính như token mới.

```mermaid
flowchart TB
    subgraph A["Argument ở cuối"]
        direction LR
        A1["Phần hướng dẫn cố định<br/>(giống nhau mọi lần gọi)"] --> A2["$ARGUMENTS<br/>(thay đổi)"]
    end
    subgraph B["Argument ở đầu"]
        direction LR
        B1["$ARGUMENTS<br/>(thay đổi)"] --> B2["Phần hướng dẫn cố định"]
    end
    A --> RA["Phần cố định được cache hit, chỉ phần cuối là token mới"]
    B --> RB["Prefix đổi ngay từ đầu, toàn bộ phía sau bị tính là token mới"]
```

Các nhà cung cấp model thường tính hai mức giá cho input: token đã có trong cache và token không có trong cache. Token cache rẻ hơn rất nhiều, có nơi rẻ hơn tới 10 lần. Kinh nghiệm này mình rút ra từ thời làm việc trực tiếp với API của các model, nơi tỷ lệ cache hit ảnh hưởng thẳng đến chi phí.

Con số "10 lần" khớp với bảng giá của Anthropic: token đọc từ cache (cache read) được tính bằng 0,1 lần giá input thường. Với Sonnet 4.5, model dùng trong các demo của bài này, giá input là 3 USD cho một triệu token, còn cache read là 0,30 USD. Có hai chi tiết các bạn cần biết thêm:

- Lần đầu ghi vào cache (cache write) lại **đắt hơn** input thường: 1,25 lần với cache sống 5 phút. Cache chỉ có lời khi phần đó được đọc lại.
- Cache mặc định chỉ sống 5 phút, và mỗi lần được dùng lại thì được gia hạn. Để máy đó đi uống cà phê 10 phút rồi quay lại gõ tiếp, lượt kế tiếp phải ghi cache lại từ đầu.

Nếu các bạn dùng gói subscription thì có thể thắc mắc quan tâm chuyện này làm gì. Vẫn nên quan tâm, vì nó ảnh hưởng đến quota sử dụng của các bạn: tổ chức prompt tốt thì dùng được lâu hơn.

Điểm may mắn là trong môi trường dùng AI để code, đa số token đều cache hit, vì những file agent đọc đi đọc lại để hiểu project là nội dung khá tĩnh.

**Lợi ích thực tế lớn đến đâu?** Nguyên tắc "phần tĩnh đặt trước, phần động đặt sau" là đúng và rất đáng giữ thành thói quen, nhất là khi các bạn tự gọi API hoặc viết system prompt dài. Riêng với một custom command trong Claude Code thì mức lợi khá nhỏ, vì hai lý do. Thứ nhất, cache được dựng theo thứ tự định nghĩa tool, rồi system prompt, rồi các tin nhắn; phần nặng nhất và được cache nhiều nhất là tool, system prompt, `CLAUDE.md` và lịch sử hội thoại, tất cả đều đứng trước command của các bạn dù các bạn viết command thế nào. Thứ hai, model có ngưỡng tối thiểu mới cache được (1.024 token với Sonnet 4.5), mà một command như `fe-implement` chỉ dài vài chục token. Vì vậy các bạn hãy xem đây là thói quen tốt về cách tổ chức prompt, đừng kỳ vọng nó làm quota giảm thấy rõ. Thứ làm hỏng cache nặng hơn nhiều là những thay đổi ở đầu context giữa phiên, ví dụ bật tắt MCP server (làm đổi danh sách tool).

> **Lưu ý:** Tính đến tháng 11/2026, theo trang [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), hệ số cache write vẫn là 1,25 lần (5 phút) và 2 lần (1 giờ). Cache read mặc định vẫn là 0,1 lần, nhưng các model mới còn rẻ hơn: 0,05 lần với Opus 5.5 và Sonnet 5.5, tức rẻ hơn input thường 20 lần (Sonnet 5.5: input 2 USD, cache read 0,10 USD cho một triệu token). Ngưỡng tối thiểu để cache của các model mới nhất là 512 token.

---

## Quan sát agent để tối ưu context

Mình có một thói quen ("bệnh nghề nghiệp") là nhìn xem agent đang đọc gì, chạy gì, rồi tìm cách giảm lượng context nó tiêu thụ. Dưới đây là các kinh nghiệm rút ra từ thói quen đó.

### Đọc log làm việc của agent để biết nó thiếu thông tin gì

Khi làm trang edit profile, agent đi search các component input, đọc file input (104 dòng), file textarea (152 dòng), thậm chí đọc cả trang login. Thoạt nhìn thì đọc trang login là vô lý, nhưng thật ra nó đang tìm một mẫu form có sẵn để biết form trong project được dựng thế nào, style ra sao.

Bài học: lần sau nên có sẵn một chỗ (tài liệu hoặc rule) mô tả form và style form của project, để agent biết ngay mà không phải đi dò. Agent sẽ chạy nhanh hơn và tốt hơn.

### Hạn chế output của lệnh đổ vào context

- Nhấn `Ctrl+O` để mở rộng xem chi tiết output mà agent vừa nhận (ví dụ kết quả build), nhấn lại để thu gọn. Có lúc `Ctrl+O` vẫn chưa hiện hết nội dung, khi đó các bạn nhấn thêm `Ctrl+E`; theo tài liệu, `Ctrl+E` trong màn hình xem chi tiết hội thoại là phím bật tắt hiển thị toàn bộ nội dung (chỉ có ở kiểu hiển thị classic).
- Output của lệnh build, lint có thể rất dài và toàn bộ sẽ nằm trong context. Một cách xử lý là yêu cầu agent đẩy output ra file text, rồi chỉ dùng `tail` đọc 5 đến 10 dòng cuối để lấy trạng thái. Cách này hơi "micro-manage".
- Các model hiện tại đã tự biết làm việc này: ở dự án mẫu, agent tự chạy linter kèm `head -30` để chỉ lấy 30 dòng đầu. Các bạn có thể phối hợp thêm bằng rule để các lệnh không in quá nhiều ra terminal.

### Để agent dùng lệnh thay vì đọc lại cả file

Khi được yêu cầu kiểm tra lại các sơ đồ mermaid bị lỗi trong một file tài liệu dài, agent không mở file ra đọc lại mà dùng lệnh tìm kiếm để biết những dòng nào chứa mermaid. Dùng lệnh nhanh hơn và tốn ít context hơn nhiều so với đọc ngược cả file. Trước đây mình phải viết rule để ép AI dùng lệnh bash thay vì đọc file; đến cuối năm 2025, model đã đủ mạnh để tự làm vậy. Tương tự, khi cần xem một file dài, agent chỉ đọc 50 dòng đầu chứ không nạp cả file.

Nếu agent của các bạn chưa tự làm vậy, một dòng rule kiểu sau là đủ. Ví dụ:

```markdown
- Với file dài hơn vài trăm dòng, dùng lệnh tìm kiếm (grep) để định vị đoạn cần xem rồi chỉ đọc đoạn đó, không đọc lại cả file.
- Khi chạy build, lint, test: chỉ in phần lỗi hoặc vài chục dòng cuối, không in toàn bộ log ra terminal.
```

### Giảm kích thước ảnh chụp màn hình

Ảnh là input tốn token. Khi cần gửi ảnh cho agent (ví dụ chụp chỗ giao diện sai màu để nhờ sửa CSS):

- Thu nhỏ cửa sổ trình duyệt hoặc zoom nhỏ trang lại rồi mới chụp, và chỉ chụp vùng cần thiết.
- Hạn chế chụp toàn màn hình. Màn hình 4K cho ra ảnh rất lớn, tốn rất nhiều token input.
- Kỹ hơn nữa thì chụp xong mở công cụ sửa ảnh scale xuống. Ảnh chỉ cần đủ nhìn rõ.
- Có thể kéo thả ảnh vào Claude Code, hoặc lưu ảnh ra file rồi dùng `@` để trỏ tới. Nên đặt ảnh trong thư mục project, vì ảnh nằm ở vùng Claude Code không đọc được thì nó sẽ không lấy được file.

### Nhận xét về công cụ

Mình tự tin hơn khi làm việc với Claude Code, và dạo này ít dùng các công cụ khác như Cursor vì chúng bị hạn chế nhiều hơn. Theo cảm nhận của mình, cùng model Sonnet 4.5 nhưng chạy trên Claude Code cho chất lượng đầu ra tốt hơn trên Cursor khá nhiều, ước chừng gấp ba, gấp bốn lần. Đây là cảm nhận cá nhân vào cuối năm 2025 chứ không phải số đo, và cả hai công cụ đều đã thay đổi nhiều từ đó. Nếu các bạn đã có subscription thì nên dùng Claude Code luôn.

---

## Vì sao cần subagent

Hãy hình dung một task lớn. Ví dụ với bài toán product spec ở đầu bài: thiết kế một hệ thống quản lý spec thích nghi được với mọi loại sản phẩm, quản lý được đơn vị, phân nhóm, các attribute set dùng cho nhiều mục đích. Để làm được, agent phải tham khảo best practice của các hệ thống tương tự, cân nhắc yêu cầu hiện tại, rồi mới ra bản phân tích hệ thống và thiết kế database.

Tương tự với project mạng xã hội: frontend đã tương đối xong, giờ cần backend. Muốn viết backend thì phải có cấu trúc database phù hợp với frontend hiện tại và file kế hoạch, và phải theo một số best practice. Nếu phần xác thực không tự code mà dùng dịch vụ ngoài như Clerk, SuperTokens hay Keycloak thì agent lại phải đi nghiên cứu thêm.

Nếu làm tất cả những việc này trên **main agent** (agent chính các bạn đang trò chuyện), sẽ mất nhiều thời gian và rất nhiều token trong context chính:

- Agent đọc website, đọc tài liệu, mỗi lần hàng chục đến hàng trăm dòng, tất cả đổ vào context.
- Sau đó nó mới tổng hợp ra một file kết quả. Giả sử file đó khoảng 10k token. Thứ các bạn thật sự muốn main agent giữ chỉ là 10k token cuối cùng này, không phải toàn bộ quá trình nghiên cứu.
- Phần nghiên cứu còn lại trong context trở thành nhiễu. Có thể agent đã đọc phải những trang có nội dung sai. Khi làm tiếp, nó dễ thiếu chỗ trong context và không giữ được độ chính xác.

Vì vậy những việc như research một giải pháp nên được giao cho một **subagent**: agent con làm toàn bộ phần nghiên cứu trong context riêng, rồi chỉ bàn giao lại tài liệu cuối cùng.

```mermaid
flowchart LR
    subgraph M["Main agent (context chính)"]
        M1["Nhận yêu cầu"] --> M2["Giao việc research"]
        M4["Nhận kết quả bàn giao<br/>(khoảng 10k token)"] --> M5["Làm tiếp các bước sau"]
    end
    subgraph S["Subagent (context riêng)"]
        S1["Đọc website"] --> S2["Đọc tài liệu"] --> S3["Phân tích source code"] --> S4["Tổng hợp tài liệu"]
    end
    M2 --> S1
    S4 --> M4
```

---

## Demo: lập kế hoạch backend khi chưa có subagent

Để thấy vấn đề, các bạn cho main agent tự làm một task lập kế hoạch, chưa dùng subagent.

**Bước 1.** Gõ `/clear` để bắt đầu context sạch.

**Bước 2.** Nhập prompt. Prompt mẫu:

```text
Based on the social plan and the current frontend implementation,
design the system and the backend.
Put your plan into a doc. The plan should have:
- Intro
- Overview diagram (use mermaid)
- Database: SQL + ER diagram, tables
- API list
Research event-driven architecture to use for cases like:
user likes a post, user comments on a post.
Do not write any code in the plan.
```

Prompt này chỉ yêu cầu lập kế hoạch, chưa cho implement, và dặn rõ không đưa code vào plan. Dòng yêu cầu research event-driven architecture được thêm vào có chủ ý: nếu không có nó, agent tự phân tích được hết bằng kiến thức sẵn có và các bạn sẽ không thấy context phình ra thế nào. Một prompt dài và có khả năng dùng lại như thế này cũng là ứng viên tốt để gom thành command: lần sau chỉ cần gõ phần yêu cầu thay đổi.

**Bước 3.** Quan sát. Agent đọc lại plan, đọc code frontend, mỗi lần vài chục đến cả trăm dòng. Rồi nó viết ra một file thiết kế backend dài (khoảng 2.000 dòng) gồm kiến trúc tổng thể, các bảng, ER diagram, các flow. Tất cả những gì nó đọc và viết đều nằm trong context chính. Kiểm tra mức sử dụng lúc này sẽ thấy: tính từ đầu phiên làm việc mới chạy "nhẹ nhẹ" mà đã hết khoảng 7% hạn mức của cửa sổ 5 giờ.

Vài ghi nhận trong lúc chạy:

- Khi lập plan, mình thường thêm từ khoá yêu cầu model suy nghĩ kỹ hơn; prompt trên thiếu từ khoá đó. Ở các bản Claude Code cũ, từ khoá này là `think`.
- Prompt trên cũng không kèm link website tài liệu để ép agent lên đó lấy thông tin, nên agent dùng kiến thức sẵn có của model. Với Sonnet 4.5 thì vẫn ổn vì model đã biết các chủ đề này. Nếu các bạn yêu cầu agent lên trang tài liệu kiểm tra bản mới nhất trước khi làm, nó sẽ làm, và lượng nội dung đọc về sẽ còn lớn hơn nữa.
- Dù chưa có system prompt chuyên biệt nào về thiết kế hệ thống, agent vẫn ra được tài liệu đầy đủ.
- Bản plan dùng UUID v4 làm khoá chính cho các bảng. Mình thấy chỗ này "hơi cấn" và muốn đổi sang ID tự tăng hoặc UUID v7, nhưng trong demo này để nguyên cho gọn. Lý do thường gặp là UUID v4 hoàn toàn ngẫu nhiên nên làm index của khoá chính bị phân mảnh khi bảng lớn, còn UUID v7 có phần đầu tăng theo thời gian nên chèn vào index thuận hơn.

> **Lưu ý:** Từ `think` chỉ có tác dụng ở các bản Claude Code cũ, nơi từ này làm model suy nghĩ kỹ hơn. Tính đến tháng 11/2026, theo tài liệu, chỉ còn từ khoá `ultrathink` có tác dụng này (yêu cầu suy luận sâu hơn cho đúng lượt đó); các cụm khác như "think hard" được coi là chữ bình thường. Muốn chỉnh mức suy luận cho cả phiên, các bạn dùng lệnh `/effort` (các mức `low`, `medium`, `high`, `xhigh`, `max`, tuỳ model).

**Bước 4.** Review tài liệu và bắt lỗi. Các sơ đồ mermaid ban đầu không render được, các bạn yêu cầu agent kiểm tra lại. Phần kiến trúc agent đề xuất dùng Redis Streams làm message broker, có notification worker và WebSocket gateway cho real-time.

Ở đây có một lỗi thiết kế điển hình mà AI hay mắc: trong flow "like bài viết", agent cho API đẩy sang broker một message đặt tên theo kiểu sự việc đã xảy ra, trong khi lúc đó việc like chưa được xử lý. Cách đúng là phân biệt command và event:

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

Event chỉ được bắn sau khi hành động đã diễn ra xong. Thứ gửi đi trước đó là command.

**Bước 5.** Đơn giản hoá. Vì event-driven với broker ngoài sẽ tốn nhiều thời gian implement, các bạn yêu cầu agent bỏ phần kiến trúc đó và giữ cho đơn giản: dùng event emitter có sẵn trong NestJS thay cho message broker bên ngoài. Bản plan sửa lại gọn hơn nhiều, gồm các module và Redis dùng làm cache.

Toàn bộ quá trình trên diễn ra trong context chính. Đây chính là loại việc nên giao cho subagent.

---

## Đặc điểm của subagent

| Đặc điểm | Giải thích |
|---|---|
| Nhiệm vụ chuyên trách | Mỗi subagent tập trung vào một lĩnh vực nó làm giỏi. Ví dụ một subagent chuyên vẽ diagram bằng PlantUML hoặc mermaid, có quy định sẵn về màu sắc và chuẩn trình bày. |
| Context window riêng | Subagent tách biệt hoàn toàn khỏi main agent, chạy trong "vùng trời riêng" và không ảnh hưởng đến context chính. Nhờ vậy các bạn offload được việc sang cho nó. |
| Tool được cấu hình riêng | Mỗi subagent chỉ được dùng một số tool, lệnh nhất định, không cần đầy đủ như main agent. |
| System prompt riêng | Mỗi agent có system prompt của nó, và subagent cũng vậy. |

**Điểm yếu phải chấp nhận:** tổng lượng token sử dụng tăng lên. Lượng token subagent tiêu thụ không biến mất, các bạn vẫn phải trả. Cái được là phần đó được tách ra khỏi context của main agent.

Một cách hình dung: main agent giống trưởng nhóm, subagent giống một chuyên viên được giao một việc trọn gói. Chuyên viên tự đọc tài liệu, tự thử, rồi nộp một bản báo cáo. Trưởng nhóm chỉ đọc bản báo cáo, không đọc hàng trăm trang chuyên viên đã lật qua. Cũng vì vậy, subagent **không thấy** hội thoại giữa các bạn với main agent: thứ duy nhất nó nhận được là lời giao việc do main agent viết. Giao việc mơ hồ thì kết quả mơ hồ, giống hệt khi giao việc cho người.

Ba câu hỏi giúp các bạn quyết định có nên giao một việc cho subagent hay không:

| Câu hỏi | Nếu "có" |
|---|---|
| Việc này có phải đọc rất nhiều (web, tài liệu, nhiều file) để rồi chỉ cần giữ lại một bản kết luận ngắn không? | Hợp với subagent. |
| Việc này có tách bạch được, giao trọn gói mà không cần hỏi qua hỏi lại không? | Hợp với subagent. |
| Bước kế tiếp có cần chính những chi tiết đã đọc (ví dụ đọc code xong sửa ngay code đó) không? | Nên để main agent tự làm. |

---

## Demo: tạo và chạy subagent code-reviewer

### Hai cách tạo subagent

**Cách 1: dùng lệnh `/agents`.** Đây là lệnh built-in của Claude Code. Ở các bản cũ, các bạn chạy lệnh, chọn tạo agent mới, rồi chọn lần lượt:

- Vị trí lưu: **project** (nằm trong thư mục `.claude/agents` của project) hoặc ở ngoài project, dành cho các subagent các bạn muốn dùng chung cho mọi project.
- Cách tạo: để Claude sinh từ một đoạn prompt mô tả (nhanh hơn, nên dùng), hoặc tự định nghĩa bằng tay.

**Cách 2: tạo file thủ công**, giống như tạo command. Trong thư mục `.claude` tạo thư mục `agents`, mỗi file `.md` là một subagent.

```text
.claude/
├── commands/
│   └── fe-implement.md
└── agents/
    └── code-reviewer.md
```

Subagent dùng chung cho mọi project thì đặt ở `~/.claude/agents`. Khi hai nơi có subagent trùng tên, bản trong project được ưu tiên.

> **Lưu ý:** Tính đến tháng 11/2026, lệnh `/agents` đã đổi vai trò. Theo tài liệu, từ sau bản v2.1.197 nó không còn mở giao diện tạo subagent từng bước như mô tả ở cách 1 nữa, mà chỉ in lời nhắc: hãy nhờ Claude tạo giúp (mô tả subagent các bạn muốn, Claude tự viết file), hoặc tự sửa file trong `.claude/agents/` và `~/.claude/agents/`. Cách 2 (tạo file thủ công) vẫn dùng được đúng như trên.

### Các bước trong demo

Demo này dùng cách 2, lấy một subagent có sẵn từ một repo tổng hợp subagent cho Claude Code trên GitHub. Repo này gom subagent theo nhóm, ví dụ nhóm phát triển cốt lõi (frontend developer, fullstack developer, microservice architect, mobile developer…) và nhóm chất lượng, bảo mật (trong đó có code reviewer).

**Bước 1.** Mở file của subagent code reviewer trên GitHub, bấm nút **Raw** rồi copy toàn bộ nội dung. File này chính là định dạng của một subagent: phần header ở trên, phần system prompt ở dưới.

**Bước 2.** Tạo file `.claude/agents/code-reviewer.md` và dán nội dung vào. Cấu trúc file:

```markdown
---
name: code-reviewer
description: (mô tả subagent làm gì và khi nào nên được gọi)
tools: (danh sách tool subagent được dùng)
color: orange
---

(System prompt của subagent: vai trò, các bước làm việc,
checklist về code quality, security, performance, maintainability,
yêu cầu đưa ra feedback cụ thể và làm được ngay...)
```

File trong repo đó khá dài. Để các bạn thấy một subagent tối thiểu trông ra sao, đây là ví dụ `code-reviewer` trong [tài liệu chính thức của Claude Code](https://code.claude.com/docs/en/sub-agents):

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

Chỉ có `name` và `description` là bắt buộc. `tools` là danh sách tên tool viết đúng như Claude Code đặt (`Read`, `Grep`, `Glob`, `Bash`, `Edit`, `Write`…), cách nhau bằng dấu phẩy; bỏ trống thì subagent được dùng mọi tool. Ở ví dụ trên subagent chỉ có tool đọc và tìm kiếm, nên nó review được mà không thể sửa code. `model` nhận alias (`sonnet`, `opus`, `haiku`, `fable`), model ID đầy đủ hoặc `inherit`. `color` nhận một trong các giá trị `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, `cyan`.

**Bước 3.** Chỉnh lại header:

- `tools`: bản gốc khai báo cả một số công cụ phân tích code bên ngoài, nhiều khả năng là các MCP phải cài thêm mới dùng được. Để đơn giản, các bạn xoá bớt hai công cụ đó.
- `color`: màu hiển thị khi subagent chạy, ở đây đặt là `orange`.
- `model`: không cần khai báo. Mặc định subagent dùng luôn model của phiên chính.

**Bước 4.** Nạp subagent mới. Ở các bản Claude Code cũ (cuối năm 2025) không có lệnh reload, nên các bạn phải thoát Claude Code và mở lại, rồi chạy `/agents` để kiểm tra: danh sách hiện `code-reviewer` cùng các agent built-in như general-purpose, statusline-setup, output-style-setup.

> **Lưu ý:** Tính đến tháng 11/2026, theo tài liệu, Claude Code theo dõi `.claude/agents/` và `~/.claude/agents/`: file mới thêm hoặc vừa sửa được nhận trong vài giây, lần giao việc kế tiếp là dùng được, không cần khởi động lại. Tài liệu chỉ khuyên khởi động lại khi Claude không tìm thấy subagent mới. Danh sách subagent built-in hiện gồm `Explore` (chỉ đọc, chuyên tìm và phân tích code), `Plan` (dùng trong plan mode), `general-purpose`, `claude`, `statusline-setup`, `claude-code-guide` và `web-fetch`; `output-style-setup` không còn trong danh sách.

**Bước 5.** Gọi subagent. Có hai cách:

| Cách gọi | Làm thế nào |
|---|---|
| Gọi thẳng tên | Nói rõ trong prompt là dùng subagent nào để làm gì. Đây là cách đơn giản nhất. |
| Để Claude tự chọn | Viết phần `description` của subagent mô tả rõ khi nào thì phù hợp để gọi nó. Claude Code dựa vào đó để tự triệu hồi. |

Ngoài ra còn cách thứ ba: gõ `@` rồi chọn subagent trong danh sách gợi ý (hoặc gõ `@agent-code-reviewer`), cách này đảm bảo đúng subagent đó được gọi.

Prompt mẫu:

```text
Use the code-reviewer subagent to analyze the frontend project,
summarize critical issues, and hand off to the main agent to create a document.
```

Nên ghi đúng tên subagent. Sai một chút Claude Code vẫn tự hiểu, nhưng ghi đúng thì chắc chắn hơn. Vế cuối của prompt (hand off để main agent tạo tài liệu) được thêm vào có chủ ý, để main agent cũng có việc làm sau khi subagent xong. Phần sau sẽ giải thích lý do.

**Bước 6.** Quan sát. Subagent khởi động với màu cam. Mọi thao tác đọc file, chạy tool hiển thị bên dưới đều do subagent thực hiện và tính vào context của nó, không ăn vào context của main agent. Tổng token của tài khoản thì vẫn tăng.

Kết quả của một lượt chạy trên dự án mẫu: subagent dùng 48 lượt tool, khoảng 62.000 token, chạy hơn 2 phút. Project còn nhỏ nên con số này tương đối ít; với project lớn sẽ nhiều hơn hẳn. Sau đó subagent hand-off, main agent chỉ xử lý thêm khoảng một nghìn token để ghi kết quả ra file.

**Bước 7.** Đọc báo cáo. Main agent tạo một file code review report gồm các vấn đề theo từng hạng mục, chỉ rõ file và dòng, kèm bảng điểm:

| Hạng mục | Điểm | Ghi chú |
|---|---|---|
| Type safety | 95 | Không dùng `any` |
| Security | 65 | Có vấn đề về cách lưu token |
| Performance | 70 | Thiếu memoization |
| Accessibility | 72 | |
| Testing | Chưa có | Chưa có test nào được triển khai |
| Documentation | 75 | Mới chỉ có inline comment |

Các bạn cầm file này, yêu cầu main agent tạo task rồi sửa lần lượt là xong.

### Nhận xét về subagent code review

Mình ít dùng subagent code review vì mỗi lần chạy tốn nhiều token: nó nạp và kiểm tra gần như toàn bộ code. Khi dùng, mình thường cho nó review từng phần chứ không cả project. Với project lớn, hoặc khi nối nhiều subagent kiểu plan rồi implement, một lượt chạy có thể kéo dài nửa tiếng đến cả tiếng.

---

## Hand-off giữa subagent và main agent

Nhiều người rất thích subagent và dựng cả một workflow gồm toàn subagent chạy nối đuôi nhau, mỗi con một màu. Làm vậy được, nhưng các bạn cần nhớ vấn đề cố hữu của subagent:

- Vì context bị tách ra, **main agent không biết subagent đã làm gì bên trong**.
- Main agent thiếu thông tin, nên đôi khi làm lại những bước subagent đã làm rồi. Kết quả là tốn thêm token.

```mermaid
flowchart LR
    S["Subagent làm việc<br/>trong context riêng"] --> H{"Hand-off về main agent"}
    H -->|"Đầy đủ, rõ ràng"| OK["Main agent làm tiếp<br/>đúng việc"]
    H -->|"Sơ sài"| BAD["Main agent thiếu thông tin<br/>làm lại bước đã làm, tốn thêm token"]
```

Hai lưu ý khi thiết kế:

1. **Chỉnh phần hand-off cho đầy đủ và rõ ràng.** Phần subagent báo cáo ngược về main agent phải đủ để main agent làm tiếp nhiệm vụ. Nếu không, agent bên ngoài không biết gì cả.
2. **Main agent vẫn là một agent, nên nó cần có task để làm.** Nếu subagent làm hết mọi thứ và trả về kết quả cuối, main agent không còn gì để làm, nó bị nghẽn thông tin và không biết làm gì tiếp.

Cách làm cụ thể nhất là viết yêu cầu hand-off ngay trong system prompt của subagent, để lần nào nó cũng báo cáo theo cùng một khuôn. Ví dụ một đoạn các bạn có thể thêm vào cuối file `code-reviewer.md`:

```markdown
## Hand-off

When you finish, reply to the main agent with:
1. What you reviewed (folders, number of files) and what you skipped.
2. Critical issues, each with file path, line number, and a one-line reason.
3. Commands you already ran and their results (build, lint, test).
4. Suggested next steps for the main agent, in priority order.
Do not paste full file contents. Keep the report under 300 lines.
```

Mục 1 và mục 3 chính là thứ giúp main agent khỏi làm lại việc đã làm; mục 4 cho nó việc để làm tiếp. Giới hạn độ dài ở dòng cuối giữ cho bản bàn giao không biến thành một cục context mới.

> **Lưu ý:** Tính đến tháng 11/2026, subagent làm được nhiều hơn những gì mô tả ở trên. Theo trang [Create custom subagents](https://code.claude.com/docs/en/sub-agents): một subagent có thể tự gọi subagent khác (mặc định tối đa ba tầng dưới hội thoại chính); có thể chạy nền trong lúc các bạn làm việc tiếp; header có thêm nhiều trường như `skills` (nạp sẵn skill), `mcpServers`, `permissionMode`, `maxTurns`, `memory`, `isolation: worktree` (chạy trong một git worktree tạm). Một skill cũng có thể tự chạy trong context riêng bằng cách khai báo `context: fork` trong header, tức kết hợp luôn hai ý của bài này: command và subagent. Vấn đề hand-off nêu trên thì vẫn nguyên.

---

## Spec Kit và spec-driven development

**Spec Kit** là một bộ công cụ do GitHub công bố. Các kỹ sư ở GitHub cũng dùng AI và chia sẻ lại cách làm của họ. Triết lý của nó là **spec-driven development**: spec có trước, mọi thứ quy về spec, AI sinh code dựa trên spec, và khi spec đổi thì AI đổi code theo.

Các bạn cần nhớ: Spec Kit **không phải là agent, cũng không phải là AI**. Nó chỉ là một bộ file prompt, cộng với công cụ tự động cài các file đó thành command cho AI coding agent các bạn đang dùng. Cuối năm 2025, danh sách hỗ trợ gồm Claude Code, GitHub Copilot, Gemini CLI, Cursor, opencode, Windsurf, Kilo Code, Codex và một số công cụ khác.

### Cài đặt

Spec Kit được cài và chạy qua công cụ dòng lệnh viết bằng Python. Ở các bản cuối năm 2025, lệnh `init` nhận các tham số:

| Tham số | Ý nghĩa |
|---|---|
| `--ai claude` | Chọn agent đang dùng. Dùng công cụ nào thì ghi công cụ đó. |
| `--here` | Khởi tạo ngay trong thư mục hiện tại. Mặc định Spec Kit tạo một thư mục mới. |

Sau khi init với `--ai claude`, các command được tạo sẵn trong thư mục command của Claude Code.

Tính đến tháng 11/2026, cú pháp đã đổi. Các lệnh dưới đây theo tài liệu hiện tại của Spec Kit. Các bạn cần Python 3.11 trở lên và công cụ `uv`:

```bash
# Cài công cụ dòng lệnh specify
uv tool install specify-cli

# Tạo project mới kèm bộ lệnh cho Claude Code
specify init my-project --integration claude

# Hoặc khởi tạo ngay trong thư mục project đang có (chạy ở thư mục gốc của repo)
specify init --here --force --integration claude
```

`--force` cho phép khởi tạo trong thư mục đã có file và có thể ghi đè các file trùng đường dẫn, nên các bạn hãy commit code trước khi chạy.

> **Lưu ý:** Tính đến tháng 11/2026, có ba điểm đã đổi so với cuối năm 2025, theo [README](https://github.com/github/spec-kit) và [trang tích hợp](https://github.github.io/spec-kit/integrations/index.html) của Spec Kit:
>
> - Tham số chọn agent trong tài liệu hiện là `--integration <key>` thay cho `--ai`. Tài liệu không còn nhắc `--ai`, nên các bạn đừng mặc định nó còn chạy.
> - Với Claude Code, Spec Kit cài thành **skills** tại `.claude/skills/speckit-<lệnh>/SKILL.md` và gọi bằng dấu gạch ngang: `/speckit-constitution`, `/speckit-specify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-implement`. Cuối năm 2025, các lệnh này là command và được gọi theo dạng có dấu chấm (`/speckit.specify`). Quy trình có thêm bước `/speckit-converge` sau implement, lặp tới khi nó báo `Converged`.
> - Danh sách tích hợp đã lên tới hơn 40 công cụ (Claude Code, GitHub Copilot, Gemini CLI, Cursor, Codex CLI, opencode, Kilo Code, Cline, Qwen Code, Zed…). Windsurf không còn thấy trong danh sách này.

### Quy trình làm việc

```mermaid
flowchart LR
    C["Constitution<br/>(nguyên tắc chung của dự án)"] --> S["Specify<br/>(what và why, không có tech stack)"]
    S --> P["Plan<br/>(cung cấp tech stack và ràng buộc kỹ thuật)"]
    P --> T["Tasks<br/>(break down thành task)"]
    T --> I["Implement"]
```

1. **Constitution.** Xác định context đầu vào: các nguyên tắc (principle) chung của dự án.
2. **Specify.** Dùng lệnh specify của Spec Kit để mô tả ứng dụng. Ví dụ trong tài liệu: xây một ứng dụng giúp tổ chức ảnh vào các album riêng biệt; album được nhóm theo ngày và sắp xếp lại bằng kéo thả trên trang chính; album không bao giờ lồng trong album khác. Lưu ý quan trọng: ở bước này chỉ có **what** và **why**, tuyệt đối không đưa tech stack vào. Kết quả giống một tài liệu yêu cầu viết bằng ngôn ngữ nghiệp vụ: ứng dụng là gì, có những chức năng chính nào, nên tập trung vào đâu.
3. **Plan.** Lúc này mới cung cấp tech stack. Ví dụ: ứng dụng dùng Vite với số lượng thư viện tối thiểu; dùng HTML, CSS, JavaScript thuần; ảnh không upload đi đâu cả, metadata lưu trong database cục bộ.
4. **Tasks.** Từ plan, break down thành các task.
5. **Implement.** Cho agent thực hiện.

### Bên trong Spec Kit có gì

Mở thư mục template của repo, các bạn sẽ thấy đúng những thứ đã học ở đầu bài:

- Các file command, ví dụ command plan, có phần nhận user input qua `$ARGUMENTS` và một outline các bước phải làm.
- Bước nạp context: command yêu cầu agent đọc file constitution (nằm trong thư mục memory) trước khi làm.
- Một số script shell mà các command sử dụng.
- Template của file constitution.

Chỉ có vậy. Theo đánh giá của mình, cách tiếp cận của Spec Kit đơn giản và hiệu quả, không rườm rà như system prompt của nhiều bộ agent hay BMAD method. Bài này không demo Spec Kit; các bạn có thể tự thử với Claude Code, rất dễ, và xem phần demo ở [bài tiếp theo](09-tong-ket-khoa-hoc.md).

Để thấy sự khác nhau giữa specify và plan, các bạn thử áp vào project mạng xã hội của khoá học. Câu cho bước specify chỉ nói nghiệp vụ: "Người dùng đăng bài viết kèm ảnh, người khác like và comment được, chủ bài viết nhận thông báo khi có tương tác." Câu cho bước plan mới nói công nghệ: "Backend dùng NestJS và MySQL, frontend đã có sẵn trong thư mục `frontend`, thông báo dùng event emitter có sẵn của NestJS." Tách như vậy thì khi đổi công nghệ, các bạn chỉ làm lại từ bước plan, còn spec giữ nguyên.

---

## Hooks và các tính năng khác

Claude Code còn một số tính năng nữa như hooks, headless mode, output style. Các bạn có thể tự xem thêm. Theo kinh nghiệm của mình, quan trọng nhất vẫn là subagent và command; hooks thì phần lớn các bạn sẽ chưa cần dùng tới vì nó khá "hardcore".

### Hook là gì

Hook giống khái niệm hook trong lập trình: trong lúc agent chạy, có những sự kiện xảy ra, và các bạn gắn một đoạn script vào sự kiện để nó tự động chạy. Hook viết được bằng bash, Python hoặc bất kỳ thứ gì chạy được.

| Sự kiện | Thời điểm chạy |
|---|---|
| PreToolUse | Trước khi agent dùng một tool |
| PostToolUse | Sau khi agent dùng một tool |
| UserPromptSubmit | Khi người dùng gửi một prompt |
| Notification | Khi Claude Code gửi thông báo, ví dụ báo đã làm xong sau một lượt chạy dài |
| Stop | Khi agent dừng |
| SubagentStop | Khi subagent dừng |
| PreCompact | Trước khi chạy compact |
| SessionStart | Khi phiên bắt đầu |

Mỗi hook có một **matcher** để lọc tool. Ví dụ matcher là `Bash` thì hook tác động lên mọi lệnh bash; matcher gồm các tool sửa file (Edit, MultiEdit, Write) thì hook chạy khi agent sửa file; matcher để trống thì hook chạy cho mọi trường hợp (thường dùng với Notification).

> **Lưu ý:** Tính đến tháng 11/2026, danh sách sự kiện đã dài hơn nhiều. Ngoài tám sự kiện trên, tài liệu còn có `SessionEnd`, `SubagentStart`, `PostToolUseFailure`, `PermissionRequest`, `PostCompact`, `FileChanged`, `InstructionsLoaded` và nhiều sự kiện khác; các bạn xem bảng đầy đủ ở [Automate actions with hooks](https://code.claude.com/docs/en/hooks-guide). Tool `MultiEdit` không còn trong danh sách tool của Claude Code, nên matcher cho việc sửa file trong tài liệu hiện là `Edit|Write`. Ngoài hook chạy lệnh shell (`"type": "command"`), còn có các kiểu `http`, `mcp_tool`, `prompt` và `agent`.

### Cấu hình một hook

Phần này dùng các ví dụ từ [tài liệu chính thức](https://code.claude.com/docs/en/hooks-guide) để các bạn thấy hook thật trông ra sao.

Hook được khai báo trong file settings, dưới khoá `hooks`. Đặt ở `~/.claude/settings.json` thì áp dụng cho mọi project của các bạn; đặt ở `.claude/settings.json` thì áp dụng cho một project và commit được cho cả nhóm; `.claude/settings.local.json` là bản riêng của các bạn trong project đó. Ví dụ dưới đây (theo tài liệu) tự chạy Prettier lên mỗi file ngay sau khi agent sửa:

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

Cách đọc cấu hình này: tên sự kiện (`PostToolUse`) là khoá; bên trong là danh sách các nhóm, mỗi nhóm gồm một `matcher` và danh sách lệnh sẽ chạy. Khi sự kiện xảy ra, Claude Code đưa thông tin về sự kiện cho lệnh của các bạn dưới dạng JSON qua stdin. Với một hook PreToolUse trên tool Bash, JSON đó có dạng:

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

Đây chính là "các tham số của tool" mà hook nhận được. Lệnh `jq` trong ví dụ Prettier dùng để rút đường dẫn file ra khỏi JSON này. Script báo kết quả lại bằng exit code: thoát với mã 0 nghĩa là không ý kiến, mọi thứ chạy tiếp; thoát với mã 2 nghĩa là **chặn** hành động, và nội dung script in ra stderr được gửi cho Claude làm phản hồi để nó đổi cách làm.

Sau khi thêm hook, các bạn gõ `/hooks` trong Claude Code để xem hook đã được nhận chưa. Sửa file settings trong lúc Claude Code đang chạy thì thay đổi thường được nhận tự động.

### Các ví dụ trong tài liệu

- **Ghi log lệnh bash.** Hook với matcher `Bash` ghi lại mọi lệnh agent chạy vào một file log. Trong tài liệu hiện tại, lệnh của hook này là `jq -r .tool_input.command >> ~/.claude/bash.log`, đặt ở sự kiện PreToolUse.
- **Format Markdown.** Một script Python chạy sau khi agent sửa file Markdown: tự phát hiện ngôn ngữ lập trình và bổ sung language tag cho các code block chưa khai báo ngôn ngữ.
- **Notification.** Hook chạy khi Claude Code phát thông báo, để các bạn tự gửi thông báo theo cách riêng. Đây là hook hữu ích nhất với người mới: các bạn giao việc rồi chuyển sang cửa sổ khác, khi Claude cần hỏi hoặc xin quyền thì máy báo. Tài liệu cho ví dụ trên macOS dùng lệnh `osascript -e 'display notification "Claude Code needs your attention" with title "Claude Code"'`, khai báo dưới sự kiện `Notification` với matcher để trống; lệnh tương ứng cho Linux và Windows có trong cùng trang.
- **Chặn sửa file nhạy cảm.** Hook PreToolUse với matcher `Edit|Write` gọi một script kiểm tra đường dẫn file; nếu file thuộc danh sách cần bảo vệ (`.env`, `package-lock.json`, thư mục `.git/`) thì script thoát với mã 2 để chặn.

### Ý tưởng dùng hook để tiết kiệm token

Giả sử các bạn bắt agent ghi log lại các vấn đề mỗi khi implement xong một task. Việc đó tốn token vì model chính phải sinh ra nội dung file log. Một ý tưởng để khỏi tốn là viết hook ở sự kiện PreToolUse: khi thấy agent chuẩn bị gọi tool ghi file và file đó là file log (hook nhận được các tham số của tool), hook chuyển hướng việc này sang một model khác, ví dụ Gemini, thay vì để model chính làm.

Nếu thử làm theo ý tưởng này, các bạn cần lưu ý một điểm kỹ thuật: PreToolUse chạy **sau khi** model chính đã sinh xong lời gọi tool, mà với tool ghi file thì tham số của lời gọi đã chứa toàn bộ nội dung file. Nghĩa là lúc hook kịp chặn, số token output cho nội dung log đã tốn rồi. Muốn thật sự tiết kiệm, đừng yêu cầu model chính viết log nữa; thay vào đó gắn hook vào sự kiện Stop (agent vừa trả lời xong) để chạy một script tự gom thông tin, ví dụ lấy `git diff` rồi gọi một model rẻ hơn viết log.

---

## Demo: sinh backend NestJS cho mạng xã hội

Ở demo cuối này, các bạn cho Claude Code implement backend dựa trên file thiết kế đã lập ở demo trước. Lần này không dùng subagent vì không cần thiết.

**Bước 1.** Gõ `/clear`, rồi nhập prompt. Prompt mẫu:

```text
Follow the backend system design doc to implement the backend
in a new folder named `backend`. Do it step by step.
```

Đây là một lệnh rất lớn. Bình thường mình sẽ break ra thành nhiều phần để làm chứ không giao nguyên cả cục như vậy; ở đây làm thế để demo cho nhanh. Các model đời trước gặp lệnh lớn cỡ này là "gãy", không kiểm soát nổi.

**Bước 2.** Sửa ngay khi agent đi sai. Agent chạy `npx`, trong khi project dùng pnpm. Các bạn dừng nó lại và nhắc dùng `pnpm` và `pnpx`. Agent không tự biết điều này nếu các bạn chưa viết vào rule.

**Bước 3.** Chuẩn bị database. Tạo một database MySQL mới ở local cho project. Đưa cho agent thông tin kết nối qua file `.env` (host `localhost`, cổng 3306, user, mật khẩu, tên database). Vì đây là database local dùng để thử, các bạn có thể đưa thẳng thông tin kết nối cho agent tự xử lý.

**Bước 4.** Gắn MCP server của MySQL. Sau khi khai báo MCP, gõ `/mcp` để xem server đã kết nối chưa. Nếu chưa thấy (các bản Claude Code cũ luôn như vậy), các bạn thoát Claude Code và mở lại để nạp MCP, rồi dùng `/resume` để chọn và tiếp tục đúng hội thoại đang làm dở.

**Bước 5.** Cho agent tạo bảng và hoàn thiện. Lượt sinh code đầu tiên mới có controller, entity, config (database, Redis), event listener, chưa có tầng repository. Prompt tiếp theo:

```text
Use the local MySQL MCP to create the tables,
then implement the repositories with TypeORM.
When finished, build and run the server.
```

Agent lần lượt tạo các bảng (user, post, like, comment, refresh token…) qua MCP. Các bạn nhấn `Ctrl+T` để xem todo list của agent và kiểm tra nó đã làm đủ chưa, `Ctrl+O` để xem chi tiết từng bước.

Trong demo, agent chạy thẳng các lệnh tạo bảng qua MCP mà không dừng lại hỏi, và chính mình cũng hơi bất ngờ. Với database local dùng để thử thì không sao. Bài học rút ra cho các bạn: một MCP server có quyền ghi vào database nghĩa là agent chạy được cả lệnh tạo, sửa, xoá bảng. Chỉ nối nó với database local hoặc database thử nghiệm, dùng tài khoản database có quyền hạn chế, và đừng bao giờ đưa thông tin kết nối production cho agent.

**Bước 6.** Xử lý lỗi khi chạy. Agent build, gặp khá nhiều lỗi và tự sửa dần. Khi server báo không kết nối được Redis ở cổng 6379, các bạn trả lời rằng Redis chưa chạy nhưng là tuỳ chọn, cứ tiếp tục. Cuối cùng agent health check được server ở `localhost:3000`.

**Bước 7.** Dọn background task. Khi agent chạy server, nó tạo các background task. Để xem và tắt: nhấn mũi tên xuống để chuyển tới dòng background task, nhấn Enter để vào danh sách, chọn task rồi nhấn `k` để kill, nhấn `Esc` để thoát. Các bạn nên kiểm tra xem còn bao nhiêu process đang chạy và tắt những cái không dùng nữa.

> **Lưu ý:** Phím tắt trong danh sách này có thể khác giữa các phiên bản. Tính đến tháng 11/2026, cách không phụ thuộc phím tắt là gõ lệnh `/tasks` (tên cũ `/bashes` vẫn dùng được) để xem và dừng các việc đang chạy nền trong phiên, gồm cả shell lẫn subagent. Theo tài liệu, background task cũng tự được dọn khi các bạn thoát Claude Code.

### Review nhanh kết quả

- Vì không đưa file kiến trúc backend đã chuẩn bị từ trước, agent không tuân theo kiến trúc mong muốn. May là NestJS có cấu trúc khá chặt nên kết quả vẫn chấp nhận được.
- Agent gắn thẳng các decorator của TypeORM lên entity nghiệp vụ. Xét về kiến trúc đây là một lỗi: entity thuộc tầng business không nên biết gì về tầng hạ tầng. Tuy vậy đó là cách implement nhanh nhất, và với một demo nhanh thì không sao.
- Khi gặp lỗi kiểu dữ liệu, agent hay có xu hướng dùng `any` cho qua. Chỗ nào cần kiểu rõ ràng thì các bạn nên để ý và yêu cầu nó khai báo đúng.

### Các bước tiếp theo

Demo dừng ở đây. Hướng làm tiếp cho các bạn:

1. Yêu cầu agent đọc mock data bên frontend rồi đổ vào database làm dữ liệu ban đầu.
2. Yêu cầu backend mô tả API theo chuẩn OpenAPI để có trang Swagger.
3. Tích hợp frontend với backend. Khi đó agent làm frontend chỉ cần đọc Swagger là đủ, không phải lội vào source code backend để tìm hiểu API.

Làm xong ba bước này, các bạn có một trang mạng xã hội cơ bản với tương đối đầy đủ chức năng cần thiết.

---

## Lỗi thường gặp và mẹo

- **Gõ lệnh mà không thấy command mới.** Kiểm tra file có nằm đúng trong `.claude/commands` và có đuôi `.md` không, rồi chạy `/reload-skills` (bản mới) hoặc thoát Claude Code và mở lại. Khi gõ `/` kèm vài chữ đầu, lệnh phải hiện trong danh sách gợi ý.
- **Ghi tên model tự do trong header.** Kiểu `model: sonnet 4.5` không phải giá trị hợp lệ. Dùng alias (`sonnet`, `opus`, `haiku`), model ID đầy đủ, hoặc bỏ hẳn trường này để dùng model của phiên chính.
- **Đặt `$ARGUMENTS` ở đầu file command.** Phần hướng dẫn cố định phía sau sẽ không được cache hit. Luôn để phần thay đổi ở cuối.
- **Gọi lại command liên tục trong cùng một hội thoại.** Không cần thiết: context đã có instruction, cứ gõ yêu cầu tiếp. Chỉ gọi lại khi hội thoại đã dài và agent bắt đầu quên.
- **Command không yêu cầu build.** Agent báo xong nhưng trang lỗi import. Thêm một câu yêu cầu build sau khi implement để nó tự kiểm tra và tự sửa.
- **Tạo command cho việc quá ngắn.** Không đáng công. Command dành cho workflow hoặc prompt dài, lặp lại nhiều lần.
- **Chụp toàn màn hình 4K gửi cho agent.** Rất tốn token input. Thu nhỏ cửa sổ, chụp đúng vùng cần, scale ảnh xuống.
- **Ảnh nằm ngoài vùng Claude Code đọc được.** Đưa ảnh vào thư mục project rồi trỏ tới bằng `@`.
- **Thêm subagent hoặc MCP xong mà không thấy.** Ở các bản cũ, các bạn phải thoát Claude Code và mở lại, rồi dùng `/resume` để quay lại hội thoại cũ. Ở các bản hiện tại, subagent mới thường được nhận sau vài giây; với MCP, các bạn kiểm tra bằng `/mcp` trước, chưa thấy thì mới khởi động lại.
- **Copy subagent từ mạng về mà không đọc.** Header có thể khai báo những tool các bạn chưa cài. Đọc lại, bỏ bớt tool không có, và đọc cả system prompt để biết nó sẽ làm gì.
- **Subagent trả kết quả sơ sài.** Main agent sẽ làm lại việc đã làm. Yêu cầu rõ phần hand-off và luôn để lại việc cho main agent.
- **Tưởng dùng subagent là tiết kiệm token.** Tổng token tăng lên chứ không giảm. Subagent chỉ giữ cho context chính sạch.
- **Cho subagent code review chạy cả project.** Rất tốn token. Nên review từng phần.
- **AI nhầm command với event khi thiết kế kiến trúc event-driven.** Event chỉ phát sau khi hành động đã hoàn tất. Luôn tự review flow mà AI vẽ ra.
- **Giao một lệnh quá lớn.** Như "implement toàn bộ backend". Nên break thành từng phần để kiểm soát được kết quả.
- **Quên đưa file kiến trúc và rule.** Agent sẽ tự chọn cấu trúc theo ý nó. Muốn nó theo kiến trúc của các bạn thì phải đưa tài liệu vào context.
- **Để sót background process.** Sau khi agent chạy server, kiểm tra danh sách background task và kill những cái không cần.

---

## Câu hỏi thường gặp

**Rule cho Claude Code đặt trong file `CLAUDE.md` có đúng không?**
Đúng. Rule của Claude Code đặt trong `CLAUDE.md`. Các bạn cũng có thể đặt thêm file `CLAUDE.md` trong các thư mục con, Claude Code đều tính hết. Có một chi tiết về thời điểm nạp: `CLAUDE.md` ở thư mục gốc (và các thư mục cha) được nạp ngay khi mở phiên, còn `CLAUDE.md` trong thư mục con chỉ được nạp khi Claude đọc hoặc sửa một file nằm trong thư mục con đó. Vì vậy rule nào cần có hiệu lực từ đầu phiên thì đặt ở file gốc. Với project lớn, tài liệu còn hướng dẫn tách rule thành nhiều file theo chủ đề trong `.claude/rules/` (ví dụ `testing.md`, `api-design.md`), và có thể giới hạn mỗi file chỉ áp dụng cho một nhóm đường dẫn bằng trường `paths` trong header.

**Custom command khác gì so với việc gõ thẳng prompt?**
Về bản chất không khác. Command chỉ là shortcut để nạp một đoạn prompt đã lưu sẵn, kèm phần argument các bạn gõ thêm. Nó không tạo ra chế độ chạy riêng nào, nên sau khi gọi một lần các bạn cứ trò chuyện tiếp bình thường.

**Vị trí của `$ARGUMENTS` trong file có làm AI hiểu sai yêu cầu không?**
Không. Model không phụ thuộc vào việc yêu cầu nằm trước hay sau phần hướng dẫn, trừ khi các bạn viết instruction theo các bước bắt buộc đúng thứ tự. Nên đặt ở cuối vì lý do prompt caching.

**Đang dùng gói subscription thì có cần quan tâm đến cache hit không?**
Có. Subscription không tính tiền theo token nhưng có quota sử dụng. Prompt tổ chức tốt, cache hit nhiều thì quota dùng được lâu hơn.

**Có cần khai báo `model` cho command hoặc subagent không?**
Không bắt buộc. Nếu không khai báo, chúng dùng model của phiên chính. Chỉ khai báo khi các bạn muốn một lệnh cụ thể chạy bằng model khác, và khi khai báo thì dùng alias hoặc model ID đầy đủ. Một cách dùng hợp lý là cho subagent làm việc đọc và tìm kiếm chạy bằng model rẻ hơn (`haiku` hoặc `sonnet`) để bớt chi phí.

**Custom command và skill khác nhau thế nào, nên dùng cái nào?**
Về cách viết thì gần như giống nhau: đều là file Markdown có header và nội dung prompt. Skill là định dạng mới hơn (mỗi skill một thư mục, có file `SKILL.md`, kèm được file phụ), còn `.claude/commands` là định dạng cũ vẫn chạy. Project đang có sẵn command thì không cần chuyển; làm mới thì nên tạo skill.

**Subagent có giúp tiết kiệm token không?**
Không. Tổng token vẫn tăng vì subagent tiêu thụ token trong context riêng của nó. Lợi ích là context của main agent không bị lấp đầy bởi quá trình nghiên cứu, nhờ đó main agent giữ được độ chính xác cho các bước sau.

**Làm sao để Claude Code tự gọi subagent mà không cần nhắc tên?**
Viết phần `description` của subagent mô tả rõ nó làm gì và khi nào nên được gọi. Cách chắc chắn hơn là nêu thẳng tên subagent trong prompt.

**Spec Kit có phải là một agent mới không?**
Không. Spec Kit là một bộ file prompt và script, được cài thành command cho agent các bạn đang dùng (Claude Code, Cursor, Copilot…). Thứ chạy vẫn là agent của các bạn.

**Có nhất thiết phải học hooks không?**
Chưa cần. Command và subagent là hai thứ quan trọng nhất. Hooks hữu ích cho các nhu cầu tự động hoá sâu hơn (ghi log, format, chuyển hướng tool), các bạn tìm hiểu khi thật sự cần.

---

## Bài tập thực hành

**Bài 1. Tạo command `fe-implement` cho project của các bạn.**
Tạo file `.claude/commands/fe-implement.md` theo mẫu ở phần demo, thay tên thư mục frontend và đường dẫn file rule cho đúng project. Chạy lệnh với một yêu cầu nhỏ (ví dụ thêm một trang tĩnh). Kết quả cần đạt: lệnh hiện trong danh sách gợi ý khi gõ `/fe`; agent tự chạy build sau khi implement mà các bạn không phải nhắc.

**Bài 2. Viết command `fix-bug` có quy trình cố định.**
Viết một command nhận mô tả lỗi qua `$ARGUMENTS`, trong đó yêu cầu agent lần lượt: tìm root cause trước khi sửa, đọc lại tài liệu chính thức của thư viện liên quan (qua Context7 MCP nếu các bạn đã cài), sửa, rồi build để kiểm tra. Đặt `$ARGUMENTS` ở cuối file và thêm `argument-hint`. Thử với một lỗi thật trong project. Sau đó so sánh: cùng lỗi đó, gõ thẳng "fix lỗi này" thì agent bỏ qua những bước nào?

**Bài 3. Quan sát và cắt giảm context.**
Giao cho agent một tính năng frontend, vừa chạy vừa nhấn `Ctrl+O` để xem nó đọc những file nào. Ghi lại ba file agent phải đọc chỉ để "tìm hiểu cách project làm" (như trường hợp đọc trang login để học cách dựng form). Viết một đoạn ngắn vào file rule mô tả sẵn điều đó, mở phiên mới và giao một tính năng tương tự. Dùng `/context` ở cuối mỗi lần để so sánh lượng context đã dùng.

**Bài 4. Tạo subagent review chỉ có quyền đọc.**
Tạo `.claude/agents/code-reviewer.md` từ ví dụ tối thiểu trong bài (`tools: Read, Glob, Grep`), thêm mục hand-off yêu cầu báo cáo theo khuôn. Gọi nó review **một thư mục** của frontend, không phải cả project, và yêu cầu main agent ghi kết quả ra file. Kết quả cần đạt: thấy subagent chạy riêng, ghi lại số lượt tool và số token nó dùng, và kiểm tra báo cáo có chỉ rõ file và dòng hay không. Câu hỏi suy nghĩ: nếu bỏ mục hand-off, main agent có đi đọc lại các file đó không?

**Bài 5 (tuỳ chọn). Hook thông báo.**
Thêm hook `Notification` vào `~/.claude/settings.json` theo ví dụ trong tài liệu chính thức cho hệ điều hành của các bạn, kiểm tra bằng `/hooks`, rồi giao cho agent một việc cần xin quyền và chuyển sang cửa sổ khác. Kết quả cần đạt: máy hiện thông báo khi Claude Code chờ các bạn.

---

## Tóm tắt

- **POC bằng AI:** cho AI dựng giao diện chạy được trước giúp phát hiện chỗ thiếu trong thiết kế dữ liệu (ví dụ popular value) và giúp thiết kế API backend sát với thao tác thật của người dùng (batch, auto save).
- **Slash command** là shortcut cho prompt. Custom command là file `.md` trong `.claude/commands`, tên file là tên lệnh, từ nối bằng gạch ngang. Ở các bản hiện tại, command đã gộp vào skills (`.claude/skills/<tên>/SKILL.md`); định dạng cũ vẫn chạy.
- **Argument:** `$ARGUMENTS` nhận toàn bộ chuỗi sau tên lệnh; `$1`, `$2`, `$3` nhận theo vị trí (bản hiện tại đánh số từ `$0`). Header có `description`, `allowed-tools`, `argument-hint`, `model`. Trường `model` nhận alias (`sonnet`, `opus`, `haiku`…), model ID đầy đủ hoặc `inherit`, không nhận chuỗi tự do.
- **Prompt caching:** đặt phần tĩnh trước, phần động (`$ARGUMENTS`) ở cuối để prefix được cache hit. Cache read rẻ bằng 0,1 lần giá input, cache write đắt hơn 1,25 lần, cache sống 5 phút. Với một command ngắn trong Claude Code mức lợi nhỏ, nhưng đây là thói quen đúng khi viết prompt dài hoặc gọi API.
- **Tối ưu context:** quan sát agent đọc gì để bổ sung tài liệu còn thiếu; hạn chế output lệnh đổ vào context (`tail`, `head`, đẩy ra file); để agent dùng lệnh tìm kiếm thay vì đọc lại cả file; thu nhỏ ảnh trước khi gửi. `Ctrl+O` xem chi tiết output, `Ctrl+T` xem todo list.
- **Subagent** có nhiệm vụ chuyên trách, context window riêng, bộ tool riêng, system prompt riêng. Dùng để offload các việc tốn context như research hay review. Đổi lại, tổng token tăng.
- **Tạo subagent:** tạo file `.md` trong `.claude/agents` (riêng project) hoặc `~/.claude/agents` (dùng chung) với header `name`, `description`, `tools`, `color`, hoặc nhờ Claude viết file giúp. Ở các bản cũ, lệnh `/agents` có giao diện tạo từng bước và thêm xong phải mở lại Claude Code; các bản hiện tại tự nhận file mới, còn `/agents` không còn giao diện đó.
- **Gọi subagent:** nêu thẳng tên trong prompt, hoặc để Claude Code tự chọn dựa trên `description`.
- **Hand-off:** main agent không thấy những gì subagent đã làm. Phần báo cáo về phải đầy đủ, và main agent cần có task để làm tiếp, nếu không sẽ làm lại việc và tốn thêm token.
- **Spec Kit** (GitHub): spec-driven development theo chuỗi constitution → specify (what và why, không có tech stack) → plan (tech stack) → tasks → implement. Bản chất là bộ command dựng sẵn, không phải agent. Hiện cài bằng `uv tool install specify-cli` rồi `specify init ... --integration claude`, và gọi bằng `/speckit-specify`, `/speckit-plan`…
- **Hooks:** gắn script vào các sự kiện PreToolUse, PostToolUse, UserPromptSubmit, Notification, Stop, SubagentStop, PreCompact, SessionStart (nay có thêm nhiều sự kiện khác); lọc bằng matcher. Khai báo dưới khoá `hooks` trong file settings; script nhận JSON qua stdin, thoát mã 2 để chặn hành động. Hữu ích cho log, format, thông báo, chặn thao tác nguy hiểm, nhưng chưa phải ưu tiên.
- **Demo backend:** Claude Code sinh backend NestJS từ file thiết kế, tạo bảng MySQL qua MCP, build, tự sửa lỗi và chạy server. Việc lớn nên break nhỏ, luôn đưa rule và file kiến trúc, tự review kiến trúc AI sinh ra, và dọn background task sau khi xong.

---

[← Bài trước](05-rules-n8n-va-rag.md) · [Mục lục](README.md) · [Bài tiếp →](09-tong-ket-khoa-hoc.md)
