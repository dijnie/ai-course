# Bài 9: Xây dựng hệ thống Deep Research — từ Chain-of-Thought đến agent biết suy luận

[← Bài trước](08-reasoning-model-va-inference-time-scaling.md) · [Mục lục](README.md) · [Bài tiếp →](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md)

Trong bài này các bạn sẽ tự tay cài đặt các kỹ thuật giúp một LLM "suy nghĩ" trước khi trả lời: few-shot và zero-shot chain-of-thought, self-consistency, sequential revision và Tree of Thoughts. Tất cả đều chạy trên một model nhỏ (Llama 3.2 3B) qua Ollama, không thay đổi một tham số nào của model. Sau đó bài sẽ lướt qua cách các lab *huấn luyện* reasoning model (STaR, ORM, PRM), và cuối cùng ghép một reasoning model thật (DeepSeek-R1) với tool tìm kiếm web để có một **deep research agent** tối giản.

Lý thuyết nền nằm ở bài [Week 4: Thinking và Reasoning Models](08-reasoning-model-va-inference-time-scaling.md). Phần agent và LangChain xây tiếp trên [Project 3: Ask-the-Web Agent](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md). Bài này chỉ nhắc lại ngắn gọn những gì cần để các bạn làm được project.

## Mục lục

1. [Mục tiêu](#mục-tiêu)
2. [Chuẩn bị](#chuẩn-bị)
3. [Bức tranh tổng thể: deep research = agent + reasoning LLM](#bức-tranh-tổng-thể-deep-research--agent--reasoning-llm)
4. [Bước 1: Few-shot CoT với Llama 3.2](#bước-1-few-shot-cot-với-llama-32)
5. [Bước 2 (tuỳ chọn): Few-shot CoT trên GPT-2](#bước-2-tuỳ-chọn-few-shot-cot-trên-gpt-2)
6. [Bước 3: Zero-shot CoT](#bước-3-zero-shot-cot)
7. [Bước 4: Self-consistency](#bước-4-self-consistency)
8. [Bước 5: Sequential revision](#bước-5-sequential-revision)
9. [Bước 6: Tree of Thoughts](#bước-6-tree-of-thoughts)
10. [Huấn luyện reasoning model: STaR, ORM và PRM](#huấn-luyện-reasoning-model-star-orm-và-prm)
11. [Bước 7: Deep research agent với DeepSeek-R1](#bước-7-deep-research-agent-với-deepseek-r1)
12. [Bước 8 (tuỳ chọn): Multi-agent deep research](#bước-8-tuỳ-chọn-multi-agent-deep-research)
13. [Chọn kỹ thuật nào cho từng bài toán](#chọn-kỹ-thuật-nào-cho-từng-bài-toán)
14. [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
15. [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
16. [Tài liệu đọc thêm](#tài-liệu-đọc-thêm)
17. [Tóm tắt](#tóm-tắt)

---

## Mục tiêu

Sau bài này, các bạn sẽ:

- Cài đặt được các phương pháp inference-time scaling phổ biến: **zero-shot / few-shot CoT, self-consistency, sequential revision, Tree of Thoughts**.
- Hiểu bằng trực giác cách **huấn luyện** một model có khả năng reasoning theo hướng **STaR** và reward model (ORM/PRM).
- Xây một **deep research agent** tối giản kết hợp reasoning từng bước với tìm kiếm web trực tiếp.
- Biết hướng mở rộng deep research thành hệ **multi-agent**.
- Biết chọn kỹ thuật nào cho loại câu hỏi nào, và khi nào nên thêm độ phức tạp.

Notebook đi theo lộ trình: (1) cài đặt môi trường; (2) inference-time scaling: few-shot và zero-shot CoT, self-consistency, sequential revision, Tree of Thoughts; (3) STaR cho việc huấn luyện model reasoning; (4) deep research agent; (5) tuỳ chọn: multi-agent deep research.

---

## Chuẩn bị

### Môi trường conda

Tạo file `environment.yaml`:

```yaml
name: deep_research
channels:
  - defaults
dependencies:
  - python=3.11
  - pip:
      - torch==2.9.0
      - transformers==4.57.1
      - ollama-python==0.1.2
      - ddgs==9.4.0
      - langchain-openai==0.3.27
      - langchain-community==0.3.27
      - openai==1.86.0
      - langchain==0.3.26
      - jupyter==1.1.1
      - ipykernel==6.29.5
```

So với Project 3, môi trường này có thêm `torch` và `transformers`, dùng để chạy GPT-2 ở Bước 2. Tạo môi trường và đăng ký kernel cho Jupyter giống Project 3:

```bash
conda env create -f environment.yaml && conda activate deep_research
python -m ipykernel install --user --name=deep_research --display-name "deep_research"
```

Sau đó chọn kernel `deep_research` trong menu Kernel → Change Kernel của Jupyter hoặc VS Code.

Chạy `pip show ddgs` để chắc chắn các bạn đang có bản `9.4.0`:

```text
Name: ddgs
Version: 9.4.0
Summary: Dux Distributed Global Search. A metasearch library that aggregates results from diverse web search services.
...
Requires: click, lxml, primp
```

Nếu các bạn còn một môi trường `deep_research` cũ đã lỗi thời, hãy tạo lại môi trường mới thay vì vá dần.

### Ollama và model

```bash
ollama serve                 # chạy trong một terminal riêng
ollama pull llama3.2:3b
ollama pull deepseek-r1:8b
# Additional small reasoning models to compare
# ollama pull qwen2.5:3b-instruct
# ollama pull phi4-mini
```

- **Bước 1–6** (inference-time scaling) dùng `llama3.2:3b`.
- **Bước 7–8** (deep research) chuyển sang `deepseek-r1:8b`.
- `ollama pull` tải model về máy để chạy local, không cần gọi API.
- Trên [thư viện Ollama](https://ollama.com/library), chọn bộ lọc **Thinking** để xem các thinking model. Nhiều model có nhãn **Tools** cũng là thinking model.

---

## Bức tranh tổng thể: deep research = agent + reasoning LLM

Một hệ thống deep research đơn giản chỉ là **một agent cộng một reasoning LLM**. Ở Project 3, agent là một LLM đặt trong vòng lặp và có quyền dùng tool. Deep research vẫn là hệ thống đó, khác ở chỗ LLM là một **thinking model**: thay vì sinh token và gọi tool ngay, nó **suy nghĩ trước**, và trong lúc suy nghĩ sẽ tìm ra nên gọi tool nào, với truy vấn gì, và dùng output của tool ra sao. OpenAI, Anthropic, Grok, Gemini đều có tính năng deep research; project này xây một phiên bản đơn giản của nó.

Có hai cách để có một model "biết suy nghĩ":

- **Inference-time scaling** (Bước 1–6): bắt đầu từ một **base LLM**. "Base" ở đây nghĩa là model đã instruction fine-tune (một chat model) nhưng **không phải thinking model**: đưa prompt vào là nó sinh ngay câu trả lời. Ta **không đổi tham số** của model, chỉ viết một **lớp bọc** (wrapper) bằng prompting và thuật toán search để đẩy hành vi của model về hướng "suy nghĩ", đổi lại là tốn thêm compute lúc sinh.
- **Training-time** (phần STaR, ORM, PRM): bắt đầu từ base model rồi **cập nhật tham số** để nó thành thinking model, như DeepSeek-R1.

Hai khái niệm prompting các bạn sẽ dùng xuyên suốt:

- **Chain-of-thought (CoT) prompting:** cho model thấy trong prompt một lập luận trông như thế nào. Vì mẫu đó nằm trong context, model sẽ sinh token theo kiểu tương tự.
- **Few-shot CoT** đưa vài ví dụ có lập luận vào context. **Zero-shot CoT** không có ví dụ, chỉ bảo model "think step by step".

---

## Bước 1: Few-shot CoT với Llama 3.2

### Viết ví dụ và câu hỏi

Ta dùng client của thư viện `openai` nhưng trỏ vào server Ollama trên máy, rồi viết hai ví dụ có lập luận ngắn:

```python
# Step 1: Write a few examples showing reasoning steps
# Step 2: Write your new question
# Step 3: Concatenate examples + new question into a single prompt
# Step 4: Call your Ollama or OpenAI client to get a response from llama3.2:3b  # e.g., client.chat.completions.create(...)
# Step 5: Print the final answer

from openai import OpenAI

client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")

few_shot_examples = """Q: If it is 3 PM in London (UTC+0), what time is it in New York (UTC-5)?
A: London is 5 hours ahead, so we subtract 5. The final answer is 10 AM.

Q: A tank holds 60 L of water. It leaks 3 L per hour and is filled at 5 L per hour. How much water after 4 h?
A: Net fill = 5-3 = 2 L/h. 2x4 = 8 L. The final answer is 68 L.
"""

question = "A rectangle has perimeter 40 cm and width 5 cm. What is its length?"
```

Vài điểm cần để ý:

- Ví dụ cố ý dùng **câu hỏi toán**, vì đây là lĩnh vực reasoning model tỏa sáng: bước trước giúp đi đến bước sau. Reasoning model ban đầu cũng phát triển từ toán.
- Hai ba ví dụ thường là đủ cho few-shot CoT.
- Cả hai ví dụ đều kết thúc bằng **"The final answer is"**, nên model rất có thể sẽ trả lời theo cùng định dạng. Đây là cách mạnh để kiểm soát hành vi và định dạng output.

### Bọc câu hỏi theo định dạng ví dụ và gọi model

Trong thực tế, câu hỏi đến từ người dùng và họ không viết theo dạng `Q: ...`. Vì vậy các bạn cần **bọc câu hỏi** theo đúng định dạng của các ví dụ trước khi ghép vào prompt:

```python
prompt = few_shot_examples + f"Q: {question} \n A: "

MODEL = "llama3.2:3b"

response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": prompt}],
    temperature=0.9,
)
print(response.choices[0].message.content)
```

**Kết quả mong đợi:** model trả lời qua một chuỗi bước lập luận và kết luận chiều dài hình chữ nhật là **15 cm**.

### Llama 3.2 vốn đã "biết" lập luận từng bước

Nếu các bạn bỏ `few_shot_examples` khỏi prompt, giữ nguyên lời gọi model và chạy lại:

```python
prompt = f"Q: {question} \n A: "
```

thì model **vẫn** trả lời từng bước như trước:

```text
To find the length of a rectangle with a given perimeter and width, we can use the formula for the perimeter of a rectangle:

Perimeter = 2(length + width)

Given:
Perimeter = 40 cm
Width = 5 cm

We can plug in these values into the formula:

40 = 2(length + 5)

Divide both sides by 2:

20 = length + 5

Subtract 5 from both sides:
...
```

Lý do là Llama 3.2 đã là model mạnh, rất có thể được huấn luyện trên dữ liệu có chuỗi lập luận. Sức mạnh của few-shot thể hiện rõ hơn với **model yếu hơn** hoặc model không được huấn luyện trên kiểu dữ liệu này (các bạn sẽ thấy ở Bước 2).

### Ép định dạng bằng system prompt

Few-shot còn một công dụng quan trọng ngay cả với model mạnh: **kiểm soát định dạng**. Đổi câu kết của các ví dụ thành `The FINAL ANSWER IS:` (viết hoa) cho nổi bật, rồi thêm một system prompt yêu cầu bám theo định dạng:

```python
few_shot_examples = """Q: If it is 3 PM in London (UTC+0), what time is it in New York (UTC-5)?
A: London is 5 hours ahead, so we subtract 5. The FINAL ANSWER IS: 10 AM.

Q: A tank holds 60 L of water. It leaks 3 L per hour and is filled at 5 L per hour. How much water after 4 h?
A: Net fill = 5-3 = 2 L/h. 2x4 = 8 L. The FINAL ANSWER IS: 68 L.
"""

prompt = few_shot_examples + f"Q: {question} \n A: "

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "Strictly follow the format of the examples provided."},
        {"role": "user", "content": prompt},
    ],
    temperature=0.9,
)
print(response.choices[0].message.content)
```

Kết quả:

```text
Q: A rectangle has perimeter 40 cm and width 5 cm. What is its length?

A: Perimeter of a rectangle = 2(length + width). Since the perimeter is given (40 cm), we can substitute this value in.

40 = 2(length + 5)

Divide both sides by 2:
20 = length + 5

Subtract 5 from both sides:
15 = length

The FINAL ANSWER IS: 15 cm.
```

Model chép lại câu hỏi theo dạng `Q: ... A: ...`, giải từng bước và kết thúc đúng bằng `The FINAL ANSWER IS: 15 cm.`

> **Ý chính:** có trong tay một model tốt mà vẫn kiểm soát được hành vi và định dạng output, đó là điều few-shot CoT mang lại. Định dạng cố định ở cuối câu trả lời cũng là thứ các bạn sẽ cần để parse đáp án ở Bước 4.

---

## Bước 2 (tuỳ chọn): Few-shot CoT trên GPT-2

Bước này không bắt buộc nhưng rất đáng làm. **GPT-2** là model chỉ pre-train: **không** instruction fine-tune, không qua reinforcement learning. Nó giỏi hoàn thành câu từng token, nhưng chắc chắn không phải reasoning model; dữ liệu pre-train có thể chứa một ít đoạn lập luận từng bước, nhưng không có chủ đích. Câu hỏi ta muốn trả lời: riêng few-shot CoT có khơi ra được lập luận có cấu trúc từ một model không phải chat model hay không?

### Load GPT-2

```python
import os
import torch
from transformers import pipeline

# Step 1: Load GPT-2 text-generation from huggingface (https://huggingface.co/docs/transformers/en/model_doc/gpt2)
# Step 2: Write 1-2 few-shot reasoning examples (short, explicit steps + final answer in your own unique format)
# Step 3: Append a new test question after the examples to form one prompt string
# Step 4: Generate 1-3 completions with different decoding settings (e.g., greedy vs. top-k)
# Step 5: Print raw outputs; check if steps are followed and if the final answer is correct

# MPS stuff
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
assert torch.backends.mps.is_available(), "MPS not available on this system"
torch.mps.empty_cache()
device = torch.device("mps")

pipeline = pipeline("text-generation", model="openai-community/gpt2", dtype=torch.float16, device=device)
```

- Phần "MPS stuff" chỉ để chạy nhanh hơn trên accelerator của Mac. Máy khác có thể bỏ qua (và bỏ `device=device`).
- `dtype=torch.float16`: load trọng số ở độ chính xác 16 bit thay vì 32 bit, mỗi tham số tốn ít byte hơn nên hiệu quả hơn.
- In `pipeline` ra các bạn chỉ thấy một object `TextGenerationPipeline`.

Dùng lại `prompt` few-shot (câu kết `The FINAL ANSWER IS`) từ Bước 1.

### Greedy decoding

```python
greedy_out = pipeline(prompt, max_new_tokens=128, do_sample=False, use_cache=False)
print(greedy_out[0]["generated_text"])
```

- `do_sample=False` là **greedy decoding**: mỗi bước chọn token có xác suất cao nhất.
- `use_cache=False` là chi tiết nhỏ; thực tế các bạn có thể bật cache cho nhanh hơn.
- GPT-2 chỉ dự đoán token tiếp theo: nó thấy chuỗi `Q: ... A: ...` và câu hỏi cuối, rồi "viết tiếp". Ta hy vọng phần viết tiếp là câu trả lời.

Kết quả (trên laptop, backend transformers chạy khá chậm, khoảng 27 giây):

```text
The following generation flags are not valid and may be ignored: ['temperature']. Set `TRANSFORMERS_VERBOSITY=info` for more details.
Setting `pad_token_id` to `eos_token_id`:50256 for open-end generation.
...
Q: A rectangle has perimeter 40 cm and width 5 cm. What is its length?
 A:  A rectangle has perimeter 40 cm and width 5 cm.  The FINAL ANSWER IS:  6.5 cm.
Q: A tank holds 60 L of water. It leaks 3 L per hour and is filled at 5 L per hour. How much water after 4 h?
A: Net fill = 5-3 = 2 L/h. 2x4 = 8 L. The FINAL ANSWER IS:  68 L.
Q: A tank holds 60 L of water. It leaks 3 L per hour and is filled at 5 L per hour. How much water after 4 h?
```

Hai dòng cảnh báo đầu vô hại: `temperature` bị bỏ qua vì greedy không lấy mẫu, còn GPT-2 không có pad token nên dùng tạm token kết thúc (ID 50256). `generated_text` chứa cả prompt, nên phần đầu output là hai ví dụ few-shot được in lại (lược bằng `...` ở trên). Phần model tự viết là `The FINAL ANSWER IS: 6.5 cm.`, **sai**, rồi model lặp lại câu hỏi về bể nước. Lặp lại là vấn đề quen thuộc của greedy search; GPT-2 lại nhỏ và được huấn luyện trên ít dữ liệu, nên càng tệ.

### Sampling với top-p

```python
topp_out = pipeline(prompt, max_new_tokens=128, do_sample=True, top_p=0.9, temperature=0.8, use_cache=False)
print(topp_out[0]["generated_text"])
```

Chỉ cần đổi vài cờ là pipeline chuyển sang thuật toán decoding khác: `do_sample=True` kèm `top_p` (hoặc `top_k`), `temperature=0.8` để thêm tính ngẫu nhiên. Các bạn có thể thử chạy vài lần hoặc đổi `top_p=0.5`; kết quả vẫn lộn xộn, có lần còn trộn câu hỏi về nước vào câu hỏi hình chữ nhật.

> **Ý chính:** dù chỉ là model hoàn thành câu và trả lời sai, GPT-2 **vẫn theo định dạng** "The FINAL ANSWER IS" và cố lập luận từng bước cho câu hỏi mới. Điều đó cho thấy chain-of-thought prompting mạnh đến mức nào, kể cả với model yếu.

---

## Bước 3: Zero-shot CoT

![Paper Zero-shot-CoT (arXiv 2205.11916), Figure 1](tai-lieu/09-xay-dung-he-thong-deep-research/slides/12-31m04s.jpg)

*Figure 1 của paper so sánh few-shot, few-shot-CoT, zero-shot và zero-shot-CoT: chỉ các cách có lập luận trả lời đúng câu hỏi về bóng golf.*

Zero-shot CoT không cần ví dụ. Paper *Large Language Models are Zero-Shot Reasoners* (arXiv 2205.11916) cho thấy chỉ cần thêm câu **"Let's think step by step."** là chất lượng câu trả lời cải thiện nhiều.

```python
from openai import OpenAI

# Step 1: Write the question and a zero-shot CoT cue (e.g., "Let's think step by step.")
# Step 2: Build a single prompt string that includes brief role guidance plus the question
# Step 3: Call your Ollama or OpenAI client to get a response from llama3.2:3b  # e.g., client.chat.completions.create(...)
# Step 4: Print the chain and the final answer

client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")

question = "Why do we use neural networks to build LLMs?"

prompt = f"You are a knowledgeable tutor. Answer the question. Question: {question} \n Let's think step by step."

MODEL = "llama3.2:3b"

response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": prompt}],
    temperature=0.1,
)
print(response.choices[0].message.content)
```

- Chỉ dẫn vai trò ("You are a knowledgeable tutor") và câu hỏi được gộp vào cùng một prompt cho gọn. Đây **không phải cách tốt nhất**: thường các bạn nên tách chỉ dẫn cấp cao vào system prompt.
- Nhớ kiểm tra prompt thực sự chứa `{question}`. Nếu thiếu, model sẽ đáp kiểu "I'm ready to help. What is the question you'd like me to answer?".

Kết quả (đã lược bớt, các dòng dài bị cắt bằng `...`):

```text
To understand why neural networks are used to build Large Language Models (LLMs), let's break down the process step by step:

**Step 1: Understanding the Problem**
We want to create a model that can understand and generate human-like language, which is a complex task involving natural language processing (NLP). ...

**Step 2: Recognizing the Complexity of Language**
Language is inherently complex and nuanced. It involves not only understanding words and phrases but also context, semantics, syntax, and pragmatics. ...

**Step 3: Introducing Neural Networks**
Neural networks are a type of machine learning model inspired by the structure and function of the human brain. ...

**Step 4: Why Neural Networks are Suitable for LLMs**
...

**Step 5: Architectural Choices**
To build effective LLMs, researchers have employed various architectures, such as:

1. **Recurrent Neural Networks (RNNs)**: RNNs are particularly well-suited for processing sequential data and capturing temporal dependencies.
2. **Transformers**: Transformers have become a popular choice for LLMs due to their ability to model complex relationships between words in a sentence.

**Step 6: Training and Evaluation**
...

In summary, neural networks are used to build LLMs because they can learn complex patterns in language data, ...
```

Output đi qua sáu bước, từ hiểu vấn đề, độ phức tạp của ngôn ngữ, giới thiệu neural network, đến kiến trúc (RNN, Transformer) và huấn luyện, rồi tóm tắt. Việc model chia nhỏ và trả lời chi tiết hơn nhiều khả năng là nhờ câu "Let's think step by step".

---

## Bước 4: Self-consistency

```mermaid
---
title: "2. Self-consistency (Parallel sampling, best-of-N sampling)"
---
flowchart LR
    subgraph SC2[" "]
        direction TB
        i(["Input"]) --> s1([" "]):::lg & s2([" "]):::rd & s3([" "]):::rd
        s1 --> o(["Output"])
    end
    subgraph SC1["Sample N times from the LLM. Pick the best one"]
        p["prompt"]:::note --> llm["LLM"]:::lg
        llm --> o1(( )):::dot
        llm --> o2(( )):::dot
        llm --> o3(( )):::dot
        llm --> o4(( )):::dot
    end
    classDef lg fill:#b2f2bb,stroke:#868e96,color:#1e1e1e
    classDef rd fill:#ffa8a8,stroke:#868e96,color:#1e1e1e
    classDef dot fill:#ffffff,stroke:#868e96
    classDef note fill:none,stroke:none
```

Self-consistency (paper của Google) trả lời câu hỏi: có một base LLM, làm sao chi thêm compute lúc sinh để có output tốt hơn? Cách làm: gửi cùng một prompt, cho model sinh nhiều lần **độc lập**, rồi với lĩnh vực dễ kiểm chứng như toán thì **majority voting** trên đáp án cuối. Ví dụ bốn lần sinh có ba lần ra 3 và một lần ra 1 thì chọn 3. (Lý thuyết: mục self-consistency trong [bài giảng tuần 4](08-reasoning-model-va-inference-time-scaling.md).)

- Self-consistency là **trường hợp đặc biệt của best-of-N sampling**. Best-of-N tổng quát không nhất thiết dùng majority voting: có thể dùng một model riêng (như reward model) để chấm và chọn câu trả lời tốt nhất.
- Đây đã có thể coi là "suy nghĩ" ở một mức độ. Khi ChatGPT hiện "thinking", ta không biết bên dưới làm gì, nhưng về bản chất là dùng thêm compute để sinh thêm token, rồi chọn hướng nào đáng theo tiếp hoặc đáng hiện cho người dùng. Người dùng phải chờ đến khi mọi câu trả lời được sinh xong và thuật toán chọn xong.

Các bạn cần hai hàm: `cot_answer` sinh một chuỗi lập luận và **trích đáp án cuối**, và `self_consistent` chạy `cot_answer` nhiều lần rồi vote. Bắt buộc phải trích ra **một đáp án gọn** (lý tưởng là một con số), vì majority voting chỉ là heuristic đếm cố định: nếu để nguyên văn bản thì cùng một đáp án có thể được diễn đạt khác nhau và việc đếm sẽ hỏng.

### Hàm `cot_answer`

```python
import re, collections

MODEL = "llama3.2:3b"

def cot_answer(question, temperature=0.9):
    # Generate a step-by-step reasoning chain for the given question and extract the final answer.
    prompt = f"""Answer the following question with step-by-step reasoning and only include the final number after
Therefore 15.
        Question: {question}
        Let's think step by step.
    """
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
    )
    content = response.choices[0].message.content
    match = re.search(r"[Tt]herefore,?\s*(.*)", content)   # extract text after 'Therefore'

    return content, match.group(1).strip() if match else None

# test
question = "What is the square root of 144?"
print(cot_answer(question))
```

Phần lập luận trong kết quả (temperature 0.9 nên mỗi lần chạy một khác):

```text
To find the square root of 144, we can start by thinking about what numbers multiplied together give us 144.

Step 1: Think about perfect squares that are close to 144. We know that 12 x 12 = 144, so 12 is a possible candidate for the square root.

Step 2: Check if there are any other factors of 144 besides 12. Since we already found one, let's move on.

Step 3: Now that we have our candidate, let's check if it's correct by squaring it. If 12 squared equals 144, then 12 is indeed the square root of 144.

12 squared = 12 x 12 = 144

Therefore (e.g. 12).
```

- Để parse dễ, cần một **dấu hiệu rất riêng** cho đáp án cuối; ở đây là từ "Therefore". Prompt kết hợp các kỹ thuật vừa học: zero-shot CoT ("Let's think step by step") và yêu cầu định dạng cụ thể, kèm một ví dụ nhỏ ("Therefore 15").
- Viết prompt cho định dạng này cần thử vài lần. Với prompt kém, model có thể viết "Therefore," rồi để trống. Các bạn cũng có thể thử biến thể như "say Therefore, the final answer is 12".
- **Temperature** được đặt khá cao (0.9) có chủ đích. Với temperature thấp, model đủ tốt để luôn ra 12, và các bạn sẽ không thấy giá trị của self-consistency.
- Regex `[Tt]herefore,?\s*(.*)` lấy phần chữ ngay sau "Therefore" (có hoặc không có dấu phẩy). Không tìm thấy thì trả `None`.
- Dù prompt yêu cầu chỉ ghi con số, model nhỏ không phải lúc nào cũng tuân theo. Output ở trên kết thúc bằng "Therefore (e.g. 12).", nên regex trích ra `(e.g. 12).` chứ không phải `12`.

> **Ý chính:** mục đích bài tập là hiểu cách cài đặt self-consistency và "model đang suy nghĩ" nghĩa là gì, không phải model trả lời đúng hay sai.

### Hàm `self_consistent`

```python
def self_consistent(question, n=10):
    # Run multiple reasoning chains and select the most frequent final answer by majority voting.
    answers = []
    for _ in range(n):
        _, ans = cot_answer(question)
        answers.append(ans)
    counter = collections.Counter(answers)
    winner, _ = counter.most_common(1)[0]
    return winner, counter

question = "What is the square root of 144?"
winner, counter = self_consistent(question, 4)
print("Votes:", counter)
print("Chosen answer:", winner)
```

- Mặc định sinh 10 lần; thử trước với 4 cho nhanh.
- `collections.Counter` đếm số lần xuất hiện của từng đáp án; `most_common(1)` trả về danh sách một cặp `(đáp án, số phiếu)` nhiều phiếu nhất, nên `[0]` lấy cặp đó. Cách đơn giản hơn là `max(set(answers), key=answers.count)`, nhưng `Counter` cho các bạn luôn bảng phiếu để in ra. Khi không chắc một hàm thư viện trả về gì, cứ tra tài liệu "collections Counter Python".

**Kết quả mong đợi:**

- Với temperature 0.9 và 4 mẫu (mỗi lời gọi khoảng 9 giây trên laptop), thường ba lần ra 12. Lần khác biệt chủ yếu do lỗi định dạng; prompt tốt hơn hoặc thêm ví dụ few-shot vào system prompt sẽ tránh được.
- Tăng temperature lên 1.1 thì model "sáng tạo" hơn, đôi khi đi sai hướng, và phiếu bị phân tán.

Một lần chạy với temperature 1.1 (4 mẫu, khoảng 49 giây) cho ra:

```text
Votes: Counter({None: 2, '\\sqrt{144} = (the value) that , when cubed ($12^{2}$), gives a result of 144, meaning the square root must be 12': 1, '**12**.': 1})
Chosen answer: None
```

Đáp án được chọn là `None`: hai lần không parse được, hai lần còn lại đều ra 12 nhưng viết khác nhau nên không gộp được phiếu. Đây chính là lý do định dạng đáp án nhất quán quan trọng đến vậy.

Muốn chuyển sang best-of-N tổng quát, các bạn chỉ cần thay majority voting bằng **một hệ chấm điểm riêng**, ví dụ gửi các câu trả lời cho một LLM nhẹ chấm rồi trả về câu có điểm cao nhất.

> **Ý chính:** cài đặt self-consistency thường chỉ là hai hàm, một hàm sinh và một hàm chạy hàm đó nhiều lần. Prompt đúng và temperature hợp lý thì nó chạy khá tốt, vì ta chi thêm compute để model thử nhiều hướng rồi chọn hướng nhất quán nhất. Llama 3.2 sinh ra chuỗi lập luận nhưng không phải thinking model: nó không tự suy nghĩ trước khi trả lời. Cơ chế này **ép** ra quá trình suy nghĩ đó.

---

## Bước 5: Sequential revision

```mermaid
---
title: "4. Sequential revision"
---
flowchart LR
    subgraph SR["Sequential revision (k=2)"]
        direction LR
        p["prompt"]:::note --> l1["LLM"]:::lg --> r["response"]:::note --> l2["LLM"]:::lg --> f["Final response"]:::note
        p --> l2
        e["evaluate<br/>and improve"]:::note --> l2
    end
    classDef lg fill:#b2f2bb,stroke:#868e96,color:#1e1e1e
    classDef note fill:none,stroke:none
```

Thay vì sinh nhiều câu trả lời song song và độc lập, sequential revision để LLM sinh một bản nháp rồi để **chính nó hoặc một LLM khác sửa lại**, lặp K lần. (Lý thuyết: mục sequential sampling trong [bài giảng tuần 4](08-reasoning-model-va-inference-time-scaling.md).) Thuật toán trên slide:

```text
For i in range(K):
  - LLM generates a response
  - either the same model (self-critique) or an external model checks the response and points out flaws.
  - the model is prompted with "Here is your draft and the feedback — please improve."
  - if the reward model says "good enough", break; otherwise go back to Critique and spend another round.
```

Trong thực tế K thường là 2 hoặc 3, tức một hai bước sửa. Về lý thuyết có thể tăng K; đó là trade-off: tốn thêm compute nhưng nhiều khả năng có bản sửa tốt hơn.

### Bản nháp đầu tiên

```python
MODEL = "llama3.2:3b"

def sequential_revision(question: str, max_steps: int = 3) -> str:
    message = [
        {"role": "system", "content": "You are a helpful assistant. Keep your answers clear and correct."},
        {"role": "user", "content": question},
    ]

    draft = client.chat.completions.create(
        model=MODEL,
        messages=message,
        temperature=0.1,
    ).choices[0].message.content.strip()
    ...
```

Trước khi viết vòng sửa, các bạn nên in `draft` ra để kiểm tra lời gọi chạy được. Khi hàm mới chỉ trả về bản nháp đầu, kết quả có dạng:

```text
'To find the area of the rectangle, we need to first find its dimensions.\n\nLet\'s say the width is "w" cm. Since the length is twice the width, the length is 2w cm. ...
```

### Role `assistant`

![Tiktokenizer: system, user và assistant được định dạng bằng token đặc biệt](tai-lieu/09-xay-dung-he-thong-deep-research/slides/20-60m16s.jpg)

*Trên Tiktokenizer (model GPT-4), mỗi role được bọc bằng token đặc biệt riêng.*

Vòng sửa dùng thêm role **`assistant`**. Ngoài system prompt và user prompt, assistant dùng để **giữ lịch sử hội thoại**: trong lịch sử có câu hỏi của người dùng và câu trả lời của model, và tag assistant tách hai phần đó. Bản nháp do model sinh ra nên được gửi đi dưới dạng assistant message, để model biết đó là câu trả lời của chính nó. (Xem thêm câu hỏi về các role ở [Project 3](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md).)

### Vòng lặp sửa

Vòng sửa nằm trong thân hàm `sequential_revision`, ngay sau bản nháp đầu. Hàm hoàn chỉnh:

```python
def sequential_revision(question: str, max_steps: int = 3) -> str:
    message = [
        {"role": "system", "content": "You are a helpful assistant. Keep your answers clear and correct."},
        {"role": "user", "content": question},
    ]

    draft = client.chat.completions.create(
        model=MODEL,
        messages=message,
        temperature=0.1,
    ).choices[0].message.content.strip()

    for idx in range(max_steps):
        messages = [
            {"role": "system", "content": "You are a helpful assistant. Improve answers by making them clearer and more accurate."},
            {"role": "user", "content": question},
            {"role": "assistant", "content": draft},
            {"role": "user", "content": "Please revise your answer. Make it clearer, more accurate, and better written. Only include the new answer."},
        ]
        draft = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.1,
        ).choices[0].message.content.strip()
        print(f"Draft {idx+1}: {draft}")

    return draft

output = sequential_revision("If a rectangle is twice as long as it is wide and the perimeter is 30 cm, what is the area?")
```

Mỗi lời gọi sửa gồm bốn message: system prompt yêu cầu rõ ràng và chính xác hơn, **câu hỏi gốc** (user), bản nháp hiện tại (assistant) và yêu cầu sửa (user). Sau mỗi vòng, `draft` được cập nhật và gửi lại ở vòng sau. Ở đây model tự sửa bài của mình (self-critique) và không có điều kiện dừng sớm; các bạn có thể mở rộng bằng một model chấm "good enough" như trong thuật toán trên slide.

Kết quả (rút gọn):

```text
Draft 1: To find the area of the rectangle, we need to determine its dimensions.

Let's denote the width as "w" cm. Since the length is twice the width, the length can be represented as 2w cm.

The perimeter of a rectangle is given by the formula: Perimeter = 2(length + width). We are told that the perimeter is 30 cm, so we set up the equation:

30 = 2(2w + w)
30 = 6w
w = 5 cm

Now that we have found the width, we can calculate the length:
Length = 2w = 2(5) = 10 cm

With the length and width known, we can find the area of the rectangle using the formula: Area = Length x Width.
Area = 10 x 5 = 50 square cm
Draft 2: To solve this problem, we can start by setting up an equation based on the perimeter of the rectangle.

Let's denote the width as "w" cm. Since the length is twice the width, the length can be represented as 2w cm.
...
```

Draft 1 tìm ra `w = 5`, chiều dài 10, diện tích 50 cm². Draft 2 mở đầu khác ("To solve this problem, we can start by setting up an equation…") nhưng đi cùng lời giải. Draft 3 cũng mở đầu bằng "To solve this problem, we can start by setting up the equation…" và tiếp tục chỉnh lại cách trình bày.

> **Ý chính:** đây là một cách thinking model hoạt động: bên dưới, chúng liên tục chỉnh bản nháp cho tốt hơn, xong mới hiện câu trả lời cuối. Trong lúc đó giao diện chat hiện biểu tượng "thinking", một số model mở thì hiện cả quá trình suy nghĩ.

---

## Bước 6: Tree of Thoughts

```mermaid
---
title: "3. Tree of thoughts (ToT)"
---
flowchart TB
    subgraph xS3["CoT + SC"]
        xc0(["Input"]) --> xc3[" "]:::gray & xc2[" "]:::gray & xc1[" "]:::gray
        xc3 --> xc3d["..."]:::note --> xc6[" "]:::gray --> xc9([" "]):::rd
        xc2 --> xc2d["..."]:::note --> xc5[" "]:::gray --> xc8([" "]):::rd
        xc1 --> xc1d["..."]:::note --> xc4[" "]:::gray --> xc7([" "]):::lg
        xc7 --> xc10(["Output"])
    end
    subgraph xS2["CoT"]
        xb1(["Input"]) --> xb2["thought 1"]:::gray --> xb3["..."]:::note --> xb4["thought N"]:::gray --> xb5(["Output"])
    end
    subgraph xS1["No CoT"]
        xa1(["Input"]) --> xa2(["Output"])
    end
    classDef gray fill:#e9ecef,stroke:#868e96,color:#1e1e1e
    classDef lg fill:#b2f2bb,stroke:#868e96,color:#1e1e1e
    classDef dg fill:#2f9e44,stroke:#1e1e1e,color:#ffffff
    classDef pk fill:#ffc9c9,stroke:#868e96,color:#1e1e1e
    classDef rd fill:#e03131,stroke:#868e96,color:#ffffff
    classDef note fill:none,stroke:none
```

```mermaid
flowchart TB
    xdN["=> more efficient due to pruning"]:::note
    subgraph xS4["ToT"]
        xd0(["Input"]) --> xdC[" "]:::rd & xdB[" "]:::dg & xdA[" "]:::lg
        xdB --> xdB4[" "]:::rd & xdB3[" "]:::dg & xdB2[" "]:::rd & xdB1[" "]:::pk
        xdA --> xdA1[" "]:::lg
        xdB3 --> xdB33[" "]:::lg & xdB32[" "]:::dg & xdB31[" "]:::pk
        xdA1 --> xdA12[" "]:::rd & xdA11[" "]:::lg
        xdB32 --> xdd["..."]:::note --> xdO(["Output"])
    end
    classDef gray fill:#e9ecef,stroke:#868e96,color:#1e1e1e
    classDef lg fill:#b2f2bb,stroke:#868e96,color:#1e1e1e
    classDef dg fill:#2f9e44,stroke:#1e1e1e,color:#ffffff
    classDef pk fill:#ffc9c9,stroke:#868e96,color:#1e1e1e
    classDef rd fill:#e03131,stroke:#868e96,color:#ffffff
    classDef note fill:none,stroke:none
```

Tree of Thoughts (ToT) phức tạp hơn. Ở mỗi bước ta có một tập **lời giải dở dang**, và cố gắng **tỉa cây** hiệu quả: nhánh nào không lý tưởng hoặc đi sai hướng thì dừng, nhánh tốt thì đi tiếp. Thứ quan trọng nhất ToT cần là **một hàm chấm điểm**: cho câu hỏi và một lời giải dở dang, cho biết lời giải đó có khả năng dẫn đến kết quả tốt đến đâu. (Lý thuyết: mục Tree of Thoughts trong [bài giảng tuần 4](08-reasoning-model-va-inference-time-scaling.md).)

So với self-consistency, ToT không khác nhiều về bản chất, chỉ **hiệu quả hơn**. Self-consistency sinh N chuỗi một cách "mù quáng" và đến cuối mới xét chuỗi nào tốt. ToT cũng bắt đầu với N nhánh hoặc hơn, nhưng mỗi khi sinh thêm một bước thì tỉa bớt các hướng xấu. Với cùng một lượng compute, ToT nhiều khả năng cho kết quả tốt hơn vì khám phá được nhiều nhánh có triển vọng hơn ("more efficient due to pruning", như ghi trên sơ đồ).

Phần code này thiên về thuật toán search hơn là AI. Bài đi qua hai ví dụ: một bài không dùng LLM để nắm cấu trúc cây, rồi bản tổng quát dùng LLM.

### Ví dụ 1: Word Ladder (không dùng LLM)

Bài Word Ladder: cho một tập từ vựng, từ nguồn và từ đích, tìm chuỗi từ đi từ nguồn đến đích, mỗi bước chỉ đổi **một ký tự**. Bài này có lời giải thuần cấu trúc dữ liệu và giải thuật; ở đây nó chỉ để **luyện cách dựng cây và theo dõi lời giải dở dang**.

```python
def neighbors(word, vocabulary):
    for i, c1 in enumerate(word):
        for c2 in 'abcdefghijklmnopqrstuvwxyz':
            if c1 != c2:
                candidate = word[:i] + c2 + word[i+1:]
                if candidate in vocabulary:
                    yield candidate

def tree_of_thought(start, goal, vocab, max_depth=5, beam_width=4):
    frontier = [[start]]
    for depth in range(max_depth):
        candidates = []
        for path in frontier:
            for nxt in neighbors(path[-1], vocab):
                if nxt in path:   # avoid loops
                    continue
                candidates.append(path + [nxt])
        # score: negative edit distance to goal
        scored = sorted(candidates, key=lambda p: sum(a!=b for a,b in zip(p[-1], goal)))
        frontier = scored[:beam_width]
        if any(p[-1] == goal for p in frontier):
            return [p for p in frontier if p[-1]==goal][0]
    return None

vocab = {"hit","dot","cog","log","dog","lot","lit","hot"}
print(tree_of_thought("hit", "cog", vocab))   # one candidate solution: ['hit', 'hot', 'dot', 'dog', 'cog']
```

- `neighbors`: duyệt từng ký tự của từ, thử thay bằng mọi chữ cái tiếng Anh viết thường; nếu từ mới có trong từ vựng thì đó là ứng viên để chuyển sang.
- `max_depth` giới hạn độ sâu của cây, vì có nhánh có thể đi mãi.
- `frontier` giữ **các lời giải dở dang** còn đang xét. Ở mỗi độ sâu: mở rộng mỗi đường đi thêm một bước thành `candidates` (bỏ qua từ đã đi qua để tránh vòng lặp), chấm điểm bằng heuristic **số ký tự khác với từ đích** (càng ít càng tốt), sắp xếp, giữ top `beam_width` (4).
- Lưu ý `scored[:beam_width]` giữ top theo điểm trên **toàn bộ ứng viên của cả tầng**, không phải theo từng nút. Vì vậy trên cây, có nút có nhiều con được giữ lại, có nút không còn con nào.
- Khi có đường đi chạm đích thì dừng và trả về đường đó. Trong bài toán dùng LLM, bước chấm điểm có thể do LLM làm.

**Kết quả mong đợi:** `['hit', 'hot', 'dot', 'dog', 'cog']`, mỗi bước đúng một ký tự khác nhau.

### Ví dụ 2: ToT tổng quát dùng LLM

Giờ áp dụng cùng cấu trúc cho một câu hỏi mở: *"Design a plan for a weekend science workshop for 12-year-olds."* Cây có độ sâu 2, độ rộng 2. Ta cần hai hàm dùng LLM: một hàm **mở rộng** và một hàm **chấm điểm**.

```python
###### Generic ToT Search ##########

import re

MODEL = "llama3.2:3b"

def propose_thoughts(question, state, k=2):
    # Propose up to k next "thoughts" that extend the current partial solution/state.
    # Steps: build a short prompt with problem + current state; call your client with n=k. Then return a list of stripped strings (≤ k).
    prompt = f"""You are exploring solutions.
            Problem: {question}
            Current partial solution: {state}

            Propose at most {k} different next thoughts."""

    r = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.9,
        n=k
    )
    return [c.message.content.strip() for c in r.choices]
```

`propose_thoughts` là bước **mở rộng**: cho câu hỏi và trạng thái hiện tại, đề xuất tối đa k suy nghĩ tiếp theo. Tham số `n=k` xin k câu trả lời trong một lời gọi, và temperature 0.9 để các đề xuất khác nhau. Lưu ý: endpoint tương thích OpenAI của Ollama không hỗ trợ `n` và chỉ trả về một lựa chọn; muốn có đủ k đề xuất khi chạy qua Ollama, hãy gọi model k lần trong một vòng lặp (`for _ in range(k)`) rồi gom kết quả. "Một suy nghĩ" nghĩa là gì thì để LLM tự quyết, và phần lớn thời gian nó làm khá ổn.

```python
def score_state(question, state):
    # Score how promising a partial solution is on a 1-10 scale (higher is better).
    # Steps: build a rating prompt; call the model; parse the first integer 1-10;
    prompt = f"""Problem: {question}
        Rate from 1-10 how promising this partial solution is: {state}"""

    r = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    try:
        return int(re.findall(r"\d+", r.choices[0].message.content)[0])
    except Exception:
        return 5  # neutral fallback
```

`score_state` hỏi LLM điểm từ 1 đến 10, với temperature 0 để chấm ổn định, rồi lấy số nguyên đầu tiên trong câu trả lời. Không parse được thì trả 5 làm giá trị trung tính. Ở đây dùng cùng một model cho cả mở rộng lẫn chấm điểm. Thực tế có thể khác: model chấm điểm có thể là model chuyên chấm, một reward model, hoặc ít nhất là một model rất nhẹ, vì chấm điểm dễ hơn sinh. Chọn model nào tuỳ bài toán.

```python
def tree_of_thoughts(question, depth=2, width=2):
    # Run a tiny ToT search: expand states with propose_thoughts, score with score_state, keep top-k at each depth.
    # Steps: initialize frontier=[("", 0)]; for each depth, expand each state with k=width thoughts; score each; sort by score desc; keep top 'width'; return best ...
    frontier = [("", 0)]
    for _ in range(depth):
        new_frontier = []
        for state, _ in frontier:
            for thought in propose_thoughts(question, state, k=width):
                new_state = (state + "\n" + thought).strip()
                score = score_state(question, new_state)
                new_frontier.append((new_state, score))
        new_frontier.sort(key=lambda x: x[1], reverse=True)  # keep top-k
        frontier = new_frontier[:width]
    best_state, best_score = frontier[0]
    return best_state, best_score

question = "Design a plan for a weekend science workshop for 12-year-olds."
solution, score = tree_of_thoughts(question)

print(f"Best solution (score {score}):\n{solution}")
```

Cấu trúc giống hệt bản Word Ladder: `frontier` ban đầu là một trạng thái rỗng; mỗi độ sâu, với mỗi lời giải dở dang, đề xuất `width` suy nghĩ, ghép thành trạng thái mới, chấm điểm, thêm vào ứng viên; sắp xếp theo điểm giảm dần và giữ top `width` của cả tầng. Các bạn có thể thêm cơ chế lọc khác (ví dụ ngưỡng điểm tối thiểu), rất linh hoạt. Cuối cùng lấy phần tử điểm cao nhất trong `frontier`.

Khác biệt nhỏ giữa hai ví dụ: bản tổng quát dùng `width` làm cả số suy nghĩ đề xuất mỗi nút (`k=width`) lẫn số trạng thái giữ lại; còn Word Ladder liệt kê mọi cách mở rộng rồi giữ top `beam_width`. Beam width là **ngưỡng tối đa**: nếu tầng đó chỉ có ba ứng viên thì cả ba được giữ.

**Kết quả mong đợi:** trên laptop chạy khoảng 1 phút 37 giây (Colab có GPU sẽ nhanh hơn nhiều). Output mở đầu như sau (temperature 0.9 nên nội dung mỗi lần chạy một khác):

```text
Best solution (score 8):
Here's a possible direction to consider:

**Next Thought 1: Focus on Hands-on Experiments**
...
```

Model đã khám phá nhiều lời giải, chấm điểm từng cái và chọn cái tốt nhất. Đây là một cách nữa để đưa "suy nghĩ" vào một LLM vốn không biết suy nghĩ.

```mermaid
---
title: "3. Tree of thoughts (ToT)"
---
flowchart TB
    subgraph yS3["CoT + SC"]
        yc0(["Input"]) --> yc3[" "]:::gray & yc2[" "]:::gray & yc1[" "]:::gray
        yc3 --> yc3d["..."]:::note --> yc6[" "]:::gray --> yc9([" "]):::rd
        yc2 --> yc2d["..."]:::note --> yc5[" "]:::gray --> yc8([" "]):::rd
        yc1 --> yc1d["..."]:::note --> yc4[" "]:::gray --> yc7([" "]):::lg
        yc7 --> yc10(["Output"])
    end
    subgraph yS2["CoT"]
        yb1(["Input"]) --> yb2["thought 1"]:::gray --> yb3["..."]:::note --> yb4["thought N"]:::gray --> yb5(["Output"])
    end
    subgraph yS1["No CoT"]
        ya1(["Input"]) --> ya2(["Output"])
    end
    classDef gray fill:#e9ecef,stroke:#868e96,color:#1e1e1e
    classDef lg fill:#b2f2bb,stroke:#868e96,color:#1e1e1e
    classDef dg fill:#2f9e44,stroke:#1e1e1e,color:#ffffff
    classDef pk fill:#ffc9c9,stroke:#868e96,color:#1e1e1e
    classDef rd fill:#e03131,stroke:#868e96,color:#ffffff
    classDef note fill:none,stroke:none
```

```mermaid
flowchart TB
    ydN["=> more efficient due to pruning"]:::note
    subgraph yS4["ToT"]
        yd0(["Input"]) --> ydC[" "]:::rd & ydB[" "]:::dg & ydA[" "]:::lg
        ydB --> ydB4[" "]:::rd & ydB3[" "]:::dg & ydB2[" "]:::rd & ydB1[" "]:::pk
        ydA --> ydA1[" "]:::lg
        ydB3 --> ydB33[" "]:::lg & ydB32[" "]:::dg & ydB31[" "]:::pk
        ydA1 --> ydA12[" "]:::rd & ydA11[" "]:::lg
        ydB32 --> ydd["..."]:::note --> ydO(["Output"])
    end
    classDef gray fill:#e9ecef,stroke:#868e96,color:#1e1e1e
    classDef lg fill:#b2f2bb,stroke:#868e96,color:#1e1e1e
    classDef dg fill:#2f9e44,stroke:#1e1e1e,color:#ffffff
    classDef pk fill:#ffc9c9,stroke:#868e96,color:#1e1e1e
    classDef rd fill:#e03131,stroke:#868e96,color:#ffffff
    classDef note fill:none,stroke:none
```

*Sơ đồ cây: độ sâu là số tầng (vòng `for` ngoài cùng), độ rộng là số suy nghĩ mới mỗi nút; `frontier` là các nút còn được giữ ở mỗi tầng.*

**Độ sâu** và **độ rộng** là hai tham số chính kiểm soát không gian search. Chúng do **các bạn** kiểm soát và thuộc về hệ thống search, không liên quan đến LLM. LLM chỉ xuất hiện ở hai chỗ, đề xuất suy nghĩ và chấm điểm, và nó không biết gì về cơ chế search bên ngoài. `frontier` giữ mọi lời giải dở dang **còn hy vọng** và bỏ những cái hết hy vọng, chủ yếu dựa trên điểm (có thể thêm ngưỡng số lượng tối đa).

---

## Huấn luyện reasoning model: STaR, ORM và PRM

Project này **không** huấn luyện model, vì việc đó cần compute và hạ tầng; notebook chỉ có giải thích và pseudocode. Training-time technique là bắt đầu từ base model rồi **cập nhật tham số** để nó thành thinking model. Ví dụ tiêu biểu là **DeepSeek-R1**: khi được hỏi, nó sinh token trong tag thinking trước, rồi mới sinh câu trả lời cuối. (Lý thuyết: các mục STaR và ORM/PRM trong [bài giảng tuần 4](08-reasoning-model-va-inference-time-scaling.md).)

### CoT training / STaR (Self-Taught Reasoner)

Thay vì dạy model chỉ xuất đáp án cuối, ta huấn luyện trên bộ ba **(question, rationale, answer)** để model nội tại hoá cách lập luận nhiều bước. Một công thức thực tế là **STaR**: dùng một teacher model mạnh hơn sinh rationale để một student model nhỏ hơn học theo. Với tác vụ multi-hop, model fine-tune trên rationale thường chính xác hơn và ổn định hơn lúc inference so với model chỉ học đáp án trực tiếp. Quy trình:

1. Thu thập câu hỏi và đáp án đúng.
2. Dùng LLM mạnh sinh lập luận từng bước kết thúc bằng đáp án đúng.
3. Lọc bỏ rationale sai hoặc kém.
4. Định dạng bộ ba để SFT, rồi fine-tune.
5. Lặp lại để cải thiện prompt, chất lượng dữ liệu và huấn luyện lại.

```python
# Pseudocode (STaR loop)
# for round in 1 ... iters:
#     STEP 1: self-generate reasoning (teacher creates rationale + answer)
#     STEP 2: keep only correct, high-quality traces
#     STEP 3: fine-tune student on (question, rationale, answer) data
```

Đây là một vòng lặp tự cải thiện: model mới lại sinh rationale tốt hơn, nên nó ngày càng giỏi suy nghĩ.

### Reward model và RL

Huấn luyện một model riêng để chấm hoặc xếp hạng output, rồi dùng điểm đó làm tín hiệu phản hồi để tinh chỉnh policy model.

| Approach | Typical loss | When to use |
|---|---|---|
| Outcome Reward Model | Predict scalar reward | Easy to collect training data using verifiers |
| Process Reward Model | Predict rewards per step | Difficult to collect training data but more accurate |
| RLHF | Use RM as reward in RL fine-tuning | Aligns policy with human signals |

```python
# for round = 1 ... iters:
#     STEP 1: Generate reasoning
#         # sample a minibatch of questions
#         # policy roll-out (actions + log-probs)
#     STEP 2: Score the trajectory
#         # ORM: scalar reward for the final answer / PRM: scalar reward for the thought process
#     STEP 3: Reinforce the policy (PPO)
```

Nếu muốn xem một vòng huấn luyện thật, gọn và sạch, hãy đọc repo **nanochat** (xem [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)).

---

## Bước 7: Deep research agent với DeepSeek-R1

Bước này giống agent ở Project 3, khác ở chỗ chuyển sang **reasoning model** (DeepSeek-R1). Deep research là một tác vụ nghiên cứu: tìm nhiều trang web, thu thập thông tin rồi đưa ra kết quả cuối. Muốn làm tốt thường cần model **suy nghĩ trước**; trong lúc suy nghĩ, nó tìm ra nên dùng truy vấn nào, tìm trang nào, thu thập thông tin gì. Vì vậy deep research thường dùng reasoning model.

Agent ghép một reasoning model với tool tìm kiếm web và theo mẫu **ReAct** (reason → tool → observation):

1. Model suy luận và quyết định dùng tool.
2. Agent tìm kiếm và đưa các đoạn trích đã rút gọn trở lại làm context.
3. Lặp đến khi model trả lời hoặc chạm giới hạn số bước.

Ta dùng `AgentType.OPENAI_FUNCTIONS` của LangChain, vòng lặp được giấu bên trong agent.

### Tạo tool tìm kiếm

```python
from ddgs import DDGS
from langchain.tools import Tool

def ddg_search(query: str, k: int = 5) -> str:
    # Use DDGS to run a simple web search and return joined snippets.
    with DDGS() as ddgs:
        results = [hit["body"] for hit in ddgs.text(query, max_results=k)]
    return "\n".join(results)

search_tool = Tool(
    name="DuckDuckGo Search",
    func=ddg_search,
    description="Search the public web. Input: a plain English query. Returns: concatenated snippets.",
)
```

- Code gần giống tool tìm kiếm ở [Project 3](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md), nhưng lần này lấy **phần nội dung** (`body`) của mỗi kết quả thay vì tiêu đề và link, để model có thông tin thật mà suy luận.
- Đây là **cách thứ hai** để tạo tool trong LangChain: thay vì decorator `@tool`, import `Tool` từ `langchain.tools` và tạo object tường minh với `name`, `func`, `description`. Từ đó LangChain sinh được schema cho tool. `description` là thứ model đọc để quyết định khi nào gọi tool, nên hãy viết rõ input và output.

### Khởi tạo agent

```python
from langchain.agents import initialize_agent, AgentType
from langchain_community.chat_models import ChatOllama

MODEL = "deepseek-r1:8b"
question = "What are the best resources to learn machine learning in 2025?"

# Step 1: Initialize the reasoning model via ChatOllama
llm = ChatOllama(model=MODEL, temperature=0.2)

# Step 2: Build the agent with tool access (DuckDuckGo Search) and function-calling interface (initialize_agent)
agent = initialize_agent(
    tools=[search_tool],
    llm=llm,
    agent=AgentType.OPENAI_FUNCTIONS,
    verbose=True,
)

# Step 3: Ask a query and let the agent search + reason to produce an answer
result = agent.invoke({"input": question})
print(result["output"])
```

- `ChatOllama` bọc model Ollama thành chat model của LangChain; temperature thấp (0.2) cho câu trả lời ổn định.
- `verbose=True` in ra từng bước của vòng lặp, rất hữu ích để xem model quyết định gọi tool lúc nào.

### `OPENAI_FUNCTIONS` khác `ZERO_SHOT_REACT_DESCRIPTION` thế nào?

Project 3 dùng `ZERO_SHOT_REACT_DESCRIPTION`: định dạng ReAct được **ép qua prompt** (bảo model "khi muốn gọi tool thì viết theo mẫu này"). `OPENAI_FUNCTIONS` là một khung khác: nó mong đợi một model **đã được huấn luyện cho tool calling**. Model như vậy đã biết, khi được đưa một tập tool, phải chọn tool nào và yêu cầu gọi tool theo định dạng nào, thường là **JSON**. Vòng lặp vẫn như cũ; khác biệt nằm ở **cách parse**, vì LLM thể hiện ý định gọi tool theo định dạng khác và LangChain đã biết cách parse đúng.

![OpenAI Platform: Function calling guide](tai-lieu/09-xay-dung-he-thong-deep-research/slides/36-92m48s.jpg)

*Muốn hiểu sâu hơn về model được huấn luyện để gọi hàm bằng JSON, đọc OpenAI function calling guide.*

### Kết quả

Chạy trên laptop mất vài phút, vì model 8B vừa suy nghĩ dài vừa gọi tool. Terminal có thể hiện cảnh báo `LangChainDeprecationWarning` cho `ChatOllama`; nó không ảnh hưởng kết quả.

Output (rút gọn, các dòng dài bị cắt bằng `...`):

```text
<think>
Okay, user is asking about the best resources to learn machine learning for 2025. That's an interesting timeframe - they're looking ahead two years, which suggests th...

Hmm, first I need to consider what makes a resource "best" in this context. It shouldn't be just about popularity or recency, but also about lasting relevance and fou...
...
First, foundational math courses because no matter how much things change in 2025, linear algebra, calculus etc will still underpin everything.
Then platform-based learning with structured paths that adapt as the field evolves.
After that, deep dives into specific libraries and frameworks since hands-on implementation matters more than ever.
Shouldn't forget research papers to stay current, but need to balance that with accessibility for learners.

The user might not realize how much math is involved in ML. I should emphasize that while also providing alternatives like Andrew Ng's courses which are less math-hea...

For 2025 specifically, I can mention the trend toward more automated/interpretable models and platforms like Vertex AI that will likely be important two years from no...
...
</think>
Okay, let's break down the best ways to learn Machine Learning (ML) in a way that prepares you for understanding and applying concepts likely relevant by **2025**.
...

Start with the foundational math if you need it, then take an introductory course like Ng's or explore Fast.ai to get hands-on quickly. Deepen your knowledge by maste...

This combination will give you a strong base applicable well into the future, including 2025.
```

DeepSeek-R1 được huấn luyện để suy nghĩ: nó vẫn là model dự đoán token tiếp theo, nhưng luôn bắt đầu bằng `<think>`. Trong phần think, model viết "Okay, user is asking about the best resources to learn machine learning for 2025…", rồi xét "best" nghĩa là gì và phác ra một cách tiếp cận có hệ thống (toán nền tảng, nền tảng học có lộ trình, thư viện và framework, paper nghiên cứu). Đến một lúc nó quyết định cần tìm web và sinh yêu cầu gọi tool dạng JSON; LangChain chạy tool, lấy kết quả và đưa lại cho DeepSeek-R1 để sinh tiếp. Sau `</think>` là câu trả lời cuối: bắt đầu với toán nền tảng nếu cần, rồi học một khoá nhập môn như của Andrew Ng hoặc Fast.ai… Nhiều chi tiết trong đó lấy từ kết quả tìm kiếm web.

*Lưu ý:* tag `deepseek-r1:8b` trên Ollama là bản **distill** chạy trên một model nền nhỏ hơn, không phải DeepSeek-R1 gốc. Ngoài ra, phần think có thể ngầm giả định "năm hiện tại" theo dữ liệu huấn luyện của model (ví dụ coi 2025 là "hai năm nữa"); đây là lý do tool tìm kiếm web quan trọng với câu hỏi cần thông tin mới.

---

## Bước 8 (tuỳ chọn): Multi-agent deep research

Thay vì một agent nhiều bước, các bạn có thể thiết kế nhiều agent cộng tác, như Planner, Searcher, Summarizer và Verifier, chuyển thông tin cho nhau và tinh chỉnh output của nhau. Cách này giúp hệ thống bền vững hơn, lập luận đa dạng hơn và chia việc rõ ràng. Notebook gợi ý thử một hệ 2–3 agent có chung mục tiêu và trao đổi message với nhau, ví dụ Planner → Researcher → Writer.

Bài tập mở trong notebook là bước khởi đầu: chạy nhiều lượt nghiên cứu độc lập song song.

```python
def parallel_research(query, n=3):
    # Run n independent research runs in parallel and return their answers.
    # Steps: use ThreadPoolExecutor; submit n calls to your agent/search pipeline; gather results in order.
    """
    YOUR CODE HERE
    """

answers = parallel_research("What are the best resources to learn ML in 2025?")
for i, a in enumerate(answers, 1):
    print(f"[Run {i}] {a[:200]}…")
```

Gợi ý: dùng `ThreadPoolExecutor`, submit `n` lời gọi tới agent ở Bước 7, rồi gom kết quả theo thứ tự.

Trong thực tế, deep research là **multi-agent**: nhiều sub-agent, mỗi cái tự tìm web và thu thập thông tin, và một **lead agent** (đôi khi gọi là lead researcher) điều phối, gom kết quả của các sub-agent, làm sạch rồi trả về. Xem thêm mục deep research trong [bài giảng tuần 4](08-reasoning-model-va-inference-time-scaling.md).

---

## Chọn kỹ thuật nào cho từng bài toán

### Sequential revision hay parallel sampling?

![Paper Scaling LLM Test-Time Compute Optimally (arXiv 2408.03314)](tai-lieu/09-xay-dung-he-thong-deep-research/slides/39-116m08s.jpg)

Lĩnh vực thay đổi rất nhanh, nhưng nghiên cứu của DeepMind *Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters* (arXiv 2408.03314) cho một quy tắc hữu ích:

- **Câu hỏi dễ hơn:** sequential revision thường tốt hơn, vì model nhiều khả năng đi đúng hướng ngay lần đầu, chỉ cần sửa tiếp.
- **Câu hỏi rất khó** (code hay toán rất khó, như đề Olympiad): parallel sampling tốt hơn, vì model cần cơ hội khám phá nhiều ý tưởng. Với sequential revision, một khi bản nháp đầu đã đi sai hướng thì model không thoát ra được: các vòng sửa sau chỉ làm nó "đẹp hơn", không cứu được. Với parallel sampling, các mẫu độc lập nên một lần sai không ảnh hưởng các lần khác.

### ToT hay self-consistency?

ToT là bản cải tiến của CoT-SC (self-consistency), **với điều kiện chi cùng một lượng compute**: nhờ tỉa nhánh sớm, ToT dành compute cho các hướng có triển vọng. Các bạn có thể dùng ToT bất cứ khi nào muốn chi thêm compute lúc inference để có output tốt hơn trước khi hiện cho người dùng.

Về độ sâu và độ rộng, không có con số chuẩn. Cây tăng theo **hàm mũ**: mỗi nút mở rộng 10 suy nghĩ thì mỗi tầng nhân 10. Trong thực tế hiếm thấy độ sâu rất lớn như 15 (thường khoảng 5–10), và cũng hiếm khi mở rộng tới 100 suy nghĩ mỗi nút. Mỗi lần mở rộng hay chấm điểm là một request gửi LLM, mà LLM thì đắt, nên đây là bài toán trade-off.

### Bắt đầu đơn giản, đánh giá, rồi mới thêm "giàn giáo"

ToT và các kỹ thuật trên là "giàn giáo" (scaffold) giúp model yếu hơn cho output tốt hơn, nhưng thêm độ phức tạp. Khi nào nên đầu tư vào chúng thay vì gọi API của một model mạnh hơn? Theo kinh nghiệm của mình:

- Hãy làm **nhanh nhất có thể** ở lần lặp đầu. Các bạn không cần hệ thống search tốt nhất, chỉ cần thứ đơn giản nhất chạy được (kiểu MVP).
- Có rồi thì **đánh giá**: nó tốt đến đâu, các bạn muốn tốt hơn bao nhiêu. Đôi khi chỉ cần đổi sang LLM tốt hơn; đôi khi thêm self-consistency; đôi khi mới cần Tree of Thoughts.
- Nếu chưa ổn, tìm hiểu vì sao (model chưa đủ tốt, hay bài toán thực sự cần chain of thought), rồi mới tiến từng bước.

![Paper: Enhancing Reasoning through Process Supervision with Monte Carlo Tree Search (arXiv 2501.01478)](tai-lieu/09-xay-dung-he-thong-deep-research/slides/43-135m28s.jpg)

Tree of Thoughts là cách khá "ngây thơ" để duyệt không gian search. Các lab lớn nhiều khả năng dùng **Monte Carlo tree search** và các biến thể nâng cao, ví dụ trong paper *Enhancing Reasoning through Process Supervision with Monte Carlo Tree Search* (arXiv 2501.01478). Nhưng bắt đầu một chatbot ngay bằng hệ MCTS phức tạp nhất là chiến lược sai; hãy làm dần.

Một ý tưởng mở rộng là dùng **router**: một LLM với system prompt chi tiết quyết định câu hỏi nào cần kỹ thuật nào. Routing nhìn chung rất mạnh (Project 5 có thành phần routing), nhưng dùng router để chọn giữa các kỹ thuật inference-time hiện chưa phải cách làm phổ biến; nếu thử, hãy đánh giá kỹ.

### Thinking và ứng dụng real-time

![ChatGPT 5 Thinking suy nghĩ 24 giây trước khi trả lời](tai-lieu/09-xay-dung-he-thong-deep-research/slides/44-139m44s.jpg)

Tuỳ cách các bạn định nghĩa real-time. Trên ChatGPT, chế độ Instant (không suy nghĩ) với câu "how to travel to moon?" bắt đầu trả lời ngay; chế độ Thinking với cùng câu hỏi mất khoảng 24 giây dù hạ tầng đã được tối ưu rất nhiều, và bản Pro có thể mất tới khoảng 15 phút mỗi câu. Đó là bản chất: thêm cơ chế suy nghĩ nghĩa là thêm compute lúc inference, nên không thể không chờ.

Vì vậy các hãng làm **bất đồng bộ**: người dùng gửi câu hỏi rồi đóng tab hay laptop, khi xong thì nhận thông báo trên điện thoại. Khi thiết kế sản phẩm dùng thinking model hay deep research, các bạn cũng nên tính đến cơ chế báo lại kết quả như vậy.

---

## Lỗi thường gặp và mẹo

- **Không parse được đáp án trong self-consistency.** Model nhỏ hay lệch định dạng, nhất là khi temperature cao. Dùng một dấu hiệu rất riêng ("Therefore", "The FINAL ANSWER IS"), thêm ví dụ few-shot vào system prompt, và chuẩn hoá đáp án (bỏ `**`, dấu chấm…) trước khi đếm phiếu.
- **Temperature quá thấp làm self-consistency vô nghĩa.** Mọi mẫu ra giống nhau thì vote không thêm gì. Ngược lại, quá cao (1.1 trở lên) thì phiếu phân tán. Khoảng 0.8–0.9 là điểm khởi đầu hợp lý.
- **Prompt thiếu câu hỏi.** Nếu model đáp "What is the question you'd like me to answer?", kiểm tra lại f-string có chèn `{question}` chưa.
- **Output bị cắt cụt giữa câu.** Do tham số **số token tối đa**: ví dụ `max_new_tokens=128` cho GPT-2; đặt 20 thì đến token thứ 20 vòng sinh dừng và câu trông như bị cắt. Backend hay API LLM nào cũng có tham số này, hãy đặt giá trị hợp lý cho use case.
- **Không tìm thấy model `deepseek-r1:8b` dù đã pull.** Gần như luôn do sai tên hoặc tag. Chạy `ollama list` và dùng đúng tên hiển thị ở đó.
- **Ollama chạy rất chậm.** Trên CPU hay laptop cũ, mỗi lời gọi mất vài giây đến vài chục giây là bình thường, và ToT hay agent nhân số lời gọi lên nhiều lần. Giảm `n`, `depth`, `width` khi thử nghiệm, hoặc chạy trên máy có GPU.
- **Code chạy trên Mac nhưng lỗi trên máy khác.** Phần "MPS stuff" ở Bước 2 chỉ dành cho Apple Silicon; trên máy khác hãy bỏ `assert` và chọn `cuda` hoặc `cpu`.
- **Cảnh báo `LangChainDeprecationWarning` cho `ChatOllama`.** Chỉ là cảnh báo, không ảnh hưởng kết quả của bài này.
- **Môi trường cũ lỗi thời.** Khi phiên bản thư viện đổi (ví dụ `ddgs`), tạo lại môi trường từ `environment.yaml` và kiểm tra bằng `pip show`.

---

## Câu hỏi thường gặp

### Self-consistency là "song song" mà code lại dùng vòng `for`?

Đúng, code chưa song song hoá. Thực tế các bạn có thể dùng nhiều thread, hoặc song song trên nhiều máy hay GPU node: gửi các lời gọi `cot_answer` đi cùng lúc rồi gom kết quả. Nhưng "parallel" trong **parallel sampling** không nói về song song hoá tính toán; nó nói các mẫu **độc lập** với nhau, khác với sequential sampling nơi mẫu sau dựa vào mẫu trước. Dù cài bằng vòng `for`, các mẫu vẫn "song song" theo nghĩa đó.

### Word Ladder có từ vựng, vậy LLM lấy "từ vựng" ở đâu?

Đó chỉ là cách đặt bài toán khác nhau. Word Ladder luôn có từ vựng; nếu giải bằng LLM thì có thể đưa từ vựng vào context cùng câu hỏi và lời giải dở dang, rồi hỏi LLM khả năng dẫn đến lời giải tốt. Ví dụ ToT tổng quát là câu hỏi mở, không có lời giải cố định, nên không có từ vựng; ta dựa vào phán đoán của LLM khi đề xuất và chấm điểm.

### Việc chấm điểm trong ToT hoạt động thế nào? Câu hỏi mở thì sao?

Ta không tự chấm, **LLM chấm**: đưa câu hỏi và lời giải dở dang kèm một prompt cụ thể (như `score_state`: "Rate from 1-10 how promising…"), model chấm dựa trên những gì nó học được khi huấn luyện. Các AI lab có **reward model** riêng, được huấn luyện chuyên để chấm lời giải và lời giải dở dang. LLM thường đủ cho bài đơn giản, nhưng với bài khó như đề Olympiad thì cần model chấm chuyên biệt.

![Thử hỏi ChatGPT "which answer is better?"](tai-lieu/09-xay-dung-he-thong-deep-research/slides/40-120m24s.jpg)

Với câu hỏi mở (triết học, lịch sử…), model được kỳ vọng có hiểu biết rộng về thế giới vì được huấn luyện trên dữ liệu internet, nên nhìn chung biết câu trả lời nào tốt hơn. Đưa ChatGPT hai lời giải và hỏi "which answer is better?", kể cả với ví dụ khá chuyên biệt, nó vẫn chọn được. Với viết sáng tạo, model biết mẫu nào thường tốt hơn và tìm các mẫu đó trong câu trả lời.

### Vì sao vòng sửa phải gửi lại câu hỏi gốc?

![Tiktokenizer: hội thoại có system, user, assistant, user](tai-lieu/09-xay-dung-he-thong-deep-research/slides/45-154m40s.jpg)

Vì model không có trí nhớ giữa các lời gọi: nó chỉ thấy những gì nằm trong context. Trong ChatGPT, mỗi lượt hỏi đều được định dạng thành user prompt, và cả lịch sử được gửi lại. Nếu các bạn nhập vào Tiktokenizer chuỗi system "You are a helpful assistant", user "What is your name?", assistant "my name is chatgpt", user "why chatgpt?" thì sẽ thấy model nhận **toàn bộ** chuỗi đó, kể cả câu hỏi ban đầu; đó là cách giữ lịch sử hội thoại. Sequential revision cũng vậy: thiếu câu hỏi gốc, model không biết bản nháp đang trả lời cho câu nào nên không sửa đúng hướng được.

### Muốn tự huấn luyện model thì quy trình thế nào?

- **Pre-training từ đầu:** tạo một neural network (thường là decoder-only transformer; Hugging Face và nhiều nền tảng cho import sẵn kiến trúc, chỉ cần đặt hyperparameter), trọng số ban đầu ngẫu nhiên. Tạo data loader: text đi qua tokenizer thành chuỗi token. Trong vòng lặp, đưa một đoạn token độ dài cố định cho model dự đoán token tiếp theo; dựa vào độ chính xác của xác suất dự đoán, **optimizer** cập nhật tham số, cho đến khi model dự đoán đủ tốt trên dữ liệu huấn luyện. (Xem lại [tuần 1](02-nen-tang-llm-tu-du-lieu-den-chatbot.md).)
- **Thực tế ở công ty:** thường bắt đầu từ một model mở đã pre-train rồi tiếp tục huấn luyện với dữ liệu của mình (SFT, STaR) hoặc với reward model.

Để xem code thật, đọc repo **nanochat** của Andrej Karpathy: cài đặt rất sạch và tối giản. Vòng lặp huấn luyện trong `scripts/base_train.py` là vòng lặp dùng chung cho pre-training và SFT, chỉ khác dữ liệu. Phần đầu của vòng lặp đó trông như sau:

```python
# Vòng lặp huấn luyện
min_val_bpb = float("inf")
smooth_train_loss = 0  # EMA của training loss
ema_beta = 0.9  # hệ số suy giảm của EMA
total_training_time = 0  # tổng thời gian huấn luyện thực tế
# chạy thêm 1 bước chỉ để có thể eval và lưu model ở cuối
for step in range(num_iterations + 1):
    last_step = step == num_iterations
    flops_so_far = num_flops_per_token * total_batch_size * step

    # thỉnh thoảng đánh giá val bpb (mọi rank đều tham gia)
    if last_step or step % eval_every == 0:
        model.eval()
        val_loader = build_val_loader()
        eval_steps = eval_tokens // (device_batch_size * max_seq_len * ddp_world_size)
        with autocast_ctx:
            val_bpb = evaluate_bpb(model, val_loader, eval_steps, token_bytes)
        print0(f"Step {step:05d} | Validation bpb: {val_bpb:.4f}")
        if val_bpb < min_val_bpb:
            min_val_bpb = val_bpb
        wandb_run.log({
            "step": step,
            "total_training_flops": flops_so_far,
            "total_training_time": total_training_time,
            "val/bpb": val_bpb,
        })
        model.train()
    # ... (phần còn lại của vòng lặp)
```

Repo còn có mid-training (giống pre-training nhưng đơn giản hơn), tokenizer, giao diện chat web, SFT và phần RL dùng **GRPO** (thuật toán RL đơn giản hơn, hội tụ nhanh hơn, do DeepSeek đề xuất). Tài liệu bổ sung là Smol Training Playbook (xem [Tài liệu đọc thêm](#tài-liệu-đọc-thêm)).

### Có cache được các lời gọi giống nhau không?

![vLLM: Automatic Prefix Caching](tai-lieu/09-xay-dung-he-thong-deep-research/slides/41-130m00s.jpg)

Có. Self-consistency và ToT gửi rất nhiều prompt có chung phần đầu (cùng câu hỏi, cùng lời giải dở dang), nên **prefix caching** rất có lợi. Trang **vLLM Automatic Prefix Caching** giải thích chi tiết cách caching hoạt động, lợi ích, cách cài đặt thực tế, đến cả KV cache block. (Xem thêm câu hỏi về cache context ở [Project 3](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md).)

### Tìm model hỗ trợ tool calling thế nào?

![Ollama: lọc model theo Tools](tai-lieu/09-xay-dung-he-thong-deep-research/slides/42-132m24s.jpg)

Ollama tiện vì giao diện có sẵn bộ lọc **Thinking** và **Tools**; đây là điểm khởi đầu tốt dù không chắc luôn được cập nhật đầy đủ. Trên Hugging Face hiện chưa có cách lọc dễ: các bạn phải vào trang của từng model (ví dụ các model Kimi mới) đọc model card xem họ có ghi rõ hỗ trợ tool calling không. Khó hơn nữa là có lab phát hành model mà không nói rõ có fine-tune cho tool calling hay không, nên cách chắc nhất vẫn là thử với agent `OPENAI_FUNCTIONS` của các bạn.

### Tên model như `Q4_K_M` nghĩa là gì?

![Ollama: qwen3-vl với các kích thước 2B đến 235B](tai-lieu/09-xay-dung-he-thong-deep-research/slides/47-160m56s.jpg)

Cách đặt tên tuỳ bên host, nên tốt nhất là đọc tài liệu của họ. Ví dụ `qwen3-vl`: "3" là phiên bản Qwen (Qwen, Qwen2, 2.5, rồi 3), "VL" là vision-language model hiểu được ảnh và video (bản thuần LLM chỉ là Qwen3), các con số như 8b là số tham số. Chữ **Q** thường chỉ **quantized**: giảm độ chính xác của tham số để model nhẹ và nhanh hơn, đổi lại kém chính xác hơn. Có cả một hướng nghiên cứu để quantize mà vẫn giữ độ chính xác. Đó là trade-off cần cân nhắc khi chọn bản để chạy local.

---

## Tài liệu đọc thêm

![Stanford CS230, Lecture 5: Deep Reinforcement Learning](tai-lieu/09-xay-dung-he-thong-deep-research/slides/02-01m20s.jpg)

- **Stanford CS230 (Autumn 2025), Lecture 5: Deep Reinforcement Learning:** reinforcement learning truyền thống, rồi đến RLHF, mảnh quan trọng cuối cùng khi huấn luyện LLM. Nền tảng tốt để hiểu phần ORM/PRM và PPO/GRPO.

![Hugging Face Smol Training Playbook](tai-lieu/09-xay-dung-he-thong-deep-research/slides/03-02m00s.jpg)

- **The Smol Training Playbook** (Hugging Face): rất nhiều chi tiết về pre-training, cách các model lớn bắt đầu từ ablation ở quy mô nhỏ rồi cải thiện dần, cho đến hạ tầng và production. Đây là "công thức thực tế" mà phần lớn các công ty đang làm; thời gian đọc ước tính 2–4 ngày.
- **nanochat** (Andrej Karpathy): code huấn luyện tối giản từ tokenizer, pre-training, SFT đến RL với GRPO.
- **OpenAI function calling guide:** cách model được huấn luyện để gọi tool bằng JSON, nền tảng của `OPENAI_FUNCTIONS`.
- **vLLM Automatic Prefix Caching:** tăng tốc các lời gọi có chung tiền tố.
- **Paper:** *Large Language Models are Zero-Shot Reasoners* (arXiv 2205.11916); *Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters* (arXiv 2408.03314); *Enhancing Reasoning through Process Supervision with Monte Carlo Tree Search* (arXiv 2501.01478).

---

## Tóm tắt

- **Deep research = agent + reasoning LLM.** Môi trường conda `deep_research` (thêm `torch`, `transformers` so với Project 3); Ollama với `llama3.2:3b` cho phần inference-time scaling và `deepseek-r1:8b` cho agent.
- **Inference-time scaling** giữ nguyên trọng số, chỉ bọc model bằng prompting và search để ép nó "suy nghĩ", đổi lại tốn thêm compute và thời gian chờ.
- **Few-shot CoT:** vài ví dụ có lập luận và câu kết cố định ("The FINAL ANSWER IS"), bọc câu hỏi theo cùng định dạng, thêm system prompt "Strictly follow the format of the examples provided." Llama 3.2 vốn đã lập luận từng bước; GPT-2 (chỉ pre-train) vẫn theo định dạng nhưng trả lời sai, greedy decoding còn lặp lại.
- **Zero-shot CoT:** chỉ thêm "Let's think step by step." (arXiv 2205.11916).
- **Self-consistency:** `cot_answer` sinh lập luận và trích đáp án sau "Therefore" bằng regex; `self_consistent` chạy n lần rồi majority voting bằng `collections.Counter`. Cần định dạng đáp án nhất quán và temperature vừa phải. Thay voting bằng model chấm điểm là best-of-N.
- **Sequential revision:** bản nháp đầu, rồi lặp `max_steps` lần gửi câu hỏi gốc + bản nháp (role `assistant`) + yêu cầu sửa. Hợp với câu dễ; câu rất khó thì parallel sampling tốt hơn (arXiv 2408.03314).
- **Tree of Thoughts:** `frontier` giữ lời giải dở dang; mỗi độ sâu mở rộng, chấm điểm, giữ top `width`. Word Ladder dùng heuristic khoảng cách đến đích; bản tổng quát dùng LLM cho `propose_thoughts` (n=k, temperature 0.9) và `score_state` (1–10, temperature 0, dự phòng 5). Độ sâu và độ rộng do hệ search kiểm soát, LLM không biết về chúng. Hiệu quả hơn self-consistency nhờ tỉa nhánh; các lab lớn dùng Monte Carlo tree search.
- **Training:** STaR (sinh rationale → giữ mẫu đúng → SFT → lặp) và RL với ORM/PRM + PPO; nanochat là ví dụ code sạch (GRPO cho RL).
- **Deep research agent:** tool `ddg_search` tạo bằng `Tool(name, func, description)`, `ChatOllama("deepseek-r1:8b")`, `initialize_agent(..., agent=AgentType.OPENAI_FUNCTIONS)`. `OPENAI_FUNCTIONS` dựa vào model đã huấn luyện cho tool calling (gọi tool bằng JSON) thay vì ép định dạng ReAct qua prompt. Output có `<think>…</think>` rồi câu trả lời cuối. Bản thật là multi-agent: nhiều sub-agent tìm kiếm và một lead agent tổng hợp.
- **Nguyên tắc thiết kế:** bắt đầu đơn giản, đánh giá, rồi mới thêm self-consistency, ToT hay đổi model; thinking tốn thời gian nên sản phẩm thật thường xử lý bất đồng bộ.

---

[← Bài trước](08-reasoning-model-va-inference-time-scaling.md) · [Mục lục](README.md) · [Bài tiếp →](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md)
