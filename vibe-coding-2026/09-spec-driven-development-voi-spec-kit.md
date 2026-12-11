# Bài 9: Spec-driven development với Spec Kit

[← Bài trước](08-claude-code-skills-subagent-hooks.md) · [Mục lục](README.md) · [Bài tiếp →](10-tong-ket-poc-va-kinh-nghiem.md)

Tới bài này các bạn đã biết giao việc cho coding agent, viết context cho dự án và đóng gói quy trình thành skill. Bài này ghép các mảnh đó thành một cách làm có tên riêng: **spec-driven development**, tức viết đặc tả (spec) trước rồi mới cho AI viết code theo đặc tả đó. Trình tự của bài: vì sao nên viết spec trước, tự làm cả luồng bằng prompt thuần, sau đó dùng **Spec Kit** của GitHub để chạy cùng luồng ấy một cách bài bản, làm một demo trọn vẹn với Claude Code, và cuối cùng là đánh giá khi nào bộ công cụ này đáng dùng, khi nào nó quá nặng so với việc cần làm.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Vì sao viết spec trước khi viết code](#vì-sao-viết-spec-trước-khi-viết-code)
- [Tự làm luồng spec bằng prompt](#tự-làm-luồng-spec-bằng-prompt)
- [Spec Kit là gì](#spec-kit-là-gì)
- [Cài đặt và khởi tạo Spec Kit](#cài-đặt-và-khởi-tạo-spec-kit)
- [Các lệnh của Spec Kit](#các-lệnh-của-spec-kit)
- [Demo website mô phỏng flash sale](#demo-website-mô-phỏng-flash-sale)
- [Chỉnh giao diện theo ảnh mẫu](#chỉnh-giao-diện-theo-ảnh-mẫu)
- [Đánh giá Spec Kit](#đánh-giá-spec-kit)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Giải thích được spec-driven development là gì và vì sao tách "muốn xây gì, vì sao" khỏi "xây bằng gì".
- Tự chạy được luồng spec → plan → tasks → implement chỉ bằng prompt, không cần cài thêm công cụ nào.
- Cài được Specify CLI, khởi tạo Spec Kit cho coding agent của mình và đọc hiểu những file nó sinh ra.
- Chạy được chuỗi lệnh constitution → specify → plan → tasks → implement → converge trên một project thật, và biết các lệnh tuỳ chọn clarify, checklist, analyze dùng lúc nào.
- Chỉnh được giao diện theo ảnh mẫu bằng hai cách.
- Tự quyết định được khi nào nên dùng Spec Kit và khi nào một prompt trực tiếp là đủ.

## Chuẩn bị

- Kiến thức của các bài trước: context cho dự án ở [Bài 3](03-context-engineering-cho-du-an.md), Claude Code ở [Bài 7](07-claude-code-co-ban.md), skill ở [Bài 8](08-claude-code-skills-subagent-hooks.md).
- Claude Code đã cài và đăng nhập. Demo trong bài dùng Claude Code; các coding agent khác vẫn làm theo được, chỉ khác cú pháp gọi lệnh (xem bảng ở phần [Các lệnh của Spec Kit](#các-lệnh-của-spec-kit)).
- Python 3.11 trở lên và `uv` (trình quản lý package của Python) để cài Specify CLI.
- Node.js 20.19 trở lên hoặc 22.12 trở lên, là yêu cầu của Vite 8 dùng trong demo.
- Git, để commit sau mỗi bước và quay lại được khi AI đi sai.
- Một chatbot đọc được ảnh (chatbot nào các bạn đang dùng cũng được) cho phần chỉnh giao diện theo ảnh mẫu.

Các lệnh trong bài được đối chiếu với Specify CLI 1.4.5, Vite 8 và Tailwind CSS v4. Spec Kit phát hành rất thường xuyên, nên khi thấy khác biệt các bạn lấy [tài liệu chính thức của Spec Kit](https://github.github.io/spec-kit/) làm chuẩn.

---

## Vì sao viết spec trước khi viết code

Cách làm quen thuộc nhất với coding agent là gõ một câu mô tả rồi để nó viết code luôn. Với việc nhỏ thì ổn. Với việc lớn hơn, cách này có một điểm yếu cố hữu: câu mô tả của các bạn luôn thiếu chi tiết, và **mọi chỗ thiếu đều được AI tự điền bằng phỏng đoán**. Các bạn chỉ phát hiện những phỏng đoán đó khi đã có vài chục file code, lúc việc sửa đã đắt.

Ví dụ câu "làm trang flash sale có đếm ngược" để ngỏ rất nhiều câu hỏi: hết giờ thì ẩn sản phẩm hay hiện chữ "đã kết thúc"? Có nhiều phiên sale cùng lúc không? Giá hiển thị theo đơn vị nào? Sản phẩm hết hàng thì trông ra sao? AI sẽ chọn một đáp án cho từng câu mà không hỏi các bạn.

Spec-driven development đảo thứ tự lại: các quyết định được viết ra và duyệt **trước** khi có code.

![Bên trái căn nhà xây ngay bị lệch và phải tháo làm lại, bên phải bản vẽ được sửa trước rồi căn nhà đứng thẳng và đủ cửa](hinh/09-spec-truoc.webp)

```mermaid
flowchart TB
    subgraph A["Prompt rồi code luôn"]
        A1["Một câu mô tả"] --> A2["AI tự đoán phần còn thiếu"] --> A3["Code"] --> A4["Phát hiện đoán sai<br/>khi đã có nhiều code"]
    end
    subgraph B["Viết spec trước"]
        B1["Một câu mô tả"] --> B2["Spec: xây gì, vì sao"] --> B3["Con người đọc và sửa"] --> B4["Plan: xây bằng gì"] --> B5["Tasks"] --> B6["Code"]
    end
```

Cách làm này cho các bạn bốn thứ:

- **Điểm kiểm tra rẻ.** Sửa một dòng trong spec nhanh hơn nhiều so với sửa mười file code. Đọc spec cũng là cách nhanh nhất để biết AI đã hiểu yêu cầu thế nào.
- **Tách "cái gì" khỏi "bằng gì".** Spec chỉ nói về hành vi mà người dùng thấy và lý do cần nó. Công nghệ nằm ở plan. Khi đổi công nghệ, các bạn làm lại từ plan, còn spec giữ nguyên.
- **Context bền hơn một phiên chat.** Spec, plan và danh sách task là file nằm trong repo. Mở phiên mới, đổi model hay đổi công cụ thì agent vẫn đọc lại được, đúng tinh thần context engineering ở [Bài 3](03-context-engineering-cho-du-an.md).
- **Việc được chia nhỏ.** Một danh sách task có thứ tự giúp agent làm từng phần, và giúp các bạn dừng lại kiểm tra giữa chừng.

Cái giá là thời gian và token: trước khi có dòng code đầu tiên, AI đã phải sinh ra vài file tài liệu, và các bạn phải đọc chúng. Phần [Đánh giá Spec Kit](#đánh-giá-spec-kit) sẽ bàn kỹ khi nào cái giá này đáng trả.

---

## Tự làm luồng spec bằng prompt

Trước khi cài bất cứ thứ gì, các bạn nên tự chạy luồng này bằng prompt thuần một lần. Làm vậy để thấy rõ: spec-driven development là một **cách làm việc**, không phải một tính năng của công cụ nào. Các bạn có thể làm trong một chatbot, nhưng làm trong coding agent thì tiện hơn vì kết quả được ghi thẳng thành file.

Ví dụ ở đây là một website cho cửa hàng thú cưng. Mở Claude Code trong một thư mục trống và đi lần lượt bốn bước.

### Bước 1: viết spec

Các bạn không cần biết viết user story hay success metrics. Chỉ cần nêu cấu trúc mong muốn và để AI điền nội dung:

```text
Viết spec cho một sản phẩm MVP và lưu vào docs/spec.md. Spec gồm các phần:

1. Core features: 5 đến 10 chức năng. Mỗi dòng theo mẫu "tên module: mô tả ngắn".
2. User stories: khoảng 5 story. Mỗi story theo mẫu
   "Là [vai trò], tôi muốn [hành động] để [lợi ích]", kèm tiêu chí chấp nhận.
3. Success metrics: các chỉ số đo được.
4. Assumptions: những điều bạn tự giả định vì tôi chưa nói.

Chỉ mô tả sản phẩm làm gì và vì sao. Không nhắc tới công nghệ.

Sản phẩm: website bán hàng cho một cửa hàng thú cưng.
```

Phần ghi mẫu câu chính là **output format** các bạn đã học ở [Bài 1](01-llm-va-prompting-co-ban.md). Phần Assumptions là chỗ đáng đọc nhất: nó buộc AI nói ra những phỏng đoán mà bình thường nó im lặng đưa vào code. Các bạn đọc file, sửa những chỗ không đúng ý, rồi mới đi tiếp.

### Bước 2: lập plan

Lúc này mới đưa công nghệ vào:

```text
Đọc docs/spec.md rồi lập kế hoạch triển khai, lưu vào docs/plan.md.
Tech stack: React, Vite, Tailwind CSS. Chưa cần backend, dữ liệu mock bằng file JSON.
Plan gồm: cấu trúc thư mục, danh sách component, mô hình dữ liệu, và các giai đoạn (phase) triển khai.
Chưa viết code.
```

Câu "chưa viết code" quan trọng: nếu thiếu, nhiều agent sẽ làm luôn. Trong Claude Code, các bạn có thể bật plan mode đã học ở [Bài 7](07-claude-code-co-ban.md) cho bước này.

### Bước 3: chia task

```text
Từ docs/plan.md, chia phase 1 thành các task nhỏ và lưu vào docs/tasks.md.
Mỗi task là một dòng checkbox Markdown, có mã (T001, T002...), nêu rõ file sẽ tạo hoặc sửa,
và xếp theo thứ tự phụ thuộc.
```

### Bước 4: implement từng phần

```text
Thực hiện các task T001 đến T005 trong docs/tasks.md. Xong task nào thì đánh dấu [x] task đó.
Dừng lại sau T005 để tôi kiểm tra.
```

Bốn prompt này đã là một quy trình spec-driven hoàn chỉnh. Nguyên tắc chung: chia nhỏ ra, cụ thể hoá từng tầng, và tầng sau luôn đọc lại file của tầng trước.

### Cách làm tay thiếu gì

Làm tay vài lần, các bạn sẽ thấy mấy chỗ bất tiện:

- Mỗi lần phải gõ lại prompt, và mỗi lần gõ một kiểu nên file sinh ra không đồng nhất.
- Không có template chung, nên spec của tính năng này và tính năng kia khác cấu trúc nhau.
- Không có bước nào kiểm tra spec, plan và tasks có khớp nhau không.
- Nguyên tắc chung của dự án (chuẩn code, yêu cầu về test, về hiệu năng) phải nhắc lại ở từng prompt.

Các bạn có thể tự giải quyết bằng cách viết bốn prompt trên thành bốn skill như ở [Bài 8](08-claude-code-skills-subagent-hooks.md). Spec Kit chính là một bộ skill như vậy, đã được viết sẵn và trau chuốt kỹ.

---

## Spec Kit là gì

**Spec Kit** là bộ công cụ mã nguồn mở của GitHub (repo [github/spec-kit](https://github.com/github/spec-kit), giấy phép MIT) dành cho spec-driven development. Nó gồm hai phần:

- **Specify CLI**, lệnh `specify` chạy trong terminal. Việc chính của nó là chép một bộ file vào project của các bạn.
- **Bộ file được chép vào**: các prompt dài viết theo từng bước, các template cho spec, plan, tasks, và vài script phụ trợ.

Điều cần nhớ nhất: Spec Kit **không phải là agent và cũng không phải là AI**. Nó không gọi model nào. Mọi việc suy nghĩ và viết code vẫn do coding agent của các bạn làm; Spec Kit chỉ cung cấp cho agent đó một quy trình đã viết sẵn. Vì chỉ là prompt và template, nó dùng được với hầu hết coding agent: tài liệu liệt kê hơn 40 integration, trong đó có Claude Code, GitHub Copilot, Codex CLI, opencode và Devin for Terminal.

Mở một file skill mà Spec Kit cài vào, các bạn sẽ gặp lại đúng những thứ đã học ở Bài 8:

- Phần header khai báo `name`, `description`, `argument-hint`.
- Chỗ nhận đầu vào qua `$ARGUMENTS`.
- Một outline các bước agent phải làm, trong đó có bước nạp context: đọc file constitution và các file của tính năng đang làm.
- Lời gọi tới script trong `.specify/scripts/` để làm những việc cơ học như xác định thư mục của tính năng hiện tại.
- Một danh sách "Done When" để agent tự kiểm trước khi báo xong.

Spec Kit dùng rất nhiều **meta-prompt**, tức prompt hướng dẫn cách điền một template. Ví dụ template của plan chứa sẵn ba phương án cấu trúc project (một project đơn, web có frontend và backend, mobile kèm API) cùng chỉ dẫn "xoá các phương án không dùng". Khi agent thấy yêu cầu không cần backend, nó giữ phương án phù hợp và xoá hai phương án còn lại.

Ngoài quy trình spec-driven development có sẵn, Spec Kit còn có hai quy trình cài thêm dưới dạng extension là sửa lỗi (`specify extension add bug`) và đánh giá ý tưởng (`specify extension add assess`). Bài này chỉ dùng quy trình chính.

---

## Cài đặt và khởi tạo Spec Kit

### Cài Specify CLI

Tài liệu của Spec Kit khuyên dùng `uv`:

```bash
# Cài uv nếu máy chưa có (macOS, Linux)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Cài Specify CLI thành một lệnh dùng lâu dài
uv tool install specify-cli

# Kiểm tra lệnh đã có và xem phiên bản
specify version
```

Trên Windows, các bạn cài `uv` bằng `winget install --id=astral-sh.uv -e`. Nếu quen dùng `pipx` thì `pipx install specify-cli` cũng được. Nếu chỉ muốn chạy thử một lần mà không cài hẳn, dùng `uvx`:

```bash
uvx --from git+https://github.com/github/spec-kit.git specify init --here --integration claude
```

Để biết đã có bản mới hơn hay chưa, chạy `specify self check`. Lệnh này chỉ đọc, không thay đổi gì trên máy.

> **Lưu ý:** `uv tool install specify-cli` giữ nguyên bản đang có nếu máy đã cài Specify CLI từ lâu, kể cả khi đã có bản mới. Nếu `specify init` báo `No such option: --integration`, bản trên máy đã quá cũ: cài đè bằng `uv tool install --force specify-cli`.

### Khởi tạo trong project

Lệnh khởi tạo có hai dạng:

```bash
# Tạo thư mục project mới
specify init flash-sale --integration claude

# Hoặc khởi tạo ngay trong thư mục hiện tại
specify init --here --integration claude
```

| Tham số | Ý nghĩa |
|---|---|
| `--integration <khoá>` | Chọn coding agent. Nếu bỏ qua, lệnh hiện danh sách để các bạn chọn. |
| `--here` | Khởi tạo ngay trong thư mục hiện tại. Viết `specify init .` cũng cho kết quả tương tự. |
| `--script sh\|ps\|py` | Chọn loại script phụ trợ: Bash, PowerShell hoặc Python. Mặc định theo hệ điều hành. |
| `--force` | Xác nhận gộp vào một thư mục đã có file. |
| `--non-interactive` | Không hỏi gì cả, dùng giá trị mặc định. Dành cho CI hoặc khi để một agent chạy lệnh này. |
| `--ignore-agent-tools` | Bỏ qua bước kiểm tra coding agent đã được cài trên máy hay chưa. |

Khoá của một số integration phổ biến: `claude` (Claude Code), `copilot` (GitHub Copilot), `codex` (Codex CLI), `opencode`, `devin` (Devin for Terminal). Danh sách đầy đủ nằm ở [trang integration](https://github.github.io/spec-kit/integrations/index.html); trong một project đã khởi tạo, các bạn xem bằng `specify integration list`.

> **Lưu ý:** Khi thêm Spec Kit vào một project đã có code, các bạn commit hết thay đổi trước rồi mới chạy `specify init --here --force --integration <khoá>`. `--force` có thể ghi đè các file trùng đường dẫn với file mà Spec Kit quản lý. Lệnh không đụng tới phần code còn lại và cũng không tự viết spec cho những gì đã có. Xem [hướng dẫn cho project có sẵn](https://github.github.io/spec-kit/how-to/existing-projects.html).

### Spec Kit sinh ra những gì

Với `--integration claude`, một thư mục trống sau khi khởi tạo có cấu trúc như sau:

```text
flash-sale/
├── .claude/
│   └── skills/
│       ├── speckit-constitution/SKILL.md
│       ├── speckit-specify/SKILL.md
│       ├── speckit-clarify/SKILL.md
│       ├── speckit-plan/SKILL.md
│       ├── speckit-checklist/SKILL.md
│       ├── speckit-tasks/SKILL.md
│       ├── speckit-analyze/SKILL.md
│       ├── speckit-implement/SKILL.md
│       └── speckit-converge/SKILL.md
└── .specify/
    ├── memory/
    │   └── constitution.md        # nguyên tắc chung, lúc đầu là template rỗng
    ├── templates/                 # spec, plan, tasks, checklist, constitution
    ├── scripts/bash/              # script mà các skill gọi
    ├── workflows/                 # workflow tự động hoá, bài này không dùng
    ├── integrations/              # manifest ghi lại các file Spec Kit đã cài
    ├── init-options.json
    └── integration.json
```

Hai nơi cần phân biệt:

- `.claude/skills/` là phần dành riêng cho Claude Code. Với agent khác, thư mục này đổi theo agent đó, ví dụ `.github/skills/` cho GitHub Copilot hay `.agents/skills/` cho Codex CLI.
- `.specify/` là phần dùng chung cho mọi agent.

Khi bắt đầu làm tính năng đầu tiên, sẽ có thêm thư mục `specs/` ở gốc project. Mỗi tính năng nằm trong một thư mục đánh số:

```text
specs/
└── 001-flash-sale-countdown/
    ├── spec.md                  # do specify tạo
    ├── checklists/
    │   └── requirements.md      # do specify tạo, tự chấm chất lượng spec
    ├── plan.md                  # do plan tạo
    ├── research.md              # do plan tạo
    ├── data-model.md            # do plan tạo
    ├── quickstart.md            # do plan tạo
    ├── contracts/               # do plan tạo, khi project có giao diện với bên ngoài
    └── tasks.md                 # do tasks tạo
```

Tên thư mục gồm số thứ tự ba chữ số và một tên ngắn do agent tự đặt từ mô tả của các bạn, nên tên thật trên máy các bạn có thể khác ví dụ. Spec Kit ghi đường dẫn của tính năng đang làm vào `.specify/feature.json`, và các lệnh sau đọc file này để biết phải làm việc ở đâu.

---

## Các lệnh của Spec Kit

Toàn bộ quy trình gồm sáu lệnh chính và ba lệnh tuỳ chọn. Tất cả đều được gõ **trong phiên của coding agent** (với Claude Code là ô nhập prompt sau khi chạy `claude`), không phải gõ vào shell. Chỉ việc cài đặt và khởi tạo mới gõ thẳng vào shell.

```mermaid
flowchart LR
    C["constitution<br/>nguyên tắc chung,<br/>một lần cho cả project"] --> S["specify<br/>xây gì, vì sao"]
    S --> P["plan<br/>tech stack, cấu trúc"]
    P --> T["tasks<br/>chia nhỏ công việc"]
    T --> I["implement<br/>viết code theo task"]
    I --> V["converge<br/>đối chiếu code với spec"]
    V -->|"còn thiếu: thêm task"| I
    V -->|"Converged"| D["Xong"]
```

| Lệnh | Việc làm | Kết quả |
|---|---|---|
| `constitution` | Ghi các nguyên tắc chung của dự án. Chạy một lần, cập nhật khi nguyên tắc đổi. | `.specify/memory/constitution.md` |
| `specify` | Viết đặc tả từ mô tả bằng lời thường. Chỉ nói cái gì và vì sao, không nói công nghệ. | `spec.md`, `checklists/requirements.md` |
| `clarify` (tuỳ chọn) | Hỏi tối đa năm câu về những chỗ spec còn mơ hồ, rồi ghi câu trả lời vào spec. Chạy trước plan. | `spec.md` được cập nhật |
| `plan` | Lập kế hoạch kỹ thuật. Đây là nơi đưa tech stack và ràng buộc kỹ thuật. | `plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `contracts/` |
| `checklist` (tuỳ chọn) | Sinh checklist để người review chấm chất lượng của yêu cầu, kiểu "unit test cho bản yêu cầu". | Thêm file trong `checklists/` |
| `tasks` | Chia plan thành danh sách task có thứ tự phụ thuộc. | `tasks.md` |
| `analyze` (tuỳ chọn) | Kiểm tra spec, plan và tasks có mâu thuẫn hay thiếu sót không. Chỉ đọc và báo cáo, không sửa file. | Báo cáo trong khung chat |
| `implement` | Thực hiện các task theo từng phase, xong task nào đánh dấu `[X]` task đó. | Code của các bạn |
| `converge` | Đối chiếu code với spec, plan, tasks. Thiếu gì thì thêm task vào cuối `tasks.md`, không sửa code. | Báo `Converged` hoặc thêm task |

Hai cặp lệnh có vòng lặp. Nếu `analyze` báo vấn đề, các bạn quay lại sửa ở lệnh sở hữu vấn đề đó (yêu cầu thì `specify` hoặc `clarify`, thiết kế thì `plan`) rồi chạy lại. Nếu `converge` thêm task, các bạn chạy `implement` rồi `converge` lần nữa, tới khi nó báo `Converged`.

Tài liệu của Spec Kit gợi ý hai lộ trình: lộ trình ngắn cho tính năng nhỏ là specify → plan → tasks → implement → converge; lộ trình đầy đủ cho tính năng quan trọng thì thêm clarify sau specify, checklist sau plan và analyze sau tasks.

### Tên lệnh theo từng coding agent

Các bước giống nhau ở mọi agent, nhưng cách gõ thì khác:

| Coding agent | Cách gọi | Nơi cài |
|---|---|---|
| Claude Code | `/speckit-specify` | `.claude/skills/speckit-specify/SKILL.md` |
| GitHub Copilot | `/speckit-specify` | `.github/skills/speckit-specify/SKILL.md` |
| Devin for Terminal | `/speckit-specify` | `.devin/skills/speckit-specify/SKILL.md` |
| Codex CLI | `$speckit-specify` | `.agents/skills/speckit-specify/SKILL.md` |

Một số agent khác vẫn dùng dạng lệnh có dấu chấm (`/speckit.specify`), và phần tài liệu tham chiếu của Spec Kit cũng viết theo dạng này. Khi đọc tài liệu thấy `/speckit.plan`, các bạn hiểu đó là `/speckit-plan` trong Claude Code. Bảng đối chiếu đầy đủ nằm ở mục [Command invocation](https://github.github.io/spec-kit/integrations/cli.html#command-invocation).

Với Claude Code, các skill này được cài ở chế độ cho phép model tự gọi, nên mô tả của chín skill luôn nằm trong context. Nếu project của các bạn đã có nhiều skill và muốn tiết kiệm chỗ, khởi tạo với tuỳ chọn sau để chỉ các bạn gọi được chúng bằng lệnh `/`:

```bash
specify init --here --integration claude --integration-options="--no-model-invocation"
```

---

## Demo website mô phỏng flash sale

Ví dụ là một website mô phỏng flash sale mỹ phẩm, chỉ có frontend. Bài toán nhỏ, nhưng đủ để đi hết quy trình và thấy từng lệnh sinh ra gì. Demo dùng Claude Code với model mặc định.

### Bước 1: tạo project và khởi tạo Spec Kit

```bash
mkdir flash-sale && cd flash-sale
specify init --here --integration claude --script sh
git init && git add -A && git commit -m "chore: init spec kit"
```

Trên Windows, đổi `--script sh` thành `--script ps`. Lệnh in ra danh sách các bước tiếp theo, bắt đầu bằng `/speckit-constitution`.

> **Lưu ý:** Chạy `specify init --here` trước rồi mới `git init`. Thư mục đã có `.git` bị coi là không trống, và lệnh sẽ hỏi xác nhận hoặc đòi `--force`. Sau khi khởi tạo, lệnh cũng nhắc các bạn cân nhắc đưa một phần thư mục của agent vào `.gitignore`, vì một số agent lưu thông tin đăng nhập ở đó. Riêng các file skill trong `.claude/skills/` thì nên commit để cả nhóm dùng chung.

Mở Claude Code trong thư mục project:

```bash
claude
```

Gõ `/speckit` trong khung chat, các bạn sẽ thấy chín skill vừa cài hiện trong danh sách gợi ý.

### Bước 2: constitution, nguyên tắc chung của dự án

```text
/speckit-constitution Dự án là một website demo chỉ có frontend. Nguyên tắc: code đơn giản, component nhỏ và dễ đọc; giao diện nhất quán, responsive từ điện thoại tới desktop; trang tải nhanh, không thêm thư viện khi chưa thật cần; chỉ viết unit test cho phần logic tính thời gian, không viết test cho giao diện.
```

Những điều cần hiểu ở bước này:

- Constitution là **rule chung của cả dự án**. Mọi lệnh phía sau đều đọc file `.specify/memory/constitution.md` trước khi làm, và `plan` có hẳn một mục "Constitution Check" để đối chiếu.
- File lúc đầu là một template với các chỗ trống như `[PRINCIPLE_1_NAME]`. Agent điền nội dung từ câu các bạn gõ.
- Lệnh này chỉ được sửa file constitution. Nếu các bạn lỡ viết kèm "rồi dựng luôn trang chủ", skill yêu cầu agent không làm phần đó mà ghi lại thành việc cần làm tiếp.
- Câu về test trong constitution có tác dụng thật: mặc định Spec Kit **không** sinh task viết test, nó chỉ sinh khi spec hoặc các bạn yêu cầu. Viết "TDD bắt buộc" vào đây thì mọi tính năng về sau đều có task test đứng trước task code. Ở demo này, mình chỉ yêu cầu test cho phần logic thời gian, là phần dễ sai và dễ kiểm chứng nhất.

Đừng bịa nguyên tắc cho đầy template. Một constitution ghi những điều dự án không thật sự theo sẽ tạo ra cảnh báo giả ở các bước sau.

### Bước 3: specify, mô tả muốn xây gì

```text
/speckit-specify Xây dựng một website mô phỏng flash sale mỹ phẩm. Mỗi phiên flash sale diễn ra trong một khung giờ cụ thể và có đồng hồ đếm ngược tới lúc kết thúc. Cùng một lúc có thể có nhiều phiên cho các nhóm hàng khác nhau, mỗi phiên là một section riêng trên trang. Sản phẩm có tag như "Hot deal", "Flash sale", hiển thị giá gốc, giá sale tính bằng Việt Nam đồng và phần trăm giảm. Khi một phiên sắp hết giờ thì có hiệu ứng báo gấp; khi hết giờ thì section đó tự ẩn. Dữ liệu là dữ liệu mẫu, không có đăng nhập, giỏ hàng hay thanh toán.
```

Ở bước này **không nhắc tới tech stack**. Các bạn viết mong muốn bằng lời thường, và nói rõ cả những thứ không làm (đăng nhập, giỏ hàng, thanh toán) để AI khỏi tự thêm.

Agent sẽ:

1. Tự đặt một tên ngắn cho tính năng và tạo thư mục `specs/001-<tên-ngắn>/`.
2. Lấy template và viết `spec.md`. File này đóng vai trò giống một bản PRD, gồm các user story có mức ưu tiên (P1, P2, P3) kèm kịch bản chấp nhận, các edge case, danh sách yêu cầu chức năng, tiêu chí thành công đo được, và phần Assumptions ghi những gì nó tự giả định.
3. Tự chấm spec theo `checklists/requirements.md` và sửa lại nếu chưa đạt.
4. Nếu có chỗ thật sự không đoán được, nó đánh dấu `[NEEDS CLARIFICATION]` (tối đa ba chỗ) và hỏi các bạn kèm vài phương án trả lời.

Việc của các bạn là **đọc spec**. Thú thật là bước này dễ bị làm biếng vì file dài và nhiều chỗ khá chung chung. Nếu chỉ đọc được một phần, hãy đọc các user story và phần Assumptions: đó là nơi AI có thể đã hiểu khác ý các bạn. Thấy sai thì bảo agent sửa spec ngay bằng lời thường, hoặc chạy:

```text
/speckit-clarify Tập trung vào hành vi của đồng hồ đếm ngược và trạng thái của section khi hết giờ.
```

Commit lại sau khi spec đã ổn.

### Bước 4: plan, lúc này mới chọn tech stack

```text
/speckit-plan Dùng React, Vite và Tailwind CSS v4, không có backend, dữ liệu mẫu để trong file JSON. Tạo ứng dụng trong thư mục con web bằng lệnh: npm create vite@latest web -- --template react-ts --no-interactive. Cài Tailwind theo đúng hướng dẫn tại https://tailwindcss.com/docs/installation/using-vite, không tạo file tailwind.config.js. Unit test dùng Vitest.
```

Prompt này có ba chi tiết đáng chú ý.

**Lệnh tạo project được ghi rõ kèm `--no-interactive`.** Lệnh `create-vite` bình thường hỏi lại vài câu trong terminal. Agent không trả lời được những câu hỏi đó và sẽ đứng chờ. Cờ `--no-interactive` có trong tài liệu của Vite để tạo project mà không bị hỏi.

**Ứng dụng nằm trong thư mục con `web`.** Thư mục gốc lúc này đã có `.claude/`, `.specify/` và `specs/`. Khi thư mục đích không trống, `create-vite` ở chế độ không tương tác sẽ huỷ thao tác thay vì tạo project, nên cách gọn nhất là để code ứng dụng trong một thư mục con, tách khỏi phần tài liệu.

> **Lưu ý:** Đừng để agent "chữa" lỗi thư mục không trống bằng cờ `--overwrite` của `create-vite`. Cờ này xoá các file đang có trong thư mục đích, tức là xoá luôn những gì Spec Kit và các bạn vừa tạo.

**Có link tài liệu cài Tailwind.** AI hay làm sai bước này: nó viết theo kiểu cấu hình có file `tailwind.config.js` và ba dòng `@tailwind`, vốn là kiểu xuất hiện nhiều nhất trong code mà model đã học. Với Tailwind CSS v4 và Vite, tài liệu chính thức chỉ yêu cầu ba việc:

```bash
npm install tailwindcss @tailwindcss/vite
```

```ts
// web/vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
})
```

```css
/* file CSS chính, ví dụ web/src/index.css */
@import "tailwindcss";
```

Template React của Vite đã có sẵn plugin `react()`; các bạn chỉ thêm `tailwindcss()` vào cùng mảng `plugins`. Biết trước đáp án đúng giúp các bạn nhận ra ngay khi AI bắt đầu tự chế cấu hình. Ngoài cách đưa link, các bạn có thể dùng Context7 như ở [Bài 4](04-mcp-noi-agent-voi-cong-cu.md) để agent tự lấy tài liệu mới.

Kết quả của bước plan là một nhóm file:

- `plan.md`: bối cảnh kỹ thuật (ngôn ngữ, thư viện, cách test, nền tảng đích), mục Constitution Check, và cấu trúc thư mục của project.
- `research.md`: các quyết định kỹ thuật, mỗi quyết định ghi lý do và phương án đã cân nhắc.
- `data-model.md`: các thực thể rút ra từ spec, ở đây là phiên sale và sản phẩm.
- `quickstart.md`: cách chạy và các kịch bản để kiểm tra tính năng hoạt động đúng.

Các bạn mở `plan.md` và kiểm tra hai thứ: tech stack có đúng như đã yêu cầu không, và cấu trúc thư mục có hợp lý không. Sửa ở đây vẫn còn rẻ.

### Bước 5: tasks, chia nhỏ công việc

```text
/speckit-tasks
```

Agent sinh `tasks.md`. Mỗi task là một dòng theo định dạng cố định:

```text
- [ ] T001 Create project structure per implementation plan
- [ ] T012 [P] [US1] Create CountdownTimer component in web/src/components/CountdownTimer.tsx
```

- `T012` là mã task, đánh theo thứ tự thực hiện.
- `[P]` nghĩa là task này làm song song được với task khác vì đụng tới file khác.
- `[US1]` cho biết task thuộc user story nào trong spec.
- Cuối dòng luôn có đường dẫn file cụ thể.

Các task được xếp thành phase: **Setup** (dựng project), **Foundational** (những thứ mọi user story đều cần), sau đó **mỗi user story một phase** theo thứ tự ưu tiên, và cuối cùng là **Polish** (hoàn thiện chung). Cách chia theo user story có chủ đích: làm xong phase của story P1 là đã có một bản MVP chạy được để xem.

Với một trang nhỏ như thế này, danh sách vẫn có thể dài tới vài chục task. Một mẹo quan sát: khi agent "quay" rất lâu ở một bước, nó đang sinh một file lớn. Ở project thật, mỗi lần thấy như vậy mình thường yêu cầu tách nhỏ phạm vi để agent làm từng phần.

Nếu muốn chắc hơn trước khi viết code, chạy thêm:

```text
/speckit-analyze
```

Lệnh này chỉ đọc và báo cáo các chỗ lệch nhau, ví dụ một yêu cầu trong spec không có task nào thực hiện.

### Bước 6: implement theo từng phase

Tài liệu của Spec Kit khuyên với tính năng lớn thì chạy implement theo từng đợt để context của agent không bị quá tải. Mình khuyên làm vậy cả với demo nhỏ này, vì nó cho các bạn một điểm dừng để kiểm tra phần dựng project:

```text
/speckit-implement Chỉ làm phase Setup và Foundational. Dừng lại trước các phase user story.
```

Trước khi viết code, lệnh implement đếm số ô đã đánh dấu trong các file ở `checklists/`. Nếu còn ô chưa đánh dấu, nó dừng lại hỏi các bạn có muốn làm tiếp không. Sau đó nó đọc `tasks.md`, `plan.md` và các file thiết kế, tạo các file ignore phù hợp với tech stack, rồi làm lần lượt từng task và đánh dấu `[X]`.

Trong lúc agent làm phase Setup, các bạn để mắt tới ba chỗ:

1. **Lệnh tạo project.** Nếu agent đứng yên, xem nó có đang chờ một câu hỏi trong terminal không. Nếu có, dừng nó lại và nhắc dùng đúng lệnh có `--no-interactive` đã ghi trong plan. Nếu nó báo `Operation cancelled`, nhiều khả năng nó đang tạo project vào một thư mục đã có file.
2. **Bước cài Tailwind.** Dù đã có link trong plan, agent vẫn có thể viết cấu hình theo trí nhớ. Mở `web/vite.config.ts` và file CSS chính ra, so với ba việc ở bước 4. Nếu thấy `tailwind.config.js`, `postcss.config.js` hay các dòng `@tailwind`, đưa lại link tài liệu và yêu cầu làm đúng theo đó.
3. **Chạy thử.** Vào thư mục `web`, tự chạy `npm install` (nếu agent chưa chạy) rồi `npm run dev` và mở trang lên. Phase này xong thì mới chỉ có khung, chưa có sản phẩm, nhưng trang phải chạy được và class của Tailwind phải có tác dụng.

Bài học ở điểm 2 rất quan trọng: nếu để AI tự làm theo trí nhớ thì nhiều khả năng sai, và **một khi đã vào sai hướng thì quay đầu rất khó**. AI cứ tiếp tục làm trên nền sai, các bạn sửa chỗ này thì hỏng chỗ khác. Vì vậy hãy đưa tài liệu đúng ngay từ đầu, và kiểm tra sớm, trước khi có nhiều code chồng lên.

Khi phần nền đã ổn, commit rồi cho làm tiếp:

```text
/speckit-implement Làm tiếp các phase còn lại.
```

Nếu context đã đầy sau các bước trước, các bạn chạy `/clear` rồi gọi lại lệnh. Mọi thứ agent cần đều nằm trong file ở `specs/` và `.specify/`, nên một phiên mới vẫn làm tiếp được. Đây chính là lợi ích "context bền hơn một phiên chat" đã nói ở đầu bài.

### Bước 7: converge, đối chiếu code với spec

```text
/speckit-converge
```

Lệnh này đọc spec, plan và tasks, rồi xem code hiện tại đã đáp ứng tới đâu. Nó in ra bảng các phát hiện xếp theo mức độ, và kết thúc bằng một trong hai kết quả:

- **Converged**: không thiếu gì, `tasks.md` giữ nguyên.
- **Tasks appended**: còn thiếu. Nó thêm một phase "Convergence" vào cuối `tasks.md` với các task mới. Các bạn chạy `/speckit-implement` rồi `/speckit-converge` lần nữa.

Converge hữu ích vì nó bắt được trường hợp agent đánh dấu `[X]` một task mà chưa làm thật. Nhưng người kiểm tra ở đây vẫn là AI, nên nó không thay được việc các bạn tự mở trang lên xem.

### Kết quả và những thứ cần tự kiểm

Sau khi chạy xong, các bạn có một trang flash sale với nhiều section theo nhóm hàng, mỗi section có đồng hồ đếm ngược riêng, thẻ sản phẩm có tag và giá, hiệu ứng khi sắp hết giờ, và section tự ẩn khi hết giờ. Chi tiết giao diện mỗi lần chạy mỗi khác, vì model không sinh hai lần giống hệt nhau.

Những chỗ mình luôn tự kiểm lại, vì AI hay làm chưa tới:

- **Ảnh sản phẩm.** AI không có ảnh thật nên tự sinh đường dẫn, và ảnh thường bị lỗi. Các bạn tự cung cấp ảnh, hoặc ghi ngay từ bước specify rằng dùng ô màu thay cho ảnh.
- **Các task ở phase Polish.** Những task kiểu "tối ưu hiệu năng", "kiểm tra kích thước bundle", "thêm error boundary" rất dễ được đánh dấu xong mà không có thay đổi nào đáng kể. Mở diff ra xem agent đã làm gì thật.
- **Logic thời gian.** Chỉnh giờ kết thúc trong file dữ liệu mẫu xuống còn một phút, rồi nhìn xem hiệu ứng báo gấp có bật và section có ẩn đúng lúc không.
- **Test.** Chạy bộ test trong thư mục `web` (lệnh cụ thể nằm trong `quickstart.md` mà bước plan đã sinh) và đọc tên các test case, đừng chỉ nhìn dòng "passed".

---

## Chỉnh giao diện theo ảnh mẫu

Giao diện AI sinh ra lần đầu hiếm khi đẹp như ý: thẻ sản phẩm hay bị to, hiệu ứng hơi lố. Cách sửa nhanh nhất là cho AI xem một mẫu cụ thể. Các bạn có thể dùng ngay ảnh mẫu dưới đây cho cả hai lần thử.

![Mẫu flash sale có đồng hồ ở đầu nhóm, ba thẻ mỹ phẩm cùng kích thước, nhãn ưu đãi và hai mức giá](hinh/09-flash-sale.webp)

Trước khi giao cho agent, ghi lại ba chi tiết sẽ so sánh ở kết quả: đồng hồ nằm ngang hàng với tên nhóm, ba ảnh sản phẩm có cùng tỷ lệ, và giá sale nổi bật hơn giá gốc. Dùng cùng độ rộng cửa sổ cho cả hai lần chạy.

Đây là thay đổi về trình bày, không đổi hành vi, nên các bạn **không cần mở một spec mới**. Prompt thẳng là đủ. Nếu thay đổi làm lệch hành vi đã ghi trong spec (ví dụ thêm thanh "đã bán" mà spec không có), hãy bảo agent cập nhật `spec.md` cho khớp, để lần chạy converge sau không báo lệch.

### Cách 1: đưa ảnh thẳng cho coding agent

1. Đưa ảnh vào Claude Code bằng một trong ba cách: kéo thả file ảnh vào cửa sổ, copy ảnh rồi dán bằng `Ctrl+V` (trên Windows và WSL là `Alt+V`), hoặc ghi đường dẫn file ảnh trong prompt.
2. Viết prompt ngắn:

   ```text
   Sửa lưới sản phẩm cho giống bố cục trong ảnh này. Chỉ sửa component thẻ sản phẩm và lưới, không đụng tới logic đếm ngược.
   ```

3. Agent đọc ảnh và thường tự rút ra các điểm cần sửa, ví dụ vị trí tag, khoảng cách giữa hai thẻ và cách hiển thị giá gốc cạnh giá sale.
4. Xem kết quả rồi chỉnh tiếp bằng lời. Lỗi hay gặp là nhồi quá nhiều tag vào một thẻ khiến chúng chồng lên nhau; khi đó yêu cầu chuyển bớt tag xuống phía dưới thẻ.

### Cách 2: nhờ một chatbot phân tích ảnh trước

1. Đưa ảnh vào một chatbot đọc ảnh tốt, với prompt:

   ```text
   Phân tích cấu trúc layout của hình ảnh này và mô tả lại bằng HTML với Tailwind CSS.
   ```

2. Đọc bản phân tích, sửa những chỗ nó hiểu sai.
3. Dán bản phân tích vào coding agent và nhờ sửa giao diện theo đó.

Cách 2 tốn thêm một bước nhưng có một lợi ích không phụ thuộc vào model: bản mô tả layout bằng chữ là thứ các bạn **đọc và sửa được** trước khi đưa cho agent. Với tấm ảnh, các bạn không biết model đã hiểu nó ra sao cho tới khi thấy code.

Với layout đơn giản như lưới sản phẩm, cách 1 thường là đủ. Khả năng đọc ảnh khác nhau giữa các model, nên cách chắc nhất là tự thử: làm cách 1 trước, nếu kết quả lệch nhiều so với ảnh thì hoàn tác và chuyển sang cách 2. Khi các bạn có bản thiết kế trong Figma thay vì ảnh chụp, hãy nối agent với thiết kế qua MCP như ở [Bài 4](04-mcp-noi-agent-voi-cong-cu.md) để nó nhận dữ liệu có cấu trúc thay vì phải đoán từ ảnh.

---

## Đánh giá Spec Kit

Sau khi chạy hết quy trình, nhận xét thẳng thắn của mình là: Spec Kit **không có phép màu nào**. Nó làm đúng những việc các bạn đã tự làm ở phần [Tự làm luồng spec bằng prompt](#tự-làm-luồng-spec-bằng-prompt), nhưng kỹ hơn, đều tay hơn, và đắt hơn. Giá trị của nó nằm ở kỷ luật của quy trình, còn chất lượng code vẫn do model và do việc các bạn kiểm tra quyết định.

| Khía cạnh | Nhận xét |
|---|---|
| Độ chi tiết | Cao. AI nghĩ tới edge case, tiêu chí chấp nhận và những thứ mà một prompt ngắn bỏ sót. |
| Tài liệu để lại | Đầy đủ và có cấu trúc thống nhất: spec, plan, research, tasks. Người vào sau đọc được vì sao hệ thống được làm như vậy. |
| Chi phí token | Cao. Riêng chín file skill đã dài khoảng 2.400 dòng prompt, mỗi lệnh lại đọc constitution và các file của tính năng, rồi sinh thêm file mới. |
| Thời gian | Lâu hơn hẳn một prompt trực tiếp, tính cả thời gian các bạn đọc tài liệu. |
| Độ linh hoạt | Thấp hơn. Quy trình có khuôn, đôi khi khuôn rộng hơn nhu cầu. |
| Chất lượng code | Với bài toán nhỏ và quen thuộc, kết quả không khác nhiều so với một prompt viết cẩn thận. |

Con số 2.400 dòng là tổng độ dài chín file `SKILL.md` của bản 1.4.5. Các bạn tự xem lượng context mà một lệnh chiếm bằng `/context` trong Claude Code, và nhớ lại phần chi phí ở [Bài 2](02-coding-agent-va-cach-giao-viec.md): agent gửi lại context ở mỗi lượt, nên context dày thì mọi lượt đều đắt hơn.

### Khi nào đáng dùng

- **Tính năng lớn và còn mơ hồ.** Càng nhiều quyết định chưa rõ, bước specify và clarify càng đáng tiền, vì chúng lôi các quyết định đó ra ánh sáng trước khi có code.
- **Nhiều người cùng làm.** Spec và plan là thứ để review trước khi viết code. Tranh luận trên một file Markdown rẻ hơn tranh luận trên một pull request vài nghìn dòng.
- **Cần lưu lại lý do.** Dự án kéo dài, người vào người ra, hoặc có yêu cầu về kiểm soát và truy vết.
- **Dự án bắt đầu từ con số không.** Chưa có code và chưa có rule nào, nên constitution và plan lấp đúng khoảng trống đó.
- **Việc dài hơn một phiên làm việc.** Mọi trạng thái nằm trong file, nên dừng hôm nay và mai làm tiếp trong một phiên mới vẫn được.

### Khi nào quá nặng

- **Sửa lỗi, chỉnh giao diện, thêm một trường vào form.** Chạy đủ năm lệnh cho những việc này là dùng dao mổ trâu để giết gà.
- **Bài toán nhỏ và phổ biến.** Trang flash sale trong demo thuộc loại này: model hiện hành tự hiểu yêu cầu, có Spec Kit hay không thì kết quả cũng gần như nhau.
- **Source code đã có rule tốt.** Phần lớn thời gian các bạn làm việc trên code có sẵn. Khi project đã có `CLAUDE.md` hoặc `AGENTS.md`, có kiến trúc rõ như ở [Bài 5](05-kien-truc-code-va-rules.md), thì chính project đã cho agent đủ context. Thêm một lớp prompt dày nữa chủ yếu làm chậm và tốn thêm token.
- **POC cần có nhanh.** Mục tiêu của POC là có thứ chạy được để trình bày, xem [Bài 10](10-tong-ket-poc-va-kinh-nghiem.md).
- **Ngân sách token hạn chế.** Với gói thuê bao có hạn mức, một lượt chạy đủ quy trình có thể ngốn một phần đáng kể hạn mức của các bạn.

### Ba điều cần tỉnh táo

**Tài liệu nhiều không có nghĩa là tài liệu đúng.** Spec do AI viết phần lớn là suy diễn từ một câu mô tả. Nếu các bạn không đọc, các bạn chỉ đổi "AI đoán rồi viết code" thành "AI đoán, viết ra giấy, rồi viết code". Giá trị của spec chỉ có khi có người duyệt nó.

**Test do AI sinh không tự bảo đảm đúng.** Nếu AI hiểu sai yêu cầu, nó viết test sai, rồi viết code sai theo cho test pass. Khi đó chạy test lại cũng không phát hiện được gì. Cách giảm rủi ro không nhất thiết là bỏ test: các bạn đọc và duyệt danh sách test case trước khi cho AI viết code. Chỉ cần đọc tên và ý định của từng test là đủ để biết AI có hiểu đúng yêu cầu không. Đây cũng là lý do demo chỉ yêu cầu test cho phần logic thời gian, thay vì bật TDD cho mọi thứ.

**Dấu tick không phải bằng chứng.** `[X]` trong `tasks.md` chỉ cho biết agent cho rằng nó đã xong. Converge giúp bắt bớt, nhưng người chịu trách nhiệm cuối cùng vẫn là các bạn.

Cách dùng thực tế nhất, theo mình, là **lấy ý tưởng trước, lấy công cụ sau**. Thói quen viết spec ngắn, tách plan, chia task và kiểm tra từng phase áp dụng được ở mọi nơi, kể cả khi các bạn không cài Spec Kit. Còn bản thân Spec Kit thì để dành cho những tính năng đủ lớn để quy trình của nó có đất dùng.

---

## Lỗi thường gặp và mẹo

- **Gõ lệnh Spec Kit vào shell.** `/speckit-specify` là skill của coding agent, gõ trong phiên Claude Code sau khi chạy `claude`. Shell chỉ dùng cho `specify init` và các lệnh quản lý.
- **Gõ `/speckit` mà không thấy lệnh nào.** Kiểm tra các bạn đã mở Claude Code đúng thư mục project (nơi có `.claude/skills/`) chưa. Nếu vừa khởi tạo khi Claude Code đang mở, chạy `/reload-skills` hoặc thoát ra mở lại.
- **Dùng sai cú pháp của agent khác.** Claude Code và GitHub Copilot dùng `/speckit-specify`, Codex CLI dùng `$speckit-specify`, tài liệu tham chiếu viết `/speckit.specify`. Xem bảng ở phần [Các lệnh của Spec Kit](#các-lệnh-của-spec-kit).
- **Đưa tech stack vào bước specify.** Spec bị lẫn chi tiết kỹ thuật sẽ trượt chính checklist của Spec Kit, và các bạn mất lợi ích "đổi công nghệ chỉ cần làm lại từ plan". Công nghệ để dành cho `/speckit-plan`.
- **Không đọc spec trước khi chạy plan.** Sai ở spec sẽ nhân lên qua plan, tasks rồi tới code. Tối thiểu hãy đọc user story và phần Assumptions.
- **Để AI cài thư viện theo trí nhớ.** Đưa link tài liệu cài đặt hoặc dùng Context7 ngay ở bước plan, và kiểm tra file cấu hình ngay sau phase Setup.
- **Để AI đi sai hướng quá lâu.** Thấy agent bắt đầu tự chế thì dừng lại, quay về commit gần nhất và đưa tài liệu đúng. Sửa chồng lên một nền sai chỉ tốn thêm token.
- **Lệnh hỏi tương tác trong terminal.** Agent đứng yên lâu ở một lệnh tạo project thường là do lệnh đang chờ trả lời. Ghi sẵn cờ chạy không tương tác, như `--no-interactive` của `create-vite`, vào prompt của bước plan hoặc vào constitution.
- **Tạo project vào thư mục đã có file.** Sau khi khởi tạo Spec Kit, thư mục gốc không còn trống. Cho công cụ scaffold tạo ứng dụng trong một thư mục con, và không dùng các cờ kiểu `--overwrite`.
- **Chạy implement một lèo cho tính năng lớn.** Context đầy thì agent làm ẩu dần. Truyền phạm vi cho lệnh (chỉ Setup và Foundational, rồi từng user story) và kiểm tra sau mỗi đợt.
- **Tin dấu tick và tin test.** Mở diff của các task ở phase Polish, đọc tên các test case, và tự chạy ứng dụng.
- **Ảnh trong giao diện bị lỗi.** AI không biết ảnh thật nằm ở đâu. Tự cung cấp ảnh, hoặc yêu cầu dùng ô màu thay cho ảnh ngay từ spec.
- **Sửa tay các file skill của Spec Kit.** Tài liệu của Spec Kit yêu cầu không sửa tay các file do nó sinh ra, vì chỉnh sửa có thể bị ghi đè khi nâng cấp integration. Muốn tuỳ biến template hay quy trình, dùng cơ chế preset hoặc project-local override trong [hướng dẫn tuỳ biến](https://github.github.io/spec-kit/how-to/customization.html).
- **Không commit giữa các bước.** Mỗi lệnh sinh hoặc sửa nhiều file. Commit sau mỗi lệnh để xem được diff và quay lại được.
- **Dùng nhiều agent trong một nhóm.** Mỗi người có thể cài thêm integration của mình bằng `specify integration install <khoá>`. Nhóm dùng lẫn nhiều agent nên đọc phần [Working in a Team](https://github.github.io/spec-kit/integrations/index.html) trước khi quyết định commit những file nào.

---

## Câu hỏi thường gặp

**Spec Kit có phải là một AI agent không?**
Không. Nó là một lệnh cài đặt cộng với một bộ prompt, template và script. Nó không gọi model nào; coding agent của các bạn đọc các prompt đó và làm việc.

**Dùng model mạnh hơn thì Spec Kit có cho kết quả tốt hơn hẳn không?**
Model mạnh hơn thì làm theo quy trình chính xác hơn và ít bỏ bước hơn. Nhưng model càng mạnh thì cũng càng ít cần bị dẫn dắt từng bước, nên khoảng cách giữa "có Spec Kit" và "một prompt viết cẩn thận" lại hẹp đi với bài toán nhỏ. Lợi ích rõ nhất vẫn ở bài toán lớn và mơ hồ.

**Mình không dùng Claude Code thì có theo bài này được không?**
Được. Đổi `--integration claude` thành khoá của công cụ các bạn dùng và đổi cú pháp gọi lệnh theo bảng trong bài. Các bước và các file trong `.specify/` và `specs/` giống nhau ở mọi agent.

**Specify và plan khác nhau ở đâu?**
Specify trả lời "xây gì và vì sao" bằng ngôn ngữ nghiệp vụ. Plan trả lời "xây bằng gì và tổ chức thế nào". Ví dụ với project mạng xã hội ở Bài 7 và Bài 8, câu cho specify là "Người dùng đăng bài viết kèm ảnh, người khác like và comment được, chủ bài viết nhận thông báo khi có tương tác." Câu cho plan là "Backend dùng NestJS và MySQL, frontend đã có sẵn trong thư mục `frontend`."

**Constitution khác gì `CLAUDE.md`?**
`CLAUDE.md` được Claude Code nạp vào mọi phiên, cho mọi việc. Constitution chỉ được đọc khi chạy các lệnh của Spec Kit, và được dùng làm tiêu chí kiểm tra plan cũng như code. Hai file không thay thế nhau. Để tránh hai nơi nói hai điều khác nhau, các bạn giữ nguyên tắc chung ở một nơi và cho nơi kia trỏ tới.

**Làm tính năng thứ hai thì bắt đầu từ đâu?**
Từ `/speckit-specify`. Constitution đã có nên không cần chạy lại. Spec Kit tạo thư mục `specs/002-...` và trỏ `.specify/feature.json` sang đó.

**Yêu cầu thay đổi giữa chừng thì sửa code hay sửa spec?**
Sửa spec trước, rồi chạy lại plan và tasks cho phần bị ảnh hưởng, hoặc chạy converge để nó tìm phần code còn thiếu so với spec mới. Nếu các bạn sửa thẳng code và bỏ mặc spec, tài liệu sẽ lệch dần và mất giá trị. Spec Kit không ép một cách cụ thể để duy trì spec về lâu dài; tài liệu của nó có riêng [một trang](https://github.github.io/spec-kit/how-to/evolving-specs.html) bàn về các lựa chọn.

**Spec Kit có tự tạo Git branch cho mỗi tính năng không?**
Mặc định thì không; nó theo dõi tính năng đang làm qua `.specify/feature.json` và không cần Git. Nếu muốn mỗi tính năng một branch đánh số, cài thêm extension bằng `specify extension add git`.

**Có nên bắt AI viết test trước (TDD) trong Spec Kit không?**
Tuỳ độ rủi ro của phần đang làm. Với logic nghiệp vụ dễ sai (tính tiền, tính thời gian, phân quyền), test viết trước có ích, miễn là các bạn duyệt danh sách test case. Với giao diện của một demo, test thường tốn token nhiều hơn giá trị nó mang lại.

---

## Bài tập thực hành

**Bài 1: Chạy luồng spec bằng prompt thuần.** Chọn một sản phẩm nhỏ (ví dụ trang đặt lịch cho một tiệm cắt tóc). Dùng bốn prompt ở phần [Tự làm luồng spec bằng prompt](#tự-làm-luồng-spec-bằng-prompt) để tạo `docs/spec.md`, `docs/plan.md`, `docs/tasks.md` và implement phase đầu tiên. Tiêu chí đạt: ba file tồn tại; spec không nhắc tới công nghệ nào; phần Assumptions có ít nhất một giả định mà các bạn đã sửa lại; ứng dụng chạy được sau phase đầu.

**Bài 2: Khởi tạo Spec Kit và đọc một skill.** Cài Specify CLI, chạy `specify init --here --integration <khoá>` trong một thư mục trống, rồi mở file skill của lệnh `specify` và lệnh `tasks`. Tiêu chí đạt: các bạn chỉ ra được trong file chỗ nhận `$ARGUMENTS`, chỗ agent được yêu cầu đọc constitution, giới hạn số dấu `[NEEDS CLARIFICATION]`, và quy tắc quyết định khi nào sinh task viết test.

**Bài 3: Chạy trọn quy trình và so sánh với một prompt trực tiếp.** Dùng Spec Kit làm một trang chỉ có frontend (ví dụ trang đếm ngược tới các sự kiện, có danh sách sự kiện mẫu), đi đủ constitution, specify, plan, tasks, implement, converge. Ghi lại số task, thời gian làm, và những task được đánh dấu xong nhưng các bạn kiểm tra thấy chưa làm thật. Sau đó, trong một thư mục khác, làm lại đúng tính năng đó bằng một prompt trực tiếp. Tiêu chí đạt: cả hai bản đều chạy được, và các bạn viết được năm đến mười dòng so sánh về chất lượng, thời gian và công sức kiểm tra, kèm kết luận của riêng mình để đối chiếu với phần [Đánh giá Spec Kit](#đánh-giá-spec-kit).

**Bài 4: Chỉnh giao diện theo ảnh mẫu bằng hai cách.** Dùng lưới sản phẩm ở mục [Chỉnh giao diện theo ảnh mẫu](#chỉnh-giao-diện-theo-ảnh-mẫu) hoặc chụp một thành phần giao diện các bạn muốn thử. Làm cách 1, commit kết quả vào một branch. Quay về trạng thái ban đầu rồi làm cách 2 trên một branch khác. Tiêu chí đạt: có hai branch để so sánh, và các bạn ghi lại được cách nào cho kết quả sát ảnh gốc hơn với model mình đang dùng, cùng một chỗ mà bản phân tích bằng chữ đã giúp các bạn sửa trước khi có code.

**Bài 5: Thử các lệnh kiểm tra.** Trên project của bài 3, sửa tay `spec.md` để thêm một yêu cầu mới (ví dụ "người dùng lọc được sự kiện theo tháng") mà không sửa code. Chạy `/speckit-analyze` rồi `/speckit-converge`. Tiêu chí đạt: các bạn nêu được lệnh nào phát hiện ra chỗ lệch và phát hiện bằng cách nào; `tasks.md` có thêm phase Convergence; sau khi chạy implement và converge lại thì nhận được kết quả `Converged`.

---

## Tóm tắt

- **Spec-driven development** là viết đặc tả trước rồi mới cho AI viết code. Lý do: mọi chỗ thiếu trong một prompt ngắn đều bị AI tự đoán, và sửa một phỏng đoán trên giấy rẻ hơn nhiều so với sửa trong code.
- **Tách cái gì khỏi bằng gì.** Spec nói về hành vi và lý do, plan nói về công nghệ và cấu trúc. Đổi công nghệ thì làm lại từ plan.
- **Tự làm được bằng prompt thuần:** bốn prompt cho spec, plan, tasks, implement, mỗi bước ghi ra một file và bước sau đọc file của bước trước. Phần Assumptions là chỗ đáng đọc nhất.
- **Spec Kit** là bộ prompt, template và script của GitHub, không phải agent. Cài bằng `uv tool install specify-cli`, khởi tạo bằng `specify init --here --integration <khoá>`. Với Claude Code, nó cài chín skill vào `.claude/skills/` và phần dùng chung vào `.specify/`.
- **Quy trình:** constitution (một lần cho project) → specify → plan → tasks → implement → converge, lặp implement và converge tới khi báo `Converged`. Ba lệnh tuỳ chọn là clarify, checklist và analyze. Lệnh được gõ trong khung chat của agent; Claude Code dùng dạng `/speckit-<lệnh>`.
- **Sản phẩm của từng bước:** `.specify/memory/constitution.md`, rồi `spec.md`, `plan.md` cùng `research.md`, `data-model.md`, `quickstart.md`, và `tasks.md` trong `specs/<số>-<tên>/`.
- **Trong demo:** ghi lệnh tạo project có `--no-interactive` (tạo vào thư mục con) và link cài Tailwind CSS vào bước plan; chạy implement theo từng phase; kiểm tra cấu hình ngay sau phase Setup, vì AI đã đi sai hướng thì rất khó quay đầu.
- **Chỉnh giao diện theo ảnh:** đưa ảnh thẳng cho coding agent, hoặc nhờ một chatbot phân tích layout thành HTML và Tailwind CSS, đọc lại rồi mới đưa cho agent. Thay đổi trình bày thì không cần mở spec mới.
- **Đánh giá:** Spec Kit làm kỹ và để lại tài liệu tốt, đổi lại tốn token, tốn thời gian và kém linh hoạt. Đáng dùng cho tính năng lớn, mơ hồ, nhiều người cùng làm hoặc cần lưu lý do. Quá nặng cho việc nhỏ, cho POC và cho source code đã có rule tốt.
- **Ba điều cần tỉnh táo:** spec chỉ có giá trị khi có người đọc; test do AI sinh có thể sai cùng với code; dấu tick trong `tasks.md` không phải bằng chứng.

---

[← Bài trước](08-claude-code-skills-subagent-hooks.md) · [Mục lục](README.md) · [Bài tiếp →](10-tong-ket-poc-va-kinh-nghiem.md)
