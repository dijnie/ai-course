# Bài 8: Reasoning Model — Inference-time Scaling, huấn luyện suy luận và Deep Research

[← Bài trước](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md) · [Mục lục](README.md) · [Bài tiếp →](09-xay-dung-he-thong-deep-research.md)

Phần lớn những điều ấn tượng mà AI làm được hiện nay đến từ **reasoning model** (còn gọi là thinking model), nhóm LLM có năng lực cao nhất ở thời điểm này. Trong bài này các bạn sẽ hiểu reasoning model là gì, vì sao chúng trả lời tốt hơn, và quan trọng nhất là chúng được xây dựng ra sao: từ các kỹ thuật cho model "nghĩ thêm" lúc suy luận (inference-time scaling) đến các cách huấn luyện để model tự biết suy luận, tự sửa sai và tự search. Cuối bài, chúng ta nối tất cả lại với **deep research**, nền tảng cho Project 4 ở bài tiếp theo.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [1. Reasoning model là gì](#1-reasoning-model-là-gì)
- [2. Các reasoning model phổ biến](#2-các-reasoning-model-phổ-biến)
- [3. Hai hướng xây dựng reasoning model](#3-hai-hướng-xây-dựng-reasoning-model)
- [4. Inference-time scaling: CoT prompting](#4-inference-time-scaling-cot-prompting)
- [5. Inference-time scaling: self-consistency và cách chọn câu trả lời tốt nhất](#5-inference-time-scaling-self-consistency-và-cách-chọn-câu-trả-lời-tốt-nhất)
- [6. Inference-time scaling: Tree of Thoughts và các chiến lược search](#6-inference-time-scaling-tree-of-thoughts-và-các-chiến-lược-search)
- [7. Inference-time scaling: sequential sampling](#7-inference-time-scaling-sequential-sampling)
- [8. Training with reasoning 1: train với CoT data (STaR)](#8-training-with-reasoning-1-train-với-cot-data-star)
- [9. Training with reasoning 2: RL với reward model (ORM, PRM)](#9-training-with-reasoning-2-rl-với-reward-model-orm-prm)
- [10. Training with reasoning 3: self-correction](#10-training-with-reasoning-3-self-correction)
- [11. Training with reasoning 4: internalizing search (Meta-CoT)](#11-training-with-reasoning-4-internalizing-search-meta-cot)
- [12. Deep research: reasoning model kết hợp tool](#12-deep-research-reasoning-model-kết-hợp-tool)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Giải thích được reasoning model khác LLM thông thường ở đâu, và khi nào đáng dùng nó.
- Phân biệt hai hướng xây dựng reasoning model: **inference-time scaling** (giữ nguyên trọng số) và **training with reasoning** (huấn luyện tiếp).
- Nắm các kỹ thuật inference-time: CoT prompting, self-consistency, Tree of Thoughts, beam/lookahead search với verifier, sequential sampling.
- Nắm các kỹ thuật training: train với CoT data (STaR), RL với reward model (ORM, PRM), self-correction (SCoRe), internalizing search (Meta-CoT).
- Hiểu kiến trúc của một hệ thống deep research: thinking LLM + tool + multi-agent.

## Chuẩn bị

Bài này xây trên kiến thức của các tuần trước, các bạn nên ôn lại nếu cần:

- **Tuần 1:** [post-training, reinforcement learning và RLHF](02-nen-tang-llm-tu-du-lieu-den-chatbot.md#8-post-training-bước-2-reinforcement-learning-và-rlhf) (reward model, PPO) và [đánh giá LLM](02-nen-tang-llm-tu-du-lieu-den-chatbot.md#9-đánh-giá-llm) (LMArena).
- **Tuần 2:** [chain-of-thought (CoT)](04-fine-tuning-prompt-engineering-va-rag.md#chain-of-thought-cot) trong prompt engineering.
- **Tuần 3:** [multi-step agent](06-ai-agent-workflow-tool-calling-va-mcp.md#mức-4-multi-step-agents) và [multi-agent](06-ai-agent-workflow-tool-calling-va-mcp.md#mức-5-multi-agent-systems-và-giao-thức-a2a).

Để tự thử các ví dụ, các bạn cần truy cập một reasoning model (ví dụ chế độ Thinking trên ChatGPT, hoặc DeepSeek-R1 qua một nhà cung cấp như Hyperbolic; các ví dụ trong bài dùng o3/o4-mini của giữa năm 2025) và một model nhỏ không chuyên reasoning như Llama-3.2-3B-Instruct.

---

## 1. Reasoning model là gì

```mermaid
---
title: What is a reasoning model?
config:
  flowchart:
    wrappingWidth: 700
---
flowchart TB
    N1["Complex prompts are better handled with multi-step logical answers"]:::plain
    subgraph S[" "]
        direction LR
        P(["Prompt"]) --> L["LLM"]:::llm --> R(["reasoning ..."]) --> O(["Response"])
    end
    N2["a quick, single pass ----> multi-step, multi-path exploration, then respond"]:::plain
    N1 ~~~ S ~~~ N2
    classDef llm fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef plain fill:none,stroke:none
    style S fill:none,stroke:none
```

**Trực giác:** với prompt phức tạp, LLM truyền thống thường làm không tốt. Những prompt này nên được xử lý bằng **câu trả lời logic nhiều bước**. Cũng như khi các bạn giải một bài toán khó: bắt đầu từng bước và lần lượt tìm từng phần dễ hơn nhiều so với đưa ra ngay đáp án cuối ở lượt đầu tiên.

Reasoning model **vẫn là một LLM**, nhưng có khả năng **suy luận trước khi trả lời**:

```text
Prompt → LLM → reasoning → Response
```

Thay vì *một lượt sinh nhanh* (quick, single pass) để ra câu trả lời, LLM sinh ra các **reasoning trace** trước. Phần suy luận này thường **nhiều bước** (multi-step) và có thể **khám phá nhiều hướng** (multi-path exploration). Khi suy nghĩ xong, model mới bắt đầu trả lời.

Cái giá phải trả là **token**: reasoning trace càng dài thì càng tốn compute (và tiền) để phục vụ. Toàn bộ bài này xoay quanh một câu hỏi: tiêu thêm compute như thế nào để đổi lấy câu trả lời tốt hơn.

---

## 2. Các reasoning model phổ biến

![Các reasoning model phổ biến và dòng o của OpenAI](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/03-03m28s.jpg)

Hầu hết các công ty lớn huấn luyện LLM đều có reasoning model riêng: dòng **o** của OpenAI, **Gemini Pro** của Google, **Grok 4**, **DeepSeek-R1**…

### Dòng o của OpenAI và cách chọn model

> **Cập nhật (11/2026):** phần này mô tả ChatGPT tại thời điểm ghi hình (tháng 7/2025). Từ tháng 8/2025, dòng GPT-5 thay thế các model dưới đây và gộp reasoning vào cùng một model (các chế độ Instant, Thinking, Pro); GPT-4o và o4-mini đã bị gỡ khỏi ChatGPT từ tháng 2/2026. Quy tắc đặt tên bên dưới chỉ còn giá trị lịch sử.

Khi đó, model mặc định trong ChatGPT là **GPT-4o**, không phải reasoning model. Danh sách model có o3, o3-pro, o4-mini, o4-mini-high… Cách đặt tên khá khó hiểu, nhưng các bạn có thể nhớ quy tắc đơn giản: **model bắt đầu bằng "o" là reasoning model**, còn model bắt đầu bằng số (GPT-4o, GPT-4.5, GPT-4.1) thì không. Những model này có thể thể hiện chút khả năng suy luận khi trả lời, nhưng không được huấn luyện chuyên cho reasoning.

Nếu các bạn gửi cùng một prompt mơ hồ như *"count from 1 to 10 and then tell me how long it took"* cho các model khác nhau, sự khác biệt sẽ hiện ra rất rõ:

| Model | Cách trả lời | Kết quả |
|---|---|---|
| GPT-4o | Trả lời ngay, không suy nghĩ | Đếm 1 đến 10 rồi nói "mất khoảng 10 giây", không đúng vì model in ra trong chưa đến một giây |
| o4-mini | "Thought for 9 seconds", tự viết code đo thời gian | "Mất khoảng 0,0012 giây", hợp lý hơn |
| o3 | Suy nghĩ khoảng 1 phút, cũng viết code | Kết quả tương tự o4-mini, nhưng sinh nhiều token hơn nên **tốn kém hơn** |

![o4-mini suy nghĩ 9 giây và viết code để đo thời gian](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/04-07m52s.jpg)

*Nếu các bạn mở phần thinking, sẽ thấy model lập luận: "người dùng muốn tôi đếm từ 1 đến 10… tôi là ChatGPT, không theo dõi được thời gian thực…", nên nó quyết định viết code để đo.*

Lưu ý: **OpenAI không hiển thị reasoning trace thật**, mà là một phiên bản đã được diễn đạt lại.

Theo kinh nghiệm của mình: dùng **o3** cho phần lớn việc phức tạp hằng ngày; **o3-pro** khi cần câu trả lời tin cậy hơn (nhưng phải chờ rất lâu); **o4-mini** khi không muốn chờ. Với câu hỏi đơn giản thì dùng reasoning model là thừa.

Các hãng khác (tại thời điểm tháng 7/2025): Gemini có 2.5 Flash và 2.5 Pro (reasoning, mạnh về toán và code); Claude có Claude Opus 4, một dạng reasoning model "hybrid".

### Bảng xếp hạng LMArena

![Bảng xếp hạng LMArena (Text Arena, 17/7/2025)](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/05-12m00s.jpg)

Trên bảng xếp hạng Text Arena, các model đứng đầu chủ yếu là reasoning model. Lý do: cho model suy nghĩ, sinh thêm token và thử nhiều lời giải trước khi trả lời thường cho kết quả tốt hơn.

| Hạng | Model | Reasoning? |
|---|---|---|
| 1 | gemini-2.5-pro | Có |
| 2 | o3-2025-04-16 | Có |
| 3 | chatgpt-4o-latest-20250326 | Không, nhưng vẫn cạnh tranh được với nhiều reasoning model |
| 3 | grok-4-0709 | Có (tài liệu của xAI ghi model hỗ trợ function calling, structured outputs và reasoning) |
| 3 | gpt-4.5-preview-2025-02-27 | Không |
| 5 | kimi-k2-0711-preview | Không |
| 6 | claude-opus-4 (bản thinking-16k và bản thường), deepseek-r1-0528 | Bản thinking và DeepSeek-R1 là reasoning model |

### Kimi K2 và DeepSeek-R1: hai model mở đáng chú ý

![Benchmark của Kimi K2](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/06-13m52s.jpg)

**Kimi K2** của Moonshot là một trường hợp thú vị: công ty nhỏ hơn nhiều so với Google hay OpenAI, nhưng model lên hạng 5 trong thời gian ngắn dù **không phải** reasoning model (trang web gọi là "non-thinking model"). Benchmark về agentic, coding, tool use và toán đều tốt. Giấy phép là **Modified MIT**, nên về cơ bản là model mở để các bạn xây ứng dụng.

**DeepSeek-R1** (công ty Trung Quốc) là một cột mốc lớn: đây là model mã nguồn mở **hiển thị reasoning trace thật**, kèm technical report rất chi tiết và giấy phép **MIT** (được dùng, sao chép, sửa, phân phối, thương mại hoá). Một startup có thể bắt đầu từ một model rất mạnh như vậy để xây sản phẩm.

### Xem reasoning trace thật của DeepSeek-R1

![DeepSeek-R1 trên Hyperbolic: reasoning trace thật và câu trả lời](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/07-19m20s.jpg)

Nếu các bạn chạy DeepSeek-R1 (ví dụ trên Hyperbolic) với cùng prompt đếm 1 đến 10, hãy nhớ **tăng max tokens lên hàng nghìn** (ví dụ 9000), vì model cần sinh rất nhiều token trước khi ra câu trả lời. Reasoning trace hiển thị **đúng các token model sinh ra**: model cân nhắc dùng thời gian mô phỏng ("mỗi giây đếm một số"), nhận ra prompt mơ hồ (thời gian người đếm hay thời gian máy in ra), rồi quyết định dùng module `time` của Python. Kết quả: đếm 1 đến 10, "Time taken: approximately 0.0002 seconds", kèm ghi chú "là AI, tôi xử lý gần như tức thì".

So với các model ở trên, đây là câu trả lời tốt nhất vì model nghĩ đúng hướng và tự gỡ sự mơ hồ của prompt. Đồng thời ví dụ này cho thấy **reasoning tốn kém**: trace càng dài thì càng cần nhiều GPU để phục vụ, nên luôn phải cân bằng giữa chất lượng và chi phí.

---

## 3. Hai hướng xây dựng reasoning model

```mermaid
---
title: How to build a reasoning model?
---
flowchart TB
    RM["Reasoning models"] --> ITS["Inference-time scaling"]
    RM --> TWR["Training with reasoning"]
    ITS --> G1
    TWR --> G2
    subgraph G1[" "]
        direction TB
        a1["CoT prompting"] ~~~ a3["Self-consistency"] ~~~ a5["Monte-carlo search"]
        a2["Tree of thought (ToT)"] ~~~ a4["Sequential sampling"] ~~~ a6["..."]
    end
    subgraph G2[" "]
        direction TB
        b1["STaR"] ~~~ b3["Meta CoT"]
        b2["RL with ORM/PRM"] ~~~ b4["Internalizing search"]
    end
    style G1 stroke-dasharray: 3 3
    style G2 stroke-dasharray: 3 3
```

Các kỹ thuật xây dựng reasoning model chia thành hai nhóm lớn:

| Nhóm | Ý tưởng | Tham số LLM | Kỹ thuật trong bài |
|---|---|---|---|
| **Inference-time scaling** | Cho model thêm compute lúc suy luận, tức cho nó sinh thêm token theo một thuật toán nào đó | Giữ nguyên (frozen) | CoT prompting, self-consistency, Tree of Thoughts, sequential sampling, Monte Carlo search… |
| **Training with reasoning** | Tăng compute lúc huấn luyện: huấn luyện tiếp để LLM tự có khả năng suy luận | Được cập nhật | STaR, RL với ORM/PRM, Meta-CoT, internalizing search |

Nhiều kỹ thuật training có **bản tương ứng** ở inference time (ví dụ CoT prompting ↔ train với CoT data, self-consistency ↔ RL với reward model). Hai nhóm có thể và thường được **kết hợp**. Mục 4 đến 7 đi qua nhóm thứ nhất, mục 8 đến 11 đi qua nhóm thứ hai.

---

## 4. Inference-time scaling: CoT prompting

Cách đơn giản nhất là dùng prompt engineering, đặc biệt là **chain-of-thought (CoT)**. Phần lý thuyết và các paper gốc đã có ở [bài tuần 2](04-fine-tuning-prompt-engineering-va-rag.md#chain-of-thought-cot); ở đây mình chỉ nhấn vào các điểm liên quan đến reasoning model.

### Few-shot CoT

```mermaid
---
title: "Inference time scaling: 1. CoT Prompting (few-shot, zero-shot)"
config:
  flowchart:
    wrappingWidth: 700
---
flowchart TB
    N["Show the model how to reason."]:::plain
    subgraph A["No CoT"]
        direction LR
        Q1["Q: There are 3 red bags with 5 apples each and 2 blue<br/>bags with 7 apples each. How many apples are there in<br/>total?"] --> L1["LLM"]:::llm --> R1["20"]:::plain
    end
    subgraph B["Few-shot CoT prompting"]
        direction LR
        Q2["#35; Example<br/>Q: There are 2 boxes with 3 balls each. How many balls are there?<br/>A: 2×3 = 6. So, 6.<br/><br/>#35; Now solve this<br/>Q: There are 3 red bags with 5 apples each and 2 blue bags with 7<br/>apples each. How many apples are there in total?<br/>A:"] --> L2["LLM"]:::llm --> R2["3×5 = 15, 2×7 = 14, 15+14 = 29. So, 29."]:::plain
    end
    N ~~~ A ~~~ B
    classDef llm fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef plain fill:none,stroke:none
    style Q1 stroke-dasharray: 3 3,text-align:left
    style Q2 stroke-dasharray: 3 3,text-align:left
```

Bài toán ví dụ: *"Có 3 túi đỏ, mỗi túi 5 quả táo, và 2 túi xanh, mỗi túi 7 quả táo. Tổng cộng có bao nhiêu quả táo?"*

- **No CoT:** LLM (nhất là các LLM đời đầu) có thể trả ngay "20", không có bước trung gian.
- **Few-shot CoT:** thêm một ví dụ có lập luận vào prompt (`Q: There are 2 boxes with 3 balls each… A: 2×3 = 6. So, 6.`). LLM sẽ bắt chước: `3×5 = 15, 2×7 = 14, 15+14 = 29. So, 29.`

Một lợi ích thực tế: khi model theo đúng định dạng (luôn kết thúc bằng `So, <đáp án>.`), các bạn **dễ dàng parse đáp án cuối** để hiển thị hoặc để đánh giá tự động trên bộ đề toán.

![Llama-3.2-3B trả lời đúng 29 sau khi có ví dụ CoT](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/10-28m32s.jpg)

Tác dụng của few-shot CoT thấy rõ nhất trên model nhỏ như **Llama-3.2-3B-Instruct** (model 8B hay 70B thường đã tự biết suy luận nên khó thấy khác biệt). Nếu các bạn hỏi bài toán trên mà không có ví dụ, model sẽ trả lời lạc đề ("There are 3 red bags with 5 apples"). Khi thêm ví dụ vào (có thể cần thử lại vài lần), model sẽ tính riêng túi đỏ (15) và túi xanh (14), rồi kết luận **29 quả táo**. Model không theo đúng định dạng ví dụ, nhưng đã chịu tính từng bước.

### Zero-shot CoT

![Paper "Large Language Models are Zero-Shot Reasoners"](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/11-30m16s.jpg)

**Zero-shot CoT** chỉ cần thêm "Let's think step by step." vào prompt. Nó hoạt động vì trên dữ liệu internet, sau những câu như vậy thường là lời giải chi tiết từng bước. Trong hình của paper: zero-shot (8, sai), few-shot (8, sai), few-shot CoT (4, đúng), zero-shot CoT (4, đúng).

**Cách hình dung CoT** (các bạn sẽ dùng lại cho mọi kỹ thuật sau): không có CoT thì đi thẳng `input → output`. Có CoT thì `input → thought 1 → thought 2 → … → thought N → output`, mỗi thought là một bước trung gian (ví dụ `3×5 = 15` là thought 1).

---

## 5. Inference-time scaling: self-consistency và cách chọn câu trả lời tốt nhất

```mermaid
---
title: "2. Self-consistency (Parallel sampling, best-of-N sampling)"
config:
  flowchart:
    wrappingWidth: 700
---
flowchart LR
    N["Sample N times from the LLM. Pick the best one"]:::plain
    P["prompt"]:::plain --> L["LLM"]:::llm
    L --> r1((" ")):::bad
    L --> r2((" ")):::good
    L --> r3((" ")):::bad
    L --> r4((" ")):::bad
    classDef llm fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef good fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef bad fill:#f08c9b,stroke:#c92a2a,color:#000
    classDef plain fill:none,stroke:none
```

```mermaid
flowchart TB
    I(["Input"]) --> x1((" ")):::good
    I --> x2((" ")):::bad
    I --> x3((" ")):::bad
    x1 --> O(["Output"])
    classDef good fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef bad fill:#f08c9b,stroke:#c92a2a,color:#000
```

**Self-consistency** còn được gọi là **parallel sampling** hoặc **best-of-N sampling**. Thay vì dồn compute vào một chuỗi suy luận, ta **lấy mẫu N lần song song** từ LLM rồi **chọn câu trả lời tốt nhất**. N điều khiển trực tiếp ngân sách compute: N càng lớn, càng tốn token nhưng càng dễ có câu trả lời tốt.

```mermaid
---
title: "Self-consistency + CoT (https://arxiv.org/pdf/2203.11171)"
---
flowchart TB
    I(["Input"]) --> a1[" "]:::th
    I --> b1[" "]:::th
    I --> c1[" "]:::th
    a1 --> a2["..."]:::dots --> a3[" "]:::th --> a4((" ")):::good
    b1 --> b2["..."]:::dots --> b3[" "]:::th --> b4((" ")):::bad
    c1 --> c2["..."]:::dots --> c3[" "]:::th --> c4((" ")):::bad
    a4 --> O(["Output"])
    classDef th fill:#e9ecef,stroke:#495057,color:#000
    classDef dots fill:none,stroke:none
    classDef good fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef bad fill:#f08c9b,stroke:#c92a2a,color:#000
```

Paper *Self-Consistency Improves Chain of Thought Reasoning in Language Models* (Google, arXiv 2203.11171) đề xuất **kết hợp self-consistency với CoT**: mỗi nhánh song song đều có chuỗi suy luận riêng, cuối cùng chọn câu trả lời tốt nhất.

![Self-consistency vượt sample-and-rank khi tăng số reasoning path](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/14-36m48s.jpg)

Trên GSM8K, MultiArith, ARC… độ chính xác của self-consistency (đường xanh dương có dấu sao) **tăng dần theo số reasoning path được lấy mẫu**, vượt greedy decode (chỉ sinh một lần) và sample-and-rank.

### Chọn câu trả lời tốt nhất bằng cách nào?

```mermaid
---
title: Majority voting
config:
  flowchart:
    wrappingWidth: 700
---
flowchart LR
    Q["Q: There are 3 red bags with 5 apples each and 2 blue<br/>bags with 7 apples each. How many apples are there in<br/>total? Let's think step by step."] --> L["LLM"]
    subgraph R[" "]
        direction TB
        r1["3×5 = 15, 2×7 = 14, 15+14 = 29. So, 29."]
        r2["3×5 = 15, 2×7 = 14, 15+14 = 28. So, 28."]
        r3["2×7 = 14, 3×5 = 15, 14+15 = 29. So, 29."]
        r4["2×7+3×5=14+15=29. So, 29."]
    end
    L --> r1
    L --> r2
    L --> r3
    L --> r4
    R --> F["2×7 = 14, 3×5 = 15, 14+15 = 29. So, 29."]
    classDef llm fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef plain fill:none,stroke:none
    class L llm
    class r1,r2,r3,r4,F plain
    style Q stroke-dasharray: 3 3
    style R fill:none,stroke-dasharray: 3 3
```

**Cách 1: majority voting.** Parse đáp án cuối của mỗi nhánh rồi chọn đáp án được nhiều nhánh đồng ý nhất. Ví dụ 4 nhánh ra 29, 28, 29, 29 → chọn **29** (lấy ngẫu nhiên một câu trả lời có đáp án 29 để hiển thị). Cách này đơn giản nhưng **chỉ dùng được ở domain có đáp án rõ ràng** như toán. Với tác vụ viết lách ("viết một bài blog về…"), không có đúng sai, các câu trả lời đều hợp lệ nên không thể bỏ phiếu tự động.

```mermaid
---
title: Using a reward model
config:
  flowchart:
    wrappingWidth: 700
---
flowchart LR
    P["Write a 3-day trip plan to Hawaii"]:::plain --> L["LLM"]:::llm
    L --> RM["Reward<br/>Model"]:::rm
    L --> RM
    L --> RM
    L --> RM
    L --> RM
    RM --> F["Final response"]:::plain
    classDef llm fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef rm fill:#f8c8d0,stroke:#c92a2a,color:#000
    classDef plain fill:none,stroke:none
```

**Cách 2: reward model** (xem lại ở [tuần 1](02-nen-tang-llm-tu-du-lieu-den-chatbot.md#8-post-training-bước-2-reinforcement-learning-và-rlhf)). Reward model được huấn luyện trên các cặp (prompt, response) có điểm do người gán; kiến trúc có thể giống LLM (decoder-only Transformer) nhưng output là một điểm số. Ở inference time: sinh 5 câu trả lời → reward model chấm điểm từng cặp (prompt, response) → chọn câu điểm cao nhất. Cách này mở rộng được sang mọi domain, miễn là có reward model huấn luyện trên dữ liệu tương tự (ví dụ "Write a 3-day trip plan to Hawaii").

CoT và self-consistency thường được dùng cùng nhau, và nhiều LLM có khả năng suy luận thời đầu chỉ dựa vào hai kỹ thuật này.

---

## 6. Inference-time scaling: Tree of Thoughts và các chiến lược search

```mermaid
---
title: Tree of thoughts (ToT)
---
flowchart TB
    subgraph N2["CoT + SC"]
        direction TB
        i2(["Input"]) --> c1[" "]:::th
        i2 --> b1[" "]:::th
        i2 --> a1[" "]:::th
        c1 --> c2["..."]:::dots --> c3[" "]:::th --> c4((" ")):::bad
        b1 --> b2["..."]:::dots --> b3[" "]:::th --> b4((" ")):::bad
        a1 --> a2["..."]:::dots --> a3[" "]:::th --> a4((" ")):::good
        a4 --> o2(["Output"])
    end
    subgraph N1["CoT"]
        direction TB
        i1(["Input"]) --> t1["thought 1"]:::th --> d1["..."]:::dots --> tn["thought N"]:::th --> o1(["Output"])
    end
    subgraph N0["No CoT"]
        direction TB
        i0(["Input"]) --> o0(["Output"])
    end
    classDef th fill:#e9ecef,stroke:#495057,color:#000
    classDef dots fill:none,stroke:none
    classDef good fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef bad fill:#f08c9b,stroke:#c92a2a,color:#000
```

```mermaid
---
title: ToT
---
flowchart TB
    i3(["Input"]) --> x1[" "]:::lg
    i3 --> x2[" "]:::dg
    i3 --> x3[" "]:::lr
    x1 --> y1[" "]:::lg
    x2 --> y2[" "]:::pk
    x2 --> y3[" "]:::dr
    x2 --> y4[" "]:::dg
    x2 --> y5[" "]:::rd
    y1 --> z1[" "]:::lg
    y1 --> z2[" "]:::rd
    y4 --> z3[" "]:::pk
    y4 --> z4[" "]:::dg
    y4 --> z5[" "]:::lg
    z4 --> d3["..."]:::dots --> o3(["Output"])
    o3 ~~~ note["=> more efficient due to pruning"]:::dots
    classDef th fill:#e9ecef,stroke:#495057,color:#000
    classDef dots fill:none,stroke:none
    classDef good fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef bad fill:#f08c9b,stroke:#c92a2a,color:#000
    classDef lg fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef dg fill:#2f9e44,stroke:#1b5e20,color:#000
    classDef lr fill:#f08c9b,stroke:#c92a2a,color:#000
    classDef rd fill:#f03e56,stroke:#a61e2e,color:#000
    classDef dr fill:#c92a3a,stroke:#7a1420,color:#000
    classDef pk fill:#f8c8d0,stroke:#c2707e,color:#000
```

Nhìn chuỗi No CoT → CoT → CoT + SC, các bạn sẽ thấy việc sinh văn bản (decoding) **dần trở thành một bài toán search**: ta có thể điều khiển số bước trung gian và thêm nhánh ở mỗi thought.

**Tree of Thoughts (ToT)** xây một cây động: từ input sinh vài thought, **chấm điểm** chúng, mở rộng các nhánh có tiềm năng (xanh đậm sinh thêm nhiều nhánh con), **bỏ** các nhánh kém (đỏ), cuối cùng đường có điểm cao nhất tạo thành output.

So với CoT + SC, ToT không khác nhiều về bản chất. Nếu đủ compute, CoT + SC với nhiều nhánh cũng cho kết quả rất tốt. Ưu điểm chính của ToT là **hiệu quả nhờ pruning**: nhánh nào bị đánh giá là không có tiềm năng thì dừng ngay, trong khi CoT + SC để mọi nhánh sinh đến hết rồi mới đánh giá.

![Paper "Scaling LLM Test-Time Compute Optimally": độ chính xác tăng theo generation budget](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/18-47m20s.jpg)

Mình rất khuyến khích các bạn đọc paper *Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters* (DeepMind, 2024, arXiv 2408.03314). Paper phân tích cách inference-time scaling cải thiện độ chính xác trên toán khi tăng generation budget. Trong hình bên trái, đường đỏ là parallel sampling và đường xanh dương là chiến lược compute-optimal; mỗi chiến lược được chọn đáp án bằng majority voting (nét đứt) hoặc best-of-N weighted (nét liền).

![So sánh Best-of-N, Beam Search và Lookahead Search với PRM](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/19-48m32s.jpg)

Paper so sánh các thuật toán search dùng verifier:

| Thuật toán | Cách làm |
|---|---|
| **Best-of-N** | Lấy mẫu N câu trả lời đầy đủ, chọn câu tốt nhất theo verifier |
| **Beam search** | Ở mỗi bước sinh một số ứng viên cố định, giữ lại top-k (trong hình là top 2) theo verifier rồi đi tiếp |
| **Lookahead search** | Như beam search, nhưng từ mỗi bước "roll out" thêm vài bước để xem có đi đến đâu hợp lý không, nếu không thì quay lại |

Ngoài ra còn **Monte Carlo search**, một cách khác để search trên cây khi decoding; bài này không đi vào chi tiết.

---

## 7. Inference-time scaling: sequential sampling

```mermaid
---
title: Sequential sampling (k=2)
---
flowchart LR
    P["prompt"]:::plain --> L1["LLM"]:::llm --> R["response"]:::plain --> L2["LLM"]:::llm --> F["Final response"]:::plain
    P --> L2
    E["evaluate<br/>and improve"]:::plain --> L2
    classDef llm fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef plain fill:none,stroke:none
```

Các kỹ thuật trên tiêu compute **song song**. **Sequential sampling** tiêu compute **tuần tự**: LLM sinh response, rồi đưa prompt cùng response vào lại LLM (cùng model hoặc model khác) và yêu cầu **đánh giá và cải thiện**. Lặp một số lần cố định (trong hình k = 2), output của bước trước là input của bước sau.

Pseudocode của vòng lặp:

```text
for i in range(K):
  - LLM generates a response
  - either the same model (self-critique) or an external model checks the response and points out flaws.
  - the model is prompted with "Here is your draft and the feedback — please improve."
  - if the reward model says "good enough", break; otherwise go back to Critique and spend another round.
```

Mỗi vòng gồm ba việc: sinh bản nháp, phê bình (critique) bởi chính model hoặc một model bên ngoài, và yêu cầu cải thiện dựa trên feedback. Điều kiện dừng sớm dựa vào reward model giúp các bạn không tốn thêm vòng khi câu trả lời đã đủ tốt.

### Kết hợp tuần tự và song song

Hai cách có thể kết hợp: ở mỗi bước tuần tự, sinh nhiều response song song, dùng reward model chọn câu tốt nhất, rồi đưa câu đó vào bước tiếp theo. Một số nghiên cứu cho rằng các reasoning model đầu tiên của OpenAI làm theo hướng này.

Paper 2408.03314 ở trên cũng cho thấy:

- **Sequential sampling tốt hơn cho câu hỏi dễ và trung bình:** lượt đầu thường đã đúng hướng, chỉ cần tinh chỉnh tiếp.
- **Parallel sampling tốt hơn cho câu hỏi khó:** lượt đầu dễ sai hướng, nên cần thử nhiều ý tưởng song song để vài nhánh đi đúng.

Cốt lõi của inference-time scaling: **sinh nhiều token hơn lúc suy luận mà không đụng vào trọng số của LLM**.

---

## 8. Training with reasoning 1: train với CoT data (STaR)

Các kỹ thuật inference-time dựa vào thuật toán bên ngoài; bản thân LLM vẫn không tự biết sinh thought hay suy nghĩ song song. Nhóm thứ hai **huấn luyện LLM** để có khả năng đó, và nhìn chung hiệu quả hơn. Trong thực tế, các reasoning model tốt nhất kết hợp cả hai nhóm.

```mermaid
---
title: "1. Train with CoT data: Self-Taught Reasoner (STaR)"
---
flowchart LR
    U["https://arxiv.org/pdf/2203.14465"]:::plain
    A["LLM"]:::llm --> TR{"LLM<br/>Training"} --> B["LLM"]:::newllm
    C["CoT data"]:::data --> TR
    B -.-> N["A reasoning model"]:::plain
    classDef llm fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef newllm fill:#a5d8ff,stroke:#1971c2,color:#000
    classDef data fill:#ffec99,stroke:#f08c00,color:#000
    classDef plain fill:none,stroke:none
```

**Train với CoT data** là bản training của CoT prompting: huấn luyện tiếp LLM trên dữ liệu dạng (prompt → các bước trung gian → đáp án cuối). Model mới có cùng kiến trúc nhưng trọng số khác, và **tự** sinh bước trung gian khi gặp câu hỏi toán. Đây vẫn là một đánh đổi compute: model mới sinh nhiều token hơn để đổi lấy độ chính xác cao hơn.

### STaR: cách thu thập CoT data

![Paper STaR: vòng lặp tự sinh rationale](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/22-60m40s.jpg)

Câu hỏi chính là **làm sao có CoT data**. Paper **STaR: Self-Taught Reasoner** (2022, arXiv 2203.14465) đưa ra một cơ chế sinh dữ liệu, sau này được dùng cho nhiều cải tiến khác:

```mermaid
---
title: "Training with reasoning: How to collect CoT data? ===> StaR method"
config:
  flowchart:
    wrappingWidth: 900
---
flowchart TB
    S["1#46; Use LLM to generate #lt;question, rationale, answer#gt; with few-shot CoT prompting<br/>2#46; Verify the correctness of the generated rationales<br/>3#46; Use the data to finetune LLM<br/>4#46; Repeat"]:::plain
    subgraph F["(https://arxiv.org/pdf/2203.14465)"]
        direction LR
        Q["Question"] --> LM["Language<br/>Model"]
        LM -->|"Rationale<br/>Generation"| RA1["Rationale, Answer"]:::ans
        RA1 -->|"Correct Answer"| QRA["Question, Rationale, Answer"]
        QRA -.->|"Finetune"| LM
        RA1 -->|"Wrong Answer"| H["Hint"]:::hint
        H --> LM
        LM -->|"Rationalize"| RA2["Rationale, Answer"]:::ans
        RA2 -->|"correct"| QRA
    end
    S ~~~ F
    classDef ans fill:#d8ead3,stroke:#6a9955,color:#000
    classDef hint fill:#fff2cc,stroke:#d6b656,color:#000
    classDef plain fill:none,stroke:none
    style S text-align:left
```

1. Dùng LLM sinh bộ (question, rationale, answer) bằng **few-shot CoT prompting**.
2. **Kiểm tra** đáp án có khớp ground truth không (dễ làm ở domain như toán).
3. Dùng các mẫu đúng để **fine-tune** LLM.
4. **Lặp lại** với LLM mới: sinh thêm rationale, fine-tune tiếp. Đây là **bootstrapping**, LLM ngày càng giỏi sinh bước trung gian.

Với câu bị trả lời sai, STaR đưa đáp án đúng làm **gợi ý (hint)** cho model. Nếu có gợi ý mà model sinh được lời giải đúng thì mẫu đó cũng được đưa vào dữ liệu cho vòng sau. Paper gọi bước này là **rationalization**.

### Special token cho phần suy nghĩ

![Tiktokenizer: `<think>` là một token duy nhất của DeepSeek-R1](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/24-65m12s.jpg)

Có CoT data rồi, bước tiếp theo là **thêm special token** để tách phần suy luận khỏi đáp án cuối, ví dụ `<think>…</think>` hoặc `<scratchpad>…</scratchpad>`. Paper STaR dùng scratchpad.

Nếu các bạn đưa vài chuỗi vào **Tiktokenizer** với tokenizer của DeepSeek-R1, kết quả sẽ như sau:

| Chuỗi | Kết quả |
|---|---|
| `<hi>` | 3 token: `<`, `hi`, `>` (ID 30, 6366, 32) |
| `<scratchpad>` | 5 token (30, 48398, 2471, 24591, 32), không phải special token |
| `<think>` | **1 token** (ID 128798) |
| `</think>` | 1 token (ID 128799) |

Vậy DeepSeek-R1 dùng `<think>` làm special token. Để làm tương tự, các bạn thêm các token này vào tokenizer và vocabulary, rồi áp template cho dữ liệu: mọi rationale nằm trong tag, đáp án cuối nằm ngoài tag.

```mermaid
---
title: Introduce special token for thinking and train the LLM
---
flowchart TB
    TK["#lt;think#gt;<br/>#lt;scratchpad#gt;<br/>..."]:::plain
    subgraph A["After training:"]
        direction LR
        P["Prompt"]:::plain --> L["LLM"]:::newllm --> O["#lt;think#gt;<br/>reasoning traces<br/>#lt;/think#gt;<br/>#lt;answer#gt;<br/>response<br/>#lt;/answer#gt;"]
    end
    TK ~~~ A
    classDef newllm fill:#a5d8ff,stroke:#1971c2,color:#000
    classDef plain fill:none,stroke:none
    style O text-align:left
```

Phần huấn luyện còn lại rất đơn giản, **giống hệt cách huấn luyện LLM ban đầu**. LLM học phân phối mới: mở `<think>`, sinh các bước suy luận, khi đủ tự tin thì đóng tag và sinh đáp án. Sau khi train, output có dạng:

```text
<think>
reasoning traces
</think>
<answer>
response
</answer>
```

Tag `<answer>` có thể bỏ (mọi thứ ngoài `<think>` là đáp án), nhưng giữ lại giúp output có cấu trúc rõ ràng. Sau bước này, không cần prompting lúc inference nữa vì model đã tự suy luận.

### Model "thường" cũng học từ reasoning trace

![GPT-4o vẫn liệt kê giả định và tính từng bước khi được hỏi đi bộ lên Mặt Trăng](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/26-68m32s.jpg)

Ngay cả model không được quảng cáo là reasoning model cũng thường được huấn luyện trên dữ liệu có reasoning trace. Nếu các bạn hỏi GPT-4o "đi bộ từ San Francisco lên Mặt Trăng mất bao lâu?", nó sẽ không trả ngay "27 năm" mà liệt kê giả định (khoảng cách ~238.855 dặm, tốc độ 3 dặm/giờ, đi 8 giờ/ngày), rồi tính qua ba bước (24 dặm/ngày → 9.952 ngày → 27,25 năm). Có thể coi đây là model "ăn gian" bằng các bước trung gian dễ hơn mà nó đã biết.

---

## 9. Training with reasoning 2: RL với reward model (ORM, PRM)

**RL với reward model** là bản training của self-consistency: thay vì sinh nhiều câu rồi chọn câu tốt nhất lúc inference, ta huấn luyện tiếp để LLM **có xác suất cao hơn sinh ra câu tốt ngay lần đầu**. Kỹ thuật này vẫn có thể kết hợp với self-consistency, không thay thế hoàn toàn.

```mermaid
---
title: "2. RL with Reward Model (ORM, PRM)"
config:
  flowchart:
    wrappingWidth: 700
---
flowchart TB
    S["step1: Train a verifier/reward model<br/>step 2: Use the reward model to improve the LLM"]:::plain
    subgraph W["Post-training LLMs (Week 1 lecture)"]
        direction LR
        P["prompt: How should I learn ML?"]:::plain --> L["LLM"]:::llm
        L --> RM["Reward<br/>model"]:::rm
        L --> RM
        L --> RM
        L --> RM
        RM --- SC["Score: 0.26<br/>Score: 0.13<br/>Score: 0.86<br/>Score: 0.95"]:::plain
        SC --> RL{"RL algorithm<br/>(PPO)"}:::rl
        RL -->|"Update the model"| L
    end
    S ~~~ W
    classDef llm fill:#ffec99,stroke:#f08c00,color:#000
    classDef rm fill:#eaddd7,stroke:#846358,color:#000
    classDef rl fill:#d0bfff,stroke:#6741d9,color:#000
    classDef plain fill:none,stroke:none
    style S text-align:left
    style W stroke-dasharray: 3 3
```

Quy trình gồm hai bước: **(1)** huấn luyện verifier/reward model, **(2)** dùng reward model để cải thiện LLM. Sơ đồ giống phần [post-training của tuần 1](02-nen-tang-llm-tu-du-lieu-den-chatbot.md#8-post-training-bước-2-reinforcement-learning-và-rlhf): với prompt "How should I learn ML?", LLM (đã train với CoT) sinh nhiều rollout, reward model chấm điểm (0,26; 0,13; 0,86; 0,95), thuật toán RL như **PPO** cập nhật LLM để dễ sinh câu điểm cao và khó sinh câu điểm thấp. Lặp nhiều vòng.

Câu hỏi chính: **xây reward model thế nào?** Có hai cách: ORM và PRM.

### ORM: Outcome-supervised Reward Model

```mermaid
---
title: "1. Outcome-supervised Reward Model (ORM)"
config:
  flowchart:
    wrappingWidth: 700
---
flowchart TB
    D["Data: #lt;CoT response, score#gt;"]:::plain
    D ~~~ P(["Prompt"])
    P --> t1[" "]:::th --> d["..."]:::plain --> tn[" "]:::th --> FA(["Final<br/>answer"])
    FA --> SC["Score = 1.0"]:::plain
    N["Scores can be collected:<br/>#45; User feedback in the UI<br/>#45; Ground truth on verifiable tasks (mathematics)"]:::plain
    classDef th fill:#e9ecef,stroke:#495057,color:#000
    classDef plain fill:none,stroke:none
    style N text-align:left
```

- **Dữ liệu:** `<CoT response, score>`. Dùng LLM sinh (prompt, các bước trung gian, đáp án cuối), rồi **gán nhãn chỉ dựa trên đáp án cuối**, ví dụ đúng thì 1, sai thì 0.
- **Thu thập điểm:** với tác vụ kiểm chứng được (verifiable) như toán, có sẵn ground truth nên gán nhãn tự động được. Với tác vụ không kiểm chứng được như viết sáng tạo, dùng phản hồi người dùng trên UI hoặc thuê chuyên gia chấm.

```mermaid
---
title: "Training:"
config:
  flowchart:
    wrappingWidth: 900
---
flowchart TB
    F["Input = (question, #quot;thought<sub>1</sub> ... thought<sub>k</sub>, answer#quot;)<br/>Label = score of the final answer<br/>Loss = cross-entropy on final score."]:::plain
    subgraph G[" "]
        direction LR
        subgraph C[" "]
            direction TB
            P(["Prompt"]) --> t1[" "]:::th --> d["..."]:::plain --> tn[" "]:::th --> FA(["Final<br/>answer"])
        end
        C --> RM["Reward<br/>model"]:::rm --> PS["Predicted score"]:::plain
        PS <-->|"loss"| TS["True score"]:::plain
    end
    F ~~~ G
    classDef th fill:#e9ecef,stroke:#495057,color:#000
    classDef rm fill:#eaddd7,stroke:#846358,color:#000
    classDef plain fill:none,stroke:none
    style C stroke-dasharray: 3 3
    style G fill:none,stroke:none
    style F text-align:left
```

Công thức huấn luyện ORM:

- `Input = (question, "thought_1 … thought_n, answer")`
- `Label = score of the final answer`
- `Loss = cross-entropy on final score`

Reward model thường có kiến trúc giống LLM với vài chỉnh sửa (có thể copy LLM rồi sửa để output là điểm số thay vì xác suất token). Huấn luyện như bài toán classification thông thường.

**Hạn chế:** ORM **chỉ nhìn đáp án cuối**. Nếu giữa chừng có bước sai hoặc mơ hồ, ORM không biết. Nó có thể ngầm học vài tương quan, nhưng không đánh giá tường minh từng bước.

### PRM: Process-supervised Reward Model

```mermaid
---
title: "2. Process-supervised Reward Model (PRM), https://arxiv.org/pdf/2305.20050"
config:
  flowchart:
    wrappingWidth: 700
---
flowchart TB
    subgraph C[" "]
        direction LR
        P(["Prompt"]) --> t1["thought<br/>Score = 0.5"]:::th --> d["..."]:::plain --> tn["thought<br/>Score = 0.5"]:::th --> FA(["Final answer<br/>Score = 0.75"])
    end
    N1["Scores has to be collected manually -> not easily scalable"]:::plain ==> N2["Use Monte Carlo Tree Search (MCTS)<br/>https://arxiv.org/pdf/2406.06592"]:::plain
    C ~~~ N1
    classDef th fill:#e9ecef,stroke:#495057,color:#000
    classDef plain fill:none,stroke:none
    style C fill:none,stroke:none
```

Paper **Let's Verify Step by Step** (OpenAI, 2023, arXiv 2305.20050) đề xuất chuyển từ ORM sang **PRM**: khi thu thập dữ liệu, **chấm điểm cả từng bước trung gian** (trong hình: 0,5; 0,5; 0,75 cho đáp án cuối), và huấn luyện reward model dự đoán điểm cho mỗi bước.

```mermaid
---
title: "Training:"
config:
  flowchart:
    wrappingWidth: 900
---
flowchart LR
    F["Input = (question, #quot;thought<sub>1</sub> ... thought<sub>k</sub>, answer#quot;)<br/>Label = human score for every thought (or a comparison of two traces).<br/>Loss = cross-entropy on step-level preferences."]:::plain
    subgraph C[" "]
        direction TB
        P(["Prompt"]) --> t1[" "]:::th --> d["..."]:::plain --> tn[" "]:::th --> FA(["Final<br/>answer"])
    end
    C --> RM["Reward<br/>model"]:::rm
    RM --> p1["Step 1 score"]:::plain
    RM --> p2["Step 2 score"]:::plain
    RM --> pn["Step N score"]:::plain
    p1 <-->|"loss"| q1["True step 1 score"]:::plain
    p2 <-->|"loss"| q2["True step 2 score"]:::plain
    pn <-->|"loss"| qn["True step N score"]:::plain
    classDef th fill:#e9ecef,stroke:#495057,color:#000
    classDef rm fill:#eaddd7,stroke:#846358,color:#000
    classDef plain fill:none,stroke:none
    style C stroke-dasharray: 3 3
    style F text-align:left
```

Công thức huấn luyện PRM:

- `Input = (question, "thought_1 … thought_n, answer")`
- `Label = human score for every thought (or a comparison of two traces)`
- `Loss = cross-entropy on step-level preferences`

PRM hiểu rõ từng bước của chuỗi CoT nên mạnh hơn. **Vấn đề:** điểm từng bước phải chấm thủ công, **không tự động hoá được dù là tác vụ kiểm chứng được**, nên khó mở rộng.

![Giao diện gán nhãn từng bước trong paper Let's Verify Step by Step](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/33-83m20s.jpg)

*Ví dụ gán nhãn từng bước trong paper của OpenAI.* Với bài "Mẫu số của một phân số nhỏ hơn 3 lần tử số 7 đơn vị. Nếu phân số bằng 2/5, tử số là bao nhiêu? (Đáp án: 14)", người gán nhãn chấm từng bước bằng một trong ba mặt cười. Bước cuối "So x = 7." bị đánh dấu đỏ vì sai (từ 5x = 6x − 14 phải ra x = 14). Trong bộ dữ liệu PRM800K, ba nhãn là positive, neutral và negative; các bạn có thể quy đổi thành điểm 1, 0,5 và 0.

![Abstract paper OmegaPRM (arXiv 2406.06592)](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/32-82m24s.jpg)

Để giải bài toán gán nhãn thủ công, một paper sau đó của DeepMind (arXiv 2406.06592) đề xuất **OmegaPRM**, dùng thuật toán kiểu **Monte Carlo Tree Search** để tự động thu thập và gán nhãn các bước trung gian. Theo abstract, họ thu được hơn 1,5 triệu nhãn process supervision; Gemini Pro tăng từ 51% lên 69,4% trên MATH500, Gemma2 27B tăng từ 42,3% lên 58,2% trên MATH500.

**Tóm lại:** LLM đã train với CoT → áp RL với reward model để chuỗi CoT chính xác hơn. PRM cho LLM tốt hơn ORM, nhưng khó tạo dữ liệu.

### Công dụng thứ hai của PRM: search lúc inference

```mermaid
---
title: CoT + SC
---
flowchart TB
    i2(["Input"]) --> a1[" "]:::th
    i2 --> b1[" "]:::th
    i2 --> c1[" "]:::th
    a1 --> a2["..."]:::dots --> a3[" "]:::th --> a4((" ")):::good
    b1 --> b2["..."]:::dots --> b3[" "]:::th --> b4((" ")):::bad
    c1 --> c2["..."]:::dots --> c3[" "]:::th --> c4((" ")):::bad
    a4 --> o2(["Output"])
    classDef th fill:#e9ecef,stroke:#495057,color:#000
    classDef dots fill:none,stroke:none
    classDef good fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef bad fill:#f08c9b,stroke:#c92a2a,color:#000
    classDef lg fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef dg fill:#2f9e44,stroke:#1b5e20,color:#000
    classDef lr fill:#f08c9b,stroke:#c92a2a,color:#000
    classDef rd fill:#f03e56,stroke:#a61e2e,color:#000
    classDef dr fill:#c92a3a,stroke:#7a1420,color:#000
    classDef pk fill:#f8c8d0,stroke:#c2707e,color:#000
```

```mermaid
---
title: ToT
---
flowchart TB
    i3(["Input"]) --> x1[" "]:::lg
    i3 --> x2[" "]:::dg
    i3 --> x3[" "]:::lr
    x1 --> y1[" "]:::lg
    x2 --> y2[" "]:::pk
    x2 --> y3[" "]:::dr
    x2 --> y4[" "]:::dg
    x2 --> y5[" "]:::rd
    y1 --> z1[" "]:::lg
    y1 --> z2[" "]:::rd
    y4 --> z3[" "]:::pk
    y4 --> z4[" "]:::dg
    y4 --> z5[" "]:::lg
    z4 --> d3["..."]:::dots --> o3(["Output"])
    o3 ~~~ note["=> more efficient due to pruning"]:::dots
    classDef th fill:#e9ecef,stroke:#495057,color:#000
    classDef dots fill:none,stroke:none
    classDef good fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef bad fill:#f08c9b,stroke:#c92a2a,color:#000
    classDef lg fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef dg fill:#2f9e44,stroke:#1b5e20,color:#000
    classDef lr fill:#f08c9b,stroke:#c92a2a,color:#000
    classDef rd fill:#f03e56,stroke:#a61e2e,color:#000
    classDef dr fill:#c92a3a,stroke:#7a1420,color:#000
    classDef pk fill:#f8c8d0,stroke:#c2707e,color:#000
```

Một PRM tốt còn dùng được **lúc inference**: khi search trên cây thought (ToT, beam search…), đưa chuỗi thought hiện tại vào PRM. Điểm thấp thì dừng nhánh, điểm cao thì mở rộng tiếp. Đây là cầu nối giữa hai nhóm kỹ thuật. Mình tin rằng phần lớn reasoning model và chatbot cao cấp đều dùng một dạng reward model hay verifier nội bộ để **search against verifier** lúc inference.

---

## 10. Training with reasoning 3: self-correction

```mermaid
---
title: "3. Self-correction"
---
flowchart TB
    subgraph A["No reasoning-related Training"]
        direction LR
        P1["Prompt"]:::plain --> L1["LLM"]:::llm --> F1["F"]:::fin
    end
    subgraph B["CoT Training"]
        direction LR
        P2["Prompt"]:::plain --> L2["LLM<br/>with<br/>CoT"]:::llm --> T11["T11"]:::th --> T12["T12"]:::th --> T13["T13"]:::th --> F2["F"]:::fin
    end
    subgraph C["ORM/PRM + RL"]
        direction LR
        P3["Prompt"]:::plain --> L3["LLM<br/>(RL)"]:::llm --> U11["T11"]:::th --> U12["T12"]:::th --> U13["T13"]:::th --> F3["F"]:::fin
    end
    A ~~~ B ~~~ C
    classDef llm fill:#e9ecef,stroke:#495057,color:#000
    classDef th fill:#ffec99,stroke:#f08c00,color:#000
    classDef fin fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef plain fill:none,stroke:none
```

Nhắc lại tiến trình đến giờ:

- **Không có training reasoning:** `Prompt → LLM → F` (đáp án cuối), thất bại với bài cần chia bước.
- **CoT training:** `Prompt → LLM with CoT → T1 → T2 → T3 → F`.
- **ORM/PRM + RL:** cùng dạng, nhưng chuỗi thought có xác suất đúng cao hơn ngay lần đầu.

```mermaid
flowchart TB
    subgraph C["ORM/PRM + RL"]
        direction LR
        P3["Prompt"]:::plain --> L3["LLM<br/>(RL)"]:::llm --> U11["T11"]:::th --> U12["T12"]:::th --> U13["T13"]:::th --> F3["F"]:::fin
    end
    subgraph D["What if the LLM still make a mistake?"]
        direction LR
        P4["Prompt"]:::plain --> L4["LLM"]:::llm --> V11["T11"]:::th --> V12["T12"]:::wrong --> V13["T13"]:::wrong --> F4["F"]:::wrong
    end
    C ~~~ D
    classDef llm fill:#e9ecef,stroke:#495057,color:#000
    classDef th fill:#ffec99,stroke:#f08c00,color:#000
    classDef fin fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef wrong fill:#f8c8d0,stroke:#c92a2a,color:#000
    classDef plain fill:none,stroke:none
```

**Vấn đề còn lại:** nếu một thought giữa chừng sai, các thought sau rất dễ sai theo và đáp án cuối sai. **Self-correction** là cách để LLM **phát hiện và sửa** câu trả lời của chính mình, giống như reasoning model của ChatGPT đôi khi nhận ra hướng đang đi sai rồi backtrack. Self-correction gần như luôn đi kèm một dạng **sequential revision**: phải sinh ra cái gì đó trước rồi mới sửa được.

```mermaid
---
title: How to add self-correction capability?
config:
  flowchart:
    wrappingWidth: 1000
---
flowchart TB
    A["1#46; Inference compute: Prompting-engineering<br/><br/>2#46; Training compute: Train for better revisions"]:::plain
    B["Another important factor for self-correction is the<br/>presence of external feedback (reward model/verifier)"]:::plain
    C["#45; Intrinsic self-correction: models attempt to correct their initial responses without any external feedback.<br/><br/>#45; Extrinsic self-correction: models correct the response using external feedback"]:::plain
    A ~~~ B
    B ==> C
    classDef plain fill:none,stroke:none
    style A text-align:left
    style C text-align:left
```

Có hai cách thêm self-correction:

1. **Inference compute:** prompt engineering.
2. **Training compute:** huấn luyện để model sửa tốt hơn.

Một yếu tố quan trọng khác là **có feedback bên ngoài (reward model, verifier) hay không**:

- **Intrinsic self-correction:** model tự sửa câu trả lời ban đầu **không cần feedback bên ngoài**.
- **Extrinsic self-correction:** model sửa câu trả lời **nhờ feedback bên ngoài**.

### Self-correction bằng inference compute

```mermaid
---
title: "Inference-compute: Prompt engineering (Intrinsic)"
---
flowchart TB
    P["Prompt"]:::plain --> L1["LLM"]:::llm --> O1["CoT output 1"]:::out
    O1 -->|"Evaluate and fix<br/>errors if any."| L2["LLM"]:::llm
    L2 --> O2["CoT output 2"]:::out
    O2 -->|"Evaluate and fix<br/>errors if any."| L3["LLM"]:::llm
    L3 --> O3["CoT output 3"]:::out
    O3 -.-> FA["Final answer"]:::plain
    classDef llm fill:#e9ecef,stroke:#495057,color:#000
    classDef out fill:#e9ecef,stroke:#495057,color:#000
    classDef plain fill:none,stroke:none
```

**Intrinsic:** `Prompt → LLM → CoT output 1`, rồi gọi lại cùng LLM với prompt bổ sung "evaluate and fix errors, if any" → CoT output 2 → lặp lại → CoT output 3. LLM này **không được huấn luyện để sửa**, chỉ dùng mẹo prompt. Vì không có feedback bên ngoài nên không biết output nào tốt nhất, nhưng mỗi bước được cho là đã sửa lỗi, nên lấy **output cuối** làm đáp án.

```mermaid
---
title: "Extrinsic:"
config:
  flowchart:
    wrappingWidth: 700
---
flowchart TB
    P["Prompt"]:::plain --> L1["LLM"]:::llm --> O1["CoT output 1"]:::lose
    O1 -->|"Evaluate and fix<br/>errors if any."| L2["LLM"]:::llm
    L2 --> O2["CoT output 2"]:::win
    O2 -->|"Evaluate and fix<br/>errors if any."| L3["LLM"]:::llm
    L3 --> O3["CoT output 3"]:::lose
    RM["Reward<br/>model"]:::rm
    O1 <-.-> RM
    O2 <-.-> RM
    O3 <-.-> RM
    RM ~~~ N["#45; Use ORM and compare the final answers<br/>#45; Use PRM and compare avg/sum/weighted scores"]:::plain
    classDef llm fill:#e9ecef,stroke:#495057,color:#000
    classDef lose fill:#f8c8d0,stroke:#c92a2a,color:#000
    classDef win fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef rm fill:#ffd8a8,stroke:#e8590c,color:#000
    classDef plain fill:none,stroke:none
    style N text-align:left
```

**Extrinsic:** quy trình y hệt, nhưng dùng **reward model** (hoặc heuristic, ví dụ chạy code xem có lỗi không) để chấm từng output và **chọn output điểm cao nhất**, không mặc định lấy output cuối. Dùng ORM thì so sánh đáp án cuối, dùng PRM thì so sánh điểm trung bình/tổng/có trọng số của các bước. Đây chính là sequential sampling (hay sequential revisions) ở [mục 7](#7-inference-time-scaling-sequential-sampling).

### Self-correction bằng training compute

![SFT và RL cho self-correction (SCoRe)](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/40-97m12s.jpg)

Ý tưởng giống train với CoT data: **thu thập revision data rồi fine-tune**. Revision data có dạng trajectory: **một chuỗi câu trả lời sai, theo sau là câu trả lời đúng**. Model học rằng sau các câu sai sẽ có câu đúng, nên khi lỡ sinh câu sai, nó biết sửa.

| Cách | Mô tả | Paper |
|---|---|---|
| **SFT cho self-correction** | LLM được fine-tune để sửa câu trả lời qua nhiều lần, tức học cách điều chỉnh phân phối output lúc test bằng cách dựa vào các lần thử trước | arXiv 2408.03314 |
| **RL cho self-correction (SCoRe)** | Dùng policy gradient với KL-divergence penalty so với một reference model cố định | *Training Language Models to Self-Correct via Reinforcement Learning* (DeepMind, 2024, arXiv 2409.12917) |

Paper SCoRe chỉ ra rằng **SFT cho self-correction không nhất thiết tốt hơn các lần thử song song độc lập** (tức self-consistency). Họ đề xuất huấn luyện bằng RL với các thành phần phạt được thiết kế cẩn thận để cải thiện kết quả **từ lần thử thứ nhất sang lần thử thứ hai**, không cần feedback bên ngoài. Nếu muốn đi sâu vào chi tiết kỹ thuật, các bạn hãy đọc trực tiếp paper.

```mermaid
---
title: After training
---
flowchart TB
    P["Prompt"]:::plain --> L1["LLM"]:::llm --> O1["CoT output 1"]:::out
    O1 -->|"Evaluate and fix<br/>errors if any."| L2["LLM"]:::llm
    L2 --> O2["CoT output 2"]:::out
    O2 -->|"Evaluate and fix<br/>errors if any."| L3["LLM"]:::llm
    L3 --> O3["CoT output 3"]:::win
    O3 -.-> FA["Final answer"]:::plain
    classDef llm fill:#e9ecef,stroke:#495057,color:#000
    classDef out fill:#e9ecef,stroke:#495057,color:#000
    classDef win fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef plain fill:none,stroke:none
```

Sau khi train, quy trình dùng **y hệt** bản inference compute (prompt → output 1 → output 2 → output 3, mặc định lấy output cuối nếu intrinsic). Khác biệt là LLM đã được huấn luyện để sửa nên phát hiện và sửa lỗi tốt hơn.

Trong thực tế, các công ty có PRM/ORM nội bộ và có tool (ví dụ code interpreter). Log hoặc lỗi khi chạy code có thể được đưa vào làm input cho lần sửa tiếp theo, tức **extrinsic self-correction** với feedback thật chứ không chỉ một prompt cố định.

---

## 11. Training with reasoning 4: internalizing search (Meta-CoT)

![Internalizing search (e.g., Meta-CoT)](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/42-103m04s.jpg)

**Trực giác:**

- **Bài đơn giản:** ta thường biết lời giải đúng ngay từ đầu, chỉ cần viết ra các bước rồi đáp án.
- **Bài phức tạp:** ta phải thử nhiều cách, có cách sai và có cách đúng một phần, học từ chúng, rồi tiếp tục cho đến khi tìm ra lời giải.

**Internalizing search** là huấn luyện model **tự biết search** như con người: thử ý tưởng, thấy sai thì backtrack, đi hướng khác. Cách làm: huấn luyện trên dữ liệu có nhiều lần thử, backtracking và search, tức tăng token budget để LLM search qua nhiều lần sinh.

### Meta-CoT

![Paper Meta-CoT (arXiv 2501.04682): CoT cổ điển không chứa quá trình sinh dữ liệu thật](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/43-105m04s.jpg)

Paper *Towards System 2 Reasoning in LLMs: Learning How to Think With Meta Chain-of-Thought* (arXiv 2501.04682) phân biệt **System 1** (câu hỏi đơn giản) và **System 2** (câu hỏi phức tạp, cần chú ý và thử nhiều cách). Ý chính:

- Với bài đơn giản, lời giải là một chuỗi thought rồi đáp án.
- Với bài phức tạp, lời giải thật **không phải tự hồi quy từ trái sang phải** (not auto-regressive): người giải thử một hướng, thấy sai thì chuyển hướng, backtrack… Sách giáo khoa chỉ ghi lời giải cuối, không ghi quá trình tìm ra nó.

Paper đề xuất dữ liệu dạng:

```text
q → z_1 → … → z_K → (s_1, …, s_n, a)
```

Trong đó `z_1 … z_K` là các **latent thought**, mỗi cái là một chuỗi thought có thể chưa đúng, cuối cùng là lời giải đúng `(s_1, …, s_n)` kèm đáp án `a`. Huấn luyện trên dữ liệu như vậy, model học cách thử nhiều hướng, backtrack và tiếp tục cho đến khi ra lời giải.

![Data preparation cho Meta-CoT](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/44-106m48s.jpg)

Quy trình gồm ba phần:

- **Data preparation:** dữ liệu suy luận trong kho pre-training không thể hiện quá trình sinh dữ liệu thật, nhất là với bài phức tạp, vốn là kết quả của nhiều suy luận ẩn và không diễn ra tuần tự từ trái sang phải.
- **How to collect data?** Dùng inference-time compute (search) để lấy mẫu nhiều lời giải → dùng chúng tạo dataset ban đầu → theo cách của **STaR** để bootstrap model qua nhiều vòng.
- **Training:** giống hệt CoT và huấn luyện LLM thông thường.

Phần khó nhất là **chuẩn bị dữ liệu**. Bài phức tạp có nhiều latent thought, bài đơn giản có ít latent thought.

![Biểu diễn token hoá của thuật toán A* trong paper Meta-CoT](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/45-110m08s.jpg)

Paper Meta-CoT thử nghiệm nhiều cách huấn luyện và thu thập dữ liệu có backtracking, ví dụ token hoá quá trình chạy thuật toán A* trên bài toán tìm đường trong mê cung.

### Dấu hiệu search trong các reasoning model

![Các bước backtracking (vàng) trong lời giải của o1 và DeepSeek-R1](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/46-110m48s.jpg)

Paper cũng phân tích output của o1, DeepSeek-R1 và Gemini 2.0 Flash Thinking, đánh dấu các bước **backtracking**: o1 viết "But we can consider q(x) = …", DeepSeek-R1 viết "wait, actually, since p(x) is monic of degree 2n, the leading term…". Đây là bằng chứng rằng các model này có internalize search. Paper cũng nhận xét o1 dùng nhiều compute hơn cho câu khó và ít hơn cho câu dễ.

**Một quan sát thú vị:** vì dữ liệu có ít latent thought cho câu đơn giản và nhiều latent thought cho câu phức tạp, model học được điều đó. Lúc inference, câu đơn giản được trả lời nhanh, câu khó thì model search lâu hơn và backtrack nhiều hơn.

![o3 suy nghĩ 3 phút 32 giây rồi trả lời câu hỏi về IMO](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/47-114m24s.jpg)

Các dấu hiệu này cũng thấy được trên o3. Nếu các bạn hỏi o3: *"Can you figure out what are the most difficult questions in international mathematical olympiad (IMO) and share why you believe it is the most difficult?"*, trong phần suy nghĩ model sẽ lập kế hoạch tìm bài báo xếp hạng độ khó, tìm web, đổi chiến lược khi trang khó mở… Bỏ qua phần tìm kiếm, phần còn lại chính là các latent thought đang search qua các khả năng. Với câu hỏi này, model có thể suy nghĩ đến **3 phút 32 giây** rồi mới trả về danh sách các bài IMO khó nhất kèm lý do.

**Các kỹ thuật có thể kết hợp.** Lúc đầu o3 thường chỉ hiện "Thinking" mà không hiện gì; có thể đó là lúc model chạy search lúc inference against một verifier để chọn hướng có tiềm năng nhất, sau đó mới hiện latent thought. Phía sau, hệ thống cũng có thể dùng thêm self-consistency.

*Lưu ý:* OpenAI không công bố cụ thể cách họ làm; có thể không phải Meta-CoT, nhưng rõ ràng họ có cơ chế nào đó để internalize search.

---

## 12. Deep research: reasoning model kết hợp tool

```mermaid
---
title: "Deep Research Tool: Tool calling + Thinking/Reasoning models"
---
flowchart TB
    TL["Thinking<br/>LLM"]:::llm <--> AG["Multi-step<br/>Agent"]:::agent
    P["Prompt"]:::plain --> AG --> R["Response"]:::plain
    AG <--> TO["Tools"]:::tools
    AG <--> ME["Memory"]:::mem
    classDef llm fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef agent fill:#f8c8d0,stroke:#c92a2a,color:#000
    classDef tools fill:#ffd8a8,stroke:#e8590c,color:#000
    classDef mem fill:#a5d8ff,stroke:#1971c2,color:#000
    classDef plain fill:none,stroke:none
```

Ở [tuần 3](06-ai-agent-workflow-tool-calling-va-mcp.md#mức-4-multi-step-agents) các bạn đã học multi-step agent: agent giao tiếp với LLM, tool và memory, và dùng prompt engineering (như ReAct) để ép LLM suy nghĩ. Với reasoning model, ta có thể **thay LLM thường bằng thinking LLM** và bỏ bớt phần prompt engineering không cần thiết, vì model đã tự biết suy nghĩ, search và backtrack. Các công cụ deep research trong thực tế được xây như vậy, không dùng LLM thường kèm ReAct.

![Trang giới thiệu deep research của OpenAI](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/49-117m52s.jpg)

OpenAI giới thiệu **deep research** khoảng tháng 2/2025, mô tả là "một năng lực agent mới, thực hiện nghiên cứu nhiều bước trên internet cho nhiệm vụ phức tạp, hoàn thành trong vài chục phút việc con người mất nhiều giờ". Họ không nói chi tiết cách xây. Bản cập nhật 17/7/2025 cho deep research dùng thêm **trình duyệt trực quan** (visual browser) như một phần của ChatGPT agent.

![Deep research trên ChatGPT hỏi lại để làm rõ yêu cầu](tai-lieu/08-reasoning-model-va-inference-time-scaling/slides/50-119m52s.jpg)

Nếu các bạn chọn deep research và hỏi, ví dụ, "Can you create a detailed summary of every technique for training thinking and reasoning models", hệ thống thường **hỏi lại để làm rõ** trước (ở đây là hỏi "thinking and reasoning models" là LLM hay khoa học nhận thức), rồi mới bắt đầu quy trình agent và hiện activity cùng các nguồn. Một lượt deep research thường mất vài chục phút.

```mermaid
---
title: "In practice, deep research is multi-agent:"
---
flowchart TB
    P["Prompt"]:::plain --> PR["Prompt rewriter"]:::rw --> MA["Manager<br/>Agent"]:::agent
    MA --> W1["Web Search<br/>Agent"]:::ws
    MA --> W2["Web Search<br/>Agent"]:::ws
    MA --> W3["Web Search<br/>Agent"]:::ws
    W1 <--> G1
    W2 <--> G2
    W3 <--> G3
    subgraph G1[" "]
        direction TB
        t1["Tools"]:::tools ~~~ l1["Thinking<br/>LLM"]:::llm ~~~ m1["Memory"]:::mem
    end
    subgraph G2[" "]
        direction TB
        t2["Tools"]:::tools ~~~ l2["Thinking<br/>LLM"]:::llm ~~~ m2["Memory"]:::mem
    end
    subgraph G3[" "]
        direction TB
        t3["Tools"]:::tools ~~~ l3["Thinking<br/>LLM"]:::llm ~~~ m3["Memory"]:::mem
    end
    classDef rw fill:#ffec99,stroke:#f08c00,color:#000
    classDef agent fill:#f8c8d0,stroke:#c92a2a,color:#000
    classDef ws fill:#a5d8ff,stroke:#1971c2,color:#000
    classDef tools fill:#ffd8a8,stroke:#e8590c,color:#000
    classDef llm fill:#b2f2bb,stroke:#2f9e44,color:#000
    classDef mem fill:#eaddd7,stroke:#846358,color:#000
    classDef plain fill:none,stroke:none
    style G1 stroke-dasharray: 3 3
    style G2 stroke-dasharray: 3 3
    style G3 stroke-dasharray: 3 3
```

Như ở [tuần 3, phần multi-agent](06-ai-agent-workflow-tool-calling-va-mcp.md#mức-5-multi-agent-systems-và-giao-thức-a2a), deep research trong thực tế là **multi-agent**:

1. **Prompt rewriter** (người dùng không thấy) sửa ngữ pháp, chính tả của prompt.
2. **Manager agent** chạy song song nhiều **web search agent**, mỗi agent có tool, thinking LLM và memory riêng.
3. Khi các agent xong, manager agent tổng hợp thông tin thành báo cáo cuối gửi người dùng.

Ở [Project 4](09-xay-dung-he-thong-deep-research.md), các bạn sẽ thực hành nhiều kỹ thuật inference-time scaling và xây một hệ thống giống deep research nhưng đơn giản hơn nhiều.

---

## Lỗi thường gặp và mẹo

- **Đặt max tokens quá thấp với reasoning model.** Model như DeepSeek-R1 sinh rất nhiều token suy luận trước khi trả lời; giới hạn vài trăm token có thể cắt ngang phần thinking. Hãy đặt lên hàng nghìn (ví dụ 9000).
- **Dùng reasoning model cho mọi câu hỏi.** Câu hỏi đơn giản không cần reasoning; các bạn chỉ tốn thêm thời gian và token. Chọn chế độ nhanh khi cần tốc độ, chế độ thinking cho việc phức tạp, và bậc cao nhất (kiểu Pro) khi cần độ tin cậy cao; ở thời điểm ghi hình, ba lựa chọn đó lần lượt là o4-mini, o3 và o3-pro.
- **Tin rằng phần thinking hiển thị là trace thật.** Với OpenAI, đó là bản diễn đạt lại. Nếu cần xem token suy luận thật (để nghiên cứu hay debug), dùng model mở như DeepSeek-R1.
- **Thử CoT trên model quá lớn để "thấy tác dụng".** Model 8B, 70B thường đã tự suy luận; dùng model nhỏ như Llama-3.2-3B để thấy rõ khác biệt. Model nhỏ có thể không theo đúng định dạng ví dụ, nên cần thử lại vài lần.
- **Dùng majority voting cho tác vụ mở.** Bỏ phiếu chỉ có nghĩa khi đáp án parse được và so sánh được (toán, trắc nghiệm). Với viết lách, dùng reward model.
- **Giữ định dạng đáp án cố định.** Yêu cầu model kết thúc bằng một mẫu như `So, <đáp án>.` giúp parse đáp án cuối, điều kiện cần cho majority voting và đánh giá tự động.
- **Chọn kiểu sampling theo độ khó.** Câu dễ và trung bình: sequential sampling (sửa dần). Câu khó: parallel sampling (thử nhiều hướng).
- **Kiểm tra special token bằng tokenizer.** Một chuỗi như `<scratchpad>` có thể bị tách thành nhiều token nếu chưa được thêm vào vocabulary; dùng Tiktokenizer để chắc chắn tag là một token.

## Câu hỏi thường gặp

**Reasoning model có phải là một kiến trúc mới không?**
Không. Reasoning model vẫn là LLM với cùng kiến trúc; khác biệt nằm ở cách nó sinh token (sinh reasoning trace trước câu trả lời), đến từ thuật toán lúc inference, từ dữ liệu và phương pháp huấn luyện, hoặc cả hai.

**Tree of Thoughts có tốt hơn CoT + self-consistency không?**
Về bản chất hai cách gần nhau; với đủ compute, CoT + SC nhiều nhánh cũng cho kết quả rất tốt. Ưu điểm của ToT là hiệu quả: nhờ chấm điểm giữa chừng, nó cắt sớm các nhánh kém thay vì để mọi nhánh sinh đến hết.

**Khi nào nên dùng ORM, khi nào dùng PRM?**
ORM dễ xây vì chỉ cần nhãn cho đáp án cuối, và với tác vụ kiểm chứng được thì gán nhãn tự động được. PRM cho kết quả tốt hơn vì đánh giá từng bước, nhưng nhãn từng bước khó thu thập; các phương pháp như OmegaPRM dùng MCTS để tự động hoá việc này. PRM còn có lợi thêm là dùng được để pruning khi search lúc inference.

**Intrinsic và extrinsic self-correction khác nhau ở đâu khi chọn đáp án?**
Intrinsic không có tín hiệu bên ngoài nên mặc định lấy output cuối. Extrinsic có reward model, verifier hoặc log chạy code, nên chọn output có điểm cao nhất, không nhất thiết là output cuối.

**Vì sao reasoning model trả lời câu dễ nhanh mà câu khó lại nghĩ rất lâu?**
Vì dữ liệu huấn luyện kiểu Meta-CoT có ít latent thought cho câu đơn giản và nhiều latent thought cho câu phức tạp. Model học được phân phối đó, nên tự phân bổ nhiều compute hơn cho câu khó.

**Có cần ReAct khi xây agent với reasoning model không?**
Thường là không cần nhiều. Thinking LLM đã tự lập kế hoạch, search và backtrack, nên các bạn có thể bỏ bớt prompt engineering kiểu ReAct và tập trung vào tool, memory và cách phối hợp các agent.

## Tóm tắt

- **Reasoning model** vẫn là LLM, nhưng sinh reasoning trace (nhiều bước, nhiều hướng) trước khi trả lời. Ví dụ: dòng o của OpenAI, Gemini 2.5 Pro, Grok 4, DeepSeek-R1 (mở, giấy phép MIT, hiện trace thật). Model càng suy nghĩ lâu càng tốn token.
- **Hai hướng:** inference-time scaling (giữ nguyên trọng số, cho sinh thêm token) và training with reasoning (huấn luyện tiếp). Thực tế kết hợp cả hai.
- **CoT prompting:** few-shot CoT hoặc zero-shot CoT ("Let's think step by step."). Định dạng cố định giúp parse đáp án cuối.
- **Self-consistency** (parallel sampling, best-of-N): sinh N nhánh, chọn bằng **majority voting** (domain có đáp án rõ) hoặc **reward model** (mọi domain).
- **Tree of Thoughts** coi decoding là bài toán search, hiệu quả nhờ pruning. Paper *Scaling LLM Test-Time Compute Optimally* so sánh best-of-N, beam search, lookahead search với PRM.
- **Sequential sampling:** sinh rồi sửa tuần tự K lần. Tuần tự hợp với câu dễ và trung bình, song song hợp với câu khó.
- **Train với CoT data:** STaR bootstrap dữ liệu (few-shot CoT → giữ mẫu đúng → fine-tune → lặp). Thêm special token như `<think>` (một token trong DeepSeek-R1) để tách suy luận và đáp án.
- **RL với reward model:** LLM sinh nhiều rollout, reward model chấm, PPO cập nhật. **ORM** chỉ chấm đáp án cuối (dễ gán nhãn tự động với tác vụ kiểm chứng được). **PRM** chấm từng bước (*Let's Verify Step by Step*), tốt hơn nhưng khó mở rộng; OmegaPRM dùng MCTS để tự động hoá. PRM còn dùng để **search against verifier** lúc inference.
- **Self-correction:** intrinsic (không feedback, lấy output cuối) và extrinsic (reward model hoặc log của tool chọn output tốt nhất). Bằng prompt ("evaluate and fix errors, if any") hoặc training (SFT trên revision data, RL với **SCoRe**).
- **Internalizing search (Meta-CoT):** huấn luyện trên dữ liệu `q → z_1 … z_K → lời giải` để model tự thử, backtrack, search. Câu khó có nhiều latent thought hơn. o1 và DeepSeek-R1 có dấu hiệu backtracking rõ ràng.
- **Deep research** = multi-agent (prompt rewriter → manager agent → nhiều web search agent có tool, thinking LLM, memory) dùng thinking LLM thay cho ReAct prompting.

---

[← Bài trước](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md) · [Mục lục](README.md) · [Bài tiếp →](09-xay-dung-he-thong-deep-research.md)
