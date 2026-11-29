# Bài 2: AI Agent cho lập trình — Cursor, Windsurf, Roo Code, Codex CLI và cách giao việc cho agent

[← Bài trước](01-llm-va-prompting-co-ban.md) · [Mục lục](README.md) · [Bài tiếp →](03-context-co-ban-cho-du-an.md)

Ở bài trước, các bạn đã chat với một model chạy trong LM Studio và luyện prompt cơ bản. Khi chỉ chat, model trả lời ra code rồi các bạn phải tự tạo file, tự dán code, tự chạy. **AI coding agent** làm thay các bạn phần đó: nó tự tạo file, tự chạy lệnh, tự đọc lỗi và tự sửa. Bài này đi qua các agent phổ biến (Cursor, Windsurf, Roo Code, Codex CLI), cách chúng tính phí, rồi cùng làm hai demo từ thư mục rỗng: một app chat gọi vào LM Studio và một landing page cho spa. Bài chỉ dừng ở mức sử dụng cơ bản; phần quản lý context, rules và MCP nằm ở các bài sau.

Các demo trong bài chạy vào khoảng tháng 9/2025. Mọi tên model, phiên bản, giá và hạn mức trong bài đều là của thời điểm đó và có thể đã thay đổi. Thị trường công cụ này đổi rất nhanh: những chỗ đã khác đi đáng kể được ghi trong các khối **Lưu ý** đặt ngay dưới đoạn liên quan. Cách làm việc với agent (viết prompt, quản lý context, đọc lỗi, kiểm tra kết quả) thì vẫn dùng được nguyên vẹn dù công cụ đổi tên hay đổi giá.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Agent khác chat ở chỗ nào](#agent-khác-chat-ở-chỗ-nào)
- [Các công cụ agent và cách tính phí](#các-công-cụ-agent-và-cách-tính-phí)
- [Cùng một model nhưng mỗi agent cho kết quả khác nhau](#cùng-một-model-nhưng-mỗi-agent-cho-kết-quả-khác-nhau)
- [Vòng lặp agent và prompt caching](#vòng-lặp-agent-và-prompt-caching)
- [Demo 1 - App chat gọi vào LM Studio](#demo-1---app-chat-gọi-vào-lm-studio)
- [Chạy lại demo 1 bằng Windsurf](#chạy-lại-demo-1-bằng-windsurf)
- [Chạy lại demo 1 bằng Roo Code và OpenRouter](#chạy-lại-demo-1-bằng-roo-code-và-openrouter)
- [Quản lý context khi làm việc với agent](#quản-lý-context-khi-làm-việc-với-agent)
- [Demo 2 - Dùng Perplexity viết prompt khởi tạo cho landing page](#demo-2---dùng-perplexity-viết-prompt-khởi-tạo-cho-landing-page)
- [Chạy lại demo 2 bằng Codex CLI](#chạy-lại-demo-2-bằng-codex-cli)
- [Dùng Perplexity để khảo sát giải pháp trong lúc chờ agent](#dùng-perplexity-để-khảo-sát-giải-pháp-trong-lúc-chờ-agent)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu agent khác chat thường ở đâu và vì sao cùng một model lại cho kết quả khác nhau trên từng công cụ.
- Biết các lựa chọn agent phổ biến (Cursor, Windsurf, Roo Code với API key, các CLI như Codex, Claude Code, Gemini CLI) và cách từng bên tính phí.
- Hiểu vòng lặp giữa ứng dụng agent và LLM, và vì sao prompt caching làm chi phí code bằng AI thấp hơn tưởng tượng.
- Tự dựng được một app chat gọi vào LM Studio từ thư mục rỗng chỉ bằng prompt, và biết xử lý các lỗi hay gặp (CORS, trùng port, Tailwind v3/v4).
- Biết dùng một AI khác (Perplexity) để viết prompt khởi tạo chi tiết, lưu thành file rồi giao cho agent thực thi.
- Nắm các thói quen cơ bản: dùng Git, mở conversation mới cho task mới, hỗ trợ agent khi mình biết nguyên nhân lỗi.

## Chuẩn bị

- Kiến thức bài 1: chạy model trong LM Studio, prompt cơ bản, khái niệm token, context window, temperature.
- **LM Studio** đã tải sẵn ít nhất một model nhỏ. Nên chọn model không có thinking để phản hồi nhanh.
- **Node.js** và **pnpm** (bài này dùng pnpm; các bạn dùng npm cũng được).
- **Git**.
- Ít nhất một trong các công cụ sau:
  - **Cursor** hoặc **Windsurf** (trả phí theo tháng).
  - **Visual Studio Code** + extension **Roo Code** + một API key (ví dụ nạp tiền vào OpenRouter).
  - Một CLI agent: **Codex CLI** (cần tài khoản ChatGPT trả phí), **Claude Code** (cần subscription của Anthropic) hoặc **Gemini CLI** (miễn phí trong hạn mức).
- Tài khoản **Perplexity** nếu muốn làm lại demo 2 đúng như bài (có thể thay bằng một AI chat khác).

> **Lưu ý:** Tính đến tháng 11/2026, danh sách công cụ ở trên đã thay đổi nhiều, các bạn kiểm tra trước khi cài:
> - **Roo Code** đã ngừng hoạt động từ 15/05/2026 và repository đã chuyển sang chỉ đọc. Trang repository gợi ý hai lựa chọn thay thế cùng kiểu "extension + API key": **Cline** (dự án gốc mà Roo Code tách ra) và **ZooCode** (bản fork của cộng đồng).
> - **Windsurf** đã đổi tên thành **Devin Desktop** từ 02/06/2026 (cài đặt cũ được chuyển sang tự động).
> - **Gemini CLI** không còn phục vụ người dùng miễn phí và người dùng gói Google AI Pro/Ultra từ 18/06/2026; Google chuyển nhóm này sang **Antigravity CLI** (lệnh `agy`).
> - **Cursor**, **Codex CLI** và **Claude Code** vẫn hoạt động, nhưng gói cước và model đã khác. Chi tiết nằm ở từng mục bên dưới.

---

## Agent khác chat ở chỗ nào

Khi chat, các bạn hỏi, model trả lời bằng văn bản và code, rồi các bạn tự tay tạo file và chạy. Với agent, các bạn mô tả việc cần làm, còn agent tự thực hiện: tạo và sửa file, chạy lệnh trong terminal, khởi động dev server, đọc lỗi rồi sửa tiếp. Vai trò của các bạn chuyển sang **ngồi duyệt code**: mỗi thay đổi các bạn chỉ cần Accept hoặc Reject.

Lần đầu dùng chế độ agent (hồi đó Cursor gọi là Composer), mình có cảm giác như có một bạn dev junior ngồi code cho mình xem.

Một khái niệm sẽ lặp lại nhiều lần trong bài là **tính agentic**: mức độ agent tự chủ làm cho tới khi xong việc. Một agent có tính agentic cao sẽ tự chạy lệnh build hoặc run sau khi sửa để kiểm tra kết quả, tự bắt warning và lỗi linter, rồi trả về một bản tổng kết chỉn chu. Agent có tính agentic thấp thì sinh code xong là dừng, các bạn phải tự chạy và báo lỗi lại cho nó.

---

## Các công cụ agent và cách tính phí

Có ba nhóm công cụ chính. Tất cả số liệu dưới đây là của tháng 9/2025.

| Nhóm | Ví dụ | Cách trả tiền | Nhận xét |
|---|---|---|---|
| Editor tích hợp agent | Cursor, Windsurf | Subscription theo tháng (Cursor Pro 20 USD, Windsurf Pro khi đó 15 USD) | Dễ bắt đầu. Hãng kiểm soát system prompt và có thể siết để tiết kiệm chi phí |
| Extension + API key | Roo Code trên Visual Studio Code | Trả theo token trực tiếp cho nhà cung cấp model | "Full sức mạnh" của model, minh bạch chi phí, nhưng dùng nhiều thì tốn |
| CLI agent | Codex CLI, Claude Code, Gemini CLI | Theo subscription sẵn có (hoặc miễn phí trong hạn mức) | Đường mình dùng chủ yếu hiện nay |

### Cursor

- Trong khung chat, hãy chọn chế độ **Agent** (mặc định ban đầu có thể đang ở chế độ khác).
- Mục chọn model mặc định là **Auto**: Cursor tự chọn model phù hợp với task. Lưu ý là Auto thường chọn các model ít tốn phí. Các bạn có thể tự chọn model cụ thể, và bật hoặc tắt bớt model trong danh sách ở phần cài đặt.
- Theo đánh giá của mình vào tháng 9/2025, Claude 4 Sonnet là model dùng tốt nhất trong Cursor nhưng cũng tốn chi phí nhất. Có thêm biến thể Sonnet với context window 1 triệu token và các biến thể có thinking.
- **Cách tính phí:** trước đây gói Pro cho 500 lượt request mỗi tháng (Cursor đổi cách tính từ ngày 16/06/2025). Từ ngày đó, Cursor tính theo token: mỗi request được quy ra tiền dựa trên model và số token thực tế, trừ dần vào hạn mức 20 USD của gói. Xem chi tiết ở trang dashboard, mục **Usage**.
- Khi cộng dồn vượt 20 USD thì hết quota. Muốn dùng tiếp phải bật **On-demand usage** trong phần billing và đặt giới hạn chi thêm. Mình khuyên **nên tắt** mục này: hết quota thì chuyển sang công cụ khác.

Ví dụ một dòng usage thật, cho lệnh sinh app chat bằng GPT-5 ở demo 1:

| Thành phần | Số token |
|---|---|
| Input | khoảng 7.000 |
| Output | khoảng 12.900 |
| Cache read | khoảng 161.000 |
| Tổng | khoảng 181.000 |

Request này bị tính 0,16 USD, cộng thêm 0,02 USD của một đoạn 20.000 token trước đó, tổng 0,18 USD và vẫn nằm trong hạn mức 20 USD của gói.

Các bạn có thể tự kiểm lại con số 0,16 USD bằng bảng giá API của GPT-5 khi đó (tính trên mỗi 1 triệu token: input 1,25 USD, cached input 0,125 USD, output 10 USD):

| Thành phần | Phép tính | Thành tiền |
|---|---|---|
| Input | 7.000 × 1,25 / 1.000.000 | khoảng 0,009 USD |
| Output | 12.900 × 10 / 1.000.000 | khoảng 0,129 USD |
| Cache read | 161.000 × 0,125 / 1.000.000 | khoảng 0,020 USD |
| Tổng | | khoảng 0,158 USD |

Hai điều đáng nhớ từ bảng này: output đắt gấp 8 lần input, và 161.000 token cache read (gần 90% số token) chỉ chiếm khoảng 13% số tiền. Cơ chế cache được giải thích ở mục [Vòng lặp agent và prompt caching](#vòng-lặp-agent-và-prompt-caching).

Đây là lý do các bạn hay thấy trên mạng nói "dùng được một trăm mấy chục prompt" nhưng thực tế lại ít hơn hoặc nhiều hơn: tất cả tuỳ vào model và lượng token thật của từng request.

Xem lại usage sau khi chạy hết các demo trong bài: một request GPT-5 khoảng hai trăm mấy chục nghìn token tốn khoảng 0,08 USD, trong khi một request Claude 4 Sonnet khoảng 382.000 token tốn khoảng 0,3 USD. Toàn bộ các demo tiêu gần 1 USD. Nếu chia đều 20 USD cho 30 ngày thì mỗi ngày các bạn chỉ có chưa tới 1 USD, tức là khá thấp. Tuy vậy, sinh cả một project từ đầu là trường hợp tốn bất thường; làm task hằng ngày thì mỗi request nhỏ hơn nhiều.

> **Lưu ý:** Tính đến tháng 11/2026, phần giá và gói của Cursor ở trên chỉ còn đúng với các gói cũ.
> - Cursor đã thuộc về SpaceX (thương vụ hoàn tất ngày 14/08/2026). Bảng giá mới cho cá nhân gồm Free, **Plus 8 USD**, **Premium 30 USD**, **Super 100 USD** và **Ultra 200 USD** mỗi tháng.
> - Gói trả phí mới có một **hạn mức theo tuần** cho các model của Cursor và Grok. Model của hãng khác (Claude, GPT, Gemini) có từ gói Premium trở lên và tính theo giá API niêm yết, trừ vào **credit nạp trước** chứ không còn nằm trong hạn mức 20 USD.
> - Mục **On-demand usage** và hạn mức theo tháng chỉ còn ở các gói cũ (legacy Pro, Pro+, Ultra). Với gói mới, thứ tương đương là credit nạp trước, tuỳ chọn Auto Top-up và giới hạn chi thêm hằng tháng. Lời khuyên ở trên vẫn áp dụng: đặt giới hạn chi, đừng để tự nạp không kiểm soát.
> - Chế độ Auto nay có tên **Cost mode** ở gói cá nhân và trừ vào hạn mức tuần.
> - GPT-5 và Claude 4 Sonnet vẫn có trong danh sách model của Cursor nhưng đã là model cũ; OpenAI đánh dấu GPT-5 là deprecated.
>
> Giá và gói của Cursor đã đổi nhiều lần trong một năm, nên trước khi mua hãy xem trang `cursor.com/pricing` và tài liệu "Models & Pricing" của Cursor.

### Windsurf

- Giao diện tương tự Cursor: chọn chế độ **Code** và chọn model ngay trong khung chat.
- **Cách tính phí theo credit (năm 2025):** gói Pro có 500 credit mỗi tháng. Mỗi model có hệ số: model 1x thì mỗi prompt tốn 1 credit (được 500 prompt), model 2x thì mỗi prompt tốn 2 credit (được 250 prompt). Mình thích điểm này vì dễ ước lượng hơn cách tính theo token của Cursor.
- Khi agent chạy quá số tool call cho phép trong một lượt (năm 2025 là 25), nó dừng và chờ các bạn bấm **Continue**. Mỗi lần Continue được tính như một prompt mới (với model 2x là thêm 2 credit, tức lượt đó tốn tổng cộng 4 credit). Vì vậy một prompt khiến agent làm rất nhiều bước có thể tốn hơn con số "1 prompt = 1 credit". Cursor thời tính theo lượt request cũng từng có giới hạn 25 tool call tương tự.
- Có chế độ tự động chạy lệnh (**Turbo**) để không phải bấm duyệt từng lệnh.
- Có sẵn **trình duyệt xem trước** trang web: các bạn bấm chọn một phần tử trên trang là nó được gửi thẳng vào khung chat của Windsurf, không cần mở inspect hay cài thêm MCP điều khiển trình duyệt.

> **Lưu ý:** Tính đến tháng 11/2026, Windsurf đã thay đổi nhiều:
> - Windsurf nay là **Devin Desktop** (đổi tên từ 02/06/2026, sau khi về tay Cognition). Bản cập nhật tự chuyển cài đặt cũ; giao diện editor quen thuộc vẫn còn, và tài liệu vẫn mô tả hai chế độ Code và Chat của Cascade.
> - **Hệ thống credit đã bị bỏ từ 19/03/2026.** Thay vào đó mỗi gói có hạn mức sử dụng theo ngày, kèm một giới hạn theo tuần; mức tiêu hao tuỳ model, độ lớn context và độ phức tạp của task. Bảng giá khi đó: Free, Pro 20 USD, Teams 40 USD mỗi người, Max 200 USD mỗi tháng. Người đăng ký Pro từ trước được giữ giá cũ.
> - Giới hạn tool call mặc định trong tài liệu hiện là 40 lượt gọi cho mỗi prompt, vẫn có nút Continue.
> - Tài liệu hiện tại không còn dùng tên Turbo. Việc tự chạy lệnh được điều khiển bằng quy tắc Allow, Ask, Deny và chế độ phiên (Code hỏi trước, Smart tự duyệt lệnh được đánh giá là an toàn, Bypass Permissions chạy thẳng).
>
> Xem bảng giá hiện hành tại `devin.ai/pricing`.

### Roo Code với API key

**Roo Code** là một extension của Visual Studio Code (logo hình con kangaroo), cài từ mục Extensions. Roo Code không bán model; các bạn tự cấu hình nhà cung cấp và trả tiền theo token.

- Hỗ trợ rất nhiều nhà cung cấp, có cả LM Studio để dùng model chạy trên máy.
- Thay vì nạp tiền riêng cho từng hãng (rồi mỗi nơi dư vài đô rất phiền), mình dùng **OpenRouter**: một đầu mối "all in one", nạp tiền một chỗ và dùng được model của nhiều hãng.
- Ưu điểm: các bạn trả tiền thẳng cho LLM, còn Roo Code chỉ thêm một system prompt cơ bản, không siết output token như các editor bán subscription. Đây là đường mạnh nhất để dùng và để test nhanh model mới.
- Nhược điểm: dùng nhiều thì tốn, nên không hợp lắm với người mới bắt đầu. Tuy nhiên API ngày càng rẻ, đặc biệt là các model của DeepSeek (V3, V3.1, R1).

> **Lưu ý:** Extension Roo Code đã ngừng hoạt động từ 15/05/2026 (cùng với dịch vụ cloud và router của hãng); repository trên GitHub đã được lưu trữ ở dạng chỉ đọc. Nhóm phát triển chuyển sang sản phẩm khác (Roomote). Nếu các bạn muốn đi đường "extension + API key", trang repository của Roo Code gợi ý **Cline** và **ZooCode**. Cách làm trong bài vẫn áp dụng được: cài extension, chọn nhà cung cấp (OpenRouter hoặc LM Studio), dán API key, chọn model, bật auto-approve. Tên menu có thể khác đôi chút, hãy xem tài liệu của extension các bạn chọn.

### CLI agent

CLI agent là agent chạy trong terminal. Một số cũng có extension để gắn vào editor cho dễ nhìn.

| CLI | Điều kiện sử dụng (tháng 9/2025) |
|---|---|
| Codex CLI | Đăng nhập bằng tài khoản ChatGPT trả phí. Gói Plus 20 USD là đủ, không cần gói Pro 200 USD |
| Claude Code | Dành cho người có subscription của Anthropic (gói chat Claude) |
| Gemini CLI | Gần như miễn phí khi đăng nhập bằng tài khoản Google cá nhân: 60 request mỗi phút và 1.000 request mỗi ngày |

Lưu ý khi đọc hạn mức: một prompt của các bạn có thể thành nhiều request tới model, vì agent gọi model lặp lại ở mỗi bước (xem mục vòng lặp agent bên dưới).

Lệnh cài đặt theo tài liệu chính thức:

```bash
# Codex CLI (macOS, Linux)
curl -fsSL https://chatgpt.com/codex/install.sh | sh
# hoặc qua npm (cách dùng trong bài này)
npm install -g @openai/codex

# Claude Code (macOS, Linux, WSL)
curl -fsSL https://claude.ai/install.sh | bash
# hoặc qua npm
npm install -g @anthropic-ai/claude-code@latest
```

Cài xong, các bạn `cd` vào thư mục project rồi gõ `codex` hoặc `claude`; lần đầu chạy, công cụ sẽ mở trình duyệt để đăng nhập. Trên Windows, Claude Code cài bằng lệnh `irm https://claude.ai/install.ps1 | iex` trong PowerShell.

> **Lưu ý:** Tính đến tháng 11/2026, điều kiện sử dụng của cả ba CLI đã khác:
> - **Gemini CLI:** từ 18/06/2026, Gemini CLI ngừng phục vụ người dùng miễn phí (Gemini Code Assist for individuals) và người dùng gói Google AI Pro/Ultra. Google chuyển nhóm này sang **Antigravity CLI** (lệnh `agy`, tải tại `antigravity.google/download`). Gemini CLI chỉ còn dùng được qua API key trả phí hoặc giấy phép doanh nghiệp. Hạn mức miễn phí của Antigravity CLI các bạn xem ở trang Plans của Antigravity.
> - **Claude Code:** tài liệu hiện yêu cầu tài khoản Pro, Max, Ultra, Team, Enterprise hoặc Console; gói miễn phí của claude.ai không dùng được Claude Code.
> - **Codex CLI:** vẫn đăng nhập bằng tài khoản ChatGPT. Gói nào kèm Codex và hạn mức ra sao thì đã đổi nhiều lần, hãy xem trang giá của ChatGPT.

Vì các CLI này tính theo subscription sẵn có nên chi phí nhẹ. Mình hiện chủ yếu dùng Claude Code và Windsurf. Khi chuyển sang CLI, các bạn sẽ thấy một đẳng cấp khác: không gặp các vấn đề bị siết như ở editor.

---

## Cùng một model nhưng mỗi agent cho kết quả khác nhau

Model có thể giống nhau, ví dụ cùng là Claude Sonnet 4 trong Cursor và trong Windsurf, nhưng kết quả vẫn khác. Lý do: mỗi agent là một ứng dụng đứng giữa các bạn và LLM. Hãng làm ra nó đã xây sẵn các **workflow** và **system prompt** mà các bạn không nhìn thấy. Đó là tài sản của hãng, dùng để:

- phát huy sức mạnh của model, và
- tiết kiệm chi phí mà hãng phải trả cho nhà cung cấp model.

Vài hệ quả rút ra:

- **GPT-5 chạy trong Cursor cho kết quả kém** (sinh từng file bằng tay, không tự chạy kiểm tra). Theo mình, không hẳn do GPT-5 tệ mà do Cursor tối ưu cho Claude nhiều hơn. Muốn đánh giá đúng GPT-5 thì phải dùng nó trên Codex, công cụ của chính OpenAI.
- **Editor bán subscription có xu hướng siết.** Theo trải nghiệm của mình, Cursor từng là số một cho tới khoảng tháng 3–4/2025. Khi còn tính theo lượt prompt, có prompt rất to và có prompt rất nhỏ nên hãng không gánh nổi chi phí, dẫn tới việc siết sức mạnh. Người dùng phản ứng thì hãng ra **Max Mode** để thả giới hạn nhưng lại đắt, và cuối cùng chuyển sang tính theo token. Truyền thông "unlimited" thực chất chỉ áp dụng cho các model nhỏ, trong khi người dùng chủ yếu cần Claude 4 hay GPT-5. Chuyện siết sức mạnh là nhận định của mình từ quá trình sử dụng, còn các mốc sau đây có trong thông báo của chính Cursor: ngày 16/06/2025 gói Pro chuyển từ 500 request mỗi tháng sang 20 USD usage tính theo giá API; chữ "unlimited" chỉ áp dụng cho chế độ Auto (và Tab), không áp dụng cho model các bạn tự chọn; ngày 04/07/2025 Cursor đăng bài xin lỗi vì truyền thông không rõ ràng và hoàn tiền các khoản phát sinh ngoài ý muốn.
- **Firebase Studio:** theo trải nghiệm của mình năm 2025 thì chưa tương đương Cursor hay Windsurf. System prompt còn yếu và thiên về hệ sinh thái Google, ví dụ khi được yêu cầu sinh app thì tập trung vào phần sinh ảnh bằng model của Google hơn là hoàn thiện đúng nhu cầu, xử lý exception. Sản phẩm còn mới nên cũng dễ hiểu.

> **Lưu ý:** Google đã công bố ngừng Firebase Studio (thông báo ngày 19/03/2026): từ 22/06/2026 không tạo được workspace mới, và dịch vụ đóng hẳn ngày 22/03/2027, dữ liệu còn lại bị xoá. Google hướng người dùng sang Google AI Studio (prototype trên web bằng prompt) và Google Antigravity (môi trường code cục bộ có agent). Các dịch vụ backend của Firebase không bị ảnh hưởng.

---

## Vòng lặp agent và prompt caching

Giữa ứng dụng agent (ví dụ Cursor) và LLM không phải chỉ có một lượt hỏi đáp, mà là một **vòng lặp**:

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant A as Ứng dụng agent (Cursor, Windsurf...)
    participant L as LLM
    U->>A: Prompt yêu cầu
    A->>L: System prompt (rất dài) + prompt, yêu cầu plan các bước
    L-->>A: To-do list
    A->>L: System prompt + lịch sử + làm bước 1
    L-->>A: Tool call (tạo file, chạy lệnh...)
    A->>L: System prompt + lịch sử + kết quả tool + làm bước tiếp
    L-->>A: Tool call tiếp theo hoặc kết quả cuối
    A-->>U: Thay đổi để Accept hoặc Reject
```

Ở lượt đầu, ứng dụng gửi lên một system prompt rất dài cùng yêu cầu của các bạn và bảo model lập kế hoạch. Model trả về một to-do list. Ở mỗi lượt sau, ứng dụng lại gửi **toàn bộ** system prompt và phần trước đó, cộng thêm một đoạn mới ở cuối.

Trong sơ đồ có khái niệm **tool call**. LLM chỉ sinh ra văn bản, nó không tự tạo file hay chạy lệnh được. Ứng dụng agent khai báo cho model một danh sách "công cụ" (đọc file, ghi file, chạy lệnh terminal, tìm trong code...). Khi cần, model trả về một yêu cầu có cấu trúc kiểu "hãy chạy công cụ ghi file với nội dung này"; ứng dụng thực thi trên máy các bạn rồi gửi kết quả ngược lại cho model ở request kế tiếp. Mỗi vòng như vậy là một tool call, và một prompt của các bạn có thể kéo theo vài chục tool call. Đây cũng là lý do LLM không "nhớ" gì giữa các request: toàn bộ lịch sử phải được gửi lại mỗi lần.

Vì phần đầu của mỗi request giống hệt request trước, nhà cung cấp model **cache** phần đó lại. Phần trùng được gọi là **cache hit** và được tính rẻ hơn nhiều so với token input bình thường.

Cụ thể hơn, cache hoạt động theo **tiền tố** (prefix): nhà cung cấp so request mới với request trước từ token đầu tiên, khớp tới đâu thì phần đó được đọc từ cache. Chỉ cần một ký tự ở đầu thay đổi (ví dụ chèn ngày giờ hiện tại vào đầu system prompt) là toàn bộ phần phía sau không còn khớp. Vài con số từ tài liệu chính thức để các bạn hình dung:

| Nhà cung cấp | Cách bật | Giá đọc cache | Thời gian giữ cache mặc định |
|---|---|---|---|
| OpenAI | Tự động với model có hỗ trợ, khi prompt đủ dài (ngưỡng tối thiểu khoảng 1.024 token) | Rẻ hơn input thường; với GPT-5 là 0,125 USD so với 1,25 USD mỗi triệu token (bằng 10%) | Tính bằng phút (tuỳ model), có tuỳ chọn giữ lâu hơn |
| Anthropic | Phải khai báo `cache_control` trong request (các agent đã làm sẵn việc này) | Thường bằng 10% giá input; lần ghi cache đầu tiên đắt hơn input thường 25% | 5 phút, được làm mới mỗi lần dùng lại; có tuỳ chọn 1 giờ |

Cache có hạn sử dụng nên nếu các bạn bỏ đi lâu rồi quay lại prompt tiếp trong conversation cũ, lượt đầu tiên sẽ phải trả giá đầy đủ cho toàn bộ context.

```mermaid
flowchart LR
    subgraph R1["Request 1"]
        A1["System prompt + nội dung A"]
    end
    subgraph R2["Request 2"]
        A2["System prompt + nội dung A<br/>(cache hit, giá rẻ)"] --> B2["Phần mới thêm ở cuối<br/>(tính giá thường)"]
    end
    R1 --> R2
```

Hai điều rút ra:

- **AI dùng để code có tỉ lệ cache hit rất cao.** Agent đọc file rồi gửi lên, mà không phải file nào cũng thay đổi giữa các lượt. Chính xác hơn, một prompt của các bạn thành hàng chục request nối tiếp nhau, và request sau luôn chứa nguyên văn request trước (system prompt, định nghĩa tool, lịch sử, nội dung file đã đọc) ở phần đầu, nên gần như toàn bộ là cache hit. Đó là lý do trong ví dụ usage ở trên, 161.000 trên 181.000 token là cache read, và chi phí thực tế khá thấp so với các task cần nhiều output token.
- **Khi tự viết system prompt, đừng chèn biến vào giữa.** Những phần thay đổi theo từng request nên đặt ở cuối, để phần đầu giữ nguyên và tận dụng được cache nhiều nhất.

Về bước plan: các agent hiện nay đều có một bước plan cơ bản như trên. Nếu muốn tách bạch hơn, các bạn có thể yêu cầu agent **viết plan trước**, rồi mới yêu cầu nó implement plan đó, thành hai bước riêng. Nếu không, model sẽ tự nghĩ một plan cơ bản rồi làm luôn.

---

## Demo 1 - App chat gọi vào LM Studio

Mục tiêu: từ một thư mục rỗng, dùng agent sinh ra một web app chat gọi vào model đang chạy trong LM Studio. Lưu ý đây là kiểu "gen trắng" từ thư mục rỗng, khác với làm việc trên một dự án có sẵn (sẽ học ở bài khác).

### Bước 1: Bật LM Studio thành server

1. Mở LM Studio, vào phần server cục bộ (tab **Developer**).
2. Gạt công tắc trạng thái từ Stopped sang **Running**. Server chạy ở `http://localhost:1234`.
3. Load một model. Nếu model có thinking phản hồi quá lâu, các bạn đổi sang một model thường, và giữ context length khoảng 4.000 token. Model càng lớn và context càng dài thì càng tốn RAM.

API của LM Studio theo chuẩn **OpenAI-compatible**: các bạn dùng y như đang gọi OpenAI, chỉ cần đổi địa chỉ về máy mình. Các endpoint nằm dưới `/v1`, ví dụ `GET /v1/models` và `POST /v1/chat/completions`. Trước khi cho agent sinh app, các bạn nên thử nhanh bằng `curl` để chắc server đã chạy:

```bash
curl http://localhost:1234/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "your-model-identifier", "messages": [{"role": "user", "content": "Say this is a test!"}]}'
```

Nếu lệnh trả về JSON có câu trả lời của model thì server ổn; lỗi về sau nằm ở phía app chứ không phải LM Studio.

Nếu muốn gọi từ một máy khác trong cùng mạng, vào Settings của server và bật **Serve on Local Network**. Khi đó server lắng nghe trên mọi địa chỉ thay vì chỉ `localhost`, và các máy khác gọi được qua IP của máy các bạn trong mạng LAN (ví dụ `192.168.1.70:1234`).

### Bước 2: Tạo thư mục và mở bằng Cursor

```bash
mkdir ca03-demo
cd ca03-demo
cursor .
```

Trong khung chat, chọn chế độ **Agent** và chọn model. Ở lượt đầu, bài này cố ý chọn **GPT-5** để các bạn thấy sự khác biệt giữa các model.

### Bước 3: Viết prompt khởi tạo

Với thư mục rỗng, các bạn cần một prompt đủ thông tin: mô tả app và nêu rõ stack muốn dùng. Dùng `Shift + Enter` để xuống dòng trong khung chat (bấm `Enter` là gửi luôn). Prompt mẫu:

```text
Generate a chatbot app (LLM).
Use LM Studio as the LLM provider, running at http://localhost:1234.
Use React with Vite and Tailwind CSS.
Use TypeScript as the main language.
Use pnpm instead of npm.
The frontend calls LM Studio directly.
Generate code into a folder named "local-chat-app".
```

Ghi chú về prompt này:

- Đây là prompt cơ bản, chỉ nêu việc cần làm và stack. Các bạn có thể ghi thêm cả version của từng thư viện.
- Về backend, có hai lựa chọn: frontend gọi thẳng LM Studio (nhanh), hoặc đi qua một backend ở giữa (cách làm thông thường). Bài này chọn gọi thẳng cho nhanh, và chính lựa chọn này gây ra lỗi CORS ở bước 6.
- Tên thư mục trong prompt cũng là tên ứng dụng.

### Bước 4: Quan sát agent làm việc

Vài điều đáng để ý khi agent chạy:

- Agent tự hiểu phải dùng Vite với React mà không cần các bạn mô tả build tool. Hành vi này đến từ system prompt của editor (bản thân model cũng biết, nhưng các hãng editor bổ sung thêm).
- **GPT-5 trong Cursor sinh từng file một bằng tay** thay vì chạy lệnh khởi tạo project của Vite. Cách này tốn nhiều token hơn và dễ lỗi khi build. Nếu gặp, các bạn sửa prompt, yêu cầu rõ "phải khởi tạo app bằng CLI". Nếu model vẫn không làm được thì dán thẳng tài liệu hướng dẫn khởi tạo Vite với React vào cho nó. Lệnh mà agent nên chạy có dạng như sau (đây cũng là kiểu lệnh Sonnet 4 tự chạy ở lượt Windsurf):

  ```bash
  pnpm create vite local-chat-app --template react-ts
  ```

- Khung chat có một chỉ báo nhỏ về **context window**. Với GPT-5 trong Cursor, cửa sổ là 272.000 token. Con số này khớp với thông số của GPT-5: tổng context 400.000 token, trong đó tối đa 128.000 token dành cho output, còn lại 272.000 cho input.
- Theo kinh nghiệm của mình, model chỉ hoạt động hiệu quả khi context đang dùng ở khoảng 60% trở xuống; vượt quá xa thì dù vẫn nằm trong cửa sổ, chất lượng cũng giảm. Con số 60% là **kinh nghiệm cá nhân**, không phải ngưỡng chính thức của hãng nào. Hiện tượng thì có thật và đã được đo: báo cáo "Context Rot" của Chroma (07/2025) thử 18 model và thấy độ tin cậy giảm dần khi input dài ra, kể cả với task rất đơn giản. Tuy nhiên mức giảm tuỳ model và tuỳ loại task, không có một điểm gãy cố định. Cách dùng hợp lý là coi 60% như một mốc nhắc nhở: context càng gọn và càng đúng trọng tâm thì kết quả càng ổn định.
- Trong lúc agent đang chạy, **đừng tự tay sửa file**. Thấy chỗ nào chưa ưng thì ghi nhớ lại, chờ nó chạy xong rồi sửa hoặc prompt tiếp.

### Bước 5: Khởi tạo Git

Làm việc với AI thì **nên có Git**, để mọi thay đổi của agent đều xem lại và hoàn tác được.

```bash
git init
```

Vì project không sinh từ template nên chưa có `.gitignore`. Tạo file này và bỏ qua những thứ cơ bản:

```gitignore
node_modules
.env
.vscode
.DS_Store
```

Bỏ qua `node_modules` còn giúp editor đỡ lag khi thư mục này phình to.

### Bước 6: Chạy app và xử lý lỗi CORS

Yêu cầu agent chạy ứng dụng:

```text
Run the application.
```

Agent sẽ cài dependency, khởi động dev server ở chế độ nền và đưa ra địa chỉ để mở (mặc định của Vite là port 5173). Mỗi prompt như thế này tính là một lượt request.

Dev server do agent khởi động chạy ngầm trong terminal của agent. Cách này có một lợi điểm: agent đọc được log của server, nên với những lỗi hiện ra ở terminal (lỗi build, thiếu import), nó tự thấy và tự sửa mà các bạn không cần dán gì. Ngược lại, nếu muốn tự cầm quyền điều khiển thì các bạn dừng lệnh đang chạy trong khung chat rồi tự chạy ở terminal của mình. Nhớ `cd` vào đúng thư mục app, vì agent sinh code trong thư mục con:

```bash
cd local-chat-app
pnpm dev
```

Mở trang, gửi thử "Hello" thì nhận lỗi "Load failed". Mở console của trình duyệt sẽ thấy thông báo dạng "cannot load due to access control checks". Đây là lỗi **CORS** (Cross-Origin Resource Sharing): frontend chạy trong trình duyệt gọi thẳng sang LM Studio ở một origin khác nên bị chặn.

Giải thích ngắn cho các bạn chưa gặp: **origin** là bộ ba giao thức, tên máy và port. Trang của các bạn ở `http://localhost:5173`, còn LM Studio ở `http://localhost:1234`; khác port nên là hai origin khác nhau. Trình duyệt chỉ cho JavaScript đọc phản hồi từ origin khác khi server bên kia trả về header cho phép (`Access-Control-Allow-Origin`). Mặc định server của LM Studio không gửi header này nên trình duyệt chặn. Lệnh `curl` ở bước 1 vẫn chạy được vì CORS là quy tắc của trình duyệt, không áp dụng cho chương trình gọi từ terminal hay từ một server khác.

Lỗi này chỉ hiện trong trình duyệt nên agent không tự thấy được. Hãy copy thông báo lỗi và dán vào chat, ngắn gọn:

```text
Error: <dán thông báo lỗi từ console>
Please fix it.
```

Agent thường xử lý bằng cách thêm một lớp **proxy**, để request đi từ phía server sang LM Studio thay vì đi thẳng từ trình duyệt. Một cách khác là yêu cầu agent sinh hẳn một backend nhỏ đứng giữa. Sau khi sửa, khởi động lại dev server và thử lại.

Một hiểu lầm phổ biến là LM Studio "không chịu kết nối trực tiếp từ client, phải đi server to server". Thực ra LM Studio không từ chối client: bên chặn là trình duyệt, và LM Studio có sẵn công tắc để mở. Trong phần cài đặt server của LM Studio có mục **Enable CORS**; bật lên thì server gửi header cho phép và frontend gọi thẳng được, không cần proxy. Vậy các bạn có ba cách xử lý:

| Cách | Làm thế nào | Khi nào dùng |
|---|---|---|
| Bật **Enable CORS** trong LM Studio | Gạt công tắc trong cài đặt server, không sửa code | Thử nghiệm nhanh trên máy mình |
| Proxy của dev server | Để agent cấu hình proxy trong Vite, frontend gọi vào đường dẫn cùng origin | Lúc phát triển, không muốn đổi cài đặt LM Studio |
| Backend đứng giữa | Yêu cầu agent sinh một backend nhỏ, backend gọi LM Studio | Làm sản phẩm thật: giấu được API key, kiểm soát được ai gọi model |

Chỉ nên bật CORS khi chạy cục bộ. Nếu các bạn đồng thời bật Serve on Local Network thì mọi trang web mở trên máy trong mạng đều có thể gọi model của các bạn.

```mermaid
flowchart LR
    B["Trình duyệt<br/>(frontend React)"] -. "Gọi thẳng: bị chặn CORS<br/>(trừ khi bật Enable CORS)" .-> L["LM Studio<br/>localhost:1234"]
    B --> P["Proxy hoặc backend<br/>phía server"]
    P --> L
```

Nguyên tắc từ bài trước vẫn áp dụng: **nếu các bạn biết lỗi là gì thì hãy nói thẳng cho agent**, nếu không nó sẽ chạy lòng vòng rất lâu.

### Bước 7: Thử app và các tham số gọi model

Thử vài câu hỏi:

```text
Who are you?
Write a simple function in Rust.
Another function in TypeScript.
```

Kết quả giống hệt khi chat trong LM Studio, chỉ khác là qua giao diện của các bạn. Xem lại đoạn code gọi LM Studio mà agent sinh ra, các bạn sẽ gặp những tham số quen thuộc từ bài 1. Phần lõi của đoạn code đó thường có dạng như sau (minh hoạ rút gọn, code agent sinh cho các bạn sẽ khác về chi tiết):

```typescript
const response = await fetch("http://localhost:1234/v1/chat/completions", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    model: "local-model",
    messages: [{ role: "user", content: "Hello" }],
    temperature: 0.7,
    max_tokens: 1000,
    stream: false,
  }),
});
const data = await response.json();
console.log(data.choices[0].message.content);
```

Các giá trị đáng chú ý (ở bản do Windsurf sinh):

| Tham số | Giá trị agent tự đặt | Gợi ý |
|---|---|---|
| `temperature` | 0.7 | Khá cao, câu trả lời sẽ "bay bổng". Hạ xuống 0.2–0.3 hoặc 0 nếu muốn ổn định |
| `max_tokens` | khoảng 1.000 | Hơi thấp, tăng lên nếu câu trả lời bị cắt |
| `stream` | `false` | Bật `true` để chữ hiện dần như các app chat |
| Tên model | một tên mặc định do agent tự điền | Không quan trọng: model thực tế do LM Studio chỉ định, có thể để trống |

Khi `stream` đang tắt, app phải chờ model trả lời xong mới hiện cả đoạn. Nếu không biết tên tham số, các bạn chỉ cần mô tả hành vi mong muốn:

```text
The message response should be streaming in real time.
```

Agent sẽ tự bật `stream` và sửa phần hiển thị. Vì dev server đang chạy nên trang tự hot reload, các bạn chỉ cần thử lại.

### Bước 8: Thêm Markdown và highlight code

Câu trả lời có code đang hiện dạng text thô với ba dấu backtick. Yêu cầu agent định dạng:

```text
Format markdown in the response message to make it visual, e.g. code blocks.
```

Nếu sau đó code đã thành khối riêng nhưng chưa có màu, yêu cầu thêm syntax highlight và có thể chỉ định luôn một bảng màu các bạn thích. Trường hợp vẫn không lên màu thường là do thiếu file CSS của thư viện highlight; cứ mô tả hiện tượng để agent kiểm tra.

Ở lượt chạy mẫu, GPT-5 trên Cursor sửa xong phần này lại sinh ra một loạt lỗi. Gặp trường hợp đó, các bạn mở conversation mới, đổi sang Claude 4 Sonnet và dùng một prompt duy nhất:

```text
Run the app and fix the errors.
```

Vì context trống nên agent phải tự khảo sát lại project, sau đó tự chạy app, phát hiện warning và lỗi linter rồi sửa. Kết quả: code được highlight đúng. Đây là ví dụ rõ về tính agentic: Claude 4 Sonnet sau mỗi lần sửa đều chạy lại build hoặc run để tự kiểm tra, còn GPT-5 trên Cursor thì không.

### Bước 9: Thử làm đẹp giao diện

```text
Make the UI more fancy and modern.
```

Đây là một **prompt tệ** vì quá thiếu thông tin: đẹp là đẹp thế nào, sửa ở đâu? Trong demo, prompt này chỉ dùng để thử khả năng tự suy luận của model. Kết quả là một giao diện kiểu kính mờ với nền blur, nhìn tạm được nhưng nút bị lệch và phần highlight chưa được chỉnh theo.

Khi làm thật, hãy mô tả đầy đủ điều các bạn muốn. Nếu chỉ muốn chỉnh một chi tiết, ví dụ bubble chat, thì nói đích danh chi tiết đó đang sai thế nào và cần sửa ra sao.

---

## Chạy lại demo 1 bằng Windsurf

Các bạn chạy lại đúng prompt ở bước 3 trong một thư mục mới, dùng Windsurf với Claude Sonnet 4 và bật Turbo để agent tự chạy lệnh.

Khác biệt thấy ngay:

- Sonnet 4 **chạy lệnh khởi tạo project của Vite với template React** (qua pnpm) thay vì viết tay từng file. Chỉ riêng việc này đã nhanh hơn và tiết kiệm rất nhiều token.
- Agent tự sửa cả lỗi linter trong lúc làm, và bản tổng kết cuối cùng chỉn chu hơn: tính agentic cao hơn rõ rệt.
- Lỗi CORS vẫn xuất hiện y hệt, vì đó là hệ quả của yêu cầu "frontend gọi thẳng LM Studio" chứ không phải lỗi của model. Thông báo lỗi trên trang của Vite thường kèm luôn gợi ý cách sửa, nên chỉ cần dán nguyên văn vào chat.

Điểm vấp của lượt này là **Tailwind CSS**: giao diện hiện ra không có style. Nguyên nhân là project cài Tailwind v4 nhưng agent lại cấu hình theo kiểu v3, vì kiến thức được train của model chủ yếu là v3. Khi được yêu cầu kiểm tra lại, agent còn hạ luôn Tailwind xuống v3 cho chạy được. Cách xử lý dứt điểm nằm ở mục [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo).

Một sự cố khác: hai project cùng chạy dev server nên **tranh nhau port 5173**. Xem cách xử lý ở mục lỗi thường gặp.

### Tailwind v3 và v4 khác nhau ở đâu

Lỗi này lặp lại ở cả ba lượt chạy demo 1 và ở demo 2, nên các bạn cần nhận ra nó bằng mắt. Khác biệt gây vỡ style nằm ở **cách cài đặt và cấu hình**, theo tài liệu nâng cấp chính thức của Tailwind:

| | Tailwind v3 | Tailwind v4 |
|---|---|---|
| Nạp Tailwind trong file CSS | Ba dòng `@tailwind base;` `@tailwind components;` `@tailwind utilities;` | Một dòng `@import "tailwindcss";` |
| Tích hợp với Vite | Qua PostCSS, package `tailwindcss` là plugin PostCSS | Plugin riêng `@tailwindcss/vite` (hoặc `@tailwindcss/postcss` nếu dùng PostCSS) |
| File `tailwind.config.js` | Tự động được đọc | Không còn tự động được đọc; cấu hình chủ yếu viết trong CSS |
| Một số class đổi tên | `shadow-sm`, `rounded-sm`, `outline-none`, `ring` | `shadow-xs`, `rounded-xs`, `outline-hidden`, `ring-3` |
| Màu mặc định của border | `gray-200` | `currentColor` |

Dấu hiệu nhận biết: `package.json` ghi `tailwindcss` bản 4 nhưng trong project lại có `tailwind.config.js`, `postcss.config.js` và ba dòng `@tailwind` trong file CSS. Khi đó style không được sinh ra đúng và trang hiện ra gần như không có định dạng.

Cài đặt đúng cho v4 với Vite chỉ gồm ba bước:

```bash
pnpm add tailwindcss @tailwindcss/vite
```

```typescript
// vite.config.ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
});
```

```css
/* src/index.css */
@import "tailwindcss";
```

Đây cũng chính là các bước trên trang tài liệu cài đặt Tailwind với Vite. Nhiều người nghĩ v3 và v4 không khác nhau nhiều, chủ yếu ở màu và cách tính đơn vị. Điều đó đúng với phần class khi viết giao diện, nhưng phần gây lỗi trong các demo lại là cấu hình như bảng trên.

> **Lưu ý:** Tính đến tháng 11/2026, trang tài liệu Tailwind ở bản v4.3 và các bước cài với Vite vẫn như trên. Lời khuyên "ghi Tailwind v3 trong prompt cho khớp kiến thức của model" gắn với các model năm 2025. Với model mới hơn, các bạn nên thử v4 trước và chỉ đưa link tài liệu khi thấy agent cấu hình theo kiểu v3. Tailwind cũng khuyên ở lại v3.4 nếu phải hỗ trợ trình duyệt cũ (v4 cần Safari 16.4+, Chrome 111+, Firefox 128+).

---

## Chạy lại demo 1 bằng Roo Code và OpenRouter

Roo Code đã ngừng hoạt động từ 05/2026 (xem khối lưu ý ở mục [Roo Code với API key](#roo-code-với-api-key)). Các bước dưới đây mô tả Roo Code như năm 2025; nếu làm lại, các bạn thay Roo Code bằng một extension cùng loại như Cline, phần OpenRouter và API key không đổi.

### Cấu hình

1. Cài extension **Roo Code** trong Visual Studio Code, mở panel của nó.
2. Chọn nhà cung cấp **OpenRouter**.
3. Vào `openrouter.ai`, nạp tiền (top up). Số tiền nạp dùng được khá lâu: mình nạp một lần, 5 tháng sau vẫn còn 9,88 USD.
4. Lấy API key theo một trong hai cách: tạo key bằng tay trên OpenRouter rồi dán vào, hoặc bấm nút lấy API key ngay trong Roo Code để nó xin quyền và tự tạo key cho các bạn.
5. Chọn model. OpenRouter có rất nhiều model; nhóm rẻ mà khoẻ, theo mình, là các model của DeepSeek (R1, V3).
6. Bật các tuỳ chọn **auto-approve** để agent không dừng lại hỏi ở mỗi thao tác.

### Chạy và quan sát

Các bạn dán lại prompt ở bước 3 và chọn model. Lượt chạy mẫu dùng một model code mới ra mắt, có context window 256.000 token.

- Vừa gửi prompt, bộ đếm đã báo dùng **10.700 token**. Đó chính là system prompt của Roo Code cộng với prompt của các bạn. Điều này cho thấy system prompt của agent dài đến mức nào.
- Roo Code **hiện giá tiền của từng request** và cho phép xem lại chính xác nội dung nó gửi lên model. Mức minh bạch này các editor bán subscription không có.
- Model này sinh code và suy nghĩ rất nhanh, nhưng độ chính xác không cao. Mình vẫn thỉnh thoảng dùng nó cho các việc cần gắn MCP và tổng hợp thông tin, nhờ tốc độ.
- Chi phí: sau khoảng 18.000 token mới hết 0,01 USD. Toàn bộ lượt demo (sinh app, sửa CORS, thêm stream) hết khoảng 0,03 USD. Có lần mình test rất nhiều mà cũng chỉ tới khoảng 1 USD.
- Model này cũng vấp đúng chỗ Tailwind: loay hoay với cách cài mới của v4 rồi chuyển sang cấu hình theo v3.
- Lỗi CORS lại xuất hiện, và model này cũng tự nhận ra nguyên nhân rồi cấu hình lại để đi qua phía server.
- Vì dev server chạy trong terminal của chính Roo Code nên agent đọc được log và tự biết khi có lỗi. Đổi lại, phần xem diff và mở file code trong panel của extension kém tiện hơn so với Cursor hay Windsurf.

Kết luận: đường API key là cách tốt để **test nhanh một model mới** với số tiền rất nhỏ, và là đường dùng được trọn sức mạnh của model.

---

## Quản lý context khi làm việc với agent

Bài này chưa đi sâu vào context, nhưng có vài thói quen cần có ngay.

### Mở conversation mới cho task mới

Sau một chuỗi yêu cầu, dù context còn rất rộng (ở demo 1 mới dùng khoảng 31.000–35.000 trên 272.000 token), các bạn **vẫn nên mở conversation mới** khi chuyển sang task khác, kể cả khi task mới là sửa tiếp chính phần vừa làm.

Mục tiêu là giải phóng vùng context cũ. Nếu agent đang làm sai mà các bạn cứ prompt tiếp trong cùng conversation, nhiều khả năng nó sẽ sai tiếp theo hướng cũ. Với conversation mới, context sạch; các bạn không cần đính kèm gì thêm, agent sẽ tự khảo sát lại project.

Trong Codex CLI, lệnh mở phiên mới để xoá context là `/new`. Mỗi công cụ có cách riêng để làm việc này:

| Công cụ | Cách mở context mới |
|---|---|
| Cursor, Windsurf | Bấm nút tạo chat mới (dấu cộng) trong khung chat |
| Codex CLI | `/new` bắt đầu chat mới trong cùng phiên CLI; bản hiện tại có thêm `/clear` (xoá màn hình và bắt đầu chat mới) và `/compact` (tóm tắt hội thoại để giải phóng token) |
| Claude Code | `/clear` |

Khác biệt giữa "mở mới" và "compact": mở mới thì agent quên hết và phải khảo sát lại project; compact giữ lại một bản tóm tắt nên hợp khi task còn dang dở nhưng context đã đầy.

### Đồng bộ lại index của Cursor

Cursor lập index cho codebase, nhưng index này **không cập nhật real time**. Sau khi các bạn xoá nhiều file hoặc chuyển nhánh Git, Cursor có thể vẫn nhớ source cũ rồi sinh code sai lung tung dựa trên những file không còn tồn tại.

Cách xử lý: vào **Cursor Settings**, mục **Indexing**, bấm đồng bộ lại (Sync), hoặc xoá hẳn index rồi cho tính lại.

> **Lưu ý:** Tính đến tháng 11/2026, Cursor đã đổi cách tìm kiếm trong codebase. Tài liệu mô tả **Instant Grep**: index được xây và truy vấn ngay trên máy các bạn, chạy tự động, không cần cấu hình; nhân viên Cursor xác nhận trên diễn đàn là không còn tính và lưu embedding trên server cho việc tìm kiếm. Người dùng báo trang cài đặt Indexing với nút đồng bộ thủ công đã bị gỡ ở các bản gần đây, trong khi một trang tài liệu khác của Cursor vẫn nhắc tới "Cursor Settings > Indexing". Vì thông tin còn chưa thống nhất, nếu các bạn không thấy mục Indexing trong bản đang dùng thì bỏ qua bước này. Thói quen đáng giữ vẫn là: sau khi xoá nhiều file hoặc đổi nhánh, mở conversation mới để agent khảo sát lại source hiện tại.

### Đưa tài liệu cho agent

Khi agent không biết hoặc biết sai về một thư viện, chỉ cần đưa tài liệu cho nó: dán link trang document và yêu cầu làm theo đúng link đó. Agent sẽ đọc và tự thực hiện từng bước cài đặt, cấu hình.

```text
Follow this document link to apply Tailwind v4: <link trang hướng dẫn cài Tailwind với Vite>
```

Cách thứ hai là gắn MCP Context7 để agent tự tra tài liệu mới (MCP sẽ học ở bài sau).

Lưu ý: không phải agent nào cũng thực sự mở link. Ở lượt chạy Codex CLI của demo 2, nhiều khả năng agent đã không đọc link được dán vào, vì kết quả sau đó vẫn sai như cũ.

---

## Demo 2 - Dùng Perplexity viết prompt khởi tạo cho landing page

Prompt gõ tay kiểu "gen thẳng" như demo 1 thường thiếu thông tin. Nếu các bạn không muốn tự viết một prompt dài, hãy dùng một AI khác làm điểm đầu vào: nhờ nó viết prompt khởi tạo chi tiết, rồi giao prompt đó cho coding agent.

```mermaid
flowchart LR
    I["Ý tưởng ngắn:<br/>spa landing page"] --> P["Perplexity<br/>(vai trò: senior prompt engineer)"]
    P --> D["Prompt chi tiết"]
    D --> R["Chỉnh lại:<br/>đổi stack, bổ sung yêu cầu"]
    R --> F["Lưu thành prompt.md<br/>trong project"]
    F --> A["Coding agent:<br/>implement prompt.md"]
    A --> T["Chạy thử, báo lỗi, sửa"]
```

### Bước 1: Nhờ Perplexity viết prompt

Trong Perplexity, các bạn chọn model Claude 4 và viết prompt gồm đủ vai trò, bối cảnh và nhiệm vụ. Prompt mẫu:

```text
You are a senior prompt engineer.

Context: I am building a spa landing page.

Task: write a detailed prompt to generate a full website (single page web).
- Suggest some sections, content and demo images.
- UI: modern.
- The prompt must be clear so the AI can understand.
```

Ghi rõ "single page" để agent không sinh quá nhiều trang và file. Mình không có thói quen sưu tầm prompt mẫu mà thích tự viết, vì đó cũng là cách luyện kỹ năng prompt.

### Bước 2: Đọc và chỉnh prompt nhận được

Prompt trả về khá đầy đủ: có phần technical specification, danh sách section, gợi ý component. Hãy đọc để biết trang sẽ có những gì. Chỗ nào chưa đúng ý thì prompt tiếp để nó sửa. Trong demo, bản đầu đề xuất HTML và CSS thuần, nên cần yêu cầu đổi stack:

```text
I want to change the stack to React, Vite, TypeScript, pnpm, Tailwind CSS 4.
```

Các bạn có thể chỉnh tiếp, ví dụ quy định từng section nên trông thế nào. Demo dừng ở mức này.

### Bước 3: Lưu prompt thành file trong project

Bấm nút copy câu trả lời, rồi trong project tạo một file, ví dụ `prompt.md`, và dán vào. Xoá mấy câu dẫn thừa ở đầu, chỉ giữ phần prompt.

Lưu thành file có lợi: dễ sửa, dễ bổ sung, dùng được autocomplete của editor và dùng lại được cho nhiều agent khác nhau.

### Bước 4: Giao cho agent

Trong Cursor, mở conversation mới và đính kèm file theo một trong hai cách:

- Kéo thả file `prompt.md` từ cây thư mục vào khung chat (cách mình thích hơn).
- Gõ `@`, chọn **Files & Folders**, rồi chọn `prompt.md`.

Sau đó gõ:

```text
Implement this prompt.
```

Nhờ prompt chi tiết, agent làm chính xác hơn và tự sinh thêm cả animation, chia component cho từng section.

### Kết quả trên Cursor

Lượt chạy bằng Cursor với Claude 4 Sonnet tốn khoảng 52.000–55.000 token (một phần tư context) và cho ra một trang gần như vỡ hoàn toàn: có hero section, có hiệu ứng hover, nhưng layout rớt gần hết.

Thoạt nhìn, dễ nghĩ rằng Cursor siết output token. Nhưng khi Codex CLI cũng bị lỗi tương tự, nguyên nhân chính lộ ra là **xung đột Tailwind v3 và v4** (prompt yêu cầu v4 nhưng model sinh code và cấu hình lẫn với v3), nên không trách công cụ được. Đây là bài học đáng nhớ: đừng vội kết luận công cụ kém khi chưa tìm ra nguyên nhân thật.

Mình tin rằng nếu ngay từ đầu ghi Tailwind v3 trong prompt thì trang sẽ đẹp và khớp hơn, vì kiến thức được train của model nằm ở v3 rất nhiều. Còn v4 thì quá mới, phải nạp tài liệu cho model mới làm đúng.

---

## Chạy lại demo 2 bằng Codex CLI

### Cài đặt và đăng nhập

Codex CLI cài qua npm ở chế độ global (lệnh nằm ở mục [CLI agent](#cli-agent) phía trên). Lần chạy đầu, chọn đăng nhập bằng tài khoản ChatGPT. Lượt chạy mẫu dùng tài khoản Plus và model **GPT-5 Codex** (khác với GPT-5 thường). Mình từng dùng Codex bằng API key và thấy đường đó tốn tiền hơn.

### Chạy

1. Tạo thư mục mới, copy file `prompt.md` vào.
2. Mở Codex trong thư mục đó, cấp quyền đầy đủ để agent tự chạy lệnh.
3. Yêu cầu implement file prompt.

Trong terminal không kéo thả file vào khung chat như ở Cursor được. Với Codex CLI, các bạn gõ `@` để tìm file trong workspace và chèn đường dẫn của nó vào prompt (hoặc dùng lệnh `/mention`):

```text
Implement @prompt.md
```

Về quyền: chỉ cấp full quyền trong thư mục demo mới tạo. Với project thật, hãy để agent hỏi trước khi chạy lệnh; trong Codex CLI các bạn chỉnh bằng lệnh `/permissions`.

> **Lưu ý:** Tính đến tháng 11/2026, model GPT-5 Codex dùng trong demo này đã cũ; OpenAI đã ra nhiều thế hệ model mới hơn và đánh dấu GPT-5 là deprecated. Trong Codex CLI, các bạn dùng lệnh `/model` để xem và chọn model đang được hỗ trợ, và `/status` để xem cấu hình phiên cùng lượng token đã dùng.

### Quan sát

- Codex **chỉ thinking khi cần**; bước nào đơn giản thì bỏ qua thinking.
- Để tiết kiệm token, Codex hay **dùng lệnh shell để sửa file** thay vì đọc lại cả file rồi xuất lại nội dung mới. Vì đã biết nội dung file, một câu lệnh thay thế giúp nó đỡ tốn cả token đọc lẫn token output.
- Kết quả sinh ra khá kỹ: có lightbox cho gallery, hiệu ứng khi cuộn tới, testimonial có transition, bảng giá membership, form liên hệ, nhúng Google Maps, icon từ một bộ icon có sẵn, ảnh lấy từ Unsplash. Nội dung chữ bám đúng chủ đề spa.
- Vì không có rule nào yêu cầu chia nhỏ component, agent chỉ chia một ít, phần còn lại dồn vào file lớn.
- Lượt sinh code đầu tiên tốn khoảng 86.000 token; tới cuối phiên làm việc là khoảng 148.000 token.

### Các lỗi gặp phải

| Lỗi | Nguyên nhân | Cách xử lý |
|---|---|---|
| `pnpm install` thất bại vì không tìm thấy version của một package | Model ghi một số version không tồn tại | Dán lỗi cho agent, nó hạ xuống version có thật |
| Import bằng alias path không resolve được | Model sinh code dùng alias nhưng không cấu hình alias | Dán lỗi cho agent sửa cấu hình |
| Thiếu import, thiếu plugin | Sinh code không tự kiểm tra | Yêu cầu "Then run the app and fix the errors" để agent tự chạy và tự sửa |
| Layout vỡ, style rớt | Xung đột Tailwind v3 và v4 | Dán link tài liệu Tailwind, hoặc đổi prompt sang v3 |
| Một số ảnh không hiện | Link ảnh Unsplash không tồn tại | Thay ảnh thủ công |

Về ảnh: model thường lấy một đường link nó từng thấy lúc train. Link đó có thể đã không còn tồn tại, nên "hên thì có, xui thì không", và có ảnh hiện ra nhưng không liên quan tới nội dung.

Về Tailwind: agent cứ sửa theo v4 thì phần còn lại vẫn là v3, rồi nó lại sửa về v3, cứ thế lòng vòng. Đây là đặc tính của AI: nó không thật sự "suy nghĩ" nên có thể lặp mãi một vòng nếu các bạn không cung cấp thông tin đúng.

Sau khi sửa, trang lên được với layout ổn, có hover và animation, nhìn khá chuyên nghiệp, dù vẫn còn lệch căn giữa ở vài chỗ, lỗi bo góc khi ảnh phóng to và không thấy bản đồ.

### Nhận xét về GPT-5 và Claude 4 trên CLI

Phần so sánh này chỉ xét trên CLI chính chủ (Codex CLI và Claude Code), không tính các editor trung gian.

| Tiêu chí | Claude 4 trên Claude Code | GPT-5 trên Codex CLI |
|---|---|---|
| Độ kỹ của chi tiết (hover, effect) | Làm kỹ hơn | Hay bỏ qua: rê chuột vào link hay ảnh không thấy phản hồi |
| Bám theo UI guide | Bám sát hơn | Tập trung vào giao diện bề nổi |
| Nội dung trong các section | Điền đầy đủ, hiểu trang nói về gì | Có lúc không điền đầy nội dung |
| Tính agentic | Cao, tự chạy kiểm tra | Thấp hơn, cần nhắc mới chạy và sửa |

Ở một lần thử khác, mình dùng GPT-5 trên Codex qua API key với một prompt dài hơn nhiều, tốn khoảng 0,3 USD và khoảng 15 phút, ra được một website 5–6 trang với giao diện khá đẹp, hiện đại và có animation. Vì vậy đánh giá chung của mình là năng lực của Codex không hề dở; vấn đề trong demo chủ yếu là do style bị hỏng.

Các bạn nên đọc bảng so sánh trên như **ấn tượng cá nhân từ một vài lần chạy**, không phải kết quả đo lường: mỗi lần chạy cho kết quả khác nhau, và lượt Codex ở demo 2 còn bị lỗi Tailwind làm nhiễu. Cách so sánh thì đáng học: cùng một file prompt, chạy trên công cụ chính chủ của từng model, rồi xét theo từng tiêu chí cụ thể (nội dung có bám chủ đề không, có hover và animation không, có tự chạy kiểm tra không).

> **Lưu ý:** Tính đến tháng 11/2026, Claude 4 và GPT-5 đều đã có nhiều thế hệ kế nhiệm, nên thứ hạng trong bảng không còn dùng để chọn công cụ. Muốn biết hiện nay bên nào hợp với mình, các bạn tự lặp lại phép thử ở bài tập 4 với model mới nhất của mỗi bên.

---

## Dùng Perplexity để khảo sát giải pháp trong lúc chờ agent

Agent chạy khá lâu, nhất là model có thinking, và những workflow dài có thể chạy cả tiếng. Thói quen của mình là để agent chạy một bên, bên kia mở Perplexity để học hoặc khảo sát giải pháp.

Ví dụ: các bạn đang cân nhắc xây hệ thống SSO cho một doanh nghiệp vừa và nhỏ, và định dùng SuperTokens. Prompt mẫu (bằng tiếng Việt):

```text
Bạn là một solution architect.

Tôi đang suy nghĩ xây hệ thống SSO / identity cho một doanh nghiệp vừa và nhỏ.
Liệu SuperTokens có đáp ứng được không?
Tôi quan tâm đến: khả năng tải, chi phí, và có self-host được hay không.
So sánh với các đối thủ có thể thay thế.
```

Các bước hỏi tiếp:

1. Yêu cầu **lập bảng so sánh** theo các chức năng chính với các lựa chọn thay thế mà Perplexity đưa ra (Keycloak, Auth0, Okta, WorkOS...).
2. Bật thêm nguồn **Social** để hỏi cộng đồng đang nói gì về giải pháp đó, có lỗi bảo mật hay điểm nào cần lưu ý.
3. Chỗ nào câu trả lời còn sơ sài thì yêu cầu làm rõ thêm.

Vài mẹo đi kèm:

- Mình thường viết prompt rất dài, "như viết văn": muốn gì thì ghi hết ra.
- Hỏi bằng tiếng Việt thì nhận câu trả lời tiếng Việt. Mình cài sẵn trong phần cá nhân hoá của Perplexity yêu cầu luôn tìm kiếm bằng nguồn tiếng Anh.
- **Chỉ dùng AI để tìm nhanh và so sánh sơ lược.** Khi cần đi sâu, nhất là với các hạn chế của giải pháp, các bạn phải tự mở bài nguồn ra đọc, vì AI có thể sai.

---

## Lỗi thường gặp và mẹo

- **Lỗi CORS khi frontend gọi thẳng LM Studio.** Trình duyệt chặn request sang origin khác. Dán nguyên thông báo lỗi cho agent và để nó thêm proxy, hoặc yêu cầu sinh một backend đứng giữa ngay từ đầu. Khi chỉ thử nghiệm trên máy mình, cách nhanh nhất là bật **Enable CORS** trong cài đặt server của LM Studio.
- **Agent không thấy lỗi trong trình duyệt.** Lỗi hiện ở console hay trên trang thì các bạn phải copy đưa cho nó. Thông báo lỗi của Vite thường kèm sẵn gợi ý cách sửa, cứ dán nguyên văn.
- **Biết nguyên nhân thì nói luôn.** Đừng để agent tự mò: nó sẽ chạy lòng vòng, tốn thời gian và token.
- **Tailwind v3 và v4 lẫn lộn.** Model được train chủ yếu với v3 nên hay cấu hình v4 theo kiểu v3, làm rớt toàn bộ style. Có ba cách: dán link tài liệu cài đặt Tailwind v4 và yêu cầu làm theo đúng link; gắn MCP Context7 để agent tra tài liệu mới; hoặc ghi thẳng Tailwind v3 trong prompt để khớp với kiến thức của model.
- **Trùng port dev server.** Nhiều project cùng chạy sẽ tranh port 5173, hoặc một dev server cũ vẫn chạy ngầm. Tự xử lý bằng lệnh dưới đây, hoặc nhờ agent: "Stop the process on port 5173, then run dev".

  ```bash
  lsof -ti:5173 | xargs kill
  ```

  Lệnh `lsof -ti:5173` in ra PID của tiến trình đang giữ port 5173, `xargs kill` gửi tín hiệu dừng tới PID đó (dùng được trên macOS và Linux). Khi port bị chiếm, Vite tự nhảy sang port kế tiếp như 5174, nên các bạn nhớ nhìn đúng địa chỉ mà terminal in ra; mở nhầm port cũ là xem nhầm app của project khác.

- **Agent sinh từng file thay vì dùng lệnh khởi tạo.** Yêu cầu rõ trong prompt là khởi tạo project bằng CLI, hoặc dán tài liệu khởi tạo vào.
- **Agent hay tự tạo README và file example không cần thiết.** Claude 4 có thói quen này. Thêm một rule (ví dụ rule global của Cursor) yêu cầu không tạo các file đó. Rules sẽ học ở bài sau.
- **Đừng sửa file khi agent đang chạy.** Chờ nó xong lượt rồi mới can thiệp.
- **Bật tự động duyệt lệnh khi demo hoặc thử nghiệm.** Turbo ở Windsurf, auto-approve ở Roo Code, cấp full quyền ở Codex giúp đỡ phải bấm approve liên tục. Chỉ nên bật trong các thư mục demo mới tạo.
- **Luôn có Git và `.gitignore`** trước khi để agent sửa nhiều.
- **Mở conversation mới cho task mới**, kể cả khi context còn rộng, và giữ context đang dùng ở mức khoảng 60% cửa sổ trở xuống.
- **Sau khi xoá file hoặc đổi nhánh trong Cursor, đồng bộ lại index** để agent không làm việc trên source cũ.
- **Chọn model không thinking cho chat cục bộ** nếu máy yếu; model thinking phản hồi rất lâu.
- **Tắt On-demand usage của Cursor** nếu không muốn bị tính tiền vượt gói.
- **Max Mode của Cursor:** thả các giới hạn và có cơ chế tính tiền riêng. Theo trải nghiệm của mình, nó tốn tiền hơn mà chỉ mạnh hơn một chút. (Tính đến 11/2026, tài liệu Cursor ghi Max Mode chỉ còn ở các gói cũ tính theo lượt request.)
- **Tận dụng thời gian chờ.** Trong lúc agent chạy, dùng một AI tìm kiếm để học hoặc khảo sát giải pháp cho việc kế tiếp.

---

## Câu hỏi thường gặp

**Max Mode của Cursor có gì đặc biệt?**
Max Mode thả các giới hạn (ví dụ về context) và tính tiền theo cơ chế riêng. Theo trải nghiệm của mình, nó chủ yếu là tốn tiền hơn, còn sức mạnh chỉ nhỉnh hơn một chút; mình từng tốn khá nhiều cho Max Mode rồi chuyển hẳn sang dùng Claude Code. Về mặt kỹ thuật, tài liệu Cursor mô tả Max Mode là chế độ mở rộng context window của model vượt mức mặc định và tính theo giá API của model cộng 20%, nên nó chỉ đáng tiền khi task thật sự cần context rất lớn. Tính đến 11/2026, Max Mode chỉ còn ở các gói cũ tính theo lượt request.

**Firebase Studio có tương đương Cursor và Windsurf không?**
Theo trải nghiệm của mình năm 2025 thì chưa. Các công cụ hơn kém nhau ở tính agentic. System prompt của Firebase Studio còn yếu và thiên về hệ sinh thái Google, phần code để đáp ứng đúng nhu cầu người dùng chưa tốt. Sản phẩm còn mới nên có thể cải thiện. Tính đến 11/2026, Google đã công bố ngừng Firebase Studio: không tạo được workspace mới từ 22/06/2026 và dịch vụ đóng hẳn ngày 22/03/2027, nên các bạn không nên bắt đầu dự án mới trên đó.

**Vì sao cùng model Claude Sonnet 4 mà kết quả ở các công cụ lại khác nhau?**
Vì mỗi công cụ có workflow và system prompt riêng, được hãng tối ưu cho cả chất lượng lẫn chi phí của hãng. Những thứ này người dùng không nhìn thấy.

**Muốn agent đọc hiểu một tài liệu thì làm thế nào?**
Cứ đưa tài liệu vào: kéo file vào chat hoặc dán link trang document, rồi yêu cầu "follow document này". Ví dụ khi agent không cài được Tailwind v4, chỉ cần dán link trang hướng dẫn cài đặt của Tailwind, agent sẽ đọc và làm đúng từng bước.

**Agent cứ tự tạo README và file example, làm sao tắt?**
Đưa yêu cầu "không tạo các file này" vào rule của công cụ, ví dụ rule global của Cursor, để áp dụng cho mọi conversation.

**Trình duyệt Comet của Perplexity dùng có ổn không?**
Mình mới thử và thấy khá ổn, nhất là cho các tác vụ research có tự động hoá trên trình duyệt. Mình chưa dùng thường xuyên vì chưa quen và ít có nhu cầu loại tác vụ đó. Tháng 9/2025 Comet còn giới hạn người dùng; sau đó Perplexity đã mở miễn phí cho mọi người. Theo trang trợ giúp của Perplexity, Comet không hỗ trợ chính thức Linux; các bạn xem trang trợ giúp để biết tình trạng mới nhất.

**Vì sao app sinh ra có cùng lỗi CORS trên cả ba công cụ?**
Vì lỗi đến từ yêu cầu trong prompt (frontend gọi thẳng LM Studio), không phải từ model hay công cụ. Nhiều người tưởng LM Studio không nhận kết nối trực tiếp từ phía client nên phải đi theo đường server gọi server. Thực ra bên chặn là trình duyệt (cơ chế CORS), và mặc định server của LM Studio không gửi header cho phép. Các bạn xử lý bằng proxy hoặc backend như ở demo 1, hoặc bật **Enable CORS** trong cài đặt server của LM Studio khi chỉ chạy thử trên máy mình.

**Có cần sưu tầm các prompt mẫu không?**
Không cần. Mình tự viết prompt và coi đó là cách luyện tập. Khi cần prompt dài và chi tiết thì nhờ một AI khác viết giúp, rồi đọc và chỉnh lại.

---

## Bài tập thực hành

Các bài tập dùng được với bất kỳ agent nào các bạn đang có (Cursor, Devin Desktop, Cline, Codex CLI, Claude Code...). Làm trong một thư mục mới và `git init` trước khi bắt đầu.

### Bài 1: Dựng app chat và xử lý CORS bằng hai cách

1. Bật server LM Studio, load một model nhỏ không thinking, rồi chạy lệnh `curl` ở [bước 1 của demo 1](#bước-1-bật-lm-studio-thành-server) để chắc server trả lời.
2. Dùng prompt ở bước 3 để agent sinh app chat. Quan sát xem agent chạy lệnh khởi tạo Vite hay viết tay từng file.
3. Chạy app, gửi một tin nhắn, mở console của trình duyệt và chép lại nguyên văn thông báo lỗi CORS.
4. Sửa theo cách thứ nhất: dán lỗi cho agent để nó thêm proxy. Commit.
5. Sửa theo cách thứ hai: hoàn tác thay đổi ở bước 4 bằng Git, bật **Enable CORS** trong LM Studio rồi thử lại.

Hoàn thành khi: app trả lời được ở cả hai cách, và các bạn giải thích được bằng lời của mình vì sao `curl` không bị lỗi còn trình duyệt thì có.

### Bài 2: Cải tiến app, mỗi task một conversation

Lần lượt làm ba việc, mỗi việc trong một conversation mới và commit sau mỗi việc: bật streaming, hiển thị Markdown kèm syntax highlight, hạ `temperature` xuống 0.2 và tăng `max_tokens`. Với mỗi việc, hãy viết prompt mô tả hành vi mong muốn thay vì tên tham số, rồi đọc diff xem agent đã sửa những gì.

Hoàn thành khi: lịch sử Git có ít nhất ba commit tương ứng, và các bạn chỉ ra được dòng code nào bật stream.

### Bài 3: Đọc và tự tính chi phí một request

Mở trang usage của công cụ các bạn dùng (hoặc lệnh `/status` trong Codex CLI) và chọn một request vừa chạy. Ghi lại số token input, output và cache read. Tra bảng giá API của model đó trên trang chính thức rồi tự tính lại chi phí theo cách làm ở mục [Cursor](#cursor).

Hoàn thành khi: các bạn trả lời được hai câu hỏi: cache read chiếm bao nhiêu phần trăm số token, và chiếm bao nhiêu phần trăm số tiền?

### Bài 4: Prompt hai bước và so sánh hai agent

1. Chọn một chủ đề landing page khác spa (quán cà phê, phòng gym, lớp học...). Nhờ một AI chat đóng vai senior prompt engineer viết prompt chi tiết, yêu cầu rõ single page và stack các bạn muốn.
2. Đọc lại, chỉnh những chỗ chưa đúng ý, lưu thành `prompt.md`.
3. Chạy cùng file đó trên hai tổ hợp khác nhau (hai công cụ, hoặc cùng công cụ với hai model), mỗi lượt trong một thư mục riêng.
4. Lập bảng so sánh theo các tiêu chí: agent có dùng lệnh khởi tạo project không, có tự chạy và tự sửa lỗi không, số token đã dùng, nội dung có bám chủ đề không, ảnh có hiển thị không, có hover và animation không.

Hoàn thành khi: có bảng so sánh với ít nhất năm tiêu chí và một nhận xét về tính agentic của từng tổ hợp.

### Bài 5: Chẩn đoán cấu hình Tailwind

Trong một project vừa sinh ở bài 4, hãy kiểm tra: `package.json` đang cài Tailwind bản mấy, project có `tailwind.config.js` không, và file CSS chính đang dùng `@import "tailwindcss";` hay ba dòng `@tailwind`. Đối chiếu với bảng ở mục [Tailwind v3 và v4 khác nhau ở đâu](#tailwind-v3-và-v4-khác-nhau-ở-đâu). Nếu cấu hình lệch phiên bản, hãy mở conversation mới, dán link trang cài đặt Tailwind với Vite và yêu cầu agent làm theo đúng tài liệu.

Hoàn thành khi: các bạn nói được project đang theo kiểu v3 hay v4 và trang hiển thị đúng style.

---

## Tóm tắt

- **Agent** giúp các bạn thôi phải chép code bằng tay: nó tự tạo file, chạy lệnh, đọc lỗi và sửa. Các bạn chuyển sang vai trò duyệt và định hướng.
- **Ba nhóm công cụ:** editor tích hợp (Cursor, Windsurf), extension dùng API key (Roo Code với OpenRouter), và CLI (Codex CLI, Claude Code, Gemini CLI).
- **Cách tính phí năm 2025:** Cursor tính theo token trừ vào hạn mức 20 USD; Windsurf tính 500 credit với hệ số theo model; Roo Code trả theo token cho nhà cung cấp; các CLI dùng theo subscription sẵn có, Gemini CLI miễn phí trong hạn mức. Đến 11/2026 phần lớn các con số này đã đổi (Cursor có bảng giá mới, Windsurf thành Devin Desktop và bỏ credit, Roo Code ngừng hoạt động, Gemini CLI nhường chỗ cho Antigravity CLI), nên luôn xem trang giá chính thức trước khi mua.
- **Cùng model, khác agent thì khác kết quả**, vì workflow và system prompt ẩn của từng hãng. Muốn đánh giá đúng một model, hãy dùng nó trên công cụ chính chủ.
- **Vòng lặp agent** gửi lại system prompt và lịch sử ở mỗi bước, nên **prompt caching** quyết định phần lớn chi phí. Code bằng AI có tỉ lệ cache hit cao. Khi tự viết system prompt, để phần thay đổi ở cuối.
- **Demo 1:** bật server LM Studio (`localhost:1234`, OpenAI-compatible), viết prompt nêu rõ stack, để agent sinh app chat, rồi xử lý CORS (proxy, backend, hoặc bật Enable CORS trong LM Studio), bật stream, thêm Markdown và highlight.
- **Demo 2:** nhờ Perplexity đóng vai senior prompt engineer viết prompt chi tiết, chỉnh stack, lưu thành `prompt.md`, kéo vào agent và yêu cầu implement.
- **Tính agentic** khác nhau rõ giữa các tổ hợp model và công cụ: Claude 4 Sonnet tự chạy build và run để kiểm tra, còn GPT-5 trong Cursor và Codex trong demo thì cần nhắc.
- **Thói quen nền tảng:** dùng Git, mở conversation mới cho task mới, giữ context dưới khoảng 60%, đồng bộ index của Cursor sau khi đổi source, đưa link tài liệu khi model không biết thư viện mới, và nói thẳng nguyên nhân lỗi nếu mình đã biết.
- **Prompt mơ hồ cho kết quả mơ hồ.** "Make the UI more fancy and modern" là ví dụ prompt tệ; hãy mô tả cụ thể điều mình muốn.
- **AI để tìm nhanh, người để đọc sâu.** Dùng Perplexity khảo sát và so sánh giải pháp, nhưng các quyết định quan trọng phải tự đọc nguồn.
- Bài sau đi vào **context** của dự án và cách quản lý nó.

---

[← Bài trước](01-llm-va-prompting-co-ban.md) · [Mục lục](README.md) · [Bài tiếp →](03-context-co-ban-cho-du-an.md)
