# Week 1: LLM Foundations — Tổng hợp slide và bài học

[← Bài trước](00-gioi-thieu-khoa-hoc.md) · [Mục lục](README.md) · [Bài tiếp →](01-2-project-llm-playground.md)

- **Nguồn:** video `llm_foundation.mp4` (3 giờ 16 phút), transcript tiếng Anh trong `tai-lieu/01-1-ly-thuyet-nen-tang-llm/transcript.txt`.
- **Slide:** 87 ảnh chụp màn hình trong thư mục `slides/`, tên file có dạng `số thứ tự - mốc thời gian trong video`.
- **Lưu ý:** transcript được phiên âm tự động nên có vài chỗ sai chính tả (ví dụ "SFD" là SFT, "grid research" là greedy search). Bài này đã sửa theo nội dung slide.

## Mục lục

1. [Tổng quan về LLM](#1-tổng-quan-về-llm) (00:00)
2. [Pre-training: chuẩn bị dữ liệu](#2-pre-training-chuẩn-bị-dữ-liệu) (12:50)
3. [Tokenization](#3-tokenization) (34:30)
4. [Kiến trúc mô hình](#4-kiến-trúc-mô-hình) (64:40)
5. [Huấn luyện mô hình](#5-huấn-luyện-mô-hình) (96:00)
6. [Sinh văn bản](#6-sinh-văn-bản-text-generation) (109:30)
7. [Post-training: SFT](#7-post-training-supervised-fine-tuning-sft) (139:30)
8. [Post-training: RL và RLHF](#8-post-training-reinforcement-learning-và-rlhf) (156:30)
9. [Đánh giá LLM](#9-đánh-giá-llm) (176:00)
10. [Thiết kế hệ thống chatbot](#10-thiết-kế-hệ-thống-chatbot) (188:50)
11. [Tóm tắt nhanh](#11-tóm-tắt-nhanh)

---

## 1. Tổng quan về LLM

![Mục lục tuần 1](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/01-00m32s.jpg)

Tuần 1 đặt nền móng cho cả khoá: agent, reasoning model, công cụ viết code, công cụ năng suất đều xây trên LLM. Nội dung gồm tổng quan, pre-training, post-training, đánh giá, thiết kế hệ thống và Project 1 (tự dựng một LLM playground bằng Python).

![LLM là gì](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/02-02m00s.jpg)

**LLM là một mô hình AI có thể hiểu và sinh văn bản.** Khi được huấn luyện tốt, ta có thể hỏi, hỏi tiếp, và trò chuyện với nó. Các chatbot phổ biến: ChatGPT (OpenAI), Claude (Anthropic), Gemini (Google), Grok (xAI), Meta AI (Meta).

![ChatGPT trả lời "Where is Paris?"](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/03-04m24s.jpg)

![Claude trả lời cùng câu hỏi](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/04-05m36s.jpg)

Giảng viên gõ cùng một câu "Where is Paris?" vào nhiều chatbot. Tất cả đều trả lời đúng, nhưng khác nhau về giọng văn, cấu trúc và mức chi tiết. Với câu hỏi khó hơn, một số mô hình sẽ trả lời sai, đó là lý do có mô hình mạnh hơn mô hình khác, và thứ hạng thay đổi liên tục khi các công ty ra mô hình mới.

### LLM được xây dựng như thế nào

![Hai giai đoạn: pre-training và post-training](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/05-09m20s.jpg)

| | Pre-training | Post-training |
|---|---|---|
| Dữ liệu | Dữ liệu Internet | Dữ liệu post-training (nhỏ, chất lượng cao) |
| Tài nguyên | Hàng nghìn GPU | Hàng trăm GPU hoặc ít hơn |
| Thời gian | Hàng tháng | Vài ngày |
| Chi phí | Rất đắt | Rẻ hơn nhiều |
| Kết quả | **Base model**: có kiến thức ngầm về thế giới | **Final model**: dùng để triển khai chatbot |

![Chi phí huấn luyện theo báo cáo Stanford AI Index](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/06-11m36s.jpg)

Theo báo cáo AI Index của Stanford, huấn luyện GPT-3 (175 tỷ tham số) tốn dưới 10 triệu USD, còn GPT-4 và Gemini Ultra tốn cỡ hàng trăm triệu USD. Vì vậy chỉ các công ty lớn hoặc startup được rót vốn mạnh mới làm được pre-training.

![Final model trả lời người dùng](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/07-12m48s.jpg)

Sau hai giai đoạn, final model là thứ được triển khai để trả lời người dùng (ví dụ: "Tell me a short joke" → "Why was the math book sad? Too many problems.").

---

## 2. Pre-training: chuẩn bị dữ liệu

Chuẩn bị dữ liệu có ba bước: **crawl Internet → làm sạch dữ liệu → tokenization**.

### 2.1 Crawl Internet

![Web crawler đơn giản bằng Python](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/08-17m04s.jpg)

Web crawler là phần mềm bắt đầu từ một vài URL gốc, tải nội dung, tìm các link đi ra, rồi lặp lại với các link đó. Logic cốt lõi chỉ gồm:

- `to_visit`: danh sách URL đã phát hiện nhưng chưa xử lý.
- `visited`: tập URL đã xử lý, để không crawl lại.
- Vòng lặp `while`: lấy một URL, gửi request, lấy HTML, tìm mọi thẻ `<a>`, ghép thành URL đầy đủ, thêm vào `to_visit`.

Crawler thực tế phức tạp hơn nhiều, nhưng đều dựa trên logic này.

![Hai cách crawl](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/09-18m08s.jpg)

Có hai cách:

- **Tự crawl** (OpenAI, Anthropic): linh hoạt hơn, phù hợp công ty lớn.
- **Dùng kho dữ liệu crawl công khai** như Common Crawl: phù hợp thử nghiệm nhanh, startup, công ty nhỏ.

![Bài báo GPT-2 mô tả việc tự crawl](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/10-18m48s.jpg)

Bài báo GPT-2 viết rõ OpenAI tự tạo một bản web scrape chú trọng chất lượng tài liệu (bộ WebText).

![Trang tải dữ liệu Common Crawl](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/11-19m52s.jpg)

**Common Crawl** là tổ chức phi lợi nhuận crawl web từ 2007, mỗi đợt khoảng 2,7 tỷ trang, 200–400 TiB nội dung HTML, và phát hành đợt mới mỗi 1–2 tháng.

### 2.2 Làm sạch dữ liệu

![HTML thô chứa nhiều thẻ không cần thiết](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/12-22m00s.jpg)

![Data cleaning: từ HTML sang văn bản sạch](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/13-23m36s.jpg)

HTML thô có nhiều vấn đề cần xử lý:

- **Thẻ, markup, thuộc tính** không có ích cho việc học. Ta chỉ muốn phần văn bản người dùng thấy trên trình duyệt.
- **Trùng lặp**: cùng một tin được đăng lại ở rất nhiều trang. Nếu mô hình thấy đi thấy lại, nó sẽ học thuộc lòng thay vì học kiến thức.
- **Nội dung không an toàn hoặc không hữu ích** cần loại bỏ.

Các bộ dữ liệu đã làm sạch từ Common Crawl: **C4** (Google), **Dolma**, **RefinedWeb**, **FineWeb**.

![C4 trên Hugging Face](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/14-25m36s.jpg)

C4 là phiên bản làm sạch của Common Crawl, từng là điểm khởi đầu của nhiều LLM đời đầu. Sau khi làm sạch, dữ liệu là một bảng gồm cột `text` và cột `url`.

![Thành phần của Dolma](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/15-27m44s.jpg)

Dolma có khoảng 3 nghìn tỷ token, lấy không chỉ từ Common Crawl mà còn từ GitHub (code), Reddit, Semantic Scholar (bài báo), sách và Wikipedia.

![Pipeline của FineWeb](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/16-29m20s.jpg)

**Pipeline FineWeb** (Hugging Face, công khai toàn bộ chi tiết):

1. **URL filtering**: loại URL thuộc danh sách chặn.
2. **Text extraction**: rút văn bản thật từ HTML.
3. **Language filtering**: bỏ các ngôn ngữ không cần hỗ trợ.
4. **Gopher filtering**: lọc chất lượng.
5. **MinHash dedup**: loại nội dung gần trùng nhau.
6. **C4 filters** và **custom filters**.
7. **PII removal**: xoá thông tin nhạy cảm như số tài khoản, số điện thoại.

Kết quả: 44 TB dung lượng, khoảng 15 nghìn tỷ token.

![Danh sách chặn URL theo danh mục](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/17-29m44s.jpg)

Danh sách chặn chia theo danh mục (ví dụ nội dung người lớn). Việc chọn danh mục nào khá chủ quan, mỗi công ty một khác.

![FineWeb sau khi làm sạch](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/18-32m24s.jpg)

Dữ liệu sạch cuối cùng chỉ là một khối văn bản khổng lồ, đủ mọi chủ đề. Ta không cần tự viết pipeline; có thể bắt đầu từ một bộ mã nguồn mở như FineWeb.

---

## 3. Tokenization

![Tokenization: từ văn bản sang dãy số](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/19-33m20s.jpg)

Mô hình học máy không nhận văn bản, chỉ nhận số. **Tokenization** chuyển văn bản sạch thành một dãy số rời rạc.

### Hai pha của tokenizer

![Pha huấn luyện tokenizer](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/20-35m44s.jpg)

**Pha huấn luyện** (chạy một lần trên dữ liệu):

- **Text splitting**: áp dụng một logic để cắt văn bản thành đơn vị nhỏ, gọi là **token**.
- **Building vocabulary**: liệt kê mọi token duy nhất và gán cho mỗi token một ID.

![Pha suy luận](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/21-40m16s.jpg)

**Pha suy luận**:

- **Encode**: cắt văn bản bằng cùng logic, rồi thay mỗi token bằng ID trong vocabulary. "Tell me a joke" → `[145692, 668, 261, 41751]`.
- **Decode**: dùng bảng ngược (ID → token) để khôi phục văn bản gốc.

Các thuật toán tokenization khác nhau chủ yếu ở logic cắt văn bản.

### Ba loại tokenizer

![Word-level, character-level, subword-level](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/22-45m28s.jpg)

![So sánh vocabulary của ba loại](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/24-52m48s.jpg)

| Loại | Cách cắt | Vocabulary | Hạn chế |
|---|---|---|---|
| Word-level | Theo khoảng trắng: "Perfectly", "fine" | Rất lớn (ví dụ 270.000+), vì Internet đầy từ ngẫu nhiên vô nghĩa | Tốn kém khi huấn luyện, lãng phí token cho từ hiếm |
| Character-level | Từng ký tự | Rất nhỏ (ví dụ 105) | Dãy token quá dài, mô hình khó học quan hệ giữa các token |
| **Subword-level** | Lớn hơn ký tự, nhỏ hơn từ: "Perfect", "ly", "fine" | Vừa phải (50.000 đến 200.000) | Cân bằng cả hai, là lựa chọn của mọi LLM hiện đại |

Subword-level giữ các từ phổ biến ("the", "of", "home") thành token riêng, và tách các phần lặp lại nhiều ("ing", "ed", "able") thành token riêng, nên "walking" thành "walk" + "ing".

### Byte Pair Encoding (BPE)

![Minh hoạ thuật toán BPE](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/23-49m36s.jpg)

BPE là thuật toán subword phổ biến nhất (GPT-2, Llama 3 đều dùng biến thể của nó):

1. Bắt đầu với mỗi ký tự là một token.
2. Tìm cặp token liền nhau xuất hiện nhiều nhất trong dữ liệu.
3. Gộp cặp đó thành token mới (ví dụ "u" + "g" → "ug").
4. Lặp lại đến khi vocabulary đạt kích thước mong muốn (ví dụ 50.000).

Nhờ đó ta kiểm soát hoàn toàn kích thước vocabulary.

### Công cụ thực hành

![Tiktokenizer trực quan hoá token](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/25-58m08s.jpg)

Trang **tiktokenizer.vercel.app** cho thấy một câu được cắt thành token nào và ID gì. Chuỗi ký tự vô nghĩa sẽ bị cắt thành nhiều mảnh nhỏ vì không có token nào ứng với nó.

![Thư viện tiktoken](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/26-59m12s.jpg)

![Dùng tiktoken trong notebook](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/27-62m16s.jpg)

Thư viện **tiktoken** của OpenAI là một BPE tokenizer nhanh (nhanh hơn 3–6 lần so với các lựa chọn khác) và đi kèm tokenizer đã huấn luyện sẵn:

```python
import tiktoken
tokenizer = tiktoken.encoding_for_model("gpt-4o")   # encoding o200k_base
tokenizer.encode("I love machine learning!")         # [40, 3047, 7342, 7524, 0]
tokenizer.decode([40, 3047, 7342, 7524, 0])
tokenizer.n_vocab                                     # khoảng 200.000
```

Mỗi mô hình dùng tokenizer khác nhau, nên cùng một câu cho ra dãy ID khác nhau. Trong thực tế ta hiếm khi phải tự cài BPE hay tự huấn luyện tokenizer.

---

## 4. Kiến trúc mô hình

![Bước 2: kiến trúc mô hình](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/28-65m36s.jpg)

### 4.1 Mạng nơ-ron là gì

![Mục tiêu của mô hình ML: học ánh xạ từ đầu vào sang đầu ra](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/29-68m48s.jpg)

Hầu hết mô hình học máy đều **học một ánh xạ từ đầu vào x sang đầu ra y**:

- Dự đoán giá nhà: vị trí, số phòng ngủ → giá.
- Phân loại spam: người gửi, nội dung, tiêu đề → spam hay không.
- Phát hiện khối u: điểm ảnh → toạ độ khung bao.

Mọi thứ đều quy về số. **Mạng nơ-ron là một chuỗi các phép biến đổi có tham số, ánh xạ đầu vào thành đầu ra.** Tham số được học trong quá trình huấn luyện.

![Ví dụ phép biến đổi: tổng có trọng số](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/30-70m48s.jpg)

![Mạng nơ-ron gồm nhiều layer nối tiếp](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/31-71m36s.jpg)

Phép biến đổi đơn giản nhất là tổng có trọng số: `w1*x1 + w2*x2 + w3*x3 + w4*x4`. Thực tế mạng có nhiều layer, mỗi layer biến đầu vào thành một biểu diễn trung gian rồi chuyển cho layer sau.

### 4.2 Linear layer

![Linear layer: y = xW + b](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/32-72m24s.jpg)

![Bên trong linear layer](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/33-75m44s.jpg)

**Linear layer** là khối xây dựng cơ bản nhất: `y = xW + b`, với `W` (weights) và `b` (bias) là tham số học được. Đầu vào 4 số, đầu ra 1 số thì `W` có kích thước 1×4. Nếu vẽ đầu vào và đầu ra thành các vòng tròn (nơ-ron) thì mỗi đường nối là một trọng số, đó là nguồn gốc cái tên "neural network". Về bản chất, linear layer chỉ là một biểu thức toán học.

![Các loại layer khác](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/34-76m32s.jpg)

Còn nhiều loại layer khác: convolution (hợp với ảnh), activation, normalization, attention, embedding, softmax. Chúng chỉ khác nhau ở công thức biến đổi.

### 4.3 Mạng nơ-ron là một biểu thức toán học dài

![Chuỗi các linear layer](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/35-77m52s.jpg)

![Cả mạng viết thành một biểu thức](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/36-80m00s.jpg)

Xếp chồng nhiều layer thì cả mạng vẫn chỉ là một biểu thức toán học dài gồm các phép nhân và cộng, tính y từ x và mọi trọng số.

### 4.4 Transformer và decoder-only Transformer

![Kiến trúc Transformer trong bài báo gốc](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/37-81m12s.jpg)

Năm 2017, Google công bố bài báo "Attention Is All You Need", giới thiệu **Transformer**: một cách kết hợp các layer đặc biệt hiệu quả. Bài toán ban đầu là dịch máy.

![Encoder và decoder](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/38-82m48s.jpg)

- **Encoder** (nửa trái): mã hoá câu ở ngôn ngữ nguồn.
- **Decoder** (nửa phải): giải mã thành câu ở ngôn ngữ đích.

Tài liệu nên đọc: "The Illustrated Transformer" của Jay Alammar.

![Decoder-only Transformer](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/39-84m16s.jpg)

Sau này người ta nhận ra **chỉ giữ phần decoder** là đã rất mạnh cho việc sinh văn bản. Một Transformer block được lặp lại N lần. **Mọi LLM hiện đại đều là decoder-only Transformer được huấn luyện trên dữ liệu Internet.**

### 4.5 Điều chỉnh Transformer để sinh văn bản

![Kiến trúc LLM hoàn chỉnh](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/40-90m16s.jpg)

Transformer nhận một dãy vector và trả ra một dãy vector cùng độ dài. LLM thì cần nhận một dãy ID token và dự đoán token kế tiếp. Cách ghép:

1. **Tokenization**: văn bản → dãy ID.
2. **Embedding layer**: mỗi ID → một vector (học được).
3. **Các Transformer block**: biến đổi dãy vector.
4. Chỉ giữ **vector cuối cùng**.
5. **Linear layer** (và softmax): biến vector đó thành một vector có độ dài bằng kích thước vocabulary, mỗi ô là xác suất của một token.

![Đầu ra của LLM: phân phối xác suất token kế tiếp](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/41-91m44s.jpg)

Với đầu vào "I hope you are", mô hình cho "well" xác suất 86%, hợp lý nhất về nghĩa.

### 4.6 Các LLM khác nhau ở siêu tham số

![Các biến thể GPT-2](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/42-93m20s.jpg)

| Mô hình | Tham số | Số layer | Chiều vector |
|---|---|---|---|
| GPT-2 nhỏ nhất | 117 triệu | 12 | 768 |
| GPT-2 lớn nhất | 1,5 tỷ | 48 | 1.600 |
| GPT-3 lớn nhất | 175 tỷ | 96 | khoảng 12.000 |
| Llama 3 lớn nhất | 405 tỷ | — | — |

Tăng số layer và chiều vector thì mô hình có nhiều tham số hơn, có khả năng học ánh xạ phức tạp hơn, nhưng cũng đắt hơn khi huấn luyện và phục vụ.

---

## 5. Huấn luyện mô hình

![Bước 3: huấn luyện mô hình](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/43-97m20s.jpg)

Trước khi huấn luyện, mọi trọng số là ngẫu nhiên, nên xác suất đầu ra vô nghĩa. Huấn luyện là quá trình điều chỉnh các tham số để mô hình dự đoán token kế tiếp chính xác.

![Loss: đo chất lượng dự đoán](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/44-100m08s.jpg)

**Bước 1 — Loss.** Lấy mẫu một đoạn văn từ dữ liệu, ví dụ "Albert Einstein was a German-born", đưa vào LLM. Ta biết token đúng tiếp theo là "physicist". **Cross-entropy loss** so sánh phân phối xác suất mô hình đưa ra với token đúng: xác suất càng lệch thì loss càng cao.

![Optimization: cập nhật tham số](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/45-101m28s.jpg)

**Bước 2 — Optimization.** Thuật toán tối ưu dùng giá trị loss để cập nhật mọi tham số, sao cho lần sau gặp cùng đầu vào, mô hình dự đoán tốt hơn.

![Kết quả: một mô hình dự đoán token kế tiếp tốt](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/46-103m28s.jpg)

Lặp hai bước này rất nhiều lần trên toàn bộ dữ liệu Internet, ta được một mô hình **dự đoán token kế tiếp** rất tốt. Vì dự đoán tốt đòi hỏi phải nắm được thống kê và quan hệ giữa các token ở mọi lĩnh vực, mô hình có **kiến thức ngầm về thế giới**.

### Thách thức kỹ thuật

![Tài nguyên để huấn luyện mô hình 405 tỷ tham số](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/47-105m28s.jpg)

Lý thuyết thì đơn giản, nhưng về kỹ thuật thì rất khó. Với mô hình 405 tỷ tham số:

- Chỉ lưu trọng số ở FP32 (4 byte mỗi tham số) đã cần khoảng 1,6 TB bộ nhớ; còn phải lưu các giá trị trung gian cho bộ tối ưu.
- Không GPU đơn lẻ nào chứa nổi, thực tế cần từ 2.000 GPU trở lên và huấn luyện phân tán.
- Mỗi checkpoint chiếm 2–5 TB lưu trữ.

![Báo cáo kỹ thuật Llama 3](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/48-106m24s.jpg)

![Hạ tầng huấn luyện Llama 3](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/49-108m24s.jpg)

Báo cáo kỹ thuật Llama 3 của Meta (rất đáng đọc) đi đúng trình tự đã học: làm sạch dữ liệu, kiến trúc Transformer chuẩn, rồi huấn luyện. Llama 3 405B được huấn luyện trên tới 16.000 GPU H100, kèm nhiều kỹ thuật song song hoá để đưa mọi thứ vừa bộ nhớ.

---

## 6. Sinh văn bản (text generation)

LLM chỉ trả ra xác suất của token kế tiếp. Để có văn bản, ta cần một quá trình lặp.

![Sinh văn bản là quá trình lặp](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/50-112m16s.jpg)

![Dừng khi gặp token EOS](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/51-112m48s.jpg)

Mỗi vòng: đưa chuỗi hiện tại vào LLM, chọn một token từ phân phối xác suất, nối vào chuỗi, lặp lại. Dừng khi:

1. Mô hình sinh ra token đặc biệt kết thúc câu (`<EOS>`), hoặc
2. Đạt độ dài tối đa cho phép.

![Bài toán: chọn token nào từ phân phối xác suất](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/52-113m36s.jpg)

![Phân loại các phương pháp sinh văn bản](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/53-114m56s.jpg)

Thuật toán chọn token gọi là **decoding** hay **sampling algorithm**, chia hai nhóm:

- **Deterministic** (không ngẫu nhiên, cùng đầu vào luôn cho cùng đầu ra): greedy search, beam search.
- **Stochastic** (có ngẫu nhiên): multinomial sampling, top-k sampling, top-p sampling.

### Greedy search

![Greedy: chọn token xác suất cao nhất](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/54-115m44s.jpg)

![Greedy trên cây lựa chọn](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/55-116m40s.jpg)

Luôn chọn token có xác suất cao nhất ở mỗi bước. Đơn giản và nhanh, nhưng:

- **Không nhìn trước**: có thể bỏ lỡ nhánh khác có xác suất tổng thể cao hơn.
- **Lặp lại**: dễ sinh ra cùng một chuỗi token lặp đi lặp lại.

![Greedy trong notebook: hiện tượng lặp](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/56-121m12s.jpg)

Ví dụ với GPT-2: "I enjoy walking with my cute dog, but I'm not sure if I'll ever be able to walk with my dog. I'm not sure if I'll ever be able to walk with my dog..."

### Beam search

![Beam search: giữ k đường đi tốt nhất](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/57-124m32s.jpg)

Thay vì chỉ giữ một lựa chọn, beam search theo dõi **k đường đi có xác suất tích luỹ cao nhất** ở mỗi bước, cuối cùng chọn đường tốt nhất. Thường cho kết quả tốt hơn greedy, nhưng vẫn bị lặp.

### Multinomial sampling

Lấy mẫu ngẫu nhiên theo đúng phân phối xác suất (token 37% được chọn với khả năng 37%). Nhược điểm: đôi khi chọn phải token rất khó xảy ra, thậm chí sai ngữ pháp.

### Top-k sampling

![Top-k sampling](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/58-129m12s.jpg)

Giữ lại k token xác suất cao nhất, bỏ phần còn lại, rồi lấy mẫu trong k token đó. Nhược điểm: **k cố định**, không quan tâm hình dạng phân phối. Khi mô hình rất chắc chắn (một token 89%), top-k vẫn xét thêm các token kém; khi mô hình phân vân giữa nhiều token tốt, top-k lại cắt bớt.

### Top-p sampling

![Top-p sampling](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/59-131m28s.jpg)

Chọn tập token nhỏ nhất có **xác suất tích luỹ vượt ngưỡng p**, rồi lấy mẫu trong tập đó. Với p = 0,88:

- "Thanks a ___": riêng "lot" đã 89%, nên chỉ xét một token.
- "How ___": cần bốn token (31% + 29% + 24% + 7%) mới vượt ngưỡng.

Top-p chính là top-k với k thay đổi linh hoạt. **Đây là phương pháp được dùng phổ biến nhất trong LLM hiện nay.**

![Top-p trong notebook](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/60-135m20s.jpg)

```python
model.generate(**model_inputs, max_new_tokens=40, do_sample=True, top_p=0.92, top_k=0)
```

Kết quả không còn lặp, và mỗi lần chạy cho ra một đoạn khác. Đoạn văn chưa hay là do GPT-2 yếu, không phải do thuật toán.

### Temperature và giá trị gợi ý

![Temperature và top-p theo từng loại tác vụ](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/61-138m40s.jpg)

**Temperature** làm phân phối xác suất nhọn hơn hoặc phẳng hơn. Không có giá trị tối ưu chung, phải thử theo mô hình và tác vụ:

| Tác vụ | Temperature | Top-p | Lý do |
|---|---|---|---|
| Sinh code | 0,2 | 0,1 | Cần đúng cú pháp, không cần mới lạ |
| Viết sáng tạo | 0,7 | 0,8 | Cần đa dạng, khám phá |
| Chatbot | 0,5 | 0,5 | Cân bằng mạch lạc và đa dạng |

---

## 7. Post-training: Supervised Fine-Tuning (SFT)

![Hai bước của post-training](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/62-140m40s.jpg)

Base model chỉ biết **viết tiếp** văn bản, không trả lời câu hỏi. Post-training điều chỉnh để mô hình trả lời câu hỏi, hữu ích và an toàn hơn. Có hai bước: **SFT** và **Reinforcement Learning** (với các thuật toán PPO, GRPO, DPO).

### Base model chỉ viết tiếp

![GPT-2 viết tiếp thay vì trả lời](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/63-144m00s.jpg)

![Llama 3.1 405B base trên Hyperbolic](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/64-145m28s.jpg)

- GPT-2 với "How is the weather?" viết tiếp thành "Weather is one of the most common problems for people who are tired and stressed..."
- Llama 3.1 405B **base** viết tiếp mạch lạc và đúng chủ đề hơn nhiều (mô hình lớn có kiến thức ngầm tốt hơn), nhưng khi hỏi "What is the best way to learn machine learning?" nó vẫn chỉ viết tiếp ("originally appeared on Quora...") chứ không trả lời.

### Mục tiêu của SFT

![SFT: từ viết tiếp sang làm theo chỉ dẫn](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/65-148m48s.jpg)

SFT (còn gọi là instruction fine-tuning) chuyển mô hình từ **viết tiếp** sang **làm theo chỉ dẫn**. Hỏi "I want to learn ML, what should I do?": base model hỏi thêm ("Where should I begin? Is it even easy?"), còn SFT model trả lời ("Take Andrew Ng's course on Coursera.").

### Dữ liệu

![Dữ liệu demonstration dạng prompt và response](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/66-150m08s.jpg)

Dữ liệu có dạng cặp **(prompt, response)**, gọi là **demonstration data**, do chuyên gia soạn thủ công.

| | Dữ liệu pre-training | Dữ liệu demonstration |
|---|---|---|
| Kích thước | Cả Internet, hàng nghìn tỷ token | Khoảng 10.000 đến 100.000 cặp |
| Chất lượng | Thấp, nhiều nhiễu | Rất cao, chuyên gia chọn lọc |

![Bộ dữ liệu Alpaca](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/67-151m20s.jpg)

Các bộ dữ liệu: InstructGPT (OpenAI, khoảng 14.500 cặp, không công khai), Alpaca (Stanford, 52.000), Dolly-15K (Databricks), FLAN 2022 (Google, khoảng 104.000).

![Bài báo InstructGPT](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/68-152m32s.jpg)

Bài báo "Training language models to follow instructions with human feedback" (OpenAI, 3/2022) áp dụng SFT rồi RL lên GPT-3. ChatGPT ra mắt vài tháng sau đó.

### Huấn luyện

![SFT dùng cùng thuật toán với pre-training](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/69-155m28s.jpg)

Thuật toán **giống hệt pre-training**: cùng loss, cùng bộ tối ưu, vẫn là dự đoán token kế tiếp. Chỉ thay dữ liệu Internet bằng dữ liệu demonstration và tiếp tục huấn luyện từ base model. Kết quả là **SFT model**.

---

## 8. Post-training: Reinforcement Learning và RLHF

### Vấn đề sau SFT

![Hai câu trả lời đều đúng nhưng chất lượng khác nhau](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/70-158m00s.jpg)

SFT model trả lời đúng ngữ cảnh, nhưng chưa chắc trả lời **tốt**. "Take Andrew Ng's course on Coursera" đúng, nhưng một câu trả lời chi tiết (nền tảng Python, đại số tuyến tính, xác suất, rồi khoá học, rồi làm dự án nhỏ) tốt hơn hẳn.

![Bốn phản hồi có thể có cho một prompt](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/71-159m28s.jpg)

Với "What are some effective ways to reduce my stress?", mô hình có thể sinh ra câu không chính xác, câu tốt, câu bất lịch sự, hoặc câu vô ích. **Mục tiêu của RL là làm mô hình sinh ra phản hồi mà con người ưa thích hơn: đúng, chính xác, an toàn, hữu ích, lịch sự.**

### Ý tưởng: cho mô hình luyện tập

![RL là thuật toán luyện tập](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/72-161m28s.jpg)

Cho SFT model sinh nhiều phản hồi cho cùng một prompt. Ta chỉ ra phản hồi nào tốt (xanh) và phản hồi nào kém (đỏ). Thuật toán cập nhật tham số để lần sau mô hình dễ sinh ra phản hồi giống loại tốt hơn.

![Tác vụ kiểm chứng được và không kiểm chứng được](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/73-162m00s.jpg)

Câu hỏi then chốt là làm sao biết phản hồi nào tốt. Tác vụ chia hai nhóm:

- **Verifiable** (kiểm chứng được): toán, lập trình. Có đáp án đúng, hoặc chạy code là biết.
- **Unverifiable** (không kiểm chứng được): viết lách, brainstorm. Chủ quan và tương đối.

### Tác vụ kiểm chứng được

![Tự động chấm đúng sai](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/74-164m08s.jpg)

![Cập nhật mô hình bằng PPO](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/75-164m56s.jpg)

1. SFT model sinh nhiều phản hồi cho "what is 2+2?".
2. Một đoạn code tự động kiểm tra đáp án cuối, gán nhãn đúng (1) hoặc sai (0).
3. Thuật toán RL (PPO, gần đây là GRPO) cập nhật tham số để củng cố các phản hồi đúng.

### Tác vụ không kiểm chứng được: RLHF

![Cần một mô hình riêng để chấm điểm](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/76-166m24s.jpg)

Không tự động gán nhãn được, nên phải huấn luyện một mô hình riêng để chấm điểm phản hồi. Đây là **RLHF — Reinforcement Learning from Human Feedback**, gồm hai bước.

**Bước 1: Huấn luyện reward model**

![Thu thập dữ liệu cho reward model](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/77-167m36s.jpg)

1. Thu thập các prompt.
2. SFT model sinh nhiều phản hồi cho mỗi prompt.
3. Người chấm (annotator) **xếp hạng** các phản hồi (ví dụ "Paris" > "It's in Europe" > "Eiffel Tower").
4. Từ xếp hạng, tạo các bộ ba (prompt, phản hồi thắng, phản hồi thua).

![Mục tiêu huấn luyện reward model](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/78-170m24s.jpg)

Reward model nhận (prompt, response) và trả ra một điểm số. Huấn luyện bằng **margin ranking loss**: tối đa hoá hiệu `s_win − s_lose`, tức đẩy điểm phản hồi thắng lên và điểm phản hồi thua xuống. Sau khi huấn luyện, reward model là **người đại diện cho con người** trong việc chấm điểm.

**Bước 2: Tối ưu SFT model bằng RL**

![Tối ưu SFT model với reward model](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/79-172m08s.jpg)

Giống hệt trường hợp kiểm chứng được, chỉ thay bộ kiểm tra tự động bằng reward model: SFT model sinh nhiều phản hồi, reward model chấm điểm, PPO cập nhật tham số để mô hình sinh ra phản hồi điểm cao hơn.

### Kết quả thực tế

![Llama 3.1 405B đã post-train trả lời câu hỏi](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/80-176m00s.jpg)

Cùng mô hình Llama 3.1 405B nhưng bản đã post-train: với "I want to learn ML. What should I do?" nó trả lời từng bước, chi tiết, có định dạng (danh sách, chữ đậm), thay vì viết tiếp như bản base.

### Bảng tóm tắt các giai đoạn huấn luyện

![Tóm tắt các giai đoạn huấn luyện LLM](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/81-178m24s.jpg)

| | Pre-training | Supervised fine-tuning | Reward modeling | Reinforcement learning |
|---|---|---|---|---|
| Dữ liệu | Internet, hàng nghìn tỷ token, chất lượng thấp | Demonstration, 10–100 nghìn cặp, chất lượng cao | So sánh, 100 nghìn–1 triệu, do người chấm tạo | 10–100 nghìn prompt |
| Tài nguyên | Hàng nghìn GPU, hàng tháng | 1–100 GPU, vài ngày | 1–100 GPU, vài ngày | 1–100 GPU, vài ngày |
| Mục tiêu | Dự đoán token kế tiếp | Dự đoán token kế tiếp | Dự đoán điểm khớp với xếp hạng | Sinh token để tối đa hoá phần thưởng |
| Khởi tạo từ | — | Base model | SFT model | SFT model, dùng reward model |
| Kết quả | Base model | SFT model | Reward model | RL model (final) |
| Ví dụ | GPT, Llama, PaLM | Vicuna-13B | — | ChatGPT, Gemini |

---

## 9. Đánh giá LLM

![Các cách đánh giá LLM](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/82-180m08s.jpg)

- **Offline** (trên dữ liệu đánh giá, trước khi triển khai): truyền thống, theo tác vụ, con người chấm.
- **Online** (mô hình đang phục vụ người dùng): phản hồi người dùng, nền tảng crowdsourcing.

### Offline — chỉ số truyền thống

![Perplexity](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/83-180m48s.jpg)

**Perplexity** đo mô hình dự đoán chính xác đến đâu một chuỗi token có sẵn trong dữ liệu đánh giá: lấy xác suất của từng token đúng, lấy log, cộng lại. Chỉ số này giờ ít ý nghĩa, vì nó chỉ cho biết mô hình tái tạo được một chuỗi, còn điều ta muốn là mô hình trả lời đúng và hữu ích.

### Offline — đánh giá theo tác vụ

![Đánh giá theo tác vụ](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/84-183m04s.jpg)

Dùng **benchmark** (bộ câu hỏi kèm đáp án đúng) cho từng lĩnh vực ta quan tâm. Đây là cách phổ biến nhất:

- **Suy luận thông thường**: "The trophy doesn't fit in the brown suitcase because it is too large. What is too large?" → the trophy. Benchmark: PIQA, SIQA, HellaSwag.
- **Kiến thức thế giới**: ai viết tác phẩm nào.
- **Đọc hiểu**.
- **Suy luận toán học**: tàu đi 60 dặm một giờ trong ba giờ thì đi được bao xa.
- **Sinh code**: viết hàm Python kiểm tra số nguyên tố.
- **Benchmark tổng hợp**.

### Offline — con người chấm

Thuê chuyên gia đặt câu hỏi khó và chấm câu trả lời. Ưu điểm: con người hiểu và kiểm chứng tốt. Nhược điểm: có thể thiên lệch và chủ quan.

### Online

![Phản hồi của người dùng](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/85-186m32s.jpg)

- **Human feedback**: nút thích hoặc không thích trong giao diện chatbot. Vừa là tín hiệu đánh giá, vừa có thể dùng để fine-tune hoặc RL tiếp.

![Bảng xếp hạng LMArena](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/86-188m24s.jpg)

- **Crowdsourcing**: **LMArena** cho người dùng nhập prompt, xem phản hồi từ hai mô hình ẩn danh, rồi bình chọn câu tốt hơn. Phiếu bầu được dùng để xếp hạng các LLM. Bảng thay đổi liên tục vì mô hình mới thường tốt hơn.

---

## 10. Thiết kế hệ thống chatbot

![Thiết kế hệ thống tổng thể](tai-lieu/01-1-ly-thuyet-nen-tang-llm/slides/87-194m16s.jpg)

LLM đã huấn luyện chỉ là một phần nhỏ của một dịch vụ như ChatGPT. Luồng xử lý một prompt:

1. **Safety filtering** (input guardrails): kiểm tra prompt có an toàn không. Nếu không, chuyển sang **Rejection response generator** (thường là mô hình nhỏ) để sinh câu từ chối.
2. **Prompt enhancer**: sửa lỗi chính tả, ngữ pháp, dấu câu, làm rõ chỗ mơ hồ. Kết hợp heuristic và mô hình ML.
3. **Response generator**: thuật toán decoding (top-p sampling) gọi LLM để sinh từng token.
4. **Response safety evaluator** (output guardrails): kiểm tra phản hồi có nguy hiểm, có hại, thiên lệch không. Nếu không an toàn, quay về sinh câu từ chối.
5. **Session management**: lưu **chat history** và nối toàn bộ tin nhắn trước đó vào prompt mới, nhờ vậy mô hình "nhớ" được cuộc trò chuyện và xử lý được câu hỏi nối tiếp.

Thực tế còn nhiều thành phần khác, và mỗi công ty thiết kế một kiểu.

---

## 11. Tóm tắt nhanh

1. **LLM** là mô hình hiểu và sinh văn bản, được xây qua hai giai đoạn: pre-training (đắt, lâu, cho ra base model) và post-training (rẻ, nhanh, cho ra final model).
2. **Dữ liệu**: crawl Internet (tự làm hoặc dùng Common Crawl), làm sạch qua pipeline nhiều bước lọc (FineWeb: 15 nghìn tỷ token), rồi tokenize.
3. **Tokenization**: LLM hiện đại dùng subword tokenizer, phổ biến nhất là BPE (gộp dần các cặp token xuất hiện nhiều nhất).
4. **Kiến trúc**: mạng nơ-ron là chuỗi phép biến đổi có tham số. Mọi LLM là decoder-only Transformer, thêm embedding layer ở đầu vào và linear layer ở đầu ra để cho ra xác suất token kế tiếp. Các mô hình khác nhau ở siêu tham số.
5. **Huấn luyện**: lặp lại hai bước tính cross-entropy loss và tối ưu tham số. Kết quả là mô hình dự đoán token kế tiếp, có kiến thức ngầm về thế giới. Khó ở khâu kỹ thuật, không khó ở lý thuyết.
6. **Sinh văn bản**: lặp việc chọn token cho đến khi gặp EOS hoặc hết độ dài. Top-p sampling là lựa chọn mặc định; chỉnh thêm temperature theo tác vụ.
7. **SFT**: cùng thuật toán với pre-training, đổi sang dữ liệu (prompt, response) chất lượng cao để mô hình biết trả lời câu hỏi.
8. **RL**: cho mô hình luyện tập, củng cố phản hồi tốt. Tác vụ kiểm chứng được thì chấm tự động; tác vụ không kiểm chứng được thì dùng RLHF (huấn luyện reward model từ xếp hạng của con người, rồi tối ưu bằng PPO).
9. **Đánh giá**: benchmark theo tác vụ là cách chính; perplexity ít ý nghĩa; online có phản hồi người dùng và LMArena.
10. **Hệ thống**: guardrails đầu vào, prompt enhancer, response generator, guardrails đầu ra, session management.

### Tài liệu giảng viên khuyên đọc

- Báo cáo AI Index của Stanford: `hai.stanford.edu/news/ai-index-state-ai-13-charts`
- Bài báo GPT-2: "Language Models are Unsupervised Multitask Learners"
- Bài báo Dolma (arXiv 2402.00159) và blog FineWeb của Hugging Face
- Hướng dẫn BPE trong LLM Course của Hugging Face (chương 6)
- "Attention Is All You Need" (arXiv 1706.03762) và "The Illustrated Transformer" của Jay Alammar
- Báo cáo kỹ thuật Llama 3 (arXiv 2407.21783)
- Hai bài hướng dẫn về chiến lược sinh văn bản của Hugging Face
- Bài báo InstructGPT (arXiv 2203.02155)

---

[← Bài trước](00-gioi-thieu-khoa-hoc.md) · [Mục lục](README.md) · [Bài tiếp →](01-2-project-llm-playground.md)
