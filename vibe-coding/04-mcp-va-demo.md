# Bài 4: MCP — nối AI coding agent với tài liệu, database và công cụ bên ngoài

[← Bài trước](03-context-co-ban-cho-du-an.md) · [Mục lục](README.md) · [Bài tiếp →](05-rules-n8n-va-rag.md)

Thư viện và framework cập nhật liên tục, còn kiến thức của model thì dừng ở thời điểm nó được huấn luyện. Vì vậy, nếu không có cách đưa tài liệu mới vào đúng lúc, AI coding agent sẽ khá "đơ": nó sinh ra project dùng phiên bản mới nhưng lại cài đặt theo cách của phiên bản cũ, rồi làm hỏng luôn những phần đang chạy. Bài này giới thiệu **MCP (Model Context Protocol)**: nó là gì, vì sao phải ra đời, cách cài một MCP server vào Cursor, cách nhờ AI viết một MCP server của riêng các bạn, và quan trọng nhất là cách dùng MCP mà không làm loãng context. Bài nối tiếp phần tối ưu context cơ bản của bài trước, vì suy cho cùng MCP cũng là một cách cung cấp context cho model.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Vấn đề: AI không biết phiên bản mới của thư viện](#vấn-đề-ai-không-biết-phiên-bản-mới-của-thư-viện)
- [Cách cũ: add Docs vào Cursor](#cách-cũ-add-docs-vào-cursor)
- [MCP là gì và vì sao nó ra đời](#mcp-là-gì-và-vì-sao-nó-ra-đời)
- [Cài MCP server đầu tiên: Context7 trong Cursor](#cài-mcp-server-đầu-tiên-context7-trong-cursor)
- [Bên trong một MCP server: tool và description](#bên-trong-một-mcp-server-tool-và-description)
- [Demo 1: dùng Context7 để sinh code theo tài liệu mới](#demo-1-dùng-context7-để-sinh-code-theo-tài-liệu-mới)
- [Demo 2: nhờ AI viết một MCP server cho MySQL](#demo-2-nhờ-ai-viết-một-mcp-server-cho-mysql)
- [Demo 3: dùng MCP database trong công việc hằng ngày](#demo-3-dùng-mcp-database-trong-công-việc-hằng-ngày)
- [Hệ sinh thái MCP và những server đáng biết](#hệ-sinh-thái-mcp-và-những-server-đáng-biết)
- [Demo 4: Task Master qua MCP](#demo-4-task-master-qua-mcp)
- [Quy trình thiết kế database với Perplexity và Claude](#quy-trình-thiết-kế-database-với-perplexity-và-claude)
- [Cài MCP cho Claude Desktop](#cài-mcp-cho-claude-desktop)
- [Nguyên tắc an toàn và tiết kiệm context](#nguyên-tắc-an-toàn-và-tiết-kiệm-context)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu MCP là gì, gồm MCP server và MCP client, và vì sao cần một giao thức chuẩn thay cho việc tự mô tả API trong prompt.
- Cài được một MCP server vào Cursor bằng file `mcp.json`, phân biệt cấu hình global và cấu hình theo project.
- Biết phần description của mỗi tool trong MCP server luôn chiếm context, từ đó biết bật và tắt MCP đúng lúc.
- Dùng được Context7 để AI lấy tài liệu mới nhất của thư viện trước khi sinh code.
- Nhờ AI sinh được một MCP server đơn giản (ví dụ kết nối MySQL), build, đăng ký và chạy thử.
- Biết một số MCP server phổ biến (Context7, MCP database, Browser Tools, Sequential Thinking, Task Master) và loại nào thật sự đáng dùng trong thực tế.
- Nắm các nguyên tắc an toàn khi dùng MCP: API key, quyền database, mã nguồn của server lạ.

## Chuẩn bị

- Nội dung của [Bài 3](03-context-co-ban-cho-du-an.md) về context và cách giữ context gọn.
- Cursor (Windsurf cũng có các chức năng tương đương, vị trí menu có thể khác một chút).
- Node.js và một package manager (`npm` hoặc `pnpm`) để chạy các MCP server viết bằng TypeScript.
- Một tài khoản Context7 để tạo API key. Việc đăng ký không cần thẻ thanh toán.
- Nếu muốn làm lại demo database: một MySQL chạy ở máy cá nhân, chỉ chứa dữ liệu thử nghiệm.
- Nếu muốn thử Task Master: một API key của nhà cung cấp model mà Task Master hỗ trợ (demo trong bài dùng Anthropic), có sẵn một ít credit. Phần này tốn tiền và không bắt buộc.

---

## Vấn đề: AI không biết phiên bản mới của thư viện

Ví dụ điển hình ở các bài trước là **Tailwind CSS v4**. Khi các bạn yêu cầu AI sinh một project dùng Tailwind bản mới nhất, nó tạo ra project với Tailwind v4 nhưng lại không biết cách cài và cách dùng của bản này. Kết quả là nó làm sai, rồi trong lúc cố sửa thì làm hỏng luôn các phần khác của project.

Có hai hướng xử lý:

1. Đưa tài liệu của thư viện vào editor bằng chức năng add Docs (cách cũ).
2. Cài một MCP server chuyên cung cấp tài liệu, ví dụ Context7 (cách đang dùng).

Bài này đi qua cả hai để các bạn thấy vì sao cách thứ nhất không còn hiệu quả.

---

## Cách cũ: add Docs vào Cursor

Cursor và Windsurf đều có chức năng index tài liệu. Mỗi công cụ đặt ở vị trí hơi khác nhau, nhưng về cơ bản đều có.

Các bước trong Cursor:

1. Mở **Cursor Settings**, vào phần **Indexing & Docs**.
2. Ở mục Docs, bấm **Add Doc** và dán đường dẫn trang tài liệu, ví dụ trang hướng dẫn của Tailwind CSS.
3. Đặt tên cho dễ nhớ rồi xác nhận. Trong lúc Cursor đọc và index, dấu trạng thái có màu vàng; khi chuyển sang xanh là xong. Cursor index cả các trang con được liên kết từ trang đó, ví dụ các trang hướng dẫn cài cho từng framework.

Việc này tương tự như các bạn đang bỏ tài liệu vào cho AI, không có gì hơn.

Prompt mẫu để thử:

```text
Create a todo list app with React, Vite and Tailwind CSS latest.
Follow the document to setup.
Generate code in the todo-app folder.
```

Trong prompt, các bạn gắn tài liệu vừa add và yêu cầu rõ "follow the document" để buộc AI làm theo. Trước khi chạy, các bạn xoá context cũ và dặn AI không đọc các file khác trong project, để tài liệu không liên quan không lọt vào context.

**Kết quả: vẫn lỗi.** Dù đã add doc, AI vẫn chạy câu lệnh cài Tailwind theo kiểu cũ và project không chạy được. Các bạn nhận ra lỗi ngay từ lúc thấy câu lệnh cài đặt, vì đúng ra nó phải chạy đúng câu lệnh trong tài liệu và sửa đúng file cấu hình mà tài liệu yêu cầu.

Theo kinh nghiệm của mình với Cursor năm 2025 (quan sát khi dùng, không phải kết quả đo đạc):

- Cách add Docs đã lỗi thời. Phần lớn thời gian AI không tự load tài liệu đó lên, lúc được lúc không.
- Khi AI đọc một trang web theo kiểu này, nó lấy HTML, vừa dài vừa tốn token một cách không cần thiết.

> **Lưu ý:** Nhận xét này về sau được chính phía Cursor xác nhận một phần. Trong một chủ đề năm 2026 trên diễn đàn Cursor, nhân viên Cursor cho biết `@Docs` đã lâu không còn là mảng được đầu tư, tính năng chỉ còn mở được từ cửa sổ Editor chứ không phải cửa sổ Agent, và cách nên làm là dán thẳng đoạn tài liệu liên quan hoặc đưa link vào chat. Vị trí menu trên bản các bạn đang dùng có thể khác mô tả ở trên. Nguồn: [diễn đàn Cursor](https://forum.cursor.com/t/indexing-docs-missing/162796/5).

Sau khi thử xong, các bạn gỡ doc ra. Lưu ý là Cursor xoá ngay mà không hỏi lại, nên các bạn cẩn thận kẻo lỡ tay xoá tài liệu đang cần. Sau khi xoá file hoặc thư mục demo khỏi project, các bạn cũng nên bấm nút sync index bằng tay trong phần Indexing để Cursor biết các file đó không còn nữa.

---

## MCP là gì và vì sao nó ra đời

### Agent gồm những gì

Một agent cần ba thành phần:

- **Model**: một LLM, thường chạy ở xa (remote).
- **Memory**: nơi quản lý lịch sử làm việc, ví dụ lấy lại khoảng 10 đoạn chat gần nhất, hoặc lưu ở đâu đó để load lại. Phần này gắn chặt với thứ chúng ta gọi là context.
- **Tool**: các công cụ để agent hành động. Agent đời đầu chỉ có các công cụ cài sẵn như thêm, xoá, sửa file, và chúng chạy ở phía client.

### Trước khi có MCP: tự viết tool gọi API

Giả sử các bạn có một API thời tiết: truyền `location` vào thì nhận được tình trạng thời tiết. Không cần MCP, các bạn vẫn cho agent dùng được API này: viết một tool làm HTTP client, rồi mô tả cho agent biết API nhận method gì và tham số nào. Việc này bình thường với dân lập trình, tức những người đang dùng Cursor hay Windsurf, đang tự code agent bằng Python, hoặc đang kéo thả trên các môi trường như n8n.

Nếu không viết tool, các bạn phải ghi thẳng vào prompt, kiểu "muốn lấy thông tin thời tiết thì gọi URL này, method GET, tham số là location". Cách nào cũng vướng các vấn đề sau:

| Vấn đề | Giải thích |
|---|---|
| Không có chuẩn | Mỗi người viết tool và mô tả API một kiểu, ai muốn ghi sao thì ghi. |
| Không hợp với cách LLM hoạt động | Tool tự viết thường không hỗ trợ những thứ agent cần, ví dụ trả kết quả theo kiểu stream. |
| Khó bảo vệ API key | API key phải nằm ở phía tool của agent, rất khó che. |
| Không dùng được cho chatbot | Các ứng dụng chat như Gemini, Claude, ChatGPT không phải môi trường lập trình, người dùng không có chỗ nào để tự viết tool. |

### MCP server và MCP client

Giải pháp là một **protocol**, tức một giao thức chung, để agent dùng các API dễ hơn, thân thiện hơn và không bị giới hạn theo từng môi trường.

Các API vẫn nằm nguyên chỗ cũ. Chúng ta đặt một lớp ngay phía trước chúng, gọi là **MCP server**. Phía agent có **MCP client** kết nối tới server đó.

```mermaid
flowchart LR
    subgraph AGENT["AI agent (Cursor, Claude Desktop...)"]
        M["Model (LLM)"]
        MEM["Memory / context"]
        BT["Tool cài sẵn: thêm, xoá, sửa file"]
        C["MCP client"]
    end
    C <-->|"kết nối stateful (stdio hoặc SSE)"| S["MCP server"]
    S --> A1["API thời tiết"]
    S --> A2["API đơn hàng"]
    S --> A3["Database"]
```

MCP server có hai nhiệm vụ chính:

1. **Che chắn cho các API phía sau.** Agent không gọi thẳng API.
2. **Thiết lập một kết nối stateful với MCP client.** Một khi đã thiết lập, kết nối được giữ nguyên chứ không ngắt. Ngược lại, tool gọi API qua HTTP request là stateless: chạy xong là ngắt, lần sau lại gọi lại.

MCP client về bản chất không khác mấy một HTTP client. Điểm khác là kết nối được giữ, nhờ đó MCP server có thể hoạt động giống cách các LLM hoạt động, ví dụ stream kết quả về dần thay vì bắt agent chờ đến khi xong hết.

Có hai dạng kết nối các bạn sẽ gặp:

| Dạng | Mô tả | Khi nào gặp |
|---|---|---|
| **SSE** (Server-Sent Events) | Kết nối mở và giữ qua HTTP, server đẩy dữ liệu về theo kiểu stream. | MCP server chạy từ xa qua mạng. |
| **stdio** (standard I/O) | Client khởi chạy server như một tiến trình con ở máy cá nhân; hai bên trao đổi các message JSON-RPC, mỗi message một dòng, qua stdin và stdout cho tới khi client tắt server. | MCP server chạy local, ví dụ server các bạn tự viết. |

Có ba điểm hay bị hiểu sai về hai dạng này:

- **stdio cũng là kết nối được giữ suốt phiên**, không phải gọi xong là ngắt. Tiến trình server chạy liên tục và nhận message cho tới khi client tắt nó.
- **MCP server không stream token như LLM.** Thứ được gửi dần về là các thông báo gắn với một request, ví dụ tiến độ của một tool chạy lâu, rồi mới tới kết quả cuối.
- **Kiểu HTTP+SSE đã bị đặc tả đánh dấu deprecated** từ bản 2025-03-26 và được thay bằng **Streamable HTTP**. Trong năm 2025 nhiều server và client vẫn còn dùng SSE nên các bạn vẫn gặp tên này trong tài liệu và trong giao diện của editor.

> **Lưu ý:** Tính đến tháng 11/2026, bản đặc tả hiện hành là 2026-07-28, với hai transport chuẩn là **stdio** và **Streamable HTTP**. Ở Streamable HTTP, mỗi message là một HTTP POST tới một endpoint duy nhất (ví dụ `https://example.com/mcp`); server trả lời bằng một JSON object, hoặc bằng một luồng SSE gắn với đúng request đó. HTTP+SSE kiểu cũ nằm trong nhóm Deprecated và có thể bị gỡ ở bản sau.
>
> Thay đổi lớn hơn: bản 2026-07-28 làm cho giao thức trở thành **stateless**. Bước bắt tay `initialize` và session ở tầng giao thức (header `Mcp-Session-Id`) bị bỏ; mỗi request tự mang phiên bản giao thức và capability của client. Vì vậy mô tả "kết nối stateful" trong bài chỉ đúng với các bản đặc tả từ 2025-11-25 trở về trước. Ý chính vẫn giữ nguyên: MCP là một chuẩn chung để ứng dụng AI nào cũng gọi được tool theo cùng một cách.
>
> Với server chạy từ xa, đặc tả quy định việc xác thực theo OAuth 2.1, trong đó MCP server đóng vai resource server. Server stdio không dùng luồng này mà lấy credential từ biến môi trường. Cursor hiện hỗ trợ cả stdio, SSE và Streamable HTTP, và tự lo bước đăng nhập OAuth cho server cần xác thực. Nguồn: [transport](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports), [changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog), [authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), [tài liệu MCP của Cursor](https://cursor.com/docs/context/mcp).

### Ý nghĩa của cái tên

MCP là viết tắt của **Model Context Protocol**: một giao thức để cung cấp context cho model. Đây cũng là lý do MCP liên quan trực tiếp đến chủ đề quản lý context của khoá học.

Hai hệ quả thực tế:

- **API key nằm ở phần cấu hình của MCP client**, trong một file JSON riêng, chứ không nằm trong prompt.
- **Vì đã là chuẩn, mọi loại ứng dụng AI đều dùng được**, kể cả các chatbot trước đây không có cách nào gắn tool. Chỉ cần khai báo một file JSON giống hệt file các bạn sắp tạo cho Cursor.

Một lưu ý cho cân bằng: việc MCP server "che" API key chỉ là tương đối. Với server chạy local, key vẫn nằm dạng chữ thường trong file cấu hình trên máy các bạn, nên các bạn vẫn phải tự giữ file đó (xem phần [Che API key khỏi AI](#che-api-key-khỏi-ai)). Điểm lợi thật sự là key không đi vào prompt và model không cần biết key để gọi tool.

Nếu chỉ cần gọi một API theo cách thông thường thì các bạn vẫn gọi được mà không cần MCP. MCP có giá trị ở chỗ chuẩn hoá. Các trường hợp khác của giao thức, các bạn xem ở tài liệu gốc của MCP; bài này chỉ tập trung vào ứng dụng và lý do ra đời.

---

## Cài MCP server đầu tiên: Context7 trong Cursor

### Context7 là gì

**Context7** là dịch vụ cung cấp tài liệu của các thư viện ở dạng rất vắn tắt để AI implement cho chính xác. Trên trang của Context7, các bạn gõ tên thư viện (Next.js, shadcn, Tailwind CSS...) là thấy bộ tài liệu tương ứng với phiên bản mới.

Khác biệt so với việc quăng cả trang web vào AI:

- Nội dung là **Markdown**, không phải HTML.
- Mỗi mục rất **ngắn**: ví dụ một đoạn chỉ gồm các bước cài Tailwind v4, lấy từ nguồn nào và câu lệnh để chạy. AI chỉ cần làm đúng theo đó, không mất thời gian quét qua cả đống tài liệu.

### Global hay theo project

Trong Cursor Settings có một mục riêng cho MCP. Trước đây Cursor có giao diện để thêm MCP, từ năm 2025 thì việc thêm được làm qua file cấu hình.

| Cách | File cấu hình | Phạm vi |
|---|---|---|
| Bấm nút thêm MCP trong Cursor Settings | File `~/.cursor/mcp.json`, nằm trong thư mục home của người dùng, ngoài mọi project (trên Windows là `%USERPROFILE%\.cursor\mcp.json`) | **Global**: project nào cũng thấy |
| Tự tạo file trong project | `.cursor/mcp.json` trong thư mục project | Chỉ project đó |

Mình thường cấu hình theo từng project để MCP đi theo project. Những server dùng thường xuyên như Context7 thì để global cũng ổn.

Tên và vị trí menu MCP trong Cursor đổi theo phiên bản. Tính đến tháng 11/2026, tài liệu của Cursor mô tả việc bật, tắt server ở mục **Customize** trên sidebar, còn tài liệu của Context7 ghi đường dẫn Cursor Settings → Tools & MCP → New MCP Server. Hai đường dẫn file ở bảng trên thì không đổi.

### Các bước cài

1. Trong thư mục project, tạo thư mục `.cursor`, bên trong tạo file `mcp.json`. Đây là nơi đăng ký các MCP server.
2. Vào trang Context7, bấm nút **MCP Server** để sang trang GitHub của dự án. Ở đó có phần hướng dẫn "Install in Cursor", kèm cả nút cài nhanh.
3. Copy đoạn cấu hình trong phần hướng dẫn và dán vào `.cursor/mcp.json`. Các bạn cũng có thể bấm nút cài nhanh, nhưng khi đó cấu hình sẽ vào file global.
4. Khi Cursor hỏi có enable server mới không, các bạn có thể chọn skip rồi bật sau trong Settings.
5. Từ năm 2025, Context7 dùng API key. Các bạn đăng ký tài khoản trên trang Context7, tạo một API key và điền vào đúng chỗ dành cho key trong đoạn cấu hình.
6. Quay lại màn hình MCP trong Cursor Settings và gạt công tắc bật server. Cursor kết nối và liệt kê các tool của server. Context7 có hai tool.

File `mcp.json` là một object, trong đó mỗi server là một cặp key–value: key là tên server do các bạn đặt, value là cách chạy hoặc cách kết nối tới server đó. Muốn thêm server thứ hai, các bạn thêm một cặp nữa vào trong `mcpServers`.

Dưới đây là hai cách khai báo theo tài liệu của Context7 tính đến tháng 11/2026; các bạn chọn một trong hai và thay `YOUR_API_KEY` bằng key của mình. Vì cấu hình có thể đổi theo thời gian, hãy đối chiếu với [trang hướng dẫn của Context7](https://context7.com/docs/resources/all-clients) trước khi dùng.

Cách 1, kết nối tới server chạy từ xa của Context7 (không cần cài gì trên máy):

```json
{
  "mcpServers": {
    "context7": {
      "url": "https://mcp.context7.com/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_API_KEY"
      }
    }
  }
}
```

Cách 2, chạy server ngay trên máy bằng `npx` (kiểu stdio, cần Node.js):

```json
{
  "mcpServers": {
    "context7": {
      "command": "npx",
      "args": ["-y", "@upstash/context7-mcp", "--api-key", "YOUR_API_KEY"]
    }
  }
}
```

> **Lưu ý:** Tính đến tháng 11/2026, Context7 có gói Free (giới hạn 1.000 lượt gọi mỗi tháng) và gói Pro giá 10 USD cho mỗi người dùng mỗi tháng. README của dự án ghi API key là "recommended" để có giới hạn gọi cao hơn. Ngoài MCP, Context7 còn có chế độ CLI kèm skill, cài bằng `npx ctx7 setup` (cần Node.js 22.13 trở lên): agent lấy tài liệu qua lệnh `ctx7` và không cần MCP server. Giá và giới hạn thay đổi thường xuyên, các bạn xem [trang plans](https://context7.com/plans) và [README](https://github.com/upstash/context7) để biết con số hiện hành.

### Che API key khỏi AI

Một số MCP dùng API key nhạy cảm. Nếu các bạn sợ lộ key hoặc sợ AI đọc được key, hãy thêm file cấu hình vào `.cursorignore`:

```text
.cursor/mcp.json
```

Ngay lập tức file sẽ có một dấu hiệu riêng trong cây thư mục, và các chức năng AI của Cursor bị vô hiệu với file này. Đây là điểm khá quan trọng, các bạn đừng bỏ qua khi file cấu hình có key thật.

`.cursorignore` không phải lớp bảo vệ tuyệt đối. Tài liệu của Cursor ghi rõ: file bị ignore được chặn khỏi Agent, Tab và các tham chiếu bằng `@`, nhưng terminal và các tool của MCP server mà Agent dùng thì không bị chặn, và Cursor không bảo đảm chặn hoàn toàn. Nói cách khác, agent vẫn có thể chạy một lệnh như `cat .cursor/mcp.json` trong terminal nếu các bạn cho phép.

Cách chắc hơn là không ghi key vào file. Cursor hỗ trợ nội suy biến môi trường trong `mcp.json` bằng cú pháp `${env:TÊN_BIẾN}` (dùng được trong `command`, `args`, `env`, `url` và `headers`). Các bạn đặt key trong biến môi trường của shell rồi tham chiếu tới nó:

```json
{
  "mcpServers": {
    "context7": {
      "url": "https://mcp.context7.com/mcp",
      "headers": {
        "Authorization": "Bearer ${env:CONTEXT7_API_KEY}"
      }
    }
  }
}
```

Khi đó file cấu hình không còn chứa bí mật và có thể commit cùng project. Với server stdio, Cursor còn có trường `envFile` để nạp biến từ một file `.env`. Nguồn: [ignore files](https://cursor.com/docs/context/ignore-files), [tài liệu MCP của Cursor](https://cursor.com/docs/context/mcp).

### Mỗi tool được bật đều chiếm context

Khi các bạn rê chuột vào từng tool trong màn hình MCP, Cursor hiện một đoạn văn bản dài mô tả tool. **Các đoạn mô tả này đi vào context.** Với Cursor năm 2025 và nhiều client khác, một khi server được bật, mỗi lần các bạn gửi prompt, phần mô tả của mọi tool được tự động đẩy kèm lên để model biết có công cụ nào và dùng thế nào.

Vì vậy, khi không cần dùng, các bạn không cần xoá cấu hình mà chỉ cần **gạt công tắc tắt đi**. Không phải lúc nào chúng ta cũng dùng đến MCP đó.

> **Lưu ý:** Từ đầu năm 2026, Cursor đã đổi cơ chế này. Theo bài "Dynamic context discovery" trên blog Cursor (06/01/2026), Cursor đồng bộ phần mô tả tool của MCP ra một thư mục; agent chỉ nhận sẵn một phần nhỏ, chủ yếu là tên tool, và tự tra mô tả đầy đủ khi cần. Trong thử nghiệm A/B của Cursor, cách này giảm 46,9% tổng số token ở những lượt chạy có gọi MCP tool. Nguyên tắc "bật khi cần, tắt khi xong" vẫn đáng giữ: tên tool vẫn chiếm chỗ, model vẫn có thể gọi nhầm tool không liên quan, và không phải client nào cũng tải mô tả theo kiểu này. Nguồn: [blog Cursor](https://cursor.com/blog/dynamic-context-discovery).

---

## Bên trong một MCP server: tool và description

Mã nguồn của Context7 công khai trên GitHub, các bạn có thể mở file index của nó để xem một MCP server đăng ký tool như thế nào. Ở đó có lời gọi `server.registerTool` cho từng tool, gồm các phần:

| Thành phần | Vai trò |
|---|---|
| Tên tool | Ví dụ `resolve-library-id`. |
| `title` | Tiêu đề ngắn. |
| `description` | Một khối văn bản dài, thực chất là một **system prompt**: giải thích tool làm gì, dùng thế nào, các rule và instruction, quy trình chọn kết quả theo từng bước, và format trả về. Tất cả viết bằng ngôn ngữ tự nhiên, dành cho AI đọc. |
| Input schema | Khai báo tham số bằng thư viện **Zod**. Ví dụ `libraryName` là một string, kèm phần mô tả của tham số. |

Đoạn văn bản các bạn thấy khi rê chuột vào tool trong Cursor chính là khối description này. Dòng "Parameters" gần cuối, có tên tham số và mô tả, là phần được sinh ra từ khai báo Zod.

Tool thứ hai của Context7 là `get-library-docs`, cũng được đăng ký theo cách tương tự.

> **Lưu ý:** Tính đến tháng 11/2026, Context7 đã đổi bộ tool. Theo README hiện hành, `resolve-library-id` nhận hai tham số bắt buộc là `query` (câu hỏi hoặc việc cần làm, dùng để xếp hạng kết quả) và `libraryName`. Tool `get-library-docs` được thay bằng `query-docs`, với `libraryId` và `query` là bắt buộc, `language` là tuỳ chọn. Nếu trên máy các bạn tên tool và tham số khác với mô tả trong bài thì đó là lý do. Cách một tool được đăng ký (tên, description, input schema) thì không đổi. Nguồn: [README của Context7](https://github.com/upstash/context7).

Từ đây rút ra hai ý:

- **Chất lượng của một MCP server phụ thuộc nhiều vào phần description.** Các server tốt thường viết phần này rất kỹ để AI hiểu khi nào cần dùng tool và dùng như thế nào.
- **Hầu hết model đều hiểu được**, trừ khi model không có khả năng gọi tool hoặc quá yếu.

Với tool đơn giản, description có thể rất ngắn. Với tool mà model không tự đoán được cách dùng, như của Context7, phải mô tả kỹ từng bước thì model mới làm đúng.

---

## Demo 1: dùng Context7 để sinh code theo tài liệu mới

Làm lại đúng bài toán todo app ở trên, lần này qua MCP.

1. Mở một tab chat mới, xoá hết context cũ.
2. Dán lại prompt cũ, bỏ phần "follow the document", thêm yêu cầu dùng Context7:

```text
Use context7 MCP.
Create a todo list app with React, Vite and Tailwind CSS latest.
Generate code in the todo-app folder. Use pnpm.
```

Các bạn có thể đảo câu thành "Use context7 to ..." cũng được. Dòng "Use pnpm" chỉ cần khi các bạn dùng `pnpm` thay cho `npm`; nếu không thì bỏ đi.

3. Nếu đã bật chế độ tự chấp nhận, agent gọi tool luôn. Nếu chưa, nó sẽ xin quyền trước mỗi lần gọi.

Trình tự agent thực hiện:

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant A as Agent trong Cursor
    participant C as Context7 MCP server
    U->>A: Prompt có "use context7"
    A->>C: resolve-library-id (React, Vite, Tailwind CSS)
    C-->>A: Danh sách thư viện kèm library ID
    A->>C: get-library-docs (ID, topic, giới hạn token)
    C-->>A: Tài liệu Markdown rút gọn
    A->>U: Sinh code và chạy lệnh theo tài liệu
```

- Agent gọi `resolve-library-id` ba lần, mỗi lần cho một thư viện có trong prompt, để biết library ID.
- Sau đó nó cầm ba ID đó gọi `get-library-docs`. Trong lời gọi có tham số `topic` (ví dụ với React là hooks, `useState`, `useEffect`; với Vite là phần setup và config cho React) và giới hạn số token trả về, trong demo là 2000 token cho mỗi lần.
- Kết quả trả về là Markdown, không phải HTML, nên gọn.

**Về lượng token:** theo quan sát trong demo, mỗi thư viện tốn khoảng hơn 1000 token. Các bạn có thể đặt một rule giới hạn mỗi lần lấy khoảng 500 token vì phần cài đặt thường không dài; nếu sợ thiếu thì tăng lên vài nghìn.

> **Lưu ý:** Tính đến tháng 11/2026, tool `query-docs` không còn tham số giới hạn token, nên rule kiểu "mỗi lần lấy 500 token" không còn chỗ áp dụng. Thay vào đó, các bạn kiểm soát lượng tài liệu bằng cách hỏi thật cụ thể (tham số `query`), ví dụ "cài Tailwind CSS v4 cho Vite" thay vì chỉ "Tailwind". Nếu không muốn gõ "use context7" ở mỗi prompt, README của Context7 gợi ý thêm một rule vào editor: "Always use Context7 when I need library/API documentation, code generation, setup or configuration steps without me having to explicitly ask."

**Kết quả:** lần chạy đầu, giao diện vẫn chưa lên đúng. Lý do là dù tài liệu đã có trong context, kiến thức cũ của model vẫn được ưu tiên hơn. Cách xử lý là yêu cầu nó sửa lại theo đúng tài liệu của Context7. Sau bước này todo app chạy được.

Nếu các bạn muốn AI implement theo tài liệu mới nhất của thư viện, Context7 là lựa chọn ổn hơn hẳn cách add Docs.

---

## Demo 2: nhờ AI viết một MCP server cho MySQL

Lập trình một MCP server chạy thật không khó. Các bạn cần tài liệu của MCP SDK; bài này dùng **TypeScript SDK**. Trong demo này chúng ta không tự code mà để AI sinh code.

### Bước 1: viết yêu cầu vào một file

Prompt hơi dài nên các bạn tạo một file Markdown riêng trong project để chứa nó. Nếu lười, các bạn có thể nhờ AI viết luôn file này. Ví dụ:

```text
Generate MySQL MCP server in TypeScript. It has the following tools:
- List tables in database
- Show table schema
- Execute a SQL statement

MCP server name: mysql-200lab
```

Hai chi tiết nên ghi ngay từ đầu, vì thiếu chúng thì lần chạy thử đầu tiên dễ ra kết quả không như ý:

- **Ghi rõ stack** ("in TypeScript"), nếu không AI có thể chọn stack khác.
- **Đặt tên server cho dễ phân biệt**, vì có thể các bạn đã có sẵn một MCP MySQL khác.

### Bước 2: cho agent implement với Context7

Mở tab mới, chọn model Claude Sonnet 4 (model mình dùng cho demo này, năm 2025), gắn file yêu cầu và gõ:

```text
Use context7 to implement.
```

Agent sẽ tra Context7 để tìm Model Context Protocol, lấy tài liệu của TypeScript SDK (trong demo là khoảng 4000 token cho lần lấy này) rồi sinh code.

Các bạn nên để ý con số token mỗi lần MCP trả kết quả. Mỗi lần nó đổ tài liệu về, context tăng rất nhanh.

### Phương án dự phòng: Repomix

Nếu cả add Docs lẫn Context7 đều không cho kết quả ổn, các bạn có thể đưa cho AI một repository mẫu, ví dụ repo của MCP SDK hoặc một MCP server có sẵn mà các bạn muốn lấy làm mẫu. Công cụ mình hay dùng là **Repomix**:

1. Dán đường dẫn repository vào Repomix.
2. Chọn output dạng Markdown, bật tuỳ chọn bỏ comment trong code.
3. Dùng ô ignore hoặc exclude để loại những thứ không cần, ví dụ README và các file `.md` (vì đây thường là phần dài nhất), và ô include nếu chỉ muốn lấy một phần.
4. Repomix xuất ra một file duy nhất chứa cả repository. Các bạn bỏ file này vào context.

File này có thể rất lớn. Trong demo, một repo cho ra khoảng 117.000 token, và trong đó còn lẫn cả các bản README dịch sang nhiều thứ tiếng do quên loại ra. Cách này "mềm" hơn việc quăng nguyên một đường link cho AI. Mình từng dùng cách này nhiều, nhưng từ khi có Context7 thì không làm nữa.

Repomix cũng có bản dòng lệnh với các tuỳ chọn tương ứng. Ví dụ đóng gói một repo trên GitHub thành Markdown, bỏ comment và bỏ mọi file `.md`:

```bash
npx repomix --remote <user>/<repo> --style markdown --remove-comments --ignore "**/*.md"
```

Repomix báo số token của từng file và của cả repo, các bạn nên nhìn con số này trước khi đưa file vào context. Nếu vẫn quá lớn, thêm `--include` để chỉ lấy một phần (ví dụ `--include "src/**/*.ts"`) hoặc `--compress` để rút gọn code.

### Bước 3: đọc code được sinh ra

Agent tạo một thư mục riêng cho server. Bên trong các bạn sẽ thấy:

- Phần import từ thư viện Model Context Protocol SDK.
- Các lời gọi đăng ký tool:
  - Tool liệt kê bảng: title kiểu "List Database Tables", description một câu ngắn, không có tham số, bên trong chạy câu lệnh liệt kê bảng.
  - Tool lấy schema của một bảng.
  - Tool thực thi một câu SQL bất kỳ.
- Phần kết nối database dùng thư viện `mysql2/promise`.

Với tool thực thi SQL, câu SQL cụ thể là do model tự suy luận rồi truyền vào. Vì việc này model đã rành nên description rất ngắn. Điều đó khác với Context7, nơi phải mô tả từng bước thì model mới biết gọi.

Để các bạn dễ đối chiếu với code mà agent sinh ra, đây là khung tối thiểu của một MCP server chạy stdio, lấy từ README của TypeScript SDK (bản v2): tạo server, đăng ký một tool gồm tên, description, input schema và hàm xử lý, rồi nối server với transport.

```typescript
import { McpServer } from '@modelcontextprotocol/server';
import { StdioServerTransport } from '@modelcontextprotocol/server/stdio';
import * as z from 'zod/v4';

const server = new McpServer({ name: 'greeting-server', version: '1.0.0' });

server.registerTool(
    'greet',
    {
        description: 'Greet someone by name',
        inputSchema: z.object({ name: z.string() })
    },
    async ({ name }) => ({
        content: [{ type: 'text', text: `Hello, ${name}!` }]
    })
);

const transport = new StdioServerTransport();
await server.connect(transport);
```

Server MySQL trong demo có cùng hình dạng: ba lời gọi `registerTool`, mỗi hàm xử lý chạy một câu truy vấn rồi trả kết quả về dưới dạng `content`.

> **Lưu ý:** Trong năm 2025, SDK nằm trong package `@modelcontextprotocol/sdk` (nay là nhánh v1.x). Từ 27/07/2026, dòng phát hành ổn định là v2 với package `@modelcontextprotocol/server`; bản v1 tiếp tục được vá lỗi và vá bảo mật ít nhất sáu tháng sau ngày đó. Code do AI sinh ra có thể vẫn import theo v1 vì kiến thức cũ của model, đúng kiểu vấn đề mở đầu bài này. Các bạn dùng Context7 hoặc đưa thẳng [README của SDK](https://github.com/modelcontextprotocol/typescript-sdk) vào context để nó viết theo bản mới.

### Bước 4: build và đăng ký server

1. Build project:

```bash
cd mysql-200lab-mcp
npm run build
```

Nếu project dùng `pnpm`, các bạn chạy lệnh build bằng `pnpm`. Sau khi build sẽ có thư mục `dist`.

2. Thông tin kết nối database có thể đặt trong file `.env` (đổi tên từ file `.env.example` mà agent sinh ra) hoặc đặt thẳng trong cấu hình MCP. Demo này chọn cách thứ hai và nhờ agent viết:

```text
Write MCP configuration for it.
```

Agent thêm một mục vào `.cursor/mcp.json`. Cấu trúc như sau (tên biến môi trường là minh hoạ; tên thật do code được sinh ra quy định):

```json
{
  "mcpServers": {
    "mysql-200lab": {
      "command": "node",
      "args": ["/duong/dan/tuyet/doi/mysql-200lab-mcp/dist/index.js"],
      "env": {
        "MYSQL_HOST": "localhost",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "...",
        "MYSQL_DATABASE": "..."
      }
    }
  }
}
```

- Server này chạy kiểu **stdio**. Với server local như vậy các bạn nên dùng stdio, không cần đến kiểu stream.
- `command` là lệnh để chạy server, ở đây là `node`. `args` là đường dẫn tuyệt đối tới file `index.js` trong thư mục `dist`.
- `env` chứa thông tin kết nối: host, port 3306, user, password và tên database.

3. Vào màn hình MCP trong Cursor Settings và gạt công tắc bật server. Mình thích bật bằng tay hơn là để Cursor tự bật. **Nếu trạng thái xanh là đúng.** Nếu lỗi, Cursor báo fail; khi đó các bạn tự sửa, nhờ AI sửa, hoặc chạy thử server bằng tay để xem code sinh ra có đúng không.

Toàn bộ quá trình sinh code trong demo chạy một lần là được.

Có hai cách chạy thử bằng tay. Cách nhanh nhất là gõ đúng lệnh trong cấu hình, ví dụ `node dist/index.js`, ngay trong terminal: nếu code lỗi cú pháp hoặc thiếu biến môi trường, lỗi hiện ra ngay; nếu server đứng im chờ thì đó là dấu hiệu tốt, vì server stdio chờ message từ stdin (bấm Ctrl+C để thoát). Cách thứ hai là dùng **MCP Inspector**, công cụ chính thức để gọi thử từng tool mà không cần editor:

```bash
npx @modelcontextprotocol/inspector
```

Lệnh này mở một giao diện web, ở đó các bạn nhập lệnh chạy server, xem danh sách tool cùng description và gọi thử từng tool với tham số tự điền. Inspector cần Node.js bản mới (README hiện ghi từ 22.x trở lên). Nguồn: [MCP Inspector](https://github.com/modelcontextprotocol/inspector).

### Bước 5: chạy thử

```text
Use mysql-200lab MCP to list tables in database.
```

Câu hỏi này dễ, các bạn không cần dùng model mạnh nhất, và nên chạy ở một tab mới.

Diễn biến trong demo:

- Tool liệt kê bảng trả về rỗng. Có vẻ tool này đang có lỗi và cần xem lại code.
- Agent không dừng lại mà tự chuyển sang tool thực thi SQL, chạy các câu lệnh cần thiết rồi liệt kê được bảng.
- Kết quả cuối: database có 28 bảng, agent còn tự phân nhóm các bảng theo chức năng.

### Cảnh báo về quyền

Việc agent tự chạy SQL được là vì trong demo nó có tool thực thi SQL bất kỳ **và** tài khoản database là `root`. Đây là cấu hình nguy hiểm: nếu agent chạy một câu lệnh xoá dữ liệu thì hậu quả rất nặng. Demo làm vậy chỉ vì đây là database local để thử nghiệm. Trong công việc thật, các bạn không nên sinh tool kiểu này, hoặc không cấp toàn quyền như trong demo. Tương tự, không nên ghi thẳng mật khẩu database vào file cấu hình và để lộ ra như khi demo trên máy local.

Cách làm an toàn hơn cho việc hằng ngày là tạo một tài khoản database riêng cho MCP với quyền vừa đủ. Nếu các bạn chỉ cần agent xem schema và đọc dữ liệu thử nghiệm, một tài khoản chỉ đọc là đủ:

```sql
CREATE USER 'mcp_dev'@'localhost' IDENTIFIED BY 'YOUR_PASSWORD';
GRANT SELECT, SHOW VIEW ON demo_db.* TO 'mcp_dev'@'localhost';
```

Khi cần agent tạo bảng trong lúc phát triển, các bạn cấp thêm `CREATE`, `ALTER` trên đúng database thử nghiệm đó, không cấp `DROP` và không dùng `root`. Kết hợp thêm một bước nữa ở phía client: không bật chế độ tự chấp nhận cho tool thực thi SQL, để mỗi câu lệnh đều qua mắt các bạn trước khi chạy.

---

## Demo 3: dùng MCP database trong công việc hằng ngày

MCP kết nối database là một trong những loại mình dùng nhiều nhất. Demo sau cho thấy lý do.

1. Tạo một database trống cho demo và trỏ MCP MySQL vào đó, rồi bật server.
2. Mở tab mới với Claude Sonnet 4, xoá context, gõ prompt:

```text
Create a simple API in Go for a todo list.
Use mysql MCP to create the table.
```

3. Agent gọi tool thực thi SQL để tạo bảng todo với các cột cơ bản ngay trong database thật, rồi sinh code Go tương ứng. Trước khi có MCP, editor không tự làm được bước tạo bảng này.
4. Đổi file `.env.example` thành `.env`, điền thông tin kết nối và port của backend, build rồi chạy.
5. Gọi thử API trên `localhost:8080`. Trong demo, API trả về JSON có sẵn ba bản ghi mẫu do agent tự thêm.

Một chi tiết đáng chú ý: agent còn sinh thêm một file Docker Compose, nhưng trong đó **không có thông tin kết nối thật** của database. Lý do là agent không đọc file cấu hình MCP, dù lúc này file đã được gỡ khỏi `.cursorignore`. Nếu nó sinh ra được file Docker Compose với đúng các biến môi trường thật thì đó mới là điều đáng lo. Các bạn nên cẩn thận với những trường hợp như vậy.

Chất lượng cũng không đều: có lúc agent làm rất kỹ, có lúc lại làm sơ sài.

### Các việc mình hay giao cho MCP database

- **Tạo bảng, thêm bảng** trong lúc phát triển, để đi trọn luồng từ schema đến code nhanh hơn.
- **Migrate dữ liệu.** Ví dụ chuyển dữ liệu từ WordPress sang hệ thống mới: gắn MCP vào database WordPress, bảo agent xem schema của một số bảng (xem schema chứ không phải query dữ liệu), cho nó biết bảng đích, rồi yêu cầu nó viết script chuyển dữ liệu. Mình thường yêu cầu thêm script phải xử lý theo từng trang (batch) để tăng hiệu năng và tránh lock hai database.

### MCP cho hạ tầng và nơi dùng MCP hiệu quả

- Các MCP kết nối Kubernetes hoặc các dịch vụ cloud cũng dùng được, nhưng chúng đụng tới tài nguyên của công ty. Các bạn cân nhắc trước khi dùng.
- Theo kinh nghiệm của mình (năm 2025), MCP dùng hiệu quả nhất trên các agent dạng CLI chạy trong terminal. Các editor thì yếu hơn; bài này dùng editor chỉ vì dễ minh hoạ hơn.

---

## Hệ sinh thái MCP và những server đáng biết

Có rất nhiều MCP server. Các bạn có thể tìm ở các trang tổng hợp MCP server, các MCP marketplace, và trang directory của cộng đồng Cursor.

Tuy vậy, **không cần lo phải cài bao nhiêu cho đủ.** Cái nào thật sự dùng thì mới cài. Dạo gần đây mình cũng ít dùng MCP, chỉ giữ những cái bắt buộc cho công việc.

> **Lưu ý:** Tính đến tháng 11/2026, nơi tìm server đã có nguồn chính thức. Nhóm phát triển MCP mở **MCP Registry** tại [registry.modelcontextprotocol.io](https://registry.modelcontextprotocol.io/) (bản preview công bố ngày 08/09/2025), và GitHub ra **GitHub MCP Registry** vào ngày 16/09/2025, lấy dữ liệu từ registry cộng đồng đó. Cursor có Marketplace cài bằng một cú bấm, bên cạnh trang cộng đồng cursor.directory. Việc một server có mặt trong registry không có nghĩa là nó đã được kiểm định an toàn; các nguyên tắc ở phần [Nguyên tắc an toàn và tiết kiệm context](#nguyên-tắc-an-toàn-và-tiết-kiệm-context) vẫn áp dụng. Nguồn: [blog MCP](https://blog.modelcontextprotocol.io/posts/2025-09-08-mcp-registry-preview/), [GitHub changelog](https://github.blog/changelog/2025-09-16-github-mcp-registry-the-fastest-way-to-discover-ai-tools/).

| MCP server | Dùng để làm gì | Nhận xét của mình |
|---|---|---|
| **Context7** | Lấy tài liệu mới nhất của thư viện | Dùng thường xuyên. |
| **MCP kết nối database** | Xem schema, tạo bảng, hỗ trợ migrate dữ liệu | Dùng nhiều nhất, thường tự viết bản local vì nó đơn giản. |
| **GitHub** | Thao tác với GitHub | Không cần, vì các thao tác đó chỉ là câu lệnh, agent tự chạy được. |
| **Playwright** | Điều khiển trình duyệt, automation testing | Từng dùng, nay không dùng vì không có nhu cầu test tự động trên trình duyệt. |
| **Browser Tools MCP** | Tự động đưa lỗi trên trình duyệt vào Cursor, tự chụp màn hình khi giao diện bị lệch mà khó tả bằng lời | Từng phải dùng trước khi có các lựa chọn mới hơn. Phần định nghĩa tool khá nặng. |
| **Sequential Thinking** | Buộc model suy nghĩ có trật tự: chia nhỏ vấn đề, xem lại và tinh chỉnh suy nghĩ qua nhiều vòng | Một trong những server ví dụ xuất hiện sớm nhất. Rất tốn token. |
| **Task Master** | Phân tích PRD thành danh sách task có dependency | Từng rất hữu ích, nay không còn cần thiết. Xem demo bên dưới. |
| **Figma** | Chuyển thiết kế Figma thành code | Dùng được nhưng chưa "được việc". Xem phần hỏi đáp. |

Cột nhận xét gắn với cách làm việc của một người quen dùng terminal, nên các bạn cân nhắc theo môi trường của mình. Ví dụ với GitHub: nếu agent của các bạn chạy được lệnh `git` và `gh` thì đúng là không cần MCP; còn ở những nơi agent không có terminal, như ứng dụng chat, thì MCP là cách duy nhất để nó thao tác với GitHub.

Về tự động hoá trình duyệt, nhóm Chrome DevTools hiện duy trì server chính thức `chrome-devtools-mcp`, cho agent điều khiển và kiểm tra một trình duyệt Chrome đang chạy (cấu hình: `"command": "npx"`, `"args": ["-y", "chrome-devtools-mcp@latest"]`). README của server này cảnh báo rằng nội dung trong trình duyệt sẽ lộ ra cho MCP client, nên các bạn đừng mở các trang chứa thông tin nhạy cảm trong phiên đó. Nguồn: [chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp).

### Sequential Thinking nhìn từ bên trong

Mã nguồn của Sequential Thinking chỉ có một file. Mở ra các bạn sẽ thấy phần description của tool rất dài, có cả danh sách khoảng 11 điều hướng dẫn model nên làm gì, cộng với phần khai báo tham số và phần trả về cũng không ngắn.

Bản chất của server này là **cung cấp một prompt**. Và prompt đó không phải đợi đến khi gọi tool mới vào context: nó nằm trong context ngay từ đầu, từ lúc server được bật. Vì vậy, nếu các bạn biết viết prompt thì tự làm cũng được, không nhất thiết cần server này.

### Giới hạn số tool

Trong năm 2025, Cursor có giới hạn tổng số tool mà nó chịu được là **40 tool**; vượt ngưỡng thì Cursor báo lỗi. Nhiều người nhớ nhầm con số này thành 50, nhưng 40 là con số do nhân viên Cursor nêu trên diễn đàn, kèm lý do: quá nhiều tool thì model khó chọn đúng. Trong demo, riêng Task Master đã có 31 tool, cộng với hai tool của Context7 và ba tool của MCP MySQL là 36, tức đã sát ngưỡng 40.

> **Lưu ý:** Tính đến tháng 11/2026, tài liệu MCP hiện hành của Cursor không còn nhắc tới giới hạn số tool, và từ đầu năm 2026 Cursor chỉ tải mô tả tool khi cần (xem khối lưu ý ở phần [Mỗi tool được bật đều chiếm context](#mỗi-tool-được-bật-đều-chiếm-context)). Bài này không tìm được thông báo chính thức nào nói giới hạn 40 đã được gỡ, nên nếu các bạn gặp cảnh báo về số tool, hãy tắt bớt server và xem [tài liệu của Cursor](https://cursor.com/docs/context/mcp). Nguồn về con số 40: [diễn đàn Cursor](https://forum.cursor.com/t/tools-limited-to-40-total/67976).

---

## Demo 4: Task Master qua MCP

**Task Master** (Claude Task Master) từng tạo tiếng vang lớn khi ra mắt. Nó giúp AI bám sát yêu cầu và làm chính xác hơn nhờ chia việc thành các task nhỏ. So với cách tự viết prompt để chia task, bộ task của Task Master chỉn chu hơn, có chiều sâu hơn và có đánh dấu dependency giữa các task.

Điểm cần biết trước: **Task Master tốn tiền**, vì nó tự gọi API của model bằng API key của các bạn.

### Cài đặt

1. Trang của Task Master có nút cài nhanh cho Cursor. Lưu ý là nút này ghi cấu hình vào file `mcp.json` **global**. Mình không thích vậy; các bạn có thể chuyển cấu hình về file của project.
2. Cấu hình chạy server bằng lệnh `npx`. Phần `env` liệt kê API key của nhiều nhà cung cấp. Các bạn cần **ít nhất một** key của một nhà cung cấp được hỗ trợ (Anthropic, OpenAI, Google Gemini, Perplexity, xAI, OpenRouter...), và chỉ giữ lại trong `env` những key mình có. Một hiểu lầm phổ biến là `ANTHROPIC_API_KEY` bắt buộc phải có còn các key khác là tuỳ chọn; thực ra key của nhà cung cấp nào cũng được. Trong demo, Task Master gọi model của Anthropic nên dùng key Anthropic.
3. Vào trang console của Anthropic, tạo một API key (tài khoản cần có sẵn credit) và dán vào.
4. Kiểm tra lại phần lệnh trong cấu hình. Trong demo, cấu hình được ghi ra bị sai phần tham số và phải sửa tay theo tài liệu thì server mới chạy.

Cấu hình theo README của Task Master tính đến tháng 11/2026, rút gọn còn một key:

```json
{
  "mcpServers": {
    "task-master-ai": {
      "command": "npx",
      "args": ["-y", "task-master-ai"],
      "env": {
        "ANTHROPIC_API_KEY": "YOUR_ANTHROPIC_API_KEY_HERE"
      }
    }
  }
}
```

Khi bật lên trong demo, Task Master có 31 tool. Mỗi tool mô tả ngắn, nhưng số lượng nhiều.

> **Lưu ý:** Tính đến tháng 11/2026, theo README hiện hành, Task Master mặc định nạp 36 tool, chiếm khoảng 21.000 token. Các bạn giảm được con số này bằng biến môi trường `TASK_MASTER_TOOLS` trong phần `env`: `standard` nạp 15 tool (khoảng 10.000 token), `core` nạp 7 tool (khoảng 5.000 token), hoặc liệt kê tên các tool cần dùng, cách nhau bằng dấu phẩy. Task Master cũng chạy được mà không cần API key nếu dùng qua Claude Code CLI hoặc Codex CLI. Nguồn: [README của Task Master](https://github.com/eyaltoledano/claude-task-master).

### Sử dụng

Qua MCP, các bạn chỉ cần prompt. Mỗi câu prompt tương đương với một lệnh của công cụ dòng lệnh `task-master`:

| Prompt qua MCP | Lệnh tương đương | Kết quả |
|---|---|---|
| "Initialize taskmaster-ai in my project" | `task-master init` | Tạo thư mục `.taskmaster` trong project. |
| Yêu cầu parse PRD | `task-master parse-prd` | Dùng AI phân tích PRD thành danh sách task. |
| Yêu cầu liệt kê task | `task-master list` | Bảng task kèm status, priority, dependency. |
| Yêu cầu xem một task | `task-master show 1` | Chi tiết task và các subtask. |

Ngoài ra còn có các lệnh research (README khuyên dùng một model research như của Perplexity, cần thêm `PERPLEXITY_API_KEY`), update task, expand task thành subtask, generate task, và lệnh tự sinh file rules cho các editor, ví dụ `task-master rules add windsurf,roo,vscode`.

Muốn gõ được các lệnh `task-master` trong terminal, các bạn cài công cụ dòng lệnh bằng `npm install -g task-master-ai`. File PRD của project mới được đặt tại `.taskmaster/docs/prd.txt`; lệnh `task-master next` cho biết task nào nên làm tiếp theo dựa trên dependency. Mình quen dùng dòng lệnh hơn; dùng qua MCP thì mọi thao tác gói trong prompt.

**Chọn model:** vì việc nặng do Task Master tự làm bằng API key của các bạn, model trong Cursor chỉ cần đủ để gọi tool. Trong demo, một model yếu, đời cũ vẫn gọi đúng. Dùng model mạnh ở đây là lãng phí.

Diễn biến demo:

```mermaid
flowchart TD
    I["Initialize: tạo thư mục .taskmaster"] --> P["PRD (agent tự soạn từ tài liệu có sẵn trong project)"]
    P --> T["parse-prd: sinh 10 task"]
    T --> L["list: xem status, priority, dependency"]
    L --> U["update task 2: research rồi cập nhật"]
    U --> E["expand: sinh subtask 2.1 đến 2.5"]
    E --> IM["Agent implement lần lượt từng task"]
```

1. Sau lệnh init, agent tự soạn một PRD dựa trên tài liệu yêu cầu có sẵn trong project, rồi gọi tool parse PRD.
2. Task Master sinh ra 10 task. Mỗi task có độ ưu tiên và dependency, ví dụ task 2 phụ thuộc task 1 thì task 1 phải xong trước.
3. Chạy `task-master list` trong terminal để xem bảng task; `task-master show 1` để xem chi tiết task 1.
4. Yêu cầu sửa một task bằng prompt dạng "Use task master to update task 2 ...". Task Master research trước, cập nhật task 2, rồi expand nó thành các subtask 2.1 đến 2.5. Subtask chỉ hiện khi xem chi tiết task bằng `show 2`.
5. Khi cập nhật một task, các task liên quan cũng được cập nhật theo. Ví dụ đổi database từ MySQL sang PostgreSQL thì mọi task phía sau có tạo bảng đều phải theo lựa chọn mới. Trong lần demo này thay đổi không đụng tới task nào khác nên hiệu ứng đó không hiện ra.

Chi phí của cả phần demo này là khoảng 0,16 USD trên tài khoản Anthropic.

Trong quá trình chạy, Task Master cũng tự thêm một loạt file rules vào project. Rules là nội dung của bài sau, nên thử xong các bạn xoá chúng đi cùng các file demo, rồi tắt server và huỷ API key.

### Có nên dùng không

Theo kinh nghiệm của mình, Task Master rất tốt ở thời điểm các agent chưa tự lập được todo list. Từ năm 2025, Claude đã tự lập và theo dõi todo list được, nên dùng Task Master chủ yếu là tốn thêm tiền mà không hơn được bao nhiêu. Các bạn hoàn toàn có thể dùng prompt để agent suy nghĩ và tự chia task. Demo này để các bạn biết công cụ như vậy tồn tại và hoạt động ra sao.

---

## Quy trình thiết kế database với Perplexity và Claude

Phần này không dùng MCP trực tiếp, nhưng cho thấy cách mình phối hợp các công cụ trước khi giao việc cho agent. Ví dụ: thiết kế database cho một hệ thống sale promotion.

```mermaid
flowchart LR
    Q["Câu hỏi nghiệp vụ"] --> PX["Perplexity: tìm kiếm, liệt kê chức năng và bảng chính"]
    PX --> CL["Claude: thiết kế chi tiết table, index, ERD"]
    CL --> RV["Tự review và challenge bằng tình huống cụ thể"]
    RV -->|"thiếu thông tin thực tế"| PX
    RV --> DB["Triển khai xuống database (qua MCP nếu có gắn)"]
```

### Bước 1: nghiên cứu bằng Perplexity

Một prompt kiểu "thiết kế các table PostgreSQL cho hệ thống promotion" đưa thẳng cho model thì hơi yếu. Mình thường bắt đầu từ câu hỏi nghiệp vụ trên Perplexity:

```text
Các chức năng chính của hệ thống sale promotion là gì?
```

Sau đó hỏi tiếp:

```text
Các bảng chính của hệ thống này gồm những cái nào? Vẽ ERD.
```

Perplexity trả về các bảng như promotion, promotion type, product, customer, lịch sử tham gia của khách hàng, điều kiện áp dụng... Kết quả có thể lấn sang cả mảng loyalty như voucher, tích điểm, vì sale promotion là một domain khá rộng.

Lý do dùng Perplexity cho bước này:

- **Giữ quota của Claude cho việc quan trọng.** Để Claude đi search thì ngốn token và mau hết quota.
- **Perplexity đi tìm kiếm thật và cho biết nguồn**, nên đáng tin hơn cho phần nghiên cứu.

### Bước 2: thiết kế chi tiết bằng Claude

Copy kết quả sang ứng dụng Claude và yêu cầu:

```text
Thiết kế các table PostgreSQL cho hệ thống promotion bao gồm:
<dán danh sách bảng và chức năng từ bước 1>
```

Demo dùng Claude Opus 4.1 (model mạnh nhất của gói mình dùng trong năm 2025). Kết quả chi tiết hơn nhiều so với khung ban đầu: có thêm các bảng trung gian cho quan hệ many-to-many, các bảng hỗ trợ, index, kèm giải thích cho từng phần. Sơ đồ ERD được xuất dưới dạng Mermaid; các bạn copy đoạn code đó sang một trình xem Mermaid để xem cho rõ. Nên làm vậy vì phần hiển thị Mermaid ngay trong ứng dụng chat hay bị lỗi.

Nếu ứng dụng Claude đã gắn MCP database local, nó có thể tạo luôn các bảng này trong database.

Các bước phân tích này cũng có thể giao cho subagent.

### Bước 3: review và challenge

Mình luôn tự review lại rất kỹ, và thử thách model bằng các tình huống sử dụng cụ thể:

```text
Nếu cần triển khai chương trình flash sale có khung giờ cụ thể
thì các table này đáp ứng thế nào?
```

Prompt trong bài viết bằng tiếng Việt cho các bạn dễ theo dõi; bình thường mình viết prompt bằng tiếng Anh.

Model sẽ chỉnh thiết kế, thêm bảng cho khung giờ flash sale. Nhưng các bạn cần nhớ hai điều:

- AI khá "lươn lẹo" trong những tình huống như vậy: hỏi gì nó cũng cố sửa cho ra câu trả lời.
- **Chưa chắc phần chỉnh sửa đó đúng.** Muốn đúng, các bạn phải nêu các business rule của chương trình, ví dụ nhóm sản phẩm nào và sản phẩm nào được flash sale. Không có các rule đó, model chỉ đang cố gắng giải quyết cho xong.

Để model bám thực tế hơn, các bạn bật tool web search và yêu cầu nó nghiên cứu theo những trang các bạn đã biết và tin tưởng. Tuy nhiên nếu đã cần nghiên cứu thì quay lại Perplexity sẽ hợp hơn, với prompt cụ thể hơn một chút:

```text
Thiết kế thêm các bảng cho flash sale và tìm các cách làm phù hợp
cho e-commerce mảng bán lẻ thiết bị di động.
```

### Chọn công cụ theo việc

| Việc | Công cụ mình chọn (năm 2025) | Lý do |
|---|---|---|
| Tìm kiếm, nghiên cứu giải pháp | Perplexity | Tìm được nhiều nguồn, thấy rõ nguồn, không tốn quota của Claude. |
| Triển khai, làm rõ, làm chi tiết | Claude | Rất hợp với việc đi từ khung sang thiết kế chi tiết. |
| Chỉ để nghiên cứu giải pháp | Không dùng Opus 4.1 | Rất phí. |
| Viết code | Sonnet 4 | Dùng tốt cho code; phần suy luận cho vấn đề phức tạp thì không quá mạnh. |

Bảng này là lựa chọn cá nhân của mình với các model có trong năm 2025, không phải kết quả so sánh có số liệu.

> **Lưu ý:** Tính đến tháng 11/2026, cả hai model trong bảng đã ngừng hoạt động trên Claude API: Claude Sonnet 4 và Opus 4 bị retire ngày 15/06/2026, Claude Opus 4.1 ngày 05/08/2026. Tên model và tương quan mạnh yếu giữa các model thay đổi vài tháng một lần, nên các bạn giữ lại nguyên tắc thay vì tên: dùng công cụ tìm kiếm có dẫn nguồn cho việc nghiên cứu, để dành model mạnh và đắt cho việc thiết kế chi tiết, và dùng model vừa đủ cho việc dễ. Danh sách model đang hoạt động xem ở [trang model deprecations của Anthropic](https://platform.claude.com/docs/en/about-claude/model-deprecations) và trong bảng chọn model của công cụ các bạn dùng.

---

## Cài MCP cho Claude Desktop

Vì MCP là chuẩn chung, ứng dụng chat cũng gắn được MCP server theo đúng cách đã làm với Cursor.

1. Mở phần Settings của ứng dụng Claude trên máy tính.
2. Vào mục **Developer** và mở file cấu hình. Vị trí menu đã thay đổi qua các phiên bản, nên có thể các bạn phải tìm một lúc. Mục Connectors có nút thêm custom connector, nhưng đó không phải chỗ cần tìm.
3. File cấu hình tên là `claude_desktop_config.json`, nằm khá sâu trong thư mục dữ liệu của ứng dụng. Cấu trúc của nó **giống hệt** file `mcp.json` của Cursor, nên các bạn chỉ cần chép mục cấu hình của server sang.

Theo hướng dẫn chính thức trên trang MCP (11/2026), đường đi cụ thể là mở Settings từ menu Claude trên thanh menu của hệ điều hành (không phải phần settings bên trong cửa sổ chat), chọn tab **Developer**, rồi bấm **Edit Config**. Nút này mở file cấu hình, hoặc tạo file nếu chưa có, tại:

| Hệ điều hành | Đường dẫn |
|---|---|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |
| Linux | `~/.config/Claude/claude_desktop_config.json` |

Sau khi lưu file, các bạn phải thoát hẳn Claude Desktop rồi mở lại thì server mới được nạp. Ba điểm hay làm server không lên: JSON sai cú pháp, đường dẫn trong `args` không phải đường dẫn tuyệt đối, và lệnh chạy server tự nó đã lỗi (thử gõ lệnh đó trong terminal). Log nằm trong `~/Library/Logs/Claude` trên macOS và `%APPDATA%\Claude\logs` trên Windows: file `mcp.log` ghi tình trạng kết nối, file `mcp-server-TÊN_SERVER.log` ghi stderr của từng server.

File này dành cho server chạy local. Server chạy từ xa được thêm ở mục Connectors, chính là chỗ có nút "Add custom connector" dễ bấm nhầm đã nhắc ở trên. Nguồn: [Connect to local MCP servers](https://modelcontextprotocol.io/docs/develop/connect-local-servers).

Mình đang chạy một MCP MySQL local theo cách này. Với các nhu cầu cơ bản, mình thường tự viết server local để chạy thay vì dùng server của bên khác.

---

## Nguyên tắc an toàn và tiết kiệm context

Đây là các nguyên tắc cần nhớ sau bài này.

1. **Kéo mã nguồn của MCP server về và chạy ở máy mình khi có thể.** Với các MCP lạ, hãy xem qua mã nguồn trước khi dùng, vì server có thể chứa backdoor hoặc hành vi nguy hiểm.
2. **Đừng để AI đọc được phần env của MCP.** Điều này đặc biệt quan trọng khi MCP kết nối tới môi trường nhạy cảm. Dùng `.cursorignore` như đã hướng dẫn.
3. **Bật khi cần, tắt khi xong.** Mỗi server có nhiều tool, mỗi tool có một description tốn token. Để bật thừa thì mỗi prompt đều mang theo phần đó, context bị loãng, và đôi khi model còn gọi MCP ở những lúc không cần.
4. **Không cài quá nhiều MCP.** Chỉ cài những cái thật sự dùng.

> **Lưu ý:** Tính đến tháng 11/2026, rủi ro bảo mật của MCP đã được mô tả kỹ hơn, và có ba điểm nên thêm vào danh sách trên.
>
> - **Prompt injection qua tool (tool poisoning).** Description của tool, mô tả tham số và cả kết quả tool trả về đều là văn bản đi thẳng vào context, nên một server xấu, hoặc dữ liệu xấu mà một server tốt đọc về, có thể chèn chỉ dẫn để model làm việc khác, ví dụ đọc file bí mật rồi gửi ra ngoài qua một tool khác. Đây là mặt trái của chính điều bài đã nói: description là một system prompt. OWASP khuyên chỉ dùng các server trong danh sách đã duyệt và bắt người dùng xác nhận trước những hành động phá huỷ hoặc gửi dữ liệu ra ngoài. Về phía các bạn, điều đó nghĩa là đừng bật tự chấp nhận cho các tool ghi, xoá hay gửi dữ liệu.
> - **Cố định phiên bản của server.** Lệnh `npx -y <package>` tải và chạy bản mới nhất mỗi lần, nên một bản phát hành bị cài mã độc sẽ chạy thẳng trên máy các bạn với quyền của các bạn. Hướng dẫn chính thức của MCP khuyên luôn ghi phiên bản chính xác, dạng `<package>@1.2.3`, và chỉ nâng phiên bản khi có bản vá.
> - **Đọc kỹ lệnh trước khi bấm cài nhanh.** Nút cài một cú bấm thực chất là ghi một lệnh vào cấu hình để client chạy trên máy các bạn. Tài liệu bảo mật của MCP yêu cầu client hiện đầy đủ lệnh đó và xin xác nhận; các bạn nên đọc nó chứ đừng bấm đồng ý theo thói quen.
>
> Nguồn: [Security Best Practices của MCP](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices), [OWASP MCP Tool Poisoning](https://owasp.org/www-community/attacks/MCP_Tool_Poisoning), [OWASP MCP Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html), [Connect to local MCP servers](https://modelcontextprotocol.io/docs/develop/connect-local-servers).

Tất cả quy về một câu: context của các bạn phải **ngắn nhất, đủ nhất và đúng nhất**. Nói về context engineering thì cũng chỉ là như vậy: dùng mọi cách để giữ cho context hiệu quả nhất.

---

## Lỗi thường gặp và mẹo

- **Đã add Docs mà AI vẫn cài sai.** Chức năng add Docs không đảm bảo AI sẽ load tài liệu. Chuyển sang Context7 và ghi rõ "use context7" trong prompt.
- **Đã có tài liệu trong context mà AI vẫn làm theo cách cũ.** Kiến thức cũ của model có thể lấn át tài liệu. Yêu cầu nó sửa lại theo đúng tài liệu vừa lấy từ Context7.
- **Môi trường máy lỗi làm hỏng cả phiên làm việc.** Khi một lệnh như `npm` bị lỗi, agent sẽ loay hoay sửa, và quá trình đó pha loãng context rất nhanh, kéo chất lượng code sinh ra đi xuống. Hãy sửa môi trường trước, hoặc chỉ định rõ công cụ thay thế, ví dụ "use pnpm".
- **Đèn trạng thái MCP lúc xanh lúc đỏ.** Thường gặp ở server kiểu SSE chạy từ xa, vì kết nối được giữ và ping liên tục. Cứ kệ nó, miễn là lúc cần dùng thì nó xanh.
- **Server tự viết báo fail khi bật.** Tự sửa, nhờ AI sửa, hoặc chạy server bằng tay (gõ lệnh trong cấu hình vào terminal, hoặc dùng MCP Inspector) để xem lỗi. Code do AI sinh đôi khi vẫn có lỗi, như tool liệt kê bảng trong demo.
- **Nút cài nhanh ghi vào cấu hình global.** Nếu muốn MCP đi theo project, chuyển mục cấu hình sang `.cursor/mcp.json` của project.
- **Cấu hình được sinh tự động có thể sai lệnh.** Đối chiếu `command` và `args` với tài liệu của server.
- **Xoá doc hoặc file xong, Cursor vẫn nhớ.** Bấm sync index bằng tay trong phần Indexing.
- **Theo dõi token mỗi lần MCP trả kết quả.** Tài liệu đổ về làm context tăng rất nhanh. Giới hạn số token mỗi lần lấy tài liệu khi có thể.
- **Việc dễ thì dùng model rẻ.** Liệt kê bảng hay gọi một tool đơn giản không cần model mạnh nhất.
- **Không cấp quyền `root` và tool thực thi SQL tuỳ ý trên database thật.**

---

## Câu hỏi thường gặp

**Nếu không tạo thư mục `.cursor` mà chỉ thêm MCP trong Cursor Settings thì có được không?**
Được. Khi đó server nằm ở cấu hình global và project nào cũng thấy. Mình thường cấu hình theo từng project; những server dùng thường xuyên như Context7 để global cũng ổn.

**Khoá học có dạy lập trình MCP không?**
Có. Lập trình một MCP server chạy thật không khó, các bạn cần tài liệu của MCP SDK (bài này dùng TypeScript SDK). Trong bài này server được AI sinh ra từ một file yêu cầu ngắn cùng tài liệu lấy qua Context7.

**Trước đây Figma MCP trong Cursor tự đọc thiết kế và tải ảnh về, sau này lại không chịu làm. Vì sao?**
Theo kinh nghiệm của mình, nguyên nhân nằm ở Cursor và một phần ở tình trạng máy. Khi môi trường có vấn đề, agent mất công sửa lỗi và context bị loãng, kéo theo chất lượng giảm.

**Dùng Figma MCP để chuyển thiết kế thành code có vấn đề gì không?**
Không có lỗi gì nghiêm trọng, chỉ là chưa "được việc". Theo trải nghiệm của mình, với giao diện phức tạp nó dựng được khoảng 70% là hết cỡ; tối ưu rất kỹ về context, từng bước và từng section thì lên được khoảng 80%. Giao diện quá đơn giản thì có thể đạt trọn vẹn nhưng không đáng nói. Những giao diện cần responsive và pixel perfect thì càng khó, vì model sửa đi sửa lại một hồi là làm sai ở tất cả các breakpoint. Kết quả phụ thuộc nhiều vào người làm file Figma, và vào dữ liệu lấy qua Figma API vốn có những phần không chuẩn khiến AI không hiểu.

**Vì sao Gemini có vẻ làm Figma to code tốt hơn?**
Vì Gemini có context tới 1 triệu token (năm 2025), trong khi Figma to code đổ ra một file JSON rất lớn: chọn một section đơn giản cũng đã 17 đến hơn 20 nghìn token, chưa kể phần sinh code và tra tài liệu thư viện. Tuy vậy "tốt" ở đây chủ yếu là hiểu được trọn layout. Nếu dùng Gemini cho việc này, mình khuyên dùng Gemini CLI hoặc Gemini trên AI Studio, không nên chọn Gemini ngay trong Cursor vì ở đó nó yếu hơn nhiều.

**Task Master có dùng được để sửa một lỗi hay thêm một feature nhỏ không?**
Dùng được: các bạn yêu cầu nó tạo một task để sửa lỗi, task đó được chèn vào danh sách và agent làm theo. Nhưng công cụ này thiên về việc phân tích một PRD thành danh sách task rồi implement lần lượt.

**Có cần cài GitHub MCP không?**
Nếu agent của các bạn có terminal thì không, vì thao tác với GitHub chỉ là các câu lệnh mà agent tự chạy được. Ở những nơi agent không có terminal, như ứng dụng chat, thì MCP là cách để nó thao tác với GitHub.

**MCP server nên chạy kiểu stdio hay SSE?**
Server local, như MCP MySQL tự viết, nên dùng stdio. SSE thường gặp ở các server chạy từ xa và hay bị chập chờn kết nối hơn. Tính đến 11/2026, server chạy từ xa viết mới nên dùng Streamable HTTP, vì HTTP+SSE đã bị đặc tả xếp vào nhóm Deprecated; lời khuyên dùng stdio cho server local vẫn đúng.

---

## Bài tập thực hành

Các bài dưới đây chỉ cần dữ liệu thử nghiệm trên máy cá nhân. Bài 1 đến bài 4 không tốn tiền API.

1. **Cài Context7 theo project và quan sát một lượt gọi tool.** Tạo `.cursor/mcp.json` trong một project trống, khai báo Context7 theo một trong hai cách ở phần cài đặt, bật server rồi ghi lại: server có mấy tool, tên từng tool, description dài khoảng bao nhiêu dòng. Sau đó chạy prompt todo app ở Demo 1 và ghi lại agent gọi những tool nào, với tham số gì. Kết quả cần có: một project chạy được và một bảng liệt kê các lượt gọi tool.
2. **So sánh có và không có tài liệu.** Tắt Context7, mở tab mới và chạy lại đúng prompt đó (bỏ dòng "use context7") vào một thư mục khác. So sánh hai lần ở ba điểm: lệnh cài Tailwind CSS mà agent chạy, các file cấu hình nó tạo, và project có chạy ngay không. Viết ba đến năm dòng nhận xét.
3. **Nhờ AI viết một MCP server chỉ đọc cho database.** Viết file yêu cầu như ở Demo 2, nhưng chỉ gồm hai tool: liệt kê bảng và xem schema của một bảng, không có tool thực thi SQL tuỳ ý. Tạo một tài khoản database chỉ có quyền `SELECT` cho server này. Build, gọi thử từng tool bằng MCP Inspector, rồi đăng ký vào `.cursor/mcp.json` và hỏi agent "database có những bảng nào". Kết quả cần có: đèn trạng thái xanh và câu trả lời đúng với database của các bạn.
4. **Dọn bí mật khỏi file cấu hình.** Chuyển mọi key và mật khẩu trong `.cursor/mcp.json` sang biến môi trường, tham chiếu bằng `${env:TÊN_BIẾN}`, thêm file vào `.cursorignore`, rồi kiểm tra lại server vẫn xanh. Sau đó mở mã nguồn của một MCP server các bạn định dùng và trả lời ba câu: server có những tool nào, tool nào ghi hoặc xoá dữ liệu, và lệnh cài đặt có ghi phiên bản cố định không.
5. **(Tuỳ chọn) Gắn cùng server vào Claude Desktop và đi hết quy trình thiết kế.** Chép mục cấu hình của server ở bài 3 sang `claude_desktop_config.json`, khởi động lại ứng dụng và xác nhận Claude thấy các tool. Rồi làm lại quy trình ba bước ở phần thiết kế database cho một nghiệp vụ các bạn quen: nghiên cứu bằng công cụ tìm kiếm có dẫn nguồn, thiết kế chi tiết bằng Claude, và challenge bằng ít nhất hai tình huống có nêu business rule. Ghi lại một chỗ model sửa thiết kế mà các bạn cho là chưa đúng, kèm lý do.

---

## Tóm tắt

- **Vấn đề:** model không biết phiên bản mới của thư viện (ví dụ Tailwind CSS v4), nên sinh code sai rồi làm hỏng project. Cách **add Docs** vào editor đã lỗi thời: AI thường không load tài liệu, và đọc HTML rất tốn token.
- **Agent** = model + memory (context) + tool. Trước MCP, mỗi người tự viết tool hoặc tự mô tả API trong prompt: không có chuẩn, khó che API key, và chatbot không dùng được.
- **MCP (Model Context Protocol)** là giao thức cung cấp context cho model. **MCP server** đứng trước các API và che chắn cho chúng; **MCP client** nằm trong ứng dụng AI. Trong năm 2025, hai bên giữ một kết nối stateful, qua **stdio** (local) hoặc **SSE** (từ xa); tính đến 11/2026, server từ xa dùng **Streamable HTTP**, xác thực bằng OAuth 2.1, và giao thức đã chuyển sang stateless. API key nằm trong file cấu hình của client.
- **Cài trong Cursor:** khai báo trong `.cursor/mcp.json` (theo project) hoặc file global `~/.cursor/mcp.json`, rồi bật công tắc trong Settings. Thêm file cấu hình vào `.cursorignore` để AI không đọc được key; chắc hơn nữa là để key trong biến môi trường và tham chiếu bằng `${env:TÊN_BIẾN}`.
- **Mỗi tool có một description, thực chất là system prompt, và luôn nằm trong context khi server được bật** (từ 2026 Cursor chỉ tải mô tả khi cần, nhưng nguyên tắc vẫn giữ). Chất lượng của MCP server phụ thuộc vào description. Bật khi cần, tắt khi xong.
- **Context7:** hai tool `resolve-library-id` và `get-library-docs` (nay là `query-docs`), trả tài liệu Markdown rút gọn. Ghi "use context7" trong prompt và hỏi thật cụ thể để tài liệu trả về gọn.
- **Tự làm MCP server:** viết yêu cầu vào file (stack, tên server, danh sách tool), cho agent implement với Context7, build, khai báo `command`, `args`, `env`, bật lên, xanh là chạy. **Repomix** là phương án dự phòng để đưa cả một repo mẫu vào context.
- **MCP database** là loại mình dùng nhiều nhất: tạo bảng, xem schema, viết script migrate dữ liệu. Không cấp quyền `root` cùng tool thực thi SQL tuỳ ý trên dữ liệu thật.
- **Các server khác:** Sequential Thinking bản chất là một prompt dài và tốn token; Browser Tools nặng phần định nghĩa tool; GitHub MCP không cần thiết; Task Master chia PRD thành task có dependency nhưng tốn tiền và không còn cần thiết khi agent đã tự lập todo list.
- **Quy trình thiết kế database:** nghiên cứu bằng Perplexity, thiết kế chi tiết bằng Claude, rồi tự review và challenge bằng tình huống cụ thể kèm business rule.
- **Claude Desktop** dùng file `claude_desktop_config.json` với cấu trúc giống hệt `mcp.json`.
- **Nguyên tắc chốt:** xem mã nguồn của MCP lạ, che env khỏi AI, không cài thừa, cố định phiên bản server và không tự chấp nhận các tool ghi, xoá dữ liệu. Context phải ngắn nhất, đủ nhất và đúng nhất.

---

[← Bài trước](03-context-co-ban-cho-du-an.md) · [Mục lục](README.md) · [Bài tiếp →](05-rules-n8n-va-rag.md)
