# Bài 1: LLM và prompting cơ bản — token, context window, prompt và AI agent

[← Bài trước](00-gioi-thieu-khoa-hoc.md) · [Mục lục](README.md) · [Bài tiếp →](02-ai-agent-cho-lap-trinh.md)

Trước khi dùng AI để lập trình, các bạn cần hiểu thứ mình đang ra lệnh: một LLM sinh chữ như thế nào, token và context window là gì, và vì sao cùng một model mà người này dùng hiệu quả còn người kia thì không. Bài này đi nhanh qua phần lý thuyết về LLM, rồi dành phần lớn thời gian cho hai nội dung quan trọng nhất: **prompting** và **AI agent**. Phần thực hành dùng LM Studio với model chạy ngay trên máy, sau đó là cách dùng Perplexity, Sider và ChatGPT trong công việc hằng ngày.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [LLM hoạt động thế nào](#llm-hoạt-động-thế-nào)
- [Token và context window](#token-và-context-window)
- [Ba tham số sinh văn bản](#ba-tham-số-sinh-văn-bản)
- [Prompt engineering là gì](#prompt-engineering-là-gì)
- [Prompt cho công việc lập trình](#prompt-cho-công-việc-lập-trình)
- [Từ chatbot đến AI agent](#từ-chatbot-đến-ai-agent)
- [Context window khi agent làm việc](#context-window-khi-agent-làm-việc)
- [Thực hành với LM Studio](#thực-hành-với-lm-studio)
- [Gán vai trò và nhờ AI viết prompt](#gán-vai-trò-và-nhờ-ai-viết-prompt)
- [Dùng Perplexity để nghiên cứu](#dùng-perplexity-để-nghiên-cứu)
- [Tự làm lại luồng Spec Kit bằng prompt](#tự-làm-lại-luồng-spec-kit-bằng-prompt)
- [Sider, ChatGPT và cách chọn công cụ](#sider-chatgpt-và-cách-chọn-công-cụ)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu LLM sinh văn bản bằng cách dự đoán token tiếp theo trong một vòng lặp.
- Nắm được khái niệm token, tokenization, context window và điều gì xảy ra khi cuộc trò chuyện vượt quá context window.
- Biết ba tham số temperature, top-p, top-k ảnh hưởng thế nào đến câu trả lời, và khi nào mới cần đụng tới chúng.
- Viết được một prompt có context, mục tiêu, yêu cầu cụ thể, ràng buộc và định dạng output; áp dụng được cho việc lập trình.
- Phân biệt chatbot và AI agent, biết ba thành phần của một agent (model, memory, tools) và vai trò của system prompt.
- Tự chạy một model trên máy bằng LM Studio và dùng prompt để điều chỉnh hành vi của model yếu.
- Biết cách nhờ AI viết lại prompt cho mình, và cách tận dụng Perplexity, Sider, ChatGPT đúng thế mạnh của từng công cụ.

## Chuẩn bị

- Cài **LM Studio** (tải bản cài đặt tại [lmstudio.ai](https://lmstudio.ai)) và tải về một model nhẹ. Máy yếu thì các bạn dùng Gemma 3 bản 1B (bản lượng tử hoá 4 bit); bài này dùng thêm Qwen3 4B có thinking (hai model này là lựa chọn của khoảng quý 3 năm 2025). Các bước cài và tải model nằm ở phần [Thực hành với LM Studio](#thực-hành-với-lm-studio).
- Kiểm tra cấu hình máy. Theo tài liệu của LM Studio: trên macOS cần máy Apple Silicon (Mac chip Intel không được hỗ trợ) và nên có RAM từ 16 GB, máy 8 GB vẫn chạy được model nhỏ với context vừa phải; trên Windows cần CPU có tập lệnh AVX2, nên có RAM từ 16 GB và card rời từ 4 GB VRAM.
- Máy nhiều RAM thì kéo được context window lớn hơn. Nếu máy yếu, các bạn chọn model nhỏ hơn hoặc model không có thinking.
- Một tài khoản AI bất kỳ mà các bạn đang có (ChatGPT, Claude, Gemini, Perplexity…) để thử lại các prompt. Chưa mua công cụ nào thì dùng LM Studio miễn phí là đủ cho bài này.
- Không cần kiến thức toán hay machine learning.

---

## LLM hoạt động thế nào

LLM (Large Language Model) là một mô hình ngôn ngữ lớn, được huấn luyện trên một tập dữ liệu văn bản rất lớn. Kiến trúc đứng sau LLM là **Transformer**, do Google công bố năm 2017 trong bài báo "Attention Is All You Need". Bài báo dùng dịch máy làm bài toán thử nghiệm: có một văn bản tiếng Anh và cần dịch sang tiếng Việt, hoặc qua lại giữa các ngôn ngữ. Nhiều người vì thế nghĩ LLM sinh ra để dịch, nhưng dịch máy chỉ là bài toán thử nghiệm của bài báo, không phải mục tiêu của mọi LLM.

OpenAI kế thừa kiến trúc này để tạo ra các model **GPT** đầu tiên. Các model GPT được huấn luyện cho một việc tổng quát hơn nhiều: đoán phần văn bản tiếp theo. Chính việc đó là nội dung của mục ngay bên dưới. Năm 2025, nổi tiếng nhất trong dòng này là GPT-4 và GPT-5.

> **Lưu ý:** Tính đến tháng 11/2026, GPT-4 và GPT-5 không còn là model mới nhất của OpenAI. Theo trang Model Release Notes của OpenAI, GPT-4o và GPT-4.1 đã bị gỡ khỏi ChatGPT từ ngày 13/2/2026, GPT-5 cũng nằm trong diện ngừng, và ChatGPT hiện dùng dòng GPT-6; trên API, bản mới nhất được ghi nhận là GPT-6.2 Astra và GPT-6.2 Sol (17/11/2026). Tên model thay đổi rất nhanh, các bạn xem danh sách hiện hành tại [Model Release Notes của OpenAI](https://help.openai.com/en/articles/9624314-model-release-notes). Nguyên lý trong bài này không đổi theo tên model.

Ngày nay LLM được dùng để tạo nội dung, dịch, phân tích dữ liệu, nghiên cứu và hỏi đáp, viết code, và làm bộ não cho các hệ thống AI. Số lượng model hiện có là rất nhiều, bài này chỉ nhắc tới vài cái tên phổ biến nhất.

### Dự đoán token tiếp theo

Đầu vào của LLM thông thường là văn bản. Các model hiện nay nhận được cả hình ảnh và nhiều định dạng khác, nhưng nguyên lý ban đầu vẫn là làm việc trên văn bản.

Lấy ví dụ câu đầu vào là "The weather is very". Nhiệm vụ của model là hoàn tất câu này. Bên trong model có nhiều bước, nhưng bước gần cuối cùng là **token prediction**: model tính ra một bảng xác suất cho những chữ có thể xuất hiện tiếp theo. Chẳng hạn "sunny" được 87%, "nice" và vài chữ khác được phần nhỏ hơn. Chữ "sunny" được chọn, câu trở thành "The weather is very sunny".

Sau đó model lấy cả câu mới làm đầu vào và dự đoán chữ tiếp theo nữa. Cứ như thế cho tới khi hoàn tất câu trả lời. LLM chạy theo một vòng lặp.

Một chi tiết cần biết trước khi sang phần tham số: model không bắt buộc phải lấy chữ có xác suất cao nhất. Nó có thể bốc ngẫu nhiên trong nhóm các chữ ứng viên, theo tỷ lệ xác suất của chúng. Vì vậy cùng một câu hỏi, hai lần hỏi có thể cho hai câu trả lời khác nhau. Ba tham số temperature, top-p và top-k ở phần sau chính là các núm điều khiển bước bốc chọn này.

```mermaid
flowchart LR
    A["Input: The weather is very"] --> B["Tokenization"]
    B --> C["Model tính xác suất<br/>cho token tiếp theo"]
    C --> D["Chọn một token<br/>ví dụ: sunny"]
    D --> E{"Đã hoàn tất câu?"}
    E -- "Chưa" --> F["Nối token vào input"]
    F --> C
    E -- "Rồi" --> G["Trả về câu trả lời"]
```

---

## Token và context window

### Tokenization

Trước khi tính toán, model thực hiện **tokenization**: tách câu đầu vào thành các token. Gọi token là "chữ" thì không chính xác hoàn toàn, vì có những chữ dài bị tách thành hai token. Tuy vậy, cách dễ nhất để hình dung là coi một token xấp xỉ một chữ. Câu năm chữ là khoảng năm token.

Cách ước lượng này chỉ gần đúng với tiếng Anh. Theo hướng dẫn của OpenAI, với văn bản tiếng Anh thì một token ứng với khoảng bốn ký tự, tức khoảng ba phần tư một từ (100 token là khoảng 75 từ). Hướng dẫn đó cũng lưu ý rằng ở các ngôn ngữ khác, quan hệ giữa ký tự, từ và token có thể khác đi. Với tiếng Việt có dấu, các bạn đừng suy từ quy tắc tiếng Anh mà hãy dán thử một đoạn vào tokenizer để xem con số thật.

Các bạn có thể tự xem bằng trang **Tokenizer** của OpenAI:

1. Mở trang [platform.openai.com/tokenizer](https://platform.openai.com/tokenizer).
2. Dán một đoạn văn bản bất kỳ vào ô nhập.
3. Xem cách đoạn văn bị tách. Ví dụ, chữ "OpenAI" viết liền nhưng bị tách thành hai token ("Open" và "AI"), phần "'s" đứng sau nó là một token riêng, chữ "token" cũng có lúc bị tách làm hai.
4. Nhìn số token ở phía dưới. Ví dụ một đoạn văn 434 ký tự được đếm ra 86 token. Con số cần quan tâm là số token.
5. Chuyển sang chế độ xem **Token IDs** để thấy mỗi token được quy ra một con số định danh. Mỗi model có một tập từ vựng riêng và đã gán sẵn ID cho từng token, nên cùng một đoạn văn, model khác nhau có thể đếm ra số token khác nhau.

### Context window

Mỗi model có một **context window size**, tạm hiểu là kích thước cửa sổ token mà model xử lý được trong một lần. Ví dụ model có context window 8K thì chỉ làm việc được với khoảng 8.000 token. Vượt qua con số đó là vượt khả năng tính toán của model.

Năm 2025, các model mới thường có context window từ hơn 100K token, và có model lên tới một triệu token như Gemini.

> **Lưu ý:** Tính đến tháng 11/2026, context window một triệu token không còn là điểm riêng của Gemini. Theo tài liệu của Anthropic, toàn bộ dòng Claude hiện hành (Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5) đều có context window 1M token; theo trang model của Google, dòng Gemini 4 cũng là 1M. Con số của từng model xem tại [bảng model của Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview) và [trang model của Gemini](https://ai.google.dev/gemini-api/docs/models).

Điều quan trọng cần nhớ: context window tính cả những gì các bạn gửi vào lẫn những gì model sinh ra. Một cuộc trò chuyện cứ kéo dài mãi thì tới một lúc sẽ chạm ngưỡng.

Chạm ngưỡng rồi thì sao? Nhiều người nghĩ đơn giản là model dừng, không chạy nữa. Trên thực tế, kết quả phụ thuộc vào ứng dụng đứng giữa các bạn và model:

- Gọi thẳng API: request bị từ chối nếu phần input đã dài hơn context window, hoặc model dừng sinh giữa chừng khi chạm trần. Tài liệu của Anthropic mô tả đúng hai trường hợp này.
- Ứng dụng chat: thường bỏ bớt các lượt cũ nhất để chừa chỗ cho lượt mới, theo kiểu vào trước ra trước.
- Coding agent: thường tóm tắt phần đã làm rồi mới bỏ phần cũ.

Phần [Context window khi agent làm việc](#context-window-khi-agent-làm-việc) giải thích kỹ trường hợp thứ ba, và phần thực hành với LM Studio cho các bạn tận mắt thấy trường hợp thứ hai.

---

## Ba tham số sinh văn bản

Ba tham số dưới đây chủ yếu dành cho các bạn lập trình gọi LLM qua API hoặc tinh chỉnh model. Khi dùng các ứng dụng chat hay công cụ code thông thường, nhà cung cấp dịch vụ đã đặt sẵn và các bạn không chỉnh được, nên cũng không cần bận tâm nhiều.

### Temperature

**Temperature** là tham số được dùng nhiều nhất. Nó quyết định độ ngẫu nhiên (randomness), hay còn gọi là độ sáng tạo của model.

- Temperature càng thấp, model càng ít sáng tạo và càng nhất quán (tiếng Anh gọi là deterministic, tức kết quả gần như cố định). Hỏi "Thủ đô của Việt Nam là gì?" với temperature bằng 0, model gần như lần nào cũng trả lời y như nhau.
- Temperature càng cao, câu trả lời càng bay bổng và khác nhau giữa các lần.

Ví dụ với câu hỏi về thủ đô nước Pháp:

| Temperature | Câu trả lời |
|---|---|
| 0.2 | Ngắn gọn: thủ đô là Paris, thêm một ý rồi hết |
| 0.7 | Dài dòng hơn |
| 1.2 | Bắt đầu "văn chương", thêm thắt nhiều chi tiết như đang viết tiểu thuyết |

Đọc bảng này cần lưu ý một điểm: temperature không trực tiếp điều khiển độ dài. Nó chỉ làm phân bố xác suất "phẳng" hơn, khiến những chữ ít khả năng cũng có cơ hội được chọn. Câu trả lời trong ví dụ dài ra là hệ quả của việc model bắt đầu thêm thắt, không phải vì có một núm chỉnh độ dài. Muốn câu trả lời ngắn hay dài, các bạn nói thẳng trong prompt ("trả lời trong ba câu") hoặc giới hạn số token output.

Cách chọn:

- Việc cần tính đúng đắn, cần suy luận chính xác, trả lời sự thật, viết code: đặt temperature thấp. Nhiều tài liệu ghi mức khoảng 0.4 trở xuống, nhưng theo kinh nghiệm của mình 0.4 vẫn còn cao; mình thường đặt 0 hoặc 0.1.
- Việc cần sáng tạo: đặt temperature cao.

Hai điều cần biết thêm để không hiểu quá lời khuyên trên:

- Temperature thấp làm câu trả lời ổn định hơn, không làm nó đúng hơn. Model vẫn có thể trả lời sai một cách rất nhất quán. Tài liệu của Anthropic cũng ghi rõ `temperature = 0` chưa bao giờ bảo đảm output giống hệt nhau giữa các lần gọi.
- Con số phù hợp tuỳ từng model, nên hãy đọc khuyến nghị của nhà phát hành trước khi đặt. Ví dụ model card của Qwen3 (model dùng trong phần thực hành) khuyến nghị temperature 0.6 khi bật thinking và dặn không dùng greedy decoding, tức không nên ép về 0.

> **Lưu ý:** Tính đến tháng 11/2026, với nhiều model đời mới, các bạn không còn được chỉnh các tham số này qua API. Hướng dẫn chuyển đổi của Anthropic yêu cầu bỏ hẳn `temperature`, `top_p`, `top_k` khỏi request khi dùng các model như Claude Opus 5.5 và Sonnet 5 (gửi kèm sẽ nhận lỗi 400), và khuyên điều khiển hành vi bằng prompt. Phía OpenAI, lập trình viên trên diễn đàn chính thức cũng ghi nhận dòng GPT-5 từ chối `temperature` và `top_p` khác mặc định khi model đang chạy chế độ reasoning. Kiến thức trong mục này vẫn dùng được nguyên vẹn với model chạy trên máy (LM Studio) và các model cho phép chỉnh; trước khi đặt tham số, các bạn xem trang tài liệu của đúng model mình gọi.

### Top-p

LLM tính ra xác suất cho các token tiếp theo. **Top-p** giới hạn nhóm token được xem xét theo **tổng xác suất tích luỹ** (cumulative): sắp xếp các token từ xác suất cao xuống thấp, cộng dồn dần, và chỉ giữ những token nằm trong ngưỡng p.

Ví dụ có chín token ứng viên, token đầu có xác suất 0,28 và token thứ hai 0,22:

| Top-p | Token được xem xét |
|---|---|
| 0.5 | Hai token đầu, vì tổng của chúng là 0,50. Token thứ ba làm vượt ngưỡng nên bị loại |
| 0.9 | Sáu token đầu, vì tổng tích luỹ tới token thứ sáu là 0,88. Thêm token thứ bảy thì thành 0,92, vượt ngưỡng |

Top-p càng cao thì model có càng nhiều lựa chọn, câu trả lời càng sáng tạo và khác biệt. Top-p càng thấp thì model càng bị giới hạn lại. Nhiều người nói top-p thấp làm model thiên về sự thật hơn; hiểu chính xác thì top-p thấp chỉ loại bỏ những chữ ít khả năng, nên câu trả lời an toàn và dễ đoán hơn, còn thông tin đúng hay sai thì nó không kiểm tra được. Chống ảo tưởng phải dựa vào ràng buộc trong prompt và nguồn dữ liệu, như sẽ nói ở phần prompt engineering.

Ví dụ thực tế: một chatbot chăm sóc khách hàng mà đặt các tham số này quá thấp sẽ trả lời rất cứng và cộc lốc, kiểu "Sản phẩm này chưa có bảo hành". Trường hợp đó cần nới ra một chút để câu trả lời mềm mại hơn.

### Top-k

Nếu các bạn không biết nên chọn bao nhiêu phần trăm cho top-p thì dùng **top-k**. Top-k không quan tâm tới tổng xác suất, chỉ quan tâm tới số lượng: top-k bằng 5 nghĩa là lấy năm token có xác suất lớn nhất, bất kể xác suất của chúng là bao nhiêu.

Ba mức thường thấy là k bằng 5, 20 và 50. Quy luật giống hệt: k càng thấp thì model càng nhất quán và dễ đoán trước (predictable), k càng cao thì nội dung càng bay bổng và khác biệt.

### Dùng tham số nào

| Tham số | Điều khiển gì | Giá trị thấp | Giá trị cao |
|---|---|---|---|
| Temperature | Độ ngẫu nhiên khi chọn token | Nhất quán, chính xác | Sáng tạo, bay bổng |
| Top-p | Nhóm token theo tổng xác suất tích luỹ | Ít lựa chọn, thiên về sự thật | Nhiều lựa chọn, khác biệt |
| Top-k | Nhóm token theo số lượng | Dễ đoán trước | Đa dạng hơn |

Kinh nghiệm của mình:

- Cách dễ nhất là chỉ chỉnh temperature. Khi đã chỉnh temperature thì thường không cần quan tâm tới top-p.
- Dùng top-k thì không dùng top-p, và ngược lại. Không nên chỉnh cả mấy tham số cùng lúc.
- Chỉ cần tới top-p hoặc top-k khi các bạn đã chỉnh temperature mà model vẫn chưa cân bằng như mong muốn, vì temperature không cho các bạn biết chính xác model đang chọn trong bao nhiêu token.

Đây là kinh nghiệm để người mới khỏi rối, không phải giới hạn kỹ thuật: về mặt cơ chế, ba tham số áp dụng được cùng lúc, và có nhà phát hành khuyến nghị đặt cả ba. Model card của Qwen3 chẳng hạn đưa ra nguyên một bộ (temperature 0.6, top-p 0.95, top-k 20 cho chế độ thinking). Quy tắc thực dụng: nếu nhà phát hành có bộ tham số khuyến nghị thì dùng đúng bộ đó; nếu tự chỉnh thì mỗi lần chỉ đổi một tham số để biết thay đổi nào gây ra khác biệt.

---

## Prompt engineering là gì

Nói ngắn gọn, **prompt** là cách chúng ta ra lệnh cho AI, tức là cách chúng ta giao tiếp với AI. Giao tiếp với AI cũng giống giao tiếp với người: nói cộc lốc, không đầu không đuôi thì người nghe không hiểu mình muốn gì và không thể trả lời tốt. Trình bày rõ ràng, có đầu có đuôi, muốn gì nói rõ ra thì mới là giao tiếp hiệu quả.

**Prompt engineering** là cách đưa input vào LLM để nhận được output chính xác hơn, hợp lý hơn và hữu ích hơn.

### Các thành phần của một prompt tốt

- **Cung cấp context.** Nếu các bạn nhắn "Apple này có ngon không?", người đọc không biết các bạn đang nói về trái táo hay công ty Apple vừa tổ chức sự kiện ra mắt sản phẩm. Trong tiếng Việt, chữ "ngon" cũng có hai nghĩa: hỏi về vị của món ăn, hoặc hỏi một thứ có xịn không. Câu hỏi mập mờ thì phải bổ sung thông tin.
- **Cụ thể (specific).** Nói rõ muốn gì thay vì nói chung chung.
- **Dùng ví dụ (examples).** Nếu muốn output theo một kiểu nhất định, các bạn đưa ví dụ mẫu. Kỹ thuật này có tên là **few-shot prompting**. Khoá học không đi sâu vào các kỹ thuật như vậy; các bạn chỉ cần nắm ở mức cơ bản. Một ví dụ minh hoạ có ngay bên dưới danh sách này.
- **Đặt ràng buộc (constraints).** Ràng buộc thường gặp nhất là chống ảo tưởng (hallucination): dặn model chỉ tìm thông tin trong những tài liệu hoặc những website được chỉ định rồi mới trả lời, và nếu không có thông tin thì nói "tôi không biết".
- **Tổ chức prompt rõ ràng (structure).** Chia prompt thành các phần để dễ đọc. Với prompt ngắn, model hiểu được cả khi prompt không chia phần rõ ràng, nên việc cấu trúc chủ yếu giúp con người dễ đọc và dễ sửa: một yêu cầu vài câu thì không cần tiêu đề hay nhãn gì cả. Với prompt dài, trộn lẫn hướng dẫn, tài liệu, ví dụ và dữ liệu đầu vào, thì cấu trúc giúp cả model. Tài liệu prompting của Anthropic khuyên bọc từng loại nội dung trong thẻ XML riêng (như `<instructions>`, `<context>`, `<input>`) để model không nhầm phần nào là lệnh, phần nào là dữ liệu.

Ví dụ few-shot: các bạn muốn model phân loại phản hồi của khách hàng theo đúng ba nhãn và đúng một kiểu trình bày. Thay vì mô tả dài dòng, các bạn cho nó xem vài mẫu rồi để trống mẫu cuối:

```text
Phân loại phản hồi của khách hàng thành: TÍCH CỰC, TIÊU CỰC hoặc TRUNG LẬP.

Phản hồi: "Giao hàng nhanh, đóng gói cẩn thận."
Nhãn: TÍCH CỰC

Phản hồi: "Dùng được hai ngày thì hỏng."
Nhãn: TIÊU CỰC

Phản hồi: "Shop có bán màu xanh không?"
Nhãn: TRUNG LẬP

Phản hồi: "Áo đẹp nhưng giao trễ ba ngày."
Nhãn:
```

Model nhìn mẫu và trả về đúng một nhãn viết hoa, không kèm lời giải thích. Tài liệu của Anthropic gợi ý dùng khoảng ba đến năm ví dụ đủ đa dạng.

Một điểm cần lưu ý: từ năm 2025, các AI agent đã có sẵn bộ xử lý prompt hỗ trợ một phần, nên việc viết prompt đỡ vất vả hơn trước. Nhưng prompt engineering vẫn rất quan trọng, chỉ là dễ thở hơn.

### Ví dụ: prompt tệ và prompt tốt

Prompt cơ bản:

```text
Viết gì đó về biến đổi khí hậu.
```

Prompt này vẫn chạy được, nhưng model bị thả trôi, muốn trả lời sao cũng được. Nó không có trọng tâm, không có context hay mục tiêu, không cụ thể, không nói gì về định dạng và độ dài. Các bạn muốn một bài luận, một bài post đăng chơi hay thứ gì khác thì model không biết.

Prompt tốt hơn:

```text
Tôi đang chuẩn bị một buổi thuyết trình 5 phút cho học sinh cấp hai
về tác động của biến đổi khí hậu.

Hãy viết một bài giới thiệu khoảng 300 từ, trong đó:
- Giải thích biến đổi khí hậu là gì bằng một định nghĩa ngắn gọn.
- Nêu ba tác động chính đến môi trường.
- Cho biết nó đang ảnh hưởng thế nào đến đời sống hằng ngày của con người.

Định dạng:
- Dùng giọng văn hội thoại (conversational), như đang nói chuyện.
- Dùng ngôn ngữ đơn giản, tránh thuật ngữ khoa học.
- Thêm một đến hai sự thật gây ngạc nhiên.
```

Prompt này hiệu quả hơn vì nó có context, có mục tiêu, có yêu cầu rõ ràng về cấu trúc và có định dạng output. Các nhãn như "Context", "Task", "Format" mà các bạn hay thấy trong tài liệu về prompt chỉ để dễ hiểu, không bắt buộc phải ghi vào prompt.

Không phải lúc nào các bạn cũng cần viết dài tới mức này. Nhưng nếu các bạn đang xây một AI agent và viết **system prompt** cho nó thì càng phải đầu tư, vì system prompt ảnh hưởng tới hành vi của agent trong rất nhiều tình huống.

---

## Prompt cho công việc lập trình

Mục tiêu của việc học prompting là phát huy hết sức mạnh của LLM. Các model mạnh (năm 2025 là Claude 3.7, Claude 4 trở lên) thường tự hiểu nhiều thứ vì chúng đã được huấn luyện trên rất nhiều repository có sẵn. Nhưng với prompt tốt, kể cả khi chạy trên một model yếu hơn thì kết quả vẫn có cơ hội đúng. Còn nếu chỉ viết một câu ngắn, phần code sinh ra từ model yếu sẽ khá tệ và thiếu nhiều thứ.

> **Lưu ý:** Tính đến tháng 11/2026, các model được nhắc ở đây đã lùi về quá khứ. Bảng model của Anthropic ghi Claude Sonnet 4, Opus 4 và Opus 4.1 là đã retired trên nền tảng của hãng, còn Claude 3.7 không còn xuất hiện trong bảng; dòng hiện hành là Claude Fable 5.2, Opus 5.5, Sonnet 5.5 và Haiku 5.5. Xem [bảng model của Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview). Nguyên tắc vẫn giữ nguyên giá trị: prompt rõ ràng giúp model nào cũng làm tốt hơn, và càng cần khi các bạn dùng model nhỏ, model rẻ hoặc model chạy trên máy.

Các bạn cũng không cần tự ngồi nghĩ ra những prompt dài. Phần [Gán vai trò và nhờ AI viết prompt](#gán-vai-trò-và-nhờ-ai-viết-prompt) chỉ cách nhờ AI viết giúp.

### Tạo project mới

Prompt chưa tốt:

```text
Make me a React app for todo list.
```

Câu này vẫn làm được, vì nó đã có tech stack (React) và mục tiêu (trang todo list). Nó chỉ thiếu một số thứ. Prompt tốt hơn bổ sung những phần còn thiếu:

```text
Tạo một ứng dụng todo list bằng React.

Chức năng:
- Thêm, sửa, xoá công việc.

Lưu trữ dữ liệu:
- Lưu dữ liệu xuống localStorage để không mất khi tải lại trang.

Ràng buộc:
- Dùng các modern React practices: hooks và functional components.
```

Giải thích từng phần:

- **Chức năng:** các model mới mặc định hiểu todo list cần thêm, sửa, xoá. Ghi ra là để các bạn kiểm soát chi tiết hơn.
- **Lưu trữ dữ liệu:** bình thường model sẽ không lưu xuống localStorage mà chỉ giữ dữ liệu trong bộ nhớ. Muốn có thì phải yêu cầu.
- **Ràng buộc:** model mạnh thường tự dùng hooks và functional components, nhưng model yếu thì chưa chắc.

### Thêm tính năng vào code có sẵn

Prompt chưa tốt:

```text
Add a search feature.
```

Model không biết thêm vào đâu. Prompt tốt hơn nói rõ các bạn muốn tính năng làm gì và mô tả cấu trúc hiện tại, để model biết chỗ đặt code. Ví dụ (tên file và tên trường là giả định):

```text
Thêm tính năng tìm kiếm vào ứng dụng todo list hiện có.

Cấu trúc hiện tại:
- src/App.jsx giữ state danh sách công việc (mảng todos, mỗi phần tử có id, title, done).
- src/components/TodoList.jsx nhận todos qua props và hiển thị.

Yêu cầu:
- Thêm một ô nhập phía trên danh sách, lọc theo title, không phân biệt hoa thường.
- Lọc ngay khi gõ, không cần nút bấm.
- Không đổi cách lưu dữ liệu hiện có.
```

### Báo lỗi

Khi dùng Cursor, Windsurf hay các editor tương tự, nhiều bạn thấy app crash là gõ rất hồn nhiên:

```text
App của tôi bị crash rồi, fix đi.
```

Agent vẫn làm được, nhưng nó phải tốn thêm bước: tự khởi động lại app để bắt lỗi trong console. Nếu trước đó các bạn tự chạy app chứ không phải agent chạy, thì agent không hề có thông tin về lỗi. Việc đi tìm lại lỗi tốn nhiều bước và nhiều token.

Nếu các bạn đang cầm thông báo lỗi trong tay thì dán luôn vào:

```text
App bị crash với lỗi sau:

<dán nguyên thông báo lỗi và stack trace vào đây>
```

Chỉ cần thông báo lỗi có tên file và số dòng (ví dụ file todo list JavaScript, dòng 12) là agent biết ngay cần đọc chỗ nào. Agent không tốn các bước trung gian và phản hồi nhanh hơn. Cũng giống như chính các bạn: nhìn vào thông báo lỗi là sửa được luôn.

---

## Từ chatbot đến AI agent

### Chatbot chỉ trả lời, agent làm thay

Trước khi có khái niệm agent, chúng ta dùng chatbot. Chatbot chủ yếu cung cấp thông tin. Ví dụ các bạn yêu cầu: "Tìm những bài blog có hiệu quả tốt nhất của tôi trong quý trước và lên lịch đăng mạng xã hội cho từng bài". Chatbot hiểu câu này và đưa ra một số cách làm, nhưng đọc xong các bạn phải tự làm.

Trong lập trình cũng vậy. Các bạn nhờ chatbot làm một form login bằng React và Tailwind, nó sinh ra code ngay trong khung chat. Sau đó các bạn phải tự copy và dán code vào project của mình.

Với **agent**, vẫn là prompt đó nhưng agent tự làm: tự kết nối database, tự phân tích, tự lên lịch đăng bài. Để làm được vậy, agent phải được tích hợp sẵn các công cụ (tools). Một agent sửa được code trên máy các bạn là vì nó được cấp các công cụ đọc file, cập nhật file và tạo file.

| | Chatbot | AI agent |
|---|---|---|
| Kết quả | Thông tin, hướng dẫn, đoạn code trong khung chat | Công việc được thực hiện xong |
| Người dùng | Tự đọc rồi tự làm, tự copy code | Giao việc và kiểm tra kết quả |
| Công cụ | Không có | Có tools: đọc, ghi file, tìm kiếm, gọi API… |

Theo định nghĩa, **agent là một hệ thống tự động dùng LLM làm bộ não** để ra quyết định: chỗ nào cần dùng tool gì, cần sửa cái gì.

AI agent trở nên phổ biến với số đông từ đầu năm 2025: trước tháng 1 năm 2025 rất ít sản phẩm tích hợp, và từ tháng 2, sau đợt DeepSeek, mọi thứ bùng nổ: chatbot tiến lên thành agent làm tác vụ thay con người.

Một hiểu lầm phổ biến là khái niệm agent ra đời vào lúc đó. Đó chỉ là thời điểm agent trở nên phổ biến, còn agent dùng LLM đã có từ trước: Auto-GPT gây sốt từ năm 2023, Devin (được giới thiệu là "kỹ sư phần mềm AI") ra mắt tháng 3/2024, và tháng 10/2024 Anthropic phát hành bản beta computer use cho phép Claude điều khiển máy tính bằng cách nhìn màn hình, di chuột và gõ phím. Năm 2025 là lúc các coding agent chạy trong terminal và editor (Claude Code, Codex, Gemini CLI, chế độ agent của Cursor) được dùng rộng rãi, nên gọi năm 2025 là "năm của agent" cũng có cơ sở.

### Ba thành phần của một agent

Lấy một AI agent dựng trong n8n làm ví dụ. Một agent có ba thành phần chính:

```mermaid
flowchart TB
    U["User prompt"] --> AG["AI Agent"]
    SP["System prompt"] --> AG
    AG --- M["LLM model<br/>bộ não ra quyết định"]
    AG --- ME["Memory<br/>ví dụ: 5 câu chat gần nhất"]
    AG --- T["Tools"]
    T --- T1["Notion"]
    T --- T2["Cào dữ liệu web"]
    T --- T3["Gửi thông báo Discord"]
```

- **LLM model:** bắt buộc phải có để agent hoạt động.
- **Memory:** thường được cấu hình theo kiểu cửa sổ, ví dụ lấy năm câu chat gần nhất làm bộ nhớ.
- **Tools:** phần quan trọng nhất. Trong ví dụ có ba tool: Notion, cào dữ liệu web và gửi thông báo vào Discord.

Thử hình dung một prompt dùng được cả ba tool: "Tôi muốn học về LLM. Hãy liệt kê những trang có khoá học miễn phí cho người mới bắt đầu, chưa biết lập trình Python và toán. Tổng hợp xong thì lưu vào Notion của tôi, làm xong hết thì gửi thông báo về Discord."

Agent sẽ tự làm từ đầu đến cuối. Thông tin về các khoá học thì model không có sẵn, nên nó dùng tool cào web để tìm kiếm, nhận kết quả về, tổng hợp, lưu vào Notion, bắn thông báo vào Discord, rồi báo cáo lại những việc đã hoàn thành. Agent biết phải dùng tool nào là nhờ **system prompt** luôn được kẹp vào cùng với prompt của người dùng.

### Tool hoạt động thế nào: ví dụ API thời tiết

Giả sử các bạn có một API thời tiết. API này cần hai thông tin đầu vào là địa điểm và thời gian (ví dụ Thành phố Hồ Chí Minh, 19 giờ), và trả về JSON có nhiệt độ, ví dụ 28 độ C.

Để agent dùng được API này, system prompt phải có phần mô tả tool. Viết đơn giản thì như sau:

```text
Sử dụng API weather để truy cập thông tin thời tiết.
Cách dùng: truyền vào location và time.
Kết quả trả về: JSON gồm nhiệt độ và đơn vị, ví dụ {"temperature": 28, "unit": "C"}.
```

Khi người dùng hỏi "Nhiệt độ của Thành phố Hồ Chí Minh vào lúc 19 giờ là bao nhiêu?", luồng chạy như sau:

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant A as Agent
    participant L as LLM
    participant W as Weather API
    U->>A: Nhiệt độ TP.HCM lúc 19 giờ là bao nhiêu?
    A->>L: System prompt (mô tả tool) + câu hỏi
    L-->>A: Cần gọi weather với location và time
    A->>W: location = TP.HCM, time = 19:00
    W-->>A: JSON nhiệt độ 28 độ C
    A->>L: Kết quả từ tool
    L-->>A: Câu trả lời thân thiện
    A-->>U: Nhiệt độ hiện tại là 28 độ C
```

1. Câu hỏi của người dùng được gộp với system prompt và đưa vào LLM.
2. LLM hiểu rằng nó phải gọi API thời tiết với địa điểm và thời gian tương ứng.
3. API trả về nhiệt độ 28.
4. LLM vốn sinh ra để xử lý văn bản, nên nó lấy con số 28 và viết thành một câu trả lời thân thiện cho người dùng.

Cơ chế này chính là **function calling**.

Có hai chi tiết mà hình vẽ đơn giản ở trên chưa nói rõ, và người mới rất hay hiểu nhầm:

- **Model không tự gọi API.** LLM chỉ sinh ra một yêu cầu có cấu trúc, đại ý "hãy gọi tool `get_weather` với `location` là TP.HCM và `time` là 19:00". Phần mềm agent bao quanh model mới là thứ thực sự gọi API, rồi đưa kết quả ngược vào cho model. Tài liệu function calling của OpenAI mô tả đúng năm bước: gửi request kèm danh sách tool, nhận về lời gọi tool từ model, ứng dụng tự chạy code, gửi kết quả lại cho model, nhận câu trả lời cuối (hoặc thêm lời gọi tool khác).
- **Tool thường được khai báo bằng JSON Schema, không phải bằng văn xuôi.** Ở trên, mô tả tool được viết thành mấy dòng chữ trong system prompt để các bạn dễ hình dung. Khi lập trình thật, các API hiện nay nhận một danh sách `tools`, mỗi tool có tên, mô tả và schema của tham số:

```json
{
  "type": "function",
  "name": "get_weather",
  "description": "Lấy nhiệt độ tại một địa điểm vào một thời điểm.",
  "parameters": {
    "type": "object",
    "properties": {
      "location": { "type": "string", "description": "Tên thành phố, ví dụ: Ho Chi Minh City" },
      "time": { "type": "string", "description": "Giờ cần xem theo định dạng HH:mm, ví dụ: 19:00" }
    },
    "required": ["location", "time"]
  }
}
```

Dù khai báo theo kiểu nào, phần mô tả tool vẫn là văn bản được gửi cho model ở mỗi lượt và vẫn chiếm token. Đó là cơ sở của lập luận ở mục kế tiếp.

### Mỗi agent một nhiệm vụ chuyên trách

Người ta thường thiết kế mỗi agent cho một nhiệm vụ nhất định, một mảng chuyên trách. Không nên làm một agent gắn mấy chục tool rồi bắt nó làm mọi thứ, vì:

- System prompt phải giải thích cho model khi nào dùng tool nào, với rất nhiều trường hợp.
- Mỗi tool lại cần một đoạn trong system prompt mô tả cách dùng nó.
- System prompt được gửi lại ở **mỗi lần** các bạn prompt, kể cả với những việc đơn giản mà model tự trả lời được, không cần tool nào. Agent càng nhiều tool, càng đa nhiệm thì càng tốn không gian cho system prompt.
- LLM tính tiền theo token, nên tốn token là tốn tiền.

Trên thực tế, một hệ thống thường là tổ hợp của vài agent phối hợp với nhau, mỗi agent chạy một nhiệm vụ chuyên trách. Theo kinh nghiệm của mình, cách này hiệu quả hơn là bắt một agent làm từ đầu đến cuối.

Hướng suy nghĩ chung là đừng nhồi mọi thứ vào một agent. Tuy vậy, các bạn cần biết thêm hai điều để cân nhắc cho cân bằng:

- Nhiều agent không tự động tốt hơn một agent. Mỗi agent thêm vào là thêm system prompt, thêm lượt gọi model và thêm chỗ có thể sai khi các agent chuyển việc cho nhau. Với việc vừa phải, một agent có vài tool chọn lọc thường là đủ; chỉ tách ra khi một agent thật sự quá tải.
- Chi phí của system prompt lặp lại đã được giảm đáng kể nhờ hai kỹ thuật. Thứ nhất là **prompt caching**: phần đầu prompt không đổi giữa các lượt (khai báo tool, system prompt) được nhà cung cấp lưu tạm, và lần đọc lại được tính giá rẻ hơn nhiều; theo tài liệu của Anthropic, token đọc từ cache có giá bằng khoảng 0,1 lần giá input thông thường với phần lớn model. Thứ hai là nạp tool khi cần: tài liệu của Claude Code cho biết phần khai báo tool của các MCP server (MCP là chuẩn kết nối tool cho agent, sẽ học ở bài sau) mặc định được hoãn lại, chỉ tên tool chiếm context cho tới khi agent thật sự dùng tới. Lưu ý rằng caching chỉ giảm tiền, phần được cache vẫn chiếm chỗ trong context window.

Ngoài ra còn có một số pattern thiết kế agent. Các bạn quan tâm tới việc lập trình agent có thể tự tìm hiểu thêm; khoá này chưa cần tới.

---

## Context window khi agent làm việc

Hãy hình dung context window của một model là một dải 100K token. Khi các bạn nhờ một coding agent tìm hiểu một logic nào đó trong source code, dải này được lấp dần như sau (các con số chỉ mang tính tượng trưng):

1. **System prompt** chiếm một khoảng ngay từ đầu. Phần này bắt buộc phải tốn.
2. **Prompt của các bạn** chiếm một khoảng nhỏ.
3. Agent nói nó sẽ quét qua source code, rồi chạy lệnh `ls -la`. Kết quả của lệnh là danh sách file và thư mục, cũng được đưa vào context. Đây mới chỉ là danh sách, chưa phải nội dung file, nên tốn ít.
4. Agent đọc một file, ví dụ `index.ts`. Nội dung file tốn khoảng 2K token. Source code càng lớn, mỗi file càng to thì mỗi lần đọc càng tốn.
5. Agent hiểu xong và tạo một file README, tốn thêm khoảng 4K token.
6. Cứ thế, chỉ với **một prompt**, context có thể đã dùng tới 80K token.

Khi chỉ còn khoảng 20K, agent biết sắp hết chỗ. Muốn chạy tiếp thì cửa sổ phải dịch chuyển, nghĩa là quên bớt những phần phía trước. Để không mất trắng, agent dùng một mẹo: **tóm tắt** những việc chính đã làm thành một đoạn ngắn (ví dụ khoảng 1K token), rồi mới bỏ phần cũ đi.

```mermaid
flowchart TB
    subgraph T1["Trước khi rút gọn: đã dùng khoảng 80K trên 100K"]
        direction LR
        A1["System prompt"] --> A2["User prompt"] --> A3["Kết quả ls -la"] --> A4["index.ts<br/>2K"] --> A5["README<br/>4K"] --> A6["..."]
    end
    subgraph T2["Sau khi rút gọn"]
        direction LR
        B1["System prompt"] --> B2["Bản tóm tắt<br/>khoảng 1K"] --> B3["Các bước mới"] --> B4["Khoảng trống để chạy tiếp"]
    end
    T1 -- "Tóm tắt rồi bỏ phần cũ" --> T2
```

Hệ quả:

- Phần đã bị bỏ không còn nằm trong context window. Nếu các bạn hỏi lại đúng thứ nằm trong phần đó, model có khả năng không biết. Thông tin nào không nằm trong context window thì model không biết.
- Riêng system prompt là trường hợp đặc biệt: nó luôn luôn được đưa vào lại.
- Chữ "window" ở đây giống thuật toán cửa sổ trượt (sliding window): cửa sổ có kích thước cố định và trượt dần về phía trước.

Mô tả trên là bản đơn giản hoá để các bạn nắm nguyên lý; mỗi công cụ hiện thực một kiểu. Lấy Claude Code làm ví dụ, tài liệu chính thức mô tả như sau:

- Khi context gần đầy, Claude Code tự động **compact**: nén cuộc trò chuyện thành một bản tóm tắt. Bản tóm tắt giữ lại yêu cầu của các bạn và những đoạn code chính, nhưng các chỉ dẫn chi tiết từ đầu cuộc trò chuyện có thể bị mất.
- Các bạn chủ động được việc này: lệnh `/compact` kèm trọng tâm cần giữ (ví dụ `/compact focus on the API changes`), và lệnh `/context` để xem thứ gì đang chiếm chỗ.
- Quy tắc nào cần tồn tại lâu dài thì đặt vào file `CLAUDE.md` của project thay vì chỉ nói trong chat, vì file này được nạp lại ở mỗi phiên làm việc.

Ba thói quen rút ra cho mọi coding agent: giao việc theo từng phần nhỏ, mở phiên mới khi chuyển sang việc khác, và ghi những điều quan trọng ra file thay vì trông vào trí nhớ của cuộc chat. Các bài sau của khoá học sẽ đi sâu vào chủ đề context.

Còn một lý do nữa để giữ context gọn, ngay cả khi model có cửa sổ rất lớn: tài liệu của Anthropic gọi tên hiện tượng **context rot**, tức là số token trong context càng nhiều thì độ chính xác và khả năng nhớ lại của model càng giảm. Cửa sổ rộng cho phép nhét nhiều hơn, không có nghĩa là nhét nhiều thì tốt.

---

## Thực hành với LM Studio

Phần này dùng LM Studio để các bạn tận mắt thấy context window, và thấy prompt thay đổi hành vi của model như thế nào. Chạy model trên máy cũng là cách thực hành không tốn tiền.

### Cài LM Studio và tải model

Các bước theo tài liệu của LM Studio:

1. Tải bản cài đặt mới nhất từ [lmstudio.ai](https://lmstudio.ai) và cài như một ứng dụng bình thường.
2. Mở tab **Discover**, gõ tên model vào ô tìm kiếm (ví dụ `gemma` hoặc `qwen`), chọn một bản rồi bấm tải về.
3. Chuyển sang tab **Chat**, mở khung chọn model (model loader) và chọn model vừa tải. Load model nghĩa là cấp bộ nhớ để chứa trọng số của model trong RAM, nên bước này mất một lúc.

Vài nguyên tắc khi chọn model chạy trên máy:

- **Số tham số:** chữ "B" trong tên model là tỷ tham số. Model 1B yếu hơn các model có nhiều tỷ tham số hơn.
- **Quantization:** cùng số tham số, bản 4 bit mạnh hơn bản 2 bit và yếu hơn bản 8 bit hay 16 bit. Lý do là giá trị của mỗi tham số đã bị nén xuống, làm tròn bớt, nên nó ảnh hưởng khá nhiều đến độ chính xác của model. Trong tên file model, mức lượng tử hoá thường hiện dưới dạng ký hiệu như `Q4_K_M` (4 bit) hoặc `Q8_0` (8 bit), hoặc ghi thẳng `4bit`. Đổi lại, bản càng ít bit thì file càng nhỏ và càng tốn ít RAM, nên bản 4 bit là lựa chọn hợp lý để bắt đầu trên máy cá nhân.
- **Chọn đúng runtime cho máy:** với máy Apple Silicon (như M1), các bạn chọn bản model có chữ **MLX**. MLX là framework machine learning của Apple dành cho Apple Silicon. Trên Windows và Linux, các bạn dùng bản định dạng GGUF.

Bài này dùng Gemma 3 1B bản 4 bit làm model nhẹ, và Qwen3 4B có thinking làm model mạnh hơn (hai model của năm 2025).

> **Lưu ý:** Google đã phát hành dòng Gemma 4 vào tháng 4/2026, có các cỡ nhỏ E2B và E4B chạy được trên máy cá nhân; theo model card, các bản nhỏ có context window 128K, lớn hơn nhiều so với mức 32K của Gemma 3 1B. Tính đến tháng 11/2026, bản dựng cho LM Studio (GGUF và MLX) có trên trang `lmstudio-community` của Hugging Face. Các bạn dùng Gemma 3 1B như trong bài hay một model nhỏ đời mới đều được: mục đích của phần này là quan sát context window và tác dụng của prompt trên một model yếu, không phải chọn model tốt nhất. Xem [bài giới thiệu Gemma 4](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/).

### Load model và đặt context window

1. Mở LM Studio, vào cửa sổ chat và chọn model.
2. Một hộp thoại cấu hình hiện ra. Thanh context length cho biết model hỗ trợ tối đa bao nhiêu token (với Gemma 3 1B là khoảng 32K).
3. Các bạn có thể kéo lên tối đa, nhưng số này càng cao thì càng tốn bộ nhớ khi load. Máy nhiều RAM thì kéo nhiều, máy ít RAM thì kéo vừa phải. Bài này đặt 4K để dễ quan sát hiện tượng tràn context.
4. Giữ nguyên các thông số còn lại và load model.
5. Quan sát RAM tăng dần. Gemma 3 1B với context 4K tốn khoảng 1,4 GB; Qwen3 4B tốn khoảng 2,5 GB.

### Thử nghiệm 1: model yếu đếm sai, sửa bằng prompt hướng dẫn

Tạo một chat mới với model 1B và hỏi:

```text
How many n in running?
```

Model 1B trả lời sai: nó nói có bốn chữ "n", và còn đếm lẫn cả chữ "r". Một bài toán rất đơn giản nhưng model nhỏ vẫn làm sai. Đáp án đúng là ba.

Bây giờ tạo **một chat mới** rồi thử lại với prompt có hướng dẫn. Lý do phải tạo chat mới: câu hỏi và câu trả lời sai lúc nãy vẫn nằm trong context window (LM Studio hiển thị đã dùng 63 token) và sẽ ảnh hưởng đến kết quả tiếp theo. Muốn bỏ hẳn thì cứ mạnh tay mở chat mới.

Prompt dạng **instruction**:

```text
How many "n" in "running"?
You should break the word into characters, then count how many "n".
```

Lần này model tách từng ký tự ra rồi đếm, và ra kết quả ba.

Bài học: model yếu không tự biết cách làm, nhưng các bạn có thể **điều chỉnh hành vi của nó bằng prompt**, ở đây là bắt nó làm theo từng bước. Với các bài toán phức tạp trên model lớn cũng vậy: nếu các bạn buông thả quá thì kết quả cũng không ổn.

Khi đổi sang Qwen3 4B có thinking và hỏi lại câu gốc không kèm hướng dẫn, model tự tách từng ký tự trong phần thinking và trả lời đúng là ba. Model mạnh thì các bạn bớt phải hướng dẫn. Nhưng nếu nó vẫn đếm sai thì cách xử lý y hệt: yêu cầu tách ra, đếm từng ký tự.

### Thử nghiệm 2: sinh code và quan sát context bị tràn

Vẫn với Qwen3 4B và context 4K, các bạn gõ:

```text
Make a todo list app in React and Tailwind, with a search feature.
Only generate a single page.
```

Mỗi phần thêm vào đều có mục đích:

- "with a search feature": thêm một yêu cầu chức năng cụ thể.
- "React and Tailwind": nói rõ tech stack, nếu không model tự chọn cách làm giao diện và kết quả khá khó chịu.
- "Only generate a single page": nếu không dặn, model sẽ sinh thêm những thứ như file cấu hình package, nên cần ràng buộc lại. Đây cũng là một cách điều chỉnh prompt để ra đúng ý muốn, đỡ mất thời gian chờ.

Quan sát bộ đếm context trong LM Studio:

1. Ngay sau khi gửi, prompt chiếm 35 token trên tổng số khoảng 4.000.
2. Model bắt đầu phần thinking (khá dài dòng), rồi sinh code, rồi tự tổng kết và hướng dẫn thêm. Kết quả đúng như ràng buộc: model chỉ sinh ra một trang duy nhất, dù phần thinking của nó bàn tới đủ thứ.
3. Khi xong, bộ đếm hiển thị khoảng 115%, tức là đã vượt context window.

Phần thinking cũng được tính vào context window: thinking là văn bản do model sinh ra, nên nó chiếm chỗ y như câu trả lời. Đó là lý do một prompt 35 token trên model có thinking lại làm tràn cửa sổ 4K nhanh đến vậy.

Vượt nghĩa là cửa sổ token đã dịch chuyển về phía trước và bỏ bớt phần đầu, nhiều khả năng gồm cả 35 token của prompt ban đầu. Đó là cách hiểu con số 115%; hành vi chính xác khi tràn (bỏ phần đầu, cắt phần giữa hay dừng sinh) tuỳ vào thiết lập xử lý tràn context của LM Studio ở phiên bản các bạn đang dùng, nên nếu thấy model dừng giữa chừng thay vì chạy tiếp thì các bạn kiểm tra thiết lập đó trong phần cấu hình model. Ở lần này, nhờ phần tổng kết của model còn nằm trong cửa sổ nên model vẫn nắm được yêu cầu ban đầu là gì. Nhưng giả sử các bạn chat chơi với nó, mở đầu bằng "Tôi tên là…", rồi cứ chat dài mãi cho tới khi vượt cửa sổ, lúc đó hỏi lại "Tôi tên gì?" thì model không nhớ.

Một nhận xét phụ: theo kinh nghiệm của mình, Qwen là dòng model nhỏ nhưng code khá tốt với các task nho nhỏ như thế này, và LM Studio chạy nhẹ máy hơn Ollama.

### Thử nghiệm 3: tóm tắt đoạn chat và chỉ định output format

1. Mở chat mới, dán một đoạn chat nhóm vào kèm yêu cầu "tóm tắt".
2. Model trả về một đoạn văn tóm tắt ai hỏi gì.
3. Nếu không ưng định dạng, các bạn yêu cầu tiếp output format, ví dụ `author name: nội dung chat`, có thể thêm cả thời gian. Model trả lại đúng định dạng đó.

Bài học quan trọng: nếu ngay từ đầu các bạn đã muốn output theo định dạng này thì **ghi luôn vào prompt đầu tiên**. Prompt tiếp lần hai thì model phải xử lý lại toàn bộ context trước đó và sinh lại kết quả, tức là tốn gấp đôi. Đó là lý do cần prompt engineering: muốn gì thì nói ngay từ đầu.

Một mẹo nữa: việc tóm tắt không cần thinking. Model thinking làm tốt hơn nhưng chờ rất lâu, nên với việc đơn giản các bạn chọn model không có thinking cho nhanh.

Dặn model "đừng thinking" bằng lời thì không chắc nó có nghe hay không. Với riêng dòng Qwen3 thì có cách chính thức: model card của Qwen3 cho biết các bạn thêm `/no_think` vào prompt (hoặc system prompt) để tắt thinking cho lượt đó, và `/think` để bật lại. Ví dụ:

```text
Tóm tắt đoạn chat sau thành các gạch đầu dòng. /no_think

<dán đoạn chat vào đây>
```

Công tắc này là của riêng Qwen3. Với model khác, các bạn tìm tuỳ chọn bật tắt thinking trong giao diện LM Studio hoặc trong model card của model đó.

---

## Gán vai trò và nhờ AI viết prompt

### Gán vai trò cho model

Câu mở đầu kiểu "As a data analyst…" hoặc "You are a…" là cách **gán vai trò (role)** cho LLM. Trước đây mình dùng cách này rất nhiều, bây giờ vẫn dùng nhưng ít hơn.

Gán vai trò là cách xác định ngữ cảnh nhanh nhất. Task liên quan đến phân tích dữ liệu thì gán cho model vai nhà phân tích dữ liệu, đỡ phải viết thêm nhiều dòng mô tả. Model làm task chung chung thì không hiệu quả bằng.

Vì sao một câu gán vai lại có tác dụng? Hãy hình dung trực quan: vai trò giúp model khoanh đúng vùng trong không gian vector của nó. Các bạn có thể hiểu đơn giản là mọi chữ trong prompt đều làm thay đổi xác suất của những chữ đi sau; câu "bạn là nhà phân tích dữ liệu" kéo model về phía từ vựng, giọng văn và cách lập luận thường gặp trong các văn bản phân tích dữ liệu. Cách hiểu này khớp với tài liệu của Anthropic: đặt vai trò trong system prompt giúp tập trung hành vi và giọng điệu của model cho đúng trường hợp sử dụng, và chỉ một câu cũng tạo ra khác biệt.

Một hiểu lầm phổ biến là với những model có kiến trúc **mixture of experts** (MoE) như DeepSeek, vai trò giúp model "chuyển hướng" tới expert chuyên về lĩnh vực đó. Thực tế không phải vậy. Trong một model MoE, bộ định tuyến (router) là một mạng nhỏ được huấn luyện cùng model, và nó chọn expert cho **từng token ở từng lớp**, không phải chọn một "chuyên gia" cho cả câu hỏi. Các expert cũng không chia theo ngành nghề mà con người đặt tên được; nghiên cứu được trích trong bài tổng quan của Hugging Face cho thấy chúng chuyên về các nhóm token hoặc khái niệm nông, chẳng hạn một expert cho dấu câu, một expert cho danh từ riêng. Câu gán vai vì thế không "bật" được một chuyên gia phân tích dữ liệu nào bên trong model. Nó có tác dụng với mọi LLM, dù có MoE hay không, theo đúng cơ chế vừa nêu ở trên.

Lý do mình dùng kỹ thuật này ít hơn trước: với model mạnh, mô tả rõ ngữ cảnh và yêu cầu thường quan trọng hơn câu gán vai. Gán vai là cách tiết kiệm chữ, không thay thế được việc nói rõ mình cần gì.

### Nhờ AI tối ưu prompt

Nếu các bạn thấy prompt của mình chưa ổn, hãy nhờ chính AI viết lại. Prompt mẫu:

```text
You are a prompt engineer.
Help me optimize this prompt: "Make a simple application in React."
```

Câu "Make a simple application in React" rất chung chung, và các bạn không nên dùng những câu như vậy. Model trả về một prompt chi tiết hơn nhiều (một file duy nhất, không dùng thư viện như Redux hay Context API, mô tả input và hành vi…), kèm giải thích vì sao bản mới tốt hơn. Các bạn có thể dựa vào đó để học cách viết prompt. Model nhỏ đôi khi làm hơi quá tay, nên các bạn thử lại trên công cụ AI mình đang dùng.

### Demo: tạo "bot" tối ưu prompt sinh ảnh

Prompt sinh ảnh muốn hiệu quả cần rất nhiều thông tin: phong cách của nhân vật, bối cảnh, kiểu ảnh vintage hay modern, hướng ánh sáng, môi trường xung quanh, ảnh tập trung vào đâu. Tự viết hết thì mệt, nên các bạn làm một con bot hỗ trợ.

**Bước 1.** Viết phần hướng dẫn cho bot. Ví dụ:

```text
You are a senior prompt engineer.
You make more detailed prompts for image generation.
The output prompt must include: lighting, style, environment and more detail.
If the user prompt is Vietnamese, translate it to English and process.

My prompt: cô gái đứng bên bờ sông
```

Viết sai chính tả một chút cũng không sao, model tự hiểu. Các bạn cũng có thể viết toàn bộ bằng tiếng Việt.

**Bước 2.** Gửi đi. Model trả về một prompt tiếng Anh rất chi tiết: trang phục của cô gái, hoa trắng và cỏ cao xung quanh, dòng sông xanh nhạt trong veo, ánh sáng giờ vàng…

**Bước 3.** Dán prompt đó vào một công cụ sinh ảnh. Model chat chạy trong LM Studio chỉ viết được prompt chứ không sinh được ảnh, nên các bạn cần một công cụ khác cho bước này. Mình dùng Sider với model FLUX 1.1 Pro (lựa chọn của năm 2025). Kết quả là bức ảnh cô gái bên bờ sông có chi tiết hơn hẳn: có hướng sáng, có trang phục, có cỏ cao. Ảnh vẫn chưa đẹp lắm, có lẽ vì prompt còn thiếu những thông tin như tập trung vào khuôn mặt.

> **Lưu ý:** Black Forest Labs đã phát hành dòng FLUX.2 từ cuối tháng 11/2025 (xem [bài công bố FLUX.2](https://bfl.ai/blog/flux-2)), nên FLUX 1.1 Pro không còn là bản mới nhất. Danh sách model sinh ảnh trong Sider cũng thay đổi theo thời gian; các bạn chọn model sinh ảnh mới nhất mà công cụ của mình đang có. Cách làm trong demo (nhờ một model chat viết prompt chi tiết rồi mới đưa sang model sinh ảnh) vẫn dùng được với mọi model.

**Bước 4.** Nếu không hiểu hết prompt tiếng Anh, các bạn gõ tiếp trong cùng cuộc chat:

```text
Translate to Vietnamese.
```

Không cần dán lại prompt, vì nó đã nằm trong context window.

Hai điều rút ra từ demo này:

- Phần hướng dẫn ở bước 1, nếu các bạn đang dựng một AI agent, chính là thứ nằm trong **system prompt**, để không phải viết đi viết lại. Trào lưu "training bot trên GPT" vài năm trước nghe rất kêu, nhưng bản chất là dùng prompt engineering để viết những đoạn như thế này. Nói đủ hơn thì một custom GPT, theo hướng dẫn của OpenAI, gồm phần instructions (chính là system prompt), cộng thêm knowledge (các file tham khảo tải lên) và actions (kết nối tới API bên ngoài). Không có bước huấn luyện lại model nào ở đây cả, nên chữ "training" dễ gây hiểu nhầm.
- Nút "optimize prompt" trong các công cụ sinh ảnh về bản chất cũng làm đúng việc này: có một bot phía sau viết lại prompt cho các bạn.

---

## Dùng Perplexity để nghiên cứu

Mình dùng **Perplexity** chủ yếu cho việc tìm kiếm và nghiên cứu giải pháp. Các chi tiết về gói cước và giao diện dưới đây là của năm 2025. Số lượt Pro Search miễn phí, danh sách model được chọn và vị trí các nút trên giao diện là những thứ Perplexity đổi thường xuyên; khi làm theo, các bạn đối chiếu với giao diện hiện tại và trang trợ giúp của Perplexity thay vì tìm đúng từng nút như mô tả.

### Tìm kiếm có nguồn

1. Đăng nhập bằng một tài khoản Gmail. Tài khoản miễn phí được dùng thử một số ít lượt Pro Search (khoảng ba câu).
2. Luôn bật tìm kiếm web. Đừng tắt, nếu không model dễ bị ảo tưởng.
3. Muốn tham khảo bình luận trên mạng thì bật thêm nguồn **Social**.
4. Gõ một prompt đơn giản. Các công cụ này đã có system prompt mạnh, nên prompt ngắn cũng được. Ví dụ:

```text
Collect some information about leading AI CLI agents and make a comparison.
```

5. Đọc kết quả. Perplexity hiển thị các nguồn đã tìm, các bước đã chạy và phần trả lời. Mỗi thông tin đều có ghi nguồn, bấm vào là xem được thông tin lấy từ đâu. Với prompt trên, kết quả là bảng so sánh Gemini CLI, Claude Code và OpenAI Codex.
6. Hỏi tiếp để đào sâu, ví dụ yêu cầu tìm thêm trên Reddit xem cộng đồng đang thảo luận gì. Ở lượt này, Perplexity tổng hợp ý kiến người dùng thành một mục "đồng thuận của cộng đồng"; năm 2025, mục đó đánh giá Claude Code cao hơn hẳn Gemini CLI, và theo mình so sánh như vậy hơi thiệt cho Gemini CLI vì lúc đó nó mới ra. Đây là ví dụ tốt về loại thông tin các bạn nhận được: ý kiến số đông tại một thời điểm, không phải kết quả đo đạc.

Vài lưu ý:

- Loại nguồn tìm kiếm chỉ chọn được ở câu hỏi đầu tiên. Từ câu thứ hai trở đi thì không đổi được nữa.
- Các bạn có thể đổi model trả lời, ví dụ sang Claude Sonnet 4.
- Thông tin từ Reddit có thêm drama và trải nghiệm thực tế của người dùng, đôi khi vui hơn chứ chưa chắc chính xác hơn.
- Độ chính xác vẫn hên xui. Trang chính thức thì hãng nào cũng tự nhận mình tốt nhất, còn cộng đồng thì có yếu tố chủ quan. Đây là cách bắt kịp nhanh một lượng thông tin, không phải chân lý.

### Prompt tiếng Việt, nguồn tiếng Anh

Các bạn có thể prompt bằng tiếng Việt. Khi đó nên dặn thêm: chỉ tìm trên nguồn tiếng Anh (English resources), rồi dịch ngược kết quả về tiếng Việt. Model vẫn tìm trên nguồn tiếng Anh và trả kết quả tiếng Việt cho các bạn đọc.

### Spaces: gắn system prompt cho một chủ đề

Tính năng Spaces của Perplexity cho phép tạo một không gian có hướng dẫn riêng. Ô hướng dẫn đó chính là **system prompt**.

Ví dụ mình có một space để học về AI với hướng dẫn rất cơ bản:

- Bạn là một chuyên gia nghiên cứu AI và LLM.
- Tìm kiếm trên nguồn tiếng Anh, giải thích bằng tiếng Việt.
- Khi dịch, giữ lại thuật ngữ gốc (ví dụ ghi "linear" kèm nghĩa "tuyến tính").

Từ đó mọi câu hỏi trong space đều được kẹp thêm phần hướng dẫn này. Các bạn cũng có thể đính kèm file tài liệu vào space. Tương tự, các bạn có thể tạo một space chuyên hỗ trợ học toán.

> **Lưu ý:** Tính đến tháng 11/2026, trang trợ giúp của Perplexity gọi tính năng này là **Projects** thay cho Spaces. Cách dùng giữ nguyên ý: mỗi Project có phần instructions (tối đa 8.000 ký tự) áp dụng cho mọi câu hỏi bên trong, và nhận file đính kèm (tối đa 10.000 file, 5 GB mỗi Project, mỗi file không quá 100 MB). Xem [bài trợ giúp về Projects](https://www.perplexity.ai/help-center/en/articles/10352961-what-are-spaces).

### Tasks: hẹn giờ chạy prompt

Tính năng Tasks (năm 2025 nằm trong phần tài khoản) cho phép hẹn giờ chạy một prompt tự động:

- Phần mô tả của task vẫn là một prompt, thường chia thành các bước: bước một làm gì, bước hai làm gì.
- Lịch chạy: hằng ngày, hằng tuần vào một ngày cố định, hằng năm, hoặc chỉ một lần.
- Có thời gian hết hạn, có thông báo khi chạy xong, và chọn được chế độ (search hay research) cùng model.

Mình từng dùng task để gom nhanh các tin công nghệ quan trọng về AI. Một ví dụ khác là một bản dự báo thị trường chạy hằng tuần, phần mô tả gồm ba bước.

> **Lưu ý:** Tính đến tháng 11/2026, theo trang trợ giúp của Perplexity, tính năng Tasks cũ đã được thay bằng **Automations**, nằm ở mục Automations trên thanh bên trái (địa chỉ `perplexity.ai/automations`). Các bạn mô tả công việc và nhịp chạy bằng lời; nhịp chạy hỗ trợ từ mỗi 15 phút, hằng giờ, hằng ngày, các ngày trong tuần, hằng tuần đến hằng tháng, và thông báo gửi qua ứng dụng, push hoặc email. Automations dùng hạn mức credit của gói đăng ký, nên các bạn kiểm tra gói của mình trước khi đặt lịch. Xem [bài trợ giúp về Automations](https://www.perplexity.ai/help-center/en/articles/11521526-perplexity-tasks). Bản chất không đổi: thứ được hẹn giờ vẫn là một prompt.

### Nghiên cứu giải pháp kỹ thuật

Đây là việc chính mà mình dùng Perplexity. Ví dụ các bạn phân vân nên chọn công cụ nào để dựng full-text search (Elasticsearch hay một lựa chọn khác): ghi câu hỏi và yêu cầu so sánh dựa trên các bài viết thực tế của chuyên gia. Kết quả tổng hợp rất đầy đủ.

Perplexity còn xuất được kết quả ra Markdown hoặc PDF.

---

## Tự làm lại luồng Spec Kit bằng prompt

Phần này dùng Perplexity hỏi về **Spec Kit** để minh hoạ cách bắt kịp một công cụ mới. Prompt mẫu:

```text
What is Spec Kit and why use it in practice? Make some examples.
```

Kết quả cho biết Spec Kit đi theo hướng **specification-driven development**: định nghĩa spec trước, nhờ đó code sinh ra sạch hơn, đáng tin cậy hơn, output của AI khớp với mục tiêu dự án hơn và ít lỗi hơn. Quy trình gồm bốn giai đoạn:

```mermaid
flowchart LR
    S["Specify<br/>viết spec"] --> P["Plan<br/>lập kế hoạch"] --> T["Tasks<br/>chia task"] --> I["Implement<br/>hiện thực"]
```

Spec Kit được cài vào các CLI agent như Claude Code và Gemini CLI. Khi khởi tạo project, nó tạo sẵn các file lệnh để các bạn dùng dưới dạng **slash command** (lệnh bắt đầu bằng dấu `/`), tương ứng với ba bước specify, plan và tasks; bước cuối là implement.

Spec Kit là bộ công cụ mã nguồn mở của GitHub, được giới thiệu ngày 2/9/2025. Khi mới ra mắt, bài giới thiệu của GitHub hướng dẫn khởi tạo bằng lệnh sau, rồi dùng ba lệnh `/specify`, `/plan`, `/tasks` bên trong coding agent:

```bash
uvx --from git+https://github.com/github/spec-kit.git specify init <PROJECT_NAME>
```

> **Lưu ý:** Tính đến tháng 11/2026, cách cài và tên lệnh của Spec Kit đã đổi. Theo README và tài liệu hiện tại của dự án (cần Python 3.11 trở lên và công cụ `uv`):
>
> ```bash
> uv tool install specify-cli
> specify init my-project --integration claude
> ```
>
> Tham số `--integration` nhận khoá của coding agent các bạn dùng (`claude`, `gemini`, `codex`, `copilot`, `cursor-agent`…). Với Claude Code, các lệnh được cài thành skill trong `.claude/skills/speckit-<tên lệnh>/SKILL.md` và gọi bằng tên có tiền tố, theo thứ tự: `/speckit-constitution` (đặt nguyên tắc cho project), `/speckit-specify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-implement`, và bước mới `/speckit-converge`. Cú pháp gọi khác nhau giữa các agent (Codex dùng `$speckit-specify` chẳng hạn), nên các bạn xem [tài liệu Spec Kit](https://github.github.io/spec-kit/) cho đúng agent của mình. Bốn giai đoạn cốt lõi specify, plan, tasks, implement vẫn giữ nguyên.

Điểm đáng học ở đây: Spec Kit không có gì thần bí. Nó dùng một model mạnh và các system prompt đã được viết sẵn, được định nghĩa tốt nhất có thể. Các bạn vẫn có thể tự prompt ra luồng tương tự.

### Bước 1: viết spec

Ví dụ các bạn không biết viết phần core features hay user stories. Hãy nhờ AI. Prompt mẫu:

```text
Make a prompt for an MVP product with these sections:

Core features: list about 5 to 10 features.
Format: module name + short description.

User stories: about 5 stories.
Format: "As a [user role], I want to [action detail]."

Success metrics.

My product: pet shop website.
```

Model tự đặt tên cho sản phẩm, liệt kê các chức năng chính, viết năm user story theo đúng mẫu (thậm chí viết tốt hơn mẫu) và đưa ra success metrics. Phần ghi mẫu câu chính là **output format**.

### Bước 2: lập kế hoạch

Trong cùng cuộc chat:

```text
Make a plan to implement the project.
```

Model chia việc thành khoảng năm giai đoạn (phase).

### Bước 3: chia task

Tiếp tục yêu cầu chia nhỏ task cho một giai đoạn cụ thể. Model trả về một bảng task, ví dụ task 1 là tạo template HTML cơ bản.

Cách dùng chung là: chia nhỏ ra, cụ thể hoá, và khi đã có phần nền (spec) thì xử lý tiếp từ đó. Ngay cả một model nhỏ trong môi trường chatbot cũng làm được tới mức này. Trong môi trường agent với model mạnh (năm 2025 là Claude Opus 4.1), kết quả còn chi tiết hơn nhiều.

> **Lưu ý:** Tính đến tháng 11/2026, Claude Opus 4.1 đã được Anthropic ghi là retired trên nền tảng của hãng; các model hiện hành mạnh hơn và rẻ hơn (xem [bảng model của Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview)). Vì vậy nhận xét trên càng đúng hơn: model nào các bạn đang có cũng đủ để tự chạy luồng specify, plan, tasks bằng prompt.

---

## Sider, ChatGPT và cách chọn công cụ

### Sider: tiện ích ngay trong trình duyệt

**Sider** là một browser extension. Mình dùng nó cho các việc hằng ngày, và thế mạnh của nó là sự tiện lợi: không phải copy link dán qua lại giữa các nơi. Các tính năng đáng chú ý (theo bản năm 2025):

- Dịch một đoạn hoặc cả trang web, giữ câu gốc bên cạnh câu dịch. Có thể cấu hình model dùng để dịch; chọn model mạnh thì chính xác hơn với nội dung về code nhưng chậm hơn.
- Tóm tắt trang, hoặc chuyển trang web thành slide.
- Khung chat ngay bên cạnh trang đang đọc.
- Sinh ảnh với nhiều model, trong đó có Nano Banana, model sinh ảnh của Google, mà mình đánh giá là một trong những model tạo ảnh tốt nhất năm 2025 và lúc đó được dùng miễn phí.
- Với YouTube: dịch phụ đề ngay trên video, và rút ngắn video dài thành clip ngắn. Mình từng thử với một video khá dài và nhận lại bản tóm lược chỉ còn khoảng vài phút.

Mình không dùng Perplexity hay Sider để code. Việc code vẫn nên dùng các công cụ code chuyên dụng, vì cần không gian editor.

> **Lưu ý:** Sider là sản phẩm thương mại đổi tính năng, model và giá khá thường xuyên, nên từng tính năng ở trên có thể không còn nguyên như năm 2025; các bạn xem trang chính thức của Sider trước khi quyết định mua. Về model sinh ảnh, tính đến tháng 11/2026, trang model của Google liệt kê cả một dòng Nano Banana (bản gốc, Nano Banana Pro, Nano Banana 2 và 2.1), nên bản nói ở trên đã có nhiều thế hệ kế nhiệm.

### ChatGPT so với Perplexity

| | ChatGPT (trên nền tảng của OpenAI) | Perplexity |
|---|---|---|
| Định hướng | Đa dụng, việc gì cũng làm được từ trung bình đến ổn | Chuyên tìm kiếm và tổng hợp thông tin từ kết quả tìm kiếm |
| Tìm kiếm | Làm được, nhưng theo mình không bằng Perplexity về trải nghiệm và mức độ | Điểm mạnh nhất, độ chính xác tương đối cao |
| Sinh ảnh | Có sẵn, là thế mạnh | Chỉ gọi một model khác để sinh ảnh, không trực tiếp như ChatGPT |
| Chọn model | Model của OpenAI | Chọn được nhiều model khác nhau, trong đó có GPT-5 |

Một nhận xét cá nhân của mình: GPT-5 chỉ thật sự mạnh khi dùng chính hãng, tức là trên ứng dụng chat của OpenAI hoặc trên Codex ở terminal. Chọn GPT-5 trên một nền tảng khác thì kết quả yếu hơn. Lý do là mỗi nền tảng thiết kế agent của mình cho một mục đích riêng: cùng là GPT-5, nhưng trên Perplexity nó được đặt trong một hệ thống chuyên cho tìm kiếm.

### Thế mạnh của từng nhà cung cấp

Các hãng không còn phát triển theo chiều rộng như trước mà đi theo chiều sâu, mỗi hãng có một trọng tâm. Bảng dưới đây là nhận định của mình về năm 2025:

| Nhà cung cấp | Trọng tâm |
|---|---|
| Anthropic | Model chuyên code từ trước tới giờ |
| OpenAI | Model đa dụng, có các điểm nhấn như tạo hình ảnh. Gần đây chuyển hướng sang code nhưng theo mình chưa bằng Anthropic |
| Google | Context window rất rộng, một triệu token, và khả năng kiểm soát context lớn |

Về điểm cuối: không phải model nào có một triệu token cũng dùng tốt cả một triệu. Theo kinh nghiệm của mình trong năm 2025, Gemini 2.5 Pro vẫn xử lý tốt khi context lên tới 500K hay 800K token, trong khi nhiều model khác khi context lên quá cao thì bắt đầu "ngáo": không xử lý được, nhầm lẫn hoặc ảo giác. Chủ đề context sẽ được nói kỹ ở các bài sau.

> **Lưu ý:** Bảng định vị trên là ảnh chụp của năm 2025; tính đến tháng 11/2026, nó đã lệch khá nhiều. Context window 1M token nay có ở toàn bộ dòng Claude hiện hành và dòng Gemini 4, không còn là lợi thế riêng của Google. Gemini 2.5 Pro đã bị Google đánh dấu deprecated: không còn chọn được trong Google AI Studio, và từ 1/12/2026 các request tới nó được chuyển sang model khác. OpenAI đã chuyển sang dòng GPT-6. Điều còn nguyên giá trị là hiện tượng vừa mô tả: context càng đầy thì model càng dễ nhầm, và tài liệu của Anthropic gọi đó là context rot. Vì vậy các bạn đừng học thuộc "hãng nào mạnh mảng nào"; hãy xem trang model của từng hãng và tự thử trên việc của mình, đúng như lời khuyên ở mục dưới.

### Đừng chạy theo thị trường

- Khi dùng AI, các bạn chỉ cần nắm điểm mấu chốt là prompting và biết mỗi công cụ có ưu thế gì. Không cần chạy theo thị trường, hôm nay ra cái này, hôm sau ra cái kia.
- Chính cách prompt và cách sử dụng mới quyết định model có hiệu quả với các bạn hay không: cùng một model, người prompt rõ ràng nhận kết quả tốt hơn hẳn. Điều này đứng vững bất kể model nào. Năm 2025 mình có cảm giác các model đang tiến tới một điểm giới hạn và xêm xêm nhau, khó thấy khác biệt nhiều, nhưng chuyện đó còn nhiều tranh luận: các hãng vẫn liên tục ra thế hệ model mới, và khoảng cách giữa model lớn với model nhỏ, giữa model đời mới với model đời cũ vẫn thấy rõ ở những việc dài và nhiều bước.
- Các bạn phải tự dùng để so sánh. Với tác vụ đặc thù của các bạn, model này có thể tốt hơn model kia; code Java, JavaScript hay C# cũng cho kết quả khác nhau.
- Muốn trải nghiệm thì hoặc bỏ tiền, hoặc tranh thủ lúc còn miễn phí. Ví dụ năm 2025, Gemini CLI được dùng miễn phí, và mỗi khi ra model mới các hãng hay cho dùng miễn phí khoảng một tuần.

> **Lưu ý:** Tính đến tháng 11/2026, Gemini CLI không còn miễn phí cho cá nhân. Theo thông báo trong README của dự án và trang FAQ của Gemini Code Assist, từ ngày 18/6/2026 quyền dùng miễn phí cho cá nhân và các gói Google AI Pro, Ultra đã chuyển sang **Antigravity CLI**; không còn đăng nhập Gemini CLI bằng tài khoản Google cá nhân được nữa, và Gemini CLI nay hướng tới khách hàng doanh nghiệp. Hạn mức miễn phí của Antigravity CLI chưa có con số chính thức để dẫn ở đây, các bạn xem trên trang chính thức của Google. Xem [README của Gemini CLI](https://github.com/google-gemini/gemini-cli). Lời khuyên "tranh thủ lúc còn miễn phí" vẫn đúng về tinh thần, và chính ví dụ này cho thấy các chương trình miễn phí có thể kết thúc bất cứ lúc nào.

---

## Lỗi thường gặp và mẹo

- **Prompt chung chung.** "Viết gì đó về biến đổi khí hậu" hay "Make a simple application in React" vẫn chạy, nhưng model bị thả trôi. Hãy thêm context, mục tiêu, yêu cầu cụ thể và định dạng output.
- **Không nói định dạng output ngay từ đầu.** Sửa bằng một prompt thứ hai thì model phải xử lý lại context cũ và sinh lại kết quả, tốn gấp đôi. Muốn output thế nào thì ghi vào prompt đầu tiên.
- **Báo lỗi mà không dán lỗi.** "App bị crash, fix đi" buộc agent tự chạy lại app để tìm lỗi, tốn bước và tốn token. Hãy dán nguyên thông báo lỗi có tên file và số dòng.
- **Tiếp tục trong một cuộc chat đã "dính" kết quả sai.** Câu trả lời sai trước đó vẫn nằm trong context và ảnh hưởng tới câu sau. Hãy mạnh tay mở chat mới.
- **Chat quá dài rồi hỏi lại chuyện cũ.** Khi vượt context window, phần đầu cuộc trò chuyện bị bỏ và model không còn nhớ.
- **Gắn quá nhiều tool vào một agent.** System prompt phình to, được gửi lại ở mỗi lượt và tốn token kể cả với việc đơn giản. Hãy thiết kế mỗi agent cho một nhiệm vụ chuyên trách.
- **Tắt tìm kiếm web khi tra cứu.** Model dễ ảo tưởng. Với việc nghiên cứu, luôn bật tìm kiếm và kiểm tra nguồn.
- **Dùng model thinking cho việc đơn giản.** Tóm tắt hay dịch không cần thinking; model thinking cho kết quả tốt hơn nhưng chờ rất lâu, nhất là khi chạy trên máy cá nhân.
- **Chỉnh cả temperature, top-p và top-k cùng lúc.** Chỉ cần temperature là đủ cho hầu hết trường hợp. Việc cần chính xác như code thì đặt 0 hoặc 0.1, trừ khi nhà phát hành model khuyến nghị bộ tham số khác hoặc model không cho chỉnh.
- **Tin rằng temperature thấp là hết sai.** Temperature thấp chỉ làm câu trả lời ổn định hơn. Muốn đúng thì phải cho model nguồn thông tin và ràng buộc rõ ràng.
- **Kéo context length tối đa trên máy yếu.** Context càng lớn thì càng tốn RAM khi load model. Hãy chọn mức vừa với máy.
- **Mẹo: nhờ AI viết prompt.** Gán vai "prompt engineer" và đưa prompt thô của các bạn vào, rồi học từ bản được viết lại.
- **Mẹo: gán vai trò** là cách xác định ngữ cảnh nhanh nhất, đỡ phải viết nhiều dòng mô tả.
- **Mẹo: tắt thinking của Qwen3 bằng `/no_think`** khi làm việc đơn giản như tóm tắt hay dịch, để đỡ chờ và đỡ tốn context.
- **Mẹo: prompt tiếng Việt nhưng tìm nguồn tiếng Anh.** Dặn model chỉ tìm trên nguồn tiếng Anh rồi dịch về tiếng Việt.

---

## Câu hỏi thường gặp

**System prompt có được gửi lại ở mỗi lần prompt không?**
Có. Cứ mỗi lần các bạn gửi prompt, system prompt lại được đẩy vào cùng. Lượt sau cũng vậy. Vì thế agent càng nhiều tool, càng đa nhiệm thì càng tốn không gian cho system prompt, kể cả với những việc đơn giản không cần tool. LLM tính tiền theo token nên các bạn càng tốn tiền.

**Khi agent đi tìm kiếm trong source code nhiều lần, context window có bị ảnh hưởng không?**
Có. Kết quả của mỗi lần chạy lệnh, mỗi lần đọc file đều được đưa vào context. Chỉ một prompt cũng có thể dùng tới phần lớn context window. Khi sắp hết, agent tóm tắt những việc chính đã làm rồi bỏ phần cũ để chạy tiếp, nên những gì nằm trong phần bị bỏ thì model có thể không còn biết.

**Mỗi tab hay mỗi cuộc chat mới có context window riêng không?**
Có, mỗi cuộc chat riêng biệt hoàn toàn. Ngoại lệ là các ứng dụng như ChatGPT có tính năng memory: khi thấy thông tin quan trọng, nó tự lưu lại (các bạn sẽ thấy dòng "Memory updated"). Vì vậy sau khi dùng đủ lâu, các bạn hỏi "theo bạn tôi là người thế nào" thì nó trả lời được. Trừ khi có phần memory hoặc liên kết với lịch sử như vậy, các cuộc chat không biết gì về nhau.

**Phần thinking của model có tính vào context window không?**
Có. Thinking là văn bản do model sinh ra nên chiếm chỗ như mọi output khác; model thinking càng "nhiều chuyện" thì context càng nhanh đầy. Ở thử nghiệm 2, một prompt 35 token đã làm tràn cửa sổ 4K chủ yếu vì phần thinking. Với các dịch vụ trả tiền theo token, tài liệu của Anthropic cũng ghi rõ token thinking được tính tiền như token output.

**Chạy model trên máy mà rất chậm, CPU lên tới 300% thì làm sao?**
Cấu hình máy đang không chịu nổi model đó, hoặc các bạn đang dùng sai runtime. Hãy giảm xuống model nhẹ hơn hoặc model không có thinking, và giảm context length. Với máy Apple Silicon, chọn bản model MLX.

**CPU mạnh có đủ để chạy model không? Card tích hợp thì sao?**
Model chạy tốt nhất khi có card màn hình rời. Một card như NVIDIA RTX 3060 chạy tốt hơn CPU mạnh rất nhiều. Card tích hợp (onboard, lấy tài nguyên chia sẻ từ bo mạch chủ) thì không giúp được. Nếu dùng Windows và muốn chạy ngon thì nên có card rời; muốn chạy nhẹ nhàng thì giảm model, hoặc dùng máy chip Apple Silicon sẽ đỡ hơn. Trên Ubuntu, có thể phải cài thêm driver để dùng được card cho việc chạy model.

**Chỉ muốn tóm tắt thông tin thì dùng Search hay Research trên Perplexity?**
Dùng Search là đủ và nhanh hơn. Research chạy sâu hơn, phù hợp khi cần nghiên cứu kỹ một vấn đề.

**Vì sao bài này ít nói về ChatGPT?**
ChatGPT vẫn đáng dùng. Nó mạnh khi dùng chính hãng trên nền tảng của OpenAI hoặc trên Codex ở terminal, và là công cụ đa dụng, việc gì cũng làm được ở mức từ trung bình đến ổn. Riêng việc tìm kiếm và tổng hợp thông tin thì mình thấy Perplexity làm tốt hơn; ngược lại, ChatGPT có những thế mạnh riêng như sinh ảnh.

**Yếu tố nào làm nên khác biệt giữa model của OpenAI, Google và Anthropic?**
Mỗi hãng có một chiến lược tập trung riêng và đi theo chiều sâu. Theo nhận định của mình về năm 2025: Anthropic chuyên code, OpenAI đa dụng và mạnh về tạo hình ảnh, Google có context window một triệu token và kiểm soát context lớn tốt. Bảng định vị này đã thay đổi nhiều tính đến tháng 11/2026 (xem khối lưu ý ở mục [Sider, ChatGPT và cách chọn công cụ](#sider-chatgpt-và-cách-chọn-công-cụ)). Cách tốt nhất để nhận ra khác biệt là tự trải nghiệm trên tác vụ của chính mình.

---

## Bài tập thực hành

Năm bài tập dưới đây làm được với LM Studio và một model nhỏ; bài 4 và bài 5 có thể dùng bất kỳ công cụ AI nào các bạn đang có.

**Bài 1. Đếm token.** Mở [platform.openai.com/tokenizer](https://platform.openai.com/tokenizer). Dán một câu tiếng Anh khoảng 20 từ, ghi lại số ký tự và số token. Dán tiếp bản dịch tiếng Việt của chính câu đó và ghi lại hai con số tương ứng. Trả lời: quy tắc "một token khoảng bốn ký tự" có đúng với câu tiếng Việt của các bạn không? Từ nào bị tách thành nhiều token nhất?

**Bài 2. Sửa hành vi của model yếu bằng prompt.** Load một model cỡ 1B trong LM Studio với context length 4K. Hỏi `How many "r" in "strawberry"?` trong ba chat mới khác nhau và ghi lại ba câu trả lời. Sau đó, vẫn trong chat mới, thêm hướng dẫn bắt model tách từng ký tự rồi mới đếm, và hỏi lại ba lần. So sánh tỷ lệ trả lời đúng trước và sau. Giải thích vì sao mỗi lần thử phải mở chat mới.

**Bài 3. Làm tràn context window.** Vẫn với context length 4K, mở chat mới và bắt đầu bằng câu "Tôi tên là …, tôi thích món …". Sau đó yêu cầu model viết liên tiếp vài đoạn văn dài về các chủ đề khác nhau, vừa làm vừa theo dõi bộ đếm context. Khi bộ đếm vượt 100%, hỏi "Tôi tên gì và thích món gì?". Ghi lại model trả lời thế nào và đối chiếu với phần giải thích về cửa sổ trượt.

**Bài 4. Viết lại một prompt tệ.** Lấy prompt `Viết email xin nghỉ phép.` và viết lại sao cho có đủ: context (ai gửi cho ai, quan hệ thế nào), mục tiêu, yêu cầu cụ thể (nghỉ ngày nào, lý do, ai làm thay), ràng buộc (độ dài, giọng văn) và định dạng output. Chạy cả hai phiên bản trên cùng một model, mỗi bản trong một chat mới. Sau đó nhờ model đóng vai prompt engineer tối ưu bản của các bạn, và liệt kê hai điểm nó bổ sung mà các bạn đã bỏ sót.

**Bài 5. Tự chạy luồng spec, plan, tasks.** Chọn một sản phẩm nhỏ các bạn muốn làm (ví dụ trang đặt lịch cắt tóc). Trong một cuộc chat, lần lượt: (1) yêu cầu viết spec gồm core features theo mẫu "tên module + mô tả ngắn", năm user story theo mẫu "As a [role], I want to [action]", và success metrics; (2) yêu cầu lập kế hoạch hiện thực theo giai đoạn; (3) yêu cầu chia giai đoạn đầu tiên thành bảng task. Kiểm tra xem model có giữ đúng các output format các bạn đặt ra không; chỗ nào lệch thì sửa prompt đầu tiên và chạy lại từ đầu trong chat mới, thay vì nhắc bằng một prompt thứ hai.

---

## Tóm tắt

- **LLM** là mô hình ngôn ngữ lớn, sinh văn bản bằng cách dự đoán token tiếp theo dựa trên bảng xác suất, lặp lại cho tới khi hoàn tất câu trả lời.
- **Token** xấp xỉ một chữ (chữ dài có thể là nhiều token; với tiếng Việt nên đo bằng tokenizer thay vì ước lượng). **Context window** là số token tối đa model xử lý được; nó chứa cả input, output, phần thinking, kết quả tool và system prompt.
- **Temperature** thấp cho việc cần chính xác như code (0 hoặc 0.1), cao cho việc sáng tạo. **Top-p** lọc token theo tổng xác suất tích luỹ, **top-k** lọc theo số lượng. Thường chỉ cần chỉnh temperature, và chỉ khi các bạn lập trình gọi LLM. Temperature thấp cho kết quả ổn định hơn chứ không bảo đảm đúng, và nhiều model đời mới không còn cho chỉnh các tham số này.
- **Prompt tốt** có context, mục tiêu, yêu cầu cụ thể, ví dụ khi cần, ràng buộc và định dạng output. Muốn gì thì nói ngay từ prompt đầu tiên.
- Trong **lập trình**: nêu tech stack, chức năng, cách lưu dữ liệu, ràng buộc kỹ thuật; khi thêm tính năng thì mô tả cấu trúc hiện tại; khi báo lỗi thì dán nguyên thông báo lỗi.
- **Chatbot** đưa thông tin để các bạn tự làm; **agent** là hệ thống tự động dùng LLM làm bộ não và dùng tools để làm thay. Agent gồm **model, memory, tools**, được điều khiển bằng **system prompt**.
- Tool hoạt động theo cơ chế **function calling**: tool được mô tả cho model, LLM quyết định gọi tool nào với tham số gì, phần mềm agent thực hiện lời gọi, rồi LLM viết kết quả thành câu trả lời.
- Mỗi agent nên có **một nhiệm vụ chuyên trách**. System prompt được gửi lại ở mỗi lượt, nên nhiều tool là tốn token và tốn tiền; prompt caching giảm được tiền nhưng không giảm chỗ chiếm trong context.
- Khi context sắp đầy, agent **tóm tắt rồi bỏ phần cũ**. Thứ gì không còn trong context window thì model không biết.
- **Model yếu vẫn điều chỉnh được bằng prompt**: bắt nó làm từng bước (tách ký tự rồi đếm) thì ra kết quả đúng.
- **Gán vai trò** để xác định ngữ cảnh nhanh (nó định hướng giọng văn và nội dung, không "bật" một chuyên gia nào bên trong model); **nhờ AI viết prompt** bằng cách gán vai prompt engineer. Phần hướng dẫn lặp lại nhiều lần chính là thứ nên đặt vào system prompt.
- **Chọn công cụ theo thế mạnh**: Perplexity cho tìm kiếm và nghiên cứu có nguồn, Sider cho tiện ích trong trình duyệt, ChatGPT cho việc đa dụng và sinh ảnh, công cụ code chuyên dụng cho việc code.
- Đừng chạy theo từng model mới ra. Cách các bạn prompt và sử dụng mới là thứ quyết định hiệu quả, và phải tự trải nghiệm trên công việc của mình.

---

[← Bài trước](00-gioi-thieu-khoa-hoc.md) · [Mục lục](README.md) · [Bài tiếp →](02-ai-agent-cho-lap-trinh.md)
