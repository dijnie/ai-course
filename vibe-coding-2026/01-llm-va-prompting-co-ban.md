# Bài 1: LLM và prompting cơ bản

[← Bài trước](00-gioi-thieu-khoa-hoc.md) · [Mục lục](README.md) · [Bài tiếp →](02-coding-agent-va-cach-giao-viec.md)

Trước khi dùng AI để lập trình, các bạn cần hiểu thứ mình đang ra lệnh: một LLM sinh chữ như thế nào, token và context window là gì, và vì sao cùng một model mà người này dùng hiệu quả còn người kia thì không. Bài này đi nhanh qua phần cơ chế của LLM, rồi dành phần lớn thời lượng cho hai nội dung các bạn sẽ dùng suốt khoá: **prompting** và **tool calling**, cơ chế biến một chatbot thành agent. Phần thực hành chạy model ngay trên máy bằng LM Studio, sau đó là cách nhờ AI viết prompt và cách dùng công cụ nghiên cứu để bắt kịp một chủ đề mới.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [LLM hoạt động thế nào](#llm-hoạt-động-thế-nào)
- [Token và context window](#token-và-context-window)
- [Tham số sinh văn bản](#tham-số-sinh-văn-bản)
  - [Effort (mức độ suy luận)](#effort-mức-độ-suy-luận)
- [Prompt engineering là gì](#prompt-engineering-là-gì)
- [Prompt cho công việc lập trình](#prompt-cho-công-việc-lập-trình)
- [Từ chatbot đến agent](#từ-chatbot-đến-agent)
- [Thực hành với LM Studio](#thực-hành-với-lm-studio)
- [Gán vai trò và nhờ AI viết prompt](#gán-vai-trò-và-nhờ-ai-viết-prompt)
- [Dùng công cụ nghiên cứu](#dùng-công-cụ-nghiên-cứu)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Bài tập thực hành](#bài-tập-thực-hành)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu LLM sinh văn bản bằng cách dự đoán token tiếp theo trong một vòng lặp.
- Nắm được token, tokenization, context window và điều gì xảy ra khi cuộc trò chuyện vượt quá context window.
- Biết temperature, top-p, top-k điều khiển bước chọn token thế nào, và biết ở đâu các bạn còn chỉnh được chúng, ở đâu thì không.
- Viết được một prompt có context, mục tiêu, yêu cầu cụ thể, ràng buộc và định dạng output; áp dụng được cho việc lập trình.
- Phân biệt chatbot và agent, biết ba thành phần của một agent (model, memory, tools) và cơ chế tool calling.
- Tự chạy một model trên máy bằng LM Studio và dùng prompt để điều chỉnh hành vi của model nhỏ.
- Biết gán vai trò, nhờ AI viết lại prompt, và dùng công cụ nghiên cứu có nguồn để tìm hiểu một giải pháp kỹ thuật.

## Chuẩn bị

- Cài **LM Studio** từ [lmstudio.ai/download](https://lmstudio.ai/download). Các bước tải model nằm ở phần [Thực hành với LM Studio](#thực-hành-với-lm-studio).
- Kiểm tra cấu hình máy theo trang [System Requirements](https://lmstudio.ai/docs/app/system-requirements) của LM Studio:

| Hệ điều hành | Yêu cầu |
|---|---|
| macOS | Máy Apple Silicon, macOS 14.0 trở lên. Nên có RAM từ 16 GB; máy 8 GB vẫn chạy được model nhỏ với context vừa phải. Mac chip Intel không được hỗ trợ |
| Windows | x64 (CPU có tập lệnh AVX2) hoặc ARM. Nên có RAM từ 16 GB và card rời từ 4 GB VRAM |
| Linux | x64 hoặc ARM64, bản AppImage, Ubuntu 20.04 trở lên |

- Ổ đĩa còn trống khoảng 5 GB cho hai model dùng trong bài (khoảng 0,75 GB và 3,75 GB).
- Một tài khoản AI bất kỳ mà các bạn đang có (ChatGPT, Claude, Gemini, Perplexity…) để thử lại các prompt. Chưa có tài khoản trả tiền nào thì LM Studio là đủ cho gần hết bài này; riêng phần công cụ nghiên cứu cần một tài khoản Perplexity miễn phí.
- Không cần kiến thức toán hay machine learning.

---

## LLM hoạt động thế nào

LLM (Large Language Model) là một mô hình ngôn ngữ lớn, được huấn luyện trên một lượng văn bản rất lớn. Kiến trúc đứng sau LLM là **Transformer**, do Google công bố năm 2017 trong bài báo "Attention Is All You Need". Bài báo dùng dịch máy làm bài toán thử nghiệm, nên nhiều người nghĩ LLM sinh ra để dịch. Thực ra dịch chỉ là bài toán thử nghiệm của bài báo đó.

Các model GPT của OpenAI kế thừa kiến trúc này và được huấn luyện cho một việc tổng quát hơn nhiều: đoán phần văn bản tiếp theo. Mọi LLM các bạn dùng trong khoá này, từ dòng GPT của OpenAI, Claude của Anthropic, Gemini của Google cho tới các model mở như Gemma hay Qwen chạy trên máy, đều làm đúng một việc đó. Tên model đổi rất nhanh, còn nguyên lý dưới đây thì không đổi theo tên model.

Ngày nay LLM được dùng để tạo nội dung, dịch, phân tích dữ liệu, nghiên cứu và hỏi đáp, viết code, và làm bộ não cho các hệ thống agent.

### Dự đoán token tiếp theo

Đầu vào của LLM là văn bản. Các model hiện nay nhận được cả hình ảnh và nhiều định dạng khác, nhưng bên trong, mọi thứ đều được quy về một dãy token.

Lấy ví dụ câu đầu vào là "The weather is very". Nhiệm vụ của model là viết tiếp câu này. Bên trong model có nhiều bước tính toán, và bước cuối cùng là **token prediction**: model tính ra một bảng xác suất cho những chữ có thể xuất hiện tiếp theo. Chẳng hạn "sunny" được 87%, "nice" và vài chữ khác chia nhau phần còn lại. Chữ "sunny" được chọn, câu trở thành "The weather is very sunny".

![Dãy chữ The weather is very, bên cạnh là các chữ ứng viên đứng trên cột xác suất, sunny cao nhất được nhấc lên nối vào cuối câu](hinh/01-du-doan-token.webp)

Sau đó model lấy cả câu mới làm đầu vào và dự đoán chữ tiếp theo nữa. Cứ như thế cho tới khi model sinh ra một token đặc biệt báo hiệu kết thúc. LLM chạy theo một vòng lặp, mỗi vòng sinh đúng một token.

```mermaid
flowchart LR
    A["Input: The weather is very"] --> B["Tokenization"]
    B --> C["Model tính xác suất<br/>cho token tiếp theo"]
    C --> D["Chọn một token<br/>ví dụ: sunny"]
    D --> E{"Đã gặp token kết thúc?"}
    E -- "Chưa" --> F["Nối token vào input"]
    F --> C
    E -- "Rồi" --> G["Trả về câu trả lời"]
```

Có hai hệ quả các bạn cần nhớ từ sơ đồ này:

- **Model không bắt buộc lấy chữ có xác suất cao nhất.** Nó có thể bốc ngẫu nhiên trong nhóm các chữ ứng viên, theo tỷ lệ xác suất của chúng. Vì vậy cùng một câu hỏi, hai lần hỏi có thể cho hai câu trả lời khác nhau. Các tham số ở phần [Tham số sinh văn bản](#tham-số-sinh-văn-bản) chính là các núm điều khiển bước bốc chọn này.
- **Mọi chữ trong đầu vào đều làm thay đổi bảng xác suất.** Model không "hiểu ý" theo kiểu con người; nó viết tiếp dựa trên toàn bộ những gì đang nằm trước mặt. Đây là lý do prompt viết khác đi thì kết quả khác đi, và là nền của toàn bộ phần prompting phía sau.

---

## Token và context window

### Tokenization

Trước khi tính toán, model thực hiện **tokenization**: tách văn bản đầu vào thành các token. Gọi token là "chữ" thì không chính xác hoàn toàn, vì một chữ dài có thể bị tách thành vài token, và dấu câu hay khoảng trắng cũng là token. Cách hình dung dễ nhất là coi một token xấp xỉ một chữ ngắn.

Con số ước lượng phổ biến chỉ đúng với tiếng Anh. Theo [bài hướng dẫn về token của OpenAI](https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them), một token ứng với khoảng bốn ký tự, tức khoảng ba phần tư một từ (100 token là khoảng 75 từ). Bài đó cũng ghi rõ ở các ngôn ngữ khác, quan hệ giữa ký tự, từ và token có thể khác đi. Với tiếng Việt có dấu, các bạn đừng suy từ quy tắc tiếng Anh mà hãy dán thử một đoạn vào tokenizer để xem con số thật.

Các bạn tự xem bằng trang **Tokenizer** của OpenAI:

1. Mở [platform.openai.com/tokenizer](https://platform.openai.com/tokenizer).
2. Dán một đoạn văn bản bất kỳ vào ô nhập.
3. Xem cách đoạn văn bị tách thành các mảnh được tô màu. Một chữ viết liền có thể bị tách làm hai, phần "'s" đứng sau danh từ thường là một token riêng.
4. Nhìn số token và số ký tự ở phía dưới. Con số cần quan tâm là số token.
5. Chuyển sang chế độ xem **Token IDs** để thấy mỗi token được quy ra một con số định danh.

Mỗi model có một bộ từ vựng riêng và đã gán sẵn ID cho từng token, nên cùng một đoạn văn, model khác nhau đếm ra số token khác nhau. Ngay trong một hãng, các thế hệ model cũng có thể dùng tokenizer khác nhau. Khi cần con số chính xác cho một model cụ thể, các bạn dùng công cụ đếm token của chính hãng đó (các API đều có endpoint đếm token), và với model chạy trên máy thì nhìn bộ đếm của LM Studio.

### Context window

Mỗi model có một **context window**, tạm hiểu là số token tối đa model nhìn thấy được trong một lần xử lý. Model có context window 32K thì chỉ làm việc được với khoảng 32.000 token. Thứ gì nằm ngoài cửa sổ đó thì với model là không tồn tại.

Vài con số để các bạn hình dung, lấy từ trang model chính thức của từng bên:

| Model | Chạy ở đâu | Context window |
|---|---|---|
| Claude Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5 | API của Anthropic | 1M token |
| GPT-6.2 Astra, GPT-6.2 Sol | API của OpenAI | 1,05M token |
| Gemini 4 (Carbon, Neon, Hydrogen, Argon) | API của Google | 1M token |
| Gemma 4 E2B, E4B | Trên máy (LM Studio) | 128K token |
| Gemma 3 1B | Trên máy (LM Studio) | 32K token |
| Qwen3.5 4B | Trên máy (LM Studio) | 262.144 token |

Nguồn: [bảng model của Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview), [trang model của OpenAI](https://developers.openai.com/api/docs/models), [trang model của Gemini](https://aistudio.google.com/docs/models), [catalog model của LM Studio](https://lmstudio.ai/models) và [model card của Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B). Theo bảng model của Anthropic, 1M token trên tokenizer hiện tại của Claude ứng với khoảng 555 nghìn từ tiếng Anh.

Ba điều quan trọng về context window:

- **Nó tính cả hai chiều.** Những gì các bạn gửi vào, những gì model sinh ra, cả phần thinking của model, đều chiếm chỗ. Một cuộc trò chuyện cứ kéo dài mãi thì tới một lúc sẽ chạm ngưỡng.
- **Con số trên trang model là mức tối đa.** Khi chạy trên máy, context window thực tế là con số các bạn đặt lúc load model, và nó bị giới hạn bởi RAM. Model hỗ trợ 128K không có nghĩa là máy các bạn load được 128K.
- **Cửa sổ rộng không có nghĩa là nhét nhiều thì tốt.** [Tài liệu về context window của Anthropic](https://platform.claude.com/docs/en/build-with-claude/context-windows) gọi tên hiện tượng **context rot**: số token trong context càng nhiều thì độ chính xác và khả năng nhớ lại của model càng giảm.

### Chạm ngưỡng thì chuyện gì xảy ra

Nhiều người nghĩ đơn giản là model dừng lại. Trên thực tế, kết quả phụ thuộc vào ứng dụng đứng giữa các bạn và model:

| Tình huống | Điều thường xảy ra |
|---|---|
| Gọi thẳng API | Request bị từ chối nếu input đã dài hơn context window, hoặc model dừng sinh giữa chừng khi chạm trần |
| Ứng dụng chat | Bỏ bớt các lượt cũ nhất để chừa chỗ cho lượt mới, theo kiểu cửa sổ trượt (sliding window) |
| Coding agent | Tóm tắt phần đã làm thành một đoạn ngắn rồi mới bỏ phần cũ |

Ở cả ba trường hợp, kết luận giống nhau: thông tin nào không còn nằm trong context window thì model không biết. Phần thực hành với LM Studio cho các bạn tận mắt thấy trường hợp thứ hai. Trường hợp thứ ba, cùng các kỹ thuật giữ context gọn khi làm dự án, là nội dung của [Bài 3](03-context-engineering-cho-du-an.md).

---

## Tham số sinh văn bản

Temperature, top-p và top-k điều khiển cách chọn token. Các bạn sẽ thử ba tham số này với model chạy trên máy. Với model có khả năng suy luận, một số API còn cho chọn mức `effort` để điều chỉnh lượng xử lý model dành cho yêu cầu.

### Temperature

**Temperature** quyết định độ ngẫu nhiên (randomness) khi chọn token.

- Temperature càng thấp, model càng thiên về token có xác suất cao nhất, câu trả lời càng nhất quán giữa các lần hỏi (tiếng Anh gọi là deterministic). Hỏi "Thủ đô của Việt Nam là gì?" với temperature bằng 0, model gần như lần nào cũng trả lời y như nhau.
- Temperature càng cao, phân bố xác suất càng "phẳng", những chữ ít khả năng cũng có cơ hội được chọn, câu trả lời càng bay bổng và khác nhau giữa các lần.

![Nhiệt kế lạnh đi với một cột xác suất vượt hẳn các cột khác, nhiệt kế nóng đi với cùng các cột đó nhưng đã thấp đều nhau](hinh/01-temperature.webp)

Ví dụ với câu hỏi về thủ đô nước Pháp trên một model nhỏ:

| Temperature | Câu trả lời thường thấy |
|---|---|
| 0.2 | Ngắn gọn: thủ đô là Paris, thêm một ý rồi hết |
| 0.7 | Dài dòng hơn, thêm vài chi tiết |
| 1.2 | Bắt đầu "văn chương", thêm thắt như đang viết tiểu thuyết |

Đọc bảng này cần lưu ý: temperature không trực tiếp điều khiển độ dài. Câu trả lời dài ra là hệ quả của việc model bắt đầu thêm thắt. Muốn câu trả lời ngắn hay dài, các bạn nói thẳng trong prompt ("trả lời trong ba câu") hoặc giới hạn số token output.

Hai điều cần biết để không hiểu quá lời khuyên "việc cần chính xác thì đặt temperature thấp":

- Temperature thấp làm câu trả lời **ổn định** hơn, không làm nó **đúng** hơn. Model vẫn có thể trả lời sai một cách rất nhất quán.
- Temperature bằng 0 cũng không bảo đảm output giống hệt nhau giữa các lần gọi. Tài liệu của Anthropic ghi rõ điều này.

### Top-p

**Top-p** giới hạn nhóm token được xem xét theo **tổng xác suất tích luỹ** (cumulative): sắp xếp các token từ xác suất cao xuống thấp, cộng dồn dần, và chỉ giữ những token nằm trong ngưỡng p.

![Chín cột xác suất xếp từ cao xuống thấp được nối đuôi đổ vào ống đong, các cột tràn qua vạch ngưỡng bị để ra ngoài](hinh/01-top-p.webp)

Ví dụ có chín token ứng viên, token đầu có xác suất 0,28 và token thứ hai 0,22:

| Top-p | Token được xem xét |
|---|---|
| 0.5 | Hai token đầu, vì tổng của chúng là 0,50. Token thứ ba làm vượt ngưỡng nên bị loại |
| 0.9 | Sáu token đầu, vì tổng tích luỹ tới token thứ sáu là 0,88. Thêm token thứ bảy thì thành 0,92, vượt ngưỡng |

Top-p càng cao thì model có càng nhiều lựa chọn. Top-p thấp chỉ loại bỏ những chữ ít khả năng, nên câu trả lời an toàn và dễ đoán hơn; thông tin đúng hay sai thì nó không kiểm tra được. Chống ảo tưởng phải dựa vào ràng buộc trong prompt và nguồn dữ liệu, như sẽ nói ở phần prompt engineering.

### Top-k

**Top-k** không quan tâm tới tổng xác suất, chỉ quan tâm tới số lượng: top-k bằng 5 nghĩa là chỉ xét năm token có xác suất lớn nhất, bất kể xác suất của chúng là bao nhiêu. Quy luật giống hệt: k càng thấp thì model càng dễ đoán trước (predictable), k càng cao thì nội dung càng đa dạng.

![Một khung giấy đặt lên hàng chín cột xác suất, chỉ lộ ra đúng năm cột đầu, các cột còn lại bị che mờ](hinh/01-top-k.webp)

| Tham số | Điều khiển gì | Giá trị thấp | Giá trị cao |
|---|---|---|---|
| Temperature | Độ ngẫu nhiên khi chọn token | Nhất quán, dễ lặp lại | Sáng tạo, bay bổng |
| Top-p | Nhóm token theo tổng xác suất tích luỹ | Ít lựa chọn, an toàn | Nhiều lựa chọn, khác biệt |
| Top-k | Nhóm token theo số lượng | Dễ đoán trước | Đa dạng hơn |

### Ở đâu còn chỉnh được, ở đâu không

Đây là điểm người mới hay vấp nhất khi đọc các bài hướng dẫn trên mạng rồi đem áp vào API. Với các model thương mại đời mới, ba tham số này không còn là thứ các bạn điều khiển:

| Nơi chạy model | `temperature`, `top_p`, `top_k` | Cách định hướng câu trả lời |
|---|---|---|
| Claude Fable 5.2, Opus 5.5, Sonnet 5.5 (Claude API) | Phải bỏ khỏi request; gửi kèm sẽ nhận lỗi 400 | Prompt và `output_config.effort` |
| GPT-6.2 Astra, GPT-6.2 Sol (OpenAI API) | Phải bỏ `temperature`, `top_p` (và `logprobs`) khỏi request | Prompt và mức reasoning effort |
| Gemini 4 và Gemini từ 3.6 trở lên (Gemini API) | Giá trị tuỳ chỉnh bị bỏ qua, response kèm header cảnh báo deprecation | Prompt, và `thinking_level` |
| Ứng dụng chat, coding agent | Thường do ứng dụng đặt sẵn | Prompt và mức suy luận nếu công cụ có bộ chọn |
| Model chạy trên máy (LM Studio) | Chỉnh được đầy đủ | Không cần thay |

Nguồn: [hướng dẫn chuyển sang Claude Opus 5.5](https://platform.claude.com/docs/en/models/opus-5-5/migration-guide) và [Claude Sonnet 5.5](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide), [hướng dẫn dùng model mới nhất của OpenAI](https://developers.openai.com/api/docs/guides/latest-model), [trang Text generation của Gemini API](https://aistudio.google.com/docs/text-generation).

> **Lưu ý:** Nếu các bạn chép một đoạn code gọi API có sẵn `temperature=0` rồi đổi tên model sang model mới, request có thể bị lỗi 400 (Claude, OpenAI) hoặc giá trị bị bỏ qua mà các bạn không hay biết (Gemini). Trước khi đặt bất kỳ tham số sinh văn bản nào, hãy mở trang tài liệu của đúng model mình gọi.

Với model chạy trên máy, kinh nghiệm để khỏi rối:

- **Dùng bộ tham số nhà phát hành khuyến nghị.** Model card thường cho sẵn cả bộ. Ví dụ model card của Qwen3.5-4B khuyến nghị temperature 1.0, top-p 0.95, top-k 20 cho chế độ thinking thông thường, và hạ temperature xuống 0.6 cho việc code cần chính xác. LM Studio thường nạp sẵn các giá trị này khi các bạn tải model từ catalog.
- **Tự chỉnh thì mỗi lần chỉ đổi một tham số**, để biết thay đổi nào gây ra khác biệt. Bắt đầu bằng temperature; chỉ đụng tới top-p hoặc top-k khi đã chỉnh temperature mà model vẫn chưa cân bằng như mong muốn.
- Về mặt cơ chế, ba tham số áp dụng được cùng lúc. Quy tắc "mỗi lần một tham số" là để các bạn kiểm soát được thí nghiệm, không phải giới hạn kỹ thuật.

Một ví dụ về việc đặt sai: chatbot chăm sóc khách hàng chạy model mở mà ép các tham số quá thấp sẽ trả lời rất cứng và cộc lốc, kiểu "Sản phẩm này chưa có bảo hành". Trường hợp đó cần nới ra một chút, hoặc tốt hơn là dặn giọng văn ngay trong system prompt.

### Effort (mức độ suy luận)

**Effort** cho model biết nên dành bao nhiêu công sức xử lý một yêu cầu. Mức cao thường cho model thêm dư địa để phân tích nhiều bước hoặc cân nhắc các giả thuyết. Các bạn có thể phải đợi lâu hơn và dùng nhiều token hơn, dù phần trả lời nhìn thấy vẫn chỉ có vài dòng. Số token thực tế còn phụ thuộc vào model và độ khó của yêu cầu.

![Ba bàn làm việc với đồng hồ cát lớn dần: một tấm thẻ làm nhanh, một trang ghi các bước, một bảng điều tra có log và nhiều giả thuyết; cả ba cùng ra một mẩu trả lời nhỏ như nhau](hinh/01-effort.webp)

| Mức tham khảo | Ví dụ khi lập trình |
|---|---|
| **Thấp** (`low`) | Đổi tên một biến hoặc tóm tắt một đoạn diff ngắn. Đầu vào và kết quả mong muốn đều rõ. |
| **Vừa** (`medium`) | Thêm một trường vào form, cập nhật validation và bổ sung test cho trường hợp bỏ trống. |
| **Cao** (`high`) | Tìm nguyên nhân dữ liệu bị lưu hai lần khi một request hết thời gian chờ và được gửi lại. Cung cấp log, đoạn code liên quan và bước tái hiện để model đối chiếu các giả thuyết. |

Các tên mức, giá trị mặc định và phạm vi hỗ trợ tuỳ model. Claude Messages API dùng `output_config.effort`. OpenAI Responses API dùng `reasoning.effort`, còn Chat Completions dùng `reasoning_effort`. Gemini Interactions API dùng `thinking_level`. [Claude API](https://platform.claude.com/docs/en/build-with-claude/effort) · [OpenAI API](https://developers.openai.com/api/docs/guides/reasoning) · [Gemini API](https://aistudio.google.com/docs/thinking)

Khi chưa biết chọn mức nào, bắt đầu với mặc định của model. Muốn đo xem tăng effort có đáng không, giữ nguyên model, prompt và dữ liệu đầu vào rồi chạy một lần ở mỗi mức. So kết quả bằng test hoặc đáp án đã biết, đồng thời ghi thời gian và số token từ API. Nếu thiếu log hay bước tái hiện, bổ sung dữ kiện đó trước khi thử lại.

Temperature tác động vào việc chọn token. Effort tác động vào lượng xử lý model dành cho nhiệm vụ. Yêu cầu về độ dài, chẳng hạn “tóm tắt trong ba gạch đầu dòng”, vẫn nên ghi thẳng trong prompt ngay cả khi các bạn chọn mức effort cao.

---

## Prompt engineering là gì

**Prompt** là cách chúng ta ra lệnh cho AI, tức là cách chúng ta giao tiếp với AI. Giao tiếp với AI cũng giống giao tiếp với người: nói cộc lốc, không đầu không đuôi thì người nghe không hiểu mình muốn gì. Trình bày rõ ràng, có đầu có đuôi, muốn gì nói rõ ra thì mới là giao tiếp hiệu quả.

**Prompt engineering** là cách đưa input vào LLM để nhận được output chính xác hơn, hợp lý hơn và hữu ích hơn. Prompt là nơi các bạn mô tả mục tiêu, đưa dữ kiện và nêu tiêu chí để kiểm tra kết quả.

### Các thành phần của một prompt tốt

- **Cung cấp context.** Nếu các bạn nhắn "Apple này có ngon không?", người đọc không biết các bạn đang nói về trái táo hay về sản phẩm của công ty Apple. Trong tiếng Việt, chữ "ngon" cũng có hai nghĩa: hỏi vị của món ăn, hoặc hỏi một thứ có xịn không. Câu hỏi mập mờ thì phải bổ sung thông tin.
- **Cụ thể (specific).** Nói rõ muốn gì thay vì nói chung chung.
- **Dùng ví dụ (examples).** Nếu muốn output theo một kiểu nhất định, các bạn đưa ví dụ mẫu. Kỹ thuật này có tên là **few-shot prompting**.
- **Đặt ràng buộc (constraints).** Ràng buộc thường gặp nhất là chống ảo tưởng (hallucination): dặn model chỉ dùng thông tin trong những tài liệu hoặc những website được chỉ định, và nếu không có thông tin thì nói "tôi không biết".
- **Nói rõ định dạng output.** Bảng, gạch đầu dòng, JSON, độ dài bao nhiêu, giọng văn thế nào.
- **Tổ chức prompt rõ ràng (structure).** Một yêu cầu vài câu thì không cần tiêu đề hay nhãn gì cả. Với prompt dài, trộn lẫn hướng dẫn, tài liệu, ví dụ và dữ liệu đầu vào, thì cấu trúc giúp cả model lẫn người đọc. [Tài liệu prompting của Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) khuyên bọc từng loại nội dung trong thẻ XML riêng (như `<instructions>`, `<context>`, `<input>`) để model không nhầm phần nào là lệnh, phần nào là dữ liệu.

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

### Ví dụ: prompt tệ và prompt tốt

Prompt cơ bản:

```text
Viết gì đó về biến đổi khí hậu.
```

Prompt này vẫn chạy được, nhưng model bị thả trôi, muốn trả lời sao cũng được. Nó không có context hay mục tiêu, không cụ thể, không nói gì về định dạng và độ dài. Các bạn muốn một bài luận, một bài post hay thứ gì khác thì model không biết.

Prompt tốt hơn:

```text
Tôi đang chuẩn bị một bài thuyết trình 5 phút cho học sinh cấp hai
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

Prompt này hiệu quả hơn vì nó có context, có mục tiêu, có yêu cầu rõ ràng về nội dung và có định dạng output. Các nhãn như "Context", "Task", "Format" mà các bạn hay thấy trong tài liệu về prompt chỉ để dễ hiểu, không bắt buộc phải ghi vào prompt.

Không phải lúc nào các bạn cũng cần viết dài tới mức này. Nhưng nếu các bạn đang viết **system prompt** cho một agent thì càng phải đầu tư, vì system prompt ảnh hưởng tới hành vi của agent trong mọi lượt.

---

## Prompt cho công việc lập trình

Các model mạnh hiện nay tự hiểu nhiều thứ vì chúng đã được huấn luyện trên rất nhiều source code. Nhưng "tự hiểu" nghĩa là tự chọn giúp các bạn, và lựa chọn của nó chưa chắc là thứ các bạn muốn. Prompt rõ ràng giúp model nào cũng làm tốt hơn, và càng cần khi các bạn dùng model nhỏ, model rẻ hoặc model chạy trên máy: chỉ viết một câu ngắn thì code sinh ra từ model nhỏ thường thiếu nhiều thứ.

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
- Dùng functional components và hooks, không dùng class component.
- Không thêm thư viện quản lý state bên ngoài.
```

Giải thích từng phần:

- **Chức năng:** model mặc định hiểu todo list cần thêm, sửa, xoá. Ghi ra là để các bạn kiểm soát chi tiết hơn.
- **Lưu trữ dữ liệu:** nếu không yêu cầu, model thường chỉ giữ dữ liệu trong bộ nhớ, tải lại trang là mất.
- **Ràng buộc:** model mạnh thường tự chọn hợp lý, model nhỏ thì chưa chắc. Ràng buộc còn chặn việc model tự ý kéo thêm thư viện.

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

Khi làm việc với một coding agent, agent tự đọc được file trong project nên các bạn không phải mô tả cấu trúc dài như trên; chỉ cần chỉ đúng file. Cách giao việc cho agent là nội dung của [Bài 2](02-coding-agent-va-cach-giao-viec.md).

### Báo lỗi

Khi app crash, nhiều bạn gõ rất hồn nhiên:

```text
App của tôi bị crash rồi, fix đi.
```

Agent vẫn làm được, nhưng nó phải tốn thêm bước: tự khởi động lại app để bắt lỗi. Nếu trước đó các bạn tự chạy app chứ không phải agent chạy, thì agent không hề có thông tin về lỗi. Việc đi tìm lại lỗi tốn nhiều bước và nhiều token.

Nếu các bạn đang cầm thông báo lỗi trong tay thì dán luôn vào:

```text
App bị crash với lỗi sau khi bấm nút "Thêm":

<dán nguyên thông báo lỗi và stack trace vào đây>
```

Chỉ cần thông báo lỗi có tên file và số dòng là agent biết ngay cần đọc chỗ nào. Cũng giống như chính các bạn: nhìn vào thông báo lỗi là biết phải mở file nào.

---

## Từ chatbot đến agent

### Chatbot chỉ trả lời, agent làm thay

Chatbot chủ yếu cung cấp thông tin. Ví dụ các bạn yêu cầu: "Tìm những bài blog có hiệu quả tốt nhất của tôi trong quý trước và lên lịch đăng mạng xã hội cho từng bài". Chatbot hiểu câu này và đưa ra một số cách làm, nhưng đọc xong các bạn phải tự làm.

Trong lập trình cũng vậy. Các bạn nhờ chatbot làm một form login bằng React và Tailwind, nó sinh ra code ngay trong khung chat. Sau đó các bạn phải tự copy và dán code vào project của mình.

Với **agent**, vẫn là prompt đó nhưng agent tự làm: tự truy vấn dữ liệu, tự phân tích, tự lên lịch đăng bài. Để làm được vậy, agent phải được cấp các công cụ (tools). Một coding agent sửa được code trên máy các bạn là vì nó có các tool đọc file, sửa file, tạo file và chạy lệnh.

| | Chatbot | Agent |
|---|---|---|
| Kết quả | Thông tin, hướng dẫn, đoạn code trong khung chat | Công việc được thực hiện xong |
| Người dùng | Tự đọc rồi tự làm, tự copy code | Giao việc và kiểm tra kết quả |
| Công cụ | Không có | Có tools: đọc, ghi file, tìm kiếm, gọi API… |

Theo định nghĩa, **agent là một hệ thống dùng LLM làm bộ não** để ra quyết định: bước này cần dùng tool gì, cần sửa cái gì, đã xong việc chưa.

### Ba thành phần của một agent

```mermaid
flowchart TB
    U["User prompt"] --> AG["Agent"]
    SP["System prompt"] --> AG
    AG --- M["LLM<br/>bộ não ra quyết định"]
    AG --- ME["Memory<br/>ví dụ: các lượt chat gần nhất"]
    AG --- T["Tools"]
    T --- T1["Ghi chú vào Notion"]
    T --- T2["Tìm kiếm web"]
    T --- T3["Gửi thông báo Discord"]
```

- **LLM:** bắt buộc phải có để agent hoạt động.
- **Memory:** phần lịch sử được đưa lại vào context ở mỗi lượt. Cách cấu hình đơn giản nhất là kiểu cửa sổ, ví dụ giữ năm lượt chat gần nhất.
- **Tools:** thứ làm nên khác biệt giữa agent và chatbot. Trong sơ đồ có ba tool.

Thử hình dung một prompt dùng được cả ba tool: "Tôi muốn học về LLM. Hãy liệt kê những trang có khoá học miễn phí cho người mới bắt đầu, chưa biết Python và toán. Tổng hợp xong thì lưu vào Notion của tôi, làm xong hết thì gửi thông báo về Discord."

Nếu đã được nối với các dịch vụ trong ví dụ và được cấp đủ quyền, agent có thể thực hiện các bước sau. Thông tin về các khoá học thì model không có sẵn, nên nó dùng tool tìm kiếm web, nhận kết quả về, tổng hợp, lưu vào Notion, bắn thông báo vào Discord, rồi báo cáo lại những việc đã hoàn thành. Agent biết mình có tool nào là nhờ phần mô tả tool luôn được gửi kèm với prompt của người dùng. Các bạn sẽ thử cơ chế này bằng cách giao cho OpenClaw đọc hoạt động của repo và gửi bản tổng hợp qua Telegram ở [Bài 6](06-tro-ly-ai-tu-chu-openclaw-hermes.md).

### Tool calling hoạt động thế nào

Giả sử các bạn có một API thời tiết. API này cần hai thông tin đầu vào là địa điểm và thời gian, và trả về JSON có nhiệt độ, ví dụ 28 độ C.

Để model dùng được API này, nó phải được mô tả cho model. Viết đơn giản thì như sau:

```text
Sử dụng tool get_weather để lấy thông tin thời tiết.
Cách dùng: truyền vào location và time.
Kết quả trả về: JSON gồm nhiệt độ và đơn vị, ví dụ {"temperature": 28, "unit": "C"}.
```

Khi người dùng hỏi "Nhiệt độ của Thành phố Hồ Chí Minh vào lúc 19 giờ là bao nhiêu?", luồng chạy như sau:

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant A as Phần mềm agent
    participant L as LLM
    participant W as Weather API
    U->>A: Nhiệt độ TP.HCM lúc 19 giờ là bao nhiêu?
    A->>L: Mô tả tool + câu hỏi
    L-->>A: Yêu cầu gọi get_weather(location, time)
    A->>W: location = TP.HCM, time = 19:00
    W-->>A: JSON nhiệt độ 28 độ C
    A->>L: Kết quả từ tool
    L-->>A: Câu trả lời bằng lời
    A-->>U: Nhiệt độ lúc 19 giờ là 28 độ C
```

1. Câu hỏi của người dùng được gửi cho LLM cùng với mô tả tool.
2. LLM nhận ra nó cần gọi tool thời tiết với địa điểm và thời gian tương ứng.
3. API trả về nhiệt độ 28.
4. LLM lấy con số 28 và viết thành một câu trả lời cho người dùng.

![Model chỉ viết phiếu yêu cầu thời tiết, đôi tay của phần mềm agent cầm phiếu bấm máy đo thời tiết rồi mang kết quả nhiệt độ quay lại cho model](hinh/01-tool-calling.webp)

Cơ chế này có tên là **tool calling** (còn gọi là function calling). Có hai chi tiết mà người mới rất hay hiểu nhầm:

- **Model không tự gọi API.** LLM chỉ sinh ra văn bản, ở đây là một yêu cầu có cấu trúc, đại ý "hãy gọi tool `get_weather` với `location` là TP.HCM và `time` là 19:00". Phần mềm agent bao quanh model mới là thứ thực sự gọi API, rồi đưa kết quả ngược vào cho model. Vì vậy quyền hạn của một agent do phần mềm bao quanh quyết định, không phải do model.
- **Tool được khai báo bằng JSON Schema.** Ở trên, mô tả tool được viết thành mấy dòng chữ để các bạn dễ hình dung. Khi lập trình thật, các API nhận một danh sách `tools`, mỗi tool có tên, mô tả và schema của tham số. Dạng khai báo theo API của OpenAI:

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

API của Anthropic dùng cùng ý tưởng với tên trường khác (`input_schema` thay cho `parameters`). Dù khai báo theo kiểu nào, có hai điều không đổi. Phần `description` là thứ model đọc để quyết định khi nào dùng tool, nên viết description cũng là viết prompt. Và toàn bộ phần khai báo tool là văn bản được gửi cho model ở mỗi lượt, tức là nó chiếm token trong context window.

### Đừng nhồi mọi thứ vào một agent

Người ta thường thiết kế mỗi agent cho một mảng việc nhất định. Không nên làm một agent gắn mấy chục tool rồi bắt nó làm mọi thứ, vì:

- Mỗi tool cần một đoạn mô tả, và system prompt phải giải thích khi nào dùng tool nào.
- Phần mô tả đó được gửi lại ở **mỗi lượt**, kể cả với những việc đơn giản mà model tự trả lời được.
- Tool càng nhiều, model càng dễ chọn nhầm, và context càng mau đầy.
- API tính tiền theo token, nên tốn token là tốn tiền.

Chiều ngược lại cũng cần cân nhắc: nhiều agent không tự động tốt hơn một agent. Mỗi agent thêm vào là thêm system prompt, thêm lượt gọi model và thêm chỗ có thể sai khi các agent chuyển việc cho nhau. Với việc vừa phải, một agent có vài tool chọn lọc thường là đủ; chỉ tách ra khi một agent thật sự quá tải.

Các coding agent hiện nay có sẵn kỹ thuật để giảm hai chi phí trên: prompt caching làm phần prompt lặp lại rẻ đi (xem [Bài 2](02-coding-agent-va-cach-giao-viec.md)), và cơ chế chỉ nạp mô tả tool khi cần tới (xem [Bài 4](04-mcp-noi-agent-voi-cong-cu.md)). Cả hai đều không thay đổi nguyên tắc: thứ gì nằm trong context thì chiếm chỗ, nên chỉ đưa vào thứ cần cho việc đang làm.

---

## Thực hành với LM Studio

Phần này dùng LM Studio để các bạn tận mắt thấy context window, và thấy prompt thay đổi hành vi của model như thế nào. Chạy model trên máy cũng là cách thực hành không tốn tiền.

### Chọn model

Bài này dùng hai model trong [catalog của LM Studio](https://lmstudio.ai/models):

| Model | Tên trong catalog | Dung lượng tải | Context tối đa | Thinking | Vai trò trong bài |
|---|---|---|---|---|---|
| Gemma 3 1B | `google/gemma-3-1b` | khoảng 0,75 GB | 32K | Không | Model nhỏ, để thấy prompt sửa hành vi |
| Qwen3.5 4B | `qwen/qwen3.5-4b` | khoảng 3,75 GB | 262.144 | Có | Model có thinking, để thấy context đầy nhanh |

Máy yếu thì các bạn thay Qwen3.5 4B bằng `qwen/qwen3.5-2b` (khoảng 2 GB). Máy khoẻ có thể thử `google/gemma-4-e2b` (khoảng 4,2 GB, context 128K, có thinking). Mục đích của phần này là quan sát context window và tác dụng của prompt, không phải chọn model tốt nhất, nên model nào trong nhóm nhỏ cũng dùng được.

Vài nguyên tắc khi chọn model chạy trên máy:

- **Số tham số:** chữ "B" trong tên model là tỷ tham số. Model 1B yếu hơn model 4B cùng dòng.
- **Quantization:** để chạy được trên máy cá nhân, giá trị của mỗi tham số được nén xuống ít bit hơn. Cùng một model, bản 4 bit nhẹ hơn và kém chính xác hơn bản 8 bit. Trong tên file, mức lượng tử hoá hiện dưới dạng ký hiệu như `Q4_K_M` (4 bit) hoặc `Q8_0` (8 bit). Bản 4 bit là lựa chọn hợp lý để bắt đầu.
- **Định dạng theo máy:** catalog có hai định dạng. **MLX** là định dạng cho framework machine learning của Apple, dùng trên máy Apple Silicon. **GGUF** dùng được trên mọi hệ điều hành. LM Studio tự chọn bản khớp với máy các bạn.
- **Capability:** catalog gắn nhãn cho từng model: reasoning (có thinking), tool use (gọi được tool), vision (đọc được ảnh). Đọc nhãn trước khi tải.

### Cài LM Studio và tải model

Các bước theo [tài liệu Get started của LM Studio](https://lmstudio.ai/docs/app/basics):

1. Tải bản cài đặt từ [lmstudio.ai/download](https://lmstudio.ai/download) và cài như một ứng dụng bình thường.
2. Mở tab **Discover**, gõ tên model vào ô tìm kiếm (`gemma-3-1b`, rồi `qwen3.5-4b`), chọn model và bấm tải về.
3. Chuyển sang tab **Chat**, mở khung chọn model (model loader) và chọn model vừa tải. Load model nghĩa là cấp bộ nhớ để chứa trọng số của model trong RAM, nên bước này mất một lúc.

Nếu quen dùng terminal, các bạn làm đúng các việc trên bằng `lms`, công cụ dòng lệnh đi kèm LM Studio (chạy ứng dụng ít nhất một lần rồi mới dùng được):

```bash
lms get google/gemma-3-1b        # tìm và tải model
lms get qwen/qwen3.5-4b
lms ls                           # liệt kê model đã tải về
lms load google/gemma-3-1b --context-length=4096
lms ps                           # xem model đang được load
lms chat                         # chat ngay trong terminal
lms unload --all                 # giải phóng RAM khi xong
```

Chi tiết từng lệnh xem tại [tài liệu `lms`](https://lmstudio.ai/docs/cli).

### Load model và đặt context length

1. Trong tab **Chat**, chọn Gemma 3 1B ở khung chọn model. Trước khi load, mở phần thiết lập load (load configuration).
2. Thanh **Context Length** cho biết model hỗ trợ tối đa bao nhiêu token (với Gemma 3 1B là 32K).
3. Các bạn có thể kéo lên tối đa, nhưng số này càng cao thì càng tốn bộ nhớ khi load. Bài này đặt **4096** để dễ quan sát hiện tượng tràn context.
4. Giữ nguyên các thông số còn lại và load model. Mở trình theo dõi tài nguyên của hệ điều hành để thấy RAM tăng lên khi model được nạp.
5. Muốn LM Studio nhớ thiết lập này cho các lần sau: vào tab **My Models**, bấm biểu tượng bánh răng của model và lưu làm mặc định. Thiết lập mặc định cũng được áp dụng khi load bằng `lms load`.

### Thử nghiệm 1: sửa hành vi của model nhỏ bằng prompt

Tạo một chat mới với Gemma 3 1B và hỏi:

```text
How many n in running?
```

Đáp án đúng là ba. Model cỡ 1B rất hay trả lời sai câu này: đếm thừa, đếm thiếu, hoặc đếm lẫn cả chữ khác. Lý do nằm ở phần tokenization: model nhìn thấy các token chứ không nhìn thấy từng ký tự, nên đếm ký tự là việc khó với nó. Nếu model của các bạn trả lời đúng ngay, hãy thử vài từ khác (`How many r in strawberry?`) cho tới khi gặp một câu sai.

Bây giờ tạo **một chat mới** rồi thử lại với prompt có hướng dẫn. Lý do phải tạo chat mới: câu hỏi và câu trả lời sai lúc nãy vẫn nằm trong context window và sẽ ảnh hưởng đến kết quả tiếp theo. Muốn bỏ hẳn thì cứ mạnh tay mở chat mới.

```text
How many "n" in "running"?
You should break the word into characters, then count how many "n".
```

Lần này model tách từng ký tự ra rồi mới đếm, và khả năng ra đúng kết quả cao hơn hẳn.

Bài học: model nhỏ không tự biết cách làm, nhưng các bạn có thể **điều chỉnh hành vi của nó bằng prompt**, ở đây là bắt nó làm theo từng bước. Với các bài toán phức tạp trên model lớn cũng vậy: buông thả quá thì kết quả cũng không ổn.

Đổi sang Qwen3.5 4B và hỏi lại câu gốc không kèm hướng dẫn. Model có thinking sẽ tự tách từng ký tự trong phần thinking rồi mới trả lời. Thinking về bản chất là model tự viết ra các bước trung gian trước khi đưa đáp án, tức là tự làm việc mà prompt hướng dẫn ở trên bắt model nhỏ phải làm.

### Thử nghiệm 2: sinh code và quan sát context đầy lên

Vẫn với Qwen3.5 4B, load lại với context length 4096, mở chat mới và gõ:

```text
Make a todo list app in React and Tailwind, with a search feature.
Only generate a single page.
```

Mỗi phần thêm vào đều có mục đích:

- "with a search feature": thêm một yêu cầu chức năng cụ thể.
- "React and Tailwind": nói rõ tech stack, nếu không model tự chọn cách làm giao diện.
- "Only generate a single page": nếu không dặn, model nhỏ hay sinh thêm file cấu hình và hướng dẫn cài đặt. Ràng buộc này giúp ra đúng thứ cần và đỡ thời gian chờ.

Quan sát bộ đếm context của cuộc chat trong LM Studio (hiển thị số token đã dùng trên tổng số):

1. Ngay sau khi gửi, prompt chỉ chiếm vài chục token.
2. Model bắt đầu phần thinking, thường khá dài, rồi sinh code, rồi tự tổng kết. Bộ đếm tăng liên tục trong suốt quá trình đó.
3. Với cửa sổ 4096 token, một câu trả lời có cả thinking lẫn code rất dễ lấp đầy hoặc vượt quá 100%.

Điều rút ra: phần thinking cũng được tính vào context window. Thinking là văn bản do model sinh ra, nên nó chiếm chỗ y như câu trả lời. Một prompt vài chục token trên model có thinking có thể lấp đầy cửa sổ 4K chỉ trong một lượt.

Khi vượt ngưỡng, LM Studio xử lý theo thiết lập **Context Overflow** của cuộc chat. Có ba chính sách:

| Chính sách | Hành vi |
|---|---|
| Rolling Window | Bỏ dần các lượt cũ nhất, giữ phần mới nhất |
| Truncate Middle | Giữ system prompt và lượt đầu tiên của người dùng, cắt phần ở giữa |
| Stop at Limit | Dừng sinh khi chạm trần |

Nếu thấy model dừng giữa chừng thay vì chạy tiếp, các bạn kiểm tra thiết lập này. Dù là chính sách nào, phần bị bỏ đi thì model không còn thấy. Giả sử các bạn mở đầu cuộc chat bằng "Tôi tên là…", rồi chat dài mãi cho tới khi lượt đó bị đẩy khỏi cửa sổ, lúc đó hỏi lại "Tôi tên gì?" thì model không trả lời được. Bài tập 3 cho các bạn tự kiểm chứng.

### Thử nghiệm 3: tóm tắt và chỉ định output format

1. Mở chat mới, dán một đoạn chat nhóm (tự bịa vài chục dòng, có tên người và giờ) kèm yêu cầu "Tóm tắt đoạn chat sau".
2. Model trả về một đoạn văn tóm tắt ai nói gì.
3. Nếu không ưng định dạng, các bạn yêu cầu tiếp output format, ví dụ mỗi dòng theo mẫu `tên người: ý chính`, có thể thêm cả thời gian. Model trả lại đúng định dạng đó.

Bài học quan trọng: nếu ngay từ đầu các bạn đã muốn output theo định dạng này thì **ghi luôn vào prompt đầu tiên**. Prompt tiếp lần hai thì model phải đọc lại toàn bộ context trước đó và sinh lại kết quả, tức là tốn gần gấp đôi cả thời gian lẫn token. Muốn gì thì nói ngay từ đầu.

Một mẹo nữa: việc tóm tắt không cần thinking. Model có thinking làm cẩn thận hơn nhưng chờ lâu hơn nhiều khi chạy trên máy. Với việc đơn giản, các bạn dùng model không có thinking (Gemma 3 1B), hoặc tắt thinking của model đang dùng bằng công tắc trong giao diện chat của LM Studio nếu model đó cho phép.

> **Lưu ý:** Dặn model "đừng suy nghĩ" bằng lời trong prompt thì không đáng tin, vì bật tắt thinking là thiết lập của model chứ không phải yêu cầu về nội dung. Mỗi dòng model có cách riêng: model card của Qwen3.5 ghi rõ dòng này không hỗ trợ kiểu gõ lệnh tắt thinking ngay trong prompt, mà phải tắt bằng tham số `enable_thinking` của chat template. Khi cần tắt, hãy tìm công tắc trong giao diện hoặc đọc model card.

### Thử nghiệm 4: vặn temperature

Đây là chỗ các bạn tự tay kiểm chứng phần tham số sinh văn bản. Với Gemma 3 1B, mở phần thiết lập của cuộc chat, tìm nhóm tham số sampling (Temperature, Top K Sampling, Top P Sampling):

1. Đặt temperature bằng 0. Hỏi "Viết hai câu giới thiệu thành phố Paris." trong ba chat mới. So sánh ba câu trả lời.
2. Đặt temperature bằng 1.5 và lặp lại.

Ở mức 0, ba câu trả lời gần như trùng nhau. Ở mức 1.5, chúng khác nhau rõ, và với model nhỏ có thể xuất hiện chi tiết bịa. Sau khi thử xong, các bạn trả temperature về giá trị mặc định của model.

---

## Gán vai trò và nhờ AI viết prompt

### Gán vai trò cho model

Câu mở đầu kiểu "As a data analyst…" hoặc "You are a…" là cách **gán vai trò (role)** cho LLM. Gán vai trò là cách xác định ngữ cảnh nhanh nhất: task liên quan đến phân tích dữ liệu thì gán cho model vai nhà phân tích dữ liệu, đỡ phải viết thêm nhiều dòng mô tả.

Vì sao một câu gán vai lại có tác dụng? Nhớ lại cơ chế ở đầu bài: mọi chữ trong prompt đều làm thay đổi xác suất của những chữ đi sau. Câu "bạn là nhà phân tích dữ liệu" kéo model về phía từ vựng, giọng văn và cách lập luận thường gặp trong các văn bản phân tích dữ liệu. Tài liệu prompting của Anthropic cũng mô tả như vậy: đặt vai trò trong system prompt giúp tập trung hành vi và giọng điệu của model cho đúng trường hợp sử dụng, và chỉ một câu cũng tạo ra khác biệt.

Một hiểu lầm phổ biến liên quan tới các model có kiến trúc **mixture of experts** (MoE). Trong catalog LM Studio các bạn sẽ gặp những model như vậy, ví dụ Gemma 4 26B A4B (tổng 25,2 tỷ tham số, mỗi lần chỉ kích hoạt khoảng 3,8 tỷ). Nhiều người cho rằng câu gán vai giúp model "chuyển hướng" tới expert chuyên về lĩnh vực đó. Thực tế không phải vậy. Trong một model MoE, bộ định tuyến (router) là một mạng nhỏ được huấn luyện cùng model, và nó chọn expert cho **từng token ở từng lớp**, không phải chọn một "chuyên gia" cho cả câu hỏi. Các expert cũng không chia theo ngành nghề mà con người đặt tên được. Câu gán vai vì thế không "bật" được một chuyên gia phân tích dữ liệu nào bên trong model; nó có tác dụng với mọi LLM, dù có MoE hay không, theo đúng cơ chế xác suất vừa nêu.

Với model mạnh, mô tả rõ ngữ cảnh và yêu cầu quan trọng hơn câu gán vai. Mình vẫn dùng gán vai, nhưng coi nó là cách tiết kiệm chữ chứ không thay thế được việc nói rõ mình cần gì.

### Nhờ AI tối ưu prompt

Nếu các bạn thấy prompt của mình chưa ổn, hãy nhờ chính AI viết lại. Prompt mẫu:

```text
You are a prompt engineer.
Help me optimize this prompt: "Make a simple application in React."
```

Câu "Make a simple application in React" rất chung chung, và các bạn không nên dùng những câu như vậy. Model trả về một prompt chi tiết hơn nhiều (ứng dụng làm gì, gồm những file nào, có dùng thư viện ngoài không, hành vi của từng thành phần…), kèm giải thích vì sao bản mới tốt hơn. Các bạn dựa vào đó để học cách viết prompt.

Hai điều cần nhớ khi dùng mẹo này:

- Model sẽ **tự điền những chỗ các bạn bỏ trống** bằng phỏng đoán của nó. Đọc lại bản được viết lại và sửa những chỗ nó đoán sai ý mình trước khi dùng.
- Model nhỏ đôi khi làm quá tay, thêm cả những yêu cầu không ai cần. Bản tối ưu tốt nhất thường đến từ model mạnh mà các bạn đang có tài khoản.

### Demo: bot tối ưu prompt sinh ảnh

Prompt sinh ảnh muốn hiệu quả cần rất nhiều thông tin: phong cách của nhân vật, bối cảnh, kiểu ảnh, hướng ánh sáng, môi trường xung quanh, ảnh tập trung vào đâu. Tự viết hết thì mệt, nên các bạn làm một con bot hỗ trợ.

**Bước 1.** Viết phần hướng dẫn cho bot, ngay trong LM Studio:

```text
You are a senior prompt engineer.
You make more detailed prompts for image generation.
The output prompt must include: lighting, style, environment and more detail.
If the user prompt is Vietnamese, translate it to English and process.

My prompt: cô gái đứng bên bờ sông
```

Viết sai chính tả một chút cũng không sao, model tự hiểu. Các bạn cũng có thể viết toàn bộ bằng tiếng Việt.

**Bước 2.** Gửi đi. Model trả về một prompt tiếng Anh chi tiết: trang phục của cô gái, cỏ cây xung quanh, màu nước sông, ánh sáng giờ vàng…

**Bước 3.** Dán prompt đó vào một công cụ sinh ảnh mà các bạn có (ChatGPT và Gemini đều sinh được ảnh ngay trong khung chat). Model chat chạy trong LM Studio chỉ viết được prompt chứ không sinh được ảnh. So với việc gõ thẳng "cô gái đứng bên bờ sông", bức ảnh từ prompt chi tiết có hướng sáng, có trang phục, có bối cảnh rõ ràng hơn.

**Bước 4.** Nếu không hiểu hết prompt tiếng Anh, các bạn gõ tiếp trong cùng cuộc chat:

```text
Translate to Vietnamese.
```

Không cần dán lại prompt, vì nó đã nằm trong context window.

Hai điều rút ra từ demo này:

- Bốn dòng hướng dẫn ở bước 1 chính là thứ nên nằm trong **system prompt**, để không phải viết đi viết lại. Trong LM Studio, các bạn dán nó vào ô System Prompt của cuộc chat rồi từ đó chỉ cần gõ mô tả ảnh. Các tính năng "tạo trợ lý riêng" trong ứng dụng chat (GPTs của ChatGPT, Projects của Claude, Gems của Gemini) về bản chất cũng là một system prompt được lưu lại, cộng thêm file tham khảo và kết nối tới công cụ. Không có bước huấn luyện lại model nào ở đây cả.
- Nút "tối ưu prompt" trong các công cụ sinh ảnh cũng làm đúng việc này: có một model phía sau viết lại prompt cho các bạn.

---

## Dùng công cụ nghiên cứu

Khi cần tìm hiểu một công nghệ mới hoặc chọn giữa vài giải pháp, model tự trả lời từ trí nhớ là không đủ: kiến thức của nó dừng ở mốc huấn luyện, và nó có thể bịa. Công cụ nghiên cứu giải quyết bằng cách cho model tool tìm kiếm web, rồi bắt nó trả lời kèm nguồn. Đây chính là một agent theo đúng nghĩa ở phần trước.

Mình dùng **Perplexity** cho việc này; ChatGPT, Claude và Gemini cũng có chế độ tìm kiếm web và nghiên cứu sâu với cách dùng tương tự. Bức tranh chung về các công cụ nằm ở [Bài 0](00-gioi-thieu-khoa-hoc.md). Tài khoản miễn phí của Perplexity có số lượt Pro Search và Research giới hạn; con số hiện hành xem ở [bảng so sánh gói của Perplexity](https://www.perplexity.ai/help-center/en/articles/11187416-which-perplexity-subscription-plan-is-right-for-you).

### Tìm kiếm có nguồn

1. Đăng nhập [perplexity.ai](https://www.perplexity.ai) và gõ một prompt đơn giản. Công cụ này đã có system prompt mạnh cho việc tìm kiếm, nên prompt ngắn cũng được. Ví dụ:

```text
Collect information about the leading terminal coding agents and make a comparison table.
```

2. Đọc kết quả. Perplexity hiển thị các nguồn đã tìm, các bước đã chạy và phần trả lời. Mỗi ý đều có số tham chiếu, bấm vào là xem được thông tin lấy từ trang nào.
3. Hỏi tiếp để đào sâu, ví dụ yêu cầu tìm thêm các thảo luận của cộng đồng trên Reddit về cùng chủ đề.
4. Với câu hỏi cần đọc nhiều nguồn và tổng hợp dài, chuyển sang chế độ Research. Câu hỏi tra cứu nhanh thì tìm kiếm thường là đủ và nhanh hơn nhiều.

Cách đọc kết quả cho tỉnh táo:

- **Bấm vào nguồn của những ý quan trọng.** Model có thể tóm tắt sai một trang, hoặc dẫn một trang không nói điều nó khẳng định.
- **Phân biệt loại nguồn.** Trang chính thức thì hãng nào cũng tự nhận mình tốt nhất; thảo luận cộng đồng có trải nghiệm thật nhưng cũng có chủ quan và drama. Ý kiến số đông là ý kiến số đông, không phải kết quả đo đạc.
- **Giá, hạn mức, tên model là thứ đổi nhanh nhất.** Với những thứ này, luôn mở trang chính thức để đối chiếu.

### Prompt tiếng Việt, nguồn tiếng Anh

Các bạn có thể prompt bằng tiếng Việt. Khi đó nên dặn thêm: chỉ tìm trên nguồn tiếng Anh, rồi trả lời bằng tiếng Việt. Tài liệu kỹ thuật bằng tiếng Anh nhiều và mới hơn hẳn, nên kết quả tốt hơn so với để công cụ tìm trên nguồn tiếng Việt.

```text
So sánh Elasticsearch, OpenSearch và Meilisearch cho bài toán full-text search
của một website thương mại điện tử khoảng 500.000 sản phẩm.
Chỉ tìm trên nguồn tiếng Anh, ưu tiên tài liệu chính thức và bài viết kỹ thuật
của người đã triển khai thực tế. Trả lời bằng tiếng Việt, giữ nguyên thuật ngữ gốc.
Trình bày thành bảng: tiêu chí, từng công cụ, nguồn.
```

Prompt này áp dụng đủ những gì đã học: có context (bài toán, quy mô), có ràng buộc về nguồn, có định dạng output. Nghiên cứu giải pháp kiểu này là bước đầu tiên của quy trình làm dự án mới ở [Bài 3](03-context-engineering-cho-du-an.md), và là điểm xuất phát của cách làm spec-driven ở [Bài 9](09-spec-driven-development-voi-spec-kit.md).

### Projects: gắn hướng dẫn cố định cho một chủ đề

Tính năng **Projects** của Perplexity cho phép tạo một không gian có phần instructions riêng, áp dụng cho mọi câu hỏi bên trong, và nhận file đính kèm làm tài liệu tham khảo. Dùng ô instructions để lưu yêu cầu chung cho project, chẳng hạn ưu tiên tài liệu gốc. Ứng dụng kết hợp phần người dùng viết với chỉ dẫn hệ thống và ngữ cảnh của từng câu hỏi.

Ví dụ một project để học về AI, với hướng dẫn rất cơ bản:

```text
Bạn là một chuyên gia nghiên cứu AI và LLM.
Tìm kiếm trên nguồn tiếng Anh, giải thích bằng tiếng Việt.
Khi dịch, giữ lại thuật ngữ gốc trong ngoặc, ví dụ: tuyến tính (linear).
Mỗi khẳng định quan trọng phải kèm nguồn.
```

Từ đó mọi câu hỏi trong project đều được kẹp thêm phần hướng dẫn này, các bạn không phải dặn lại. Giới hạn về độ dài instructions và số file xem ở [bài trợ giúp về Projects](https://www.perplexity.ai/help-center/en/articles/10352961-what-are-projects).

### Automations: hẹn giờ chạy prompt

Mục **Automations** ở thanh bên trái cho phép hẹn giờ chạy một prompt tự động: các bạn mô tả công việc và nhịp chạy (hằng ngày, hằng tuần…), kết quả được gửi qua thông báo hoặc email. Thứ được hẹn giờ vẫn là một prompt, nên viết nó như mọi prompt khác, thường chia thành các bước: bước một tìm gì, bước hai lọc thế nào, bước ba trình bày ra sao. Mình dùng tính năng này để gom tin công nghệ về AI mỗi sáng.

> **Lưu ý:** Automations trừ vào hạn mức của gói đăng ký mỗi lần chạy. Đặt nhịp chạy dày cho một prompt nặng có thể ăn hết hạn mức mà các bạn không để ý. Xem [bài trợ giúp về Automations](https://www.perplexity.ai/help-center/en/articles/11521526-perplexity-tasks) trước khi đặt lịch.

### Công cụ nào cho việc nào

Mình không dùng công cụ nghiên cứu để code. Cùng một model, đặt trong một hệ thống thiết kế cho tìm kiếm thì nó giỏi tìm kiếm, đặt trong một coding agent thì nó giỏi sửa code: system prompt và bộ tool khác nhau tạo ra hành vi khác nhau. Việc code cần công cụ có quyền đọc và sửa file trong project, và đó là chủ đề của bài tiếp theo.

Cũng đừng chạy theo từng model mới ra. Thứ quyết định hiệu quả là cách các bạn prompt và việc các bạn tự thử trên chính công việc của mình: cùng một model, người prompt rõ ràng nhận kết quả tốt hơn hẳn; và với tác vụ đặc thù của các bạn, model này có thể hợp hơn model kia bất kể bảng xếp hạng nói gì.

---

## Lỗi thường gặp và mẹo

- **Prompt chung chung.** "Viết gì đó về biến đổi khí hậu" hay "Make a simple application in React" vẫn chạy, nhưng model bị thả trôi. Hãy thêm context, mục tiêu, yêu cầu cụ thể và định dạng output.
- **Không nói định dạng output ngay từ đầu.** Sửa bằng một prompt thứ hai thì model phải đọc lại context cũ và sinh lại kết quả. Muốn output thế nào thì ghi vào prompt đầu tiên.
- **Báo lỗi mà không dán lỗi.** "App bị crash, fix đi" buộc agent tự chạy lại app để tìm lỗi, tốn bước và tốn token. Hãy dán nguyên thông báo lỗi có tên file và số dòng.
- **Tiếp tục trong một cuộc chat đã "dính" kết quả sai.** Câu trả lời sai trước đó vẫn nằm trong context và ảnh hưởng tới câu sau. Hãy mở chat mới.
- **Chat quá dài rồi hỏi lại chuyện cũ.** Khi vượt context window, phần đầu cuộc trò chuyện bị bỏ hoặc bị tóm tắt, và model không còn nhớ chi tiết.
- **Chép `temperature=0` vào code gọi model đời mới.** Request bị lỗi 400 hoặc giá trị bị bỏ qua. Đọc tài liệu của đúng model; điều khiển bằng prompt và mức effort.
- **Tin rằng temperature thấp là hết sai.** Temperature thấp chỉ làm câu trả lời ổn định hơn. Muốn đúng thì phải cho model nguồn thông tin và ràng buộc rõ ràng.
- **Gắn quá nhiều tool vào một agent.** Phần mô tả tool được gửi lại ở mỗi lượt, chiếm context và làm model dễ chọn nhầm.
- **Tin câu trả lời nghiên cứu mà không bấm vào nguồn.** Có số tham chiếu không có nghĩa là nguồn nói đúng điều đó.
- **Dùng model thinking cho việc đơn giản trên máy cá nhân.** Tóm tắt hay dịch không cần thinking; chờ lâu và context mau đầy.
- **Kéo context length tối đa trên máy yếu.** Context càng lớn thì càng tốn RAM khi load model. Chọn mức vừa với máy.
- **Mẹo: nhờ AI viết prompt.** Gán vai "prompt engineer" và đưa prompt thô vào, rồi đọc lại và sửa những chỗ nó đoán sai ý mình.
- **Mẹo: thứ gì dặn đi dặn lại thì đưa vào system prompt** (ô System Prompt của LM Studio, instructions của Projects).
- **Mẹo: prompt tiếng Việt nhưng tìm nguồn tiếng Anh.** Dặn công cụ chỉ tìm trên nguồn tiếng Anh rồi trả lời bằng tiếng Việt.

---

## Câu hỏi thường gặp

**System prompt có được gửi lại ở mỗi lượt không?**
Có. LLM không có trí nhớ giữa các lần gọi; mỗi lượt, ứng dụng gửi lại system prompt, mô tả tool và phần lịch sử còn giữ. Vì thế agent càng nhiều tool thì mỗi lượt càng tốn token, kể cả với những việc đơn giản không cần tool.

**Mỗi cuộc chat mới có context window riêng không?**
Có, mỗi cuộc chat bắt đầu với một context trống (chỉ có system prompt). Ngoại lệ là các ứng dụng có tính năng memory: ứng dụng tự lưu lại một số thông tin về các bạn và chèn chúng vào context của những cuộc chat sau. Về cơ chế, đó vẫn là văn bản được đưa vào context, không phải model tự nhớ.

**Phần thinking của model có tính vào context window và có tính tiền không?**
Có cả hai. Thinking là văn bản do model sinh ra nên chiếm chỗ như mọi output khác, và các API tính tiền token thinking như token output. Đó là lý do các hãng cho các bạn tham số chọn mức độ suy luận.

**Vì sao cùng một câu hỏi mà mỗi lần model trả lời một khác?**
Vì bước chọn token có yếu tố ngẫu nhiên. Với model chạy trên máy, hạ temperature sẽ làm câu trả lời ổn định hơn. Với model thương mại đời mới thì các bạn không chỉnh được tham số này; cách làm ổn định là viết prompt chặt hơn: nói rõ định dạng, đưa ví dụ mẫu, giới hạn phạm vi.

**Chạy model trên máy rất chậm thì làm sao?**
Cấu hình máy đang không chịu nổi model đó. Hãy đổi sang model nhỏ hơn hoặc model không có thinking, giảm context length, và đóng bớt ứng dụng đang chiếm RAM. Với máy Apple Silicon, kiểm tra xem các bạn có đang dùng bản MLX của model không.

**CPU mạnh có đủ để chạy model không? Card tích hợp thì sao?**
Trên Windows và Linux, model chạy tốt nhất khi có card màn hình rời với đủ VRAM để chứa model; trang yêu cầu hệ thống của LM Studio khuyến nghị từ 4 GB VRAM. Chỉ có CPU thì vẫn chạy được model nhỏ nhưng chậm. Máy Apple Silicon dùng chung bộ nhớ cho CPU và GPU nên chạy model nhỏ khá thoải mái.

**Model chạy trên máy có thay được model trả tiền để code không?**
Với các bài thử trong bài này thì được. Với việc code thật trong một project nhiều file, model cỡ vài tỷ tham số còn cách khá xa các model thương mại hàng đầu, nhất là ở việc dài và nhiều bước. Giá trị của model trên máy trong khoá này là để học cơ chế mà không tốn tiền, và [Bài 2](02-coding-agent-va-cach-giao-viec.md) sẽ dùng nó làm backend cho một app chat.

**Chỉ muốn tra nhanh một thông tin thì dùng tìm kiếm thường hay Research?**
Tìm kiếm thường là đủ và nhanh hơn. Research chạy nhiều bước, đọc nhiều nguồn, phù hợp khi cần nghiên cứu kỹ một vấn đề và chấp nhận chờ.

---

## Bài tập thực hành

**Bài 1. Đếm token.** Mở [platform.openai.com/tokenizer](https://platform.openai.com/tokenizer). Dán một câu tiếng Anh khoảng 20 từ, ghi lại số ký tự và số token. Dán tiếp bản dịch tiếng Việt của chính câu đó và ghi lại hai con số tương ứng.
*Tiêu chí đạt:* các bạn có bảng bốn con số, trả lời được quy tắc "một token khoảng bốn ký tự" có đúng với câu tiếng Việt của mình không, và chỉ ra được từ nào bị tách thành nhiều token nhất.

**Bài 2. Sửa hành vi của model nhỏ bằng prompt.** Load Gemma 3 1B với context length 4096. Hỏi `How many "r" in "strawberry"?` trong ba chat mới khác nhau và ghi lại ba câu trả lời. Sau đó, vẫn mỗi lần một chat mới, thêm hướng dẫn bắt model tách từng ký tự rồi mới đếm, và hỏi lại ba lần.
*Tiêu chí đạt:* có bảng sáu kết quả, so sánh được tỷ lệ đúng trước và sau, và giải thích được bằng một hai câu vì sao mỗi lần thử phải mở chat mới.

**Bài 3. Làm tràn context window.** Với context length 4096 và chính sách Context Overflow là Rolling Window, mở chat mới và bắt đầu bằng câu "Tôi tên là …, tôi thích món …". Sau đó yêu cầu model viết liên tiếp vài đoạn văn dài về các chủ đề khác nhau, vừa làm vừa theo dõi bộ đếm context. Khi bộ đếm vượt 100%, hỏi "Tôi tên gì và thích món gì?". Lặp lại thí nghiệm với chính sách Truncate Middle.
*Tiêu chí đạt:* ghi lại được câu trả lời của model ở cả hai chính sách và giải thích được sự khác nhau dựa trên bảng chính sách trong bài.

**Bài 4. Viết lại một prompt tệ.** Lấy prompt `Viết email xin nghỉ phép.` và viết lại sao cho có đủ: context (ai gửi cho ai, quan hệ thế nào), mục tiêu, yêu cầu cụ thể (nghỉ ngày nào, lý do, ai làm thay), ràng buộc (độ dài, giọng văn) và định dạng output. Chạy cả hai phiên bản trên cùng một model, mỗi bản trong một chat mới. Sau đó nhờ model đóng vai prompt engineer tối ưu bản của các bạn.
*Tiêu chí đạt:* email từ bản viết lại dùng được ngay mà không phải sửa thông tin, và các bạn liệt kê được ít nhất hai điểm model bổ sung mà mình đã bỏ sót, cùng một điểm nó tự đoán sai.

**Bài 5. Nghiên cứu một giải pháp có nguồn.** Chọn một quyết định kỹ thuật các bạn đang phân vân (ví dụ chọn thư viện validate form cho React, hoặc chọn giữa hai cách lưu session). Viết một prompt nghiên cứu có context, ràng buộc về nguồn (tiếng Anh, ưu tiên tài liệu chính thức) và định dạng output là bảng so sánh có cột nguồn. Chạy trên Perplexity hoặc công cụ nghiên cứu các bạn có.
*Tiêu chí đạt:* bảng kết quả đúng định dạng ngay từ lượt đầu, và các bạn đã mở ít nhất ba nguồn để đối chiếu, ghi lại nguồn nào khớp với phần tóm tắt và nguồn nào không.

---

## Tóm tắt

- **LLM** sinh văn bản bằng cách dự đoán token tiếp theo dựa trên bảng xác suất, lặp lại cho tới khi gặp token kết thúc. Mọi chữ trong input đều làm thay đổi bảng xác suất đó.
- **Token** xấp xỉ một chữ ngắn; với tiếng Việt nên đo bằng tokenizer thay vì ước lượng. **Context window** là số token tối đa model nhìn thấy; nó chứa cả input, output, thinking, mô tả tool và system prompt. Thứ gì không nằm trong context thì model không biết.
- **Temperature, top-p, top-k** điều khiển độ ngẫu nhiên của bước chọn token. Chúng chỉnh được đầy đủ với model chạy trên máy; với các model thương mại đời mới của Anthropic, OpenAI và Google thì phải bỏ khỏi request hoặc bị bỏ qua, và thứ dùng thay là prompt cùng tham số mức độ suy luận.
- **Prompt tốt** có context, mục tiêu, yêu cầu cụ thể, ví dụ khi cần, ràng buộc và định dạng output. Muốn gì thì nói ngay từ prompt đầu tiên.
- Trong **lập trình**: nêu tech stack, chức năng, cách lưu dữ liệu, ràng buộc kỹ thuật; khi thêm tính năng thì chỉ rõ cấu trúc hiện tại; khi báo lỗi thì dán nguyên thông báo lỗi.
- **Chatbot** đưa thông tin để các bạn tự làm; **agent** dùng LLM làm bộ não và dùng tools để làm thay. Agent gồm **model, memory, tools**.
- **Tool calling**: tool được mô tả cho model bằng tên, description và JSON Schema; model chỉ sinh ra yêu cầu gọi tool, phần mềm agent mới là thứ thực hiện, rồi model viết kết quả thành câu trả lời.
- Mô tả tool và system prompt được gửi lại ở mỗi lượt, nên **đừng nhồi mọi thứ vào một agent**.
- **Model nhỏ vẫn điều chỉnh được bằng prompt**: bắt nó làm từng bước thì kết quả tốt hơn. Thinking là model tự làm việc đó, đổi lại tốn thời gian và context.
- **Gán vai trò** để xác định ngữ cảnh nhanh; **nhờ AI viết prompt** bằng cách gán vai prompt engineer. Phần hướng dẫn lặp lại nhiều lần nên đặt vào system prompt.
- **Công cụ nghiên cứu** là agent có tool tìm kiếm web: dùng nó để bắt kịp chủ đề mới, luôn bấm vào nguồn, và đối chiếu trang chính thức cho những thứ đổi nhanh như giá và tên model.

Bài tiếp theo chuyển từ khung chat sang coding agent: thứ có quyền đọc, sửa file và chạy lệnh trong project của các bạn.

---

[← Bài trước](00-gioi-thieu-khoa-hoc.md) · [Mục lục](README.md) · [Bài tiếp →](02-coding-agent-va-cach-giao-viec.md)
