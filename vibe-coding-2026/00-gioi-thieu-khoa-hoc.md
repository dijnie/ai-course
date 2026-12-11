# Bài 0: Giới thiệu khoá học và bức tranh công cụ AI cho lập trình viên

[Mục lục](README.md) · [Bài tiếp →](01-llm-va-prompting-co-ban.md)

Nếu giao cùng một yêu cầu cho chatbot và cho một agent đang mở repo, vì sao chỉ một bên có thể sửa file và chạy test? Bài đầu giúp các bạn nhận ra khác biệt đó, hiểu vì sao khoá học chọn Claude Code bản CLI làm công cụ chính, biết còn những công cụ nào khác và đọc bảng giá trước khi quyết định trả tiền.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Khoá học này dành cho ai](#khoá-học-này-dành-cho-ai)
- [Lộ trình khoá học](#lộ-trình-khoá-học)
- [Bức tranh công cụ AI cho lập trình](#bức-tranh-công-cụ-ai-cho-lập-trình)
- [Coding agent dạng CLI](#coding-agent-dạng-cli)
- [AI editor](#ai-editor)
- [Công cụ nghiên cứu và trình bày](#công-cụ-nghiên-cứu-và-trình-bày)
- [Vì sao cùng một model mà mỗi công cụ chạy khác nhau](#vì-sao-cùng-một-model-mà-mỗi-công-cụ-chạy-khác-nhau)
- [Các đường gọi model qua API](#các-đường-gọi-model-qua-api)
- [Chọn công cụ theo túi tiền](#chọn-công-cụ-theo-túi-tiền)
- [AI làm tốt gì và làm dở gì](#ai-làm-tốt-gì-và-làm-dở-gì)
- [Việc cần chuẩn bị trước bài sau](#việc-cần-chuẩn-bị-trước-bài-sau)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Biết khoá học hướng tới ai, mục tiêu đầu ra là gì và các bài đi theo trình tự nào.
- Biết công cụ chính của khoá là Claude Code bản CLI chạy trong terminal (thường là terminal tích hợp của VS Code), và Codex CLI là phương án thay thế.
- Nắm được ba nhóm công cụ AI cho lập trình: coding agent dạng CLI, AI editor, công cụ nghiên cứu và trình bày.
- Đọc được một bảng giá công cụ AI: gói cước cố định hay trả theo token, đơn vị hạn mức là gì, bao lâu thì làm mới.
- Giải thích được vì sao cùng một model nhưng chạy trong một chatbot, một AI editor và một coding agent chính hãng lại cho kết quả khác nhau.
- Tính được chi phí của một task khi gọi model qua API key.
- Có kỳ vọng đúng về năng lực của AI: giỏi làm theo mẫu, tài liệu và ví dụ; cần được kiểm chứng ở việc đòi chính xác tuyệt đối và nặng về logic.

## Chuẩn bị

- Biết lập trình ở mức cơ bản trở lên. Khoá học không yêu cầu stack cụ thể.
- **VS Code** và **Git**. VS Code là editor để các bạn đọc code và xem diff; agent chạy trong terminal tích hợp của VS Code, ngay cạnh code.
- Một tài khoản dùng được **Claude Code** từ [Bài 2](02-coding-agent-va-cach-giao-viec.md): gói Claude trả tiền (từ Pro) hoặc tài khoản Console trả theo token. Nếu các bạn đã trả tiền ChatGPT Plus trở lên thì Codex CLI là phương án thay thế. Trước Bài 2, dùng mục [Chọn công cụ theo túi tiền](#chọn-công-cụ-theo-túi-tiền) để chọn gói phù hợp với thời gian thực hành.

---

## Khoá học này dành cho ai

Khoá học dành cho lập trình viên muốn dùng AI để làm việc phát triển phần mềm hằng ngày nhanh hơn và chắc hơn. Có ba điểm các bạn cần nắm rõ ngay từ đầu.

**Công cụ chính là Claude Code bản CLI, còn kỹ thuật thì không phụ thuộc vào công cụ.** Từ [Bài 2](02-coding-agent-va-cach-giao-viec.md), các demo chạy bằng Claude Code trong terminal, thường là terminal tích hợp của VS Code, còn VS Code đóng vai editor để đọc code và xem diff. Mình chọn Claude Code vì đây là agent do chính hãng làm model phát hành, và vì nhiều khái niệm của khoá (master context `CLAUDE.md`, rule, MCP, skills, subagent, hooks) được hiện thực đầy đủ trong đó. Dù vậy, prompting, context engineering, rule, MCP, cách chia task đều là kỹ năng dùng được với mọi coding agent. Codex CLI của OpenAI là phương án thay thế gần nhất và được nhắc tới ở những chỗ cần so sánh. [Bài 7](07-claude-code-co-ban.md) và [Bài 8](08-claude-code-skills-subagent-hooks.md) đi sâu vào riêng Claude Code: cài đặt, permission, plan mode, skills, subagent và hooks.

**Đây không phải khoá dạy người chưa biết code làm ra sản phẩm bằng vài câu chat.** Cách làm trong khoá vẫn là "vibe coding" theo nghĩa các bạn mô tả việc cần làm và để agent viết code. Nhưng mình không muốn các bạn hiểu rằng chỉ cần chat với agent là có sản phẩm chỉn chu từ đầu tới cuối. Với người đã biết code, đôi khi chỉ cần vài từ khoá hay một hướng đi là đủ để prompt tiếp, và các bạn đọc được code để biết agent đang làm đúng hay sai. Với người chưa biết code, khoảng cách đó rất lớn, và khoá này không lấp khoảng cách đó.

**Mục tiêu đầu ra: hoàn thành một project nhỏ, phần lớn do AI viết.** Sau khoá học, các bạn nên dùng AI để hoàn tất một project, dù nhỏ, với khoảng 70% công việc do AI đảm nhận. Chỗ nào AI làm không được thì các bạn xắn tay tự làm. Gợi ý đề tài: chatbot, ứng dụng sinh ảnh, công cụ phân tích văn bản. Nếu học theo nhóm, bạn làm frontend nên bắt cặp với bạn làm backend. Khoá học ngắn, nhưng project có thể kéo dài một tới hai tháng.

Người học khoá này thường đang dùng AI ở những mức rất khác nhau. Các bạn đối chiếu xem mình gần với trường hợp nào:

- Một chủ doanh nghiệp thương mại điện tử tự dựng các công cụ nội bộ nhỏ cho nhân viên (tra cứu đơn hàng, kiểm tra dữ liệu) và nối quy trình kèm chatbot hỗ trợ khách hàng.
- Một trưởng nhóm backend mới chỉ dùng chatbot và một công cụ review code tự động, vì không đủ thời gian đọc hết pull request của cả nhóm.
- Một lập trình viên mobile dùng AI để sinh từng đoạn code trong khung chat, chưa viết rule và chưa học prompting bài bản.
- Một lập trình viên ở công ty chỉ cho phép dùng một công cụ do công ty cấp, đã viết rule để review code và sinh unit test.
- Một sinh viên biết về phân tích thiết kế, muốn dùng AI để bù phần viết code còn chậm.

---

## Lộ trình khoá học

Khoá học gồm 11 bài, đi từ nền tảng (model sinh văn bản thế nào) tới công cụ (coding agent, MCP, Claude Code) rồi tới quy trình làm một dự án (context, kiến trúc, spec, POC). Từ Bài 2 trở đi, công cụ thực hành xuyên suốt là Claude Code bản CLI.

| Bài | Nội dung chính |
|---|---|
| [Bài 0](00-gioi-thieu-khoa-hoc.md) | Khoá học dành cho ai, lộ trình, bức tranh công cụ AI coding, cách chọn công cụ theo túi tiền, AI làm tốt gì và dở gì |
| [Bài 1](01-llm-va-prompting-co-ban.md) | LLM sinh token thế nào, context window, prompt engineering, từ chatbot đến agent, thực hành với LM Studio |
| [Bài 2](02-coding-agent-va-cach-giao-viec.md) | Agent khác chat ở đâu, vòng lặp agent, chi phí, dựng app chat bằng Claude Code CLI và một landing page, thói quen cơ bản khi giao việc |
| [Bài 3](03-context-engineering-cho-du-an.md) | Context engineering, master context (`AGENTS.md`, `CLAUDE.md`), thư mục `ai-doc`, quy trình nghiên cứu, lập plan và chia task |
| [Bài 4](04-mcp-noi-agent-voi-cong-cu.md) | MCP là gì, cài MCP server đầu tiên vào Claude Code, tự viết MCP server cho MySQL, an toàn và tiết kiệm context |
| [Bài 5](05-kien-truc-code-va-rules.md) | Vì sao kiến trúc code quan trọng với AI, hexagonal architecture, rule với `CLAUDE.md` và `.claude/rules`, `AGENTS.md` và Agent Skills |
| [Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md) | OpenClaw, Hermes Agent, Grok Bot và MausBot. Thử memory qua hai phiên, nối Telegram và đặt lịch tổng hợp hoạt động của repo |
| [Bài 7](07-claude-code-co-ban.md) | Cài đặt và đăng nhập Claude Code, permission, plan mode, quản lý context, dựng frontend một mạng xã hội nhỏ |
| [Bài 8](08-claude-code-skills-subagent-hooks.md) | Skills, subagent, hooks, plugin, sinh backend NestJS và MySQL cho project của Bài 7 |
| [Bài 9](09-spec-driven-development-voi-spec-kit.md) | Spec-driven development, GitHub Spec Kit, demo website flash sale |
| [Bài 10](10-tong-ket-poc-va-kinh-nghiem.md) | Dựng POC nhanh bằng AI, điều kiện để AI sửa được lỗi, biến lỗi thành rule, lộ trình tự học tiếp |

```mermaid
flowchart TD
    B0["Bài 0<br/>Giới thiệu và bức tranh công cụ"] --> B1["Bài 1<br/>LLM và prompting"]
    B1 --> B2["Bài 2<br/>Coding agent và cách giao việc"]
    B2 --> B3["Bài 3<br/>Context engineering cho dự án"]
    B3 --> B4["Bài 4<br/>MCP: nối agent với công cụ"]
    B4 --> B5["Bài 5<br/>Kiến trúc code và rules"]
    B5 --> B6["Bài 6<br/>Trợ lý AI tự chủ"]
    B6 --> B7["Bài 7<br/>Claude Code cơ bản"]
    B7 --> B8["Bài 8<br/>Skills, subagent, hooks"]
    B8 --> B9["Bài 9<br/>Spec-driven development"]
    B9 --> B10["Bài 10<br/>Tổng kết: POC và kinh nghiệm"]

    subgraph N1["Nền tảng"]
        B0
        B1
        B2
    end
    subgraph N2["Làm việc với dự án thật"]
        B3
        B4
        B5
    end
    subgraph N3["Mở rộng và công cụ chuyên sâu"]
        B6
        B7
        B8
    end
    subgraph N4["Quy trình và tổng kết"]
        B9
        B10
    end
```

Vài ghi chú để các bạn sắp xếp thời gian:

- Bài 1 tới Bài 5 nên học đúng thứ tự, vì bài sau dùng lại khái niệm của bài trước.
- [Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md) dành cho người muốn trợ lý nhận việc qua tin nhắn hoặc chạy theo lịch. Các bạn có thể quay lại bài này sau khi làm xong Mini Social.
- [Bài 7](07-claude-code-co-ban.md) và [Bài 8](08-claude-code-skills-subagent-hooks.md) dùng chung một project (frontend ở Bài 7, backend ở Bài 8), nên các bạn học liền nhau.
- Claude Code được dùng từ Bài 2. Hướng dẫn cài đặt và đăng nhập đầy đủ nằm ở [Bài 7](07-claude-code-co-ban.md); các bạn đọc trước phần đó được vì nó không cần kiến thức của các bài giữa.

---

## Bức tranh công cụ AI cho lập trình

Công cụ AI ra đời rất nhiều, nên không thể và không cần học hết. Chúng có chung một số yếu tố cốt lõi: các bạn nắm chức năng cơ bản rồi ráp vào công việc hằng ngày, sau đó dùng công cụ nào cũng được. Bài này chỉ nói về các công cụ liên quan tới việc viết code, chia theo ba nhóm cộng một nhóm hạ tầng.

| Nhóm | Công cụ tiêu biểu | Vai trò |
|---|---|---|
| Coding agent dạng CLI | Claude Code, Codex, Antigravity CLI, Cline, Warp | Agent chạy trong terminal, đọc và sửa project, chạy lệnh |
| AI editor | VS Code với GitHub Copilot, Devin Desktop, Trae, Kiro, Antigravity | Editor có sẵn agent và auto complete |
| Nghiên cứu và trình bày | Perplexity, Manus, Genspark | Tìm và tổng hợp nguồn, dựng slide |
| Cổng gọi model qua API | API của từng hãng, Amazon Bedrock, OpenRouter | Lấy API key để chương trình gọi model |

```mermaid
flowchart LR
    DEV["Lập trình viên"] --> CLI["Coding agent dạng CLI<br/>Claude Code, Codex<br/>công cụ chính của khoá"]
    DEV --> ED["AI editor<br/>viết code trong editor"]
    DEV --> RS["Công cụ nghiên cứu<br/>tìm giải pháp, dựng slide"]
    ED --> M["Model<br/>Claude, GPT, Gemini..."]
    CLI --> M
    RS --> M
    APP["Ứng dụng tự viết<br/>trợ lý, script, backend"] --> API["API key<br/>trả theo token"]
    API --> M
```

![AI editor, terminal, công cụ nghiên cứu và một app tự viết cầm API key đều nối dây về cùng một khối model ở giữa](hinh/00-ban-do-cong-cu.webp)

Ranh giới giữa các nhóm khá mờ: nhiều hãng phát hành cùng một agent dưới cả dạng CLI, extension cho editor, ứng dụng desktop và bản chạy trên web. Cách chia ở trên dựa vào nơi các bạn ngồi làm việc nhiều nhất với công cụ đó.

Khoá học dùng nhóm thứ nhất: Claude Code bản CLI là công cụ chính, Codex CLI là phương án thay thế. VS Code vẫn có mặt, nhưng trong vai editor để đọc code, xem diff và chứa terminal nơi agent chạy. Các nhóm còn lại được điểm qua để các bạn biết còn những gì, nhất là khi công ty cấp sẵn một công cụ trong số đó.

### Thuật ngữ dùng trong bài

Bài này dùng một số thuật ngữ mà các bài sau mới đi sâu. Bảng dưới đủ để các bạn theo được phần còn lại.

| Thuật ngữ | Nghĩa ngắn gọn | Học kỹ ở |
|---|---|---|
| Model (LLM) | "Bộ não" sinh ra câu trả lời. Model không tự đọc file hay chạy lệnh được. | [Bài 1](01-llm-va-prompting-co-ban.md) |
| Token | Đơn vị văn bản mà model đọc và viết, cũng là đơn vị tính tiền. Một token ngắn hơn một từ. | [Bài 1](01-llm-va-prompting-co-ban.md) |
| Context window | Lượng token tối đa model nhìn thấy trong một lần gọi: system prompt, lịch sử chat, nội dung file và kết quả chạy lệnh đều tính vào đây. | [Bài 1](01-llm-va-prompting-co-ban.md), [Bài 3](03-context-engineering-cho-du-an.md) |
| System prompt | Phần chỉ dẫn mà nhà làm sản phẩm chèn sẵn trước prompt của các bạn để định hướng hành vi của model. | [Bài 1](01-llm-va-prompting-co-ban.md) |
| Agent | Chương trình bọc quanh model, cho model dùng tool (đọc và sửa file, chạy lệnh, search) và lặp nhiều bước cho tới khi xong việc. | [Bài 2](02-coding-agent-va-cach-giao-viec.md) |
| MCP | Model Context Protocol, chuẩn kết nối để gắn thêm tool và nguồn dữ liệu bên ngoài (database, Figma, tài liệu) vào agent. | [Bài 4](04-mcp-noi-agent-voi-cong-cu.md) |
| Subscription | Trả một khoản cố định mỗi tháng, đổi lại một hạn mức sử dụng (quota). | Bài này |
| API key | Khoá để chương trình gọi thẳng model, tính tiền theo số token thực dùng. | Bài này |
| Credit | Đơn vị quota riêng của từng sản phẩm. Mỗi hãng định nghĩa một kiểu, nên không so trực tiếp con số giữa các hãng được. | Bài này |

### Cách đọc một bảng giá

Trước khi đi vào từng công cụ, các bạn cần một khung để đọc bảng giá. Với công cụ nào cũng hỏi bốn câu:

1. **Trả kiểu gì?** Subscription cố định, trả theo token qua API key, hay subscription kèm một lượng dùng quy ra USD.
2. **Đơn vị hạn mức là gì?** Số tin nhắn, credit, USD lượng dùng, hay chỉ ghi "nhiều hơn gói dưới N lần".
3. **Bao lâu thì làm mới?** Mỗi 5 tiếng, mỗi ngày, mỗi tuần hay mỗi tháng. Hạn mức làm mới theo tuần nghĩa là một ngày làm nặng không đốt hết cả tháng, nhưng hết giữa tuần thì phải chờ.
4. **Hết hạn mức thì sao?** Dừng lại chờ, tự chuyển sang tính tiền theo token, hay cho mua thêm. Câu này quyết định các bạn có bị phát sinh tiền ngoài ý muốn hay không.

---

## Coding agent dạng CLI

Coding agent dạng CLI chạy trong terminal, ngay tại thư mục project. Các bạn gõ yêu cầu, agent tự đọc code, sửa file, chạy lệnh build và test, rồi báo lại. Nhóm này có ba agent do chính hãng làm model phát hành, và vài công cụ độc lập. Đây là nhóm công cụ khoá học dùng: Claude Code là công cụ chính, Codex là phương án thay thế.

| Công cụ | Hãng | Dùng bằng tài khoản nào | Ghi chú |
|---|---|---|---|
| Claude Code | Anthropic | Gói Claude Pro, Max, Ultra, Team, Enterprise, hoặc tài khoản Console trả theo token | Gói Free của Claude không kèm Claude Code |
| Codex | OpenAI | Gói ChatGPT từ Plus trở lên cho bản CLI; hoặc API key | Gói Free và Go chỉ dùng Codex trong ứng dụng desktop. API key chủ yếu dành cho tự động hoá như CI |
| Antigravity CLI | Google | Tài khoản Google; quota cao hơn với Google AI Pro, Ultra | Lệnh `agy` |
| Cline | Cline | Tài khoản Cline hoặc API key của các bạn | Chạy trong VS Code, JetBrains và terminal |
| Warp | Warp | Gói Free cho phép gắn API key riêng; gói Build 20 USD kèm lượng dùng | Terminal có agent tích hợp |

Nguồn của bảng: [Claude Code overview](https://code.claude.com/docs/en/overview), [Claude pricing](https://claude.com/pricing), [Codex pricing](https://learn.chatgpt.com/docs/pricing), [Antigravity getting started](https://antigravity.google/docs/getting-started?tab=cli), [Cline docs](https://docs.cline.bot/getting-started/what-is-cline), [Warp pricing](https://www.warp.dev/pricing).

### Claude Code

Claude Code là coding agent của Anthropic. Đây là công cụ mình dùng nhiều nhất, và là công cụ chính của khoá: từ Bài 2 trở đi, các demo đều chạy bằng Claude Code. Nó có nhiều bề mặt: terminal, extension cho VS Code và JetBrains, ứng dụng desktop và bản web; tất cả dùng chung một engine nên cấu hình của project áp dụng ở mọi nơi.

Khoá học dùng **bản CLI**: các bạn mở thư mục project trong VS Code, mở terminal tích hợp rồi gõ `claude`. Agent làm việc trong terminal, còn các bạn đọc code và xem diff trong editor ngay bên cạnh. Cách làm này giống nhau trên mọi hệ điều hành, và thao tác với agent không đổi dù các bạn mở terminal trong VS Code hay một cửa sổ terminal riêng.

Cách trả tiền có hai đường:

- **Subscription của Claude** (cùng tài khoản với ứng dụng chat Claude): Pro 20 USD, Max 100 USD, Ultra 200 USD mỗi tháng. Gói Free không dùng được Claude Code.
- **Tài khoản Console**: trả theo token, giống mọi API key.

Hạn mức của gói Pro và Max có **hai lớp**: một lớp theo phiên 5 tiếng và một lớp theo tuần. Có hai điều các bạn cần hiểu về hạn mức này:

- Anthropic không công bố hạn mức dưới dạng số prompt cố định. Theo trang giá, các bạn chạm hạn mức nhanh hay chậm tuỳ vào model đang dùng, độ dài hội thoại và độ lớn của file. Một prompt bắt agent đọc cả chục file tốn hơn nhiều so với một câu hỏi ngắn.
- Hạn mức **dùng chung** cho ứng dụng chat Claude và Claude Code. Chat nhiều trên web thì phần còn lại cho việc code ít đi.

```mermaid
flowchart TD
    A["Gửi prompt trong Claude Code"] --> B{"Còn hạn mức của<br/>phiên 5 tiếng?"}
    B -- "Không" --> W1["Chờ phiên 5 tiếng làm mới"]
    B -- "Còn" --> C{"Còn hạn mức tuần?"}
    C -- "Không" --> W2["Chờ sang tuần mới,<br/>nâng gói, hoặc bật usage credits"]
    C -- "Còn" --> D["Agent chạy task"]
```

> **Lưu ý:** Khi chạm hạn mức, Claude cho bật **usage credits** để dùng tiếp và trả thêm theo giá API. Nếu các bạn không muốn phát sinh tiền ngoài gói thì đừng bật mục này, hoặc đặt giới hạn chi hằng tháng cho nó. Nguồn: [Using Claude Code with your Pro or Max plan](https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan).

Phần cài đặt, đăng nhập và cách kiểm tra mình đang dùng subscription hay API key được hướng dẫn từng bước ở [Bài 7](07-claude-code-co-ban.md).

### Codex

Codex là coding agent của OpenAI và là phương án thay thế của khoá. Codex có bản CLI, extension cho IDE, ứng dụng desktop và bản chạy trên cloud; bản CLI làm việc trong terminal giống Claude Code, nên phần lớn thao tác trong bài các bạn làm lại được với Codex, chỉ khác tên lệnh và tên file cấu hình.

Về chi phí, Codex đi kèm các gói ChatGPT, nhưng không phải gói nào cũng có bản CLI. Theo trang giá, gói Free và Go (8 USD) chỉ dùng Codex trong ứng dụng desktop và đang được mở dần; từ gói Plus (20 USD) mới có Codex trên web, CLI, extension cho IDE và iOS; gói Pro có các mức 100, 200 và 500 USD. Với gói Plus, hạn mức tính theo chu kỳ 5 tiếng và có thể kèm giới hạn theo tuần; trang giá chỉ đưa ra con số ước lượng và nói rõ đó không phải hạn mức cố định. Gói Pro hiện không có giới hạn 5 tiếng. Nếu các bạn đã trả tiền ChatGPT Plus thì các bạn đã có sẵn một coding agent dạng CLI để học khoá này.

### Antigravity CLI

Antigravity CLI (lệnh `agy`) là bản terminal của bộ Antigravity. Nó dùng chung tài khoản và quota với các bề mặt khác của Antigravity, nên gói miễn phí cho cá nhân cũng dùng được ở đây.

### Cline

Cline là coding agent độc lập, không gắn với một hãng model nào. Nó chạy dưới dạng extension trong VS Code và JetBrains, và có bản CLI. Điểm khác với ba agent chính hãng là các bạn tự chọn nguồn model: dùng tài khoản Cline có sẵn phần thanh toán, hoặc dán API key của các bạn (API của hãng, OpenRouter, hay một model chạy trên máy qua LM Studio). Vì vậy Cline là công cụ thuận tiện để học cách một agent làm việc với nhiều model khác nhau; [Bài 2](02-coding-agent-va-cach-giao-viec.md) dùng lại ý này.

### Warp

Warp là terminal thay cho terminal gốc của máy, có agent tích hợp. Cách dùng mình thấy có giá trị nhất là hỏi lệnh bằng ngôn ngữ tự nhiên thay vì nhớ cú pháp. Ví dụ các bạn quên lệnh Docker để chạy container PostgreSQL thì prompt thẳng vào terminal:

```text
Start the PostgreSQL container in Docker
```

Agent đề xuất câu lệnh cụ thể rồi chờ các bạn duyệt. Gói Free không kèm lượng AI hằng tháng: các bạn gắn API key của mình hoặc mua lượng dùng khi cần.

> **Lưu ý:** Với mọi agent chạy được lệnh trong terminal, các bạn đọc câu lệnh trước khi cho chạy, nhất là lệnh xoá, ghi đè dữ liệu hoặc đụng tới Git. Cách đặt quyền cho agent được nói ở [Bài 2](02-coding-agent-va-cach-giao-viec.md) và [Bài 7](07-claude-code-co-ban.md).

---

## AI editor

AI editor là editor (đa số dựng trên nền VS Code) có sẵn hai thứ: **auto complete** bằng AI khi các bạn gõ, và một **agent** nhận prompt rồi tự đọc, sửa nhiều file, chạy lệnh. Nhóm này hợp với người muốn vừa tự viết code vừa giao việc cho agent trong cùng một cửa sổ.

Khoá học không dùng nhóm này làm công cụ chính. Các bạn dùng VS Code bình thường làm editor và chạy Claude Code trong terminal tích hợp của nó. Phần dưới chỉ là bức tranh ngắn về những gì đang có, để các bạn biết khi gặp hoặc khi công ty cấp sẵn.

| Công cụ | Hãng | Gói miễn phí | Gói trả tiền thấp nhất | Cách tính hạn mức |
|---|---|---|---|---|
| GitHub Copilot trong VS Code | GitHub | Có | Pro 10 USD mỗi tháng | GitHub AI Credits theo tháng |
| Devin Desktop | Cognition | Có, quota nhẹ cho agent | Pro 20 USD mỗi tháng | Làm mới theo ngày và theo tuần |
| Trae | ByteDance | Có, lượng dùng giới hạn | Pro 20 USD mỗi tháng | Lượng dùng quy ra USD mỗi tháng |
| Kiro | AWS | Có, 50 credit mỗi tháng | Pro 20 USD mỗi tháng | Credit theo tháng |
| Antigravity | Google | Có, cho cá nhân | Qua gói Google AI Pro | Miễn phí làm mới theo tuần, gói trả tiền mỗi 5 tiếng kèm giới hạn tuần |

Nguồn của bảng: [Plans for GitHub Copilot](https://docs.github.com/en/copilot/get-started/plans), [Devin pricing](https://devin.ai/pricing), [Trae pricing](https://www.trae.ai/pricing), [Kiro pricing](https://kiro.dev/pricing/), [Antigravity pricing](https://antigravity.google/pricing).

### GitHub Copilot trong VS Code

Copilot là lựa chọn ít tốn công nhất nếu các bạn đang dùng VS Code và GitHub: cài extension, đăng nhập là có auto complete, chat và agent. Vì khoá học vốn dùng VS Code làm editor, Copilot đi cùng Claude Code được: Copilot gợi ý code khi các bạn tự gõ, còn task nhiều bước thì giao cho Claude Code trong terminal. Hạn mức tính bằng **GitHub AI Credits**.

- **Copilot Free:** auto complete giới hạn 2.000 lượt mỗi tháng, chỉ có chế độ tự chọn model.
- **Copilot Student:** miễn phí cho sinh viên đã xác minh, cũng chỉ có chế độ tự chọn model.
- **Copilot Pro:** 10 USD mỗi tháng, chọn được model.

Với nhu cầu cơ bản và với sinh viên, Copilot là điểm bắt đầu hợp lý.

### Devin Desktop

Devin Desktop là AI editor của Cognition, hãng làm agent Devin. Gói Free có quota nhẹ cho agent kèm Tab completion và inline edit không giới hạn; gói Pro mở các model hàng đầu của nhiều hãng. Hạn mức của gói trả tiền tự làm mới theo ngày và theo tuần, mức tiêu hao của mỗi tin nhắn tuỳ model và độ phức tạp của task. Theo kinh nghiệm của mình, dòng editor này hợp với việc sinh code frontend, đặc biệt là website.

### Trae

Trae là AI editor của ByteDance. Gói Free chỉ có chế độ tự chọn model với lượng dùng giới hạn; gói Pro kèm một lượng dùng quy ra USD mỗi tháng và auto complete không giới hạn. Trae có đủ agent và MCP, nên với các tác vụ thông thường nó không thua các editor khác bao nhiêu.

### Kiro

Kiro là công cụ của AWS, có bản IDE, bản CLI và bản web. Gói Free có 50 credit mỗi tháng. Nếu công ty các bạn làm việc trên AWS và cấp công cụ AI theo tài khoản AWS, nhiều khả năng đây là thứ các bạn được dùng.

### Antigravity

Antigravity là bộ công cụ agent của Google, gồm IDE, CLI và extension. Cá nhân dùng được không cần subscription, với một quota agent cơ bản làm mới theo tuần; các gói Google AI Pro và Ultra có quota cao hơn, làm mới mỗi 5 tiếng. Đây là đường chính thức để dùng các model Gemini cho việc code.

---

## Công cụ nghiên cứu và trình bày

Viết code chỉ là một phần của công việc. Trước đó các bạn phải chọn giải pháp, và sau đó thường phải trình bày lại cho người khác. Nhóm công cụ này lo hai bước đó.

### Perplexity

Perplexity là công cụ tìm kiếm có AI: nó đi search nhiều nguồn, đọc rồi tổng hợp thành câu trả lời có dẫn nguồn. Mình dùng nó cho các câu hỏi so sánh giải pháp. Prompt mẫu:

```text
So sánh MongoDB và PostgreSQL về performance, latency và data consistency
cho một hệ thống đặt hàng có khoảng 500 đơn mỗi phút.
Ưu tiên nguồn là tài liệu chính thức và bài đo đạc có phương pháp rõ ràng.
Với mỗi kết luận, ghi nguồn và ghi rõ chỗ nào các nguồn mâu thuẫn nhau.
```

Gói miễn phí cho 3 lượt Pro Search mỗi ngày, đủ để các bạn làm quen. Nguồn: [bảng so sánh gói của Perplexity](https://perplexity.ai/help-center/en/articles/11187416-which-perplexity-subscription-plan-is-right-for-you).

### Manus và Genspark

**Manus** và **Genspark** là các agent đa dụng: các bạn giao một việc nhiều bước (nghiên cứu một chủ đề, lập bảng so sánh, dựng slide) và agent tự làm tới khi ra sản phẩm. Trong công việc lập trình, mình dùng nhóm này cho một việc cụ thể: biến một bản nghiên cứu dạng text thành slide có bảng và chart để trình bày trong nhóm.

```mermaid
flowchart LR
    Q["Câu hỏi nghiên cứu<br/>ví dụ: MongoDB so với PostgreSQL"] --> P["Perplexity<br/>search và tổng hợp nguồn"]
    P --> R["Bản so sánh dạng text<br/>có dẫn nguồn"]
    R --> G["Manus hoặc Genspark<br/>dựng slide, bảng, chart"]
    G --> S["Slide để trình bày"]
```

Cả hai tính theo credit và đổi gói cước thường xuyên, nên các bạn xem trang chính thức ([manus.im](https://manus.im), [genspark.ai](https://www.genspark.ai)) trước khi đăng ký. Cách dùng công cụ nghiên cứu được thực hành ở [Bài 1](01-llm-va-prompting-co-ban.md), còn bước nghiên cứu giải pháp cho một dự án mới nằm ở [Bài 3](03-context-engineering-cho-du-an.md).

> **Lưu ý:** Kết quả của công cụ nghiên cứu vẫn có thể sai hoặc dẫn nguồn không nói đúng điều được trích. Với quyết định kỹ thuật quan trọng (chọn database, chọn framework), các bạn mở ít nhất hai nguồn gốc ra đọc trước khi tin.

---

## Vì sao cùng một model mà mỗi công cụ chạy khác nhau

Nhiều công cụ cho các bạn chọn cùng một model, ví dụ một model Claude hay GPT. Vậy dùng model đó trong một chatbot, trong một AI editor và trong coding agent chính hãng có khác gì nhau không? Câu trả lời là **có khác, và nhiều khi khác rất xa**. Model chỉ là một thành phần. Có bốn yếu tố tạo ra khác biệt.

![Ba chiếc xe từ xe đẩy, ô tô nhỏ tới xe xưởng đầy đồ nghề, cùng lắp một động cơ giống hệt nhau](hinh/00-cung-mot-model.webp)

**1. System prompt.** Mỗi sản phẩm có bộ system prompt riêng để định hướng model. Một chatbot đa dụng có system prompt cho các tác vụ chung, nên hỏi đáp thì ổn nhưng viết code sẽ yếu hơn một công cụ có system prompt viết riêng cho việc lập trình.

**2. Context.** Chatbot không nhìn thấy source code của các bạn, trừ phần các bạn dán vào. AI editor và coding agent thì đọc được project, và mỗi sản phẩm tự quyết định đọc cái gì, đọc bao nhiêu, tìm file liên quan bằng cách nào. Cùng một câu hỏi, công cụ tìm đúng ba file liên quan sẽ trả lời tốt hơn hẳn công cụ chỉ nhìn file đang mở.

**3. Ngân sách token và mức suy nghĩ.** Mỗi sản phẩm tự chọn cho model suy nghĩ (thinking) nhiều hay ít, đưa bao nhiêu context vào mỗi lượt, và cắt hoặc tóm tắt lịch sử hội thoại khi nào. Các lựa chọn này gắn với bài toán chi phí: một gói giá cố định khiến nền tảng có lý do tiết kiệm token. Các bạn nên đọc ý này như một động cơ kinh tế có thật, không phải bằng chứng rằng một sản phẩm cụ thể cố tình làm model yếu đi. Cách kiểm chứng duy nhất đáng tin là tự so sánh trên việc của mình (xem [Bài tập thực hành](#bài-tập-thực-hành)).

**4. Thiết kế agent.** Đây là yếu tố khác biệt lớn nhất. Cùng là coding agent, nhưng cách thiết kế vòng lặp và bộ tool quyết định agent làm việc kỹ tới đâu. Lấy ví dụ một prompt đơn giản là viết một API mới cho backend:

| Agent thiết kế sơ sài | Agent thiết kế kỹ |
|---|---|
| Sinh code xong là báo hoàn thành | Chạy linter để kiểm tra syntax và convention |
| Không kiểm tra code có chạy không | Chạy lệnh build và test, đọc lỗi rồi tự sửa |
| Không đụng tới tài liệu | Cập nhật tài liệu, README nếu project có |
| Khi refactor chỉ sửa đúng hàm được nhắc tới | Khi refactor một hàm thì tìm và cập nhật mọi chỗ đang gọi hàm đó |

```mermaid
flowchart TD
    U["Prompt của các bạn"] --> SP["1. System prompt của sản phẩm"]
    CTX["2. Context: source code, file đang mở,<br/>kết quả tìm kiếm trong project"] --> SP
    SP --> BG["3. Ngân sách token và mức thinking<br/>do sản phẩm cấu hình"]
    BG --> M["Model"]
    M --> AG["4. Vòng lặp agent của sản phẩm:<br/>gọi tool, lint, build, test, sửa lại"]
    AG -- "chưa xong" --> M
    AG -- "xong" --> O["Kết quả"]
```

Từ bốn yếu tố này có hai kết luận thực hành:

- **Đừng viết code nghiêm túc trên chatbot đa dụng.** Dùng một công cụ được làm cho việc lập trình, vì nó có context của project và có vòng lặp kiểm tra.
- **Muốn thấy đúng năng lực của một model thì dùng đường chính hãng:** gọi thẳng model qua API key, hoặc dùng agent do chính hãng làm model phát hành (Claude Code của Anthropic, Codex của OpenAI, Antigravity của Google). Hãng làm model là bên hiểu model của mình nhất và không phải trả tiền token cho một bên khác.

Điều này không có nghĩa AI editor của bên thứ ba là kém. Chúng mạnh ở trải nghiệm trong editor, ở auto complete, và ở việc cho các bạn đổi qua lại giữa model của nhiều hãng. Cách vòng lặp agent hoạt động được mổ xẻ ở [Bài 2](02-coding-agent-va-cach-giao-viec.md).

---

## Các đường gọi model qua API

Ngoài subscription, các bạn có thể dùng model qua API key và trả theo token. Các bạn cần đường này khi tự viết ứng dụng gọi model, khi cấu hình nhà cung cấp model cho trợ lý tự chạy ([Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md)), hoặc khi dùng một agent cho phép gắn key riêng như Cline.

### Tính tiền theo token

Giá API tính riêng cho **input** (mọi thứ gửi lên model: system prompt, lịch sử chat, nội dung các file agent đã đọc) và **output** (phần model viết ra). Lấy ví dụ Claude Sonnet 5.5, theo [bảng giá của Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) là 2 USD cho 1 triệu token input và 10 USD cho 1 triệu token output.

Giả sử một lượt agent gửi lên 20.000 token input và nhận về 2.000 token output:

```text
Input:  20.000 × 2  / 1.000.000 = 0,04 USD
Output:  2.000 × 10 / 1.000.000 = 0,02 USD
Tổng một lượt:                    0,06 USD
```

Một task của agent gồm nhiều lượt như vậy: mỗi lần đọc file hay chạy lệnh là một lượt, và lượt sau gửi lại toàn bộ lịch sử của các lượt trước. Vì vậy một task vừa phải có thể tốn từ vài chục cent tới vài USD, và chi phí tăng nhanh theo độ dài hội thoại. Cơ chế prompt caching làm giảm đáng kể phần input lặp lại; [Bài 2](02-coding-agent-va-cach-giao-viec.md) giải thích cơ chế này và cách tính phí của từng agent.

Đây là lý do subscription thường lợi hơn API key với người code hằng ngày, còn API key hợp với ứng dụng tự viết và với việc dùng ít, không đều.

> **Lưu ý:** Đừng so giá giữa các model chỉ bằng đơn giá mỗi triệu token. Mỗi model có tokenizer riêng nên cùng một đoạn văn bản cho ra số token khác nhau, và model suy nghĩ nhiều thì sinh nhiều output token hơn cho cùng một việc. Muốn so sánh thật, các bạn chạy cùng một task trên hai model rồi đối chiếu chi phí thực tế.

### So sánh các đường

| Đường | Đặc điểm | Dùng khi nào |
|---|---|---|
| API key chính hãng | Tính theo token, đúng năng lực của model, ổn định | Production, ứng dụng tự viết |
| Amazon Bedrock và các nền tảng cloud | Model chạy trong hạ tầng cloud của doanh nghiệp, tính tiền qua hoá đơn cloud | Công ty đã dùng AWS, có yêu cầu về dữ liệu hoặc có credit cloud |
| OpenRouter | Một tài khoản, một API key, gọi được model của rất nhiều hãng | Cần thử và so sánh nhiều model |

Vài điểm cần biết:

- **Amazon Bedrock:** theo cam kết của AWS, nội dung gửi qua Bedrock không được chia sẻ cho hãng làm model và không được dùng để train model. Đây là lý do nhiều doanh nghiệp chọn đường này. Nguồn: [Amazon Bedrock FAQs](https://aws.amazon.com/bedrock/faqs/).
- **OpenRouter:** theo FAQ của họ, giá model không bị cộng thêm, nhưng mỗi lần nạp credit chịu phí 5,5% (tối thiểu 0,80 USD). OpenRouter cũng có một số model miễn phí với giới hạn số request mỗi ngày, tiện để tập gọi API mà chưa cần nạp tiền. Nguồn: [OpenRouter FAQ](https://openrouter.ai/docs/faq).
- **Model chạy trên máy:** LM Studio cũng mở một API cục bộ để ứng dụng gọi vào model trên máy các bạn, hoàn toàn không tốn tiền token. Các bạn sẽ dùng đường này ở [Bài 1](01-llm-va-prompting-co-ban.md) và [Bài 2](02-coding-agent-va-cach-giao-viec.md).

> **Lưu ý:** Trên mạng có các dịch vụ trung gian bán lại credit API với giá rẻ hơn nhiều so với giá gốc. Request của các bạn đi qua máy chủ của bên trung gian, nên về nguyên tắc họ đọc được toàn bộ prompt và code các bạn gửi, và độ ổn định không được ai cam kết. Đừng gửi qua đó source code của công ty, dữ liệu khách hàng hay secret, và đừng dùng cho production.

---

## Chọn công cụ theo túi tiền

Các bạn không cần nhiều công cụ để học khoá này. Nguyên tắc của mình:

1. **Bắt đầu bằng thứ miễn phí.** Bài 0 và Bài 1 chỉ cần LM Studio và các gói miễn phí. Từ Bài 2, các demo dùng Claude Code, nên tới lúc đó các bạn mới cần quyết định trả tiền.
2. **Mỗi lúc chỉ trả tiền cho một công cụ.** Dùng tới khi thấy rõ nó thiếu gì rồi mới đổi.
3. **Trả theo tháng, không trả theo năm.** Công cụ AI đổi quá nhanh; gói năm khoá các bạn vào một lựa chọn mà vài tháng sau có thể không còn tối ưu.
4. **Đọc kỹ điều gì xảy ra khi hết hạn mức** và đặt giới hạn chi ở mọi chỗ có tự động tính thêm tiền.

```mermaid
flowchart TD
    S{"Các bạn sẵn sàng trả<br/>bao nhiêu mỗi tháng?"}
    S -- "Khoảng 20 USD" --> P1{"Đã có sẵn<br/>ChatGPT Plus?"}
    P1 -- "Không" --> P3["Claude Pro để dùng Claude Code CLI,<br/>công cụ chính của khoá"]
    P1 -- "Có" --> P2["Dùng Codex CLI đi kèm gói,<br/>làm lại demo theo cách tương đương"]
    S -- "0 USD" --> F1["Antigravity CLI hoặc Cline với model<br/>trong LM Studio để tập giao việc,<br/>Copilot Free hoặc Student trong VS Code"]
    S -- "Công ty trả" --> C1["Dùng công cụ công ty cấp,<br/>hỏi rõ chính sách dữ liệu"]
```

Gợi ý theo hoàn cảnh:

- **Muốn theo sát demo của khoá:** gói Claude Pro để dùng Claude Code CLI. Đây là lựa chọn mình khuyên, vì từ Bài 2 trở đi các demo đều chạy bằng công cụ này.
- **Đã trả tiền ChatGPT Plus trở lên:** dùng luôn Codex CLI đi kèm, không cần mua thêm. Các bạn làm lại demo theo cách tương đương; tên lệnh và tên file cấu hình khác Claude Code một chút.
- **Sinh viên, chưa muốn trả tiền:** Copilot Student trong VS Code cho việc hằng ngày, kèm Antigravity CLI (miễn phí cho cá nhân) để tập giao việc cho agent trong terminal. Khi muốn theo sát các demo bằng Claude Code thì cân nhắc gói Claude Pro trong một tháng.
- **Chưa muốn trả tiền:** dùng các gói miễn phí ở trên, cộng với model chạy trên máy trong LM Studio để luyện prompt không giới hạn. Cline gắn với LM Studio cho các bạn một coding agent không tốn tiền token, dù model nhỏ trên máy làm được ít hơn nhiều.
- **Đã quen một AI editor:** vẫn giữ editor đó để gõ code, và chạy Claude Code trong terminal tích hợp của nó cho các task nhiều bước.
- **Tự viết ứng dụng gọi model hoặc cần thử nhiều model:** API key chính hãng cho sản phẩm thật, OpenRouter để chỉ phải nạp tiền một nơi khi thử nghiệm.
- **Công ty cấp công cụ:** dùng công cụ đó cho code của công ty. Đừng đưa source code của công ty vào tài khoản cá nhân khi chưa được phép.

> **Lưu ý:** Đừng mua tài khoản dùng chung. Các bạn không biết bao nhiêu người đang dùng cùng tài khoản, hạn mức có thể bị người khác dùng hết trước khi tới lượt mình, lịch sử hội thoại (có cả code của các bạn) nằm chung một chỗ, và việc này vi phạm điều khoản dịch vụ nên tài khoản có thể bị khoá bất cứ lúc nào.

---

## AI làm tốt gì và làm dở gì

Kỳ vọng sai là nguyên nhân phổ biến nhất khiến người mới thất vọng với AI: hoặc tin quá mức rồi nhận về code sai, hoặc thử một lần thấy dở rồi bỏ. Phần này là kinh nghiệm cá nhân của mình, các bạn dùng nó như điểm xuất phát rồi tự kiểm chứng trên việc của mình.

### AI là một bước tiến của công cụ

Mình coi AI là một công cụ, nằm trên cùng một dòng tiến hoá với các công cụ lập trình khác:

```mermaid
flowchart LR
    A["Text editor trơn"] --> B["Auto complete<br/>hiểu ngôn ngữ và source code"]
    B --> C["AI auto complete<br/>gợi ý cả đoạn code"]
    C --> D["Agent:<br/>nhận prompt, tự thêm sửa xoá file,<br/>tự build và kiểm tra"]
```

Ở bước cuối, vai trò của các bạn dịch chuyển: ít gõ code hơn, nhiều mô tả yêu cầu, cung cấp context và kiểm tra kết quả hơn. Phần còn lại của khoá học dạy chính ba việc đó.

### Việc AI làm tốt

AI làm tốt nhất khi có thứ để bám vào.

- **Làm theo mẫu có sẵn trong codebase.** Ví dụ backend của các bạn đã có ba module viết chuẩn (CRUD, kết nối database, validate, test). Các bạn nhờ AI làm module thứ tư, cũng là CRUD nhưng khác nghiệp vụ, khác bảng. AI làm việc này rất tốt, kể cả phần test. Đây là lý do [Bài 5](05-kien-truc-code-va-rules.md) dành thời gian cho kiến trúc code: codebase càng nhất quán thì AI càng dễ làm đúng.
- **Làm với công nghệ phổ biến.** Model được train trên rất nhiều code của các ngôn ngữ và framework thông dụng, nên sinh code cho chúng rất ổn.
- **Làm theo tài liệu, ví dụ, bản tham khảo.** Từ một trang tài liệu hoặc một ví dụ, AI sinh ra được một thứ tương đương phù hợp với nhu cầu của các bạn.
- **Sinh giao diện tự do.** Khi các bạn chỉ mô tả ý và bố cục chung (dark mode, mấy section, kiểu layout gì) rồi để AI tự thiết kế, kết quả thường đẹp và nhanh. Các công cụ dựng app từ prompt như [v0](https://v0.app) hay [Lovable](https://lovable.dev) làm đúng kiểu việc này.
- **Việc lặp lại và tốn công:** viết test cho code chưa có test, sửa lỗi lint hàng loạt, viết tài liệu từ code, đọc và tóm tắt một codebase lạ.

Hệ quả thực hành: với **framework mới hoặc phiên bản mới**, model chưa biết hoặc biết sai, nên các bạn phải đưa tài liệu và ví dụ cho nó trước. [Bài 4](04-mcp-noi-agent-voi-cong-cu.md) hướng dẫn cách cấp tài liệu mới cho agent một cách tự động.

### Việc AI làm dở

**Khớp chính xác một thiết kế có sẵn.** Khi các bạn có một file Figma chỉn chu và cần code ra đúng từng chi tiết, AI dựng được layout và component nhưng thường lệch ở khoảng cách, font, trạng thái hover và từng breakpoint. Figma có [MCP server chính thức](https://developers.figma.com/docs/figma-mcp-server/) cấp cho agent dữ liệu thiết kế có cấu trúc (variable, component, layout) thay vì để model đoán từ ảnh chụp, và việc này giúp nhiều. Dù vậy, tài liệu của Figma không cam kết kết quả khớp tuyệt đối, nên các bạn vẫn phải tự đối chiếu.

| Kiểu yêu cầu giao diện | Kỳ vọng hợp lý |
|---|---|
| Tự do, chỉ mô tả ý và bố cục chung | Kết quả tốt ngay từ lượt đầu |
| Khớp chính xác một file thiết kế, responsive theo từng breakpoint | AI dựng khung, các bạn so từng màn hình và sửa từng chỗ lệch |

Cách làm thực tế khi phải code theo thiết kế: để AI dựng layout và component trước, sau đó các bạn so từng màn hình với design rồi prompt lại từng chỗ lệch cụ thể ("khoảng cách giữa tiêu đề và mô tả là 24px, đang là 16px"), thay vì nói chung chung "làm cho giống hơn".

**Việc nặng về logic mà không có cách kiểm chứng.** Model có thể đưa ra một lời giải trông rất hợp lý nhưng sai ở một trường hợp biên. Với thuật toán, tính tiền, phân quyền, xử lý đồng thời, các bạn đừng tin kết quả chỉ vì nó đọc trôi chảy. Câu hỏi hữu ích không phải là "AI có thật sự suy luận không" mà là "task này mình kiểm chứng kết quả bằng cách nào": có test không, có chạy thử được không, có ai đọc lại không.

**Việc thiếu context.** AI không biết những gì không nằm trong context: quyết định nghiệp vụ nằm trong đầu các bạn, quy ước của nhóm chưa viết ra, lý do một đoạn code kỳ lạ tồn tại. Phần lớn lỗi "AI làm sai" trong thực tế là lỗi thiếu context, và đó là chủ đề của [Bài 3](03-context-engineering-cho-du-an.md).

**Tự biết mình sai.** Agent hay báo "đã hoàn thành" kể cả khi chưa chạy thử. Các bạn luôn yêu cầu bằng chứng: kết quả chạy test, kết quả build, hoặc tự mở ứng dụng lên xem.

---

## Việc cần chuẩn bị trước bài sau

[Bài 1](01-llm-va-prompting-co-ban.md) nói về cách LLM hoạt động và có phần thực hành trên một model chạy ngay trên máy. Các bạn chuẩn bị trước:

1. **Cài LM Studio.** Tải bộ cài cho hệ điều hành của mình tại [lmstudio.ai](https://lmstudio.ai). Theo [yêu cầu hệ thống chính thức](https://lmstudio.ai/docs/app/system-requirements): Mac cần chip Apple Silicon và macOS 14 trở lên; Windows x64 cần CPU hỗ trợ AVX2; Linux cần Ubuntu 20.04 trở lên. Mức RAM khuyến nghị là 16 GB, máy 8 GB vẫn chạy được model nhỏ.
2. **Tải sẵn một model nhỏ**, vì việc tải model khá lâu. Mình gợi ý **Gemma 3 bản 1B**: trang model ghi bộ nhớ tối thiểu khoảng 755 MB nên gần như máy nào cũng chạy được.
   - Cách tải trong giao diện: mở LM Studio, vào mục tìm model, gõ `gemma-3-1b` rồi bấm tải.
   - Nếu quen dòng lệnh, các bạn dùng công cụ `lms` đi kèm LM Studio:

     ```bash
     lms get google/gemma-3-1B-it-QAT
     ```

   - Kiểm tra: tải xong, các bạn load model trong tab chat và gửi thử một câu. Model trả lời được là máy đã sẵn sàng. Model 1B rất nhỏ nên trả lời sai hoặc ngô nghê là bình thường; mục đích của nó là để quan sát và luyện prompt, không phải để viết code. Nguồn: [Gemma 3 1B trên LM Studio](https://lmstudio.ai/models/google/gemma-3-1b).
3. **Cài VS Code và Git** nếu máy chưa có.
4. **Tạo tài khoản** ở một công cụ nghiên cứu (ví dụ Perplexity, gói miễn phí là đủ) và quyết định trước gói dùng Claude Code (hoặc Codex CLI nếu đã có ChatGPT Plus), vì [Bài 2](02-coding-agent-va-cach-giao-viec.md) bắt đầu dùng agent.
5. **Nghĩ một ý tưởng project** để làm xuyên suốt khoá: chatbot, ứng dụng sinh ảnh, công cụ phân tích văn bản, hoặc một công cụ nội bộ các bạn đang cần. Chọn đề tài đủ nhỏ để một người hoặc một nhóm ba bốn người làm được.

---

## Lỗi thường gặp và mẹo

- **Viết code nghiêm túc trên chatbot đa dụng.** Chatbot không có context của source code và system prompt không tối ưu cho việc lập trình, nên kết quả kém hơn coding agent dù cùng model.
- **Mua gói theo năm.** Công cụ AI đổi giá, đổi hạn mức và đổi chủ rất nhanh. Mua theo tháng để dễ đổi công cụ.
- **Mua tài khoản dùng chung.** Hạn mức bị chia không kiểm soát, code của các bạn nằm chung lịch sử với người lạ, và tài khoản có thể bị khoá.
- **So sánh hạn mức giữa các hãng bằng con số.** "1.000 credit" của hãng này không so được với "20 USD lượng dùng" của hãng kia. So bằng cách dùng thử cùng một loại task trong một tuần.
- **Bật tính thêm tiền mà không đặt giới hạn.** Usage credits, auto top-up, credit nạp trước đều tiện, nhưng một task agent chạy dài trên model đắt có thể tiêu nhanh hơn các bạn tưởng. Đặt giới hạn chi hằng tháng ngay khi bật.
- **Quên rằng hạn mức dùng chung giữa chat và agent.** Với gói Claude, chat dài trên web làm hụt phần dành cho Claude Code trong cùng chu kỳ. Khi cần dành hạn mức cho việc code thì hạn chế chat dài.
- **Để sẵn API key trong biến môi trường rồi dùng agent bằng subscription.** Một số agent ưu tiên API key nếu thấy nó trong môi trường (ví dụ Claude Code với `ANTHROPIC_API_KEY`), và các bạn bị tính tiền theo token dù đã trả subscription. Cách kiểm tra cụ thể nằm ở [Bài 7](07-claude-code-co-ban.md).
- **Gửi code công ty qua dịch vụ trung gian giá rẻ.** Bên trung gian đọc được mọi thứ các bạn gửi. Chỉ dùng đường chính hãng hoặc đường công ty cho phép.
- **Kỳ vọng AI code giao diện khớp 100% thiết kế.** Tính trước thời gian để tự đối chiếu và sửa từng chỗ lệch.
- **Tin "đã hoàn thành" của agent.** Luôn đòi bằng chứng: test chạy qua, build thành công, hoặc tự mở lên xem.
- **Cài quá nhiều công cụ cùng lúc.** Mỗi công cụ có phím tắt, cấu hình và thói quen riêng. Chọn một cái, dùng cho thành thạo, rồi mới thử cái khác.
- **Mẹo với framework mới:** luôn đưa tài liệu và một ví dụ chạy được cho model trước khi yêu cầu sinh code.
- **Mẹo khi gõ lệnh:** tắt bộ gõ tiếng Việt trước khi gõ lệnh trong terminal hay trong agent, để tránh sai ký tự.
- **Mẹo tiết kiệm khi học:** luyện prompt trên model chạy trong LM Studio. Chi phí bằng không và các bạn thấy rõ tác dụng của prompt hơn khi model yếu.

---

## Câu hỏi thường gặp

**Mình chưa biết code thì học khoá này được không?**
Các bạn vẫn theo được các bài đầu, nhưng từ [Bài 3](03-context-engineering-cho-du-an.md) trở đi các bạn cần đọc được code để biết agent làm đúng hay sai. Khoá học được thiết kế cho người đã biết lập trình ở mức cơ bản.

**Có bắt buộc phải mua subscription để học không?**
Bài 0 và Bài 1 làm được với LM Studio và các gói miễn phí. Từ [Bài 2](02-coding-agent-va-cach-giao-viec.md), các demo dùng Claude Code, nên các bạn cần một gói Claude trả tiền (từ Pro) hoặc tài khoản Console trả theo token. Nếu đã có ChatGPT Plus trở lên, các bạn theo được bằng Codex CLI. Không muốn trả tiền thì các bạn vẫn học được phần kỹ thuật với Antigravity CLI hoặc Cline gắn model trong LM Studio, nhưng phải tự chuyển các bước demo sang công cụ đó.

**Dùng một model trong AI editor có khác dùng chính model đó trong agent chính hãng không?**
Có. Model giống nhau nhưng system prompt, cách cấp context, ngân sách token và thiết kế vòng lặp agent khác nhau, nên kết quả khác nhau. Xem mục [Vì sao cùng một model mà mỗi công cụ chạy khác nhau](#vì-sao-cùng-một-model-mà-mỗi-công-cụ-chạy-khác-nhau).

**Vậy AI editor của bên thứ ba có đáng dùng không?**
Có, nếu các bạn cần trải nghiệm trong editor, auto complete tốt và khả năng đổi qua lại giữa model của nhiều hãng. Chúng không kém, chỉ là một lựa chọn với ưu nhược điểm khác.

**Đã dùng một AI editor rồi, có dùng thêm Claude Code hoặc Codex được không?**
Được. Bản CLI của cả hai chạy trong terminal, nên các bạn mở terminal tích hợp của editor quen thuộc rồi chạy agent ở đó: agent chính hãng lo task lớn, editor quen thuộc lo việc gõ code hằng ngày. Chỉ cần nhớ nguyên tắc mỗi lúc trả tiền cho một công cụ, trừ khi các bạn thấy rõ lợi ích của cái thứ hai.

**Subscription hay API key lợi hơn?**
Code hằng ngày thì subscription thường lợi hơn, vì một task agent tiêu rất nhiều token. API key hợp với ứng dụng tự viết, với việc dùng ít và không đều, và với tự động hoá như CI.

**Vì sao khoá học chọn Claude Code bản CLI?**
Claude Code là agent do chính hãng làm model phát hành, và các khái niệm của khoá (`CLAUDE.md`, rule, MCP, skills, subagent, hooks) đều có sẵn trong đó để thực hành. Bản CLI chạy trong bất kỳ terminal nào, nên các bạn giữ VS Code làm editor và không bị gắn vào một editor riêng.

**Claude Code được dạy ở bài nào?**
Claude Code được dùng xuyên suốt từ [Bài 2](02-coding-agent-va-cach-giao-viec.md). Cài đặt, đăng nhập và cách dùng cơ bản được hướng dẫn đầy đủ ở [Bài 7](07-claude-code-co-ban.md), phần nâng cao ở [Bài 8](08-claude-code-skills-subagent-hooks.md). Các bạn đọc trước phần cài đặt của Bài 7 được, vì nó không cần kiến thức của các bài giữa.

**Sinh viên nên dùng gì?**
Copilot Student trong VS Code cho nhu cầu cơ bản, kèm Antigravity CLI miễn phí để tập giao việc cho agent. Khi theo các demo dùng Claude Code hoặc có dự án nghiêm túc hơn thì cân nhắc gói Claude Pro khoảng 20 USD.

**Công ty chỉ cho dùng một công cụ nhất định thì sao?**
Kỹ thuật trong khoá không phụ thuộc công cụ, nên các bạn áp dụng được với công cụ công ty cấp. Các demo dùng Claude Code thì các bạn thực hành bằng project cá nhân. Nếu công ty làm việc trên AWS, các bạn hỏi thử về Amazon Bedrock hoặc Kiro.

**Model chạy trên máy trong LM Studio có thay được các model trả tiền không?**
Với việc luyện prompt và hiểu cơ chế thì được. Với việc viết code thật thì model nhỏ chạy trên máy cá nhân còn cách khá xa các model hàng đầu. Các bạn dùng nó để học, không dùng để đánh giá năng lực của AI.

**AI là trợ thủ hay mối đe doạ với lập trình viên?**
Mình coi AI là một công cụ, bước tiếp theo sau auto complete. Việc viết code nhanh hơn nhiều, còn việc hiểu yêu cầu, chọn giải pháp, cung cấp context và kiểm tra kết quả vẫn thuộc về các bạn. Cách chuẩn bị tốt nhất là biết dùng AI thành thạo và có sản phẩm thật trong portfolio.

---

## Bài tập thực hành

1. **Chuẩn bị máy cho bài sau.** Cài LM Studio, tải Gemma 3 1B, load model và gửi ba câu: một câu hỏi kiến thức chung, một yêu cầu viết hàm đảo chuỗi bằng ngôn ngữ các bạn quen, và phép tính `17 × 23`. Ghi lại câu nào model trả lời đúng, câu nào sai. **Tiêu chí đạt:** model chạy được trên máy và các bạn có ghi chú về giới hạn của một model nhỏ để đối chiếu ở Bài 1.

2. **Lập bảng giá của riêng mình.** Chọn ba công cụ trong bài mà các bạn cân nhắc dùng, mở trang giá chính thức của từng cái và trả lời bốn câu hỏi ở mục [Cách đọc một bảng giá](#cách-đọc-một-bảng-giá): trả kiểu gì, đơn vị hạn mức, chu kỳ làm mới, hết hạn mức thì sao. **Tiêu chí đạt:** một bảng ba dòng bốn cột có ghi ngày kiểm tra, kèm quyết định các bạn sẽ dùng công cụ nào trong khoá và lý do trong một câu.

3. **Tính tiền theo token.** Với giá 2 USD input và 10 USD output cho 1 triệu token, tính chi phí của một task agent gồm 12 lượt gọi, mỗi lượt trung bình 30.000 token input và 1.500 token output (bỏ qua prompt caching). Sau đó ước lượng 20 USD chạy được bao nhiêu task như vậy. **Tiêu chí đạt:** kết quả khớp đáp án sau: mỗi lượt 0,06 + 0,015 = 0,075 USD; cả task 0,90 USD; 20 USD được khoảng 22 task.

4. **Cùng model, khác công cụ.** Chọn một repo nhỏ của các bạn và một task rõ ràng (ví dụ thêm một hàm validate có kèm test). Giao đúng một prompt đó cho hai công cụ đang có, ví dụ một chatbot trên web và Claude Code (hoặc Codex CLI); nếu được thì chọn cùng một model. So sánh theo bốn yếu tố của mục [Vì sao cùng một model mà mỗi công cụ chạy khác nhau](#vì-sao-cùng-một-model-mà-mỗi-công-cụ-chạy-khác-nhau). **Tiêu chí đạt:** một ghi chú ngắn trả lời được ba câu bằng quan sát cụ thể: công cụ nào tự đọc code liên quan, công cụ nào tự chạy lint, build hoặc test, và kết quả nào chạy được ngay mà không phải sửa tay.

5. **Thử ranh giới của AI.** Trong một công cụ có gói miễn phí, yêu cầu AI dựng một landing page tự do cho ý tưởng project của các bạn, chỉ mô tả ý và bố cục. Sau đó chọn một trang web có thật mà các bạn thích và yêu cầu AI dựng lại cho thật giống từ một ảnh chụp màn hình. **Tiêu chí đạt:** các bạn liệt kê được ít nhất năm điểm lệch cụ thể ở lượt thứ hai (khoảng cách, font, màu, hover, responsive) và nêu được vì sao lượt thứ nhất không có khái niệm "lệch".

---

## Tóm tắt

- **Khoá học** dành cho người đã biết code, muốn dùng AI để làm phần mềm nhanh và chắc hơn. Kỹ thuật trong khoá không phụ thuộc công cụ. Mục tiêu: hoàn thành một project nhỏ với phần lớn code do AI viết.
- **Lộ trình 11 bài:** LLM và prompting → coding agent → context engineering → MCP → kiến trúc code và rules → Trợ lý AI tự chủ → Claude Code cơ bản → skills, subagent, hooks → spec-driven development → tổng kết POC và kinh nghiệm.
- **Công cụ chính của khoá:** Claude Code bản CLI, chạy trong terminal tích hợp của VS Code; Codex CLI là phương án thay thế.
- **Ba nhóm công cụ:** coding agent dạng CLI (Claude Code, Codex, Antigravity CLI, Cline, Warp), AI editor (Copilot trong VS Code, Devin Desktop, Trae, Kiro, Antigravity), công cụ nghiên cứu và trình bày (Perplexity, Manus, Genspark).
- **Đọc bảng giá bằng bốn câu hỏi:** trả kiểu gì, đơn vị hạn mức là gì, bao lâu làm mới, hết hạn mức thì sao. Con số giữa các hãng không so trực tiếp được.
- **Cùng model, khác kết quả** vì bốn yếu tố: system prompt, context, ngân sách token và mức thinking, thiết kế vòng lặp agent. Muốn thấy đúng năng lực của model thì dùng API key hoặc agent chính hãng.
- **Claude Code** dùng bằng gói Claude trả tiền hoặc tài khoản Console; hạn mức của gói Pro và Max có hai lớp (phiên 5 tiếng và theo tuần) và dùng chung với ứng dụng chat. Cài đặt và đăng nhập ở [Bài 7](07-claude-code-co-ban.md).
- **API key** tính tiền theo token input và output. Một task agent gồm nhiều lượt nên tốn hơn các bạn tưởng; code hằng ngày thì subscription thường lợi hơn.
- **Đường API:** key chính hãng cho production, Bedrock cho doanh nghiệp trên AWS, OpenRouter để thử nhiều model, LM Studio để gọi model trên máy. Không gửi code công ty qua dịch vụ trung gian giá rẻ.
- **Chọn công cụ:** gói Claude Pro để theo sát demo, Codex CLI nếu đã có ChatGPT Plus; bắt đầu bằng thứ miễn phí, mỗi lúc trả tiền cho một công cụ, trả theo tháng, đặt giới hạn chi, không mua tài khoản dùng chung.
- **AI giỏi** làm theo mẫu trong codebase, theo tài liệu và ví dụ, với công nghệ phổ biến, và sinh giao diện tự do. **AI dở** ở việc khớp chính xác một thiết kế, việc nặng về logic không có cách kiểm chứng, và việc thiếu context. Luôn đòi bằng chứng trước khi tin "đã hoàn thành".
- **Chuẩn bị cho bài sau:** cài LM Studio, tải Gemma 3 bản 1B, cài VS Code và Git, nghĩ ý tưởng project.

---

[Mục lục](README.md) · [Bài tiếp →](01-llm-va-prompting-co-ban.md)
