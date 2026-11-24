# Week 2: Customer Support Chatbot — Fine-tuning, Prompt Engineering và RAG

[← Bài trước](01-2-project-llm-playground.md) · [Mục lục](README.md) · [Bài tiếp →](02-2-project-chatbot-rag.md)

- **Nguồn:** video `Session 2: Build a Customer Support Chatbot.mp4` (1 giờ 50 phút), bài giảng guided learning của tuần 2.
- **Slide:** 48 ảnh chụp màn hình trong thư mục `slides/`, tên file có dạng `số thứ tự - mốc thời gian trong video`. Thứ tự ảnh theo mạch bài học, nên có vài chỗ mốc thời gian không tăng dần.
- **Transcript:** phiên âm tự động bằng Whisper, nằm trong `tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/transcript.txt` và `tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/transcript.json` (có mốc thời gian). Một số từ bị nghe sai (ví dụ "Laura" là LoRA, "Pefed/Pest" là PEFT, "coin/Quen" là Qwen, "face" là Faiss, "D-Doc" là Docling, "rack/Bragg" là RAG). Bài này đã sửa theo màn hình.

## Mục lục

1. [Vì sao phải "adapt" LLM](#1-vì-sao-phải-adapt-llm) (00:00)
2. [Cách 1: Fine-tuning](#2-cách-1-fine-tuning) (05:00)
3. [Cách 2: Prompt engineering](#3-cách-2-prompt-engineering) (19:00)
4. [Cách 3: RAG — tổng quan](#4-cách-3-rag--tổng-quan) (47:30)
5. [Retrieval bước 1: xây dựng index](#5-retrieval-bước-1-xây-dựng-index) (51:30)
6. [Retrieval bước 2: tìm kiếm lúc runtime](#6-retrieval-bước-2-tìm-kiếm-lúc-runtime) (79:30)
7. [Generation](#7-generation) (94:00)
8. [Đánh giá hệ thống RAG](#8-đánh-giá-hệ-thống-rag) (100:30)
9. [Thiết kế tổng thể](#9-thiết-kế-tổng-thể) (105:30)
10. [Tóm tắt nhanh](#10-tóm-tắt-nhanh)

---

## 1. Vì sao phải "adapt" LLM

![Agenda tuần 2: adapting LLMs, RAG, Project 2](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/01-00m40s.jpg)

Tuần 1 học cách LLM hoạt động bên trong và cách huấn luyện một LLM đa dụng. Tuần 2 có mục tiêu cụ thể: **xây chatbot chăm sóc khách hàng** cho một cửa hàng bán lẻ. Nội dung gồm:

- **Adapting LLMs:** fine-tuning (PEFT, adapters, LoRA), prompt engineering (chain-of-thought), RAG.
- **RAG chi tiết:** retrieval (document parsing, chunking, indexing, nearest neighbor và ANN), generation (LLM kết hợp prompt engineering), thiết kế hệ thống.
- **Project 2:** chatbot chăm sóc khách hàng.

![LLM đa dụng trả lời tốt câu hỏi phổ thông](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/02-02m00s.jpg)

LLM đa dụng trả lời tốt các câu hỏi phổ thông ("2+2 bằng mấy?", "viết giúp email xin nghỉ phép", "sửa bug đoạn code này"), vì nó đã thấy rất nhiều ví dụ tương tự trong dữ liệu huấn luyện.

Nhưng khi khách hàng của một cửa hàng hỏi "**Chính sách hoàn tiền của bạn là gì?**", LLM sẽ **hallucinate**. Giảng viên thử trên ChatGPT: nó trả lời về chính sách hoàn tiền của **OpenAI**. Hỏi "giao hàng mất bao lâu?" thì ChatGPT hỏi lại vì câu hỏi mơ hồ. Nhiều model khác sẽ bịa luôn một con số.

**Bài toán:** biến một LLM đa dụng thành LLM trả lời chính xác câu hỏi của một domain cụ thể, dựa trên tài liệu nội bộ (PDF, ảnh, HTML, wiki…). Ví dụ, hỏi về chính sách hoàn tiền thì model phải trả lời "Bạn có thể trả hàng vì bất kỳ lý do gì trong vòng 30 ngày kể từ khi mua."

Có ba kỹ thuật: **fine-tuning**, **prompt engineering** và **RAG**.

---

## 2. Cách 1: Fine-tuning

Fine-tuning là cách hiển nhiên nhất: **huấn luyện tiếp** LLM đa dụng trên kho tài liệu của mình để có một LLM chuyên biệt. Sau khi huấn luyện, câu trả lời đến thẳng từ trọng số đã được tinh chỉnh, tức là từ "kiến thức nén" của dữ liệu mới.

![Hai lựa chọn fine-tuning: cập nhật toàn bộ tham số hoặc PEFT](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/03-07m04s.jpg)

| Lựa chọn | Cách làm | Nhược điểm |
|---|---|---|
| Cập nhật toàn bộ tham số | Optimizer được phép chỉnh mọi trọng số (attention, MLP, linear…) | Rất tốn kém vì LLM có hàng tỷ tham số |
| **PEFT** (Parameter-efficient fine-tuning) | Chỉ cập nhật một phần nhỏ tham số | Phải chọn kỹ thuật phù hợp |

![Các kỹ thuật PEFT](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/04-18m48s.jpg)

Các kỹ thuật PEFT:

1. **Adapters:** chèn một module nhỏ có thể huấn luyện vào trong mỗi layer Transformer.
2. **LoRA:** thêm ma trận hạng thấp (low-rank) vào các linear layer.
3. **Prompt tuning:** học thêm các embedding (token ảo) thay vì chèn mạng con.
4. **Activation scalers:** thêm ba vector co giãn cho mỗi layer.
5. **Bias-only:** chỉ fine-tune các bias có sẵn, không thêm tham số mới.
6. **Sparse weight deltas:** học một mặt nạ thưa (sparse mask) cho phần chênh lệch trọng số, đặt lên trên trọng số đã đóng băng.

Hai kỹ thuật phổ biến nhất là **adapters** và **LoRA**.

### 2.1. Adapters

![Adapters: đóng băng model gốc, chỉ huấn luyện các layer mới (màu đỏ)](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/05-10m40s.jpg)

- **Đóng băng** (freeze) toàn bộ trọng số của LLM gốc, tức là optimizer không được cập nhật chúng (màu xám).
- **Chèn** thêm các layer mới có thể huấn luyện (màu đỏ) vào mỗi block, sau attention và MLP.
- Chỉ các adapter được học. Trọng số gốc giữ nguyên.

![Paper "Parameter-Efficient Transfer Learning for NLP" (2019)](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/06-10m16s.jpg)

Paper gốc: *Parameter-Efficient Transfer Learning for NLP* (2019). Mỗi adapter là một bottleneck nhỏ (feedforward chiếu xuống, hàm phi tuyến, feedforward chiếu lên) có skip-connection.

### 2.2. LoRA

![LoRA: thêm nhánh B·A song song với trọng số W đã đóng băng](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/07-12m16s.jpg)

Một linear layer biến input `x` thành output bằng ma trận trọng số `W` kích thước `d_out × d_in`. LoRA làm như sau:

- Giữ nguyên `W` (đóng băng). Nhánh chính vẫn cho ra `Wx`.
- Thêm một nhánh song song gồm **hai ma trận hạng thấp A và B**. Nhánh này cho ra `BAx`, có cùng shape với `Wx`.
- Output cuối cùng là `Wx + BAx`. Chỉ A và B được học.
- LoRA áp dụng cho **tất cả linear layer** trong model.

Paper gốc: *LoRA: Low-Rank Adaptation of Large Language Models*. LoRA có ưu điểm so với adapters, ví dụ inference nhanh hơn.

### 2.3. Demo: LoRA với thư viện PEFT của Hugging Face

![Thư viện huggingface/peft](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/08-13m36s.jpg)

Thư viện [huggingface/peft](https://github.com/huggingface/peft) bọc một model sẵn có, chèn các layer mới và chỉ huấn luyện những layer đó.

![Cấu trúc Qwen2.5-3B-Instruct](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/09-15m04s.jpg)

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, TaskType, get_peft_model, PeftModel

device = "cpu"
model_id = "Qwen/Qwen2.5-3B-Instruct"   # model đã post-train, 3 tỷ tham số
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id, device_map=device)

print(model)   # embed_tokens, 36 layer decoder (self_attn, mlp...), lm_head
print(sum(p.numel() for p in model.parameters()))   # 3085938688, đúng là khoảng 3 tỷ
```

![Áp dụng LoRA: chỉ 0,12% tham số được huấn luyện](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/10-17m36s.jpg)

```python
peft_config = LoraConfig(
    r=16,                 # hạng của ma trận A, B
    lora_alpha=32,
    task_type=TaskType.CAUSAL_LM,
)
model = get_peft_model(model, peft_config)
model.print_trainable_parameters()
# trainable params: 3,686,400 || all params: 3,089,625,088 || trainable%: 0.1193

# Huấn luyện trên dataset của bạn, rồi lưu lại
model.save_pretrained("qwen2.5-3b-lora")
```

- Tổng tham số tăng nhẹ (3.085.938.688 lên 3.089.625.088) vì có thêm các layer LoRA.
- Chỉ **khoảng 3,7 triệu tham số (0,12%)** cần huấn luyện. Đó là lý do PEFT hiệu quả hơn nhiều.

Khi inference, tải adapter LoRA lên trên model gốc:

```python
model = PeftModel.from_pretrained(model, "qwen2.5-3b-lora")
inputs = tokenizer("What is the refund policy?", return_tensors="pt")
outputs = model.generate(**inputs.to(device), max_new_tokens=50)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

---

## 3. Cách 2: Prompt engineering

**Prompt engineering** là cách soạn prompt để lấy được output mong muốn từ LLM. Thay vì đưa thẳng câu hỏi của người dùng vào LLM, ta chèn một bước "prompt engineering" ở giữa: nhận câu hỏi, sửa đổi hoặc bổ sung, rồi đưa prompt mới vào LLM.

![Các kỹ thuật prompt engineering](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/11-39m20s.jpg)

Các kỹ thuật chính: **few-shot**, **zero-shot**, **chain-of-thought (CoT)**, **role-specific**, **user-context**, và các phương pháp tối ưu prompt tự động (algorithmic prompt optimization, ví dụ DSPy).

### 3.1. Few-shot prompting: đưa ví dụ vào prompt

Giảng viên demo trên [Hyperbolic](https://app.hyperbolic.ai) với **Llama 3.1 405B BASE**, một base model chỉ biết viết tiếp văn bản. Hỏi "How can I learn machine learning?" thì model trả lời lạc đề ("Vài năm trước tôi cũng tự hỏi điều này, khi bắt đầu học PhD…") hoặc hỏi thêm câu khác.

![Few-shot trên base model: định dạng Q/A](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/12-25m20s.jpg)

Few-shot đưa vài cặp hỏi đáp mẫu vào prompt, rồi đặt câu hỏi thật ở cuối:

```text
Q: What is a good place to eat? A: Berkeley has lots of good restaurants.
Q: What is the process of leasing a car? A: You go to a dealership and talk with a salesman.
Q: What is the capital of France? A: Paris.
Q: How can I learn ML? A:
```

Model trả lời "Take the class." theo đúng định dạng. Câu trả lời ngắn và không hữu ích lắm vì các ví dụ mẫu cũng ngắn như vậy. Điểm quan trọng là **ngay cả base model cũng trả lời được câu hỏi** khi có few-shot.

![Few-shot trên model đã post-train: ép định dạng câu trả lời](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/13-27m44s.jpg)

Với model đã post-train (Llama 3.1 405B Instruct), hỏi "John has 4 books and buys 3 more. How many books does he have?" thì model trả lời dài: "Easy one! John has 4 books initially… John now has 7 books!". Nếu muốn chỉ có đáp số, hãy đưa một ví dụ:

```text
Q: If you have 3 apples and get 2 more, how many apples do you have? A: 5
Q: John has 4 books and buys 3 more. How many books does he have? A:
```

Model trả lời đúng `7`, theo đúng định dạng mẫu.

### 3.2. Zero-shot prompting: không cần ví dụ

![Zero-shot prompting](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/14-31m12s.jpg)

Zero-shot không đưa ví dụ nào, mà dùng chỉ dẫn hoặc gợi ý định dạng để dẫn dắt model.

- Với base model, chỉ cần viết `Q: How can I learn ML? A:` là model bắt đầu trả lời: "You can learn ML by reading books, watching videos, taking online courses, or attending boot camps."
- Ép output có cấu trúc. Thay vì viết *"Extract the candidate's years of experience from this resume."*, hãy viết *"Return only JSON like `{"years_experience": <number>}` for the resume."*. Khi đó output đúng định dạng mong muốn.

Zero-shot được dùng rất nhiều.

### 3.3. Chain-of-thought (CoT)

CoT là kỹ thuật prompt nổi tiếng nhất, và sau này là nền móng cho **thinking model** (sẽ học ở các tuần sau).

![Paper Chain-of-Thought: standard prompting và CoT prompting](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/15-34m32s.jpg)

Paper *Chain-of-Thought Prompting* (Google Brain, tháng 1/2022):

- **Standard prompting** (few-shot thường): ví dụ mẫu chỉ có đáp số ("The answer is 11."). Với câu "Căng tin có 23 quả táo, dùng 20 quả nấu bữa trưa, mua thêm 6 quả, hỏi còn bao nhiêu?", model trả lời **27**, sai. Nó không có "thời gian" suy nghĩ mà ném ra luôn một con số.
- **CoT prompting:** ví dụ mẫu có cả lập luận từng bước ("Roger có 5 quả bóng. 2 hộp, mỗi hộp 3 quả là 6 quả. 5 + 6 = 11. Đáp án là 11."). Model làm theo: "Ban đầu có 23 quả, dùng 20 còn 3, mua thêm 6 thành 3 + 6 = 9. Đáp án là **9**."

![Tỷ lệ giải đúng GSM8K tăng từ 18% lên 57%](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/16-35m20s.jpg)

Trên bộ đề toán GSM8K, PaLM 540B với standard prompting giải đúng **18%**. Chỉ đổi sang CoT prompting, model y hệt, không huấn luyện gì thêm, tỷ lệ tăng lên **57%**.

![Zero-shot CoT: chỉ cần thêm "Let's think step by step."](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/17-37m44s.jpg)

![Paper "Large Language Models are Zero-Shot Reasoners"](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/18-38m24s.jpg)

Sau đó (tháng 5/2022, arXiv 2205.11916), paper *Large Language Models are Zero-Shot Reasoners* đề xuất **zero-shot CoT**: không cần ví dụ mẫu, chỉ cần thêm câu **"Let's think step by step."** vào cuối prompt. Model sẽ tự chia bài toán thành các bước nhỏ và giải đúng hơn hẳn.

| Kiểu | Ví dụ mẫu | Lập luận |
|---|---|---|
| Few-shot | Có | Không |
| Few-shot CoT | Có, kèm lập luận | Có |
| Zero-shot | Không | Không |
| **Zero-shot CoT** | Không, chỉ thêm "Let's think step by step." | Có |

Tài liệu tham khảo thêm: [Prompt Engineering Guide](https://www.promptingguide.ai) (meta prompting, prompt chaining, tree of thoughts…).

### 3.4. Role-specific prompting, system prompt và user prompt

**Role-specific prompting:** gán vai trò cho LLM, ví dụ *"You are an expert tax advisor."* đặt trước câu hỏi. Thay đổi đơn giản này giúp LLM trả lời tốt hơn nhiều.

Prompt cuối cùng đưa vào LLM thường gồm hai phần:

- **System prompt:** chỉ dẫn ẩn, là kết quả của mọi công sức prompt engineering (vai trò, chỉ dẫn, ví dụ few-shot, yêu cầu CoT…).
- **User prompt:** câu người dùng gõ.

ChatGPT, các chatbot lớn và Hyperbolic đều có ô để nhập system prompt. Mỗi câu hỏi của người dùng sẽ được ghép với system prompt trước khi đưa vào LLM.

### 3.5. Dùng prompt engineering cho chatbot và giới hạn của nó

![Prompt engineering cho chatbot: nhét tài liệu vào prompt](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/19-45m36s.jpg)

Cách làm: ghép câu hỏi với chỉ dẫn và toàn bộ tài liệu nội bộ.

```text
Read the following documents and respond to the question.
[text from document 1]
[text from document 2]
...
[text from document N]
Question: What is the refund policy?
```

LLM không cần bịa nữa, vì câu trả lời nằm sẵn trong tài liệu.

**Giới hạn lớn:** công ty lớn có hàng nghìn đến hàng triệu trang tài liệu. Nhét hết vào prompt thì rất tốn kém, và thường là **không thể**, vì mỗi LLM có **context window** (số token tối đa của input). Prompt engineering chỉ ổn khi có vài tài liệu. Đó là lý do cần đến RAG.

---

## 4. Cách 3: RAG — tổng quan

![RAG: Retrieval chọn tài liệu liên quan, Generation trả lời](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/20-50m24s.jpg)

**RAG (Retrieval-Augmented Generation)** thêm một thành phần **Retrieval** đứng trước LLM:

1. **Retrieval:** nhìn vào câu hỏi và kho tài liệu, rồi chỉ lấy ra những đoạn liên quan (`retrieved 1`, `retrieved 2`, …, `retrieved k`).
2. **Generation:** LLM nhận câu hỏi cùng các đoạn đã lấy, rồi sinh câu trả lời.

Nhờ chỉ đưa vào phần liên quan, prompt không vượt quá context window.

![Retrieval là bài toán tìm kiếm, gồm hai bước](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/21-52m24s.jpg)

**Retrieval là bài toán tìm kiếm**, gồm hai bước:

1. **Xây dựng index có thể tìm kiếm** từ tài liệu. Đây là bước tiền xử lý, làm offline.
2. **Tìm kiếm trong index** lúc runtime, khi có câu hỏi.

---

## 5. Retrieval bước 1: xây dựng index

![Từ kho tài liệu đến index](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/22-53m28s.jpg)

Từ kho tài liệu (PDF, ảnh, HTML…) đến index có ba bước: **document parsing**, **document chunking** và **indexing**.

### 5.1. Document parsing

![Document parsing: phát hiện layout, trích text, tạo output có cấu trúc](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/23-55m28s.jpg)

LLM không đọc được PDF, nó cần chuỗi text. Document parsing chuyển tài liệu thành nội dung text có cấu trúc. Có hai hướng: **rule-based** (ít dùng) và **AI-based** (phổ biến hiện nay). Quy trình gồm:

1. **Layout detection:** xác định đâu là tiêu đề, đoạn text, hình, bảng, chú thích hình.
2. **Text extraction:** dùng OCR hoặc model AI để trích text trong từng vùng.
3. **Structured output:** ghép lại thành các khối text. Với ảnh thì lưu toạ độ để index riêng.

![LayoutParser: phát hiện vùng text, tiêu đề, hình, bảng](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/24-58m00s.jpg)

![Docling: chuyển nhiều định dạng tài liệu về một dạng thống nhất](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/25-57m12s.jpg)

Thư viện phổ biến:

- [**Docling**](https://github.com/docling-project/docling): parse tự động nhiều định dạng (PDF, DOCX, XLSX, HTML, ảnh…) về một dạng thống nhất.
- [**LayoutParser**](https://github.com/Layout-Parser/layout-parser): bộ công cụ deep learning để phân tích ảnh tài liệu. Dùng được cho paper, tạp chí scan, website, tài liệu lịch sử.

Không cần tự cài đặt, chỉ vài dòng code là có output có cấu trúc.

### 5.2. Document chunking

![Lý do và lợi ích của chunking](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/26-65m28s.jpg)

Nếu lấy cả một cuốn sách hay báo cáo làm kết quả tìm kiếm thì **quá rộng**, và có thể **vượt context window** (ví dụ 128K). Chunking chia tài liệu thành các mảnh nhỏ dễ quản lý gọi là **chunk**. Lợi ích:

- Xử lý được tài liệu có độ dài không đồng đều.
- Tăng độ chính xác: tìm đúng đoạn nhỏ liên quan đến câu hỏi.
- Vượt qua giới hạn context của LLM.
- Tiết kiệm tài nguyên tính toán, vì không đưa vào phần không liên quan.

![Ba phương pháp chunking](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/27-62m40s.jpg)

| Phương pháp | Cách làm | Nhược điểm hoặc ưu điểm |
|---|---|---|
| Theo độ dài | Cắt khi đủ số ký tự quy định | Có thể cắt giữa câu |
| Theo regex | Cắt theo dấu câu (`.`, `?`…) | Không hiểu ngữ nghĩa, các câu cùng chủ đề có thể bị tách |
| **Splitter chuyên dụng** (HTML, Markdown) | Cắt theo ranh giới phần tử: heading, list, code block | Hữu ích cho tài liệu có cấu trúc như PDF, HTML |

![Ví dụ text splitter của LangChain với chunk_size=35, chunk_overlap=10](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/28-64m24s.jpg)

Thư viện phổ biến: [**Text Splitters của LangChain**](https://python.langchain.com/docs/concepts/text_splitters/). Các siêu tham số chính:

- `chunk_size`: kích thước mong muốn của mỗi chunk (ví dụ 35 ký tự).
- `chunk_overlap`: số ký tự hai chunk liền nhau dùng chung (ví dụ 10), để tránh cắt ở chỗ không hợp lý.
- `separator`: ký tự dùng để tách.

### 5.3. Indexing

Indexing là lưu các chunk vào một cấu trúc dữ liệu dễ tìm kiếm. Có nhiều kiểu: **keyword**, **full-text**, **knowledge graph** và **vector**. Khoảng 90–95% trường hợp thực tế dùng **vector-based**.

![Index dạng text (keyword, full-text) với Elasticsearch](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/29-68m40s.jpg)

**Text-based (keyword, full-text):** khớp một phần hoặc khớp chính xác từ khoá với nội dung tài liệu, ví dụ dùng Elasticsearch với inverted index. **Nhanh và đơn giản**, nhưng **không hiểu nghĩa** của câu hỏi. Dùng từ đồng nghĩa là không tìm thấy.

![Embedding model và Word2Vec](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/30-70m24s.jpg)

**Vector-based:** dùng một **embedding model** đã huấn luyện sẵn để biến mỗi chunk thành một vector.

- **Embedding model** là model AI biến text (hoặc ảnh, video) thành vector trong không gian nhiều chiều, gọi là embedding space. Text có nghĩa gần nhau thì vector nằm gần nhau.
- Ý tưởng này nổi lên từ **Word2Vec**. Ví dụ, hướng đi từ "woman" đến "man" giống hướng đi từ "queen" đến "king".
- Kết quả là một bảng: mỗi chunk text ứng với một vector.

![Một số embedding model và số chiều của vector](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/31-73m20s.jpg)

| Model | Số chiều | License |
|---|---|---|
| OpenAI text-embedding-3-large | 3072 | Chỉ dùng qua API |
| OpenAI text-embedding-3-small | 1536 | Chỉ dùng qua API |
| Gemini text-embedding-004 | 768 | Chỉ dùng qua API |
| Jina Embeddings v3 | 1024 | cc-by-nc-4.0 |
| Cohere Embed v3 | 1024 | Chỉ dùng qua API |
| voyage-3-large | 2048 | Chỉ dùng qua API |
| Stella 400M / 1.5B v5 | 1024 | MIT |
| ModernBERT Embed Base / Large | 768 / 1024 | Apache 2 |

Lấy embedding bằng OpenAI ([tài liệu](https://platform.openai.com/docs/guides/embeddings)):

```python
from openai import OpenAI
client = OpenAI()
emb = client.embeddings.create(model="text-embedding-3-small", input="Your text string goes here")
vector = emb.data[0].embedding   # list số thực
```

### 5.4. Index cho hình ảnh

PDF và HTML thường có biểu đồ, hình minh hoạ. Có hai cách để index ảnh.

![CLIP: huấn luyện đối chiếu (contrastive) text encoder và image encoder](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/32-76m00s.jpg)

**Cách 1: image embedding model có không gian embedding chung với text**, ví dụ [**CLIP**](https://github.com/openai/CLIP) của OpenAI.

- CLIP có hai encoder là text encoder và image encoder, được huấn luyện cùng lúc trên các cặp ảnh và caption bằng **contrastive pre-training**.
- Text và ảnh có nghĩa giống nhau sẽ có vector nằm gần nhau trong **cùng một không gian**.
- **Quan trọng:** phải dùng **text encoder của chính CLIP** để index các chunk text. Nếu dùng hai model khác nhau thì vector text và vector ảnh không liên quan gì đến nhau.

![Cách 2: dùng model sinh caption cho ảnh rồi embed caption](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/33-78m08s.jpg)

**Cách 2: image captioning model.** Model mô tả ảnh bằng chữ (ví dụ "The image shows a cat sitting on a cluttered office desk…"), rồi embed caption đó bằng text embedding model bất kỳ.

![Kết quả cuối cùng: hai index, một cho ảnh và một cho text](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/34-79m12s.jpg)

Dù chọn cách nào, cuối cùng ta có **hai index** (ảnh và text). Về bản chất, đó là các bảng `chunk_id → vector`.

---

## 6. Retrieval bước 2: tìm kiếm lúc runtime

![Pipeline tìm kiếm: text encoder, nearest neighbor search, các chunk liên quan](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/35-82m24s.jpg)

1. Dùng **chính text encoder** đã dùng lúc index để biến câu hỏi ("What is your refund policy?") thành vector.
2. Tìm các vector **gần nhất** với vector câu hỏi trong index (**nearest neighbor search**). Độ đo khoảng cách hay dùng là Euclidean hoặc **cosine** (phổ biến).
3. Trả về các chunk gốc tương ứng, ví dụ "Our refund policy: To return or replace an item…", "After 30 days, you may get a store credit…".

### 6.1. Exact và approximate nearest neighbor

![Nearest neighbor search: tìm k điểm gần E_q nhất](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/36-84m56s.jpg)

Cho nhiều điểm trong không gian nhiều chiều và điểm truy vấn `E_q`, ta cần tìm **k điểm gần nhất** (ví dụ k = 3).

- **Exact nearest neighbor:** so sánh với mọi điểm, đảm bảo đúng top-k. **Quá tốn kém** khi có hàng triệu đến hàng tỷ chunk.
- **Approximate nearest neighbor (ANN):** chấp nhận kết quả "đủ gần" thay vì chính xác tuyệt đối, đổi lại nhanh hơn rất nhiều.

### 6.2. Ba nhóm thuật toán ANN

![Clustering-based ANN](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/37-86m24s.jpg)

**Clustering-based:** gom các điểm thành cụm, mỗi cụm có một điểm đại diện (thường là tâm cụm). Khi có truy vấn, trước hết tìm cụm chứa nó, rồi chỉ tìm trong cụm đó. Có thể bỏ sót điểm gần hơn ở cụm bên cạnh, nhưng trong thực tế độ chính xác hy sinh này chấp nhận được.

![Tree-based ANN](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/38-88m24s.jpg)

**Tree-based:** chia không gian thành các vùng con theo cấu trúc cây, mỗi lá là một vùng. Khi có truy vấn, đi theo cây xuống lá rồi tìm trong vùng đó.

![Locality sensitive hashing](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/39-89m28s.jpg)

**Locality sensitive hashing (LSH):** dùng hàm băm đặc biệt sao cho hai input giống nhau sẽ cho kết quả băm giống nhau, tức là rơi vào cùng bucket. Tiền xử lý bằng cách băm mọi điểm vào bucket. Khi có truy vấn, băm nó rồi chỉ tìm trong bucket tương ứng.

Ngoài ra còn nhóm **graph-based** (bài giảng không đi sâu). Mọi nhóm đều chung ý tưởng: tổ chức trước các điểm để lúc truy vấn chỉ phải tìm trong một phần nhỏ.

![Toàn bộ luồng retrieval: tìm cụm (inter-cluster) rồi tìm trong cụm (intra-cluster)](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/40-91m28s.jpg)

![Thư viện Faiss của Meta](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/41-92m32s.jpg)

Không cần tự cài đặt ANN. Có sẵn [**Faiss**](https://github.com/facebookresearch/faiss) (Meta), thư viện tìm kiếm tương đồng và phân cụm vector dày đặc, viết bằng C++ có wrapper Python và chạy được trên GPU. Google có **ScaNN**.

---

## 7. Generation

![Generation = prompt engineering + LLM](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/42-97m52s.jpg)

Cốt lõi của generation là một **LLM đa dụng**: các chunk đã lấy được ghép với câu hỏi thành prompt rồi đưa vào LLM. Bản nâng cao **kết hợp với prompt engineering**: các chunk và câu hỏi đi qua bước prompt engineering (thêm vai trò, CoT…) trước khi vào LLM.

![Mẫu prompt kết hợp nhiều kỹ thuật](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/43-96m40s.jpg)

Mẫu prompt kết hợp nhiều kỹ thuật:

| Phần trong prompt | Kỹ thuật |
|---|---|
| `User's initial query: [INITIAL_QUERY]` | Câu hỏi gốc |
| `Context from the search: [CONTEXT]` | Retrieved context |
| `You are a helpful search assistant who answers [company name] internal questions.` | Role-specific |
| Hướng dẫn cách trích dẫn: `"Ice is less dense than water[1][2]."` | Few-shot |
| `If there is a reasoning process…, think step by step and put your steps in bullet points.` | CoT |
| `Write in this language: [LANGUAGE]`, `User profile`, `Location`, `Current date` | User-context |

### RAFT: fine-tune LLM để bỏ qua tài liệu không liên quan

![RAFT: huấn luyện LLM phân biệt tài liệu liên quan và gây nhiễu](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/44-99m04s.jpg)

LLM đa dụng tin tất cả các chunk được đưa vào. Nếu retrieval kém (embedding model chưa tốt) và trả về đoạn không liên quan, LLM có thể trả lời sai.

**RAFT (Retrieval-Augmented Fine-Tuning, 2024)** kết hợp cả ba kỹ thuật: gán nhãn tài liệu liên quan và tài liệu gây nhiễu, rồi fine-tune LLM để nó **dựa vào tài liệu liên quan và bỏ qua tài liệu nhiễu** khi sinh câu trả lời.

---

## 8. Đánh giá hệ thống RAG

RAG có nhiều thành phần, nên không có một độ đo duy nhất. Có ba yếu tố cần nhìn: **query** (câu hỏi), **context** (phần lấy được) và **result** (câu trả lời). Mỗi khía cạnh đánh giá xét quan hệ giữa hai trong ba yếu tố này.

![Context relevance](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/45-102m32s.jpg)

**Context relevance (query với context):** retrieval có chọn đúng tài liệu liên quan đến câu hỏi không. Đây là bài toán xếp hạng, nên dùng các độ đo ranking: **Hit rate**, **MRR** (Mean Reciprocal Rank), **NDCG** (Normalized Discounted Cumulative Gain), **Precision@k**.

![Faithfulness](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/46-104m08s.jpg)

**Faithfulness (context với result):** câu trả lời có đúng với context đã cung cấp không, hay là bịa. Ví dụ, context nói Marie Curie đoạt Nobel cả Vật lý lẫn Hoá học mà câu trả lời chỉ nói Vật lý thì faithfulness thấp. Khía cạnh này khó và chủ quan, cần **đánh giá bởi con người**, **công cụ fact-checking** hoặc **kiểm tra tính nhất quán**.

![Answer correctness](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/47-105m04s.jpg)

**Answer correctness (query với result):** câu trả lời có đúng và đầy đủ so với câu hỏi không, so với đáp án chuẩn. Ví dụ, "Tháp Eiffel hoàn thành năm 1889 ở Paris" là đúng, còn "… ở London" là sai. Dùng các độ đo của hệ sinh văn bản: **BLEU**, **ROUGE**, **METEOR**.

---

## 9. Thiết kế tổng thể

![Thiết kế tổng thể của hệ thống RAG](tai-lieu/02-1-ly-thuyet-finetune-prompt-rag/slides/48-109m20s.jpg)

**Indexing (làm một lần, offline):** kho tài liệu → parsing và chunking → text encoder và image encoder → index text và index ảnh.

**Mỗi câu hỏi của người dùng (online):**

1. **Safety filtering đầu vào** (input guardrails): từ chối yêu cầu không an toàn.
2. **Query rewrite/expansion:** sửa câu hỏi mơ hồ, sai ngữ pháp hoặc thiếu dấu câu.
3. **Retrieval:** text encoder biến câu hỏi thành vector, rồi nearest neighbor search (thường là ANN) lấy các chunk text và ảnh liên quan.
4. **Generation:** prompt engineering (role, few-shot, CoT…) cộng retrieved content, đưa vào LLM. LLM có thể là model đa dụng hoặc đã fine-tune bằng RAFT.
5. **Safety filtering đầu ra** (output guardrails): chặn câu trả lời không an toàn hoặc thiên lệch.

**Ưu điểm của RAG:** khi có tài liệu mới, chỉ cần index thêm là hệ thống dùng được ngay, không cần huấn luyện lại. Thêm hoặc bớt tài liệu rất dễ. Có thể mở rộng sang dữ liệu trực tiếp bằng cách tìm kiếm web (học ở tuần 3 về tool calling).

---

## 10. Tóm tắt nhanh

- **Bài toán:** LLM đa dụng không biết dữ liệu riêng của công ty và sẽ hallucinate. Cần adapt nó bằng tài liệu nội bộ.
- **Fine-tuning:** huấn luyện tiếp trên tài liệu. Cập nhật toàn bộ tham số thì rất tốn kém, nên dùng **PEFT**. **Adapters** chèn module nhỏ vào mỗi block. **LoRA** thêm nhánh `BAx` song song với `Wx` ở mọi linear layer. Với Qwen2.5-3B, LoRA r=16 chỉ cần huấn luyện **0,12%** tham số.
- **Prompt engineering:** **few-shot** (đưa ví dụ), **zero-shot** (chỉ dẫn, ép JSON), **CoT** (lập luận từng bước, GSM8K tăng từ 18% lên 57%), **zero-shot CoT** ("Let's think step by step."), **role-specific**. Phần chỉ dẫn nằm trong system prompt, câu hỏi nằm trong user prompt. Nhét hết tài liệu vào prompt sẽ vượt **context window**.
- **RAG = Retrieval + Generation.** Retrieval là bài toán tìm kiếm.
- **Xây index:** parsing (Docling, LayoutParser) → chunking (LangChain splitter, `chunk_size`, `chunk_overlap`) → embedding (OpenAI text-embedding-3, CLIP cho ảnh, hoặc sinh caption cho ảnh rồi embed).
- **Tìm kiếm:** embed câu hỏi bằng cùng encoder → nearest neighbor theo cosine → dùng **ANN** (clustering, tree, LSH) cho quy mô lớn → thư viện Faiss hoặc ScaNN.
- **Generation:** prompt engineering + LLM. **RAFT** fine-tune LLM để bỏ qua tài liệu gây nhiễu.
- **Đánh giá:** context relevance (Hit rate, MRR, NDCG, Precision@k), faithfulness (con người, fact-check), answer correctness (BLEU, ROUGE, METEOR).
- **Hệ thống hoàn chỉnh:** guardrails đầu vào → query expansion → retrieval → generation → guardrails đầu ra.

---

[← Bài trước](01-2-project-llm-playground.md) · [Mục lục](README.md) · [Bài tiếp →](02-2-project-chatbot-rag.md)
