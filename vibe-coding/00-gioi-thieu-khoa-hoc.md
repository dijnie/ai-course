# Bài 0: Giới thiệu khoá học và bức tranh công cụ AI cho lập trình viên

[Mục lục](README.md) · [Bài tiếp →](01-llm-va-prompting-co-ban.md)

Bài mở đầu này chưa đi vào kỹ thuật. Nó trả lời ba câu hỏi nền: khoá học dạy gì và dành cho ai, hiện có những công cụ AI nào cho việc lập trình và nên trả tiền cho cái nào, và AI thật sự làm tốt việc gì, làm dở việc gì. Phần lớn giá trị của bài nằm ở kinh nghiệm dùng thực tế: vì sao cùng một model mà dùng ở mỗi sản phẩm lại cho chất lượng khác nhau, cách tính quota của từng gói, và những đường dùng model với chi phí thấp khi còn đang học.

Lưu ý về mốc thời gian: các đánh giá công cụ trong bài dựa trên trải nghiệm dùng khoảng quý 3 năm 2025 (các mốc như GPT-5, giới hạn theo tuần của Claude và khuyến mãi Perplexity qua PayPal đều rơi vào tháng 8 và tháng 9 năm 2025). Mọi tên model, giá tiền, hạn mức và chương trình khuyến mãi trong phần thân bài đều là thông tin **của năm 2025**. Thị trường công cụ AI đã đổi rất nhiều từ đó: ở những chỗ đã kiểm chứng được, bài có khối **Lưu ý** nêu tình trạng tính đến tháng 11/2026. Giá và hạn mức đổi liên tục, nên trước khi trả tiền các bạn luôn mở trang giá chính thức của công cụ để xem lại.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Khoá học này dành cho ai](#khoá-học-này-dành-cho-ai)
- [Lộ trình khoá học](#lộ-trình-khoá-học)
- [Bức tranh công cụ AI cho lập trình](#bức-tranh-công-cụ-ai-cho-lập-trình)
- [Warp: terminal có AI](#warp-terminal-có-ai)
- [Cursor và Windsurf: AI editor](#cursor-và-windsurf-ai-editor)
- [Claude Code: agent chính hãng của Anthropic](#claude-code-agent-chính-hãng-của-anthropic)
- [Gemini CLI và Codex](#gemini-cli-và-codex)
- [Perplexity và Genspark: nghiên cứu và trình bày](#perplexity-và-genspark-nghiên-cứu-và-trình-bày)
- [Vì sao cùng một model mà mỗi công cụ chạy khác nhau](#vì-sao-cùng-một-model-mà-mỗi-công-cụ-chạy-khác-nhau)
- [Các đường gọi model qua API](#các-đường-gọi-model-qua-api)
- [Chọn công cụ theo túi tiền](#chọn-công-cụ-theo-túi-tiền)
- [AI làm tốt gì và làm dở gì](#ai-làm-tốt-gì-và-làm-dở-gì)
- [Thị trường việc làm và cách chuẩn bị](#thị-trường-việc-làm-và-cách-chuẩn-bị)
- [Việc cần làm trước bài sau](#việc-cần-làm-trước-bài-sau)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Biết khoá học hướng tới ai, mục tiêu đầu ra là gì và các module đi theo trình tự nào.
- Nắm được các nhóm công cụ AI cho lập trình: terminal có AI, AI editor, coding agent dạng CLI, công cụ nghiên cứu và trình bày.
- Hiểu cách tính tiền và quota của Cursor, Windsurf, Claude Code, Gemini CLI năm 2025 và những gì đã đổi tới tháng 11/2026, để chọn công cụ hợp túi tiền.
- Giải thích được vì sao cùng một model (ví dụ Claude Sonnet 4) nhưng chạy trong Cursor, trong một chatbot extension và trong Claude Code lại cho kết quả khác nhau.
- Đăng nhập được Claude Code bằng tài khoản subscription và tự kiểm tra mình đang chạy bằng subscription hay API key.
- Có kỳ vọng đúng về năng lực của AI: giỏi làm lại theo mẫu có sẵn, yếu ở việc cần chính xác tuyệt đối và suy luận logic thật sự.

## Chuẩn bị

- Biết lập trình ở mức cơ bản trở lên. Khoá học không yêu cầu stack cụ thể.
- Một máy tính cài được **LM Studio** và còn trống khoảng 1.5 GB RAM để chạy một model nhỏ (xem [Việc cần làm trước bài sau](#việc-cần-làm-trước-bài-sau)).
- Không bắt buộc, nhưng nên có: **VS Code**, một tài khoản Google (năm 2025 dùng để thử Gemini CLI miễn phí; đường này đã đóng, xem khối lưu ý ở mục [Gemini CLI và Codex](#gemini-cli-và-codex)), và nếu được thì một gói subscription của một công cụ AI coding. Phần [Chọn công cụ theo túi tiền](#chọn-công-cụ-theo-túi-tiền) giúp các bạn quyết định.

---

## Khoá học này dành cho ai

Ban đầu đây là khoá học về **Cursor dành cho developer**. Về sau nội dung được mở rộng: ngoài Cursor còn có Windsurf, Claude Code, ChatGPT, Perplexity, Manus và Genspark. Mục tiêu chính không đổi: các bạn dùng AI để hỗ trợ việc lập trình và phát triển phần mềm của mình.

Có ba điểm các bạn cần nắm rõ ngay từ đầu.

**Kỹ thuật trong khoá không phụ thuộc vào công cụ.** Khoá học được thiết kế để phần kỹ thuật không lệ thuộc vào năng lực hay tính năng riêng của công cụ các bạn đang dùng. Học bằng Cursor rồi chuyển sang công cụ khác vẫn áp dụng được. Riêng Claude Code có một số phần hơi riêng biệt, sẽ được nói thêm khi tới.

**Đây không phải khoá "vibe coding" cho người non-tech.** Về bản chất thì cách làm cũng là vibe coding, nhưng mình không muốn các bạn hiểu sai rằng chỉ cần chat với agent vài câu là có sản phẩm hoàn chỉnh từ đầu tới cuối. Khoá học dành cho người đã biết code, ít hoặc nhiều, để tăng tốc trong việc tìm hiểu kỹ thuật mới, giải pháp mới và làm các task coding hằng ngày. Với developer, đôi khi chỉ cần vài từ khoá hay một hướng đi là đủ để prompt tiếp với AI. Với người non-tech, khoảng cách đó rất lớn. Nhìn từ góc độ engineer, muốn sản phẩm chỉn chu về chất lượng, mình chưa biết diễn đạt các vấn đề kỹ thuật thế nào cho nhóm này.

**Mục tiêu đầu ra: hoàn thành một project nhỏ, khoảng 70% do AI làm.** Sau khoá học, các bạn nên dùng AI để hoàn tất một project, dù nhỏ, với khoảng 70% công việc do AI đảm nhận. Chỗ nào AI làm không được thì các bạn xắn tay tự làm, phần còn lại vẫn dùng AI để generate code. Gợi ý đề tài: chatbot, ứng dụng gen ảnh, phân tích văn bản. Nếu học theo nhóm, bạn làm frontend nên bắt cặp với bạn làm backend để làm project chung. Khoá học khá ngắn, nhưng project có thể kéo dài một tới hai tháng.

Người học khoá này thường đang dùng AI ở những mức rất khác nhau. Dưới đây là vài trường hợp điển hình để các bạn đối chiếu xem mình đang ở đâu:

- Một chủ doanh nghiệp thương mại điện tử tự dựng các công cụ nội bộ nhỏ cho nhân viên (tra cứu đơn hàng, kiểm tra dữ liệu) và nối các quy trình bằng n8n kèm chatbot hỗ trợ khách hàng.
- Một trưởng nhóm backend mới chỉ dùng ChatGPT và một công cụ review code tự động, vì không đủ thời gian đọc hết pull request của cả nhóm.
- Một lập trình viên mobile dùng AI để gen code từng đoạn trong khung chat, chưa viết rule và chưa học prompting bài bản.
- Một lập trình viên ở công ty chỉ cho phép dùng Amazon Q, đã viết rule để review code, sinh unit test và gen các đoạn code đơn giản.
- Một sinh viên năm cuối mạnh về phân tích thiết kế, muốn dùng AI để bù phần viết code còn chậm.

---

## Lộ trình khoá học

AI thay đổi rất nhanh, nên nội dung từng module được điều chỉnh theo. Bảng dưới là lộ trình tổng quát của khoá.

| Module | Nội dung | Ghi chú |
|---|---|---|
| 1 | LLM và các kỹ thuật prompting. Cài **LM Studio** để self-host một model nhỏ và luyện prompt trên đó mà không tốn tiền. | |
| 2 | Các coding agent và AI-powered IDE: Windsurf, Cursor, và các extension của VS Code như Cline, Roo. Demo agent bằng cách generate nhanh một ứng dụng chat nối với model chạy trong LM Studio. | Claude Code được giới thiệu ở module 2 và 3. |
| 3 | Công cụ bổ sung: Manus, Genspark, Perplexity, dùng cho các bước đệm như research giải pháp và visualize kết quả thành slide để trình bày. Các công cụ và phương thức lập plan cho dự án. | |
| 4 | Tối ưu context: các trick và kỹ thuật **context engineering**, áp dụng **memory bank** để model hoạt động ổn định và chính xác hơn. | Tên gọi "context engineering" xuất hiện sau; trước đó nhóm kỹ thuật này chưa có tên riêng. |
| 5 | Kiến trúc **hexagonal**. | Hơi nằm ngoài chủ đề AI, nhưng cần học trước để hiểu module 6. |
| 6 | **Rule** của Cursor: hướng dẫn agent implement code theo một kiến trúc cho trước. | |
| 7 và 8 | Ứng dụng Claude Code. | |
| Bonus | Claude Code (coding agent chạy trong terminal), Gemini CLI, Codex. Khoảng một bài. | Phần này còn mới. |

Một số phần linh hoạt:

- Nếu các bạn thấy phần hexagonal không cần thiết, có thể học gộp phần rule và memory bank vào đó, để dành thời gian của module 6 cho việc khác, ví dụ các **MCP**: MCP cho database, Figma to code, và MCP hỗ trợ context như Context7.
- **Task Master** (công cụ lập task, có giao diện trên terminal khá đẹp) là tuỳ chọn. Các bạn lập task theo cách thông thường cũng được.
- n8n và mảng automation chỉ là phần mở rộng. Trọng tâm vẫn là dùng AI để gen code cho developer.

```mermaid
flowchart LR
    M1["Module 1<br/>LLM và prompting<br/>LM Studio"] --> M2["Module 2<br/>Coding agent<br/>AI IDE"]
    M2 --> M3["Module 3<br/>Research, slide<br/>lập plan"]
    M3 --> M4["Module 4<br/>Context engineering<br/>memory bank"]
    M4 --> M5["Module 5<br/>Kiến trúc hexagonal"]
    M5 --> M6["Module 6<br/>Rule"]
    M6 --> M7["Module 7 và 8<br/>Ứng dụng Claude Code"]
    M7 --> B["Bonus<br/>Claude Code, Gemini CLI, Codex"]
```

---

## Bức tranh công cụ AI cho lập trình

Mình có hơn 15 năm kinh nghiệm làm từ website tới hệ thống, và dùng AI gần 2 năm, từ lúc AI mới là chatbot cho tới agent. Các công cụ dưới đây là những thứ mình dùng hằng ngày trong năm 2025.

| Nhóm | Công cụ | Vai trò |
|---|---|---|
| Terminal có AI | Warp | Terminal thông minh, hỏi lệnh bằng ngôn ngữ tự nhiên, auto complete |
| AI editor | Cursor, Windsurf, Trae, VS Code + GitHub Copilot | Editor có agent và auto complete |
| Extension agent cho VS Code | Cline, Roo | Agent chạy trong VS Code, dùng API key riêng |
| Coding agent chính hãng dạng CLI | Claude Code, Gemini CLI, Codex | Agent do chính hãng làm model phát hành |
| Nghiên cứu và trình bày | Perplexity, Genspark, Manus | Research giải pháp, dựng slide |
| Cổng gọi model qua API | OpenRouter, Amazon Bedrock, provider trung gian giá rẻ | Lấy API key để dùng nhiều model |

Công cụ AI ra đời rất nhiều, có ngày cả trăm sản phẩm mới, nên không thể và không cần học hết. Các công cụ có chung một số yếu tố cốt lõi. Các bạn chỉ cần nắm chức năng cơ bản rồi ráp vào công việc hằng ngày, sau đó dùng công cụ nào cũng được. Khoá học chỉ nói về các agent liên quan tới việc gen code.

### Thuật ngữ dùng trong bài

Bài này dùng nhiều thuật ngữ mà các bài sau mới đi sâu. Bảng dưới đủ để các bạn theo được phần còn lại của bài.

| Thuật ngữ | Nghĩa ngắn gọn |
|---|---|
| Model (LLM) | "Bộ não" sinh ra câu trả lời, ví dụ Claude Sonnet 4, Gemini 2.5 Pro, GPT-5. Model không tự đọc file hay chạy lệnh được. |
| Token | Đơn vị văn bản mà model đọc và viết, cũng là đơn vị tính tiền. Một token ngắn hơn một từ; code và tiếng Việt thường tốn nhiều token hơn văn bản tiếng Anh cùng độ dài. |
| Context window | Lượng token tối đa model nhìn thấy trong một lần gọi: system prompt, lịch sử chat, nội dung file và kết quả chạy lệnh đều tính vào đây. |
| System prompt | Phần chỉ dẫn mà nhà làm sản phẩm chèn sẵn trước prompt của các bạn để định hướng hành vi của model. |
| Agent | Chương trình bọc quanh model, cho model dùng tool (đọc và sửa file, chạy lệnh, search) và lặp nhiều bước cho tới khi xong việc. Cursor, Claude Code, Gemini CLI đều là agent. |
| MCP | Model Context Protocol, chuẩn kết nối để gắn thêm tool và nguồn dữ liệu bên ngoài (database, Figma, tài liệu) vào agent. |
| Subscription | Trả một khoản cố định mỗi tháng, đổi lại một hạn mức sử dụng (quota). |
| API key | Khoá để chương trình gọi thẳng model, tính tiền theo số token thực dùng. |
| Premium request, credit | Đơn vị quota riêng của từng sản phẩm. Mỗi hãng định nghĩa một kiểu, nên không so trực tiếp con số giữa các hãng được. |

---

## Warp: terminal có AI

**Warp** là terminal thay cho terminal gốc của máy, có tích hợp AI.

- Có **agent mode**: các bạn mô tả việc cần làm bằng ngôn ngữ tự nhiên thay vì nhớ câu lệnh. Ví dụ các bạn quên lệnh Docker để start container PostgreSQL trên máy thì cứ prompt thẳng vào terminal.
- **Auto complete** câu lệnh khá tốt: gõ vài ký tự là terminal gợi ý phần còn lại.
- Năm 2025, gói free cho **150 AI request mỗi tháng**. Dùng ở mức bình thường thì không hết.
- Hỗ trợ đầy đủ các model phổ biến.
- Warp có thêm chức năng code ("Warp Code"), tức bắt đầu giống một CLI để code. Mình không dùng phần này, chỉ dùng Warp như một terminal thông minh.

Prompt mẫu trong agent mode:

```text
Start the PostgreSQL container in Docker
```

Với kiểu prompt này, agent đề xuất câu lệnh cụ thể (ví dụ một lệnh `docker start` hoặc `docker run`). Các bạn nên đọc câu lệnh trước khi cho chạy, nhất là với lệnh xoá hoặc ghi đè dữ liệu.

> **Lưu ý:** Tính đến tháng 11/2026, Warp đã bỏ hạn mức 150 AI request miễn phí. Ngày 30/10/2025 Warp gộp các gói trả tiền cũ (Pro, Turbo, Lightspeed) thành gói **Build** 20 USD mỗi tháng tính theo mức dùng, và cho phép dùng API key riêng (BYOK). Theo trang giá, gói Free không còn kèm lượng AI cố định hằng tháng: các bạn mua thêm lượng dùng khi cần hoặc gắn API key của mình; gói Build 20 USD kèm 20 USD lượng dùng agent tính theo giá API. Nguồn: [warp.dev/pricing](https://www.warp.dev/pricing), [bài thông báo gói Build](https://www.warp.dev/blog/warp-new-pricing-flexibility-byok).

---

## Cursor và Windsurf: AI editor

### Cursor

Cursor là nhân vật chính ban đầu của khoá học, nhưng mô hình tính giá của nó đã đổi.

- Trước đây: mỗi tháng có **500 premium request**, dùng được với các model mạnh.
- Từ giữa năm 2025: chuyển sang **token-based**. Với gói 20 USD, nếu không tối ưu token thì chỉ prompt được khoảng **80 tới 100 lần**, tuỳ giá của model.

Theo mình, từ đó Cursor thành đắt, không còn rẻ nữa. Dù vậy, auto complete bằng phím Tab của Cursor vẫn nhanh và đáng dùng.

Theo thông báo của Cursor, thay đổi này có hiệu lực từ ngày 16/6/2025. Gói Pro chuyển từ 500 request mỗi tháng (model Sonnet khi đó tính 2 request) sang **20 USD lượng dùng model tính theo giá API**; riêng Tab và chế độ Auto không bị giới hạn theo lượng này. Cursor ước tính 20 USD tương đương khoảng 225 request với Sonnet 4, dựa trên mức token trung vị. Con số 80 tới 100 ở trên là ước lượng của mình và thấp hơn, điều này hợp lý với các task agent dài: mỗi request như vậy đọc nhiều file và tốn nhiều token hơn mức trung vị. Nguồn: [Cursor, Clarifying our pricing](https://cursor.com/blog/june-2025-pricing).

> **Lưu ý:** Tính đến tháng 11/2026, Cursor đã đổi bảng giá thêm lần nữa. Theo tài liệu chính thức, các gói cá nhân là Free, Plus (8 USD), Premium (30 USD), Super (100 USD) và Ultra (200 USD); gói Pro 20 USD trở thành gói cũ (legacy) và vẫn chạy cho người đang dùng. Lượng dùng kèm theo gói là một quỹ làm mới **theo tuần** cho các model của Cursor; model của hãng khác tính theo giá API, trừ vào credit nạp trước. Nguồn: [cursor.com/docs/account/pricing](https://cursor.com/docs/account/pricing).

### Windsurf

Năm 2025, Windsurf là lựa chọn giá mềm hơn.

- Giá **15 USD mỗi tháng**, cho **500 credit** (credit, không phải request).
- Dùng model Claude 4 thì một request tính **2 credit**, tức vẫn được khoảng **250 prompt** với model này.
- Có chương trình giảm giá cho sinh viên (còn khoảng 6 USD).
- Theo kinh nghiệm của mình, Windsurf hợp với nhu cầu generate code frontend, đặc biệt là website.

> **Lưu ý:** Tính đến tháng 11/2026, Windsurf không còn mang tên này. Cognition (công ty làm Devin) đã mua lại Windsurf và đổi tên editor thành **Devin Desktop**; trang giá của Windsurf nay chuyển hướng về devin.ai. Các gói hiện có: Free, Pro 20 USD, Max 200 USD, Teams 80 USD mỗi tháng. Hệ credit theo tháng được thay bằng hạn mức tự làm mới **theo ngày và theo tuần**, mức tiêu hao mỗi tin nhắn tuỳ model và độ phức tạp của task. Trang giá không nhắc tới ưu đãi sinh viên, các bạn cần hỏi trực tiếp nếu định dùng. Nguồn: [devin.ai/desktop](https://devin.ai/desktop), [devin.ai/pricing](https://devin.ai/pricing).

### Trae

**Trae** là AI editor của ByteDance, công ty chủ quản TikTok. Trước đây Trae miễn phí suốt nhiều tháng, sau đó mới tính tiền với giá rẻ (các con số hay được nhắc là khoảng 6 USD hoặc 3 USD mỗi tháng). Nhận xét của mình:

- Về năng lực agent, Trae còn cách Cursor và Windsurf khá xa.
- Tuy vậy Trae đã đủ tính năng, có MCP nên gắn được tool. Với các tác vụ bình thường thì không thua bao nhiêu.
- Hợp với người cần một công cụ giá rẻ.

Hai con số 6 USD và 3 USD đều chưa khớp với giá niêm yết. Theo các bài tổng hợp của bên thứ ba (chưa đối chiếu được với trang chính thức của thời điểm đó), gói Pro của Trae năm 2025 là 10 USD mỗi tháng, riêng tháng đầu 3 USD; nhiều khả năng con số 3 USD là giá tháng đầu.

> **Lưu ý:** Tính đến tháng 11/2026, Trae không còn thuộc nhóm "rất rẻ". Trang giá chính thức liệt kê Free (lượng dùng giới hạn), Pro 20 USD, Pro+ 60 USD và Ultra 200 USD mỗi tháng, mỗi gói kèm một lượng dùng quy ra USD tương ứng. Nguồn: [trae.ai/pricing](https://www.trae.ai/pricing).

### GitHub Copilot

Năm 2025, sinh viên đăng ký gói ưu đãi giáo dục của GitHub được dùng Copilot trong VS Code với khoảng **300 premium request mỗi tháng** và chọn được nhiều model. Với nhu cầu cơ bản thì Copilot không tệ.

> **Lưu ý:** Từ ngày 13/3/2026 sinh viên được chuyển sang gói riêng tên **Copilot Student** với danh sách model đã thu hẹp. Copilot cũng đã bỏ đơn vị premium request và chuyển sang **AI credit**. Theo tài liệu chính thức tính đến tháng 11/2026, Copilot Student vẫn miễn phí cho sinh viên đã xác minh, có một lượng AI credit hằng tháng (tài liệu không nêu con số) và chỉ dùng chế độ tự chọn model (Auto). Các gói trả tiền: Pro 10 USD, Pro+ 39 USD, Max 100 USD mỗi tháng. Nguồn: [GitHub Docs, Plans for GitHub Copilot](https://docs.github.com/en/copilot/get-started/plans), [GitHub Changelog 13/3/2026](https://github.blog/changelog/2026-03-13-updates-to-github-copilot-for-students).

---

## Claude Code: agent chính hãng của Anthropic

Claude Code là coding agent chạy trong terminal, do Anthropic phát hành. Đây là công cụ mình dùng nhiều nhất và đánh giá cao nhất.

### Cách trả tiền và quota

Trước đây muốn dùng Claude Code phải có **API key** của Anthropic, tính tiền theo token: dùng bao nhiêu trả bấy nhiêu. Từ năm 2025, các bạn chỉ cần mua **subscription** của Claude (cùng tài khoản với ứng dụng chat Claude) là dùng được.

| Gói | Giá mỗi tháng | Nhận xét |
|---|---|---|
| Gói cơ bản (tên chính thức là Pro) | 20 USD | Đủ cho người dùng dưới khoảng 15 prompt mỗi ngày |
| Gói Max | 100 USD | Dành cho người dùng nhiều. Mình dùng gói này |

Quota có **hai lớp** (con số là ước chừng theo trải nghiệm của mình):

- **Lớp 5 tiếng:** gói 20 USD cho khoảng **15 tới 25 prompt** mỗi chu kỳ 5 tiếng. Ví dụ các bạn bắt đầu dùng lúc 8 giờ tối và hết quota, thì khoảng 1 giờ sáng quota được reset.
- **Lớp theo tuần:** được thêm vào sau (Anthropic áp dụng từ ngày 28/8/2025 cho gói Pro và Max), giới hạn tổng lượng dùng trong một tuần.

Hai điều cần hiểu thêm về quota này. Thứ nhất, Anthropic không công bố quota dưới dạng số prompt cố định: lượng dùng được tính theo token, nên một prompt bắt agent đọc cả chục file tốn hơn nhiều so với một câu hỏi ngắn, và con số 15 tới 25 chỉ nên coi là cảm nhận của mình với kiểu task mình hay làm. Thứ hai, quota là **dùng chung** cho cả ứng dụng chat Claude lẫn Claude Code (kể cả khi chạy trong VS Code hay Cursor): chat nhiều trên web thì phần còn lại cho Claude Code ít đi.

```mermaid
flowchart TD
    A["Gửi prompt trong Claude Code"] --> B{"Còn quota của<br/>chu kỳ 5 tiếng?"}
    B -- "Không" --> W1["Chờ chu kỳ 5 tiếng reset"]
    B -- "Còn" --> C{"Còn quota tuần?"}
    C -- "Không" --> W2["Chờ sang tuần mới<br/>hoặc nâng gói"]
    C -- "Còn" --> D["Agent chạy task"]
```

Theo kinh nghiệm của mình, khi làm task thật thì mỗi ngày cũng chỉ cỡ dưới 15 prompt, vì không ai ngồi prompt liên tục, nên gói 20 USD dùng ổn.

> **Lưu ý:** Tính đến tháng 11/2026, cơ chế hai lớp (chu kỳ 5 tiếng và theo tuần) vẫn giữ cho gói Pro và Max. Bảng gói cá nhân hiện có: Free (không kèm Claude Code), **Pro** 20 USD mỗi tháng (17 USD nếu trả theo năm), **Max** 100 USD và **Ultra** 200 USD. Khi chạm hạn mức, các bạn có thể bật *usage credits* để dùng tiếp và trả thêm theo giá API; nếu không muốn phát sinh tiền thì đừng bật mục này. Nguồn: [claude.com/pricing](https://claude.com/pricing), [Using Claude Code with your Pro or Max plan](https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan).

### Dùng Claude Code trong VS Code

Claude Code không có editor riêng, nhưng có extension **Claude Code for VS Code**. Cài extension này vào VS Code là các bạn dùng Claude Code ngay cạnh editor, trải nghiệm gần giống Cursor:

- Claude Code biết các bạn đang mở file nào.
- Các bạn bôi chọn một đoạn code trong file thì Claude Code nhận được vùng chọn đó (hiển thị số dòng đang chọn) để dùng làm context cho prompt.
- Có thể nhắc tới một file cụ thể trong prompt. Theo tài liệu chính thức, các bạn gõ `@` kèm tên file hoặc thư mục (ví dụ `@auth` khớp với `auth.js`, `@src/components/` trỏ tới cả thư mục).
- Điểm bất tiện so với Cursor: không có thao tác kéo thả đoạn code vào khung chat.

> **Lưu ý:** Tính đến tháng 11/2026, extension có tên **Claude Code** (mã `anthropic.claude-code`), yêu cầu VS Code 1.94.0 trở lên. Hai thao tác thay cho việc kéo thả đoạn code: bôi chọn code rồi nhấn `Option+K` (Mac) hoặc `Alt+K` (Windows, Linux) để chèn tham chiếu kèm số dòng dạng `@app.ts#5-10` vào prompt; hoặc giữ `Shift` khi kéo file vào ô prompt để đính kèm cả file. Nguồn: [Use Claude Code in VS Code](https://code.claude.com/docs/en/vs-code).

Extension này cũng cài được trong Cursor. Nhưng nếu đã dùng Claude Code thì các bạn không cần trả thêm tiền cho agent của Cursor; dùng VS Code là đủ. Nếu đang có sẵn subscription Cursor thì dùng song song cũng không sao, chủ yếu để tận dụng auto complete.

### Đánh giá chất lượng

Mình chấm theo cảm nhận cá nhân: nếu Claude Code là **10 điểm** thì Cursor còn khoảng **7 điểm**, có khi khoảng cách còn lớn hơn. Cùng là Claude Sonnet 4, nhưng chạy trong Claude Code thì bám context tốt hơn, hiểu và làm task chính xác hơn nhiều so với chạy trong Cursor. Lý do nằm ở phần [Vì sao cùng một model mà mỗi công cụ chạy khác nhau](#vì-sao-cùng-một-model-mà-mỗi-công-cụ-chạy-khác-nhau).

### Demo: đăng nhập Claude Code bằng subscription

Các bạn làm theo các bước sau.

1. Cài extension **Claude Code for VS Code** trong VS Code. Năm 2025, extension thôi là chưa đủ: các bạn cần cài cả Claude Code (bản CLI) trên máy. Lệnh cài theo tài liệu chính thức như sau (chọn đúng dòng cho hệ điều hành của mình):

   ```bash
   # macOS, Linux, WSL
   curl -fsSL https://claude.ai/install.sh | bash

   # Windows PowerShell
   irm https://claude.ai/install.ps1 | iex

   # Hoặc qua npm (cần Node.js 22 trở lên, không dùng sudo)
   npm install -g @anthropic-ai/claude-code@latest
   ```

   Cài xong, các bạn mở một cửa sổ terminal mới và chạy `claude --version`. Thấy in ra số phiên bản là được.
2. Mở Claude Code bằng cách chạy lệnh `claude` trong thư mục project. Lần chạy đầu sẽ có bước setup, các bạn chọn giao diện rồi nhấn Enter để đi tiếp.
3. Tới bước đăng nhập, Claude Code đưa ra hai lựa chọn. Chọn **lựa chọn phía trên** (đăng nhập bằng tài khoản Claude có subscription), không chọn lựa chọn phía dưới (dùng API key).
4. Trình duyệt mở trang của Claude. Các bạn đăng nhập tài khoản, bấm **Authorize**, trang báo thành công và quay về terminal.
5. Kiểm tra bằng lệnh:

```text
/cost
```

Kết quả đúng là một dòng thông báo rằng các bạn đang dùng subscription và không cần lo về chi phí vì đã bao gồm trong gói. Nếu thay vào đó các bạn thấy số tiền (ví dụ bắt đầu từ 0) kèm thông tin API key, tức là các bạn đang ở **chế độ API key** và sẽ bị tính tiền theo token.

> **Lưu ý:** Tính đến tháng 11/2026, ba điểm trong các bước trên đã đổi.
>
> - **Không còn bắt buộc cài CLI riêng để dùng trong VS Code.** Extension tự kèm một bản CLI cho khung chat; lần đầu mở khung chat sẽ có màn hình **Sign in**, các bạn bấm vào và xác nhận trên trình duyệt. Chỉ khi muốn gõ lệnh `claude` trong terminal thì mới cần cài bản CLI độc lập bằng lệnh ở bước 1.
> - **`/cost` là tên gọi khác của `/usage`.** Lệnh này mở màn hình gồm chi phí của session, các thanh hạn mức của gói và thống kê hoạt động. Con số USD trong khối Session chỉ là ước tính theo giá API và không phải tiền các bạn bị trừ khi dùng subscription.
> - **Muốn biết đang đăng nhập kiểu nào thì dùng `/status`.** Lệnh này hiện phiên bản, model, tài khoản và phương thức đăng nhập đang có hiệu lực. Nếu lỡ đăng nhập bằng tài khoản Console (trả theo token), chạy `/login` để chuyển sang subscription.
>
> Nguồn: [VS Code](https://code.claude.com/docs/en/vs-code), [Commands](https://code.claude.com/docs/en/commands), [Manage costs](https://code.claude.com/docs/en/costs), [Authentication](https://code.claude.com/docs/en/authentication).

Lưu ý:

- Claude Code **không có bản dùng thử miễn phí**. Các bạn phải có subscription hoặc API key. Tài liệu chính thức cũng ghi rõ gói Free của claude.ai không kèm Claude Code.
- Nếu máy các bạn có sẵn biến môi trường `ANTHROPIC_API_KEY` (thường do từng làm việc với API) và các bạn đồng ý khi Claude Code hỏi có dùng key đó không, Claude Code sẽ dùng API key thay cho subscription và tính tiền theo token. Muốn quay về subscription, chạy `unset ANTHROPIC_API_KEY` rồi kiểm tra lại bằng `/status`.
- Nếu chưa mua gói, các bạn vào trang Claude và nâng cấp tài khoản trước. Đăng nhập một lần là được ghi nhớ, không phải làm lại.
- Khi gõ lệnh, nên tắt bộ gõ tiếng Việt để tránh gõ sai ký tự.

---

## Gemini CLI và Codex

### Gemini CLI

Gemini CLI là coding agent dạng CLI của Google, ra mắt giữa năm 2025 và khi đó chạy model **Gemini 2.5 Pro**. Tình trạng năm 2025:

- Gần như miễn phí: cho khoảng **1000 request mỗi ngày**. Theo thông báo ra mắt của Google ngày 25/6/2025, hạn mức là 60 request mỗi phút và 1000 request mỗi ngày khi đăng nhập bằng tài khoản Google cá nhân.
- Không cần thẻ tín dụng. Chỉ cần authenticate bằng một tài khoản Gmail bất kỳ.
- Mình chấm Gemini 2.5 Pro khoảng **9 trên 10**, so với Claude Code là 10. Theo cảm nhận của mình, Anthropic train model thiên về code từ trước tới nay, còn Gemini 2.5 Pro là model làm nhiều việc nên không chuyên sâu về code bằng. Tuy vậy, Claude cũng là model đa dụng chứ không phải model chỉ dành cho code, và thứ hạng giữa các model đổi theo từng đợt phát hành, nên các bạn nên tự thử trên chính codebase của mình thay vì dựa vào một thang điểm.
- Điểm mạnh riêng: **context window lên tới 1 triệu token**.

Cách tận dụng context window lớn: dùng Gemini cho các task cần nhiều context, ví dụ phân tích một source code cũ được tổ chức tệ, có những file rất to. Các bạn cho Gemini đọc và phân tích, rồi nhờ nó lập ra các file mô tả cấu trúc dự án. Các file này giúp model về sau biết dự án tổ chức thế nào mà không phải đọc đi đọc lại code để tìm context. Kỹ thuật cụ thể sẽ được nói ở các bài sau.

Cách này cũng làm được với Cursor. Ví dụ khi nhận một dự án đã chạy khoảng hai năm, các bạn cho AI quét các module trong codebase, để nó tự viết ra bộ rule mô tả cách dự án tổ chức, rồi từ đó về sau mỗi lần code đều yêu cầu AI dựa trên bộ rule này. Prompt mẫu cho bước quét:

```text
Đọc toàn bộ thư mục src/ và viết file docs/architecture.md mô tả:
1. Các module chính và trách nhiệm của từng module.
2. Luồng xử lý một request từ route tới database.
3. Convention đặt tên, cấu trúc thư mục, cách xử lý lỗi đang dùng.
Chỉ mô tả những gì có thật trong code, chỗ nào không chắc thì ghi rõ là không chắc.
```

> **Lưu ý:** Tính đến tháng 11/2026, đường dùng Gemini CLI miễn phí đã đóng. Theo thông báo của Google, từ ngày 18/6/2026 Gemini CLI ngừng phục vụ người dùng miễn phí và người dùng gói Google AI Pro, Ultra; công cụ thay thế là **Antigravity CLI** (ra mắt 19/5/2026). Gemini CLI chỉ còn dùng được qua API key trả tiền hoặc giấy phép doanh nghiệp (Gemini Code Assist Standard, Enterprise). Thông báo không nêu hạn mức miễn phí của Antigravity CLI, nên các bạn xem trang chính thức trước khi tính tới nó như một công cụ miễn phí. Ngoài ra, context window 1 triệu token không còn là lợi thế riêng của Gemini: theo bảng giá của Anthropic, các model Claude từ thế hệ 4.6 trở đi cũng có context window 1 triệu token ở mức giá chuẩn. Nguồn: [Google Developers Blog](https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/), [Gemini CLI quota and pricing](https://geminicli.com/docs/resources/quota-and-pricing/), [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing).

### Codex

Codex là coding agent của OpenAI, cách dùng tương tự Claude Code và Gemini CLI. Năm 2025 mình không giữ subscription bên OpenAI nên dùng Codex bằng cách trả tiền qua API key.

Nhận xét của mình về GPT-5 bản reasoning, model mạnh nhất của OpenAI vào giữa năm 2025:

- Về code nói chung, chạy không bằng Claude.
- Khi cho model tự do generate giao diện ("thả rông", không ràng buộc thiết kế), GPT-5 cho giao diện có phần hiện đại hơn.
- Phần chỉn chu, chặt chẽ như hiệu ứng animation, hover effect thì yếu hơn.

> **Lưu ý:** Tính đến tháng 11/2026, Codex không bắt buộc phải dùng API key. Theo trang giá của OpenAI, Codex (bản web, CLI, extension cho IDE) đi kèm các gói ChatGPT từ Free, Go (8 USD), Plus (20 USD) tới Pro (từ 100 USD) và Business; API key chủ yếu dành cho tự động hoá như CI. Gói Plus tính hạn mức theo chu kỳ 5 tiếng giống Claude. Các model trong Codex đã sang thế hệ GPT-6, nên so sánh giữa GPT-5 và Claude ở trên chỉ còn giá trị tham khảo lịch sử. Nguồn: [Codex pricing](https://developers.openai.com/codex/pricing).

---

## Perplexity và Genspark: nghiên cứu và trình bày

### Perplexity

Mình dùng **Perplexity** để nghiên cứu và rất thích công cụ này. Ví dụ: yêu cầu so sánh MongoDB với PostgreSQL về các khía cạnh performance, latency và data consistency. Perplexity đi search thêm các nguồn, có thể là nguồn do các bạn chỉ định hoặc các tài liệu học thuật, rồi tổng hợp thành bản so sánh.

Prompt mẫu:

```text
So sánh MongoDB và PostgreSQL về performance, latency và data consistency.
Ưu tiên nguồn là tài liệu học thuật.
```

Về tài khoản, trong năm 2025:

- Tài khoản free dùng được **3 lượt Pro mỗi ngày**.
- Perplexity có chương trình tặng **12 tháng Pro miễn phí** cho người có tài khoản PayPal. Đây là chương trình chính hãng, và Perplexity thỉnh thoảng có những đợt ưu đãi tương tự.

> **Lưu ý:** Chương trình qua PayPal (PayPal công bố ngày 3/9/2025, áp dụng cho người dùng PayPal và Venmo tại Mỹ chưa từng có gói Pro) đã hết hạn nhận từ ngày 31/12/2025, và gói tặng sẽ tự gia hạn có tính phí sau 12 tháng nếu không huỷ. Tính đến tháng 11/2026, hạn mức gói miễn phí vẫn là 3 lượt Pro Search mỗi ngày theo bảng so sánh trong trung tâm trợ giúp của Perplexity. Nguồn: [PayPal Newsroom](https://newsroom.paypal-corp.com/2025-09-03-Skip-the-Waitlist-PayPal-and-Venmo-Users-Offered-Early-Access-to-Perplexitys-New-Comet-Browser-with-Free-Perplexity-Pro-Subscription), [Perplexity Help Center](https://perplexity.ai/help-center/en/articles/11187416-which-perplexity-subscription-plan-is-right-for-you).

### Genspark

**Genspark** được dùng để biến kết quả nghiên cứu thành dạng trực quan. Trong ví dụ trên, các bạn đưa bản so sánh từ Perplexity vào Genspark và yêu cầu dựng thành slide. Genspark vẽ lại bảng và thêm một số chart so sánh, nhìn dễ theo dõi hơn nhiều so với một tài liệu chỉ có text, và dùng được để trình bày trong công ty.

```mermaid
flowchart LR
    Q["Câu hỏi nghiên cứu<br/>ví dụ: MongoDB so với PostgreSQL"] --> P["Perplexity<br/>search và tổng hợp nguồn"]
    P --> R["Bản so sánh dạng text"]
    R --> G["Genspark<br/>dựng slide, bảng, chart"]
    G --> S["Slide để trình bày"]
```

Manus cũng thuộc nhóm công cụ này và sẽ được hướng dẫn ở module 3.

---

## Vì sao cùng một model mà mỗi công cụ chạy khác nhau

Trong Cursor cũng chọn được Claude hay GPT, vậy dùng Claude trong Cursor có khác gì dùng Claude trực tiếp không? Câu trả lời là **có khác, và nhiều khi khác rất xa**.

"Claude" là tên của model, tên đầy đủ ví dụ là Claude Sonnet 4, trong đó 4 là version. Perplexity, Cursor, Windsurf, một extension chatbot trên trình duyệt như Sider đều có thể cho chọn Claude Sonnet 4. Nhưng model chỉ là một thành phần. Có bốn yếu tố tạo ra khác biệt.

**1. System prompt.** Mỗi sản phẩm có bộ system prompt riêng để điều chỉnh hành vi của model. Một chatbot extension có system prompt cho các tác vụ chung chung, nên các bạn hỏi đáp thì ổn, nhưng gen code trên đó sẽ yếu hơn.

**2. Context.** Chatbot extension không có context của source code. Các bạn không thể quăng cả source code lên đó. AI editor và coding agent thì đọc được project.

**3. Bài toán lợi nhuận của nền tảng.** Các nền tảng bán subscription phải có lời. Vì vậy họ có xu hướng thiết kế sao cho output token tương đối ngắn gọn, thậm chí bóp cả phần thinking. Cơ chế đại khái như sau: có một bước điều phối xử lý prompt trước; nếu nó thấy request không cần thinking (ví dụ các bạn chọn một model thinking nhưng chỉ hỏi 1 + 1 bằng mấy) thì trả lời luôn mà không qua bước thinking, để đỡ chi phí. Cursor dù đã tính theo token vẫn siết sức mạnh của model khá nhiều, và bản thân lượng system prompt của Cursor cũng lớn, ảnh hưởng tới năng lực vận hành của model.

Các bạn nên đọc yếu tố thứ ba này như một **suy đoán từ trải nghiệm** của mình, không phải cơ chế đã được các hãng công bố. Phần chắc chắn đúng là động cơ kinh tế: gói giá cố định khiến nền tảng có lý do tiết kiệm token, và mỗi sản phẩm tự quyết định đưa bao nhiêu context vào model cũng như cho model suy nghĩ nhiều hay ít. Phần chưa có bằng chứng là việc một sản phẩm cụ thể cố tình làm model yếu đi; tài liệu giá của Cursor chẳng hạn khẳng định request không bao giờ bị hạ chất lượng hay tốc độ. Cách kiểm chứng thực tế nhất là tự so sánh: giao cùng một task trên cùng một codebase cho hai công cụ rồi đối chiếu kết quả (xem [Bài tập thực hành](#bài-tập-thực-hành)).

**4. Thiết kế agent, tức mức độ "agentic".** Cursor, Windsurf, Claude Code đều là coding agent, nhưng cách thiết kế agent quyết định nó làm việc kỹ tới đâu. Lấy ví dụ một prompt đơn giản là viết một API mới cho backend:

| Agent kém | Agent có tính agentic cao |
|---|---|
| Generate code xong là báo hoàn thành | Chạy linter để kiểm tra syntax và convention |
| | Chạy lệnh build để kiểm tra code có build được không |
| | Cập nhật tài liệu, README nếu project có |
| Khi refactor chỉ sửa đúng hàm được nhắc tới | Khi refactor một hàm thì cập nhật luôn mọi chỗ đang dùng hàm đó |

```mermaid
flowchart TD
    U["Prompt của các bạn"] --> SP["System prompt của sản phẩm"]
    SP --> RT{"Bước điều phối:<br/>có cần thinking không?"}
    RT -- "Không" --> M1["Model trả lời nhanh,<br/>output ngắn"]
    RT -- "Có" --> M2["Model dùng thinking"]
    M1 --> AG["Vòng lặp agent của sản phẩm:<br/>lint, build, cập nhật doc"]
    M2 --> AG
    AG --> O["Kết quả"]
    CTX["Context: source code, file đang mở"] --> SP
```

**Kết luận:** muốn trải nghiệm 100% sức mạnh của một model thì nên dùng "chính hãng". Có hai cách:

- Gọi thẳng model qua **API key**.
- Dùng CLI do chính hãng làm model phát hành: **Claude Code** (Anthropic), **Gemini CLI** (Google), **Codex** (OpenAI).

Cursor suy cho cùng chỉ là một agent, tức một chương trình bọc quanh model.

---

## Các đường gọi model qua API

Ngoài subscription, các bạn có thể dùng model qua API key. Việc này cần thiết khi dùng các extension như Cline, Roo, hoặc khi build workflow trên n8n. Giá gốc tham khảo năm 2025: Claude Sonnet khoảng **3 USD cho 1 triệu token input** và **15 USD cho 1 triệu token output**.

Để hình dung con số này trong thực tế: input là mọi thứ gửi lên model (system prompt, lịch sử chat, nội dung các file agent đã đọc), output là phần model viết ra. Giả sử một lượt agent gửi lên 20.000 token input và nhận về 2.000 token output, chi phí là 20.000 × 3 / 1.000.000 + 2.000 × 15 / 1.000.000 = 0,06 + 0,03 = **0,09 USD**. Một task agent thường gồm nhiều lượt như vậy (mỗi lần đọc file hay chạy lệnh là một lượt, và lượt sau gửi lại toàn bộ lịch sử), nên một task vừa phải có thể tốn từ vài chục cent tới vài USD. Đây là lý do subscription thường lợi hơn API key với người code hằng ngày.

> **Lưu ý:** Tính đến tháng 11/2026, Claude Sonnet 4 đã ngừng trên API của Anthropic (chỉ còn trên một số nền tảng cloud). Theo bảng giá chính thức, Sonnet 4.5 và 4.6 vẫn giữ mức 3 và 15 USD, còn Sonnet 5 và Sonnet 5.5 là 2 USD input và 10 USD output cho 1 triệu token. Các bạn lưu ý thêm: model từ thế hệ 4.7 trở đi dùng tokenizer mới, cùng một đoạn văn bản sinh ra nhiều hơn khoảng 30% token, nên không so giá giữa các thế hệ chỉ bằng đơn giá. Nguồn: [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing).

| Đường | Đặc điểm | Dùng khi nào |
|---|---|---|
| API key chính hãng | Tính theo token, đủ sức mạnh của model, ổn định | Production |
| Amazon Bedrock | Amazon hợp tác với Anthropic để host model cho khối doanh nghiệp, thông tin của doanh nghiệp không lộ ra ngoài. Cũng là đường đủ sức mạnh | Công ty đã dùng AWS hoặc có credit cloud |
| OpenRouter | Dịch vụ quốc tế, chỉ đứng ra định tuyến model. Nạp tiền một chỗ, dùng được rất nhiều model | Cần thử nhiều model bằng một API key |
| Provider trung gian giá rẻ | Bán credit rẻ hơn nhiều so với giá gốc, có nhiều loại model (text, ảnh, video) | Chỉ dùng cho môi trường dev và test |

Vài điểm cần lưu ý:

- **Amazon Q** là công cụ mà một số công ty cấp cho nhân viên. Theo người đang dùng, bên dưới nó chạy Claude 4.
- **Amazon Bedrock:** việc dữ liệu doanh nghiệp không lộ ra ngoài khớp với cam kết của AWS: nội dung gửi qua Bedrock không được dùng để train model nền và không được chia sẻ cho hãng làm model. Nguồn: [Amazon Bedrock FAQs](https://aws.amazon.com/bedrock/faqs/).
- **OpenRouter** sẽ được nói kỹ ở bài về Roo và Cline trong VS Code. Về chi phí, theo FAQ của OpenRouter, họ tính giá model đúng bằng giá của nhà cung cấp, không cộng thêm, nhưng thu phí 5,5% (tối thiểu 0,80 USD) mỗi lần nạp credit. Nguồn: [OpenRouter FAQ](https://openrouter.ai/docs/faq).
- **Provider trung gian giá rẻ:** ví dụ một dịch vụ do người Việt vận hành. Mình *đoán* (dựa trên một số thông báo lỗi trả về) rằng đây là kiểu doanh nghiệp lớn được các quỹ hỗ trợ lượng credit rất lớn cho dịch vụ LLM, dùng không hết nên mở cổng bán lại. Cách tính: các bạn nạp tiền Việt để đổi credit với tỷ giá thấp hơn nhiều so với tỷ giá USD thật (ví dụ khoảng 8.000 đồng cho một credit tương đương 1 USD), nên chi phí thực tế chỉ bằng một phần giá gốc.

Các bạn **chỉ nên dùng provider trung gian cho dev và test**, vì hai lý do:

1. Request đi qua một đầu trung gian nên có rủi ro về an toàn dữ liệu. Bên trung gian về nguyên tắc đọc được toàn bộ prompt và code các bạn gửi, nên đừng gửi qua đó source code của công ty, dữ liệu khách hàng hay secret.
2. Độ ổn định không cao: thỉnh thoảng treo, đứng, hoặc có thời điểm không chạy.

Cách dùng hợp lý: lúc đang dev (ví dụ đang dựng các node n8n cần API key) thì dùng key giá rẻ cho đỡ tốn tiền, tới khi lên production thì đổi sang key chính hãng cho ổn định.

> **Lưu ý:** Tính đến tháng 11/2026, AWS đã công bố ngừng hỗ trợ các plugin IDE của Amazon Q Developer vào ngày 30/4/2027 và hướng người dùng sang **Kiro**, công cụ kế nhiệm có agentic coding, chat và MCP. Nếu công ty các bạn đang cấp Amazon Q, nên hỏi trước kế hoạch chuyển đổi. Nguồn: [AWS, Amazon Q Developer IDE plugins end of support](https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/q-developer-ide-end-of-support.html).

---

## Chọn công cụ theo túi tiền

Tổng hợp giá và hạn mức của năm 2025:

| Công cụ | Giá | Hạn mức |
|---|---|---|
| Warp | Free | 150 AI request mỗi tháng |
| Gemini CLI | Free | Khoảng 1000 request mỗi ngày, đăng nhập bằng Gmail |
| Perplexity | Free | 3 lượt Pro mỗi ngày |
| GitHub Copilot (gói sinh viên) | Free cho sinh viên | Khoảng 300 premium request mỗi tháng |
| Trae | Rất rẻ (khoảng 3 tới 6 USD mỗi tháng) | Không nêu |
| Windsurf | 15 USD mỗi tháng | 500 credit, Claude 4 tốn 2 credit mỗi request |
| Cursor | 20 USD mỗi tháng | Token-based, khoảng 80 tới 100 prompt nếu không tối ưu |
| Claude Code (gói cơ bản) | 20 USD mỗi tháng | Khoảng 15 tới 25 prompt mỗi 5 tiếng, có thêm giới hạn tuần |
| Claude Code (gói Max) | 100 USD mỗi tháng | Cao hơn nhiều |

> **Lưu ý:** Tính đến tháng 11/2026, gần như mọi dòng trong bảng trên đã đổi, nên bảng chỉ còn giá trị để hiểu cách cân nhắc bên dưới. Tình trạng đã kiểm chứng từ trang chính thức của từng công cụ (nguồn nằm ở khối lưu ý của từng mục phía trên):
>
> | Công cụ | Tình trạng tại 11/2026 |
> |---|---|
> | Warp | Gói Free không còn kèm lượng AI hằng tháng; gói Build 20 USD tính theo mức dùng |
> | Gemini CLI | Hết miễn phí từ 18/6/2026, được thay bằng Antigravity CLI |
> | Perplexity | Gói miễn phí vẫn 3 lượt Pro Search mỗi ngày; khuyến mãi PayPal đã hết |
> | GitHub Copilot | Sinh viên dùng gói Copilot Student miễn phí, tính bằng AI credit, chỉ có chế độ Auto |
> | Trae | Pro 20 USD, Pro+ 60 USD, Ultra 200 USD |
> | Windsurf | Đổi tên thành Devin Desktop; Pro 20 USD, hạn mức theo ngày và theo tuần |
> | Cursor | Plus 8 USD, Premium 30 USD, Super 100 USD, Ultra 200 USD; quỹ dùng theo tuần |
> | Claude Code | Pro 20 USD, Max 100 USD, Ultra 200 USD; vẫn hai lớp hạn mức 5 tiếng và theo tuần |
> | Codex | Đi kèm các gói ChatGPT, kể cả Free; Plus 20 USD |
>
> Hệ quả với lời khuyên bên dưới: nhóm "miễn phí hoặc rất rẻ" (Gemini CLI, Trae, Warp free) gần như không còn như năm 2025, và mức 20 USD mỗi tháng đã thành mặt bằng chung của gói trả tiền thấp nhất ở hầu hết công cụ. Nguyên tắc chọn vẫn dùng được: bắt đầu bằng thứ miễn phí hoặc rẻ nhất còn tồn tại, chỉ trả tiền cho một công cụ tại một thời điểm, và trả theo tháng.

Gợi ý của mình theo hoàn cảnh (theo bảng giá năm 2025):

- **Sinh viên, nhu cầu chưa phức tạp:** dùng Copilot gói sinh viên cho nhu cầu cơ bản. Nếu muốn một AI editor trả tiền thì chọn Windsurf, nhất là khi làm frontend và website nhiều, và tận dụng giá sinh viên. Song song đó tranh thủ các công cụ đang free hoặc rẻ như Gemini CLI và Trae, dùng cho tới khi chúng tăng giá.
- **Đi làm, hoặc có dự án nghiêm túc hơn và hầu bao rộng hơn:** cân nhắc Claude Code. Cần chuyên về code thì Claude Code là lựa chọn mình khuyên.
- **Có 20 USD và đang phân vân giữa Cursor, Windsurf, Claude Code:** mình nghiêng về mua subscription Claude gói cơ bản để dùng Claude Code.
- **Đang dùng API key cho nhiều model:** dùng OpenRouter để chỉ phải nạp tiền một nơi.

---

## AI làm tốt gì và làm dở gì

Tiềm năng của AI trong lập trình tới đâu, và nên coi nó là trợ thủ hay là mối đe doạ? Phần này là quan điểm cá nhân của mình.

### AI là một bước tiến của công cụ

Mình coi AI là một công cụ, nằm trên cùng một dòng tiến hoá với các công cụ lập trình trước đó:

```mermaid
flowchart LR
    A["Text editor trơn"] --> B["Auto complete<br/>hiểu ngôn ngữ và source code"]
    B --> C["AI auto complete"]
    C --> D["Agent:<br/>prompt, AI tự thêm sửa xoá file,<br/>tự build và kiểm tra"]
```

### Việc AI làm tốt: sao chép và trộn cái đã có

Điều cần nhớ nhất: AI rất giỏi **sao chép và trộn những thứ đang có** lại với nhau thành một thứ trông có vẻ mới. Nó không thật sự làm ra cái mới.

- **Làm theo mẫu có sẵn trong codebase.** Ví dụ backend của các bạn đã có ba module viết chuẩn (CRUD, kết nối database, v.v.). Các bạn nhờ AI làm module thứ tư, cũng là CRUD nhưng khác nghiệp vụ, khác bảng. AI làm việc này cực kỳ tốt, kể cả kiểm tra và test.
- **Làm theo những gì model đã được train kỹ.** Model được pre-train trên nhiều repository tốt nên gen code cho các công nghệ phổ biến rất ổn.
- **Làm theo tài liệu, ví dụ, bản tham khảo.** Từ một tài liệu hoặc một ví dụ, AI gen ra được một thứ tương đương phù hợp với nhu cầu của các bạn. Đây là khả năng tốt nhất của AI.

Hệ quả thực hành: với **framework mới hoặc phiên bản mới**, các bạn sẽ vất vả hơn một chút vì model chưa biết. Các bạn phải nạp doc và đưa ví dụ để model biết code của framework đó trông thế nào.

### Việc AI làm dở

**Code giao diện chính xác 100% theo design.** Khi các bạn có một file thiết kế Figma rất chỉn chu và cần code ra đúng như vậy, AI chỉ làm được khoảng **70%**: layout đúng, hình ảnh có vào, nhưng phần còn lại thì lệch. Khoảng 30% còn lại AI thường tự chế ra chứ không làm đúng thiết kế. Nếu yêu cầu là đúng từng chi tiết theo Figma, responsive theo từng breakpoint đã có design, thì theo kinh nghiệm của mình, tính đến giữa năm 2025 AI chưa làm được.

Ngược lại, **gen giao diện "thả rông"** thì AI làm rất tốt. Đó là kiểu dùng trên các trang như Lovable hay v0: các bạn prompt và để giao diện tự ra, không ép nó khớp với một thiết kế cụ thể. Cùng lắm chỉ gợi ý về layout, ví dụ dark mode, có bao nhiêu section, dùng kiểu layout gì. AI gen audio, video được nhiều cũng theo kiểu thả rông như vậy.

| Kiểu yêu cầu giao diện | Kết quả |
|---|---|
| Thả rông, chỉ mô tả ý và layout chung | Rất tốt |
| Khớp chính xác một file Figma, responsive theo từng breakpoint | Khoảng 70%, phần còn lại sai hoặc tự chế |

Con số 70% là ước lượng theo kinh nghiệm của mình, không phải số đo. Cách làm thực tế khi vẫn phải code theo Figma: để AI dựng layout và component trước, sau đó các bạn tự so từng màn hình với design (khoảng cách, font, màu, trạng thái hover, từng breakpoint) và sửa tay hoặc prompt lại từng chỗ lệch cụ thể.

> **Lưu ý:** Tính đến tháng 11/2026, khoảng cách này đã hẹp lại nhưng chưa có cơ sở để nói là đã hết. Figma có **MCP server chính thức**, cấp cho coding agent (Claude Code, Codex, Cursor, VS Code và nhiều client khác) dữ liệu thiết kế có cấu trúc gồm variable, component và layout, thay vì để model đoán từ ảnh chụp màn hình; tính năng Code Connect còn giúp code sinh ra dùng lại đúng component có sẵn của dự án. Tài liệu của Figma không cam kết kết quả khớp tuyệt đối, nên bước tự đối chiếu với design ở trên vẫn cần. Nguồn: [Figma MCP server](https://developers.figma.com/docs/figma-mcp-server/).

**Suy luận logic thật sự.** Theo mình, AI chưa suy nghĩ được. Dù có các tính năng gọi là thinking hay reasoning, đó không phải suy luận kiểu làm toán logic thực sự như con người. Với các task cần suy luận logic nhiều, các bạn nên cẩn thận, đừng quá tin AI: có thể câu trả lời là thứ nó đã được train, đã đọc ở đâu đó rồi lấy ra, chứ không phải tự suy ra.

Năm 2025 mình cũng nghiêng về nhận định rằng AI hiện tại đã chạm tới giới hạn và khó vượt qua được nữa.

Các bạn nên tách ba nhận định trong mục này thành hai loại. Loại thứ nhất là **lời khuyên thực hành**, vẫn đúng bất kể tranh luận lý thuyết: AI làm tốt nhất khi có mẫu, tài liệu và ví dụ để bám vào; kết quả của task nặng về logic phải được kiểm tra lại bằng test hoặc tự đọc. Loại thứ hai là **quan điểm còn tranh cãi**: "AI chỉ sao chép và trộn", "thinking không phải suy luận", "AI đã chạm giới hạn". Giới nghiên cứu chưa thống nhất về các câu này, và góc nhìn ngược lại cũng có cơ sở: model vẫn giải được những bài toán và viết được những đoạn code không xuất hiện nguyên văn trong dữ liệu train, dù vẫn mắc lỗi theo kiểu con người ít mắc. Với người làm nghề, câu hỏi hữu ích hơn "AI có thật sự suy nghĩ không" là "task này mình kiểm chứng kết quả bằng cách nào".

> **Lưu ý:** Riêng nhận định "đã chạm giới hạn" chưa được thực tế ủng hộ nếu xét theo nhịp phát hành: từ năm 2025 tới tháng 11/2026, các hãng tiếp tục ra nhiều thế hệ model mới. Bảng giá của Anthropic liệt kê các dòng Sonnet 4.5 tới 5.5, Opus 4.5 tới 5.5 và dòng Fable; trang giá Codex của OpenAI liệt kê các model GPT-6; tài liệu của Google nhắc tới Gemini 4. Việc các thế hệ mới giỏi hơn bao nhiêu ở từng loại task thì các bạn cần tự đánh giá trên công việc của mình, bài này không kiểm chứng điều đó. Nguồn: [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing), [Codex pricing](https://developers.openai.com/codex/pricing), [Gemini CLI quota and pricing](https://geminicli.com/docs/resources/quota-and-pricing/).

---

## Thị trường việc làm và cách chuẩn bị

Một số quan sát của mình về thị trường năm 2025:

- Thị trường đang rất khó, đặc biệt với sinh viên mới ra trường và từ level junior trở xuống.
- Doanh nghiệp cũng đang khó khăn và muốn tiết kiệm. Mindset của nhiều lãnh đạo là AI làm được hết rồi, nên chỉ cần tuyển một hai developer để điều khiển AI làm việc. Chưa bàn chuyện nhận định đó đúng sai thế nào, phần lớn chủ doanh nghiệp đang nghĩ như vậy và các bạn nên chuẩn bị cho tình huống đó.
- Đã có trường hợp khách hàng của một công ty chủ động cắt 40% effort nhân sự để chuyển sang dùng coding agent.
- Không chỉ developer, các CEO, chủ doanh nghiệp và solo entrepreneur cũng đang dùng AI để code rất nhiều. Mảng automation tối ưu quy trình doanh nghiệp (dùng n8n và các công cụ tương tự) cũng đang được dùng rộng rãi.

Lời khuyên cho sinh viên: lập một team nhỏ, khoảng ba tới bốn người, không phải để làm bài tập trên trường mà để làm các pet project. Chọn đề tài đủ nhỏ để một team ít người làm được. Từ đó các bạn dễ xây dựng portfolio hơn.

---

## Việc cần làm trước bài sau

Bài tiếp theo nói về lý thuyết LLM và cách dùng cơ bản các công cụ đã giới thiệu. Các bạn chuẩn bị trước:

1. **Cài LM Studio.** Các bạn tải bộ cài cho hệ điều hành của mình tại [lmstudio.ai](https://lmstudio.ai). Theo tài liệu chính thức, LM Studio chạy trên Mac dùng chip Apple Silicon với macOS 14 trở lên (Mac chip Intel không được hỗ trợ), Windows x64 có CPU hỗ trợ AVX2 hoặc Windows ARM, và Linux x64 hoặc ARM64 từ Ubuntu 20.04 (bản AppImage). Mức RAM khuyến nghị chung là 16 GB, nhưng máy 8 GB vẫn chạy được model nhỏ như bên dưới. Nguồn: [LM Studio system requirements](https://lmstudio.ai/docs/app/system-requirements).
2. **Tải sẵn một model nhỏ**, vì việc tải model khá lâu. Mình gợi ý **Gemma 3 bản nhỏ nhất (1B)**:
   - File model nặng khoảng 771 MB.
   - Khi chạy tốn nhiều nhất khoảng 1.5 GB RAM.
   - Mục đích chỉ để demo và luyện prompt, nên các bạn chọn model nhỏ cho hợp với lượng RAM của máy.
   - Cách tải: mở LM Studio, vào mục tìm model, gõ `gemma-3-1b` rồi bấm tải. Nếu quen dòng lệnh, các bạn dùng công cụ `lms` đi kèm LM Studio:

     ```bash
     lms get google/gemma-3-1B-it-QAT
     ```

   - Kiểm tra: tải xong, các bạn load model trong tab chat và gửi thử một câu. Model trả lời được là máy đã sẵn sàng cho bài sau. Model 1B rất nhỏ nên trả lời sai hoặc ngô nghê là bình thường; mục đích của nó là để luyện prompt, không phải để code. Nguồn: [Gemma 3 1B trên LM Studio](https://lmstudio.ai/models/google/gemma-3-1b).
3. **Thử trước các công cụ** đã giới thiệu nếu các bạn chưa từng dùng.
4. Nếu đã quen công cụ: **nghĩ một ý tưởng project** để làm trong khoá, ví dụ chatbot, gen ảnh, phân tích văn bản. Dự án lớn thì nên lập nhóm.

---

## Lỗi thường gặp và mẹo

- **Chọn nhầm chế độ API key khi đăng nhập Claude Code.** Nếu chọn lựa chọn phía dưới ở bước login, các bạn sẽ bị tính tiền theo token thay vì dùng subscription. Kiểm tra bằng `/cost`: thấy thông báo đã bao gồm trong subscription là đúng, thấy số tiền kèm API key là sai chế độ. Ở các phiên bản hiện nay, các bạn kiểm tra phương thức đăng nhập bằng `/status` và chuyển lại bằng `/login`.
- **Có sẵn biến môi trường `ANTHROPIC_API_KEY` trên máy.** Nếu các bạn đồng ý dùng key này khi được hỏi, Claude Code tính tiền theo token dù các bạn có subscription. Chạy `unset ANTHROPIC_API_KEY` để quay về subscription.
- **Chỉ cài extension mà chưa cài Claude Code.** Năm 2025, extension Claude Code for VS Code cần Claude Code được cài trên máy thì mới chạy và mới hiện bước đăng nhập. Bản extension hiện nay đã kèm sẵn CLI cho khung chat, nhưng lệnh `claude` trong terminal vẫn cần cài riêng.
- **Bộ gõ tiếng Việt làm sai lệnh.** Khi gõ lệnh trong terminal hay trong Claude Code, tắt bộ gõ tiếng Việt trước.
- **Mua tài khoản share.** Các bạn không nên, đặc biệt với Cursor (tính theo token) và Windsurf (có quota). Các bạn không biết bao nhiêu người đang dùng chung, và nhiều khi chưa tới lượt mình thì người khác đã dùng hết quota.
- **Mua gói theo năm.** Công cụ AI thay đổi quá nhanh, nên mua theo tháng để dễ đổi công cụ. Mình từng mua Cursor một năm và vẫn phải duy trì dù đã chuyển sang công cụ khác.
- **Dùng provider trung gian giá rẻ cho production.** Chỉ dùng cho dev và test vì rủi ro dữ liệu và độ ổn định thấp. Lên production thì dùng key chính hãng.
- **Gen code trên chatbot chung chung.** Chatbot không có context source code và system prompt không tối ưu cho code, nên kết quả kém hơn coding agent dù cùng model.
- **Kỳ vọng AI code giao diện khớp 100% Figma.** Hãy tính trước rằng AI làm được khoảng 70% và phần còn lại các bạn phải tự chỉnh.
- **Tin hoàn toàn vào AI ở các bài toán logic.** Kiểm tra lại kết quả của các task cần suy luận nhiều.
- **Mẹo tiết kiệm:** tận dụng các công cụ đang miễn phí (Gemini CLI, Warp free, Copilot gói sinh viên) trong lúc học, và dùng context window 1 triệu token của Gemini cho các việc cần đọc nhiều code. Danh sách công cụ miễn phí đổi rất nhanh (Gemini CLI và Warp free đã không còn như năm 2025), nên các bạn giữ nguyên tắc và tự kiểm tra lại danh sách ở thời điểm mình học.
- **Chat trên web làm hụt quota của Claude Code.** Hạn mức của gói Claude dùng chung cho ứng dụng chat và Claude Code, nên khi cần dành quota cho việc code thì hạn chế chat dài trên web trong cùng chu kỳ.
- **Mẹo với framework mới:** luôn nạp doc và đưa ví dụ cho model trước khi yêu cầu gen code.

---

## Câu hỏi thường gặp

**Dùng Claude trong Cursor có khác dùng Claude Code không?**
Có, và khác nhiều. Cùng là model Claude Sonnet 4, nhưng mỗi sản phẩm có system prompt riêng, cách cấp context riêng, cách tiết kiệm token và thinking riêng, và thiết kế agent riêng. Theo kinh nghiệm của mình, Claude Sonnet 4 chạy trong Claude Code bám context tốt hơn và làm task chính xác hơn hẳn so với trong Cursor.

**Cursor không phải là mạnh nhất sao?**
Cursor chỉ là một agent, một chương trình bọc quanh model. Nếu mình chấm Claude Code 10 điểm thì Cursor khoảng 7 điểm. Tuy vậy, với các tác vụ bình thường, khoảng cách giữa các editor không quá lớn.

**Có cài được extension Claude Code vào Cursor không?**
Được. Nhưng nếu đã dùng Claude Code thì không cần trả tiền cho Cursor nữa, dùng VS Code là đủ. Nếu vẫn giữ Cursor thì chủ yếu để dùng auto complete.

**Đã có subscription Cursor rồi, mua thêm Claude và dùng cả hai được không?**
Được, không vấn đề gì. Nhiều khi code bằng auto complete (Tab) của Cursor vẫn nhanh.

**Claude Code có cho dùng thử miễn phí không?**
Không. Các bạn phải có subscription của Claude hoặc API key.

**Trong Claude Code, làm sao hỏi về một đoạn code cụ thể mà không phải copy dán?**
Khi dùng extension trong VS Code, các bạn bôi chọn đoạn code trong file là Claude Code tự nhận vùng chọn đó (hiển thị số dòng đang chọn). Sau đó các bạn prompt bình thường. Claude Code không có thao tác kéo thả đoạn code vào khung chat như Cursor; thay vào đó, bản extension hiện nay có phím tắt `Option+K` hoặc `Alt+K` để chèn tham chiếu tới đoạn code đang chọn.

**Làm sao biết Claude Code đang dùng subscription chứ không phải API key?**
Chạy `/cost`. Nếu hiện thông báo rằng chi phí đã bao gồm trong subscription là đúng. Nếu hiện số tiền kèm API key thì các bạn đang ở chế độ API key. Ở các phiên bản hiện nay `/cost` là tên gọi khác của `/usage`, còn phương thức đăng nhập được xem bằng `/status`.

**Claude Code được học ở module nào?**
Được giới thiệu ở module 2 và 3, phần ứng dụng nằm ở khoảng module 7 và 8. Các bạn muốn dùng ngay từ đầu khoá cũng được, vì kỹ thuật trong khoá không phụ thuộc công cụ.

**Sinh viên nên đăng ký công cụ nào?**
Theo bảng giá năm 2025: nhu cầu cơ bản thì Copilot gói sinh viên là đủ. Muốn một AI editor trả tiền thì Windsurf (có giá sinh viên, hợp làm frontend). Tranh thủ thêm Gemini CLI và Trae khi còn free hoặc rẻ. Khi đi làm hoặc có dự án lớn hơn thì cân nhắc Claude Code. Tính đến tháng 11/2026, Gemini CLI đã hết miễn phí, Trae và Windsurf (nay là Devin Desktop) đều có gói Pro 20 USD, nên các bạn xem khối lưu ý ở mục [Chọn công cụ theo túi tiền](#chọn-công-cụ-theo-túi-tiền) trước khi quyết định.

**Công ty chỉ cho dùng Amazon Q thì sao?**
Theo người đang dùng, Amazon Q chạy Claude 4 bên dưới. Nếu công ty có credit cloud thì các bạn có thể thử gọi model qua Amazon Bedrock, đây cũng là đường đủ sức mạnh và giữ thông tin doanh nghiệp không lộ ra ngoài.

**AI là trợ thủ hay mối đe doạ với lập trình viên?**
Mình coi AI là một công cụ, bước tiếp theo sau auto complete. Nó rất giỏi làm lại và trộn những thứ đã có, nhưng chưa làm được việc cần chính xác tuyệt đối theo thiết kế và chưa suy luận logic thật sự. Cái cần lo là thị trường tuyển ít người hơn, nên các bạn cần biết dùng AI và có sản phẩm thật trong portfolio.

---

## Bài tập thực hành

1. **Chuẩn bị máy cho bài sau.** Cài LM Studio, tải Gemma 3 1B, load model và gửi ba câu: một câu hỏi kiến thức chung, một yêu cầu viết hàm đảo chuỗi bằng ngôn ngữ các bạn quen, và phép tính `17 × 23`. Ghi lại câu nào model trả lời đúng, câu nào sai. Kết quả đạt: model chạy được trên máy và các bạn có ghi chú về giới hạn của một model nhỏ để đối chiếu ở bài sau.
2. **Lập bảng giá của riêng mình.** Chọn ba công cụ trong bài mà các bạn cân nhắc dùng, mở trang giá chính thức của từng cái và ghi lại: giá gói thấp nhất, đơn vị tính quota (request, credit, token hay USD), chu kỳ reset (5 tiếng, ngày, tuần, tháng). So với bảng trong mục [Chọn công cụ theo túi tiền](#chọn-công-cụ-theo-túi-tiền) và đánh dấu những dòng đã đổi. Kết quả đạt: một bảng ba dòng có ghi ngày kiểm tra và quyết định các bạn sẽ dùng công cụ nào trong khoá.
3. **Tính tiền theo token.** Với giá 3 USD input và 15 USD output cho 1 triệu token, tính chi phí của một task agent gồm 12 lượt gọi, mỗi lượt trung bình 30.000 token input và 1.500 token output. Sau đó ước lượng mỗi tháng các bạn chạy được bao nhiêu task như vậy với 20 USD. Đáp án để tự kiểm tra: mỗi lượt 0,09 + 0,0225 = 0,1125 USD, cả task 1,35 USD, 20 USD được khoảng 14 task.
4. **Cùng model, khác công cụ.** Chọn một repo nhỏ của các bạn và một task rõ ràng (ví dụ thêm một endpoint hoặc một hàm validate có kèm test). Giao đúng một prompt đó cho hai công cụ đang có (ví dụ một chatbot trên web và một coding agent, hoặc hai agent khác nhau), nếu được thì chọn cùng một model. So sánh theo bốn yếu tố của mục [Vì sao cùng một model mà mỗi công cụ chạy khác nhau](#vì-sao-cùng-một-model-mà-mỗi-công-cụ-chạy-khác-nhau): công cụ nào tự đọc code liên quan, tự chạy lint, build hoặc test, tự cập nhật những chỗ đang gọi hàm bị sửa. Kết quả đạt: một ghi chú ngắn nêu khác biệt quan sát được, không dựa vào cảm giác.
5. **Kiểm tra chế độ tính tiền của Claude Code** (dành cho bạn đã có subscription). Cài Claude Code theo lệnh trong phần demo, đăng nhập bằng tài khoản subscription, chạy `/status` và `/usage`. Kết quả đạt: `/status` cho thấy các bạn đăng nhập bằng tài khoản Claude chứ không phải API key, và `/usage` hiện các thanh hạn mức của gói.

---

## Tóm tắt

- **Khoá học** dành cho developer đã biết code, không phải khoá vibe coding cho người non-tech. Kỹ thuật trong khoá không phụ thuộc công cụ. Mục tiêu: hoàn thành một project nhỏ với khoảng 70% do AI làm.
- **Lộ trình:** LLM và prompting (LM Studio) → coding agent và AI IDE → research, slide, lập plan → context engineering và memory bank → kiến trúc hexagonal → rule → ứng dụng Claude Code, kèm phần bonus về Claude Code, Gemini CLI, Codex; phần MCP có thể thế chỗ module hexagonal nếu các bạn không cần.
- **Nhóm công cụ:** Warp (terminal có AI), Cursor, Windsurf, Trae, Copilot (AI editor), Claude Code, Gemini CLI, Codex (CLI chính hãng), Perplexity, Genspark, Manus (nghiên cứu và trình bày).
- **Giá năm 2025:** Cursor 20 USD token-based (khoảng 80 tới 100 prompt), Windsurf 15 USD cho 500 credit, Claude gói cơ bản 20 USD (khoảng 15 tới 25 prompt mỗi 5 tiếng, thêm giới hạn tuần), Claude Max 100 USD, Gemini CLI free khoảng 1000 request mỗi ngày, Warp free 150 request mỗi tháng.
- **Tình trạng 11/2026:** hầu hết con số trên đã đổi. Gemini CLI hết miễn phí và được thay bằng Antigravity CLI, Windsurf thành Devin Desktop, Cursor và Trae đổi bảng giá, Warp bỏ hạn mức AI miễn phí, Claude có thêm gói Ultra. Luôn xem trang giá chính thức trước khi trả tiền.
- **Cùng model, khác kết quả** vì bốn yếu tố: system prompt, context, việc nền tảng bóp output và thinking để có lời, và thiết kế agent (lint, build, cập nhật doc, sửa các chỗ liên quan khi refactor). Muốn đủ sức mạnh của model thì dùng API key hoặc CLI chính hãng.
- **Claude Code** là công cụ mình đánh giá cao nhất cho việc code. Đăng nhập bằng tài khoản subscription (lựa chọn phía trên), kiểm tra bằng `/cost` (nay là `/usage`, còn phương thức đăng nhập xem bằng `/status`). Dùng kèm VS Code qua extension Claude Code for VS Code.
- **Gemini CLI** mạnh ở context window 1 triệu token, hợp để phân tích codebase lớn, tổ chức kém.
- **Đường API:** key chính hãng và Bedrock cho production, OpenRouter để dùng nhiều model, provider trung gian giá rẻ chỉ cho dev và test.
- **Không mua tài khoản share, nên mua gói theo tháng.**
- **AI giỏi** làm theo mẫu, theo tài liệu và ví dụ. **AI dở** ở việc code giao diện khớp 100% Figma (khoảng 70%) và suy luận logic thật sự. Framework mới thì phải nạp doc và ví dụ. Các nhận định "AI không suy luận" và "AI đã chạm giới hạn" là quan điểm cá nhân còn tranh cãi; lời khuyên thực hành đi kèm (đưa mẫu, kiểm chứng kết quả) thì vẫn đúng.
- **Chuẩn bị cho bài sau:** cài LM Studio, tải Gemma 3 bản 1B, nghĩ ý tưởng project.

---

[Mục lục](README.md) · [Bài tiếp →](01-llm-va-prompting-co-ban.md)
