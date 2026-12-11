# Bài 7: Claude Code cơ bản — từ cài đặt đến dựng frontend một mạng xã hội nhỏ

[← Bài trước](06-tro-ly-ai-tu-chu-openclaw-hermes.md) · [Mục lục](README.md) · [Bài tiếp →](08-claude-code-skills-subagent-hooks.md)

Từ Bài 2 tới Bài 5, các bạn đã học cách giao việc cho coding agent, cách chuẩn bị context, cách nối tool qua MCP và cách viết rule. Những kiến thức đó dùng được với mọi agent. Bài này gắn chúng vào một công cụ cụ thể là **Claude Code**, coding agent do Anthropic phát hành và là công cụ mình dùng nhiều nhất hằng ngày. Các bạn sẽ cài đặt, đăng nhập đúng cách để không bị tính tiền ngoài ý muốn, nắm các lệnh dùng mỗi ngày, rồi dựng frontend cho một mạng xã hội nhỏ theo đúng quy trình của khoá: viết context và rule trước, lập plan, sau đó mới cho agent implement và tự kiểm tra. Project này được dùng tiếp ở [Bài 8](08-claude-code-skills-subagent-hooks.md).

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Claude Code là gì và chạy ở đâu](#claude-code-là-gì-và-chạy-ở-đâu)
- [Cài đặt và đăng nhập](#cài-đặt-và-đăng-nhập)
- [Vòng làm việc cơ bản](#vòng-làm-việc-cơ-bản)
- [CLAUDE.md và memory](#claudemd-và-memory)
- [Quyền và permission mode](#quyền-và-permission-mode)
- [Plan mode](#plan-mode)
- [Quản lý context và phiên làm việc](#quản-lý-context-và-phiên-làm-việc)
- [Chọn model và mức suy luận](#chọn-model-và-mức-suy-luận)
- [Gắn MCP server](#gắn-mcp-server)
- [Demo: dựng frontend một mạng xã hội nhỏ](#demo-dựng-frontend-một-mạng-xã-hội-nhỏ)
- [Những phần để dành cho bài sau](#những-phần-để-dành-cho-bài-sau)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Cài được Claude Code, đăng nhập bằng subscription và tự kiểm tra được mình đang bị tính tiền theo kiểu nào.
- Làm việc trôi chảy trong một phiên: mô tả việc, duyệt thay đổi, nhắc file bằng `@`, chạy lệnh shell bằng `!`, dừng và sửa hướng agent.
- Viết được `CLAUDE.md` và rule cho project, hiểu chúng được nạp khi nào và khác gì với auto memory.
- Chọn đúng permission mode cho từng loại việc và viết được file settings cho phép hoặc chặn lệnh.
- Dùng plan mode để agent nghiên cứu và đề xuất trước khi sửa code.
- Giữ context gọn bằng `/context`, `/compact`, `/clear`, quay lại phiên cũ bằng `/resume` và hoàn tác bằng `/rewind`.
- Đổi model, chỉnh mức suy luận, và gắn được một MCP server vào Claude Code.
- Dựng xong frontend của một mạng xã hội nhỏ (đăng bài, feed, trang profile) bằng Claude Code.

## Chuẩn bị

- Một gói Claude trả phí (từ Pro trở lên) hoặc tài khoản Claude Console. Gói miễn phí của claude.ai không kèm Claude Code. Bảng gói xem tại [claude.com/pricing](https://claude.com/pricing).
- Máy tính chạy macOS 13 trở lên, Windows 10 (bản 1809 trở lên), hoặc Linux (Ubuntu 20.04, Debian 10 trở lên), RAM từ 4 GB. Trên Windows nên cài thêm [Git for Windows](https://git-scm.com/downloads/win) để Claude Code dùng được Bash.
- Git, Node.js LTS đáp ứng yêu cầu của Vite (nếu dùng nhánh 22 thì từ 22.12 trở lên) và `pnpm` (cài bằng `npm install -g pnpm`) cho phần demo.
- Kiến thức của các bài trước: vòng lặp agent ([Bài 2](02-coding-agent-va-cach-giao-viec.md)), master context ([Bài 3](03-context-engineering-cho-du-an.md)), MCP ([Bài 4](04-mcp-noi-agent-voi-cong-cu.md)) và rule ([Bài 5](05-kien-truc-code-va-rules.md)).
- Khi gõ lệnh trong Claude Code, các bạn nên tắt bộ gõ tiếng Việt để tránh gõ sai ký tự.

---

## Claude Code là gì và chạy ở đâu

Claude Code là một coding agent: nó đọc codebase, sửa file, chạy lệnh và nối với các công cụ phát triển của các bạn. Các bạn mô tả việc bằng ngôn ngữ tự nhiên, nó tự tìm file liên quan, thực hiện thay đổi trên nhiều file rồi kiểm tra lại kết quả. Vòng lặp bên trong đúng là vòng lặp agent đã học ở Bài 2:

```mermaid
flowchart LR
    U["Các bạn mô tả việc"] --> G["Thu thập context<br/>(đọc file, tìm kiếm)"]
    G --> A["Hành động<br/>(sửa file, chạy lệnh)"]
    A --> V["Kiểm tra kết quả<br/>(build, test, đọc log)"]
    V -- "chưa đạt" --> G
    V -- "đạt" --> R["Báo cáo lại"]
    U -. "Esc: dừng và sửa hướng" .-> A
```

Cùng một engine chạy trên nhiều giao diện. Các file `CLAUDE.md`, settings và MCP server của project dùng chung cho tất cả.

| Giao diện | Dùng khi nào | Cách bắt đầu |
|---|---|---|
| Terminal (CLI) | Bản đầy đủ tính năng nhất. Bài này dùng CLI | Cài rồi chạy `claude` trong thư mục project |
| VS Code | Muốn xem diff ngay trong editor, bôi chọn code để hỏi | Cài extension **Claude Code** (mã `anthropic.claude-code`, cần VS Code 1.94 trở lên) |
| JetBrains | Dùng IntelliJ IDEA, PyCharm, WebStorm | Cài plugin Claude Code từ Marketplace, cần cài CLI riêng |
| Desktop app | Chạy nhiều phiên cạnh nhau, xem diff trực quan, không cần terminal | Tải ứng dụng Claude, đăng nhập, mở tab **Code** |
| Web | Giao việc chạy dài trên cloud, làm với repo không có trên máy | Vào [claude.ai/code](https://claude.ai/code) và nối tài khoản GitHub |

Hai điều cần biết khi dùng trong VS Code. Thứ nhất, extension tự kèm một bản CLI cho khung chat, nên các bạn không phải cài CLI riêng nếu chỉ dùng khung chat; muốn gõ `claude` trong terminal thì vẫn cần cài bản CLI độc lập. Thứ hai, Claude Code tự thấy đoạn code các bạn đang bôi chọn; nhấn `Option+K` (Mac) hoặc `Alt+K` (Windows, Linux) để chèn tham chiếu dạng `@app.ts#5-10` vào prompt.

Các lệnh và khái niệm trong bài giống nhau trên CLI và VS Code. Desktop app và web có giao diện riêng cho một số thao tác; khi cần, các bạn xem [tài liệu chính thức](https://code.claude.com/docs/en/overview).

---

## Cài đặt và đăng nhập

### Cài đặt

Chọn một dòng lệnh đúng với hệ điều hành của mình:

```bash
# macOS, Linux, WSL
curl -fsSL https://claude.ai/install.sh | bash

# Windows PowerShell
irm https://claude.ai/install.ps1 | iex

# Homebrew (macOS)
brew install --cask claude-code

# WinGet (Windows)
winget install Anthropic.ClaudeCode
```

Bản cài bằng script (native install) tự cập nhật ở chế độ nền. Bản Homebrew và WinGet không tự cập nhật, các bạn phải chạy `brew upgrade claude-code` hoặc `winget upgrade Anthropic.ClaudeCode` định kỳ. Cũng có thể cài qua npm bằng `npm install -g @anthropic-ai/claude-code@latest` (cần Node.js 22 trở lên, không dùng `sudo`).

Cài xong, mở một cửa sổ terminal **mới** và kiểm tra:

```bash
claude --version
```

Lệnh in ra số phiên bản kèm chữ `(Claude Code)` là được. Nếu shell báo không tìm thấy `claude`, thư mục cài đặt chưa nằm trong PATH; xem [Troubleshoot installation](https://code.claude.com/docs/en/troubleshoot-install). Khi nghi ngờ bản cài có vấn đề, chạy `claude doctor` để xem chẩn đoán, và `claude update` để lên bản mới nhất.

### Đăng nhập: subscription hay API key

Vào thư mục project rồi chạy `claude`. Lần đầu, Claude Code mở trình duyệt để các bạn đăng nhập. Có hai loại tài khoản mà người học cá nhân hay dùng:

| | Subscription (Pro, Max, Ultra) | Claude Console (API) |
|---|---|---|
| Đăng nhập bằng | Tài khoản claude.ai | Tài khoản Console, hoặc API key |
| Cách tính tiền | Trả cố định theo tháng, dùng trong hạn mức của gói | Trả theo token, trừ vào credit nạp trước |
| Hạn mức | Hai cửa sổ: năm giờ và theo tuần, dùng chung với ứng dụng chat Claude | Không có hạn mức gói, dùng bao nhiêu trả bấy nhiêu |
| Hợp với | Người dùng hằng ngày | Tự động hoá, CI, dùng thử ít |

Với người mới, mình khuyên dùng subscription: chi phí biết trước, không lo một phiên làm việc dài đốt hết tiền. Các bước:

1. Chạy `claude` trong thư mục project. Lần đầu sẽ có vài bước thiết lập giao diện, các bạn chọn rồi nhấn Enter.
2. Ở bước đăng nhập, chọn đăng nhập bằng tài khoản Claude (subscription). Trình duyệt mở ra, các bạn đăng nhập và bấm **Authorize**. Nếu trình duyệt không tự mở, nhấn `c` để copy URL rồi dán vào trình duyệt.
3. Terminal báo `Login successful`, nhấn Enter để tiếp tục. Thông tin đăng nhập được lưu lại, lần sau không phải làm lại.
4. Lần đầu mở một thư mục, Claude Code hỏi các bạn có tin thư mục này không (workspace trust). Chỉ đồng ý với thư mục code của chính mình hoặc nguồn các bạn tin.

Muốn đổi tài khoản, gõ `/login` trong phiên. Muốn đăng xuất, gõ `/logout`.

### Bẫy tính tiền với biến môi trường API key

Đây là lỗi tốn tiền hay gặp nhất, nên mình tách thành mục riêng.

Nếu máy các bạn có sẵn biến môi trường `ANTHROPIC_API_KEY` (thường do từng làm việc với Claude API), Claude Code sẽ hỏi một lần có dùng key đó không. Nếu các bạn đồng ý, **Claude Code dùng API key thay cho subscription** và tính tiền theo token vào tài khoản Console, dù các bạn vẫn đang trả tiền gói hằng tháng. Lựa chọn này được ghi nhớ, nên các phiên sau không hỏi lại. Lý do nằm ở thứ tự ưu tiên xác thực: biến `ANTHROPIC_API_KEY` đứng trên thông tin đăng nhập subscription.

```mermaid
flowchart TD
    S["Chạy claude"] --> K{"Có biến môi trường<br/>ANTHROPIC_API_KEY?"}
    K -- "Không" --> SUB["Dùng subscription đã đăng nhập<br/>(trong hạn mức của gói)"]
    K -- "Có" --> Q{"Các bạn đã đồng ý<br/>dùng key này?"}
    Q -- "Từ chối" --> SUB
    Q -- "Đồng ý" --> API["Dùng API key<br/>(tính tiền theo token)"]
    P["Chạy claude -p (không tương tác)"] --> K2{"Có biến môi trường<br/>ANTHROPIC_API_KEY?"}
    K2 -- "Có" --> API
    K2 -- "Không" --> SUB
```

Cách kiểm tra và sửa:

1. Trong phiên, gõ `/status`. Màn hình này hiện phiên bản, model, tài khoản và phương thức đăng nhập đang có hiệu lực. Khi có cả login lẫn API key, `/status` đánh dấu cái nào không được dùng.
2. Nếu đang dùng API key ngoài ý muốn, thoát Claude Code rồi xoá biến môi trường:

   ```bash
   # macOS, Linux, WSL: xoá trong phiên shell hiện tại
   unset ANTHROPIC_API_KEY
   ```

   ```powershell
   # Windows PowerShell: xoá trong phiên hiện tại
   Remove-Item Env:ANTHROPIC_API_KEY
   ```

   Sau đó tìm và xoá dòng khai báo biến này trong file cấu hình shell (`~/.zshrc`, `~/.bashrc`) hoặc trong phần Environment Variables của Windows, nếu không nó sẽ quay lại ở cửa sổ terminal kế tiếp.
3. Mở lại `claude` và kiểm tra `/status` lần nữa. Nếu muốn giữ biến môi trường cho việc khác, các bạn vào `/config` và tắt mục "Use custom API key" (mục này chỉ hiện khi biến đang được đặt).

> **Lưu ý:** Ở chế độ không tương tác (`claude -p "..."`), nếu có `ANTHROPIC_API_KEY` thì key **luôn** được dùng, không có bước hỏi. Script và cron job chạy `claude -p` trên máy có biến này sẽ tính tiền theo token.

> **Lưu ý:** Còn một đường phát sinh tiền thứ hai là **usage credits**. Khi chạm hạn mức của gói, Claude Code có thể gợi ý bật usage credits để dùng tiếp; phần dùng thêm được tính tiền ngoài gói. Nếu không muốn phát sinh, đừng bật mục này. Lệnh `/usage-credits` mở trang quản lý.

### Xem mình đã dùng bao nhiêu

Gõ `/usage` để xem các thanh hạn mức của gói, thống kê hoạt động và phần dùng của phiên hiện tại. Với người dùng subscription, con số USD trong khối **Session** chỉ là ước tính theo giá API, không phải tiền bị trừ. Hạn mức tính theo token chứ không theo số prompt: một prompt bắt agent đọc cả chục file tốn hơn nhiều so với một câu hỏi ngắn.

---

## Vòng làm việc cơ bản

### Mô tả việc

Các bạn gõ yêu cầu bằng ngôn ngữ tự nhiên, Enter để gửi. Claude Code tự đọc file khi cần, không phải thêm context bằng tay. Nên bắt đầu ở một project lạ bằng vài câu hỏi chỉ đọc:

```text
what does this project do?
```

```text
explain the folder structure and where the main entry point is
```

Khi giao việc, nguyên tắc của Bài 2 giữ nguyên: nói cụ thể kết quả mong muốn, phạm vi, và cách kiểm tra. So sánh:

| Mơ hồ | Cụ thể |
|---|---|
| `fix the bug` | `fix the login bug where users see a blank screen after entering wrong credentials` |
| `add tests` | `write unit tests for src/utils/date.ts, run them, and fix any failures` |

Muốn xuống dòng trong prompt, gõ `\` rồi Enter, hoặc `Ctrl+J`. Gõ `/` để xem danh sách lệnh, `?` trên ô nhập trống để xem bảng phím tắt.

### Duyệt thay đổi

Khi Claude muốn làm một việc cần quyền (sửa file, chạy một lệnh shell không thuộc nhóm chỉ đọc), điều xảy ra tiếp theo phụ thuộc vào permission mode của phiên, sẽ nói kỹ ở [phần quyền](#quyền-và-permission-mode). Ở Manual mode, các bạn thấy một hộp thoại mô tả hành động kèm các lựa chọn:

- **Yes**: cho phép lần này.
- **Yes, and don't ask again for …**: cho phép và lưu thành rule. Với lệnh Bash, rule được ghi vào `.claude/settings.local.json` và có hiệu lực ở các phiên sau trong repo đó. Với sửa file, lựa chọn này chỉ có hiệu lực tới hết phiên.
- **No**: từ chối. Nhấn `Tab` khi đang ở Yes hoặc No để kèm một lời nhắn cho Claude, ví dụ nói nó nên làm gì thay thế.

Dù ở mode nào, các bạn vẫn xem lại được toàn bộ thay đổi bằng lệnh `/diff` (thay đổi trong working tree, gồm cả phần Claude vừa sửa) hoặc bằng `git diff` như bình thường. Thói quen ở Bài 2 vẫn áp dụng: commit trước khi giao một việc lớn, để luôn có điểm quay về.

### Nhắc file bằng `@`

Gõ `@` để mở gợi ý đường dẫn, chọn bằng Tab hoặc Enter:

```text
Explain the logic in @src/utils/auth.js
```

```text
What's the structure of @src/components?
```

- `@` kèm một file đưa **nội dung file** vào hội thoại ngay, không phải chờ Claude tự đọc.
- `@` kèm một thư mục chỉ đưa **danh sách file**, không đưa nội dung.
- Có thể nhắc nhiều file trong một prompt.

Dùng `@` khi các bạn biết chắc file nào liên quan. Khi chưa biết, cứ mô tả việc và để Claude tự tìm; nhắc thừa file chỉ làm đầy context.

### Chạy lệnh shell bằng `!`

Gõ `!` ở đầu dòng để vào shell mode và chạy lệnh trực tiếp, không qua Claude:

```text
! git status
! pnpm test
```

Lệnh và output của nó được thêm vào hội thoại, và Claude tự phản hồi về output đó. Nhờ vậy các bạn chạy `! pnpm test` là nhận được giải thích về các test fail mà không cần prompt thứ hai. Lượt phản hồi này tốn như một prompt bình thường, nên đừng dùng `!` cho những lệnh in ra hàng nghìn dòng.

### Dừng và sửa hướng

Mẹo quan trọng nhất khi làm với agent: theo dõi phút đầu tiên, thấy nó đi sai là dừng ngay.

| Phím hoặc lệnh | Tác dụng |
|---|---|
| `Esc` | Dừng Claude giữa chừng, giữ nguyên phần đã làm, để các bạn nói lại hướng đi |
| `Esc` hai lần (ô nhập trống) hoặc `/rewind` | Mở menu rewind để quay code, hội thoại hoặc cả hai về một thời điểm trước |
| `Shift+Tab` | Chuyển vòng qua các permission mode |
| `Ctrl+O` | Xem chi tiết từng bước agent đã làm (tool nào, đọc file nào) |
| `Ctrl+B` | Đưa lệnh đang chạy xuống nền để làm việc khác |
| `Ctrl+C` | Ngắt thao tác đang chạy; khi không có gì chạy, nhấn hai lần để thoát |
| `/btw <câu hỏi>` | Hỏi nhanh một câu bên lề mà không thêm vào lịch sử hội thoại |
| `/exit` | Thoát Claude Code |

Nếu đã sửa lưng agent hai lần cho cùng một việc mà vẫn sai, đừng sửa lần thứ ba. Hội thoại lúc đó đã chứa hai lần thử hỏng mà model cứ phải đọc lại. Gõ `/clear` và viết một prompt mới gom luôn những gì các bạn vừa học được.

---

## CLAUDE.md và memory

Mỗi phiên Claude Code bắt đầu với context trắng. Có hai cơ chế mang kiến thức từ phiên này sang phiên khác: file `CLAUDE.md` do các bạn viết, và **auto memory** do Claude tự ghi.

| | `CLAUDE.md` | Auto memory |
|---|---|---|
| Ai viết | Các bạn | Claude |
| Chứa gì | Chỉ dẫn và quy ước | Những điều Claude học được: lời sửa lưng, sở thích, quyết định của dự án |
| Phạm vi | Project, user hoặc tổ chức | Theo từng repo, chỉ trên máy các bạn |
| Nạp lúc nào | Đầu mỗi phiên, nguyên văn | Đầu mỗi phiên, phần đầu của file chỉ mục |

`CLAUDE.md` chính là master context của Bài 3, đặt đúng chỗ mà Claude Code tự nạp.

### Sinh bản đầu bằng `/init`

Trong một project đã có code, gõ:

```text
/init
```

Claude phân tích codebase và sinh một file `CLAUDE.md` gồm lệnh build, lệnh test và các quy ước nó phát hiện được. Nếu file đã tồn tại, `/init` đề xuất cải tiến chứ không ghi đè. Việc của các bạn sau đó chủ yếu là **xoá bớt** và thêm những thứ Claude không tự suy ra được từ code.

### Các phạm vi của CLAUDE.md

| Phạm vi | Vị trí | Dùng cho | Chia sẻ với |
|---|---|---|---|
| User | `~/.claude/CLAUDE.md` | Sở thích cá nhân áp dụng cho mọi project | Chỉ mình các bạn |
| Project | `./CLAUDE.md` hoặc `./.claude/CLAUDE.md` | Kiến trúc, lệnh, quy ước của project | Cả team, qua Git |
| Local | `./CLAUDE.local.md` | Ghi chú riêng cho project này; thêm vào `.gitignore` | Chỉ mình các bạn |

Các file được **nối vào nhau** chứ không ghi đè nhau: file phạm vi rộng được đọc trước, file gần thư mục làm việc được đọc sau. Claude Code nạp `CLAUDE.md` ở thư mục hiện tại và mọi thư mục cha lúc khởi động; file `CLAUDE.md` trong thư mục con được nạp khi Claude đọc hoặc sửa file trong thư mục con đó. Ở Windows, `~/.claude` là `%USERPROFILE%\.claude`.

Nếu repo đã có `AGENTS.md` cho các agent khác (Bài 5) và không có `CLAUDE.md`, Claude Code đọc `AGENTS.md` làm chỉ dẫn. Nếu có cả hai, nó chỉ đọc `CLAUDE.md`; muốn dùng chung một nguồn, các bạn viết dòng `@AGENTS.md` trong `CLAUDE.md` để import.

### Viết gì vào CLAUDE.md

File này được nạp ở **mọi** phiên, nên mỗi dòng đều chiếm một phần sự chú ý của model dù có liên quan tới việc đang làm hay không. Chỉ giữ những thứ Claude không tự đọc ra từ code:

- Lệnh để kiểm tra kết quả: build, typecheck, lint, chạy một file test.
- Chỗ code dễ gây hiểu nhầm: pattern đã lỗi thời nhưng còn đầy trong repo, thư mục trông như bỏ hoang nhưng vẫn chạy.
- Quyết định không nằm trong repo: dùng helper nào, deploy ra sao.
- Bất cứ điều gì các bạn đã phải sửa lưng agent hai lần.

Một file đạt yêu cầu thường ngắn như thế này:

````markdown
# Commands
- Install: pnpm install
- Run one test file: pnpm vitest run path/to/file.test.ts
- Typecheck: pnpm tsc --noEmit

# Conventions
- Use the error helpers in src/lib/errors.ts, never throw raw strings
- src/legacy/ is still live but don't copy its patterns into new code

# Gotchas
- Integration tests need DATABASE_URL set, see .env.example
````

Ba nguyên tắc từ tài liệu chính thức:

- **Cụ thể tới mức kiểm tra được.** "Use 2-space indentation" tốt hơn "Format code properly". "Run `pnpm test` before committing" tốt hơn "Test your changes".
- **Dưới 200 dòng mỗi file.** File dài hơn vừa tốn context vừa làm model bám chỉ dẫn kém đi.
- **Không mâu thuẫn.** Hai chỉ dẫn trái nhau thì model chọn bừa một cái.

Trong `CLAUDE.md`, cú pháp `@đường/dẫn/file` import nội dung file khác vào. Import giúp tổ chức file cho gọn nhưng **không giảm** chi phí context, vì file được import vẫn nạp cùng lúc. Muốn nhắc một đường dẫn mà không import, đặt nó trong dấu backtick.

> **Lưu ý:** `CLAUDE.md` là context, không phải cấu hình bị ép buộc. Model thường làm theo nhưng không phải lúc nào cũng làm theo. Thứ gì tuyệt đối không được xảy ra (đọc file `.env`, push thẳng lên nhánh chính) thì đặt vào permission rule ở phần sau, đừng chỉ viết thành một câu trong `CLAUDE.md`.

### Tách rule theo chủ đề với `.claude/rules/`

Khi chỉ dẫn nhiều lên, các bạn tách thành nhiều file Markdown trong `.claude/rules/`, mỗi file một chủ đề. Đây là chỗ đặt project rule của Bài 5 khi dùng Claude Code.

```text
your-project/
├── CLAUDE.md
└── .claude/
    └── rules/
        ├── frontend.md
        ├── testing.md
        └── security.md
```

Rule không có frontmatter được nạp lúc khởi động, giống `CLAUDE.md`. Rule có trường `paths` chỉ được nạp khi Claude đọc hoặc sửa file khớp pattern, tức đúng kiểu "cần gì nạp nấy" của Bài 3:

````markdown
---
paths:
  - "src/api/**/*.ts"
---

# API Development Rules

- All API endpoints must include input validation
- Use the standard error response format
````

`paths` là trường duy nhất Claude Code đọc trong frontmatter của rule. Rule cá nhân áp dụng cho mọi project đặt ở `~/.claude/rules/`.

### Auto memory và lệnh `/memory`

Auto memory bật sẵn. Trong lúc làm việc, Claude tự lưu những điều đáng nhớ cho các phiên sau: vai trò và sở thích của các bạn, những lần các bạn sửa lưng nó, các quyết định của dự án không suy ra được từ code. Các ghi chú nằm ở `~/.claude/projects/<project>/memory/`, gồm một file chỉ mục `MEMORY.md` và các file chủ đề. Chúng là Markdown thường, chỉ có trên máy các bạn, sửa và xoá tuỳ ý.

Gõ `/memory` để xem danh sách các file `CLAUDE.md` đang áp dụng, mở từng file để sửa, bật tắt auto memory và mở thư mục memory. Hai cách "dặn" Claude nhớ một điều:

- Nói `remember that the API tests require a local Redis instance`: Claude lưu vào auto memory.
- Nói `add this to CLAUDE.md`: Claude ghi vào `CLAUDE.md`, cả team cùng hưởng qua Git.

Quy tắc mình dùng: thứ gì cả team cần biết thì đưa vào `CLAUDE.md`; thứ gì chỉ là thói quen riêng thì để auto memory hoặc `CLAUDE.local.md`.

---

## Quyền và permission mode

Claude Code chạy lệnh thật trên máy thật, nên hệ thống quyền là thứ các bạn cần hiểu trước khi để nó tự chạy. Có hai lớp: **permission mode** đặt mức nền (khi nào thì hỏi), và **permission rule** cho phép hoặc chặn từng tool, từng lệnh cụ thể.

### Các permission mode

| Mode | Chạy không cần hỏi | Hợp với |
|---|---|---|
| `default` (hiển thị là Manual) | Đọc file trong thư mục làm việc và một nhóm lệnh chỉ đọc (`ls`, `cat`, `grep`, các dạng chỉ đọc của `git`…) | Việc nhạy cảm, code lạ, lúc mới học |
| `acceptEdits` | Thêm: sửa file và các lệnh thao tác file thông dụng (`mkdir`, `mv`, `cp`…) trong thư mục làm việc | Vừa làm vừa review bằng `git diff` |
| `plan` | Chỉ đọc và nghiên cứu; không sửa source cho tới khi các bạn duyệt plan | Tìm hiểu codebase, lập kế hoạch |
| `auto` | Mọi thứ, nhưng một model phân loại riêng xem xét từng hành động và chặn hành động rủi ro | Việc dài, đã tin hướng đi |
| `dontAsk` | Chỉ những gì đã được cho phép sẵn; thứ gì cần hỏi thì bị từ chối | CI và script |
| `bypassPermissions` | Mọi thứ, không kiểm tra | Chỉ trong container hoặc máy ảo dùng một lần |

Nhấn `Shift+Tab` để chuyển vòng: Manual → accept edits → plan, rồi tới auto nếu tài khoản của các bạn có auto mode. Thanh trạng thái dưới ô nhập cho biết mode đang bật, ví dụ `⏸ manual mode on`, `⏵⏵ accept edits on`, `⏸ plan mode on`, `⏵⏵ auto mode on`. Có thể chọn mode ngay lúc khởi động:

```bash
claude --permission-mode manual
claude --permission-mode plan
```

Phiên mới trong terminal và VS Code bắt đầu ở **auto mode** khi tài khoản và model hỗ trợ; nếu không thì bắt đầu ở Manual. Ở auto mode, model phân loại mặc định chặn những việc như tải code về rồi chạy (`curl | bash`), gửi dữ liệu nhạy cảm ra ngoài, deploy production, force push, hay các lệnh Git làm mất thay đổi chưa commit (`git reset --hard`, `git clean -fd`). Hành động bị chặn hiện trong `/permissions`, tab **Recently blocked**, nơi các bạn có thể cho phép để Claude thử lại.

> **Lưu ý:** Auto mode giảm số lần hỏi nhưng không bảo đảm an toàn: nó là một model đưa ra phán đoán, và phán đoán có thể sai. Khi mới học, các bạn nên chuyển sang Manual (`Shift+Tab`) một thời gian để thấy rõ agent định làm gì ở từng bước. Còn `bypassPermissions` thì đừng bật trên máy làm việc của mình.

Muốn đặt mode mặc định, thêm `permissions.defaultMode` vào file settings. Giá trị `auto` và `bypassPermissions` không có hiệu lực khi đặt trong settings của project; hai giá trị này phải đặt ở `~/.claude/settings.json`.

### Permission rule: allow, ask, deny

Rule có dạng `Tool` hoặc `Tool(specifier)`:

| Rule | Ý nghĩa |
|---|---|
| `Bash(pnpm run build)` | Đúng lệnh `pnpm run build` |
| `Bash(pnpm run *)` | Mọi lệnh bắt đầu bằng `pnpm run`, kể cả `pnpm run` trần |
| `Bash(git push *)` | Mọi lệnh bắt đầu bằng `git push` |
| `Read(.env)` | File `.env` ở thư mục hiện tại và mọi thư mục con |
| `WebFetch(domain:example.com)` | Request tới example.com |
| `mcp__context7__*` | Mọi tool của MCP server tên `context7` |

Có ba loại:

- **allow**: chạy không cần hỏi.
- **ask**: luôn hỏi, kể cả ở auto mode.
- **deny**: chặn hẳn, ở mọi mode, kể cả `bypassPermissions`.

Thứ tự xét là deny, rồi ask, rồi allow; rule khớp đầu tiên theo thứ tự đó quyết định kết quả. Vì vậy allow không khoét được ngoại lệ trong deny: đã có deny `Bash(aws *)` thì allow `Bash(aws s3 ls)` vô tác dụng.

```mermaid
flowchart TD
    T["Claude muốn gọi một tool"] --> D{"Khớp rule deny?"}
    D -- "Có" --> X["Chặn"]
    D -- "Không" --> A{"Khớp rule ask?"}
    A -- "Có" --> H["Hỏi các bạn"]
    A -- "Không" --> L{"Khớp rule allow?"}
    L -- "Có" --> OK["Chạy luôn"]
    L -- "Không" --> M["Theo permission mode:<br/>hỏi, tự duyệt, hoặc để model phân loại xét"]
```

Vài điểm dễ nhầm khi viết rule cho Bash:

- Đặt `*` **sau** subcommand. `Bash(git log *)` chỉ cho `git log`; `Bash(git *)` cho mọi lệnh git, gồm cả `git push`.
- Dấu cách trước `*` có nghĩa: `Bash(ls *)` không khớp `lsof`, còn `Bash(ls*)` thì khớp.
- Claude Code hiểu các toán tử shell. Rule `Bash(safe-cmd *)` không cho phép `safe-cmd && other-cmd`; từng lệnh con đều phải được phép.
- Rule `Read(.env)` dạng deny chặn cả tool đọc file lẫn các lệnh đọc file quen thuộc như `cat .env`, nhưng không chặn được một script tự mở file. Rule khớp theo lời gọi tool chứ không theo ý định.

### File settings

Rule và các cấu hình khác nằm trong các file `settings.json`:

| Phạm vi | File | Ảnh hưởng tới | Dùng cho |
|---|---|---|---|
| User | `~/.claude/settings.json` | Các bạn, ở mọi project trên máy | Sở thích cá nhân, rule riêng |
| Project | `.claude/settings.json` | Mọi người làm trong project (commit vào Git) | Quyền của team, hooks, biến môi trường của project |
| Project local | `.claude/settings.local.json` | Các bạn, chỉ ở project này (không commit) | Ghi đè cá nhân, thử nghiệm trước khi chia sẻ |

Khi cùng một khoá xuất hiện ở nhiều file, thứ tự ưu tiên từ cao xuống thấp là: project local, project, user (trên cùng còn có managed settings do tổ chức triển khai). Riêng các khoá dạng danh sách như `permissions.allow` thì được **gộp** giữa các file chứ không ghi đè.

Ví dụ một file `.claude/settings.json` cho project:

```json
{
  "permissions": {
    "allow": [
      "Bash(pnpm run build)",
      "Bash(pnpm run lint)"
    ],
    "ask": [
      "Bash(git push *)"
    ],
    "deny": [
      "Read(.env)",
      "Read(.env.*)"
    ]
  }
}
```

Claude Code theo dõi các file settings và áp dụng phần lớn thay đổi ngay trong phiên đang chạy, không cần khởi động lại. Gõ `/permissions` để xem toàn bộ rule kèm file nguồn của từng rule, thêm hoặc xoá rule ngay trong phiên. `/status` cho biết những file settings nào đã được nạp.

> **Lưu ý:** Rule `allow` trong `.claude/settings.json` của project chỉ được áp dụng sau khi các bạn chấp nhận hộp thoại tin thư mục (workspace trust). Khi clone repo của người khác, hãy đọc file này trước khi đồng ý: một dòng allow rộng như `Bash(*)` cho phép agent chạy mọi lệnh trên máy các bạn mà không hỏi.

---

## Plan mode

Plan mode bảo Claude nghiên cứu và đề xuất thay đổi mà **không thực hiện**. Nó đọc file, chạy lệnh để tìm hiểu, viết ra một bản plan, và không sửa source cho tới khi các bạn duyệt. Đây là tính năng có sẵn cho bước "lập plan trước khi implement" mà khoá học nhắc từ Bài 3.

Ba cách vào plan mode:

- Nhấn `Shift+Tab` cho tới khi thanh trạng thái hiện `⏸ plan mode on`.
- Gõ `/plan` kèm mô tả việc, ví dụ `/plan fix the auth bug`, để vào plan mode và bắt đầu ngay.
- Khởi động bằng `claude --permission-mode plan`.

Khi plan xong, Claude trình bày và hỏi cách đi tiếp:

| Lựa chọn | Kết quả |
|---|---|
| **Yes, and use auto mode** (hoặc **Yes, auto-accept edits** nếu tài khoản không có auto mode) | Duyệt plan, Claude bắt đầu làm và không hỏi từng thay đổi |
| **Yes, manually approve edits** | Duyệt plan, nhưng các bạn duyệt từng lần sửa file |
| **No, keep planning** | Ở lại plan mode, các bạn nói cần đổi gì |

![Bản thiết kế đang được khoanh chỗ sửa bằng bút chì, búa, cưa và bay nằm yên trên hộp đồ nghề đóng chốt, con dấu duyệt chờ bên cạnh](hinh/07-plan-mode.webp)

Trước khi duyệt, nhấn `Ctrl+G` để mở bản plan trong editor mặc định và sửa trực tiếp. Duyệt xong thì phiên rời plan mode. Muốn lập plan lần nữa, nhấn `Shift+Tab` hoặc gõ `/plan` ở prompt kế tiếp.

```mermaid
flowchart LR
    P["/plan mô tả việc"] --> R["Claude đọc code,<br/>tìm hiểu, viết plan"]
    R --> V{"Các bạn review plan"}
    V -- "No, keep planning" --> F["Góp ý, bổ sung ràng buộc"]
    F --> R
    V -- "Ctrl+G" --> E["Sửa plan trong editor"]
    E --> V
    V -- "Yes" --> I["Claude implement<br/>theo plan đã duyệt"]
```

Khi nào đáng dùng plan mode: việc đụng nhiều file, việc các bạn chưa rõ cách làm, hoặc code lạ. Với một thay đổi nhỏ mà các bạn mô tả được diff trong một câu thì bỏ qua bước plan cho nhanh.

Plan mode và file plan trong repo (kiểu `ai-doc/tasks/` của Bài 3) bổ sung cho nhau. Plan mode tiện cho một phiên; file plan nằm trong Git, đọc được bằng mọi công cụ và giữ được phần bàn giao giữa các phiên. Demo cuối bài dùng cả hai.

---

## Quản lý context và phiên làm việc

Context window của Claude Code chứa mọi thứ model biết về phiên: system prompt, `CLAUDE.md`, auto memory, tên tool của MCP server, mô tả skill, các file đã đọc, output của lệnh và toàn bộ hội thoại. Các model Claude hiện hành có context window lớn và Claude Code tự compact khi gần đầy, nên các bạn hiếm khi "hết chỗ". Vấn đề thật là hai chuyện khác đã học ở Bài 3: context càng đầy model càng dễ nhầm, và mỗi request gửi lại cả hội thoại nên context thừa là tiền thừa.

| Lệnh | Tác dụng | Dùng khi |
|---|---|---|
| `/context` | Hiện context đang bị chiếm bởi những gì, kèm gợi ý tối ưu. `/context all` mở đủ chi tiết từng mục | Muốn biết thứ gì đang ngốn context; kiểm tra `CLAUDE.md` đã nạp chưa (mục **Memory files**) |
| `/compact [chỉ dẫn]` | Thay lịch sử hội thoại bằng một bản tóm tắt | Phiên đã dài nhưng còn làm tiếp cùng việc |
| `/clear [tên]` | Bắt đầu hội thoại mới với context trống; hội thoại cũ vẫn được lưu | Chuyển sang việc không liên quan |
| `/resume [phiên]` | Mở danh sách phiên cũ để quay lại, hoặc quay lại theo tên | Tiếp tục việc dang dở |
| `/rewind` | Quay code, hội thoại hoặc cả hai về một thời điểm trước; hoặc tóm tắt một phần hội thoại | Agent làm hỏng, muốn thử hướng khác |
| `/rename <tên>` | Đặt tên cho phiên hiện tại | Việc kéo dài nhiều ngày |

### Compact và clear

`/compact` nhận thêm chỉ dẫn để các bạn quyết định bản tóm tắt giữ lại gì:

```text
/compact keep the API changes and the test commands
```

Sau khi compact, `CLAUDE.md` ở gốc project, các rule không có `paths` và auto memory được nạp lại nguyên văn từ đĩa; lịch sử hội thoại thì chỉ còn bản tóm tắt. Đây là lý do chỉ dẫn quan trọng phải nằm trong file: một câu dặn dò chỉ nói trong hội thoại có thể biến mất sau khi compact. Rule có `paths` và `CLAUDE.md` trong thư mục con được nạp lại khi Claude chạm vào file khớp.

`/clear` rẻ hơn và sạch hơn `/compact`. Giữa hai việc không liên quan, hãy `/clear`. Truyền một cái tên, ví dụ `/clear oauth-migration`, để đặt tên cho hội thoại vừa rời đi và dễ tìm lại sau này.

### Quay lại phiên cũ

Hội thoại được lưu liên tục xuống máy, nên thoát Claude Code hay `/clear` không làm mất gì.

```bash
claude --continue        # mở lại phiên gần nhất trong thư mục hiện tại
claude --resume          # mở danh sách phiên để chọn
claude --resume oauth-migration   # quay lại phiên theo tên
```

Trong phiên đang chạy, gõ `/resume` để mở cùng danh sách đó. Trong danh sách, gõ chữ để lọc, `Space` để xem trước nội dung, `Enter` để mở. Muốn thử một hướng khác mà giữ nguyên hội thoại hiện tại, dùng `/branch` để tạo một bản sao và chuyển sang bản sao đó.

### Checkpoint và rewind

Claude Code tự theo dõi các lần sửa file của Claude. Mỗi prompt các bạn gửi tạo ra một checkpoint. Gõ `/rewind` (hoặc nhấn `Esc` hai lần khi ô nhập trống) để mở menu, chọn một prompt trong danh sách rồi chọn hành động:

- **Restore code and conversation**: quay cả code lẫn hội thoại về thời điểm đó.
- **Restore conversation**: quay hội thoại, giữ code hiện tại.
- **Restore code**: quay code, giữ hội thoại.
- **Summarize from here** và **Summarize up to here**: nén phần hội thoại từ điểm đó về sau, hoặc phần trước điểm đó, thành bản tóm tắt.

Nhờ checkpoint, các bạn có thể mạnh dạn thử hướng làm táo bạo trước, không ổn thì quay lại.

> **Lưu ý:** Checkpoint chỉ theo dõi các file Claude sửa bằng tool sửa file của nó. File chỉ bị thay đổi bởi lệnh Bash (ví dụ `rm`, `mv`, một script sinh code) **không** được khôi phục, và phần sửa do subagent thực hiện thường cũng không. Checkpoint là lưới an toàn trong một phiên, không thay được Git: vẫn commit trước mỗi việc lớn.

---

## Chọn model và mức suy luận

### Model

Gõ `/model` để mở bảng chọn, hoặc `/model <tên>` để đổi ngay. Các bạn dùng alias thay vì nhớ số phiên bản:

| Alias | Dùng cho |
|---|---|
| `opus` | Model Opus mới nhất, cho suy luận phức tạp. Là model mặc định với tài khoản subscription và Anthropic API |
| `sonnet` | Model Sonnet mới nhất, cho việc code hằng ngày, tốn ít hạn mức hơn |
| `haiku` | Model nhanh và rẻ, cho việc đơn giản |
| `fable` | Model mạnh nhất, cho việc khó và chạy dài. Không phải mặc định ở gói nào, phải chọn rõ |
| `opusplan` | Dùng `opus` khi ở plan mode, tự chuyển sang `sonnet` khi thực thi |
| `default` | Bỏ lựa chọn riêng, quay về model mặc định của tài khoản |

Trong bảng chọn, `Enter` vừa đổi model vừa lưu làm mặc định cho các phiên sau; nhấn `s` để chỉ đổi cho phiên hiện tại. Phím tắt `Option+P` (Mac) hoặc `Alt+P` (Windows, Linux) mở bảng chọn mà không xoá prompt đang gõ. Cũng có thể chọn lúc khởi động bằng `claude --model sonnet`.

Alias trỏ tới phiên bản mới nhất và thay đổi theo thời gian; tên và giá từng model xem ở [bảng model của Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview). Cách mình phân việc: model mặc định cho phần lớn công việc; hạ xuống `sonnet` khi việc đã có plan rõ và chỉ còn gõ code; để dành `fable` cho bài toán mơ hồ như truy nguyên nhân gốc của một lỗi khó hoặc quyết định kiến trúc.

> **Lưu ý:** Tuỳ gói, dùng model Fable có thể bị tính vào usage credits thay vì hạn mức của gói. Khi đó dòng Fable trong bảng `/model` ghi "Requires usage credits", và Claude Code hỏi xác nhận trước khi dùng. Đọc kỹ hộp thoại này trước khi đồng ý.

> **Lưu ý:** Mỗi model có prompt cache riêng. Đổi model giữa phiên làm request kế tiếp phải đọc lại cả hội thoại mà không được giảm giá cache. Nên đổi model ở đầu việc, đừng đổi qua lại giữa chừng.

### Mức suy luận (effort)

Effort điều khiển việc model suy nghĩ nhiều hay ít ở mỗi bước. Mức thấp thì nhanh và rẻ, mức cao thì model kiểm tra nhiều trường hợp biên hơn và tự xác minh kỹ hơn trước khi trả lời. Gõ `/effort` để mở thanh trượt, hoặc `/effort <mức>` để đặt thẳng. Trong bảng `/model`, phím mũi tên trái phải cũng chỉnh effort.

| Mức | Khi nào dùng |
|---|---|
| `low` | Trao đổi nhanh mà các bạn review từng kết quả: brainstorm, bản nháp đầu, đổi tên biến |
| `medium` | Mặc định của các model hiện hành. Việc hằng ngày có phạm vi rõ, như implement một tính năng |
| `high` | Việc mà sai sót nằm ở trường hợp dễ bỏ sót: sửa bug trong code không phải mình viết |
| `xhigh` | Suy luận sâu hơn nữa, tốn nhiều token hơn |
| `max` | Bài toán khó để Claude tự xoay xở, ví dụ tìm lỗ hổng bảo mật. Dễ nghĩ quá đà với việc thường, và chỉ áp dụng cho phiên hiện tại |

Khi chỉ một lượt cần suy nghĩ kỹ giữa một phiên bình thường, thêm từ `ultrathink` vào prompt đó thay vì đổi effort của cả phiên:

```text
ultrathink: design the data-access layer so it can be swapped from mock data to a real API later
```

Claude Code chỉ nhận ra đúng từ khoá `ultrathink`. Các cụm như "think hard" hay "think more" được coi là chữ bình thường trong prompt.

---

## Gắn MCP server

[Bài 4](04-mcp-noi-agent-voi-cong-cu.md) đã giải thích MCP là gì, transport, xác thực và cách chọn server. Phần này chỉ nói cách khai báo MCP server trong Claude Code.

### Lệnh `claude mcp add`

Chạy các lệnh sau trong terminal thường, không phải trong phiên Claude Code:

```bash
# Server từ xa qua HTTP (cách được khuyên dùng cho server từ xa)
claude mcp add --transport http <tên> <url>

# Server từ xa có header xác thực
claude mcp add --transport http <tên> <url> --header "Authorization: Bearer YOUR_API_KEY"

# Server cục bộ chạy qua stdio
claude mcp add [tuỳ chọn] <tên> -- <lệnh> [tham số...]
```

Với server stdio, dấu `--` ngăn cách tuỳ chọn của Claude Code (như `--env`, `--scope`, `--transport`) với lệnh chạy server; mọi thứ sau `--` được chuyển nguyên cho server. Ví dụ với Context7, MCP server lấy tài liệu thư viện đã dùng ở Bài 4:

```bash
# Bản từ xa
claude mcp add --transport http context7 https://mcp.context7.com/mcp \
  --header "Authorization: Bearer YOUR_API_KEY"

# Hoặc bản chạy cục bộ
claude mcp add context7 -- npx -y @upstash/context7-mcp --api-key YOUR_API_KEY
```

Lệnh in ra một dòng `Added ...` là cấu hình đã được ghi. Các lệnh quản lý:

```bash
claude mcp list              # liệt kê server kèm trạng thái kết nối
claude mcp get context7      # xem chi tiết một server
claude mcp remove context7   # gỡ server
```

### Phạm vi của MCP server

Tuỳ chọn `--scope` quyết định server được nạp ở đâu và ai dùng được:

| Scope | Nạp ở | Chia sẻ với team | Lưu ở |
|---|---|---|---|
| `local` (mặc định) | Chỉ project hiện tại | Không | `~/.claude.json` |
| `project` | Chỉ project hiện tại | Có, qua Git | `.mcp.json` ở gốc project |
| `user` | Mọi project của các bạn | Không | `~/.claude.json` |

```bash
claude mcp add --transport http context7 --scope user https://mcp.context7.com/mcp \
  --header "Authorization: Bearer YOUR_API_KEY"
```

Khi cùng một tên server có ở nhiều scope, thứ tự ưu tiên là local, rồi project, rồi user. Chọn scope theo câu hỏi "ai cần server này": công cụ cá nhân dùng khắp nơi thì `user`; server cả team cần thì `project`; server thử nghiệm hoặc có credential riêng thì để `local`.

> **Lưu ý:** File `.mcp.json` được commit vào Git, nên đừng ghi key thật vào đó. Dùng cú pháp `${TÊN_BIẾN}` để Claude Code lấy giá trị từ biến môi trường trên máy từng người. Vì lý do an toàn, Claude Code hỏi các bạn có chấp nhận các server trong `.mcp.json` hay không trước khi dùng; với repo của người khác, hãy đọc file này trước khi đồng ý, vì một server stdio là một lệnh chạy trên máy các bạn.

### Kiểm tra trong phiên bằng `/mcp`

Trong Claude Code, gõ `/mcp` để xem danh sách server, trạng thái kết nối và các tool của từng server. Server từ xa cần OAuth cũng đăng nhập từ đây. `/mcp reconnect <tên>` thử kết nối lại một server bị lỗi, `/mcp disable <tên>` tắt tạm một server mà không gỡ cấu hình.

Hai lưu ý nối với các phần trước:

- Tên tool của mọi MCP server được nạp vào context ngay từ đầu phiên. Gắn nhiều server không dùng tới là tự làm đầy context; dùng `/context` để xem mỗi server chiếm bao nhiêu và tắt cái không cần.
- Tool của MCP cũng đi qua hệ thống quyền. Rule `mcp__context7__*` trong `allow` cho phép mọi tool của server `context7` chạy không cần hỏi. Với server có quyền ghi (database chẳng hạn), đừng allow cả cụm như vậy.

---

## Demo: dựng frontend một mạng xã hội nhỏ

Giờ ghép mọi thứ lại. Các bạn sẽ dựng frontend của **Mini Social**: người dùng đăng bài ngắn, xem feed, xem trang profile. Chưa có backend; dữ liệu là mock data nằm trong frontend. Bài 8 sẽ viết backend cho chính project này.

![Hai màn hình Mini Social với cùng một bài của Linh trên feed và trên trang hồ sơ](hinh/07-mini-social.webp)

Hãy dùng bài “Hello Mini Social!” trong hình để hình dung phép thử ở cuối demo. Khi Linh đăng bài, người đọc thấy bài ở đầu feed và cũng tìm thấy nó tại `/u/linh`. Hai màn hình phải đọc cùng một nguồn dữ liệu.

Quy trình thực hành:

```mermaid
flowchart LR
    A["1. Viết context<br/>CLAUDE.md"] --> B["2. Viết rule frontend<br/>.claude/rules/frontend.md"]
    B --> C["3. Đặt quyền<br/>.claude/settings.json"]
    C --> D["4. Lập plan dự án<br/>docs/social-plan.md"]
    D --> E["5. Plan mode<br/>cho từng phase"]
    E --> F["6. Implement"]
    F --> G["7. Tự kiểm tra<br/>build + dev server"]
    G -- "lỗi" --> F
    G -- "đạt" --> H["8. Commit, /clear,<br/>sang phase kế"]
    H --> E
```

Kết thúc demo, thư mục project có dạng:

```text
social-network/
├── CLAUDE.md                  # context dự án
├── .claude/
│   ├── settings.json          # quyền: lệnh nào chạy không cần hỏi, file nào bị chặn
│   └── rules/
│       └── frontend.md        # rule cho code frontend
├── docs/
│   └── social-plan.md         # kế hoạch dự án
└── frontend/                  # ứng dụng web
```

### Bước 1: tạo project và khung frontend

Mở terminal thường:

```bash
mkdir social-network && cd social-network
git init
pnpm create vite@latest frontend --template react-ts
cd frontend && pnpm install && cd ..
```

Mình tự chạy lệnh khởi tạo thay vì giao cho agent, vì các công cụ khởi tạo project hay hỏi tương tác (chọn framework, có cài luôn không), mà agent xử lý câu hỏi tương tác kém. Việc nào chỉ là một lệnh có sẵn thì tự gõ cho nhanh. Nếu công cụ hỏi có chạy dev server ngay không thì chọn không.

Mở file `frontend/package.json` và xem mục `scripts` để biết tên các lệnh dev, build, lint mà template sinh ra. Các bước sau giả định chúng là `dev`, `build`, `lint`; nếu khác thì các bạn sửa lại cho khớp trong hai file sắp viết.

### Bước 2: viết file context dự án

Tạo `CLAUDE.md` ở gốc `social-network/`:

````markdown
# Mini Social

A small social network for learning: users write short posts, read a feed, and view profile pages.

## Layout
- `frontend/`: web app (Vite + React + TypeScript + Tailwind CSS v4)
- `backend/`: does not exist yet. The frontend uses mock data for now.
- `docs/social-plan.md`: the project plan. Read it before planning or implementing a feature.

## Commands (run inside `frontend/`)
- Install: `pnpm install`
- Dev server: `pnpm run dev` (serves http://localhost:5173)
- Build and typecheck: `pnpm run build`
- Lint: `pnpm run lint`

## Conventions
- Use `pnpm` only. Never use `npm` or `npx` (use `pnpm dlx` instead of `npx`).
- After changing code, run `pnpm run build` and fix every error before reporting done.
- Do not commit or push unless asked.
````

File này ngắn có chủ đích. Dòng về `pnpm` là thứ agent không tự biết nếu không ai nói: thiếu nó, agent rất hay chạy `npx` theo thói quen. Dòng yêu cầu build sau khi sửa là cách rẻ nhất để agent tự bắt lỗi import và lỗi kiểu dữ liệu, thay vì các bạn phải dán lỗi vào cho nó.

### Bước 3: viết rule cho frontend

Tạo `.claude/rules/frontend.md`:

````markdown
# Frontend rules

These rules apply to all code under `frontend/`.

## Stack
- Vite + React + TypeScript in strict mode. Function components and hooks only.
- Tailwind CSS v4 through the `@tailwindcss/vite` plugin. The CSS entry file contains `@import "tailwindcss";`.
  Do not create `tailwind.config.js` and do not use `@tailwind` directives.
- React Router for routing.
- No UI kit and no state management library unless the plan says so.

## Structure
- `src/pages/`: one file per route
- `src/components/`: reusable UI, one component per file
- `src/data/`: mock data and data-access functions
- `src/types.ts`: shared types (`User`, `Post`)

## Data access
- Pages and components never import mock data directly. They call functions in `src/data/api.ts`
  such as `getFeed()`, `createPost()`, `getUser()`.
- Every function in `src/data/api.ts` returns a Promise, so it can be replaced by real HTTP calls later.

## UI
- Mobile first: one centered column, max width 640px.
- Every interactive element is reachable by keyboard. Images have `alt` text.
- Show explicit loading, empty and error states.

## Verification
- After implementing, run `pnpm run build` inside `frontend/` and fix all errors.
- Never use `any` to silence a type error.
````

Vài điểm đáng chú ý trong rule này:

- **Ghi rõ cách cài Tailwind CSS v4.** Ghi rõ tên plugin Vite và dòng import trong file CSS mà trang đang dùng để agent có thể kiểm tra cài đặt ngay sau khi dựng project.
- **Tầng `src/data/api.ts`.** Đây là quyết định kiến trúc theo tinh thần Bài 5: giao diện không biết dữ liệu đến từ đâu. Khi Bài 8 có backend, các bạn chỉ thay ruột các hàm trong một file.
- **Mục Verification.** Rule cũng nhắc lại việc build, vì đây là điều kiện để agent tự sửa lỗi được.

Rule này chưa có `paths`, nên nó được nạp ngay từ đầu mọi phiên. Với một project chỉ có frontend thì như vậy là đúng. Khi project có thêm `backend/`, các bạn thêm frontmatter sau vào đầu file để rule chỉ nạp khi Claude làm việc trong `frontend/`:

```markdown
---
paths:
  - "frontend/**"
---
```

> **Lưu ý:** Rule có `paths` chỉ được nạp khi Claude **đọc hoặc sửa một file** khớp pattern. Nếu các bạn yêu cầu lập plan cho frontend mà Claude chưa mở file nào trong `frontend/`, rule chưa có trong context. Trong tình huống đó, nhắc thẳng file rule trong prompt bằng `@.claude/rules/frontend.md`.

### Bước 4: đặt quyền cho project

Tạo `.claude/settings.json`:

```json
{
  "permissions": {
    "allow": [
      "Bash(pnpm install)",
      "Bash(pnpm run build)",
      "Bash(pnpm run lint)",
      "Bash(pnpm run dev)"
    ],
    "ask": [
      "Bash(git push *)"
    ],
    "deny": [
      "Read(.env)",
      "Read(.env.*)"
    ]
  }
}
```

Cách đọc file này:

- **allow** gồm đúng những lệnh agent phải chạy lặp đi lặp lại để tự kiểm tra. Cho phép sẵn để nó không dừng lại hỏi ở mỗi vòng. Mình cố ý không cho `pnpm add *`: thêm thư viện mới là quyết định các bạn nên nhìn thấy.
- **ask** bắt Claude luôn hỏi trước khi `git push`, kể cả ở auto mode.
- **deny** chặn đọc các file `.env` ở mọi thư mục con. Project này chưa có file `.env`, nhưng Bài 8 sẽ có thông tin kết nối database, nên đặt rào từ bây giờ. Pattern `.env.*` chặn luôn cả `.env.example`; nếu muốn agent đọc được file mẫu thì các bạn liệt kê riêng từng file cần chặn.

Commit lần đầu để có điểm quay về:

```bash
git add -A && git commit -m "chore: scaffold frontend and add Claude Code config"
```

### Bước 5: mở Claude Code và kiểm tra cấu hình

```bash
claude
```

Chấp nhận hộp thoại tin thư mục, rồi kiểm tra ba thứ trước khi giao việc:

1. `/context all`: trong mục **Memory files** phải thấy `CLAUDE.md` của project. Nếu không thấy, các bạn đang chạy `claude` sai thư mục hoặc đặt file sai chỗ.
2. `/permissions`: các rule allow, ask, deny vừa viết phải hiện ra, kèm nguồn là settings của project.
3. `/status`: phương thức đăng nhập đúng là subscription.

Nếu đã có Context7 từ Bài 4, gõ `/mcp` để chắc server đang kết nối. Demo vẫn làm được khi không có nó, nhưng với Tailwind CSS v4 và React Router thì có tài liệu mới sẽ đỡ lỗi hơn.

Nếu thanh trạng thái hiện `⏵⏵ auto mode on` và các bạn muốn thấy từng bước agent làm, nhấn `Shift+Tab` để chuyển sang Manual.

### Bước 6: lập plan dự án thành file

Trước khi code, cho agent viết kế hoạch dự án ra file. Prompt:

```text
Read @CLAUDE.md and @.claude/rules/frontend.md, and look at the current state of `frontend/`.
Write a project plan to docs/social-plan.md for the MVP frontend. The plan must have:
- Goal and non-goals (no backend, no real auth: one hard-coded current user)
- Pages and routes: feed at `/`, profile at `/u/:username`
- Features: create a text post (max 280 characters), feed sorted newest first,
  like and unlike a post, profile header (avatar, name, bio) with that user's posts
- Data model: `User` and `Post` as TypeScript types, and the mock data set
- Component list for each page
- Phases: 1) Tailwind setup, app layout and routing; 2) feed and create post; 3) profile page.
  Each phase has acceptance criteria that can be checked by running the app.
Do not write any code. Ask me if a requirement is unclear.
```

Prompt này chỉ yêu cầu lập kế hoạch và dặn rõ không viết code. Phần "non-goals" quan trọng không kém phần tính năng: không nói rõ thì agent rất dễ tự thêm đăng nhập, dark mode hay infinite scroll.

Đọc file `docs/social-plan.md` vừa sinh ra. Đây là lúc sửa rẻ nhất: đổi một dòng trong plan nhanh hơn nhiều so với sửa code đã viết. Những chỗ nên soi:

- Data model có đủ trường để vẽ giao diện không (ví dụ `Post` có `likeCount` và trạng thái đã like của người dùng hiện tại chưa).
- Mỗi phase có tiêu chí nghiệm thu kiểm tra được bằng cách chạy app, không phải câu chung chung như "giao diện đẹp".
- Có tính năng nào agent tự thêm ngoài yêu cầu không. Có thì bảo nó bỏ.

Sửa xong, commit file plan rồi gõ `/clear` để bắt đầu phần implement với context sạch.

### Bước 7: phase 1 với plan mode

```text
/plan implement phase 1 of @docs/social-plan.md. After implementing, run the build,
then start the dev server in the background and confirm it starts without errors.
```

Nếu có Context7, thêm vào cuối prompt câu `use context7 for the Tailwind CSS v4 and React Router setup`.

Claude đọc plan, xem cấu trúc `frontend/` và trình bày các bước nó định làm: cài thư viện nào, sửa file nào, tạo file nào. Kiểm tra ba điểm:

1. Cách cài Tailwind có đúng như rule không (plugin `@tailwindcss/vite` trong `vite.config.ts`, dòng `@import "tailwindcss";` trong file CSS).
2. Cấu trúc thư mục có theo rule không.
3. Có bước nào vượt phạm vi phase 1 không.

Chỗ nào chưa ổn, chọn **No, keep planning** và nói rõ cần đổi gì, hoặc nhấn `Ctrl+G` để sửa thẳng bản plan. Khi đã ổn, lần đầu các bạn nên chọn **Yes, manually approve edits** để thấy từng thay đổi. Agent sẽ hỏi khi cài thư viện (`pnpm add ...` không nằm trong allow) và khi sửa file.

### Bước 8: để agent tự kiểm tra

Sau khi sửa code, agent chạy `pnpm run build` (không bị hỏi vì đã allow). Nếu build lỗi, nó đọc lỗi và tự sửa rồi build lại. Tiếp theo nó chạy `pnpm run dev` ở chế độ nền và đọc log của dev server.

Việc agent tự kiểm tra được tới đâu:

| Loại lỗi | Agent tự bắt được nhờ | Các bạn cần làm |
|---|---|---|
| Lỗi kiểu dữ liệu, import sai | `pnpm run build` | Không cần làm gì |
| Lỗi cấu hình, lỗi biên dịch lúc chạy | Log của dev server | Không cần làm gì |
| Lỗi runtime trong trình duyệt | Không tự thấy | Mở DevTools, copy lỗi trong Console và dán vào |
| Giao diện lệch, khó dùng | Không tự thấy | Mô tả cụ thể hoặc dán ảnh chụp màn hình |

Mở `http://localhost:5173` trong trình duyệt và đối chiếu với tiêu chí nghiệm thu của phase 1 trong plan. Gặp lỗi trong Console thì dán nguyên văn vào Claude Code:

```text
The page is blank. Browser console shows:
<dán nguyên văn lỗi vào đây>
```

Muốn đưa ảnh chụp màn hình, copy ảnh rồi nhấn `Ctrl+V` trong ô nhập (`Alt+V` trên Windows và WSL). Claude Code cũng có tích hợp với Chrome để agent tự mở trang và đọc Console; khi đã quen vòng làm việc cơ bản, các bạn xem [tài liệu về Chrome](https://code.claude.com/docs/en/chrome).

Gõ `/tasks` để xem các việc đang chạy nền, gồm cả dev server, và dừng cái không cần. Các bạn có thể để dev server chạy suốt các phase sau; Vite tự nạp lại khi file thay đổi.

Khi phase 1 đạt:

```text
! git add -A && git commit -m "feat: app layout and routing"
```

### Bước 9: phase 2 và phase 3

Gõ `/clear`, rồi làm phase 2 theo đúng cách cũ:

```text
/plan implement phase 2 of @docs/social-plan.md. After implementing, run the build
and check the dev server log for errors.
```

Phase 2 là phần có nhiều logic nhất (form đăng bài, giới hạn 280 ký tự, sắp xếp feed, like và unlike), nên đọc plan kỹ hơn. Kiểm tra agent có đi qua `src/data/api.ts` như rule yêu cầu không; nếu thấy component import thẳng mock data, bảo nó sửa ngay lúc còn ít code. Từ phase này, khi đã tin hướng đi, các bạn có thể duyệt plan bằng lựa chọn không hỏi từng thay đổi rồi review bằng `/diff` sau.

Tự thử trên trình duyệt theo tiêu chí nghiệm thu: đăng một bài và thấy nó lên đầu feed, thử nhập quá 280 ký tự, like rồi unlike, đăng bài rỗng. Commit, `/clear`, rồi làm phase 3:

```text
/plan implement phase 3 of @docs/social-plan.md. After implementing, run the build
and check the dev server log for errors.
```

Phase 3 dựng trang profile: phần đầu trang (avatar, tên, bio) và danh sách bài của người đó. Thử mở profile của người dùng hiện tại, của một người khác, và một username không tồn tại để xem trạng thái lỗi.

Nếu ở phase nào agent làm hỏng thứ đang chạy, đừng cố sửa chồng lên: `/rewind`, chọn prompt ngay trước đó, **Restore code and conversation**, rồi viết lại prompt rõ hơn.

### Bước 10: chốt lại

Sau phase 3, kiểm tra tổng thể rồi commit:

```text
Run the build and the linter, fix anything that fails, then summarize which acceptance
criteria in docs/social-plan.md are met and which are not.
```

Yêu cầu agent đưa bằng chứng (lệnh đã chạy và output), đừng chỉ nhận một câu "đã xong". Sau đó dừng dev server bằng `/tasks`, commit và thoát bằng `/exit`.

Trạng thái project lúc này là thứ Bài 8 dùng tiếp:

- Thư mục `frontend/` có giao diện cơ bản chạy được: feed, đăng bài, trang profile.
- `CLAUDE.md` là context dự án và `docs/social-plan.md` là kế hoạch dự án.
- `.claude/rules/frontend.md` là rule mà agent phải theo khi viết frontend.
- `.claude/settings.json` cho phép sẵn các lệnh build, lint, dev và chặn đọc `.env`.
- Các bạn đã biết gắn MCP server bằng `claude mcp add` và kiểm tra bằng `/mcp`.

### Nhận xét sau demo

- Phần lớn thời gian của các bạn nằm ở bước 2, 3, 4 và 6, tức là trước khi có dòng code nào. Đó là chỗ đáng đầu tư: ba file ngắn này quyết định chất lượng mọi lượt sinh code về sau.
- Mỗi lần agent làm sai một điều mà đáng ra nó phải biết, hãy hỏi "thiếu dòng nào trong `CLAUDE.md` hoặc rule?" rồi bổ sung, thay vì chỉ sửa trong hội thoại. Sửa trong hội thoại thì phiên sau nó lại sai đúng chỗ đó.
- Trong cả demo, các bạn gõ đi gõ lại gần như cùng một prompt cho ba phase. Một prompt lặp lại như vậy là ứng viên tốt để đóng gói thành lệnh riêng, và đó là chủ đề mở đầu của Bài 8.

---

## Những phần để dành cho bài sau

Claude Code còn nhiều cơ chế mở rộng mà bài này chỉ nhắc tên. [Bài 8](08-claude-code-skills-subagent-hooks.md) đi vào chi tiết:

- **Skills và slash command riêng**: đóng gói một prompt hoặc quy trình lặp lại thành lệnh `/tên-lệnh`.
- **Subagent**: giao một việc cho agent phụ chạy trong context riêng, để phần đọc file và nghiên cứu không làm đầy context chính.
- **Hooks**: chạy lệnh shell tự động trước hoặc sau hành động của Claude, dùng để ép những quy tắc không được có ngoại lệ.
- **Plugin**: gói skills, subagent, hooks và MCP server lại để chia sẻ.

---

## Lỗi thường gặp và mẹo

- **Bị tính tiền theo token dù đã mua gói.** Gần như luôn do biến `ANTHROPIC_API_KEY`. Kiểm tra bằng `/status`, xoá biến môi trường rồi mở lại. Chi tiết ở [phần đăng nhập](#cài-đặt-và-đăng-nhập).
- **Gõ `claude` báo không tìm thấy lệnh.** Mở một cửa sổ terminal mới sau khi cài. Nếu vẫn lỗi thì thư mục cài chưa nằm trong PATH; chạy `claude doctor` sau khi sửa để kiểm tra.
- **Agent không theo `CLAUDE.md`.** Chạy `/context all` xem file có được nạp không. Nếu có mà vẫn không theo: file quá dài, chỉ dẫn mơ hồ, hoặc có hai chỉ dẫn mâu thuẫn. Viết thêm chữ IMPORTANT thường không giúp gì; rút ngắn file và viết cụ thể hơn thì có.
- **Agent quên điều đã dặn sau một phiên dài.** Điều đó chỉ được nói trong hội thoại và đã bị tóm tắt mất khi compact. Đưa nó vào `CLAUDE.md` hoặc rule.
- **Rule có `paths` không có tác dụng.** Rule chỉ nạp khi Claude đọc hoặc sửa file khớp pattern. Kiểm tra pattern, và nhớ rằng lệnh Bash tạo file không kích hoạt rule.
- **Rule allow không ăn.** Kiểm tra bằng `/permissions`. Các nguyên nhân hay gặp: chưa chấp nhận tin thư mục; lệnh agent chạy khác chuỗi trong rule (ví dụ agent chạy `pnpm build` còn rule ghi `pnpm run build`); hoặc có rule ask, deny khớp trước.
- **Agent chạy `npx` hoặc `npm` trong project dùng `pnpm`.** Nhấn `Esc`, nhắc lại, và quan trọng hơn là ghi quy ước vào `CLAUDE.md`.
- **Trang chạy nhưng class Tailwind chưa có tác dụng.** Kiểm tra plugin Vite, file CSS đầu vào và phiên bản package theo hướng dẫn ở Bài 2.
- **`/rewind` không khôi phục được file.** File đó bị đổi bởi lệnh Bash chứ không phải tool sửa file. Dùng Git để lấy lại.
- **Dev server chiếm cổng sau nhiều lần chạy.** Gõ `/tasks` và dừng các tiến trình nền cũ trước khi cho agent chạy cái mới. Tiến trình nền tự được dọn khi thoát Claude Code.
- **Context đầy nhanh bất thường.** Chạy `/context` để tìm thủ phạm. Thường là MCP server có quá nhiều tool, output lệnh quá dài, hoặc dùng `@` cho file lớn không cần thiết.
- **Dùng `/clear` thường xuyên.** Giữa hai việc không liên quan, `/clear` gần như miễn phí và giúp việc sau không phải trả tiền cho lịch sử của việc trước.
- **Đặt tên phiên cho việc dài ngày.** `/rename payment-refactor` rồi hôm sau `claude --resume payment-refactor`.

---

## Câu hỏi thường gặp

**Dùng Claude Code có cần biết lập trình không?**
Có. Agent viết code nhanh, nhưng các bạn là người review plan, đọc diff và quyết định kiến trúc. Trong demo, chỗ quyết định chất lượng là ba file các bạn tự viết và những lần các bạn soi plan.

**Nên dùng CLI hay extension VS Code?**
Tính năng lõi giống nhau, và hai thứ dùng chung `CLAUDE.md`, settings, MCP. CLI đầy đủ nhất và là thứ tài liệu mô tả kỹ nhất. Extension tiện ở chỗ xem diff cạnh code và bôi chọn để hỏi. Nhiều người mở cả hai: chạy `claude` trong terminal tích hợp của VS Code.

**Gói Pro có đủ dùng không?**
Tuỳ lượng việc. Hạn mức tính theo token nên không có con số prompt cố định. Các bạn theo dõi bằng `/usage`; nếu thường xuyên chạm hạn mức năm giờ thì cân nhắc gói cao hơn, hoặc hạ model xuống `sonnet` cho các việc đơn giản. So sánh các gói ở [claude.com/pricing](https://claude.com/pricing).

**`CLAUDE.md` và `AGENTS.md`, dùng cái nào?**
Nếu team chỉ dùng Claude Code thì `CLAUDE.md`. Nếu team dùng nhiều agent, giữ nội dung chung trong `AGENTS.md`; Claude Code đọc file đó khi project không có `CLAUDE.md`. Cần thêm chỉ dẫn riêng cho Claude Code thì tạo `CLAUDE.md` với dòng `@AGENTS.md` ở đầu rồi viết phần riêng bên dưới.

**`/compact` và `/clear` khác nhau thế nào?**
`/compact` giữ lại cùng hội thoại nhưng thay lịch sử bằng bản tóm tắt, dùng khi còn làm tiếp cùng việc. `/clear` mở hội thoại mới với context trống, dùng khi sang việc khác. Hội thoại cũ sau `/clear` vẫn mở lại được bằng `/resume`.

**Auto mode có an toàn không?**
An toàn hơn việc tắt hết kiểm tra, kém an toàn hơn việc các bạn tự duyệt từng bước. Nó dùng một model để phán đoán hành động nào rủi ro, và phán đoán có thể sai. Những thứ tuyệt đối không được xảy ra thì đặt vào rule `deny` hoặc `ask`, vì hai loại rule này có hiệu lực ở mọi mode.

**Rule `deny` cho `.env` đã đủ bảo vệ secret chưa?**
Chưa hẳn. Rule chặn tool đọc file và các lệnh đọc file quen thuộc, nhưng một script do agent viết vẫn có thể tự mở file. Muốn có giới hạn ở mức hệ điều hành cho lệnh shell, các bạn bật sandbox bằng lệnh `/sandbox` (macOS, Linux, WSL2). Và đừng bao giờ để credential production trên máy mà agent chạy.

**Checkpoint có thay được Git không?**
Không. Checkpoint chỉ theo dõi file do tool sửa file của Claude thay đổi, trong phạm vi một phiên. Git mới là lịch sử lâu dài và là thứ cứu các bạn khi một lệnh Bash xoá nhầm file.

**Có nên gắn thật nhiều MCP server cho tiện?**
Không. Mỗi server thêm tên tool vào context ở mọi phiên, và thêm một bề mặt rủi ro. Gắn cái các bạn dùng thật, tắt tạm cái chưa cần bằng `/mcp disable <tên>`.

---

## Bài tập thực hành

**Bài 1. Kiểm tra cách tính tiền.** Cài Claude Code, đăng nhập bằng subscription, chạy `/status` và `/usage`. Sau đó mở một terminal khác, đặt thử `export ANTHROPIC_API_KEY=test` (giá trị giả), chạy `claude` và quan sát câu hỏi về API key; **từ chối**, rồi xoá biến đi.
*Tiêu chí đạt:* các bạn chỉ ra được dòng nào trong `/status` cho biết phương thức đăng nhập, và giải thích được vì sao đồng ý với câu hỏi kia sẽ làm phát sinh tiền theo token.

**Bài 2. Viết `CLAUDE.md` cho một project có sẵn.** Chọn một project cũ của các bạn, chạy `/init`, rồi rút file sinh ra xuống dưới 40 dòng: chỉ giữ lệnh kiểm tra, quy ước không suy ra được từ code, và các bẫy.
*Tiêu chí đạt:* `/context all` hiện file trong mục Memory files; mở một phiên mới và hỏi "how do I run a single test file here?", Claude trả lời đúng lệnh mà không phải đọc thêm file nào.

**Bài 3. Thử hệ thống quyền.** Trong project demo, chuyển sang Manual mode. Yêu cầu Claude "run the build", rồi "show me the content of frontend/.env" (tạo trước một file `.env` chứa một dòng giả), rồi "push to origin".
*Tiêu chí đạt:* lệnh build chạy không hỏi; việc đọc `.env` bị chặn; `git push` bị hỏi. Các bạn giải thích được mỗi kết quả do rule nào trong `.claude/settings.json` quyết định, và chỉ ra chúng trong `/permissions`.

**Bài 4. Thêm tính năng bằng plan mode.** Thêm tính năng comment vào Mini Social: cập nhật `docs/social-plan.md` thêm một phase 4 có tiêu chí nghiệm thu, rồi dùng `/plan` để implement. Trong lúc làm, cố ý dùng `/rewind` một lần để quay lại và thử một cách thiết kế giao diện khác.
*Tiêu chí đạt:* `pnpm run build` không lỗi; comment đi qua `src/data/api.ts` chứ không import thẳng mock data; các bạn mô tả được `/rewind` đã khôi phục những gì và không khôi phục những gì.

**Bài 5. Đo context.** Trong project demo, chạy `/context` ở đầu một phiên mới và ghi lại các mục lớn nhất. Gắn thêm một MCP server bất kỳ ở scope `local`, mở phiên mới và chạy lại `/context`. Sau đó gỡ server bằng `claude mcp remove`.
*Tiêu chí đạt:* các bạn nêu được MCP server đó thêm bao nhiêu token vào context lúc khởi động, và server được lưu ở file nào với scope `local`.

---

## Tóm tắt

- **Claude Code** là coding agent của Anthropic, chạy cùng một engine trên terminal, VS Code, JetBrains, desktop app và web. `CLAUDE.md`, settings và MCP server dùng chung cho mọi giao diện.
- **Đăng nhập bằng subscription** cho chi phí biết trước. Bẫy lớn nhất là biến môi trường `ANTHROPIC_API_KEY`: đồng ý dùng nó là chuyển sang tính tiền theo token, và `claude -p` luôn dùng nó. Kiểm tra bằng `/status`, theo dõi hạn mức bằng `/usage`.
- **Vòng làm việc:** mô tả việc cụ thể, duyệt thay đổi, nhắc file bằng `@`, chạy lệnh bằng `!`, nhấn `Esc` ngay khi agent đi sai, `/rewind` để quay lại. Sửa hai lần chưa được thì `/clear` và viết prompt mới.
- **`CLAUDE.md`** là master context được nạp ở mọi phiên, có phạm vi user, project và local. Giữ dưới 200 dòng, viết cụ thể, chỉ chứa thứ agent không tự đọc ra từ code. `/init` sinh bản đầu. Rule theo chủ đề đặt trong `.claude/rules/`, có thể giới hạn bằng `paths`. **Auto memory** là ghi chú do Claude tự viết; quản lý bằng `/memory`.
- **Quyền** có hai lớp. Permission mode đặt mức nền: Manual, acceptEdits, plan, auto, dontAsk, bypassPermissions; đổi bằng `Shift+Tab`. Permission rule (`allow`, `ask`, `deny`) trong `settings.json` cho phép hoặc chặn từng lệnh, xét theo thứ tự deny, ask, allow. Deny và ask có hiệu lực ở mọi mode. Settings có ba phạm vi: user, project, project local.
- **Plan mode** cho agent nghiên cứu và đề xuất trước khi sửa. Vào bằng `Shift+Tab` hoặc `/plan`, sửa plan bằng `Ctrl+G`, duyệt rồi mới implement.
- **Context và phiên:** `/context` để xem, `/compact` để tóm tắt, `/clear` để làm mới, `/resume` và `claude --continue` để quay lại, `/rewind` để hoàn tác. Chỉ dẫn trong file sống sót qua compact; chỉ dẫn trong hội thoại thì không chắc. Checkpoint không theo dõi thay đổi do lệnh Bash gây ra, nên vẫn cần Git.
- **Model và effort:** `/model` với các alias `opus`, `sonnet`, `haiku`, `fable`, `opusplan`; `/effort` từ `low` tới `max`; từ khoá `ultrathink` cho một lượt cần nghĩ kỹ.
- **MCP:** `claude mcp add` với ba scope local, project (`.mcp.json`), user; kiểm tra bằng `/mcp`. Không ghi key vào `.mcp.json`, và chỉ gắn server thật sự dùng.
- **Demo Mini Social** đi theo quy trình của khoá: viết `CLAUDE.md`, viết rule frontend, đặt quyền, lập `docs/social-plan.md`, rồi với từng phase dùng plan mode, implement, tự kiểm tra bằng build và dev server, commit, `/clear`. Project này là điểm xuất phát của Bài 8.

---

[← Bài trước](06-tro-ly-ai-tu-chu-openclaw-hermes.md) · [Mục lục](README.md) · [Bài tiếp →](08-claude-code-skills-subagent-hooks.md)
