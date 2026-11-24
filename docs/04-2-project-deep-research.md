# Deep Dive Project 4: Build a Deep Research System — Hướng dẫn chi tiết

[← Bài trước](04-1-ly-thuyet-reasoning-model.md) · [Mục lục](README.md) · [Bài tiếp →](05-1-ly-thuyet-sinh-anh-video.md)

- **Nguồn:** video `Session 4: Guided Learning Thinking and Reasoning LLMs P2.mp4` (2 giờ 49 phút), buổi live sau bài giảng tuần 4. Màn hình cho thấy buổi học diễn ra ngày 1/11/2025. Giảng viên chạy notebook `deep_research.ipynb` của Project 4 ("Build a Deep Research System"): cài đặt các kỹ thuật inference-time scaling (few-shot CoT, zero-shot CoT, self-consistency, sequential revision, Tree of Thoughts) trên Llama 3.2 3B, lướt qua phần training (STaR, ORM/PRM), rồi dựng một deep research agent với DeepSeek-R1 và tool tìm kiếm DuckDuckGo. Phần hỏi đáp bắt đầu từ phút 91 và kéo dài đến cuối buổi.
- **Lý thuyết liên quan:** bài giảng tuần 4 nằm ở [Week 4: Thinking và Reasoning Models](04-1-ly-thuyet-reasoning-model.md). Phần agent và LangChain dựa trên [Deep Dive Project 3](03-2-project-agent-hoi-web.md). Bài này chỉ nhắc lại ngắn gọn và dẫn link khi cần.
- **Slide:** 47 ảnh chụp màn hình trong thư mục `slides/`, tên file có dạng `số thứ tự - mốc thời gian trong video`, sắp theo mạch bài học. Vài ảnh lấy từ lúc giảng viên mở lại notebook trong phần hỏi đáp (ví dụ code Tree of Thoughts) nên mốc thời gian không tăng dần. Đã bỏ các khung hình chỉ là trang tìm kiếm Google có ảnh đại diện tài khoản.
- **Transcript:** phiên âm tự động bằng Whisper, nằm trong `tai-lieu/04-2-project-deep-research/transcript.txt` và `tai-lieu/04-2-project-deep-research/transcript.json` (có mốc thời gian). Nhiều từ bị nghe sai, ví dụ "Olama/Olamma/GOLAMA" là Ollama, "Kanda/Konda/Condi-Vam/Kornva" là conda, "keep show" là `pip show`, "chain of dot/taught" là chain of thought, "Fuchsia/FU-Shot/fuchsia chain of that" là few-shot, "grid research/Greed Research" là greedy search, "self-consciousness/self-concessance/self-fungistency" là self-consistency, "three of tuts/TOTS/TOT" là Tree of Thoughts, "heat ... heathot.cog" là `hit` → `cog`, "BIMVID/BIMWIT" là beam width, "a star" là STaR, "self-touch reasoner" là Self-Taught Reasoner, "SFD" là SFT, "DeepSick/deep-seak R1", "DeepSick R18 billion" là DeepSeek-R1 / `deepseek-r1:8b`, "Langchanger/Langshan/blank chain" là LangChain, "open-end functions/OpenNet functions" là `OPENAI_FUNCTIONS`, "lit research" là lead researcher (lead agent), "Chagipita/ChajuPT/charge" là ChatGPT, "Open Air/open area" là OpenAI, "tick tokenizer" là Tiktokenizer, "coin" là Qwen, "Jaminai" là Gemini, "re-voice/rewising" là revise, "custom compute" là test-time compute, "deep learning paper" là paper của DeepMind. Bài này đã sửa theo màn hình.
- **Code:** các đoạn code dưới đây được dựng lại từ màn hình và lời giảng. Giảng viên vừa code vừa sửa (đổi prompt, đổi temperature), nên bài ghi lại phiên bản cuối thấy trên màn hình và nêu các thay đổi đáng chú ý. Một số đoạn giảng viên dán sẵn từ lời giải. Chỗ nào màn hình chỉ thấy một phần thì có ghi chú.

## Mục lục

1. [Mở đầu và tài liệu đọc thêm](#1-mở-đầu-và-tài-liệu-đọc-thêm) (00:00)
2. [Project 4 và chuẩn bị môi trường](#2-project-4-và-chuẩn-bị-môi-trường) (02:00)
3. [Few-shot CoT với Llama 3.2](#3-few-shot-cot-với-llama-32) (06:00)
4. [Few-shot CoT trên GPT-2](#4-few-shot-cot-trên-gpt-2) (18:00)
5. [Zero-shot CoT](#5-zero-shot-cot) (28:30)
6. [Self-consistency](#6-self-consistency) (33:00)
7. [Sequential revision](#7-sequential-revision) (54:00)
8. [Tree of Thoughts](#8-tree-of-thoughts) (63:00)
9. [Training reasoning model: STaR, ORM và PRM](#9-training-reasoning-model-star-orm-và-prm) (78:00)
10. [Deep research agent với DeepSeek-R1](#10-deep-research-agent-với-deepseek-r1) (81:00)
11. [Hỏi đáp](#11-hỏi-đáp) (90:30)
12. [Tóm tắt nhanh](#12-tóm-tắt-nhanh)

---

## 1. Mở đầu và tài liệu đọc thêm

![Trang khoá học: nội dung tuần 5 về sinh ảnh và video đã được phát hành](tai-lieu/04-2-project-deep-research/slides/01-00m24s.jpg)

Buổi này là deep dive cho reasoning model. Trước khi vào project, giảng viên thông báo nội dung tuần sau đã được phát hành: **sinh ảnh và video**, mảnh cuối cùng của "general stack". Đến giờ khoá học chỉ dùng transformer để sinh text từng token, chưa nói đến cách sinh ảnh hay video. Project 5 đi kèm là xây một **multimodal generation agent**.

Hai tài liệu giảng viên giới thiệu:

![Stanford CS230, Lecture 5: Deep Reinforcement Learning](tai-lieu/04-2-project-deep-research/slides/02-01m20s.jpg)

- **Stanford CS230 (Autumn 2025), Lecture 5: Deep Reinforcement Learning**: nói về reinforcement learning truyền thống, rồi ngay sau đó là RLHF, mảnh quan trọng cuối cùng khi huấn luyện LLM. Video mới đăng (khoảng 19 giờ trước lúc chiếu).

![Hugging Face Smol Training Playbook](tai-lieu/04-2-project-deep-research/slides/03-02m00s.jpg)

- **The Smol Training Playbook** của Hugging Face: rất nhiều chi tiết về pre-training, cách các model lớn bắt đầu từ ablation ở quy mô nhỏ rồi cải thiện dần, cho đến hạ tầng và production. Đây là "công thức thực tế" mà phần lớn các công ty đang làm.

---

## 2. Project 4 và chuẩn bị môi trường

### Deep research = agent + reasoning LLM

Theo giảng viên, một hệ thống deep research đơn giản chỉ là **một agent cộng một reasoning LLM**. Tuần trước đã học agent là một LLM đặt trong vòng lặp và có quyền dùng tool. Deep research vẫn là hệ thống đó, khác ở chỗ LLM đã được fine-tune thành **thinking model**: thay vì sinh token và gọi tool ngay, nó **suy nghĩ trước**, và trong lúc suy nghĩ sẽ tìm ra cách gọi tool và dùng output của tool tốt hơn. OpenAI, Anthropic, Grok, Gemini đều có tính năng deep research; project này xây một phiên bản đơn giản. Lý thuyết ở [mục 12 bài giảng tuần 4](04-1-ly-thuyet-reasoning-model.md#12-deep-research-reasoning-model-kết-hợp-tool).

![Learning objectives và roadmap của notebook Project 4](tai-lieu/04-2-project-deep-research/slides/04-03m12s.jpg)

**Mục tiêu học** (theo notebook):

- Áp dụng các phương pháp inference-time scaling phổ biến: **zero-shot / few-shot CoT, self-consistency, sequential decoding, tree-of-thoughts**.
- Có trực giác về việc **huấn luyện** model có khả năng reasoning theo hướng **STaR**.
- Xây một **deep-research agent** tối giản kết hợp reasoning từng bước với tìm kiếm web trực tiếp.
- Thực hành mở rộng deep-search thành hệ multi-agent.

**Lộ trình:**

1. Environment setup.
2. Inference-time scaling: 2.1 few-shot và zero-shot CoT, 2.2 self-consistency, 2.3 sequential revisions, 2.4 Tree-of-Thought.
3. STaR cho việc huấn luyện model reasoning.
4. Deep-research agent.
5. (Optional) Multi-agent deep-research.

### File `environment.yaml`

![environment.yaml và lệnh pip show ddgs](tai-lieu/04-2-project-deep-research/slides/05-04m32s.jpg)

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

So với Project 3 có thêm `torch` và `transformers` (dùng để chạy GPT-2 ở mục 4). Giảng viên kiểm tra `pip show ddgs` để chắc đã có bản mới `9.4.0`. Các lệnh tạo môi trường giống Project 3:

```bash
conda env create -f environment.yaml && conda activate deep_research
python -m ipykernel install --user --name=deep_research --display-name "deep_research"
```

Trên máy giảng viên, môi trường tên `deep_research_2` vì bản `deep_research` cũ đã lỗi thời và ông tạo bản mới (giải thích trong phần hỏi đáp). Học viên chỉ cần dùng `deep_research`.

### Ollama

![Phần 1.2 Ollama setup của notebook](tai-lieu/04-2-project-deep-research/slides/06-05m44s.jpg)

```bash
ollama serve                 # chạy trong một terminal riêng
ollama pull llama3.2:3b
ollama pull deepseek-r1:8b
# Additional small reasoning models to compare
# ollama pull qwen2.5:3b-instruct
# ollama pull phi4-mini
```

- **Giai đoạn khám phá** (inference-time scaling) dùng `llama3.2:3b`.
- **Giai đoạn deep research** chuyển sang `deepseek-r1:8b`.
- Trên trang thư viện Ollama, chọn bộ lọc **Thinking** để xem các thinking model; nhiều model có nhãn **Tools** cũng là thinking model.

---

## 3. Few-shot CoT với Llama 3.2

### Nhắc lại: inference-time scaling

Các kỹ thuật inference-time scaling bắt đầu từ một **base LLM**. "Base" ở đây nghĩa là model đã instruction fine-tune (một chat model) nhưng **không phải thinking model**: đưa prompt vào là nó sinh ngay câu trả lời từng token. Ta **không đổi tham số** của model, chỉ viết một **lớp bọc** (wrapper) bằng prompting và thuật toán search để đẩy hành vi của model về hướng "suy nghĩ". Lý thuyết ở [mục 4–7 bài giảng tuần 4](04-1-ly-thuyet-reasoning-model.md#4-inference-time-scaling-cot-prompting).

- **Chain-of-thought prompting:** cho model thấy trong prompt một lập luận trông như thế nào. Vì nó nằm trong context, model sẽ sinh token theo mẫu tương tự.
- **Few-shot:** đưa vài ví dụ vào context. **Zero-shot CoT:** không có ví dụ, chỉ bảo model "think step by step".

### Code few-shot

![Client OpenAI trỏ vào Ollama và các ví dụ few-shot](tai-lieu/04-2-project-deep-research/slides/07-12m32s.jpg)

```python
# Step 1: Write a few examples showing reasoning steps
# Step 2: Write your new question
# Step 3: Concatenate examples + new question into a single prompt
# Step 4: Call your Ollama or OpenAI client to get a response from llama3.2:3b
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

- Cố ý dùng **câu hỏi toán**, vì toán là lĩnh vực reasoning model tỏa sáng: bước trước giúp đi đến bước sau, nên reasoning model ban đầu cũng phát triển từ toán.
- Hai ba ví dụ thường là đủ cho few-shot CoT.
- Cả hai ví dụ đều kết thúc bằng **"The final answer is"**, nên model rất có thể sẽ trả lời theo cùng định dạng. Đây là cách mạnh để kiểm soát hành vi và định dạng output.

Trong thực tế, câu hỏi đến từ người dùng và họ không viết theo dạng `Q: ...`. Vì vậy cần **bọc câu hỏi** theo đúng định dạng của các ví dụ:

![Gọi llama3.2:3b và output có các bước lập luận](tai-lieu/04-2-project-deep-research/slides/08-16m16s.jpg)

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

(Trên ảnh này dòng `prompt` đang tạm bỏ phần `few_shot_examples` cho thí nghiệm bên dưới. Giá trị temperature bị con trỏ che một phần.)

Model trả lời theo từng bước: công thức chu vi `Perimeter = 2(length + width)`, thay số `40 = 2(length + 5)`, chia hai vế cho 2, trừ 5, ra **15 cm**. Đúng.

### Llama 3.2 vốn đã "biết" lập luận từng bước

Giảng viên bỏ phần ví dụ đi (không còn few-shot) và chạy lại: model **vẫn** trả lời theo từng bước y như trước. Lý do: Llama 3.2 đã là model mạnh, rất có thể được huấn luyện trên dữ liệu có chuỗi bước lập luận. Sức mạnh của few-shot thể hiện rõ hơn với **model yếu hơn** hoặc model không được huấn luyện trên kiểu dữ liệu này.

### Thêm system prompt để ép định dạng

![System prompt "Strictly follow the format" và output kết thúc bằng The FINAL ANSWER IS](tai-lieu/04-2-project-deep-research/slides/09-17m36s.jpg)

```python
prompt = few_shot_examples + f"Q: {question} \n A: "

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "Strictly follow the format of the examples provided."},
        {"role": "user", "content": prompt},
    ],
    temperature=0.9,
)
```

Giảng viên cũng đổi câu kết của các ví dụ thành `The FINAL ANSWER IS` (viết hoa) cho định dạng rõ hơn. Kết quả kết thúc bằng `The FINAL ANSWER IS: 15 cm.`, đúng như mong muốn.

> **Ý chính của giảng viên:** có trong tay một model tốt mà vẫn kiểm soát được hành vi và định dạng output, đó là điều few-shot CoT mang lại.

---

## 4. Few-shot CoT trên GPT-2

Phần này là optional nhưng giảng viên vẫn làm, vì thú vị khi xem chuyện gì xảy ra với **GPT-2**: một model chỉ pre-train, **không** instruction fine-tune, không qua reinforcement learning. Nó giỏi hoàn thành câu từng token, nhưng chắc chắn không phải reasoning model. Dữ liệu pre-train có thể có ít đoạn lập luận từng bước, nhưng không phải có chủ đích. Mục tiêu của notebook: kiểm tra xem riêng few-shot CoT có khơi ra được lập luận có cấu trúc từ một LLM không phải chat model hay không.

![Load GPT-2 bằng pipeline của Hugging Face](tai-lieu/04-2-project-deep-research/slides/10-20m16s.jpg)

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

- Phần "MPS stuff" chỉ để chạy nhanh hơn trên accelerator của Mac, có thể bỏ qua.
- `dtype=torch.float16`: load trọng số ở độ chính xác thấp hơn (16 bit thay vì 32 bit), mỗi tham số tốn ít byte hơn nên hiệu quả hơn.
- In `pipeline` ra chỉ thấy một object `TextGenerationPipeline`.

### Greedy decoding

![Output greedy của GPT-2 và cell top-p](tai-lieu/04-2-project-deep-research/slides/11-27m04s.jpg)

```python
greedy_out = pipeline(prompt, max_new_tokens=128, do_sample=False, use_cache=False)
print(greedy_out[0]["generated_text"])
```

- `do_sample=False` là **greedy decoding**: mỗi bước chọn token có xác suất cao nhất.
- `use_cache=False` là chi tiết nhỏ. Thực tế có thể bật cache cho hiệu quả hơn.
- GPT-2 chỉ dự đoán token tiếp theo: nó thấy chuỗi `Q: ... A: ...` và câu hỏi cuối, rồi "viết tiếp". Ta hy vọng phần viết tiếp là câu trả lời.

Mất 27,5 giây (backend transformers không được tối ưu, máy giảng viên không mạnh). Kết quả: `A: A rectangle has perimeter 40 cm and width 5 cm. The FINAL ANSWER IS: 6.5 cm.`, **sai**. Sau đó model lặp lại câu hỏi về bể nước. Đó là vấn đề quen thuộc của greedy search. GPT-2 nhỏ, không được huấn luyện trên dữ liệu đủ lớn, cộng thêm greedy decoding nên càng tệ.

### Sampling với top-p

```python
topp_out = pipeline(prompt, max_new_tokens=128, do_sample=True, top_p=0.9, temperature=0.8, use_cache=False)
print(topp_out[0]["generated_text"])
```

Chỉ cần đổi vài cờ là pipeline chuyển sang thuật toán decoding khác: `do_sample=True` kèm `top_p` (hoặc `top_k`), `temperature=0.8` để thêm sáng tạo. Giảng viên chạy lại vài lần (có lần đổi `top_p=0.5`) nhưng kết quả vẫn lộn xộn, có lần trộn cả câu hỏi về nước vào câu hỏi hình chữ nhật.

> **Ý chính của giảng viên:** điều thú vị là dù chỉ là model hoàn thành câu, GPT-2 **vẫn theo định dạng** "The FINAL ANSWER IS" và cố lập luận từng bước cho câu hỏi mới. Điều đó cho thấy chain-of-thought prompting mạnh đến mức nào, kể cả với model yếu.

---

## 5. Zero-shot CoT

![Paper Zero-shot-CoT (arXiv 2205.11916), Figure 1](tai-lieu/04-2-project-deep-research/slides/12-31m04s.jpg)

Zero-shot CoT không cần ví dụ. Paper *Large Language Models are Zero-Shot Reasoners* (arXiv 2205.11916) cho thấy chỉ cần thêm câu **"Let's think step by step."** là chất lượng câu trả lời cải thiện nhiều. Figure 1 so sánh bốn cách: few-shot, few-shot-CoT, zero-shot và zero-shot-CoT; chỉ cách có lập luận mới trả lời đúng câu hỏi về bóng golf.

![Code zero-shot CoT với llama3.2:3b](tai-lieu/04-2-project-deep-research/slides/13-32m56s.jpg)

```python
from openai import OpenAI

# Step 1: Write the question and a zero-shot CoT cue (e.g., "Let's think step by step.")
# Step 2: Build a single prompt string that includes brief role guidance plus the question
# Step 3: Call your Ollama or OpenAI client to get a response from llama3.2:3b
# Step 4: Print the chain and the final answer

client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")

question = "Why do we use neural networks to build LLMs?"

prompt = f"You are a knowledgable tutor. Answer the question. Question: {question} \n Let's think step by step."

MODEL = "llama3.2:3b"

response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": prompt}],
    temperature=0.1,
)
print(response.choices[0].message.content)
```

- Chỉ dẫn vai trò ("You are a knowledgable tutor") và câu hỏi được gộp vào cùng một prompt. Giảng viên nói đây **không phải cách tốt nhất**: thường nên tách chỉ dẫn cấp cao vào system prompt.
- Lần chạy đầu model trả lời "I'm ready to help. What is the question you'd like me to answer?" vì prompt lúc đó chưa chứa câu hỏi. Sửa lại thì chạy đúng.

![Output zero-shot CoT chia thành Step 1, Step 2...](tai-lieu/04-2-project-deep-research/slides/14-33m20s.jpg)

Output mở đầu bằng "let's break down the process step by step" rồi đi qua Step 1 (hiểu vấn đề), Step 2 (độ phức tạp của ngôn ngữ), Step 3 (giới thiệu neural network)… Việc model chia nhỏ và trả lời chi tiết hơn nhiều khả năng là nhờ câu "Let's think step by step".

---

## 6. Self-consistency

![Sơ đồ self-consistency (parallel sampling, best-of-N)](tai-lieu/04-2-project-deep-research/slides/15-36m40s.jpg)

**Nhắc lại** (xem [mục 5 bài giảng tuần 4](04-1-ly-thuyet-reasoning-model.md#5-inference-time-scaling-self-consistency-và-cách-chọn-câu-trả-lời-tốt-nhất)): self-consistency (paper của Google) trả lời câu hỏi "có base LLM, làm sao chi thêm compute lúc sinh để có output tốt hơn?". Gửi cùng prompt, cho model sinh nhiều lần **độc lập**, rồi với lĩnh vực dễ kiểm chứng như toán thì **majority voting** trên đáp án cuối. Ví dụ bốn lần sinh có ba lần ra 3 và một lần ra 1 thì chọn 3.

- Self-consistency là **trường hợp đặc biệt của best-of-N sampling**. Best-of-N tổng quát không nhất thiết dùng majority voting: có thể dùng một model riêng (như reward model) để chấm và chọn câu trả lời tốt nhất.
- Theo giảng viên, đây đã có thể coi là "suy nghĩ" ở một mức độ. Khi ChatGPT hiện "thinking", ta không biết bên dưới làm gì, nhưng về bản chất là dùng thêm compute để sinh thêm token, rồi chọn hướng nào đáng theo tiếp hoặc đáng hiện cho người dùng. Người dùng phải chờ đến khi mọi câu trả lời được sinh xong và thuật toán chọn xong.

Cần viết hai hàm: `cot_answer` sinh một chuỗi lập luận và **trích đáp án cuối**, và `self_consistent` chạy `cot_answer` nhiều lần rồi vote. Phải trích ra **một con số duy nhất**, vì majority voting chỉ là heuristic cố định: nếu để nguyên văn bản thì cùng một đáp án có thể được diễn đạt khác nhau và việc đếm sẽ hỏng.

### Hàm `cot_answer`

![cot_answer: prompt có "Therefore", regex trích đáp án](tai-lieu/04-2-project-deep-research/slides/16-47m12s.jpg)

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

- Để parse dễ, cần một **dấu hiệu rất riêng** cho đáp án cuối. Giảng viên chọn từ "Therefore". Prompt kết hợp mọi kỹ thuật vừa học: zero-shot CoT ("Let's think step by step") và yêu cầu định dạng cụ thể.
- Giảng viên thử nhiều phiên bản prompt. Có bản model viết "Therefore," rồi để trống; có bản thêm ví dụ "say Therefore, the final answer is 12". Bản cuối trên màn hình là "only include the final number after Therefore 15".
- Ông cố ý **tăng temperature** (thử 1.1, rồi 0.9). Với temperature thấp, model đủ tốt để luôn ra 12, nên sẽ không thấy giá trị của self-consistency.
- Regex chỉ là phần định dạng, giảng viên không giải thích kỹ: lấy phần chữ ngay sau "Therefore". Không tìm thấy thì trả `None`.
- Dù prompt yêu cầu chỉ ghi con số, output trên màn hình vẫn kết thúc bằng "Therefore (e.g. 12)." Model nhỏ không phải lúc nào cũng theo đúng định dạng.

> **Ý chính của giảng viên:** mục đích bài tập là hiểu cách cài đặt self-consistency và "model đang suy nghĩ" nghĩa là gì, không phải model trả lời đúng hay sai.

### Hàm `self_consistent`

![self_consistent dùng collections.Counter và kết quả vote](tai-lieu/04-2-project-deep-research/slides/17-53m36s.jpg)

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

- Mặc định sinh 10 lần, thử trước với 4.
- Bản nháp đầu dùng `max(set(answers), key=answers.count)`, sau đó đổi sang `collections.Counter`. Giảng viên thừa nhận phải tra tài liệu mới biết `most_common(1)[0]` trả về gì, và khuyên cứ tra "collections Counter Python" khi cần.
- **Lần chạy với 4 mẫu** (khoảng 36 giây, mỗi lần gọi khoảng 9 giây): ba lần ra 12. Lần khác biệt chỉ do lỗi định dạng; prompt tốt hơn hoặc thêm ví dụ few-shot vào system prompt sẽ tránh được.
- **Tăng temperature lên 1.1** thì model "sáng tạo" hơn, đôi khi đi sai hướng, và kết quả vote phân tán. Ảnh trên cho thấy `Counter({None: 2, '\\sqrt{144} = ... meaning the square root must be 12': 1, '**12**.': 1})`, chọn ra `None`: hai lần không parse được, hai lần còn lại đều ra 12 nhưng viết khác nhau nên không gộp được phiếu.

Muốn chuyển sang best-of-N tổng quát thì thay majority voting bằng **hệ chấm điểm riêng**, ví dụ gửi các câu trả lời cho một LLM nhẹ chấm rồi trả về câu có điểm cao nhất.

> **Ý chính của giảng viên:** cài đặt self-consistency thường chỉ là hai hàm, một hàm sinh và một hàm chạy hàm đó nhiều lần. Prompt đúng và temperature hợp lý thì nó chạy khá tốt, vì ta chi thêm compute để model thử nhiều hướng rồi chọn hướng nhất quán nhất. Llama 3.2 sinh ra chuỗi lập luận nhưng không phải thinking model: nó không tự suy nghĩ trước khi trả lời. Cơ chế này **ép** ra quá trình suy nghĩ đó.

---

## 7. Sequential revision

![Sơ đồ sequential revision (K=2)](tai-lieu/04-2-project-deep-research/slides/18-55m12s.jpg)

Trong sequential revision (xem [mục 7 bài giảng tuần 4](04-1-ly-thuyet-reasoning-model.md#7-inference-time-scaling-sequential-sampling)), thay vì sinh nhiều câu trả lời song song và độc lập, ta để LLM sinh một bản nháp rồi để **chính nó hoặc một LLM khác sửa lại**, lặp K lần. Ghi chú trên slide:

```text
For i in range(K):
  - LLM generates a response
  - either the same model (self-critique) or an external model checks the response and points out flaws.
  - the model is prompted with "Here is your draft and the feedback — please improve."
  - if the reward model says "good enough", break; otherwise go back to Critique and spend another round.
```

Thực tế giảng viên thấy K = 2 hoặc 3, tức một hai bước sửa. Về lý thuyết có thể tăng K. Đó là trade-off: tốn thêm compute nhưng nhiều khả năng có bản sửa tốt hơn.

### Bản nháp đầu tiên

![sequential_revision: bản nháp đầu và messages cho vòng sửa](tai-lieu/04-2-project-deep-research/slides/19-59m36s.jpg)

```python
MODEL = "llama3.2:3b"

def sequential_revision(question: str, max_steps: int = 3) -> str:
    message = [
        {"role": "system", "content": "You are a helpful assistant. Keep your answers clearn and correct."},
        {"role": "user", "content": question},
    ]

    draft = client.chat.completions.create(
        model=MODEL,
        messages=message,
        temperature=0.1,
    ).choices[0].message.content.strip()
    ...
```

("clearn" là lỗi gõ trên màn hình.) Lần đầu, giảng viên chỉ in `draft` để kiểm tra lời gọi chạy được.

### Role `assistant`

![Tiktokenizer: system, user và assistant được định dạng bằng token đặc biệt](tai-lieu/04-2-project-deep-research/slides/20-60m16s.jpg)

Vòng sửa dùng thêm role **`assistant`**. Trên Tiktokenizer (model GPT-4) có system prompt, user prompt và assistant. Assistant dùng để **giữ lịch sử hội thoại**: trong lịch sử có câu hỏi của người dùng và câu trả lời của model, và tag assistant tách hai phần đó. Bản nháp do model sinh ra nên được gửi đi dưới dạng assistant message, để model biết đó là câu trả lời của chính nó. (Xem thêm phần [role system, user](03-2-project-agent-hoi-web.md#các-role-system-user-là-gì-có-role-nào-khác) ở Project 3.)

### Vòng lặp sửa

![Vòng for sửa bản nháp](tai-lieu/04-2-project-deep-research/slides/21-61m44s.jpg)

```python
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

Mọi lời gọi sau đều có system prompt yêu cầu rõ ràng và chính xác hơn, kèm câu hỏi gốc, bản nháp hiện tại (assistant) và yêu cầu sửa. Mỗi vòng, `draft` được cập nhật và gửi lại. Giảng viên dán phần này từ lời giải để giữ khớp với bản sẽ phát hành.

![Draft 1 và Draft 2 của bài toán hình chữ nhật](tai-lieu/04-2-project-deep-research/slides/22-62m24s.jpg)

Draft 1 bắt đầu "To find the area of the rectangle, we need to determine its dimensions", đặt chiều rộng `w`, giải `30 = 2(2w + w)`, `w = 5`, chiều dài 10, diện tích 50 cm². Draft 2 mở đầu khác ("To solve this problem, we can start by setting up an equation…"), Draft 3 tiếp tục chỉnh lại. Giảng viên không kiểm tra đáp án, chỉ minh hoạ ý tưởng.

> **Ý chính của giảng viên:** đây là một cách thinking model hoạt động: bên dưới, chúng liên tục chỉnh bản nháp cho tốt hơn, xong mới hiện câu trả lời cuối. Trong lúc đó giao diện chat hiện biểu tượng "thinking", một số model mở thì hiện cả quá trình suy nghĩ.

---

## 8. Tree of Thoughts

![Sơ đồ Tree of Thoughts so với IO, CoT và CoT-SC](tai-lieu/04-2-project-deep-research/slides/23-64m56s.jpg)

Tree of Thoughts (ToT) phức tạp hơn. Ở mỗi bước ta có một tập lời giải dở dang, và cố gắng **tỉa cây** hiệu quả: nhánh nào không lý tưởng hoặc đi sai hướng thì dừng, nhánh tốt thì đi tiếp. Thứ quan trọng nhất ToT cần là **một hàm chấm điểm**: cho câu hỏi và một lời giải dở dang, cho biết lời giải đó có khả năng dẫn đến kết quả tốt đến đâu. Lý thuyết ở [mục 6 bài giảng tuần 4](04-1-ly-thuyet-reasoning-model.md#6-inference-time-scaling-tree-of-thoughts-và-các-chiến-lược-search).

So với self-consistency, ToT không khác nhiều về bản chất, chỉ **hiệu quả hơn**: self-consistency sinh N chuỗi một cách "mù quáng" và đến cuối mới xét chuỗi nào tốt; ToT cũng bắt đầu với N nhánh hoặc hơn, nhưng mỗi khi sinh thêm một bước thì tỉa bớt các hướng xấu. Với cùng một lượng compute, ToT nhiều khả năng cho kết quả tốt hơn vì khám phá được nhiều nhánh hơn ("more efficient due to pruning", như ghi trên sơ đồ).

Phần code này thiên về thuật toán, ít liên quan đến AI, nên giảng viên dán sẵn rồi giải thích.

### Ví dụ 1: Word Ladder (không dùng LLM)

![tree_of_thought cho bài Word Ladder](tai-lieu/04-2-project-deep-research/slides/24-69m20s.jpg)

Bài Word Ladder: cho một tập từ vựng, từ nguồn và từ đích, tìm chuỗi từ đi từ nguồn đến đích, mỗi bước chỉ đổi **một ký tự**. Bài này có lời giải thuần cấu trúc dữ liệu và giải thuật (ví dụ quy hoạch động). Ở đây nó chỉ để **luyện cách dựng cây và theo dõi lời giải dở dang**; ví dụ này không dùng LLM.

```python
def neighbors(word, vocabulary):          # dòng def bị cuộn khuất, tên tham số theo lời giảng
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
- `frontier` giữ **tất cả lời giải dở dang** còn đang xét. Mỗi độ sâu: mở rộng mỗi đường đi thêm một bước thành `candidates`, chấm điểm bằng heuristic **khoảng cách chỉnh sửa (số ký tự khác) đến đích**, sắp xếp, giữ top `beam_width` (4).
- Trong bài toán dùng LLM, bước chấm điểm có thể là một LLM. Khi có đường đi chạm đích thì dừng.

Kết quả: `['hit', 'hot', 'dot', 'dog', 'cog']`, mỗi bước đúng một ký tự khác nhau.

### Ví dụ 2: ToT tổng quát dùng LLM

Giờ dùng LLM với một câu hỏi mở: *"Design a plan for a weekend science workshop for 12-yeas-old."* (lỗi gõ trên màn hình). Cây có độ sâu 2, độ rộng 2.

![propose_thoughts: LLM đề xuất k suy nghĩ tiếp theo](tai-lieu/04-2-project-deep-research/slides/25-74m00s.jpg)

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

`propose_thoughts` là bước **mở rộng**: cho câu hỏi và trạng thái hiện tại, đề xuất tối đa k suy nghĩ tiếp theo. "Một suy nghĩ" nghĩa là gì thì để LLM tự quyết, và phần lớn thời gian nó làm khá ổn.

![score_state: LLM chấm từ 1 đến 10, có giá trị dự phòng 5](tai-lieu/04-2-project-deep-research/slides/26-117m44s.jpg)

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

Ở đây dùng cùng một model cho cả hai việc. Thực tế có thể khác: model chấm điểm có thể là model chuyên chấm, một reward model, hoặc ít nhất là một model rất nhẹ, vì chấm điểm dễ hơn sinh. Chọn model nào tuỳ bài toán. (Giảng viên nói "rate from zero to 10", màn hình ghi 1-10.)

![tree_of_thoughts và kết quả Best solution (score 8)](tai-lieu/04-2-project-deep-research/slides/27-105m28s.jpg)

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

question = "Design a plan for a weekend science workshop for 12-yeas-old."
solution, score = tree_of_thoughts(question)

print(f"Best solution (score {score}):\n{solution}")
```

Cấu trúc giống hệt bản Word Ladder: `frontier` ban đầu rỗng; mỗi độ sâu, với mỗi lời giải dở dang, đề xuất suy nghĩ, ghép thành trạng thái mới, chấm điểm, thêm vào ứng viên; sắp xếp và giữ top `width`. Có thể thêm cơ chế lọc khác, rất linh hoạt. Cuối cùng lấy phần tử điểm cao nhất trong `frontier`.

Chạy mất khoảng 1 phút 37 giây trên máy giảng viên (dùng Colab có GPU hay TPU sẽ nhanh hơn nhiều). Kết quả: **Best solution (score 8)**, mở đầu "Here's a possible direction to consider: **Next Thought 1: Focus on Hands-on Experiments**". Model đã khám phá nhiều lời giải, chấm điểm từng cái và chọn cái tốt nhất. Đây là một cách nữa để đưa "suy nghĩ" vào LLM không biết suy nghĩ.

---

## 9. Training reasoning model: STaR, ORM và PRM

Buổi này **không** huấn luyện model, vì cần compute và hạ tầng. Notebook chỉ có giải thích và pseudocode. Training-time technique là bắt đầu từ base model rồi **cập nhật tham số** để nó thành thinking model. Ví dụ tiêu biểu là **DeepSeek-R1**: khi được hỏi, nó sinh token trong tag thinking trước, rồi mới sinh câu trả lời cuối. Lý thuyết ở [mục 8](04-1-ly-thuyet-reasoning-model.md#8-training-with-reasoning-1-train-với-cot-data-star) và [mục 9](04-1-ly-thuyet-reasoning-model.md#9-training-with-reasoning-2-rl-với-reward-model-orm-prm) bài giảng tuần 4.

![Phần 3.1 CoT Training và pseudocode STaR](tai-lieu/04-2-project-deep-research/slides/28-79m20s.jpg)

**CoT training / STaR (Self-Taught Reasoner):** thay vì dạy model chỉ xuất đáp án cuối, huấn luyện trên bộ ba (question, rationale, answer) để model nội tại hoá cách lập luận nhiều bước. Với tác vụ multi-hop, model fine-tune trên rationale thường chính xác và ổn định hơn. Quy trình theo notebook: thu thập câu hỏi và đáp án đúng → dùng LLM mạnh sinh lập luận từng bước kết thúc bằng đáp án đúng → lọc bỏ rationale sai hoặc kém → định dạng bộ ba để SFT → fine-tune → lặp lại để cải thiện prompt, chất lượng dữ liệu và huấn luyện lại.

```python
# Pseudocode (STaR loop)
# for round in 1 ... iters:
#     STEP 1: self-generate reasoning (teacher creates rationale + answer)
#     STEP 2: keep only correct, high-quality traces
#     STEP 3: fine-tune student on (question, rationale, answer) data
```

Đây là một vòng lặp: model mới lại sinh rationale tốt hơn, nên nó ngày càng giỏi suy nghĩ.

![Bảng ORM, PRM, RLHF và pseudocode RL](tai-lieu/04-2-project-deep-research/slides/29-80m08s.jpg)

**Reward model + RL:** huấn luyện một model riêng để chấm hoặc xếp hạng output, rồi dùng điểm đó làm tín hiệu phản hồi để tinh chỉnh policy model.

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

---

## 10. Deep research agent với DeepSeek-R1

![Phần 4 của notebook: A Deep Research Agent](tai-lieu/04-2-project-deep-research/slides/30-81m44s.jpg)

Phần này giống project tuần trước, khác ở chỗ chuyển sang **reasoning model** (DeepSeek-R1). Deep research là một tác vụ nghiên cứu: tìm nhiều trang web, thu thập thông tin rồi đưa ra kết quả cuối. Muốn làm tốt thường cần model **suy nghĩ trước**; trong lúc suy nghĩ, nó có thể tìm ra nên dùng truy vấn nào, tìm trang nào, thu thập thông tin gì. Vì vậy deep research thường dùng reasoning model.

Theo notebook: agent ghép một reasoning model (ví dụ `deepseek-r1`) với tool tìm kiếm web và theo mẫu ReAct (reason → tool → observation): (1) model suy luận và quyết định dùng tool, (2) agent tìm kiếm và đưa các đoạn trích đã rút gọn trở lại làm context, (3) lặp đến khi model trả lời hoặc chạm giới hạn số bước. Notebook dùng `AgentType.OPENAI_FUNCTIONS`, giấu vòng lặp bên trong agent của LangChain.

### Tool tìm kiếm

![ddg_search và đối tượng Tool của LangChain](tai-lieu/04-2-project-deep-research/slides/31-82m48s.jpg)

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

- Code gần như giống tuần trước, nhưng lần này lấy **phần nội dung** (`body`) của mỗi kết quả thay vì tiêu đề và link (so với [`search_web` ở Project 3](03-2-project-agent-hoi-web.md#6-perplexity-style-web-search)).
- Đây là **cách thứ hai** để tạo tool: thay vì decorator `@tool`, import `Tool` từ `langchain.tools` và tạo object tường minh với `name`, `func`, `description`. Từ đó LangChain sinh được schema cho tool.

### Agent

![Khởi tạo agent với deepseek-r1:8b và OPENAI_FUNCTIONS](tai-lieu/04-2-project-deep-research/slides/32-83m36s.jpg)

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

### `OPENAI_FUNCTIONS` khác `ZERO_SHOT_REACT_DESCRIPTION` thế nào?

Tuần trước dùng `ZERO_SHOT_REACT_DESCRIPTION`: định dạng ReAct được **ép qua prompt** (bảo model "khi muốn gọi tool thì theo mẫu này"). `OPENAI_FUNCTIONS` là một khung khác: nó mong đợi một model **đã được huấn luyện cho tool calling**. Model như vậy đã biết, khi được đưa một tập tool, phải chọn tool nào và yêu cầu gọi tool theo định dạng nào, thường là **JSON**. Vòng lặp vẫn như cũ; khác biệt nằm ở **cách parse**, vì LLM thể hiện ý định gọi tool theo định dạng khác và LangChain đã biết cách parse đúng. Ở phần hỏi đáp, giảng viên giới thiệu trang **OpenAI function calling guide** để đọc thêm.

### Kết quả

Chạy trên laptop mất vài phút (sau 2 phút 25 giây máy bắt đầu kêu to). Terminal có cảnh báo `LangChainDeprecationWarning` cho `ChatOllama`, không ảnh hưởng kết quả.

![Output của DeepSeek-R1 với tag think và câu trả lời cuối](tai-lieu/04-2-project-deep-research/slides/33-88m48s.jpg)

DeepSeek-R1 được huấn luyện để suy nghĩ: nó vẫn là model dự đoán token tiếp theo, nhưng luôn bắt đầu bằng `<think>`. Trong phần think, model viết "Okay, user is asking about the best resources to learn machine learning for 2025…", rồi xét "best" nghĩa là gì, đưa ra một cách tiếp cận có hệ thống (toán nền tảng, nền tảng học có lộ trình, thư viện và framework, paper nghiên cứu). Đến một lúc nó quyết định cần tìm web và sinh yêu cầu gọi tool dạng JSON; LangChain gửi request, lấy kết quả, đưa lại cho DeepSeek-R1 để sinh tiếp. Sau `</think>` là câu trả lời cuối: bắt đầu với toán nền tảng nếu cần, rồi học một khoá nhập môn như của Andrew Ng hoặc Fast.ai… Theo giảng viên, nhiều chi tiết trong đó lấy từ kết quả tìm kiếm web.

(Ghi chú của người biên soạn: trên màn hình, phần think viết "they're looking ahead two years", tức model ngầm cho rằng hiện tại là năm 2023. Ngoài ra, theo thư viện Ollama, tag `deepseek-r1:8b` là bản distill chạy trên model nền nhỏ hơn, không phải DeepSeek-R1 gốc. Giảng viên chỉ gọi nó là "DeepSeek R1 8 billion".)

### (Optional) Multi-agent deep research

![Phần optional: parallel_research](tai-lieu/04-2-project-deep-research/slides/34-110m00s.jpg)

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

Giảng viên không cài đặt phần này. Trong thực tế, deep research là **multi-agent**: nhiều sub-agent, mỗi cái tự tìm web và thu thập thông tin, và một **lead agent** (đôi khi gọi là lead researcher) điều phối, gom kết quả của các sub-agent, làm sạch rồi trả về. Notebook gợi ý các vai trò như Planner, Searcher, Summarizer, Verifier, ví dụ Planner → Researcher → Writer. Xem thêm [mục 12 bài giảng tuần 4](04-1-ly-thuyet-reasoning-model.md#12-deep-research-reasoning-model-kết-hợp-tool).

---

## 11. Hỏi đáp

### Tài liệu chia sẻ trước phần hỏi đáp

![PDF "Topic 21: LLM Security" với danh sách link](tai-lieu/04-2-project-deep-research/slides/35-90m48s.jpg)

Nhiều học viên xin tài liệu về AI security và các chủ đề khác, nên giảng viên đã tự chọn lọc link và làm thành các file PDF theo chủ đề (ví dụ **Topic 21: LLM Security**, có prompt injection, OWASP Top 10 cho LLM…), sẽ phát hành sớm. Có cả chủ đề như context engineering.

![OpenAI Platform: Function calling guide](tai-lieu/04-2-project-deep-research/slides/36-92m48s.jpg)

Muốn hiểu thêm về model được huấn luyện để gọi hàm theo định dạng JSON (phần `OPENAI_FUNCTIONS`), đọc **OpenAI function calling guide**.

### Muốn tự huấn luyện model thì quy trình thế nào?

- **Pre-training từ đầu:** tạo một neural network (thường là decoder-only transformer; Hugging Face và nhiều nền tảng cho import sẵn, chỉ cần đặt hyperparameter), trọng số ban đầu ngẫu nhiên. Tạo data loader: text đi qua tokenizer thành chuỗi token. Trong vòng lặp, đưa một đoạn token độ dài cố định cho model dự đoán token tiếp theo; dựa vào độ chính xác của xác suất, **optimizer** cập nhật tham số, cho đến khi xác suất token tiếp theo đủ tốt trên dữ liệu huấn luyện. (Xem lại [tuần 1](01-1-ly-thuyet-nen-tang-llm.md).)
- Học viên nói thêm rằng công ty thường bắt đầu từ một model mở đã pre-train rồi tiếp tục huấn luyện với dữ liệu của mình (như STaR) hoặc với reward model.

![nanochat: vòng lặp huấn luyện trong scripts/base_train.py](tai-lieu/04-2-project-deep-research/slides/37-94m48s.jpg)

Giảng viên giới thiệu repo **nanochat** của Andrej Karpathy: cài đặt rất sạch và tối giản. Vòng lặp huấn luyện trong `base_train.py` là vòng lặp cố định dùng chung cho pre-training và SFT, chỉ khác dữ liệu. Repo còn có mid-training (giống pre-training nhưng đơn giản hơn), tokenizer, chat web, SFT và phần RL dùng **GRPO** (thuật toán RL đơn giản hơn, hội tụ nhanh hơn, do DeepSeek đề xuất). Tài liệu thứ hai là Smol Training Playbook đã nói ở đầu buổi (thời gian đọc ước tính 2–4 ngày).

Học viên hỏi thêm về kỹ thuật ghép một model riêng vào model đã pre-train rồi cho dữ liệu đi qua cả hai. Học viên không nhớ tên; giảng viên hứa sẽ chia sẻ tài liệu.

### Self-consistency là "song song" mà code lại dùng vòng `for`?

Đúng, code chưa song song hoá. Thực tế có thể dùng nhiều thread, hoặc song song trên nhiều máy hay GPU node: gửi các lời gọi `cot_answer` đến GPU rồi gom kết quả rất nhanh. Nhưng "parallel" trong **parallel sampling** không nói về song song hoá tính toán, mà nói các mẫu **độc lập** với nhau, không phải mẫu tuần tự. Dù cài bằng vòng `for` kém hiệu quả nhất, các mẫu vẫn được lấy "song song" theo nghĩa đó.

### Word Ladder có từ vựng, LLM lấy "từ vựng" ở đâu?

Đó chỉ là cách đặt bài toán khác nhau. Với Word Ladder luôn có từ vựng; nếu đi theo hướng LLM thì có thể đưa từ vựng vào context cùng câu hỏi và lời giải dở dang, rồi hỏi LLM khả năng dẫn đến lời giải tốt. Ví dụ ToT tổng quát là câu hỏi mở, không có lời giải cố định, nên không có từ vựng; ta dựa nhiều hơn vào phán đoán của LLM khi chấm điểm.

### ToT dùng vào việc gì? Chọn độ sâu và độ rộng thế nào?

![Sơ đồ Tree of Thoughts trên Excalidraw](tai-lieu/04-2-project-deep-research/slides/38-104m40s.jpg)

- ToT vẫn là một kỹ thuật inference-time scaling: để model suy nghĩ nhiều hơn và tìm ra lời giải tốt hơn trước khi hiện cho người dùng. Lúc nào muốn chi thêm compute để có output tốt hơn thì dùng được. Lợi ích so với self-consistency là hiệu quả hơn nhờ tỉa nhánh sớm.
- Không có con số chuẩn. Cây tăng theo **hàm mũ**: mỗi nút mở rộng 10 suy nghĩ thì mỗi tầng nhân 10. Giảng viên chưa thấy thực tế dùng độ sâu rất lớn như 15, thường là khoảng 5–10, và cũng chưa thấy mở rộng tới 100 suy nghĩ mỗi nút. Mỗi lần mở rộng là một request gửi LLM, mà LLM thì đắt, nên có nhiều trade-off.
- **Độ sâu** (vòng `for` ngoài cùng) và **độ rộng** (số suy nghĩ mới mỗi nút) là hai tham số chính kiểm soát không gian search. Chúng do **ta** kiểm soát, thuộc hệ thống search, không liên quan đến LLM. LLM chỉ xuất hiện ở hai chỗ: đề xuất suy nghĩ và chấm điểm. Nó không biết gì về cơ chế search bên ngoài.

Câu hỏi về `max_depth`, `beam_width` và `frontier` được nhắc lại ở phút 126: độ sâu là cây sâu đến đâu; `frontier` giữ mọi lời giải dở dang **còn hy vọng**, bỏ những cái hết hy vọng, chủ yếu dựa trên điểm (có thể thêm ngưỡng số lượng tối đa).

Ở phút 150, học viên hỏi vì sao trên sơ đồ không phải nút nào cũng có đủ hai con. Giảng viên nói lời giải cần sửa nhỏ: trong bản tổng quát, `width` được dùng làm số suy nghĩ đề xuất mỗi nút (`k=width`); còn trong Word Ladder, ta liệt kê mọi cách mở rộng rồi giữ top `beam_width`. Beam width là **ngưỡng tối đa**: nếu chỉ có ba ứng viên thì cả ba được giữ, nên một nút có thể có từ 0 đến 4 con. (Ghi chú của người biên soạn: theo code trên màn hình, `scored[:beam_width]` và `new_frontier[:width]` giữ top theo điểm trên **toàn bộ** ứng viên của cả tầng, không phải theo từng nút.)

### Nhiều kỹ thuật như vậy, khi nào dùng cái nào?

![Paper Scaling LLM Test-Time Compute Optimally (arXiv 2408.03314)](tai-lieu/04-2-project-deep-research/slides/39-116m08s.jpg)

Lĩnh vực thay đổi rất nhanh, nhưng có một nghiên cứu của DeepMind, *Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters* (arXiv 2408.03314):

- **Câu hỏi dễ hơn:** sequential revision thường tốt hơn, vì model nhiều khả năng đi đúng hướng ngay lần đầu, chỉ cần sửa tiếp.
- **Câu hỏi rất khó** (code hay toán rất khó): parallel sampling tốt hơn, vì model cần cơ hội khám phá nhiều ý tưởng song song. Với sequential revision, một khi đã có bản nháp đầu thì model không có cách nào thoát khỏi nó, chỉ có thể sửa tiếp.

### Có case study hay best practice cho chiến lược agentic AI ở doanh nghiệp?

Giảng viên sẽ tìm. Ông đã gom link theo nhiều chủ đề và sẽ chia sẻ sớm. Vấn đề là không có công thức hay chiến lược duy nhất, mọi thứ phụ thuộc rất nhiều vào bối cảnh.

### Việc chấm điểm hoạt động thế nào? Câu hỏi mở thì sao?

Ta không chấm, **LLM chấm**: đưa câu hỏi và lời giải dở dang kèm prompt cụ thể (như `score_state` ở trên: "Rate from 1-10 how promising…"), model chấm dựa trên phán đoán từ quá trình huấn luyện. Các AI lab như OpenAI có **reward model** riêng, được huấn luyện chuyên để chấm lời giải và lời giải dở dang. LLM thường đủ cho bài đơn giản, nhưng với bài khó như đề Olympiad thì cần model chấm chuyên biệt.

![Thử hỏi ChatGPT "which answer is better?"](tai-lieu/04-2-project-deep-research/slides/40-120m24s.jpg)

Với câu hỏi mở (triết học, lịch sử…), model được kỳ vọng có hiểu biết rộng về thế giới vì được huấn luyện trên dữ liệu internet, nên nhìn chung biết câu trả lời nào tốt hơn. Ví dụ đưa ChatGPT hai lời giải và hỏi "which answer is better?", kể cả với ví dụ rất chuyên biệt, nó vẫn biết. Với viết sáng tạo, nó biết mẫu nào thường tốt hơn và tìm các mẫu đó trong câu trả lời.

Câu hỏi tiếp: "không thể phục hồi" nghĩa là gì? Giải thích như ở phần trên: với một câu Olympiad toán rất khó, nếu lời giải đầu đi sai hướng thì các vòng sửa sau chỉ làm nó "đẹp hơn", không cứu được. Với parallel sampling, các mẫu độc lập nên một lần sai không ảnh hưởng các lần khác.

### Ollama chạy quá chậm trên máy cũ hoặc trên Colab

Chạy chậm trên CPU là chuyện bình thường. Học viên thử chạy Ollama trong background thread trên Colab có GPU nhưng vẫn mất khoảng 10 giây mỗi lần. Giảng viên chưa thử Ollama trên Colab, sẽ tái hiện lại trên Colab trước, rồi tìm cách tăng tốc. GPU hay TPU runtime đều phải đủ nhanh.

### Lỗi không tìm thấy model `deepseek-r1:8b` dù đã pull

Nhiều khả năng do sai tên hoặc chính tả, vì phần tên khá nhạy cảm. Nếu dùng đúng tên như trong `ollama list` thì thường chạy được. Giảng viên đề nghị gửi ảnh chụp lên kênh để xem.

### ToT luôn tốt hơn CoT-SC? Caching thì sao?

Đúng, ToT là bản cải tiến của CoT-SC, **với điều kiện chi cùng một lượng compute**.

![vLLM: Automatic Prefix Caching](tai-lieu/04-2-project-deep-research/slides/41-130m00s.jpg)

Về caching cho các lời gọi giống nhau, giảng viên giới thiệu trang **vLLM Automatic Prefix Caching**: blog chi tiết về cách caching hoạt động, lợi ích, cách cài đặt thực tế, cả KV cache block. (Xem thêm [câu hỏi về cache ở Project 3](03-2-project-agent-hoi-web.md#có-cache-context-không).)

### Tìm model hỗ trợ tool calling trên Hugging Face thế nào?

![Ollama: lọc model theo Tools](tai-lieu/04-2-project-deep-research/slides/42-132m24s.jpg)

Giảng viên đã mất khoảng 20 phút tìm cách nhưng chưa có kết luận. Ollama tiện vì giao diện có sẵn bộ lọc thinking model và tools model (không rõ họ cập nhật đến đâu, nhưng là điểm khởi đầu tốt). Trên Hugging Face, ông chưa thấy cách dễ. Cách ông vẫn làm là vào trang của từng model (như các model Kimi mới) đọc chi tiết xem họ có ghi rõ tool calling không. Khó hơn nữa là có lab phát hành model mà không nói rõ có fine-tune cho tool calling hay không.

### Nên đầu tư "giàn giáo" quanh model nhỏ hay trả tiền API model mạnh?

Học viên nhìn từ góc kiến trúc: ToT và các kỹ thuật trên là "giàn giáo" (scaffold) giúp model kém mạnh cho output tốt hơn, nhưng thêm độ phức tạp. Khi nào nên làm thay vì gọi API của model trưởng thành hơn? Quan điểm cá nhân của giảng viên:

- Với startup nhỏ, hãy làm **nhanh nhất có thể**. Lần lặp đầu không cần hệ thống search tốt nhất, chỉ cần thứ chạy được và đơn giản nhất (kiểu MVP).
- Có rồi thì **đánh giá**, xem nó tốt đến đâu và muốn tốt hơn bao nhiêu. Đôi khi chỉ cần đổi sang LLM tốt hơn; đôi khi thêm self-consistency; đôi khi làm Tree of Thoughts.

![Paper: Enhancing Reasoning through Process Supervision with Monte Carlo Tree Search (arXiv 2501.01478)](tai-lieu/04-2-project-deep-research/slides/43-135m28s.jpg)

- Theo giảng viên, các công ty như OpenAI nhiều khả năng **không** dùng Tree of Thoughts, vì đó là cách khá "ngây thơ" để duyệt không gian search. Thực tế họ dùng **Monte Carlo tree search** và các biến thể nâng cao. Trên màn hình là paper *Enhancing Reasoning through Process Supervision with Monte Carlo Tree Search* (arXiv 2501.01478).
- Chưa có chatbot nào mà bắt đầu ngay bằng hệ thống Monte Carlo tree search tốt nhất là chiến lược sai. Phải **làm dần**: bắt đầu đơn giản, nếu không ổn thì tìm hiểu vì sao (model chưa đủ tốt hay thực sự cần chain of thought), rồi mới tiến từng bước.

Câu hỏi tiếp: có thể làm một **router** thông minh chọn kỹ thuật nào cho từng câu hỏi không? Routing nhìn chung rất mạnh, và Project 5 có thành phần routing. Ở đâu thấy LLM có thể giúp ra quyết định thì dùng LLM làm router với system prompt chi tiết. Tuy nhiên giảng viên chưa thấy ai dùng router để chọn giữa các kỹ thuật inference-time; có thể chạy được, thậm chí tốt hơn, nhưng ông không biết.

### Thinking có dùng được cho ứng dụng real-time không?

![ChatGPT 5 Thinking suy nghĩ 24 giây trước khi trả lời](tai-lieu/04-2-project-deep-research/slides/44-139m44s.jpg)

Tuỳ cách định nghĩa real-time. Trên ChatGPT, chế độ Instant (không suy nghĩ) gõ "how to travel to moon?" là bắt đầu trả lời ngay. Chế độ Thinking với cùng câu hỏi thì phải ngồi chờ; OpenAI có hạ tầng rất tốt và tối ưu nhiều, nhưng lần này vẫn mất 24 giây. Hôm trước giảng viên dùng bản Pro, mỗi câu hỏi mất khoảng 15 phút. Đó là bản chất: thêm cơ chế suy nghĩ nghĩa là thêm compute lúc inference, nên không thể không chờ.

Các hãng cũng làm **bất đồng bộ**: hỏi bản Pro rồi đóng tab hay laptop, khi xong thì nhận thông báo trên điện thoại. Điều này cần thiết vì càng thêm compute lúc inference thì càng lâu, phải có cách báo lại cho người dùng.

### Ở công ty AI lớn, ai làm phần ML và ai làm phần software?

Tuỳ quy mô. Ở công ty lớn thường có các nhóm riêng:

- **Research:** nghiên cứu, không quan tâm ý tưởng có triển khai được vào sản phẩm hay không, chỉ quan tâm đẩy xa giới hạn (ví dụ reasoning tốt hơn).
- **Machine learning / AI engineer:** thu thập và làm sạch dữ liệu, kiến trúc model, huấn luyện, đánh giá.
- **Nhóm triển khai:** nhận model đã huấn luyện và đánh giá để deploy, lo hạ tầng, hiệu quả, monitoring, observability.

Công ty nhỏ có thể gộp các phần này. Giảng viên chia sẻ hai năm gần đây ông chủ yếu huấn luyện model sinh ảnh và video quy mô lớn, trước đó làm hệ thống search và recommendation ở quy mô lớn, và dần chuyển sang vai trò lãnh đạo nhiều hơn.

Câu hỏi về dự án mã nguồn mở để thực hành sau khoá học: giảng viên muốn nghiên cứu thêm và đề nghị học viên đăng câu hỏi lên kênh general discussion để trả lời cho mọi người. Về khác biệt giữa người quản lý kỹ sư phần mềm và người quản lý kỹ sư AI, ông nói không muốn khái quát, chỉ chia sẻ quan sát: PM và engineering manager không có nền kỹ thuật làm AI đôi khi **đánh giá quá cao** những gì AI làm được (lạc quan, điều đó cũng tốt), còn người thiên về phần mềm thường cân nhắc dùng phần mềm truyền thống song song với AI. Có lẽ ở giữa là tốt nhất.

### Vì sao vòng sửa phải gửi lại câu hỏi gốc?

![Tiktokenizer: hội thoại có system, user, assistant, user](tai-lieu/04-2-project-deep-research/slides/45-154m40s.jpg)

Học viên dán cùng nội dung vào ChatGPT nhưng không kèm câu hỏi gốc. Giảng viên giải thích: trong ChatGPT, câu hỏi luôn được định dạng thành user prompt ở bên dưới. Trên Tiktokenizer, nhập system "You are a helpful assistant", user "What is your name?", assistant "My name is chatgpt", user "why chatgpt?": model thấy **toàn bộ** chuỗi đó, kể cả câu hỏi ban đầu. Đó là cách giữ lịch sử hội thoại. Trong sequential revision cũng vậy: theo bài giảng, ở bước sửa vẫn gửi kèm câu hỏi gốc.

### Theo kịp tin tức AI thế nào?

![Hugging Face Daily Papers, xem theo tháng](tai-lieu/04-2-project-deep-research/slides/46-157m44s.jpg)

Giảng viên cũng không theo kịp hết. Gợi ý của ông:

- Một **newsletter AI** để nắm tin, ví dụ Superhuman hay **TLDR AI**.
- Blog của các lab.
- Trang tổng hợp paper theo ngày, tuần, tháng; chọn xem theo tháng và đọc các paper có nhiều vote. Giảng viên nói là "papers with code", nhưng trang mở trên màn hình là **Hugging Face Daily Papers** (`huggingface.co/papers/month/2025-10`).

Ông cũng đã chia sẻ một thread liệt kê các nguồn, học viên có thể đăng câu hỏi và tag ông.

### Output bị cắt cụt giữa câu

Do tham số **số token tối đa**. Ví dụ `max_new_tokens=128` cho GPT-2; đặt 20 thì đến token thứ 20 vòng sinh dừng và câu trông như bị cắt. Backend hay API LLM nào cũng có tham số này, nên đặt giá trị hợp lý cho use case.

### Tên model như `Q4_K_M` nghĩa là gì?

![Ollama: qwen3-vl với các kích thước 2B đến 235B](tai-lieu/04-2-project-deep-research/slides/47-160m56s.jpg)

Cách đặt tên tuỳ bên host, nên tốt nhất là đọc tài liệu. Ví dụ `qwen3-vl`: "3" là phiên bản Qwen (Qwen, Qwen2, 2.5, rồi 3), "VL" là vision-language model hiểu được ảnh và video (bản thuần LLM chỉ là Qwen3), các con số như 8b là số tham số. Chữ **Q** thường chỉ **quantized**: đổi độ chính xác của tham số để model hiệu quả hơn. Model quantize chạy nhanh hơn nhưng kém chính xác hơn; có cả một hướng nghiên cứu để quantize mà vẫn giữ độ chính xác. Đó là trade-off.

### Kỹ năng nào có giá trị trong 10 năm tới?

Giảng viên nói 10 năm là quá khó đoán, đến hai ba năm ông cũng không đoán được, và câu trả lời còn tuỳ góc nhìn (founder, người dùng AI hay người xây AI). Xu hướng ông thấy: nhiều công ty đầu tư đưa **AI vào robotics**, cho cả mục đích cá nhân lẫn mục đích khác.

### Khi nào chatbot nên chuyển cho nhân viên thật?

Giảng viên không trả lời ngay được, nhưng hướng của ông luôn bắt đầu từ **đánh giá**: theo dõi và nghiên cứu chi tiết agent làm thế nào ở từng bước hội thoại (có luôn tốt ở một hai lượt đầu không, đến bước nào thì bắt đầu hỏng hoặc người dùng bắt đầu phàn nàn), cộng với phản hồi người dùng. Từ đó biết khi nào nên chuyển cho người thật. Câu trả lời rất phụ thuộc bối cảnh.

### Sau khoá học còn hỏi được không?

Một mục đích của khoá học là cộng đồng. Quyền truy cập portal và Discord được giữ trọn đời. Giảng viên khuyến khích mọi người không chỉ hỏi mà còn giúp nhau trả lời và chia sẻ tài liệu; sau khi khoá kết thúc, mọi người là một nhóm bạn cùng giúp đỡ nhau.

---

## 12. Tóm tắt nhanh

- **Project 4** xây một hệ thống deep research đơn giản: **deep research = agent + reasoning LLM**. Môi trường conda `deep_research` (thêm `torch`, `transformers` so với Project 3), Ollama với `llama3.2:3b` cho phần khám phá và `deepseek-r1:8b` cho agent.
- **Inference-time scaling** giữ nguyên trọng số, chỉ bọc model bằng prompting và search để ép nó "suy nghĩ".
- **Few-shot CoT:** vài ví dụ có lập luận và câu kết cố định ("The FINAL ANSWER IS"), bọc câu hỏi theo cùng định dạng, thêm system prompt "Strictly follow the format of the examples provided." Llama 3.2 vốn đã lập luận từng bước; GPT-2 (chỉ pre-train) vẫn theo định dạng nhưng trả lời sai (6.5 cm), greedy decoding còn lặp lại câu hỏi.
- **Zero-shot CoT:** chỉ thêm "Let's think step by step." (arXiv 2205.11916).
- **Self-consistency:** `cot_answer` sinh lập luận và trích đáp án sau "Therefore" bằng regex; `self_consistent` chạy n lần rồi majority voting bằng `collections.Counter`. Cần định dạng đáp án nhất quán, nếu không phiếu bị chia (thấy rõ khi temperature 1.1). Thay voting bằng model chấm điểm là best-of-N.
- **Sequential revision:** bản nháp đầu, rồi lặp `max_steps` lần gửi câu hỏi + bản nháp (role `assistant`) + yêu cầu sửa. Hợp với câu dễ; câu rất khó thì parallel sampling tốt hơn (arXiv 2408.03314).
- **Tree of Thoughts:** `frontier` giữ lời giải dở dang, mỗi độ sâu mở rộng, chấm điểm, giữ top `width`. Word Ladder dùng heuristic khoảng cách đến đích; bản tổng quát dùng LLM cho `propose_thoughts` (n=k, temperature 0.9) và `score_state` (1–10, temperature 0, dự phòng 5). Độ sâu và độ rộng do hệ search kiểm soát, LLM không biết về chúng. Hiệu quả hơn self-consistency nhờ tỉa nhánh; các lab lớn dùng Monte Carlo tree search.
- **Training:** STaR (sinh rationale → giữ mẫu đúng → SFT → lặp) và RL với ORM/PRM + PPO; nanochat là ví dụ code sạch (GRPO cho RL).
- **Deep research agent:** tool `ddg_search` tạo bằng `Tool(name, func, description)`, `ChatOllama("deepseek-r1:8b")`, `initialize_agent(..., agent=AgentType.OPENAI_FUNCTIONS)`. `OPENAI_FUNCTIONS` dựa vào model đã huấn luyện cho tool calling (gọi tool bằng JSON) thay vì ép định dạng ReAct qua prompt. Output có `<think>…</think>` rồi câu trả lời cuối. Bản thật là multi-agent: nhiều sub-agent tìm kiếm và một lead agent tổng hợp.
- **Hỏi đáp:** "parallel" nghĩa là các mẫu độc lập chứ không phải song song hoá tính toán; LLM có thể chấm điểm, nhưng bài khó cần reward model; bắt đầu đơn giản rồi đánh giá và thêm độ phức tạp dần; thinking tốn thêm thời gian nên các hãng xử lý bất đồng bộ; Q trong tên model thường là quantized.

---

[← Bài trước](04-1-ly-thuyet-reasoning-model.md) · [Mục lục](README.md) · [Bài tiếp →](05-1-ly-thuyet-sinh-anh-video.md)
