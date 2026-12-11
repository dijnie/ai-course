# Bài 10: Tổng kết — dựng POC bằng AI và kinh nghiệm thực chiến

[← Bài trước](09-spec-driven-development-voi-spec-kit.md) · [Mục lục](README.md)

Đây là bài cuối của khoá. Bài không giới thiệu công cụ mới mà gom những gì các bạn đã học vào hai việc rất hay gặp trong công việc: dựng nhanh một POC (proof of concept) để thử ý tưởng, và xử lý những tình huống khó chịu khi làm việc lâu dài với AI coding agent (AI sửa mãi không hết lỗi, AI lặp lại lỗi cũ, chọn ngôn ngữ nào, làm phần nào trước). Phần cuối bài nối 10 bài trước thành một quy trình làm việc hoàn chỉnh và gợi ý lộ trình tự học tiếp.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Dùng AI để dựng POC nhanh](#dùng-ai-để-dựng-poc-nhanh)
- [POC giúp phát hiện chỗ thiếu trong thiết kế](#poc-giúp-phát-hiện-chỗ-thiếu-trong-thiết-kế)
- [POC trợ lý cho nhân viên chăm sóc khách hàng](#poc-trợ-lý-cho-nhân-viên-chăm-sóc-khách-hàng)
- [Mẹo tiết kiệm context bằng trường AI context](#mẹo-tiết-kiệm-context-bằng-trường-ai-context)
- [Ba điều kiện để AI sửa được lỗi](#ba-điều-kiện-để-ai-sửa-được-lỗi)
- [Memory và cách biến lỗi thành rule](#memory-và-cách-biến-lỗi-thành-rule)
- [Chọn ngôn ngữ khi sinh code bằng AI](#chọn-ngôn-ngữ-khi-sinh-code-bằng-ai)
- [Làm giao diện trước hay backend trước](#làm-giao-diện-trước-hay-backend-trước)
- [Tổng kết khoá học: một quy trình làm việc hoàn chỉnh](#tổng-kết-khoá-học-một-quy-trình-làm-việc-hoàn-chỉnh)
- [Lộ trình tự học tiếp](#lộ-trình-tự-học-tiếp)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)
- [Tự nghiệm thu project cuối khoá](#tự-nghiệm-thu-project-cuối-khoá)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Dựng được một POC có giao diện, dữ liệu mock và lời gọi LLM thật chỉ từ một prompt viết bằng lời thường.
- Biết dùng POC để kiểm tra một thiết kế (cấu trúc dữ liệu, API) trước khi bỏ công viết hệ thống thật.
- Hiểu mẹo dùng một trường tóm tắt ngắn (AI context) để giảm lượng context gửi cho LLM, và mối liên hệ của nó với RAG.
- Nắm ba điều kiện để AI sửa được lỗi, và biết phải kiểm tra điều gì khi AI bị kẹt trong vòng lặp sửa lỗi.
- Biết các cơ chế memory của công cụ hiện nay (file hướng dẫn, memory tự động của agent, memory của ứng dụng chat) và cách biến một lỗi đã gặp thành rule.
- Biết cân nhắc ngôn ngữ lập trình theo chi phí token và độ ổn định, và vì sao nên làm giao diện trước.
- Nhìn lại cả khoá như một quy trình làm việc liền mạch, và có kế hoạch tự học tiếp.

## Chuẩn bị

- Kiến thức của các bài trước, đặc biệt là [Bài 2](02-coding-agent-va-cach-giao-viec.md) (giao việc cho coding agent), [Bài 3](03-context-engineering-cho-du-an.md) (context) và [Bài 5](05-kien-truc-code-va-rules.md) (rule).
- Một AI coding agent bất kỳ. Các bước trong bài viết theo **Claude Code** với model **Claude Sonnet 5.5** (cài đặt xem [Bài 7](07-claude-code-co-ban.md)); các bạn dùng Codex hay công cụ khác đều làm lại được, vì prompt không phụ thuộc công cụ.
- Một tài khoản **OpenRouter** và một API key để POC gọi LLM thật. OpenRouter là cổng trung gian: một API key gọi được model của nhiều hãng, đổi model chỉ là đổi một chuỗi tên. Các đường gọi model qua API đã được giới thiệu ở [Bài 0](00-gioi-thieu-khoa-hoc.md).
- Node.js bản LTS (hoặc môi trường chạy của ngôn ngữ mà các bạn để AI chọn cho backend).

---

## Dùng AI để dựng POC nhanh

POC là một bản chạy được, làm ra để kiểm tra ý tưởng trước khi ý tưởng trở thành một hệ thống hoàn chỉnh. Mình làm POC rất nhiều, vì một lý do thực tế: khi đi demo, chào giá hay trao đổi với đối tác, **có một bản chạy được để cho xem thì nhanh và dễ hơn nhiều** so với việc chỉ có slide và lời mô tả.

POC cũng là loại việc AI làm tốt: code mới hoàn toàn, không phải tuân theo kiến trúc có sẵn, sai một chút cũng không sao. Điểm đáng chú ý là các bạn không cần kỹ thuật gì ngoài phạm vi khoá học này:

- Prompt ban đầu **rất đơn giản**, gõ tay, viết như một người không biết code đang mô tả ý tưởng.
- Chỉ có một đoạn cần chút kiến thức lập trình: phần mô tả cách mock dữ liệu test.
- Backend không bị ràng buộc công nghệ nào: cứ để AI tự chọn cho nhanh.
- Các system prompt bên trong ứng dụng cũng do AI tự viết. Các bạn chỉ đọc lại và chỉnh nếu kết quả lệch.

Quy trình chung:

```mermaid
flowchart LR
    A["Ý tưởng<br/>viết bằng lời thường"] --> B["Prompt gồm 2 phần:<br/>màn hình + dữ liệu mock"]
    B --> C["Coding agent<br/>sinh frontend, backend, mock"]
    C --> D["Chạy thử"]
    D --> E{"Đủ để cho người khác xem?"}
    E -- "Chưa" --> F["Prompt chỉnh từng điểm<br/>(dữ liệu, bố cục, luồng)"]
    F --> D
    E -- "Rồi" --> G["Demo, thu góp ý,<br/>ghi lại chỗ thiết kế còn thiếu"]
```

Một prompt POC gồm hai phần: phần ý tưởng viết bằng lời thường (màn hình có gì, bấm vào thì xảy ra chuyện gì), và phần mô tả dữ liệu mock. Prompt mẫu cho ví dụ sẽ làm ở phần sau:

```text
Tôi muốn làm một bản demo công cụ hỗ trợ nhân viên chăm sóc khách hàng của cửa hàng thiết bị máy tính.
Màn hình chia hai phần: bên trái là danh sách ticket và khung chat giữa nhân viên với khách,
bên phải là khung trợ lý AI. Khi bấm nút "Phân tích", AI đọc các tin nhắn gần nhất rồi hiển thị:
vấn đề của khách, sản phẩm liên quan, mức độ, các case study tương tự, một câu trả lời gợi ý
và sản phẩm nên đề xuất.

Dữ liệu chưa có thật, hãy mock bằng file JSON: danh sách ticket (thông tin chung và chi tiết hội thoại),
khoảng 10 case study đã xử lý thành công, và danh sách sản phẩm. Mỗi case study và mỗi sản phẩm
có thêm một trường tóm tắt ngắn tên là aiContext để gửi cho AI thay cho toàn bộ nội dung.

Phần gọi AI: backend gọi OpenRouter (https://openrouter.ai/api/v1/chat/completions),
model deepseek/deepseek-v4.1-flash, API key đọc từ biến môi trường OPENROUTER_API_KEY trong file .env.
Yêu cầu model trả về JSON theo schema cố định để giao diện đọc được. Công nghệ còn lại bạn tự chọn,
miễn chạy được bằng một lệnh trên máy tôi.
Nhân viên có thể mở case gốc theo ID. Nút chèn gợi ý chỉ điền vào bản nháp.
Nếu không tìm được case phù hợp, trả danh sách rỗng và gợi ý câu hỏi làm rõ.
```

Vài điều nên giữ khi làm POC:

- **Một prompt lớn, rồi nhiều prompt nhỏ.** Prompt đầu dựng khung, các prompt sau chỉnh từng điểm (đổi dữ liệu mock cho đúng ngành hàng, đổi bố cục, thêm một nút). Đừng cố viết prompt đầu thật hoàn hảo.
- **Vẫn commit Git từ đầu.** POC cũng có lúc AI sửa hỏng, và các bạn cần quay lại bản chạy được gần nhất. Thói quen này đã nói ở [Bài 2](02-coding-agent-va-cach-giao-viec.md).
- **Đặt giới hạn thời gian.** POC tốt là POC xong trong một hai buổi làm việc. Nếu các bạn bắt đầu lo về phân quyền, test, hiệu năng, tức là đang làm sản phẩm chứ không còn làm POC.

> **Lưu ý:** Code của POC là code dùng một lần. Khi ý tưởng được duyệt, các bạn giữ lại những gì POC dạy được (luồng màn hình, cấu trúc dữ liệu, prompt chạy tốt) và dựng lại hệ thống thật theo quy trình đầy đủ: kiến trúc rõ ràng, rule, plan, chia task. Đem thẳng code POC lên production là cách nhanh nhất để gánh một khối code không ai hiểu.

---

## POC giúp phát hiện chỗ thiếu trong thiết kế

POC không chỉ để cho người khác xem. Nó còn là cách rẻ nhất để chính các bạn kiểm tra một thiết kế. Ví dụ dưới đây lấy từ một dự án thực tế.

### Bài toán: quản lý thông số sản phẩm

Một hệ thống bán thiết bị điện máy, máy tính cần quản lý thông số kỹ thuật của sản phẩm (có nơi gọi là property, có nơi gọi là attribute, ở đây gọi là **spec**). Mình để AI khảo sát các cách lưu trữ bằng công cụ nghiên cứu (cách dùng xem [Bài 1](01-llm-va-prompting-co-ban.md)), kết hợp với nghiệp vụ, rồi thiết kế cấu trúc dữ liệu. Sau khi có cấu trúc database, mình cho AI sinh một trang web để thử xem cấu trúc đó dùng có ổn không.

Các ý chính của thiết kế:

| Thành phần | Giải quyết vấn đề gì |
|---|---|
| Đơn vị và nhóm đơn vị | Người dùng hay nhập sai đơn vị: cùng là tần số nhưng người ghi GHz, người ghi MHz, chữ hoa chữ thường lẫn lộn. Hệ thống quản lý đơn vị theo nhóm (dung lượng: B, KB, MB…; trọng lượng: từ gam đến tấn; độ phân giải…), kèm công thức quy đổi. Ý tưởng này tham khảo từ các hệ thống ERP. |
| Spec theo danh mục | Mỗi ngành hàng có một bộ thông số cơ bản. Từng spec được đánh dấu có xuất hiện trong search, trong filter, trong compare hay không. |
| Thông số tiêu biểu | Một số spec được trích ra để trưng bày nổi bật, ví dụ mức tiêu thụ điện năng. |
| Thông số trên thumbnail | Một số spec hiện ngay trên ảnh thumbnail của sản phẩm, ví dụ dung lượng pin. |
| Giá trị phổ biến (popular value) | Gợi ý các giá trị thường gặp để tránh nhập sai. |

Trên trang POC, người dùng kéo thả spec từ danh sách bên này sang bộ spec của danh mục bên kia, sắp xếp lại, bật tắt các cờ search, filter, compare.

### Nhìn bản chạy thật mới thấy chỗ thiếu

Lúc đầu thiết kế không có "giá trị phổ biến". Chỉ khi nhìn trang POC chạy, mình mới nhận ra: tần số quét của màn hình có đơn vị Hz và là một con số, nhưng người dùng vẫn có thể lỡ tay nhập một số rất lạ như 77, trong khi thực tế chỉ có các giá trị như 60, 120, 144. Kích thước màn hình cũng vậy. Từ đó thiết kế được bổ sung popular value.

Bài học: một bản thiết kế trên giấy luôn trông hợp lý. Chỗ thiếu chỉ lộ ra khi có người (kể cả chính các bạn) thao tác trên một màn hình thật. Với AI, chi phí để có màn hình đó chỉ là một prompt.

---

## POC trợ lý cho nhân viên chăm sóc khách hàng

### Ý tưởng

Đây **không phải** chatbot trả lời khách hàng. Đây là một **assistant hỗ trợ nhân viên đang chat với khách**. Nhân viên mới cần nắm thông tin kỹ thuật và các vấn đề đã từng xảy ra; ý tưởng là xây một kho tri thức gồm các **case study tiêu chuẩn**, tức những trường hợp tương tự đã được xử lý thành công, coi như bộ dữ liệu đào tạo chuẩn cho nhân viên. Trong lúc nhân viên chat, assistant đọc hội thoại, tìm case tương tự và gợi ý câu trả lời.

![Ticket có ảnh màn hình bị điểm chết ở bên trái, bên phải là case tương tự và câu trả lời gợi ý để chèn vào bản nháp](hinh/10-tro-ly-cham-soc.webp)

Trong màn hình mẫu, nhân viên có thể mở *Case 03* để kiểm tra căn cứ của gợi ý. Bấm *Insert draft* chỉ điền nội dung vào ô trả lời. Nhân viên còn phải xem lại điều kiện bảo hành của ticket hiện tại rồi quyết định có gửi hay không.

Làm hệ thống thật thì khá nặng về kỹ thuật (kho tri thức, RAG, realtime), nên bước đầu là dựng ý tưởng thành một giao diện để thử.

### Các bước dựng

1. **Lấy API key.** Tạo key trong trang quản lý của [OpenRouter](https://openrouter.ai/). Chọn model: bài này dùng `deepseek/deepseek-v4.1-flash`, một model rẻ, đủ sức cho việc đọc hội thoại và trả JSON. Danh sách model DeepSeek và giá theo từng nhà cung cấp nằm ở [openrouter.ai/deepseek](https://openrouter.ai/deepseek).
2. **Tạo thư mục project và file `.env`.**

   ```bash
   mkdir cs-assistant-poc && cd cs-assistant-poc
   git init
   printf 'OPENROUTER_API_KEY=YOUR_API_KEY\n' > .env
   printf '.env\nnode_modules\n' > .gitignore
   ```

3. **Mở coding agent trong thư mục đó** (với Claude Code là lệnh `claude`) và dán prompt mẫu ở phần trên.
4. **Để agent làm, trả lời các câu hỏi xin quyền** (tạo file, cài package, chạy lệnh). Agent sẽ sinh frontend, backend, các file JSON mock và system prompt cho từng tác vụ.
5. **Chạy thử theo lệnh agent đưa ra**, mở trình duyệt, chọn một ticket và bấm "Phân tích".
6. **Chỉnh dữ liệu mock.** Đây thường là chỗ duy nhất phải yêu cầu sửa: dữ liệu AI tự nghĩ ra hay chung chung. Một prompt ngắn là đủ:

   ```text
   Đổi dữ liệu mock cho đúng ngành thiết bị máy tính: ticket về màn hình, laptop, bàn phím, linh kiện.
   Mỗi case study phải có bước xử lý cụ thể và kết quả cuối cùng.
   ```

7. **Commit** khi đã có bản chạy được.

> **Lưu ý:** API key chỉ nằm ở backend và trong file `.env`. Đừng để agent nhúng key vào code frontend (ai mở DevTools cũng đọc được), và kiểm tra `.env` đã nằm trong `.gitignore` trước lần commit đầu tiên. Dữ liệu mock cũng phải là dữ liệu giả: không dán hội thoại thật của khách hàng vào một POC gọi API bên ngoài.

### Dữ liệu mock

AI sinh dữ liệu dưới dạng các file JSON:

- Danh sách ticket: một mảng thông tin chung và phần chi tiết hội thoại của từng ticket.
- Khoảng 10 case study chuẩn.
- Danh sách sản phẩm của ngành hàng.

### Luồng xử lý

```mermaid
flowchart TB
    A["Hội thoại giữa nhân viên và khách<br/>(lấy khoảng 5 tin nhắn gần nhất)"] --> C["Backend ghép prompt"]
    B["File JSON case study và sản phẩm<br/>(chỉ lấy id, title, aiContext)"] --> C
    C --> D["LLM gọi qua OpenRouter"]
    D --> E["Kết quả phân tích dạng JSON"]
    E --> F["Vấn đề, sản phẩm liên quan,<br/>mức độ, từ khoá, tag"]
    E --> G["Case study trùng khớp"]
    E --> H["Câu trả lời gợi ý"]
    E --> I["Sản phẩm đề xuất"]
```

Khi dùng thử:

1. Chọn một ticket rồi bấm phân tích. Nếu làm thành sản phẩm thật thì phần này chạy realtime, tức hai bên đang chat thì assistant phân tích tiếp luôn. Vì là POC nên một nút bấm là đủ.
2. Backend lấy khoảng 5 tin nhắn gần nhất, ghép với ngữ cảnh case study và sản phẩm, rồi gọi LLM. Mỗi tác vụ có system prompt riêng (phân tích ticket, phân tích chat) và một user prompt chứa phần ngữ cảnh.
3. LLM trả về JSON, giao diện đọc và hiển thị:
   - Vấn đề của khách, sản phẩm liên quan, mức độ, từ khoá.
   - Các case study mà AI chọn ra, kèm mức độ trùng khớp. Bấm vào để xem nội dung đầy đủ của case.
   - Một câu trả lời gợi ý, có nút để đưa thẳng câu trả lời vào khung chat.
   - Sản phẩm đề xuất và các tag do AI tự gắn.

### Vì sao phải bắt LLM trả về JSON

Yêu cầu LLM trả về JSON thay vì văn bản tự do là điểm mấu chốt để giao diện dùng được kết quả: code chỉ cần parse JSON rồi đổ từng trường vào đúng ô trên màn hình, không phải đoán cấu trúc câu trả lời.

Dùng **structured outputs** để ràng buộc cấu trúc dữ liệu qua `response_format`. Với ví dụ dưới đây, cấp biến `OPENROUTER_API_KEY` cho môi trường chạy lệnh. Dữ liệu giả gồm một ticket, một case đã xử lý và một sản phẩm.

```bash
curl https://openrouter.ai/api/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -d '{
    "model": "deepseek/deepseek-v4.1-flash",
    "messages": [
      { "role": "system", "content": "Bạn là trợ lý cho nhân viên chăm sóc khách hàng. Phân tích hội thoại và chọn case study, sản phẩm phù hợp từ danh sách được cung cấp." },
      { "role": "user", "content": "Khách: Màn hình M24 vừa mua có một điểm đỏ cố định.\nCase case-03: M24 có điểm chết, cần lấy ảnh và kiểm tra thời hạn bảo hành.\nSản phẩm mon-24: màn hình M24." }
    ],
    "response_format": {
      "type": "json_schema",
      "json_schema": {
        "name": "chat_analysis",
        "strict": true,
        "schema": {
          "type": "object",
          "properties": {
            "issue": { "type": "string", "description": "Vấn đề của khách, một câu" },
            "severity": { "type": "string", "enum": ["low", "medium", "high"] },
            "matchedCaseIds": { "type": "array", "items": { "type": "string" } },
            "suggestedReply": { "type": "string" },
            "recommendedProductIds": { "type": "array", "items": { "type": "string" } }
          },
          "required": ["issue", "severity", "matchedCaseIds", "suggestedReply", "recommendedProductIds"],
          "additionalProperties": false
        }
      }
    },
    "provider": { "require_parameters": true }
  }'
```

Chú ý hai trường `matchedCaseIds` và `recommendedProductIds`: model chỉ trả về `id`, phần nội dung đầy đủ do giao diện tự tra trong file JSON. Ở backend, so từng ID với tập ID thực sự đã gửi. JSON đúng kiểu vẫn có thể chứa ID không tồn tại. Với ticket quá ít dữ kiện, danh sách rỗng là kết quả hợp lệ. Nếu nhà cung cấp trả lỗi hoặc phản hồi bị cắt, giao diện cần cho thử lại và giữ nguyên bản nháp của nhân viên.

> **Lưu ý:** Trên OpenRouter, một model được nhiều nhà cung cấp phục vụ, và việc hỗ trợ structured outputs được tính theo từng nhà cung cấp chứ không theo model. Dòng `"provider": { "require_parameters": true }` yêu cầu OpenRouter chỉ chuyển request tới nơi hỗ trợ đủ tham số các bạn gửi. Nếu model các bạn chọn không có nhà cung cấp nào hỗ trợ, hãy lọc danh sách model theo `structured_outputs` trong [tài liệu structured outputs của OpenRouter](https://openrouter.ai/docs/features/structured-outputs), hoặc bỏ `response_format` và ghi rõ định dạng JSON trong system prompt, rồi để backend kiểm tra kết quả trước khi trả cho giao diện.

### Hai tình huống chạy thử

**Màn hình lỗi điểm chết.** Assistant nhận ra vấn đề, tìm được case study tương ứng, trong đó bước xử lý là đổi màn hình thay thế kèm một voucher. Vì vậy phần sản phẩm đề xuất đưa ra luôn một phụ kiện để khách dùng voucher đó. Chi tiết này không ai lập trình: nó đến từ việc model đọc được bước xử lý trong phần tóm tắt của case study.

**Tư vấn laptop cho sinh viên thiết kế đồ hoạ.** Assistant tóm tắt nhu cầu, tìm case study trùng khớp, soạn câu trả lời gợi ý và đề xuất ba sản phẩm: một laptop, một màn hình 4K (vì khách học thiết kế đồ hoạ, cần màu sắc chuẩn) và một bàn phím cơ.

Trong một POC, chuyện có một nút chưa chạy hay một màn hình còn lỗi là bình thường. Các bạn sửa những gì ảnh hưởng tới câu chuyện demo, phần còn lại để nguyên.

---

## Mẹo tiết kiệm context bằng trường AI context

Trong dữ liệu mock có một trường đặc biệt tên là **AI context** (`aiContext`): một câu tóm tắt ngắn của từng case study và từng sản phẩm, viết ra với mục đích duy nhất là để LLM đọc.

Khi ghép prompt, backend đọc cả mảng case study từ file JSON nhưng **chỉ lấy ra `id`, `title` và `aiContext`**. Phần chi tiết của case study không được gửi đi vì quá tốn token. Sản phẩm cũng vậy. LLM so sánh hội thoại với các tóm tắt này, trả về `id` của những mục trùng khớp, và giao diện dùng `id` đó để hiển thị nội dung đầy đủ.

Một phần tử trong prompt có dạng:

```json
{
  "id": "case-03",
  "title": "Màn hình lỗi điểm chết trong thời hạn bảo hành",
  "aiContext": "Khách báo điểm chết, đã đổi màn hình thay thế kèm voucher phụ kiện"
}
```

```mermaid
flowchart LR
    A["File JSON đầy đủ<br/>(mỗi case hàng trăm từ)"] --> B["Backend lọc:<br/>id + title + aiContext"]
    B --> C["Prompt gọn"]
    C --> D["LLM trả về danh sách id"]
    D --> E["Giao diện tra lại theo id<br/>để hiện nội dung đầy đủ"]
    A -.-> E
```

Vài điểm cần nhớ:

- Mẹo này giúp các bạn khỏi phải đưa toàn bộ dữ liệu vào context. Dù vậy, khi số bản ghi lên tới hàng trăm thì khối tóm tắt vẫn lớn, và các bạn trả tiền cho nó ở mọi lần gọi.
- Ở POC này, model vẫn đọc tóm tắt của **tất cả** các case. Khi kho lớn dần, các bạn có thể thêm bước truy xuất trước khi gọi model. Chẳng hạn, tìm theo mã sản phẩm, rồi xếp hạng các tóm tắt theo độ gần nghĩa với câu hỏi. Chỉ gửi các case được chọn, giữ lại ID để nhân viên mở bản đầy đủ. Cách chọn giữa tìm theo từ khoá và theo nghĩa có ở [phần truy xuất của Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md#full-text-vector-và-hybrid-search).
- Chất lượng của câu tóm tắt quyết định chất lượng tìm kiếm. Một `aiContext` tốt nêu được tình huống và cách xử lý, không chép lại tiêu đề. Các bạn có thể cho AI sinh trường này hàng loạt rồi đọc lại.
- POC ở trên không có vector database: nó chỉ đọc file JSON và ghép prompt. Với vài chục bản ghi, cách này đủ dùng và dễ hiểu hơn nhiều.

---

## Ba điều kiện để AI sửa được lỗi

Khi AI sinh code bị lỗi và sửa mãi không được, nhất là với ngôn ngữ mình không rành, thì xử lý thế nào? Vấn đề này gồm ba thứ.

![Chiếc ghế ba chân đỡ laptop, mỗi chân gắn một biểu tượng: người biết code, model mạnh và bàn tay đưa đủ context](hinh/10-ba-dieu-kien.webp)

```mermaid
flowchart TB
    Q["AI sửa mãi không hết lỗi"] --> A["1. Con người biết code<br/>để xử lý khi AI bó tay"]
    Q --> B["2. Model đủ mạnh"]
    Q --> C["3. Kỹ năng dùng AI:<br/>đưa đủ và đúng thông tin,<br/>kiểm soát hướng đi"]
```

### 1. Người dùng phải biết code

Đây là điều kiện tiên quyết. Nếu AI làm sai, con người vẫn phải xử lý được. Thông thường AI làm trước; phần nào khó hoặc AI bó tay thì mình tự xử lý. Các bạn không cần giỏi hơn AI ở mọi thứ, nhưng phải đọc được code nó viết, đọc được thông báo lỗi và biết lỗi nằm ở tầng nào.

### 2. Model phải đủ mạnh

Dùng model quá yếu thì gặp rất nhiều hạn chế, và dù prompt khéo tới đâu cũng không bù được. Với việc sửa lỗi trong một codebase thật, hãy dùng model thuộc nhóm mạnh của các hãng, ví dụ Claude Sonnet 5.5 hoặc Opus 5.5 ([bảng model của Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview)). Model rẻ hợp với những việc đơn giản và lặp lại, như phần phân tích hội thoại trong POC ở trên.

### 3. Kỹ năng dùng AI: đưa đủ và đúng thông tin

Để sửa được lỗi, AI cần có đầy đủ những thứ nó cần, và những thứ đó phải **đúng**.

Ví dụ kinh điển: backend đang chạy ở port 5000 nhưng các bạn lại nói với AI rằng backend chạy ở port 3000 và ép nó sửa theo hướng đó. Nó có chạy mấy chục lần thì vẫn vậy. Nó sẽ kết luận backend ở port 3000 không tồn tại, hoặc gọi nhầm sang một backend khác đang chiếm port 3000 và nhận về dữ liệu không liên quan. Các bạn hỏi vì sao dữ liệu không đúng, nó lại sửa tiếp, và cả hai bị kẹt trong một vòng lặp. Mình đã thấy chuyện này xảy ra trong thực tế.

Khi AI đã sửa hai ba lần mà lỗi vẫn còn, đừng bấm "sửa tiếp". Hãy dừng lại và đi qua danh sách này:

| Kiểm tra | Câu hỏi cần trả lời |
|---|---|
| Dữ kiện mình đưa | Port, đường dẫn, tên biến môi trường, phiên bản thư viện mình nói với AI có đúng với máy đang chạy không? |
| Thứ AI nhìn thấy | AI có đọc được thông báo lỗi đầy đủ, log, kết quả lệnh không, hay mình chỉ mô tả lại bằng lời? |
| Tài liệu | Lỗi có liên quan tới thư viện mà model nhớ theo phiên bản khác không? Nếu có, đưa link tài liệu hoặc dùng MCP nạp tài liệu ([Bài 4](04-mcp-noi-agent-voi-cong-cu.md)). |
| Context | Hội thoại đã quá dài và đầy những lần thử sai chưa? Nếu rồi, mở hội thoại mới và tóm tắt lại vấn đề. |
| Hướng đi | AI đang chữa triệu chứng hay tìm nguyên nhân gốc? Yêu cầu nó giải thích nguyên nhân trước khi sửa. |

Ngoài ra, source code được tổ chức chuẩn (file chia nhỏ, kiến trúc rõ, có rule) thì AI ít rơi vào các tình huống này hơn hẳn. Đó là nội dung của [Bài 5](05-kien-truc-code-va-rules.md).

### Ví dụ thực tế: AI làm hỏng store

Mình gặp một lỗi do AI gây ra trong một trang dùng thư viện state management:

1. Mình yêu cầu AI sửa một số thứ trên trang.
2. Chạy lên thì Next.js báo lỗi vòng lặp vô hạn. Nguyên nhân bề mặt: store phát một action, một subscription ở chỗ khác nhận được rồi lại bắn ngược về store, tạo thành vòng lặp.
3. Mình yêu cầu AI kiểm tra lại và **tìm nguyên nhân gốc**, chưa sửa vội. AI chỉ ra lỗi nằm ở cách tách phần subscription của store.
4. Sau khi AI sửa xong, mình chạy thêm một prompt yêu cầu **cập nhật rule**, để lần sau AI không lặp lại.

Bước 4 là kỹ năng cần để ý: sửa xong lỗi chưa phải là xong. Phần tiếp theo nói kỹ về nó.

---

## Memory và cách biến lỗi thành rule

Mỗi hội thoại mới, AI bắt đầu với một context trống. Lỗi nó gây ra hôm qua, hôm nay nó không nhớ. Muốn AI không lặp lại lỗi cũ thì bài học phải được ghi ở một nơi mà công cụ sẽ nạp lại vào context. Nơi đó gọi chung là **memory**.

### Bốn chỗ để ghi

| Cơ chế | Ai viết | Dùng cho việc gì |
|---|---|---|
| File hướng dẫn của project (`AGENTS.md`, `CLAUDE.md`, project rule) | Các bạn, hoặc AI viết theo yêu cầu và các bạn duyệt | Quy tắc mà cả team và mọi phiên làm việc phải theo. Nằm trong Git. |
| Memory tự động của agent | Agent tự ghi | Sở thích cá nhân, những lần các bạn sửa lưng nó. Nằm trên máy của từng người. |
| Thư mục memory tự tạo trong project | AI ghi theo workflow các bạn quy định | Nhật ký lỗi, quyết định kỹ thuật, ghi chú dài không muốn nhét vào file hướng dẫn. |
| Memory của ứng dụng chat | Ứng dụng tự ghi, hoặc ghi khi các bạn bảo | Thông tin về các bạn và cách các bạn muốn được trả lời, dùng khi chat chứ không dùng cho coding agent. |

**File hướng dẫn.** Đây là cơ chế chính, đã học ở [Bài 3](03-context-engineering-cho-du-an.md) và [Bài 5](05-kien-truc-code-va-rules.md). `AGENTS.md` là định dạng mở được nhiều công cụ cùng đọc ([agents.md](https://agents.md/)); Claude Code dùng `CLAUDE.md`, và đọc luôn `AGENTS.md` khi project không có `CLAUDE.md`. Nếu project có cả hai, các bạn viết một dòng `@AGENTS.md` trong `CLAUDE.md` để dùng chung một nội dung. Với Codex, tài liệu ghi các file `AGENTS.md` được ghép theo chuỗi từ thư mục cấu hình cá nhân (`~/.codex`) xuống thư mục đang làm việc, và có giới hạn tổng dung lượng (mặc định 32 KiB), nên file dài quá sẽ bị cắt.

**Memory tự động của agent.** Claude Code có **auto memory**: trong lúc làm việc, nó tự ghi lại những điều đáng nhớ (vai trò và sở thích của các bạn, những lần các bạn chỉnh nó, quyết định của dự án mà code không thể hiện) vào thư mục `~/.claude/projects/<project>/memory/`. File `MEMORY.md` trong đó là mục lục, được nạp ở đầu mỗi phiên (200 dòng đầu hoặc 25 KB đầu); các file chi tiết được đọc khi cần. Khi các bạn gõ "hãy nhớ rằng test API cần Redis chạy sẵn", Claude ghi vào auto memory; muốn ghi vào file hướng dẫn thì nói rõ "thêm điều này vào CLAUDE.md". Lệnh `/memory` cho xem, sửa các file này và bật tắt auto memory. Codex có tính năng tương tự tên là Memories, mặc định tắt, bật bằng `memories = true` trong mục `[features]` của `config.toml`. Chi tiết về `CLAUDE.md` và memory của Claude Code xem [Bài 7](07-claude-code-co-ban.md).

**Thư mục memory tự tạo.** Các bạn tạo một thư mục (ví dụ `ai-doc/memory/`), quy định trong file hướng dẫn rằng AI phải đọc file liên quan trước khi làm và ghi lại sau khi xử lý xong một lỗi đáng nhớ. Cách này chạy được ở mọi công cụ và nằm trong Git, đổi lại nó phụ thuộc vào việc agent có chịu mở file hay không. Spec Kit ở [Bài 9](09-spec-driven-development-voi-spec-kit.md) cũng dùng đúng ý tưởng này cho file constitution.

**Memory của ứng dụng chat.** ChatGPT và ứng dụng Claude đều tự ghi nhớ thông tin về các bạn qua các lần chat, và các bạn có thể bảo thẳng "hãy nhớ điều này".

- ChatGPT: quản lý ở Settings → Personalization → Memory. Có hai nguồn chính là **saved memories** (những điều được lưu lại) và **reference chat history** (tham chiếu các hội thoại cũ).
- Claude: quản lý ở Settings → Your Claude, với công tắc "Generate memory from chats". Memory được chia theo chủ đề (Topics), xem và sửa được từng mục; mỗi project có memory riêng.

Cả hai đều có chế độ chat không dùng và không ghi memory (Temporary Chat ở ChatGPT, incognito chat ở Claude), hữu ích khi các bạn hỏi một việc không muốn nó ảnh hưởng tới các câu trả lời sau. Tên menu có thể khác theo gói và nền tảng, xem [Memory FAQ của OpenAI](https://help.openai.com/en/articles/8590148-memory-faq) và [hướng dẫn memory của Claude](https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context).

> **Lưu ý:** Memory tự động là thứ trợ nhớ, không phải nơi đặt quy tắc. Nó nằm trên máy của riêng các bạn, đồng nghiệp không có, và các bạn không kiểm soát chính xác nó ghi gì. Quy tắc mà cả team phải theo thì đặt trong `AGENTS.md` hoặc `CLAUDE.md` và commit vào Git. Tài liệu của Codex cũng nói thẳng điều này.

### Memory cũng chỉ là context

Mọi loại memory đều hoạt động theo một cách: khi phiên bắt đầu, nội dung được nạp vào context của model. Từ đó có hai hệ quả:

- **Memory chiếm chỗ ở mọi lần chạy.** File càng dài thì càng tốn token và model càng dễ bỏ sót chỉ dẫn trong đó. Tài liệu Claude Code khuyên giữ mỗi file `CLAUDE.md` dưới 200 dòng.
- **Memory là lời dặn, không phải cơ chế cưỡng chế.** Theo tài liệu Claude Code, `CLAUDE.md` được đưa vào như một tin nhắn nằm sau system prompt; model đọc và cố làm theo, nhưng không có gì bảo đảm tuyệt đối. Việc nào bắt buộc phải chặn (ví dụ cấm sửa một thư mục) thì dùng hook, xem [Bài 8](08-claude-code-skills-subagent-hooks.md).

Nguồn: [How Claude remembers your project](https://code.claude.com/docs/en/memory), [tài liệu AGENTS.md của Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

### Quy trình biến lỗi thành rule

```mermaid
flowchart LR
    A["AI gây lỗi"] --> B["Yêu cầu tìm<br/>nguyên nhân gốc"]
    B --> C["Sửa và kiểm tra lại"]
    C --> D["Yêu cầu viết thành rule ngắn"]
    D --> E["Con người đọc, cắt gọt"]
    E --> F["Commit file rule"]
    F --> G["Hội thoại mới:<br/>giao việc tương tự để thử"]
```

Prompt cho bước viết rule có thể ngắn như sau:

```text
Lỗi vừa rồi có nguyên nhân gốc là gì? Hãy viết thành một rule ngắn gọn, nêu rõ nên làm gì và không nên làm gì,
rồi thêm vào file hướng dẫn của project (AGENTS.md) để lần sau không lặp lại. Không chép lại thông báo lỗi.
```

Với lỗi store ở phần trước, rule ghi vào file hướng dẫn trông như thế này:

````markdown
## State management

- Subscription của store chỉ được đọc state và cập nhật giao diện. Không dispatch action trong subscription.
- Nếu một thay đổi state cần kéo theo thay đổi khác, xử lý trong chính action đó, không tạo subscription mới.
- Khi tách store thành nhiều phần, mỗi phần có đúng một nơi đăng ký subscription. Xem `src/stores/README.md`.
````

Một rule tốt có ba đặc điểm:

- **Mô tả nguyên nhân gốc và cách làm đúng**, không chép thông báo lỗi và không kể lại chuyện đã xảy ra.
- **Đúng cho cả project**, không chỉ đúng cho một file. Rule chỉ áp dụng cho một vùng code thì đặt vào rule theo đường dẫn hoặc `AGENTS.md` của thư mục con ([Bài 5](05-kien-truc-code-va-rules.md)).
- **Ngắn.** Sau khi AI ghi xong, các bạn đọc lại: AI rất hay viết dài và thêm những điều hiển nhiên. Cắt đi.

Cứ vài tuần, các bạn đọc lại toàn bộ file hướng dẫn một lần. Rule nào model hiện tại đã tự làm đúng mà không cần nhắc thì xoá. File hướng dẫn chỉ nên chứa những điều mà thiếu nó thì AI làm sai.

---

## Chọn ngôn ngữ khi sinh code bằng AI

Chi phí token cũng phụ thuộc vào ngôn ngữ lập trình: cùng một chức năng, ngôn ngữ dài dòng hơn thì AI phải sinh nhiều token hơn, và token đầu ra là loại đắt nhất. Bảng dưới đây là **kinh nghiệm cá nhân** của mình với ba ngôn ngữ hay dùng cho backend, không phải kết quả đo.

| Ngôn ngữ | Ưu điểm khi sinh code bằng AI | Nhược điểm |
|---|---|---|
| Python | Ngắn gọn, thuộc nhóm ít tốn token. Model viết Python rất quen tay. | Dynamic: nhiều lỗi về kiểu dữ liệu tới lúc chạy mới lộ, nếu không dùng type hint và công cụ kiểm tra kiểu. |
| Go | Static, có compiler bắt lỗi sớm, code sinh ra **ổn định và an toàn** hơn. | Dài hơn thấy rõ: xử lý lỗi tường minh bằng `if err != nil`, nhiều chỗ phải viết vòng lặp tay. |
| JavaScript / TypeScript | Một ngôn ngữ cho cả frontend và backend, hệ sinh thái lớn. | JavaScript thuần là dynamic, lỗi lộ ra lúc chạy. TypeScript khắc phục điều đó, đổi lại code dài hơn một chút vì có khai báo kiểu. |

Gợi ý của mình: muốn tiết kiệm token và làm nhanh (POC, script, công cụ nội bộ) thì chọn Python; muốn một backend chạy lâu dài, ổn định thì chọn Go hoặc TypeScript và chấp nhận tốn token hơn.

Các phép đo công khai ủng hộ hướng nhận định này:

- Một phép so sánh trên các lời giải của Rosetta Code cho 19 ngôn ngữ phổ biến, dùng tokenizer của GPT-4, cho thấy các ngôn ngữ dynamic nhìn chung tốn ít token hơn ngôn ngữ static, và khoảng cách giữa ngôn ngữ gọn nhất với ngôn ngữ dài nhất trong danh sách là khoảng 2,6 lần. Python không phải ngôn ngữ gọn nhất trong phép đo này. Tác giả ghi rõ đây là so sánh minh hoạ, không phải nghiên cứu khoa học. Nguồn: [Which programming languages are most token-efficient?](https://martinalderson.com/posts/which-programming-languages-are-most-token-efficient/)
- Một nghiên cứu về coding agent cho năm model giải cùng bộ bài bằng Python, Java, Rust và OCaml rồi đếm token. Python là ngôn ngữ tốn ít token nhất ở cả năm model; Java và Rust tốn khoảng 1,2 đến 1,6 lần so với Python ở phần lớn model được thử. Nghiên cứu này không đo Go hay JavaScript. Nguồn: [The Best Programming Language for Tokenmaxxing](https://arxiv.org/abs/2607.22807).

Hai điều cần nhớ khi dùng những con số này:

- **Token cho một lần sinh code không phải toàn bộ chi phí.** Ngôn ngữ static cho AI phản hồi sớm từ compiler, nhờ đó bớt số vòng sửa lỗi lúc chạy. Sinh ít token hơn ở lần đầu chưa chắc dẫn tới tổng chi phí thấp hơn.
- **Ngôn ngữ mà team các bạn đọc được quan trọng hơn vài chục phần trăm token.** Quay lại điều kiện thứ nhất ở phần trước: nếu không ai trong team đọc nổi code AI viết thì chi phí thật sẽ nằm ở những lần AI bó tay.

---

## Làm giao diện trước hay backend trước

Mình thường **làm giao diện trước, backend sau**:

- Giao diện là phần khó và tốn thời gian, vì có quá nhiều biến thể và có yếu tố đẹp xấu. Làm trước để chỉnh giao diện và logic hiển thị cho xong, với dữ liệu mock.
- Backend là phần kiểm soát được nhiều hơn (đầu vào, đầu ra rõ ràng, test được), nên để sau.

Lý do quan trọng hơn: **có giao diện rồi thì thiết kế API đúng hơn**. Quay lại trang quản lý spec ở đầu bài. Nếu làm backend trước rồi mới gắn giao diện vào, các bạn rất hay gặp cảnh phía frontend quay lại nhờ sửa API:

- Người dùng kéo một loạt spec vào rồi mới bấm Lưu, nhưng backend chỉ có API thêm từng cái một. Frontend phải lặp qua danh sách và gọi N request.
- Người dùng muốn tick vào một ô là tự lưu (auto save), và backend cần một API chỉ cập nhật đúng một trường thay vì bắt gửi lại cả bản ghi.

Khi đã có giao diện, các bạn đưa cho AI và nó nhìn ra được những điều này: thao tác nào cần API xử lý theo lô (batch), thao tác nào chỉ cần nhận vài trường. Prompt có thể viết như sau:

```text
Đọc toàn bộ thư mục frontend, liệt kê mọi thao tác của người dùng có đọc hoặc ghi dữ liệu
(hiện đang dùng dữ liệu mock). Với mỗi thao tác, đề xuất một API: method, đường dẫn, dữ liệu gửi lên,
dữ liệu trả về. Gộp các thao tác lưu hàng loạt thành API batch. Chưa viết code, chỉ viết tài liệu API
để tôi duyệt.
```

Tài liệu API được duyệt xong thì trở thành đầu vào cho bước sinh backend. Đây chính là thứ tự của hai demo trong khoá: [Bài 7](07-claude-code-co-ban.md) dựng frontend của mạng xã hội nhỏ, [Bài 8](08-claude-code-skills-subagent-hooks.md) sinh backend cho nó. Trang POC ở đầu bài cũng đi theo đường đó: giao diện với dữ liệu mock có trước, backend thật đến sau.

---

## Tổng kết khoá học: một quy trình làm việc hoàn chỉnh

Mười bài trước dạy từng mảnh. Khi làm một dự án thật, các mảnh đó nối với nhau thành một quy trình.

```mermaid
flowchart TB
    S["Ý tưởng hoặc yêu cầu"] --> P["POC: dựng nhanh giao diện + mock<br/>để chốt ý tưởng (Bài 10)"]
    P --> R["Nghiên cứu giải pháp bằng công cụ research,<br/>viết prompt rõ ràng (Bài 1)"]
    R --> C["Dựng context cho dự án:<br/>AGENTS.md / CLAUDE.md, ai-doc,<br/>plan và chia task (Bài 3)"]
    C --> K["Chốt kiến trúc code và rule (Bài 5)"]
    K --> M["Gắn MCP: tài liệu mới, database (Bài 4)"]
    M --> D{"Tính năng lớn,<br/>nhiều người cùng làm?"}
    D -- "Có" --> SP["Spec-driven: spec, plan, tasks (Bài 9)"]
    D -- "Không" --> I["Giao task cho coding agent,<br/>mỗi task một hội thoại (Bài 2, Bài 7)"]
    SP --> I
    I --> V["Review: subagent, hook,<br/>con người đọc diff (Bài 8)"]
    V --> G{"Đạt?"}
    G -- "Chưa" --> F["Sửa lỗi theo ba điều kiện,<br/>biến lỗi thành rule (Bài 10)"]
    F --> I
    G -- "Rồi" --> CM["Commit, sang task tiếp theo"]
    CM --> I
    F -.-> K
```

Khi thiết kế tính năng AI cho sản phẩm, các bạn có thể dùng lại cách trợ lý ở [Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md) chọn ghi chú để nạp vào context. Với POC chăm sóc khách hàng, một đoạn cần tra cứu là một case đã xử lý, còn người quyết định gửi câu trả lời là nhân viên đang phụ trách ticket.

Mỗi bài đóng góp gì vào quy trình:

| Bài | Đóng góp vào quy trình |
|---|---|
| [Bài 0](00-gioi-thieu-khoa-hoc.md) | Chọn công cụ và đường gọi model hợp túi tiền; biết AI làm tốt gì, dở gì để giao đúng việc. |
| [Bài 1](01-llm-va-prompting-co-ban.md) | Hiểu token và context window; viết prompt rõ; dùng công cụ nghiên cứu trước khi quyết định giải pháp. |
| [Bài 2](02-coding-agent-va-cach-giao-viec.md) | Hiểu vòng lặp agent và chi phí; thói quen nền: Git, hội thoại mới cho việc mới, đưa tài liệu. |
| [Bài 3](03-context-engineering-cho-du-an.md) | Master context, thư mục `ai-doc`, nạp context theo nhu cầu; quy trình nghiên cứu → plan → chia task. |
| [Bài 4](04-mcp-noi-agent-voi-cong-cu.md) | Cho agent tài liệu mới và quyền truy cập database, một cách an toàn và không phí context. |
| [Bài 5](05-kien-truc-code-va-rules.md) | Kiến trúc rõ để AI sửa đúng chỗ; rule để AI làm đúng cách ở mọi phiên. |
| [Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md) | Chạy trợ lý thường trực, giới hạn quyền của tool, thử memory qua hai phiên và kiểm tra bản tin theo lịch. |
| [Bài 7](07-claude-code-co-ban.md) | Làm việc hằng ngày với một CLI agent: quyền, plan mode, quản lý context, dựng frontend. |
| [Bài 8](08-claude-code-skills-subagent-hooks.md) | Đóng gói việc lặp lại thành skill, tách context bằng subagent, cưỡng chế bằng hook, sinh backend. |
| [Bài 9](09-spec-driven-development-voi-spec-kit.md) | Quy trình có văn bản cho tính năng lớn: spec, plan, tasks trước khi viết code. |
| Bài 10 (bài này) | POC để chốt ý tưởng; xử lý khi AI bị kẹt; memory và vòng lặp biến lỗi thành rule. |

Nếu phải rút cả khoá về vài nguyên tắc, thì đó là:

1. **Context quyết định kết quả.** Cùng một model, đưa đúng và đủ thông tin thì ra kết quả tốt; đưa thiếu, đưa sai hoặc đưa thừa thì hỏng. Gần như mọi kỹ thuật trong khoá (rule, `ai-doc`, MCP, subagent, trường AI context) đều là cách quản lý context.
2. **Chia nhỏ.** File nhỏ, task nhỏ, hội thoại ngắn. Việc càng lớn thì càng cần plan và chia task trước khi cho AI viết code.
3. **Đưa tài liệu đúng từ đầu.** AI đã đi sai hướng thì quay đầu rất khó; dừng sớm và đưa tài liệu rẻ hơn nhiều so với sửa mãi.
4. **Con người kiểm tra.** Đọc diff, chạy thử, không tin dấu tick "đã xong" hay test do chính AI viết cho code của nó.
5. **Mỗi lỗi là một rule.** Dự án càng chạy lâu, bộ rule càng sát, AI càng ít sai. Đây là thứ tích luỹ được và không mất đi khi đổi model.

---

## Lộ trình tự học tiếp

Kiến thức về AI coding cũ rất nhanh ở tầng công cụ và rất bền ở tầng nguyên lý. Lộ trình dưới đây ưu tiên việc làm thật trên dự án của các bạn.

| Giai đoạn | Việc làm | Dấu hiệu đã xong |
|---|---|---|
| 1. Áp dụng vào một dự án thật | Chọn một project các bạn đang làm. Viết `AGENTS.md` (hoặc `CLAUDE.md`) từ code thật, gắn một MCP tài liệu, làm ba task liên tiếp bằng coding agent theo quy trình ở phần trên. | Có file hướng dẫn dưới 200 dòng trong Git, và ít nhất ba rule được sinh ra từ lỗi thật. |
| 2. Tự động hoá việc lặp lại | Tìm ba việc các bạn gõ đi gõ lại (review, viết test, cập nhật tài liệu API) và đóng gói thành skill hoặc subagent. | Mỗi việc chạy được bằng một lệnh, đồng nghiệp dùng lại được. |
| 3. Đưa AI vào sản phẩm | Lấy POC ở bài này (hoặc ý tưởng của các bạn) và nâng lên: thay file JSON bằng vector database, thêm đánh giá chất lượng câu trả lời trên một bộ câu hỏi mẫu. | Có một bộ 20 đến 30 câu hỏi mẫu kèm đáp án mong đợi, chạy lại được mỗi khi đổi prompt hoặc đổi model. |
| 4. Đào sâu | Tự viết một agent nhỏ bằng API (vòng lặp tool calling ở [Bài 1](01-llm-va-prompting-co-ban.md) và [Bài 2](02-coding-agent-va-cach-giao-viec.md)), tự viết một MCP server cho hệ thống nội bộ. | Giải thích được vì sao agent của mình tốn bao nhiêu token cho một task, và giảm được con số đó. |

Tài liệu nên đọc là tài liệu chính thức, vì nó được cập nhật theo công cụ:

- [Tài liệu Claude Code](https://code.claude.com/docs): memory, skills, subagent, hooks.
- [Model Context Protocol](https://modelcontextprotocol.io/): đặc tả và hướng dẫn viết MCP server.
- [agents.md](https://agents.md/): định dạng file hướng dẫn dùng chung giữa các công cụ.
- [Tài liệu Spec Kit](https://github.github.io/spec-kit/): quy trình spec-driven.
- Để gọi model từ backend của POC, tra định dạng request và response trong [tài liệu OpenRouter](https://openrouter.ai/docs). Để cho trợ lý nhận việc qua kênh chat, xem [hướng dẫn OpenClaw](https://docs.openclaw.ai/start/getting-started).

Cách theo kịp mà không bị cuốn: mỗi tháng dành một buổi đọc release notes của công cụ các bạn dùng hằng ngày, thử đúng một tính năng mới trên việc thật, giữ lại nếu nó giúp, bỏ nếu không. Các bạn không cần thử mọi công cụ mới ra.

---

## Lỗi thường gặp và mẹo

- **Biến POC thành sản phẩm.** POC chạy được không có nghĩa là code của nó dùng tiếp được. Giữ lại bài học, dựng lại theo quy trình đầy đủ.
- **Để lộ API key.** Key nằm trong `.env` ở backend, `.env` nằm trong `.gitignore`. Kiểm tra trước lần commit đầu tiên, và kiểm tra code frontend không chứa key.
- **Dùng dữ liệu thật cho POC.** Mock bằng dữ liệu giả. Hội thoại và thông tin khách hàng thật không nên đi qua một bản demo gọi API bên ngoài.
- **Để LLM trả văn bản tự do rồi cố parse.** Dùng structured outputs với JSON Schema, hoặc ít nhất ghi rõ định dạng JSON trong system prompt và kiểm tra kết quả ở backend.
- **Gửi toàn bộ dữ liệu vào prompt.** Với dữ liệu tham chiếu, chỉ gửi `id`, tiêu đề và trường tóm tắt; phần chi tiết tra lại theo `id`.
- **Đưa sai thông tin môi trường cho AI.** Nói sai port, sai đường dẫn hay sai trạng thái hệ thống sẽ khiến AI sửa theo hướng sai mãi. Kiểm tra lại dữ kiện mình cung cấp trước khi bắt AI sửa lần thứ n.
- **Bấm "sửa tiếp" quá ba lần.** Hội thoại đầy những lần thử sai làm AI càng rối. Mở hội thoại mới, tóm tắt vấn đề, đưa log đầy đủ.
- **Sửa xong lỗi rồi thôi.** Lỗi do AI gây ra mà không thành rule thì sẽ quay lại ở hội thoại sau.
- **Để file hướng dẫn và memory phình ra.** Chúng được nạp ở mọi phiên. Đọc lại định kỳ, cắt những dòng thừa.
- **Coi memory tự động là rule của team.** Nó nằm trên máy của riêng các bạn. Quy tắc chung phải ở trong file được commit.
- **Chọn ngôn ngữ chỉ vì ít token.** Ngôn ngữ mà team đọc và debug được quan trọng hơn.
- **Làm backend trước khi biết giao diện cần gì.** Dễ dẫn tới API thiếu batch, thiếu cập nhật từng phần, và phải sửa lại.
- **Dùng model đắt cho mọi việc.** Việc đơn giản và lặp lại (phân loại, tóm tắt, trích xuất JSON) chạy tốt với model rẻ; để dành model mạnh cho việc sinh và sửa code khó.

---

## Câu hỏi thường gặp

**Không biết code thì có dựng POC bằng AI được không?**
Được ở mức bản demo chạy trên máy: prompt POC viết hoàn toàn bằng lời thường. Nhưng ngay khi có lỗi mà AI không tự sửa được, hoặc khi muốn đưa lên cho người khác dùng, các bạn sẽ chạm điều kiện thứ nhất trong [Ba điều kiện để AI sửa được lỗi](#ba-điều-kiện-để-ai-sửa-được-lỗi). Biết code vẫn là lợi thế lớn nhất khi dùng AI để lập trình.

**POC có cần dùng model mạnh nhất không?**
Có hai chỗ dùng model. Model của coding agent (viết code cho POC) nên thuộc nhóm mạnh, vì nó quyết định POC có chạy ngay hay không. Model mà POC gọi bên trong (phân tích hội thoại, trả JSON) thì model rẻ là đủ, và vì gọi qua OpenRouter nên đổi model chỉ là đổi một chuỗi tên.

**Khi nào thì trường AI context không còn đủ và phải chuyển sang RAG?**
Khi khối tóm tắt gửi đi ở mỗi lần gọi trở nên lớn so với phần còn lại của prompt: tốn tiền ở mọi request và model bắt đầu chọn sót. Lúc đó các bạn embedding trường tóm tắt, tìm ra một nhóm nhỏ ứng viên bằng vector search, rồi mới gửi nhóm đó cho LLM. Xem [ví dụ truy xuất ghi chú ở Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md#memory-và-truy-xuất-kiến-thức-hoạt-động-thế-nào).

**AI sửa mãi không hết lỗi, mà mình lại không rành ngôn ngữ đó thì sao?**
Trước hết đi qua bảng kiểm tra ở phần [Ba điều kiện để AI sửa được lỗi](#ba-điều-kiện-để-ai-sửa-được-lỗi): phần lớn trường hợp là do dữ kiện sai hoặc AI không thấy log đầy đủ. Nếu vẫn kẹt, yêu cầu AI giải thích nguyên nhân gốc bằng lời trước khi sửa, và cân nhắc chuyển phần đó sang ngôn ngữ các bạn đọc được.

**Có cho AI tự cập nhật rule theo các lỗi đã gặp được không?**
Được. Sau mỗi lỗi, yêu cầu AI viết rule và ghi vào file hướng dẫn, rồi các bạn duyệt. Memory tự động của agent cũng tự ghi lại một phần những lần các bạn sửa lưng nó. Điều không nên làm là để AI tự ghi mà không ai đọc lại: file sẽ dài ra và chứa cả những điều sai.

**Nên ghi vào `AGENTS.md` hay `CLAUDE.md`?**
Nếu team dùng nhiều công cụ, viết nội dung chung vào `AGENTS.md` và để `CLAUDE.md` chỉ chứa dòng `@AGENTS.md` cùng vài chỉ dẫn riêng cho Claude Code. Nếu cả team chỉ dùng Claude Code thì một file `CLAUDE.md` là đủ.

**Có agent nào chuyên làm kiểm thử không?**
Coding agent làm được việc kiểm thử. Với test tự động trên website, cách phổ biến là gắn Playwright MCP, một MCP server cho phép agent điều khiển trình duyệt thật (mở trang, bấm nút, điền form, đọc nội dung). Với Claude Code, lệnh cài là `claude mcp add playwright npx @playwright/mcp@latest`; các công cụ khác khai báo lệnh `npx @playwright/mcp@latest` trong cấu hình MCP ([nguồn](https://github.com/microsoft/playwright-mcp)). Test logic và test theo use case thì agent tự viết, tự chạy và lập bảng kết quả. Nhớ rằng test do AI viết cho chính code của nó có thể sai cùng hướng với code, nên các bạn cần đọc danh sách test case.

**Có cần cấu hình gì đặc biệt cho công cụ để được kết quả như trong bài không?**
Không. Các ví dụ dùng công cụ gần như nguyên bản mặc định, chỉ đăng nhập rồi dùng. Kết quả đến từ prompt, tài liệu đưa vào và cách kiểm soát AI.

**AI thay đổi nhanh như vậy, có cần lo bị tụt lại không?**
Không cần FOMO. Tên model và công cụ đổi liên tục, nhưng nền tảng (prompt, context, rule, memory, cách kiểm soát agent) thì giữ nguyên. Nắm chắc nền tảng thì model càng tốt, các bạn dùng càng hiệu quả.

---

## Bài tập thực hành

**Bài 1: Dựng một POC bằng một prompt.** Chọn một ý tưởng trong công việc của các bạn (ví dụ công cụ gợi ý câu trả lời cho email khách hàng). Viết prompt bằng lời thường gồm hai phần như ở mục [Dùng AI để dựng POC nhanh](#dùng-ai-để-dựng-poc-nhanh): mô tả màn hình và mô tả dữ liệu mock dạng JSON; để AI tự chọn công nghệ. *Tiêu chí đạt:* ứng dụng chạy được trên máy bằng một lệnh; có ít nhất một màn hình hiển thị dữ liệu mock và một nút gọi LLM thật rồi hiển thị kết quả; LLM trả về JSON theo schema; API key không xuất hiện trong code frontend và trong Git.

**Bài 2: Áp dụng mẹo AI context và đo hiệu quả.** Trong POC ở bài 1 (hoặc một file JSON bất kỳ có khoảng 10 bản ghi dài), thêm cho mỗi bản ghi một trường tóm tắt một câu. Viết hai phiên bản prompt: một bản gửi toàn bộ dữ liệu, một bản chỉ gửi `id`, tiêu đề và trường tóm tắt, cùng yêu cầu LLM trả về `id` của các bản ghi phù hợp. *Tiêu chí đạt:* có bảng so sánh số token đầu vào của hai bản (lấy từ trường `usage` trong response hoặc trang thống kê của nhà cung cấp) trên ít nhất ba câu hỏi, và ghi rõ hai bản có chọn ra cùng các bản ghi hay không.

**Bài 3: Biến một lỗi thành rule.** Lần tới khi AI gây ra một lỗi trong project của các bạn, làm đủ quy trình ở mục [Quy trình biến lỗi thành rule](#quy-trình-biến-lỗi-thành-rule). *Tiêu chí đạt:* file hướng dẫn có thêm một rule không quá năm dòng, mô tả nguyên nhân gốc và cách làm đúng; trong một hội thoại mới, giao một việc tương tự và AI không lặp lại lỗi; rule đã được commit.

**Bài 4: Thiết kế API từ giao diện.** Lấy một giao diện đang chạy bằng dữ liệu mock (POC ở bài 1, hoặc frontend của [Bài 7](07-claude-code-co-ban.md)). Dùng prompt ở mục [Làm giao diện trước hay backend trước](#làm-giao-diện-trước-hay-backend-trước) để AI liệt kê thao tác và đề xuất API. *Tiêu chí đạt:* có một tài liệu API mà mỗi thao tác ghi dữ liệu trên giao diện đều có API tương ứng; các bạn chỉ ra được ít nhất một API batch hoặc API cập nhật từng phần mà nếu thiết kế backend trước thì nhiều khả năng đã bỏ sót.

**Bài 5: Vẽ quy trình của riêng các bạn.** Dựa vào sơ đồ ở mục [Tổng kết khoá học: một quy trình làm việc hoàn chỉnh](#tổng-kết-khoá-học-một-quy-trình-làm-việc-hoàn-chỉnh), viết một trang mô tả quy trình làm việc với AI cho project hiện tại của các bạn: công cụ nào, file hướng dẫn nào, MCP nào, bước nào do người duyệt. *Tiêu chí đạt:* tài liệu nằm trong project (ví dụ `ai-doc/workflow.md`), có một sơ đồ mermaid, và một đồng nghiệp đọc xong làm được một task theo đúng quy trình đó mà không cần hỏi thêm.

---

## Tóm tắt

- **POC bằng AI:** một prompt viết bằng lời thường (mô tả màn hình và dữ liệu mock) cộng với một coding agent đủ để dựng bản demo có giao diện, dữ liệu mock và lời gọi LLM thật. Code POC là code dùng một lần; thứ giữ lại là bài học.
- **POC để kiểm tra thiết kế:** chỗ thiếu trong một thiết kế chỉ lộ ra khi thao tác trên màn hình thật, như trường hợp "giá trị phổ biến" của hệ thống quản lý spec.
- **POC trợ lý chăm sóc khách hàng:** assistant hỗ trợ nhân viên, không phải chatbot trả lời khách. Backend ghép hội thoại với danh sách case study và sản phẩm, gọi LLM qua OpenRouter, nhận JSON theo schema và đổ lên giao diện.
- **Mẹo AI context:** chỉ gửi `id`, tiêu đề và một trường tóm tắt ngắn; LLM trả về `id`, giao diện tra lại nội dung đầy đủ. Khi kho lớn hơn, có thể tìm trước theo mã sản phẩm hoặc theo nghĩa để thu hẹp số bản ghi gửi cho model.
- **Ba điều kiện để AI sửa được lỗi:** người dùng biết code, model đủ mạnh, và kỹ năng dùng AI (đưa đủ và đúng thông tin, kiểm soát hướng đi). Khi AI kẹt, kiểm tra dữ kiện mình đưa trước tiên.
- **Memory:** có bốn chỗ ghi (file hướng dẫn, memory tự động của agent, thư mục memory tự tạo, memory của ứng dụng chat). Tất cả đều là context được nạp lại, nên phải ngắn. Quy tắc của team đặt trong file được commit.
- **Biến lỗi thành rule:** tìm nguyên nhân gốc, sửa, viết rule ngắn, con người cắt gọt, commit, thử lại ở hội thoại mới.
- **Ngôn ngữ:** theo kinh nghiệm, Python thuộc nhóm ít tốn token, Go và TypeScript dài hơn nhưng ổn định hơn nhờ kiểm tra kiểu. Token của một lần sinh code không phải toàn bộ chi phí.
- **Thứ tự làm việc:** giao diện với dữ liệu mock trước, rồi để AI suy ra API và sinh backend theo giao diện.
- **Cả khoá trong một câu:** quản lý context cho tốt, chia nhỏ công việc, đưa tài liệu đúng từ đầu, tự kiểm tra kết quả, và biến mỗi lỗi thành một rule.

## Tự nghiệm thu project cuối khoá

Chọn một luồng người dùng và nhờ một người khác thử lại từ README của repo. Với POC trong bài, có thể chọn ticket về điểm chết màn hình và kiểm tra như sau:

| Thử trên bản chạy được | Dấu hiệu đạt |
|---|---|
| Phân tích ticket có case phù hợp | Nhân viên mở được đúng case gốc qua ID và thấy chi tiết làm căn cứ cho gợi ý. |
| Chuyển sang ticket có quá ít dữ kiện | Ứng dụng cho nhân viên biết còn thiếu thông tin. Mọi ID case do model đề xuất đều được đối chiếu với kho mẫu trước khi hiển thị. |
| Chèn câu gợi ý, sửa một câu rồi huỷ | Nội dung chỉ xuất hiện trong ô nháp. Lịch sử tin đã gửi vẫn như trước. |
| Ghi lại một kết quả sai và sửa | Repo có đầu vào tái hiện được, commit chứa thay đổi và kết quả chạy lại trên chính đầu vào đó. |

Với đề tài riêng, các bạn có thể thay các hàng trên bằng một luồng chính, một trường hợp thiếu dữ liệu và một lỗi đã sửa. Gửi kèm cách khởi động, dữ liệu mẫu và commit dùng để chạy thử để người đọc lặp lại được kết quả.

---

[← Bài trước](09-spec-driven-development-voi-spec-kit.md) · [Mục lục](README.md)
