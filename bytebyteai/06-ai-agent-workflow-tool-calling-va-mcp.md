# Bài 6: Hiểu và xây dựng AI Agent — từ workflow, tool calling, MCP đến multi-agent

[← Bài trước](05-xay-dung-chatbot-cham-soc-khach-hang-rag.md) · [Mục lục](README.md) · [Bài tiếp →](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md)

"Agent" là một trong những thuật ngữ nóng nhất trong AI những năm gần đây: rất nhiều team, startup và công ty lớn đang xây agent, và các bạn sẽ thấy chữ này khắp nơi, từ mạng xã hội, YouTube đến các billboard ở San Francisco ("Put AI agents to work for people"). Bài này giúp các bạn hiểu agent thật sự là gì ở mức kỹ thuật: một agent được ghép từ những thành phần nào, và đi qua từng mức "agency" từ đơn giản đến phức tạp. Đây là nền tảng lý thuyết cho Project 3, nơi các bạn xây một **Ask-the-Web agent**, tức một hệ thống giống Perplexity nhưng đơn giản hơn nhiều.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [LLM và agent khác nhau thế nào](#llm-và-agent-khác-nhau-thế-nào)
- [Làm cho LLM có năng lực hơn](#làm-cho-llm-có-năng-lực-hơn)
- [Định nghĩa agent và 5 mức agency](#định-nghĩa-agent-và-5-mức-agency)
- [Mức 1: Simple processor](#mức-1-simple-processor)
- [Mức 2: Workflows](#mức-2-workflows)
- [Mức 3: Tool calling](#mức-3-tool-calling)
- [Chuẩn hoá tool: auto-formatting và MCP](#chuẩn-hoá-tool-auto-formatting-và-mcp)
- [Mức 4: Multi-step agents](#mức-4-multi-step-agents)
- [Mức 5: Multi-agent systems và giao thức A2A](#mức-5-multi-agent-systems-và-giao-thức-a2a)
- [Đánh giá agent và các framework](#đánh-giá-agent-và-các-framework)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Phân biệt được LLM và agent, và hiểu agent gồm những thành phần nào (LLM, tools, memory, phần mềm điều phối).
- Nắm được 5 mức agency: simple processor, workflows, tool caller, multi-step agent, multi-agent.
- Biết 5 mẫu workflow phổ biến (prompt chaining, routing, reflection, parallelization, orchestrator-workers) và khi nào dùng từng mẫu.
- Hiểu cơ chế tool calling từ bên trong, cách chuẩn hoá tool bằng auto-formatting và **MCP**, và cách LangChain làm sẵn những việc này.
- Hiểu vòng lặp Thought → Action → Observation của multi-step agent và các kỹ thuật ReAct, Reflexion, ReWOO, tree search.
- Biết khi nào nên dùng workflow, khi nào nên dùng agent, và cách đánh giá một agent.

## Chuẩn bị

- Kiến thức của tuần 1 và 2: LLM sinh token thế nào, system prompt và user prompt, prompt engineering, RAG.
- Python cơ bản (hàm, type hints, docstring) để đọc các đoạn code minh hoạ.
- Nếu các bạn muốn tự chạy lại các ví dụ về tool calling, chỉ cần một playground LLM bất kỳ cho phép sửa system prompt, max tokens và temperature. Các ví dụ trong bài dùng playground của **Hyperbolic** với các model Llama (tại thời điểm ghi hình, năm 2025). Nếu playground không còn các model này, các bạn dùng nhà cung cấp khác hoặc chạy model cục bộ bằng Ollama đều được.

---

## LLM và agent khác nhau thế nào

![LLM vs. Agent: thêm năng lực cho LLM thì có agent](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/03-02m32s.jpg)

Cách hiểu trực giác nhất: **thêm năng lực cho LLM thì ta có agent**. Agent là một LLM "mạnh hơn", có thêm tool, thêm các thành phần khác và một phần mềm điều phối chúng.

- **LLM là tĩnh:** nó chỉ sinh output dựa trên tham số đã học, tức dự đoán token tiếp theo sao cho giống dữ liệu internet.
- LLM **không có tính tự chủ (autonomy) hay agency** để lập kế hoạch, thực hiện hành động hay chia nhiệm vụ phức tạp thành nhiệm vụ con. Đó lại chính là những gì ta muốn, để hệ thống có thể làm việc thay người dùng.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
---
flowchart LR
    P1["Write an email to my boss to take<br/>one day off"] --> L["LLM"]
    P2["Write a full report on housing market<br/>and share existing opportunities"] --> A["Agent"]
    style L fill:#b2f2bb,stroke:#333
    style A fill:#ffc9c9,stroke:#333
    style P1 fill:none,stroke:none
    style P2 fill:none,stroke:none
```

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Examples of agents"
---
flowchart TB
    E1["Legal agents: automate legal research, drafting, and analysis (e.g., Harvey)"]
    E2["AI sales agents: automate sales for prospecting, lead revival, etc (e.g., 11x)"]
    E3["Phone agents: automate phone calls that handle customer conversations end-to-end (e.g., Bland)"]
    E4["Computer-using agents: Using a computer to complete tasks (e.g., OpenAI's Operator)"]
    E5["Coding agents: perform software development tasks automatically (e.g., OpenAI's codex)"]
    E6["OpenAI agent"]
    E1 ~~~ E2 ~~~ E3 ~~~ E4 ~~~ E5 ~~~ E6
```

So sánh hai yêu cầu:

- "Viết email xin sếp nghỉ một ngày" → LLM xử lý tốt.
- "Viết báo cáo đầy đủ về thị trường nhà đất và chia sẻ các cơ hội hiện có" → LLM rất có thể thất bại vì prompt quá phức tạp, đòi hỏi tải nhận thức lớn: phải tìm kiếm web, đọc báo cáo, phân tích, tìm xu hướng rồi mới nêu được cơ hội. Agent được xây để xử lý loại prompt này.

### Các loại agent hiện nay

| Loại | Việc làm | Ví dụ |
|---|---|---|
| Legal agents | Tự động nghiên cứu, soạn thảo, phân tích pháp lý | Harvey |
| AI sales agents | Tự động bán hàng: tìm khách tiềm năng, khôi phục lead… | 11x |
| Phone agents | Tự động xử lý cuộc gọi với khách hàng từ đầu đến cuối | Bland |
| Computer-using agents | Dùng máy tính và trình duyệt để hoàn thành nhiệm vụ | OpenAI Operator (nay gộp vào ChatGPT agent) |
| Coding agents | Tự động làm các tác vụ phát triển phần mềm | OpenAI Codex |
| Agent đa dụng | Làm các nhiệm vụ phức tạp bất kỳ | OpenAI agent (agent mode của ChatGPT) |

Ba sản phẩm của OpenAI minh hoạ rõ agent làm được gì:

- **Codex:** kết nối với codebase hoặc Git repo, các bạn mô tả một task ("có bug ở nhánh này, tìm và sửa giúp") và agent lo toàn bộ quy trình, có thể gửi cả pull request.
- **Operator** (bản độc lập đã ngừng từ tháng 8/2025, chức năng được gộp vào ChatGPT agent): agent dùng trình duyệt riêng, tự mở web, tìm kiếm, quyết định vào thêm trang nào, rồi chia sẻ kết quả.
- **Agent mode** của ChatGPT: hỏi bất kỳ điều gì, agent tự lập kế hoạch, tìm web, dùng nhiều tool. Thường mất vài phút đến 10–20 phút hoặc hơn.

![Kết quả agent mode: khách sạn 5 sao ở Bora Bora và chuyến bay từ San Francisco](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/05-09m12s.jpg)

*Ví dụ một yêu cầu nhiều ràng buộc giao cho agent mode và kết quả trả về.*

Nếu các bạn giao cho agent mode một yêu cầu nhiều ràng buộc, ví dụ: liệt kê khách sạn 5 sao còn phòng ở Bora Bora cho chuyến đi 5 ngày (ngày linh hoạt ±1, trong khoảng tuần 2 đến tuần 4 của tháng 8), kèm chuyến bay từ San Francisco, không bay đêm, không quá dài, không quá đắt nhưng vẫn cao cấp, agent có thể làm việc khoảng **10 phút** (ví dụ 35 lượt tìm kiếm, 44 nguồn) rồi trả về bảng khách sạn với điểm nổi bật, giá, các lựa chọn chuyến bay và nguồn tham khảo.

![Agent tự mở trình duyệt, vào trip.com tìm chuyến bay SFO → BOB](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/06-10m56s.jpg)

*Toàn bộ quá trình làm việc của agent có thể xem lại từng bước.*

Khi bấm vào "Worked for 10 minutes", các bạn sẽ thấy toàn bộ quá trình: agent dựng môi trường, mở trình duyệt, vào booking.com, united.com, trip.com…, đôi khi gặp "Access Denied" rồi tìm cách khác. Tự làm việc này sẽ mất ít nhất một giờ. Kết quả ít nhất cũng là một điểm khởi đầu tốt, giúp rút ngắn nhiều phần khám phá ban đầu.

---

## Làm cho LLM có năng lực hơn

Câu hỏi trung tâm khi xây agent là: **làm sao để LLM có năng lực hơn?**

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: How to make LLMs more capable?
---
flowchart LR
    Q1["How is the weather<br/>today in San Francisco?"] --> L1["LLM"] --> X1["?"] -.-|"+"| T1["Weather API"]
    Q2["What is 1482493 + 183753"] --> L2["LLM"] --> X2["?"] -.-|"+"| T2["Calculator"]
    Q3["Where is my order?"] --> L3["LLM"] --> X3["?"] -.-|"+"| T3["Database<br/>access"]
    Q4["Who scored in Barcelona<br/>game today?"] --> L4["LLM"] --> X4["?"] -.-|"+"| T4["Web Search"]
    Q5["Write a full report on<br/>housing market and share<br/>current opportunities"] --> L5["LLM"] --> X5["?"] -.-|"+"| T5["Memory"]
    Q6["What is your refund policy"] --> L6["LLM"] --> X6["?"] -.-|"+"| T6["RAG"]
    classDef llm fill:#b2f2bb,stroke:#333
    classDef tool fill:#ffc9c9,stroke:#333,stroke-dasharray: 4 3
    classDef plain fill:none,stroke:none
    class L1,L2,L3,L4,L5,L6 llm
    class T1,T2,T3,T4,T5,T6 tool
    class Q1,Q2,Q3,Q4,Q5,Q6,X1,X2,X3,X4,X5,X6 plain
```

Mỗi loại câu hỏi cần một thành phần bổ sung:

| Câu hỏi | LLM thiếu gì | Bổ sung |
|---|---|---|
| Thời tiết hôm nay ở San Francisco thế nào? | Dữ liệu trực tiếp | Weather API |
| 1482493 + 183753 = ? | Khả năng tính toán chính xác | Calculator |
| Đơn hàng của tôi đâu? | Dữ liệu nội bộ | Database access |
| Ai ghi bàn trong trận Barcelona hôm nay? | Thông tin mới | Web search |
| Viết báo cáo đầy đủ về thị trường nhà đất… | Khả năng tinh chỉnh dần | Memory |
| Chính sách hoàn tiền của bạn là gì? | Tài liệu công ty | RAG (đã học tuần 2) |

### LLM khi không có tool

![Llama-3.3-70B-Instruct biết mình không có dữ liệu thời tiết trực tiếp](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/08-13m36s.jpg)

Nếu các bạn hỏi **Llama-3.3-70B-Instruct** (ví dụ trên playground của Hyperbolic, max tokens 60, temperature 0.1) câu "How is the weather in San Francisco today?", model sẽ trả lời rằng nó là LLM, không có quyền truy cập thời tiết thời gian thực, và gợi ý xem AccuWeather, Weather.com. Model không hallucinate là tốt, nhưng điều ta muốn là một model *trả lời được* thời tiết.

![Phép nhân nhỏ đúng, phép nhân lớn sai](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/09-16m48s.jpg)

Với toán:

- "3+3" → 6, đúng, vì model gần như chắc chắn đã thấy ví dụ này trong dữ liệu huấn luyện.
- "20000 × 430495" → 8.609.900.000, cũng đúng.
- Một phép nhân phức tạp hơn → kết quả **gần đúng nhưng sai** (so với máy tính).

Với con người, bài này rất dễ vì ta có công cụ: mở calculator mất vài giây và kết quả luôn tin cậy. Với LLM, không có công cụ thì gần như bất khả thi, vì nó chỉ dùng trọng số đã học để đoán token chứ chưa học "thuật toán" cộng hay nhân số lớn. Vì vậy, việc **trang bị tool và các thành phần khác** cho LLM là rất quan trọng.

---

## Định nghĩa agent và 5 mức agency

Tìm Google "what is an AI agent" sẽ thấy rất nhiều định nghĩa từ Google Cloud, IBM, Microsoft, Databricks, AWS, NVIDIA, Salesforce… với thuật ngữ khác nhau nhưng cốt lõi giống nhau. Ví dụ Google Cloud: *"AI agents are software systems that use AI to pursue goals and complete tasks on behalf of users."*

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: What is an agent?
---
flowchart LR
    P["Prompt"] --> A
    subgraph AS["Agentic system"]
        L["LLM"] <-->|"plan/reason"| A["Agent<br/>(Software)"]
        A <-->|"action"| T["Tools"]
        A <-->|"Store/<br/>retrieve"| M["Memory"]
    end
    A --> R["Response"]
    style AS fill:none,stroke:#333,stroke-dasharray: 3 3
    style L fill:#b2f2bb,stroke:#333
    style A fill:#ffc9c9,stroke:#333
    style T fill:#ffec99,stroke:#333
    style M fill:#a5d8ff,stroke:#333
    style P fill:none,stroke:none
    style R fill:none,stroke:none
```

*Sơ đồ agentic system, theo khoá Agents của Hugging Face.*

**Định nghĩa dùng trong khoá này:** agent là *một hệ thống phần mềm dùng LLM để theo đuổi mục tiêu và hoàn thành nhiệm vụ thay người dùng*. Agent **lập kế hoạch, suy luận, gọi tool và dựa vào memory** để hoàn thành nhiệm vụ phức tạp.

Đọc sơ đồ:

- **Agent (software)** ở giữa (màu hồng). Gọi là agent vì nó điều phối nhiều thành phần và dịch vụ, nhưng bản chất vẫn là một phần mềm.
- **LLM:** thành phần dự đoán token cốt lõi, giúp agent **plan/reason**.
- **Tools** (calculator, web search…): cho phép agent **thực hiện hành động** (action).
- **Memory:** lưu và truy xuất thông tin (store/retrieve). Có thể thêm các thành phần khác như RAG.
- Prompt đi vào agent. Agent điều phối một chuỗi tác vụ, khi tin rằng nhiệm vụ đã xong thì trả response. Toàn bộ khung chấm chấm là **agentic system**.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: Different levels of agency
---
flowchart TB
    T["Agents have autonomy. LLMs don't.<br/>Agentic systems can have different levels of agency:"]
    T --- L1["1- Simple processor"] --> L2["2- Workflows"] --> L3["3- Tool caller"] --> L4["4- Multi-step agent"] --> L5["5- Multi-agent"]
    style T fill:none,stroke:none
```

**Agent có tính tự chủ, LLM thì không.** Trao toàn quyền tự chủ ngay từ đầu thì rất phức tạp, nên ta tăng dần từng bước. Có 5 mức agency, từ thấp đến cao:

1. **Simple processor**
2. **Workflows**
3. **Tool caller**
4. **Multi-step agent**
5. **Multi-agent**

Có nhiều tranh luận về việc từ mức nào trở đi mới gọi là "agent". Các phần sau đi lần lượt từng mức; mỗi mức giải quyết một hạn chế của mức trước.

---

## Mức 1: Simple processor

Mức thấp nhất: phần mềm chỉ tương tác với LLM để trả lời prompt, tức chỉ lấy mẫu (sampling, ví dụ top-k) từ LLM. Prompt vào phần mềm, phần mềm gửi sang LLM (có thể kèm chút prompt engineering), LLM sinh token từng cái một trong vòng lặp, xong thì phần mềm trả response. Hệ thống này **không lập kế hoạch** và coi mọi việc là quy trình một bước, nên **không được coi là agentic system**.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: LLM is just a model that predicts the next token
---
flowchart LR
    A1["How is the weather today<br/>in San Francisco?"] --> B1["LLM"] --> C1["It"]
    A2["How is the weather today<br/>in San Francisco? It"] --> B2["LLM"] --> C2["is"]
    A3["How is the weather today<br/>in San Francisco? It is"] --> B3["LLM"] --> C3["sunny"]
    A4["How is the weather today<br/>in San Francisco? It is<br/>sunny"] --> B4["LLM"] --> C4["."]
    A5["How is the weather today<br/>in San Francisco? It is<br/>sunny."] --> B5["LLM"] --> C5["#lt;EOS#gt;"]
    classDef llm fill:#b2f2bb,stroke:#333
    classDef plain fill:none,stroke:none
    class B1,B2,B3,B4,B5 llm
    class A1,A2,A3,A4,A5,C1,C2,C3,C4,C5 plain
```

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: A software implements the generation loop logic
---
flowchart LR
    Q["How is the weather today<br/>in San Francisco?"] --> SW["Software"] --> R["It is sunny."]
    SW <--> L["LLM"]
    MT["More tasks:<br/>Tokenization<br/>Prompt engineering<br/>Create #lt;user, assistant#gt; template<br/>..."]
    style L fill:#b2f2bb,stroke:#333
    style SW fill:#ffc9c9,stroke:#333
    style Q fill:none,stroke:none
    style R fill:none,stroke:none
    style MT fill:none,stroke:none
```

Nhắc lại: LLM chỉ dự đoán **token tiếp theo**. "How is the weather today in San Francisco?" → "It", rồi "… It" → "is", → "sunny", → ".", → `<EOS>`. Trong thực tế luôn có một **phần mềm** cài đặt vòng lặp này và lo các việc khác: tokenization, prompt engineering, tạo template `<user, assistant>` đúng như lúc model được huấn luyện. Các sơ đồ trong bài đôi khi vẽ câu hỏi đi thẳng vào LLM và ra câu trả lời cho gọn, nhưng các bạn nên luôn nhớ rằng có phần mềm này ở giữa.

![Hàm generate: vòng lặp sinh token](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/13-26m40s.jpg)

Phần mềm đó trông như sau:

```python
def generate(self, messages: list[dict]) -> str:
    """
    messages: e.g. [{"role": "user", "content": "Hello"}]
    Returns the full assistant reply as text.
    """
    # 1. Build a prompt with system / user / assistant roles.
    prompt_text = self.chat_template.apply(
        self.prompt_engineer.build_prompt(messages)
    )

    # 2. Tokenize prompt.
    token_ids = self.tokenizer.encode(prompt_text)

    # 3. Autoregressive loop.
    for _ in range(self.max_tokens):
        next_id = self.llm.predict_next(token_ids)
        token_ids.append(next_id)

        # Stop if we hit an EOS (or any custom) token.
        if next_id in self.stop_tokens:
            break

    # 4. Detokenize and return only the assistant's part.
    generated_text = self.tokenizer.decode(token_ids)
    return self.chat_template.extract_assistant_reply(generated_text)
```

Bốn bước: dựng prompt theo chat template, tokenize, chạy vòng lặp tự hồi quy (`predict_next` đến khi gặp token dừng hoặc hết `max_tokens`), rồi decode và chỉ lấy phần trả lời của assistant. Hãy ghi nhớ vòng lặp này: ở mức tool calling, chính phần mềm này sẽ "dừng vòng sinh" để chạy tool.

---

## Mức 2: Workflows

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "2. Workflows"
---
flowchart LR
    T["An AI workflow is a fixed series of steps  =#gt; specify the flow of information"]
    P["prompt"] --> A[" "]
    subgraph PW["Predefined workflow"]
        A --> B[" "] --> C{" "}
        C --> D[" "]
        C --> E[" "]
        B --> F[" "]
        E --> G[" "]
        F --> G
        D --> H[" "]
        G --> H
    end
    H --> R["response"]
    DEV["Developer:<br/>Designs a predefined code path<br/>Implements an orchestrator"]
    RT["At runtime:<br/>#45; no planning<br/>#45; each step is executed in a known and deterministic order<br/>#45; multiple LLM calls or classical code steps"]
    style PW fill:none,stroke:#333,stroke-dasharray: 3 3
    classDef plain fill:none,stroke:none
    class T,P,R,DEV,RT plain
```

**AI workflow là một chuỗi bước cố định**, quy định cách thông tin chảy qua hệ thống.

- **Developer:** thiết kế sẵn một đường đi trong code (predefined code path) và cài đặt một **orchestrator** để chuyển thông tin theo đường đó.
- **Lúc runtime:** **không có planning**. Mỗi bước chạy theo thứ tự đã biết và xác định (deterministic). Mỗi bước có thể là một lần gọi LLM, một bước code cổ điển, một model ML hay một heuristic.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
---
flowchart LR
    T["Common workflow patterns:"]
    T --- P1["Prompt chaining"]
    T --- P2["Routing"]
    T --- P3["Parallelization"]
    T --- P4["Reflection"]
    T --- P5["Orchestrator-workers"]
```

Hầu hết workflow hiện nay thuộc 5 mẫu: **prompt chaining**, **routing**, **parallelization**, **reflection** và **orchestrator-workers**.

### Prompt chaining

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "2.1: Prompt chaining"
---
flowchart TB
    N["For complex tasks, a single prompt can overwhelm LLMs. The high cognitive load might:<br/>#45; Neglect parts of the instruction<br/>#45; Context drift: LLM loses track of the initial context<br/>#45; Error propagation<br/>#45; Hallucination due to increased cognitive load"]
    subgraph EX["Example: an agentic system for market research tasks"]
        direction LR
        P["Analyze housing market, summarize<br/>finding, identify trends, and share<br/>current opportunities"] --> L["LLM"]
    end
    N ~~~ EX
    style N fill:none,stroke:none,text-align:left
    style P fill:none,stroke:none
    style EX fill:none,stroke:none
    style L fill:#b2f2bb,stroke:#333
```

Với nhiệm vụ phức tạp, một prompt duy nhất có thể làm LLM quá tải (cognitive load cao):

- **Bỏ sót** một phần chỉ dẫn.
- **Context drift:** LLM mất dấu yêu cầu và ngữ cảnh ban đầu.
- **Error propagation:** câu trả lời cần nhiều bước suy luận, sai ở một bước sẽ lan và tích luỹ sang các bước sau.
- **Hallucination** do tải nhận thức tăng.

Ví dụ một hệ thống nghiên cứu thị trường nhận prompt: *"Analyze housing market, summarize findings, identify trends, and share current opportunities."* Quá nhiều việc cho một LLM.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
---
flowchart LR
    p["prompt"] --> L1
    subgraph WF[" "]
        L1["LLM"] --> L2["LLM"] --> L3["LLM"]
    end
    L3 --> r["response"]
    N1["Process subtasks sequentially<br/>The output of one step is the input for the next step"]
    N2["If workflow is designed carefully, it can engage in<br/>tasks requiring multi-step reasoning and planning."]
    style WF fill:none,stroke:#333,stroke-dasharray: 3 3
    classDef llm fill:#b2f2bb,stroke:#333
    classDef plain fill:none,stroke:none
    class L1,L2,L3 llm
    class p,r,N1,N2 plain
```

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Analyze housing market ----> summarize finding ----> identify trends ----> share current opportunities"
---
flowchart TB
    U["user query"] -->|"Prompt 1: Analyze the market<br/>specified in {user query}"| M1["LLM"]
    M1 -->|"Prompt 2: Summarize<br/>findings in {output1}"| M2["LLM"]
    M2 -->|"Prompt3: Identify<br/>trends in {output2}"| M3["LLM"]
    M3 -->|"Prompt4: Share<br/>opportunities given<br/>{output1} and {output 2}"| M4["..."]
    classDef llm fill:#b2f2bb,stroke:#333
    classDef plain fill:none,stroke:none
    class M1,M2,M3 llm
    class U,M4 plain
```

**Prompt chaining** chia nhiệm vụ thành các **nhiệm vụ con đơn giản, cố định**, xử lý tuần tự: output của bước trước là input của bước sau. Nếu thiết kế cẩn thận, workflow này xử lý được các nhiệm vụ cần suy luận và lập kế hoạch nhiều bước, vì phần lập kế hoạch đã được làm trước, lúc thiết kế workflow.

Với ví dụ thị trường nhà đất (phần mềm tự dựng prompt và nối chúng):

| Bước | Prompt | Trách nhiệm duy nhất của LLM |
|---|---|---|
| 1 | `Analyze the market specified in {user query}` | Phân tích thị trường |
| 2 | `Summarize findings in {output1}` | Tóm tắt |
| 3 | `Identify trends in {output2}` | Tìm xu hướng |
| 4 | `Share opportunities given {output1} and {output2}` | Nêu cơ hội |

Output của LLM cuối cùng là response cho người dùng.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "When to use prompt chaining"
---
flowchart TB
    W["The task can be easily decomposed into fixed subtasks.<br/>Trade off latency for accuracy<br/>Enhanced reliability"]
    subgraph EX["Examples:"]
        direction TB
        E1["1#46; Content generation workflows:<br/>#45; Writing an outline of a document<br/>#45; checking that the outline meets certain criteria<br/>#45; writing the document based on the outline."]
        E2["2#46; Data extraction workflows:<br/>#45; The conversion of unstructured text into a structured<br/>format is typically a sequential process."]
        E3["3#46; Information Processing Workflows:<br/>#45; Transformation 1<br/>#45; Transformation 2<br/>#45; etc."]
        E1 ~~~ E2 ~~~ E3
    end
    W ~~~ EX
    style W fill:none,stroke:none
```

**Khi nào dùng:**

- Nhiệm vụ dễ chia thành các nhiệm vụ con cố định.
- Chấp nhận **đổi latency lấy accuracy**: nhiều lần gọi LLM hơn nghĩa là tốn chi phí và chậm hơn, đổi lại mỗi LLM có tải nhận thức thấp hơn nên chính xác hơn.
- Muốn tăng **độ tin cậy**: dễ theo dõi output từng bước và biết lỗi xảy ra ở đâu.

**Ví dụ:**

1. **Sinh nội dung:** viết dàn ý → kiểm tra dàn ý đạt tiêu chí → viết tài liệu theo dàn ý.
2. **Trích xuất dữ liệu:** chuyển văn bản phi cấu trúc sang định dạng có cấu trúc thường là quy trình tuần tự.
3. **Xử lý thông tin:** dữ liệu đi qua một loạt phép biến đổi (transformation 1, transformation 2…).

### Routing

Routing vượt ra ngoài xử lý tuần tự và xác định của prompt chaining bằng cách thêm **logic điều kiện**. Workflow có hai bước:

1. **Phân tích** truy vấn đến để xác định ý định (intent).
2. **Chuyển** luồng điều khiển sang nhánh chuyên biệt phù hợp. Output cuối đến từ nhánh được chọn.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Routing: LLM routes the query to a specialized model or program"
---
flowchart LR
    p["prompt"] --> R["Router"]
    subgraph BOX[" "]
        R --> A["LLM"]
        R -.-> B["LLM"]
        R -.-> C["LLM"]
    end
    A --> Resp["Response"]
    B -.-> Resp
    C -.-> Resp
    A --> N1["#45; LLM<br/>#45; Traditional models<br/>#45; Human in the loop<br/>etc."]
    R --> N2["#45; Rule-based: Pre-defined rules or logics (if/else statements)<br/>#45; ML-based: Employ a traditional ML model to determine the intent (classifier)<br/>#45; Embedding similarity: query #45;#gt; embedding #45;#gt; nearest specialized embedding.<br/>Useful for semantic routing<br/>#45; LLM Routers: Prompt an LLM to classify the intent"]
    style BOX fill:none,stroke:#333,stroke-dasharray: 6 4
    style R fill:#ffec99,stroke:#333
    classDef llm fill:#b2f2bb,stroke:#333
    classDef plain fill:none,stroke:none
    class A,B,C llm
    class p,Resp,N1,N2 plain
```

**Bốn cách xây router:**

| Cách | Mô tả |
|---|---|
| Rule-based | Luật hoặc logic định sẵn (các câu lệnh if/else) |
| ML-based | Dùng model ML truyền thống (classifier) để xác định intent |
| Embedding similarity | Embed truy vấn, so với embedding của các nhánh/chủ đề đã tính trước, chọn nhánh gần nhất. Hợp với **semantic routing** |
| LLM router | Prompt một LLM để phân loại intent từ danh sách cho trước. Thường hoạt động khá tốt |

Các nhánh chuyên biệt không nhất thiết là LLM: có thể là model truyền thống, hoặc **con người** (ví dụ router thấy yêu cầu cần escalation thì chuyển cho bộ phận xử lý thủ công).

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "When to use routing"
---
flowchart LR
    W["The task consists of distinct categories that are better handled separately<br/>Classification can be handled accurately"]
    EX["Examples:<br/>Customer support agents (general questions, refund requests, technical support)<br/>Efficiency: Routing easy/common questions to smaller models and hard/unusual questions to<br/>more capable models to optimize cost and speed."]
    Q["Where is my order?"] --> R["Router"]
    subgraph BOX[" "]
        R -->|"category:<br/>shipping"| S["Shipping LLM"]
        R -.-> RE["Return<br/>LLM"]
        R ~~~ D["..."]
        R -.-> F["Finance LLM"]
    end
    style BOX fill:none,stroke:#333,stroke-dasharray: 3 3
    style R fill:#ffec99,stroke:#333
    classDef llm fill:#b2f2bb,stroke:#333
    classDef plain fill:none,stroke:none
    class S,RE,F llm
    class W,EX,Q,D plain
```

**Khi nào dùng:** nhiệm vụ gồm các nhóm khác biệt, nên xử lý riêng, và việc phân loại có thể làm chính xác.

**Ví dụ:**

- **Customer support agent:** câu hỏi chung, yêu cầu hoàn tiền, hỗ trợ kỹ thuật… "Where is my order?" → category: shipping → Shipping LLM (các nhánh khác: Return LLM, Finance LLM).
- **Hiệu quả chi phí:** câu hỏi dễ hoặc phổ biến chuyển sang model nhỏ (nhanh, rẻ), câu hỏi khó hoặc lạ chuyển sang model mạnh nhất. Ví dụ hỏi thủ đô của một nước thì không cần dùng model reasoning tốt nhất.

### Reflection (Evaluator-Optimizer)

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "2.3: Reflection (Evaluator-Optimizer)"
---
flowchart TB
    N["LLM's initial output might not be optimal, accurate, or complete.<br/><br/><b>Reflection workflow</b><br/>Put generation and evaluation in a loop.<br/>feedback loops:<br/>#45; LLM generates a response<br/>#45; LLM evaluates the response and provide feedback<br/><br/>A form of self-correction or self-improvement<br/>iteratively refine output based on feedback"]
    p["prompt"] --> G
    subgraph BOX[" "]
        G["LLM<br/>(Generate)"] -->|"Solution"| C["LLM<br/>(Critique)"]
        C -->|"Evaluate/Feedback"| G
    end
    C --> R["Response"]
    style BOX fill:none,stroke:#333,stroke-dasharray: 6 4
    classDef llm fill:#b2f2bb,stroke:#333
    classDef plain fill:none,stroke:none
    class G,C llm
    class N,p,R plain
```

Output đầu tiên của LLM có thể chưa tối ưu, chưa chính xác hoặc chưa đầy đủ, và các workflow trước không có cách sửa. **Reflection** đặt **sinh (generate)** và **đánh giá (evaluate/critique)** vào một vòng lặp phản hồi: LLM sinh câu trả lời, LLM đánh giá và đưa feedback, LLM dựa vào feedback để đề xuất câu trả lời mới. Vòng lặp tiếp tục cho đến khi câu trả lời đủ tốt. Đây là một dạng **tự sửa lỗi / tự cải thiện**, làm workflow linh động hơn: số vòng được quyết định lúc runtime.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
---
flowchart LR
    G["LLM<br/>(Generate)"] --- GN["Primary responsibility: Process<br/>the conversation and generate<br/>a correct solution.<br/><br/>==#gt; Keep a memory of the conversation"]
    C["LLM<br/>(Critique)"] --- CN["Primary responsibility: Examine the<br/>output generated by the generator<br/>and identify issues.<br/><br/>Check for:<br/>#45; factual accuracy<br/>#45; coherence, style<br/>#45; completeness<br/>#45; adherence to instructions"]
    classDef llm fill:#b2f2bb,stroke:#333
    classDef plain fill:none,stroke:none
    class G,C llm
    class GN,CN plain
```

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Two specialized LLMs > Single LLM"
---
flowchart TB
    p["prompt"] --> G
    subgraph BOX[" "]
        G["LLM 1<br/>(Generate)"] -->|"Solution"| C["LLM 2<br/>(Critique)"]
        C -->|"Evaluate/Feedback"| G
    end
    C --> R["Response"]
    style BOX fill:none,stroke:#333,stroke-dasharray: 6 4
    style G fill:#b2f2bb,stroke:#333
    style C fill:#a5d8ff,stroke:#333
    style p fill:none,stroke:none
    style R fill:none,stroke:none
```

- **Generator:** xử lý hội thoại và sinh lời giải đúng. Nên **giữ memory** của hội thoại: từ lời giải và feedback đầu tiên đến lời giải và feedback gần nhất, đưa hết vào context.
- **Critic:** xem xét lời giải, tìm vấn đề và đưa feedback. Kiểm tra: tính chính xác về sự kiện, mạch lạc và văn phong, tính đầy đủ, mức tuân thủ chỉ dẫn.
- **Hai LLM chuyên biệt tốt hơn một LLM.** Một LLM có thể đóng cả hai vai bằng prompt khác nhau, nhưng LLM tự đánh giá lời giải của chính mình dễ bị thiên lệch. Tách thành hai LLM thì đánh giá ít thiên lệch và vững hơn.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "When to use Reflection"
---
flowchart TB
    W["We have clear evaluation criteria<br/>Iterative refinement helps"]
    subgraph EX["Example:"]
        direction TB
        E1["Code generation:<br/>#45; Evaluator run tests and identifies errors<br/>#45; Generator write code and fixed errors"]
        E2["Complex search tasks: require multiple rounds of searching and analysis.<br/>#45; Evaluator decides whether further searches are needed<br/>#45; Generator performs more searches and collects more information"]
        E3["Creating Detailed Plans: requires planning and strategy.<br/>#45; Evaluator decides if a proposed plan has flaws or can be improved<br/>#45; Generator improves the plan based on the feedback"]
        E1 ~~~ E2 ~~~ E3
    end
    W ~~~ EX
    style W fill:none,stroke:none
```

**Khi nào dùng:** có tiêu chí đánh giá rõ ràng và việc tinh chỉnh lặp lại có ích (giống con người viết bài: viết, đọc lại, sửa).

**Ví dụ:**

- **Sinh code:** evaluator chạy test và tìm lỗi, generator viết code và sửa lỗi, lặp đến khi code tốt.
- **Tìm kiếm phức tạp** cần nhiều vòng tìm và phân tích: evaluator quyết định có cần tìm thêm không, generator tìm thêm và thu thập thông tin.
- **Lập kế hoạch chi tiết:** evaluator xem kế hoạch có lỗ hổng hay cải thiện được không, generator cải thiện theo feedback.

### Parallelization

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "2.4: Parallelization"
---
flowchart LR
    N["For some tasks, we can simultaneously process multiple sub-<br/>tasks and programmatically aggregate their results."]
    p["prompt"] --> L1 & L2 & L3
    subgraph BOX[" "]
        L1["LLM"] --> AG["Aggregator"]
        L2["LLM"] --> AG
        L3["LLM"] --> AG
    end
    AG --> R["Response"]
    N2["More efficient<br/>More robust because of validation"]
    style BOX fill:none,stroke:#333,stroke-dasharray: 6 4
    style AG fill:#ffec99,stroke:#333
    classDef llm fill:#b2f2bb,stroke:#333
    classDef plain fill:none,stroke:none
    class L1,L2,L3 llm
    class N,N2,p,R plain
```

Một số nhiệm vụ có thể xử lý **đồng thời** các nhiệm vụ con, rồi **aggregator** gộp kết quả bằng code. Mỗi nhánh tự làm việc của mình (dùng tool, tìm web, thu thập thông tin) rồi sinh output.

- **Hiệu quả hơn:** không phải chờ nhiệm vụ này xong mới bắt đầu nhiệm vụ kia.
- **Vững hơn nhờ kiểm chứng:** nếu một nhánh sai hoặc bỏ sót, aggregator nhận ra nhờ các nhánh khác.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
---
flowchart LR
    Q1["Help me learn about GenAI and<br/>RecSys."] -->|"GenAI"| A1["LLM"]
    Q1 -->|"RecSys"| A2["LLM"]
    classDef llm fill:#b2f2bb,stroke:#333
    class A1,A2 llm
    style Q1 fill:none,stroke:none
```

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Voting"
---
flowchart LR
    Q2["Research and give me summary of current<br/>state of the art image generators"] --> B1["LLM"]
    Q2 --> B2["LLM"]
    classDef llm fill:#b2f2bb,stroke:#333
    class B1,B2 llm
    style Q2 fill:none,stroke:none
```

Hai biến thể:

| Biến thể | Cách làm | Ví dụ |
|---|---|---|
| **Sectioning** | Chia nhiệm vụ thành các nhiệm vụ con độc lập, chạy song song | "Help me learn about GenAI and RecSys": một nhánh lo GenAI, một nhánh lo RecSys |
| **Voting** | Chạy cùng một nhiệm vụ nhiều lần để có output đa dạng | "Research and give me a summary of current state of the art image generators": cùng prompt vào hai nhánh, nhánh này bỏ sót thì nhánh kia có thể bù |

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "When to use Parallelization"
---
flowchart TB
    W["The divided subtasks can be parallelized for speed<br/>Multiple perspectives or attempts are needed for higher confidence results."]
    subgraph EX["Example:"]
        direction LR
        E1["Research"] ~~~ E2["Information gathering"] ~~~ E3["Multi-API interactions"] ~~~ E4["Reviewing code for vulnerabilities"]
    end
    W ~~~ EX
    style W fill:none,stroke:none
```

**Khi nào dùng:** nhiệm vụ con có thể chạy song song để tăng tốc, hoặc cần nhiều góc nhìn/nhiều lần thử để có kết quả tin cậy hơn.

**Ví dụ:** research (nhiều LLM hoặc agent cùng thu thập thông tin, nhánh này hallucinate thì nhánh khác bù), thu thập thông tin, tương tác với nhiều API (các request đến dịch vụ ngoài có latency, gửi song song cho nhanh), review code tìm lỗ hổng bảo mật (mỗi nhánh tự tìm, aggregator gộp thành danh sách cuối).

### Orchestrator-workers và tài liệu tham khảo

![Bài viết "Building effective agents" của Anthropic: orchestrator-workers](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/27-57m52s.jpg)

Mẫu **orchestrator-workers**: một LLM trung tâm chia nhiệm vụ một cách linh động, giao cho các LLM worker, rồi tổng hợp kết quả. Mẫu này ít phổ biến hơn bốn mẫu ở trên nên bài không đi sâu. Nếu muốn đọc thêm, mình khuyên các bạn đọc bài **"Building effective agents"** của Anthropic: bài có thảo luận hay về **workflows so với agents** và gần như đầy đủ các mẫu trong phần này, kể cả evaluator-optimizer.

![Building Effective Agents Cookbook của Anthropic](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/28-58m40s.jpg)

Code mẫu có trong **Anthropic Cookbook** (`patterns/agents`): basic workflows (prompt chaining, routing, multi-LLM parallelization), orchestrator-subagents, evaluator-optimizer. Project 3 cũng sẽ xây một số workflow.

---

## Mức 3: Tool calling

Workflow vẫn không trả lời được câu hỏi về thời tiết, phép tính lớn hay thông tin trực tiếp (ai ghi bàn trận Barcelona hôm nay), vì gọi LLM bao nhiêu lần cũng vậy: trong reflection, cả generator lẫn evaluator đều không biết thời tiết. **Tool caller** sửa điều này bằng cách trang bị **tool** cho LLM.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Example:"
---
flowchart TB
    L["LLM"] <--> SW["Software"]
    Q["What is 1482493 + 183753"] --> SW
    SW --> A["1482493 + 183753 = 1666246"]
    SW <--> T
    subgraph T["Tools"]
        WS["Web<br/>Search"]
        C["Calculator"]
        DB["Database<br/>Query"]
        CI["Code<br/>Interpreter"]
        WA["Weather<br/>API"]
    end
    style L fill:#b2f2bb,stroke:#333
    style SW fill:#ffc9c9,stroke:#333
    style C fill:#a5d8ff,stroke:#333
    style T fill:none,stroke:#333
    classDef faded fill:#f5f5f5,stroke:#ccc,color:#aaa
    classDef plain fill:none,stroke:none
    class WS,DB,CI,WA faded
    class Q,A plain
```

Phần mềm (cũng có thể gọi là agent) có quyền truy cập LLM và **tools** (calculator, web search, weather API, database nội bộ, code interpreter…). Với "1482493 + 183753", phần mềm trao đổi với LLM, LLM bảo "dùng calculator với hai số này", calculator trả kết quả chính xác, phần mềm đưa lại cho LLM và trả lời "1482493 + 183753 = 1666246".

Ai thực thi tool? Ai quyết định dùng tool nào? Tool được định nghĩa thế nào? Quy trình tool calling có **3 bước** trả lời các câu hỏi đó:

1. **Define a tool:** có sẵn một tool để dùng, nếu chưa có thì viết.
2. **Let the LLM know about the tool:** LLM không biết tool tồn tại thì không dùng được.
3. **When the LLM wants to use it, call the tool and return its response.**

### Bước 1: Định nghĩa tool

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "1- Define a tool"
---
flowchart TB
    subgraph F["Add.py"]
        C["def add(x: int, y: int) #45;#gt; int:<br/>#nbsp;#nbsp;#nbsp;#nbsp;return x + y"]
    end
    style F fill:none,stroke:none
    style C fill:#e9ecef,stroke:#333
```

Định nghĩa tool chỉ là **viết một hàm Python**. Ví dụ thêm khả năng cộng:

```python
# Add.py
def add(x: int, y: int) -> int:
    return x + y
```

Kết quả luôn đúng vì được tính bằng code chứ không phải đoán bằng trọng số. Vì tool về bản chất là hàm, nên "tool calling" và "function calling" thường được dùng thay cho nhau.

### Bước 2: Cho LLM biết về tool

![Mô tả tool add trong prompt; Llama 3.1 8B biết cách gọi tool](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/31-67m28s.jpg)

Nếu các bạn hỏi trực tiếp một model nhỏ như **Llama 3.1 8B** tổng của hai số rất lớn, model sẽ trả kết quả **sai**. Bây giờ hãy thêm vào đầu prompt phần mô tả tool:

```text
You can use a tool called add to add two numbers. It takes two inputs: number 1 and
number 2. It returns their sum. Use it like this:

<tool>
add(n1, n2)
</tool>

Just replace n1 and n2 with the numbers you want to add.
```

rồi mới đặt câu hỏi. Model sẽ trả lời kiểu: "Let me use the "add" tool to calculate the sum: `<tool> add(4384938439834, 4384938439839) </tool>`", tức nó nhận ra nên dùng tool và tự trích hai số từ câu hỏi. Sau đó model vẫn in tiếp một "kết quả" tự bịa, vì chưa có ai dừng vòng sinh để chạy tool (xem bước 3).

Với câu không liên quan ("How is the weather?"), model không dùng tool.

![Đưa mô tả tool vào system prompt](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/32-70m16s.jpg)

Như tuần trước, prompt có hai phần: **system prompt** (định nghĩa một lần, áp dụng cho mọi request) và **user prompt** (câu hỏi của người dùng). Đưa mô tả tool vào user prompt mỗi lần là không thực tế, nên chuyển nó vào **system prompt**. Kết quả: dù user prompt chỉ có câu hỏi, model vẫn xuất `<tool> add(...) </tool>` rồi dừng, đúng như mong muốn.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "2- Let the LLM know about the tool"
---
flowchart LR
    subgraph UP["User prompt"]
        U["What is 1482493 + 183753"]
    end
    subgraph SP["System prompt"]
        S["You can use a tool called add to add two<br/>numbers. It takes two inputs: number 1 and<br/>number 2. It returns their sum. Use it like this:<br/><br/>#lt;tool#gt;<br/>add(n1, n2)<br/>#lt;/tool#gt;<br/><br/>Just replace n1 and n2 with the numbers you<br/>want to add."]
    end
    S --> L["LLM"]
    U --> L
    style SP fill:none,stroke:none
    style UP fill:none,stroke:none
    style S fill:none,stroke:#333,stroke-dasharray: 3 3
    style U fill:none,stroke:#333,stroke-dasharray: 3 3
    style L fill:#b2f2bb,stroke:#333
```

### Bước 3: Gọi tool và trả kết quả

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "3. When LLM wants to use it, call the tool and return its response"
---
sequenceDiagram
    participant P as System prompt + User prompt
    participant SW as Software
    participant L as LLM
    participant A as Add.py
    Note over P: System prompt:<br/>You can use a tool called add to add two<br/>numbers. It takes two inputs: number 1 and<br/>number 2. It returns their sum. Use it like this:<br/>#lt;tool#gt;<br/>add(n1, n2)<br/>#lt;/tool#gt;<br/>Just replace n1 and n2 with the numbers you<br/>want to add.<br/><br/>User prompt:<br/>What is 1482493 + 183753
    Note over A: def add(x, y):<br/>return x + y
    P->>SW: 
    SW->>L: system prompt + user prompt
    L->>SW: The answer is #lt;tool#gt; add(1482493, 183753) #lt;/tool#gt;
    SW->>A: add(1482493, 183753)
    A->>SW: 1666246
    SW->>P: The answer is 1666246
```

1. Phần mềm gửi system prompt + user prompt ("What is 1482493 + 183753") và bắt đầu lấy mẫu từ LLM từng token như bình thường.
2. Đến lúc nào đó LLM sinh token đặc biệt: `The answer is <tool> add(1482493, 183753) </tool>`.
3. Phần mềm nhận ra LLM cần gọi tool, **dừng vòng sinh**, parse đoạn gọi tool để biết tên tool (`add`) và đối số.
4. Phần mềm gọi hàm `add(1482493, 183753)` trong `Add.py`, nhận **1666246**.
5. Phần mềm gửi kết quả lại cho LLM (LLM biết giá trị này đến từ tool), LLM tiếp tục sinh token cho đến hết: "The answer is 1666246".

### Thêm tool: weather API và web search

![Thêm tool get_forecast vào system prompt](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/35-78m48s.jpg)

Bây giờ các bạn thêm vào system prompt một tool thứ hai, mô tả bằng tiếng Anh thường: *"Additionally, you have another tool called get_forecast. It takes latitude, longitude and returns the weather forecast. Args: lat float, lon float. Returns a dictionary of weather predictions for the next few days."* kèm cách gọi `<tool> get_forecast(lat, lon) </tool>`. Model sẽ phản ứng với từng loại câu hỏi như sau:

- "Hi, how are you?" → trả lời bình thường, không dùng tool (model nhỏ đôi khi còn nói thêm "có vẻ bạn có vài tool"; với model mạnh hơn như loại 405B thì ít xảy ra hơn).
- Hỏi tổng hai số → model đề xuất dùng `add`.
- "How is the weather in San Francisco today?" → câu khó hơn vì tool nhận vĩ độ/kinh độ chứ không nhận tên thành phố. Model tự điền toạ độ San Francisco: `<tool> get_forecast(37.7749, -122.4194) </tool>`. Model mạnh hơn có thể dùng thêm tool khác như web search để tra toạ độ.

![More tools: Add.py và weather API](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/36-79m36s.jpg)

Hàm weather API dùng `api.weather.gov` (`HEADERS` được định nghĩa ở chỗ khác, ví dụ chứa User-Agent mà API yêu cầu):

```python
def get_forecast(lat, lon):
    # Translate lat/lon to the right grid endpoint
    points_url = f"https://api.weather.gov/points/{lat},{lon}"
    resp = requests.get(points_url, headers=HEADERS, timeout=5)
    resp.raise_for_status()
    forecast_url = resp.json()["properties"]["forecast"]

    # Fetch the forecast itself
    resp = requests.get(forecast_url, headers=HEADERS, timeout=5)
    resp.raise_for_status()
    return resp.json()
```

Hàm gọi hai request: request đầu đổi toạ độ thành URL dự báo của ô lưới tương ứng, request thứ hai lấy dự báo thật.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Web search tool"
---
flowchart TB
    N["When you need live data or more<br/>context,<br/>use the search tool to search the<br/>web with a query."]
    L["LLM"] <--> SW["Software"]
    SW <--> A["Add.py"]
    SW <--> WA["Weather<br/>API"]
    SW <--> WS["Web search"]
    style N fill:none,stroke:none
    style L fill:#b2f2bb,stroke:#333
    style SW fill:#ffc9c9,stroke:#333
    style A fill:#ffec99,stroke:#333
    style WA fill:#a5d8ff,stroke:#333
    style WS fill:#d0bfff,stroke:#333
```

Thêm **web search tool** vẫn đơn giản, và rất mạnh: LLM bỗng có quyền truy cập toàn bộ dữ liệu trực tiếp trên thế giới. Khi cần dữ liệu mới hoặc thêm ngữ cảnh, LLM quyết định dùng search tool với một query.

---

## Chuẩn hoá tool: auto-formatting và MCP

### Vấn đề: viết system prompt thủ công không mở rộng được

![Standardize: tự viết system prompt cho từng tool không scalable](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/38-81m20s.jpg)

Mỗi tool mới lại phải sửa system prompt, và mỗi người mô tả theo giọng văn riêng, rất chủ quan. Khi có hàng trăm tool hoặc khi đổi model phải viết lại, cách này **không scalable, không chuẩn, không phải best practice**.

### Auto-formatting

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Auto-formatting"
---
flowchart LR
    subgraph S1["1#46; Add clear description and arg types"]
        subgraph FA["Add.py"]
            A["def add(x: int, y: int) #45;#gt; int:<br/>#nbsp;#nbsp;#nbsp;#nbsp;#quot;#quot;#quot;Add two integers.#quot;#quot;#quot;<br/>#nbsp;#nbsp;#nbsp;#nbsp;return x + y"]
        end
        subgraph FW["weather API"]
            WC["def get_forecast(lat: float, lon: float) #45;#gt; dict:<br/>#nbsp;#nbsp;#nbsp;#nbsp;#quot;#quot;#quot;<br/>#nbsp;#nbsp;#nbsp;#nbsp;Return the full forecast JSON for the given latitude / longitude<br/>#nbsp;#nbsp;#nbsp;#nbsp;using api.weather.gov.<br/>#nbsp;#nbsp;#nbsp;#nbsp;#quot;#quot;#quot;<br/>#nbsp;#nbsp;#nbsp;#nbsp;# Translate lat/lon to the right grid endpoint<br/>#nbsp;#nbsp;#nbsp;#nbsp;points_url = f#quot;https://api.weather.gov/points/{lat},{lon}#quot;<br/>#nbsp;#nbsp;#nbsp;#nbsp;resp = requests.get(points_url, headers=HEADERS, timeout=5)<br/>#nbsp;#nbsp;#nbsp;#nbsp;resp.raise_for_status()<br/>#nbsp;#nbsp;#nbsp;#nbsp;forecast_url = resp.json()[#quot;properties#quot;][#quot;forecast#quot;]<br/><br/>#nbsp;#nbsp;#nbsp;#nbsp;# Fetch the forecast itself<br/>#nbsp;#nbsp;#nbsp;#nbsp;resp = requests.get(forecast_url, headers=HEADERS, timeout=5)<br/>#nbsp;#nbsp;#nbsp;#nbsp;resp.raise_for_status()<br/>#nbsp;#nbsp;#nbsp;#nbsp;return resp.json()"]
        end
    end
    subgraph S2["2#46; Write a formatter class to automatically<br/>create textual descriptions from a function"]
        AF["Auto-formatter"]
    end
    A --> AF
    WC --> AF
    AF --> O1["Tool Name: add, Description: Add two integers.,<br/>Arguments: a: int, b: int, Outputs: int"]
    AF --> O2["Tool Name: get_forcast, Description: Return the<br/>full forecast JSON for the given latitude / longitude<br/>using api.weather.gov., Arguments: lat: float, lon:<br/>float, Outputs: dict"]
    style S1 fill:none,stroke:none
    style S2 fill:none,stroke:none
    style FA fill:none,stroke:none
    style FW fill:none,stroke:none
    style A fill:#e9ecef,stroke:#333,text-align:left
    style WC fill:#e9ecef,stroke:#333,text-align:left
    style AF fill:#d0bfff,stroke:#333
    style O1 fill:none,stroke:none
    style O2 fill:none,stroke:none
```

Ý tưởng: mọi người thống nhất **cách viết hàm**, khi đó có thể tự động hoá.

1. **Thêm mô tả rõ ràng và kiểu đối số** (docstring, type hints, kiểu trả về):

```python
def add(x: int, y: int) -> int:
    """Add two integers."""
    return x + y


def get_forecast(lat: float, lon: float) -> dict:
    """
    Return the full forecast JSON for the given latitude / longitude
    using api.weather.gov.
    """
    # Translate lat/lon to the right grid endpoint
    points_url = f"https://api.weather.gov/points/{lat},{lon}"
    resp = requests.get(points_url, headers=HEADERS, timeout=5)
    resp.raise_for_status()
    forecast_url = resp.json()["properties"]["forecast"]

    # Fetch the forecast itself
    resp = requests.get(forecast_url, headers=HEADERS, timeout=5)
    resp.raise_for_status()
    return resp.json()
```

2. **Viết một lớp Auto-formatter** đọc định nghĩa hàm và tự sinh mô tả dạng text theo một khuôn chuẩn:

```text
Tool Name: add, Description: Add two integers., Arguments: a: int, b: int, Outputs: int

Tool Name: get_forcast, Description: Return the full forecast JSON for the given
latitude / longitude using api.weather.gov., Arguments: lat: float, lon: float, Outputs: dict
```

*Lưu ý:* đoạn mô tả mẫu trên có hai chỗ không khớp với code: đối số của `add` đúng ra là `x`, `y`, và tên hàm đúng là `get_forecast`. Một auto-formatter thật đọc trực tiếp từ định nghĩa hàm nên sẽ không mắc các lỗi này, và đó chính là lợi ích của việc tự động hoá.

Với auto-formatter, các bạn có thể mở rộng lên hàng trăm, hàng nghìn tool: cho mọi hàm đi qua formatter, rồi dựng system prompt tự động bằng code: phần mở đầu (role, few-shot… như đã học ở bài prompt engineering), sau đó "You have access to the following tools:" và dán các mô tả vào.

### Vấn đề tiếp theo: tích hợp thủ công

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Manual integration of functions are not efficient"
---
flowchart TB
    N["Example: Use Slack API as your tools"]
    subgraph C1["Company 1:"]
        A1["Slack_tools.py"] --> T1["Tools"]
    end
    subgraph C2["Company 2:"]
        A2["Slack_integration.py"] --> T2["Tools"]
    end
    D["..."]
    subgraph CX["Startup X:"]
        A3["Slack_calling.py"] --> T3["Tools"]
    end
    N ~~~ C1 & C2 & D & CX
    classDef file fill:#e9ecef,stroke:#333
    classDef plain fill:none,stroke:none
    class A1,A2,A3 file
    class N,D plain
    style C1 fill:none,stroke:none
    style C2 fill:none,stroke:none
    style CX fill:none,stroke:none
    style T1 fill:#ffc9c9,stroke:#333
    style T2 fill:#a5d8ff,stroke:#333
    style T3 fill:#ffec99,stroke:#333
```

Dù đã chuẩn hoá ở mức system prompt, phần **tích hợp** vẫn thủ công. Ví dụ ai cũng muốn dùng Slack API làm tool: công ty 1 viết wrapper `Slack_tools.py`, công ty 2 viết `Slack_integration.py`, startup X viết `Slack_calling.py`… rồi mỗi bên tự tích hợp vào bộ tool của mình. N công ty là N bản tích hợp cho cùng một việc, rất lãng phí.

### MCP: Model Context Protocol

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "MCP: A universal, open standard for connecting AI systems with data sources"
---
flowchart RL
    U["https://www.anthropic.com/news/model-context-protocol"]
    subgraph B["Before MCP:"]
        SL["Slack"] --> C1["Company 1<br/>Tools"]
        SL --> C2["Company 2<br/>Tools"]
        SL --> CN["Company N<br/>Tools"]
        GD["Google Drive"] --> C1
        GD --> C2
        GD --> CN
        DB[("Database")] --> C1
        DB --> C2
        DB --> CN
        MI["Manual<br/>integrations"]
    end
    R["== NxM total integrations"]
    style B fill:none,stroke:none
    style C1 fill:#ffc9c9,stroke:#333
    style C2 fill:#b2f2bb,stroke:#333
    style CN fill:#ffec99,stroke:#333
    classDef plain fill:none,stroke:none
    class U,R,MI plain
```

**Trước MCP:** N công ty, M dịch vụ/API (Slack, Google Drive, database nội bộ…) → tổng cộng **N × M** tích hợp, mỗi mũi tên là một wrapper phải tự viết.

**MCP** do Anthropic giới thiệu ngày 25/11/2024 (từ tháng 12/2025 được chuyển giao cho Agentic AI Foundation thuộc Linux Foundation quản lý), theo định nghĩa của họ là *"a universal, open standard for connecting AI systems with data sources"*: một chuẩn mở, một giao thức để nối hệ thống AI (bên trái) với nguồn dữ liệu và tool (bên phải). Khác với auto-formatting, MCP chuẩn hoá ở **mức tích hợp**.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Create MCP Servers and MCP Clients"
---
flowchart LR
    C["Company 1<br/>Tools"] --> MC["MCP<br/>Client"]
    MC <-.->|"MCP Protocol"| MS["MCP<br/>Servers"]
    subgraph SL["Slack"]
        F1["slack_list_channels.py"]
        F2["slack_get_channel_history<br/>.py"]
        F3["..."]
    end
    SL --> MS
    style SL fill:none,stroke:#333,stroke-dasharray: 3 3
    style C fill:#e9ecef,stroke:#333
    style MC fill:#ffec99,stroke:#333
    style MS fill:#a5d8ff,stroke:#333
    style F1 fill:#a5d8ff,stroke:#333
    style F2 fill:#b2f2bb,stroke:#333
    style F3 fill:none,stroke:none
```

Cách làm: thay vì mỗi công ty tự viết wrapper, **chính nhà cung cấp dịch vụ** viết các hàm (ví dụ Slack viết `slack_list_channels.py`, `slack_get_channel_history.py`…) rồi theo giao thức MCP **expose chúng thành MCP server** cho mọi người dùng. Phía công ty tạo một **MCP client** (có thể là host, IDE, ứng dụng LLM, tức một phần mềm theo cùng giao thức). Client gửi request đến server, server gọi hàm, trả kết quả. Công ty 1 không bao giờ phải tự viết hàm gọi Slack API.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "After MCP"
---
flowchart RL
    subgraph SRV[" "]
        SS["Slack<br/>MCP Server"]
        D1["Drive<br/>MCP Server 1"]
        D2["Drive<br/>MCP Server 2"]
        DBS["DB<br/>MCP Server"]
    end
    SS -->|"MCP Protocol"| C1["Company 1<br/>tools"]
    D2 -->|"MCP Protocol"| C1
    D1 ---> C2["Company 2<br/>tools"]
    D1 ---> CN["Company N<br/>tools"]
    DBS ---> CN
    SL["Slack"] <--> SS
    GD["Google Drive"] <--> D1
    GD <--> D2
    DB[("Database")] <--> DBS
    R["== M + N integrations"]
    style SRV fill:none,stroke:#333,stroke-dasharray: 6 4
    style C1 fill:#ffc9c9,stroke:#333
    style C2 fill:#b2f2bb,stroke:#333
    style CN fill:#ffec99,stroke:#333
    style SS fill:#b2f2bb,stroke:#333
    style D1 fill:#ffec99,stroke:#333
    style D2 fill:#ffec99,stroke:#333
    style DBS fill:#a5d8ff,stroke:#333
    style R fill:none,stroke:none
```

**Sau MCP:** Slack có Slack MCP server, Google Drive có một hoặc nhiều Drive MCP server, công ty cũng tự tạo DB MCP server theo cùng giao thức để nối database nội bộ. Mỗi công ty chỉ gửi request đến server cần dùng → còn **N + M** tích hợp.

![Minh hoạ kiến trúc MCP như một cổng kết nối chuẩn](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/44-96m00s.jpg)

*MCP giống một cổng chuẩn: dịch vụ nào cũng tự nối vào và expose thành server, client nào cũng nối vào và dùng được.*

Hình trên là một cách hình dung mình thấy rất dễ nhớ: một bên là laptop (host, ứng dụng LLM, IDE, tức MCP client), bên kia là các dịch vụ ngoài (Slack, Gmail, Google Calendar…), MCP nằm ở giữa như một cổng kết nối chuẩn.

**Quy trình dùng MCP:**

1. **Server có sẵn:** các server do nhà cung cấp hoặc cộng đồng phát triển sẵn (Slack, Git, Google Drive…). Chúng có thể chạy **local** (tiến trình trên máy mình, nói chuyện qua stdio, như ví dụ `npx` bên dưới) hoặc **remote** (nhà cung cấp tự host, kết nối qua HTTP).
2. **Server tự viết:** tự viết server theo cùng giao thức để nối database nội bộ (ví dụ trả lời "đơn hàng của tôi đâu?" cho cửa hàng bán lẻ).
3. **Giới thiệu tool (MCP servers) cho LLM** bằng một file cấu hình:

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "3. Introduce tools (MCP servers) to your LLM"
---
flowchart TB
    L["LLM"] <--> SW["Software"]
    SW <--> J["#quot;mcpServers#quot;: {<br/>#nbsp;#nbsp;#quot;github#quot;: {<br/>#nbsp;#nbsp;#nbsp;#nbsp;#quot;command#quot;: #quot;npx#quot;,<br/>#nbsp;#nbsp;#nbsp;#nbsp;#quot;args#quot;: [#quot;-y#quot;, #quot;@modelcontextprotocol/server-github#quot;],<br/>#nbsp;#nbsp;#nbsp;#nbsp;#quot;env#quot;: {<br/>#nbsp;#nbsp;#nbsp;#nbsp;#nbsp;#nbsp;#quot;GITHUB_PERSONAL_ACCESS_TOKEN#quot;: #quot;#lt;YOUR_TOKEN#gt;#quot;<br/>#nbsp;#nbsp;#nbsp;#nbsp;}<br/>#nbsp;#nbsp;}<br/>}"]
    J ~~~ JN["servers.json"]
    style JN fill:none,stroke:none
    style J fill:none,stroke:#333,text-align:left
    style L fill:#b2f2bb,stroke:#333
    style SW fill:#ffc9c9,stroke:#333
```

```json
"mcpServers": {
  "github": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-github"],
    "env": {
      "GITHUB_PERSONAL_ACCESS_TOKEN": "<YOUR_TOKEN>"
    }
  }
}
```

> **Lưu ý:** gói `@modelcontextprotocol/server-github` trong ví dụ đã ngừng phát triển từ năm 2025; server GitHub chính thức hiện nằm ở `github/github-mcp-server`. Cấu trúc file cấu hình vẫn như trên.

Phần mềm chỉ cần viết một lần để biết đọc `servers.json`. Khi LLM sinh token gọi tool, phần mềm tìm MCP server tương ứng, gửi request, nhận response, đưa lại cho LLM và tiếp tục sinh.

4. **Dễ bảo trì:** thêm, bớt, cập nhật tool chỉ cần sửa `servers.json` (ví dụ thêm mục `"slack"`, `"get_weather"`), không phải sửa code.

### Fine-tune cho function calling

![OpenAI Cookbook: Fine tuning for function calling](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/46-102m48s.jpg)

LLM gốc được huấn luyện trên dữ liệu internet, nơi hiếm có ví dụ gọi hàm. Nó làm theo được là nhờ khả năng học từ few-shot và định dạng trong prompt, nhưng không phải lúc nào cũng tin cậy. Vì vậy nhiều công ty **fine-tune cho function calling**: thêm dữ liệu có gọi hàm vào tập huấn luyện rồi huấn luyện tiếp, để model biết khi nào gọi tool và tuân thủ định dạng tốt hơn. Nhiều LLM hiện đại đã được huấn luyện theo hướng này. OpenAI có notebook "Fine tuning for function calling" trong Cookbook để tham khảo.

### Trong thực tế: LangChain làm sẵn gần hết

Lý thuyết có nhiều chi tiết, nhưng thực tế các bạn chỉ cần vài dòng code. Ví dụ với **LangChain** (thư viện đơn giản hoá phát triển ứng dụng LLM), tạo tool bằng decorator `@tool`:

![LangChain: tạo tool bằng decorator @tool](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/47-104m48s.jpg)

```python
from langchain_core.tools import tool

@tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b
```

Gọi tool trực tiếp và xem schema:

![LangChain: gọi tool trực tiếp và xem schema](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/48-105m20s.jpg)

```python
multiply.invoke({"a": 2, "b": 3})

print(multiply.name)         # multiply
print(multiply.description)  # Multiply two numbers.
print(multiply.args)
# {
# 'type': 'object',
# 'properties': {'a': {'type': 'integer'}, 'b': {'type': 'integer'}},
# 'required': ['a', 'b']
# }
```

Lưu ý `name`, `description`, `args` chính là những gì "auto-formatter" ở trên làm: LangChain tự trích từ tên hàm, docstring và type hints.

![LangChain: bind_tools gắn tool vào model](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/49-106m24s.jpg)

Theo hướng dẫn "How to do tool/function calling" của LangChain: định nghĩa các tool `add`, `multiply`, khởi tạo model, rồi `bind_tools` để có một LLM mới biết mọi tool và có thể gọi chúng:

```python
from langchain.chat_models import init_chat_model

# Lưu ý: gemini-2.0-flash đã ngừng từ tháng 6/2026; hãy thay bằng model Flash hiện hành của Gemini API
llm = init_chat_model("gemini-2.0-flash", model_provider="google_genai")
llm_with_tools = llm.bind_tools(tools)
```

Ở đây `tools` là danh sách các tool đã định nghĩa (ví dụ `[add, multiply]`). Khi LLM trả về lời gọi tool, chúng nằm trong thuộc tính `.tool_calls` của message (tên tool, đối số, và có thể có id).

![Bảng search tool có sẵn trong LangChain](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/50-107m12s.jpg)

LangChain còn có sẵn rất nhiều tool tích hợp chỉ cần đổi vài dòng: search (Brave, DuckDuckGo, Exa, Google Search, Google Serper, Jina, Mojeek, SearchApi, SearxNG, SerpAPI…, có loại miễn phí, có loại trả phí hoặc có hạn mức miễn phí), code interpreter, productivity tools (GitHub, Gmail, Jira, Office365…).

---

## Mức 4: Multi-step agents

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "4. Multi-step agent"
---
flowchart LR
    P["prompt"] --> A[" "]
    subgraph W["Workflows"]
        A --> B[" "] --> C{" "}
        C --> D[" "]
        C --> E[" "]
        B --> F[" "]
        E --> G[" "]
        F --> G
        D --> H[" "]
        G --> H
    end
    H --> R["response"]
    N["#43; Capable to handle complex tasks through the predefined plan<br/>#45; Fixed<br/>#45; No access to live information"]
    style W fill:none,stroke:#333,stroke-dasharray: 3 3
    classDef plain fill:none,stroke:none
    class P,R,N plain
```

Workflow mạnh vì xử lý được nhiệm vụ phức tạp qua kế hoạch định sẵn, nhưng có hai hạn chế:

1. **Cố định:** luồng thông tin được định sẵn.
2. **Không có thông tin trực tiếp:** workflow phức tạp đến đâu (kể cả có reflection) cũng không trả lời được thời tiết hôm nay.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
---
flowchart LR
    P["prompt"] --> A["LLM"]
    subgraph W["Workflow + tools"]
        A <--> T1["tools"]
        A --> B["LLM"]
        B <--> T2["tools"]
        B --> C{" "}
        C --> D[" "]
        C --> E[" "]
        B --> F[" "]
        E --> G[" "]
        F --> G
        D --> H["LLM"]
        G --> H
        H <--> T3["tools"]
    end
    H --> R["response"]
    N["#43; Access to live information<br/>#43; Access to external services and API<br/>#45; Fixed workflow"]
    style W fill:none,stroke:#333,stroke-dasharray: 3 3
    classDef plain fill:none,stroke:none
    class P,R,N plain
```

**Workflow + tools** giải quyết hạn chế thứ hai: vẫn giữ workflow định sẵn, nhưng mỗi LLM được cấp system prompt mô tả tool nó có thể dùng. Hệ thống có thông tin trực tiếp, truy cập dịch vụ và API ngoài, nhưng workflow vẫn cố định, không đổi theo prompt.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Multi-step agent: Fixed workflow -> Dynamic workflow"
---
flowchart TB
    A["Give autonomy to the agentic system for decision-making"] ==> B["For example, an agent might analyze a customer's<br/>message, decide to retrieve information from a database,<br/>and generate a response, all without a fixed script."]
    style A fill:none,stroke:none
    style B fill:none,stroke:none
```

**Multi-step agent chuyển từ workflow cố định sang workflow động**, được quyết định lúc runtime. Ta trao cho hệ thống quyền tự chủ ra quyết định thay vì định sẵn. Ví dụ agent phân tích tin nhắn của khách, quyết định lấy thông tin từ database, rồi sinh câu trả lời, mà không có kịch bản cố định nào.

### Plan → Act → Adapt

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Plan -> Act -> Adapt"
---
flowchart TB
    N["The agent understands the current situation and the goal.<br/><br/>It plans and execute the plan with the right tools in real time<br/><br/>It reasons, handles errors, tweaks the plan as needed, and keeps iterating until the goal is met."]
    L["LLM"] <--> A["Agent"]
    P["Prompt"] --> A --> R["Response"]
    A <--> T["Tools"]
    A <--> M["Memory"]
    T -.-> TN["Agents leverage tools such as<br/>web browsers, APIs,<br/>databases, Python execution,<br/>file systems or custom<br/>functions."]
    M -.-> MN["Observe past interactions<br/>and keeps them in memory<br/>as additional context"]
    N ~~~ L
    style L fill:#b2f2bb,stroke:#333
    style A fill:#ffc9c9,stroke:#333
    style T fill:#ffec99,stroke:#333
    style M fill:#a5d8ff,stroke:#333
    classDef plain fill:none,stroke:none
    class N,P,R,TN,MN plain
```

- **Hiểu** tình huống hiện tại và mục tiêu (dựa trên prompt và ngữ cảnh đi kèm).
- **Lập và thực thi kế hoạch:** nghĩ ra chuỗi hành động đi từ hiện trạng đến mục tiêu, chọn tool phù hợp lúc runtime.
- **Suy luận, xử lý lỗi, chỉnh kế hoạch** khi cần, lặp đến khi đạt mục tiêu.

Sơ đồ: prompt → **Agent**, agent có quyền truy cập **LLM**, **Tools** (web browser, API, database, chạy Python, file system, hàm tuỳ chỉnh) và **Memory** (lưu các tương tác và output của tool trong context để agent cải thiện dần câu trả lời và kế hoạch) → response.

### Agent lập kế hoạch thế nào: Think → Action → Observation

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "How agents plan?"
---
flowchart LR
    N["Agents work in a continuous cycle of: thinking (Thought) -> acting (Act) and observing (Observe)."]
    T["Think"] --> A["Action"] --> O["Observation"] --> T
    EX["Thought: I need to check the current weather for New York.<br/>Action :<br/>{<br/>#nbsp;#nbsp;#quot;action#quot;: #quot;get_weather#quot;,<br/>#nbsp;#nbsp;#quot;action_input#quot;: {#quot;location#quot;: #quot;New York#quot;}<br/>}"]
    U["https://github.com/anthropics/anthropic-cookbook/tree/main/patterns/agents"]
    classDef step fill:#b2f2bb,stroke:#333
    classDef plain fill:none,stroke:none
    class T,A,O step
    class N,U plain
    style EX fill:none,stroke:none,text-align:left
```

Agent làm việc trong một vòng liên tục gồm **suy nghĩ (Thought) → hành động (Act) → quan sát (Observe)**. Ví dụ:

```text
Thought: I need to check the current weather for New York.
Action :
{
  "action": "get_weather",
  "action_input": {"location": "New York"}
}
```

Module action parse và chạy tool, output đi vào observation. Observation (gồm thought, action và kết quả thật của tool) được đưa lại cho module think để quyết định cần thêm bước hay đã đủ để trả lời. Code mẫu tham khảo: `github.com/anthropics/claude-cookbooks/tree/main/patterns/agents` (repo trước đây tên là `anthropic-cookbook`).

![Think: các loại suy nghĩ](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/56-114m24s.jpg)

**Think:** LLM lập kế hoạch và quyết định bước tiếp theo. Đây là nơi suy luận và lập kế hoạch thật sự diễn ra, là lõi của agent: chia vấn đề phức tạp thành bước nhỏ, rút kinh nghiệm từ các lần gọi tool trước, liên tục chỉnh kế hoạch theo thông tin mới.

| Loại suy nghĩ | Ví dụ |
|---|---|
| Planning | "I need to break this task into three steps: 1) gather data, 2) analyze trends, 3) generate report" |
| Analysis | "Based on the error message, the issue appears to be with the database connection parameters" |
| Decision Making | "Given the user's budget constraints, I should recommend the mid-tier option" |
| Problem Solving | "To optimize this code, I should first profile it to identify bottlenecks" |
| Memory Integration | "The user mentioned their preference for Python earlier, so I'll provide examples in Python" |
| Self-Reflection | "My last approach didn't work well, I should try a different strategy" |
| Goal Setting | "To complete this task, I need to first establish the acceptance criteria" |
| Prioritization | "The security vulnerability should be addressed before adding new features" |

**Action:** LLM yêu cầu dùng một tool với đối số nhất định. Agent parse yêu cầu và gọi tool.

**Observation:** đưa feedback vào memory để LLM thích nghi, gồm ba bước:

1. **Thu thập feedback:** nhận kết quả thực thi tool và kiểm tra hành động có thành công không (tool có thể lỗi vì nhiều lý do, lỗi cũng là feedback để module think tìm nguyên nhân và thử lại).
2. **Thêm kết quả** vào memory hiện có (nối vào context).
3. **Điều chỉnh chiến lược:** cập nhật các suy nghĩ và hành động tiếp theo.

Ba bước lặp đến khi LLM cho rằng đã hoàn thành nhiệm vụ.

### Vòng lặp trong thực tế: tất cả nằm trong system prompt

![Vòng lặp LLM ↔ Environment và system prompt cho multi-step agent](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/57-118m40s.jpg)

Trong thực tế, vòng lặp kết hợp **reasoning và acting**: prompt (system + user) vào LLM, LLM suy luận và yêu cầu hành động gửi đến **Environment**, environment thực thi và trả **feedback** cho LLM, lặp cho đến khi có kết quả cuối. Mọi quy tắc của vòng lặp được **viết thẳng vào system prompt**:

```python
system_message="""You are an AI assistant designed to help users efficiently and accurately. Your
primary goal is to provide helpful, precise, and clear responses.

You have access to the following tools:
Tool Name: calculator, Description: Multiply two integers., Arguments: a: int, b: int, Outputs: int

You should think step by step in order to fulfill the objective with a reasoning divided into
Thought/Action/Observation steps that can be repeated multiple times if needed.

You should first reflect on the current situation using `Thought: {your_thoughts}`, then (if
necessary), call a tool with the proper JSON formatting `Action: {JSON_BLOB}`, or print your final
answer starting with the prefix `Final Answer:`
"""
```

Để ý ba phần: danh sách tool (sinh bởi auto-formatter), chỉ dẫn suy nghĩ theo các bước Thought/Action/Observation, và quy ước kết thúc bằng `Final Answer:`. Agent vẫn chỉ là một phần mềm giao tiếp với LLM và tool; LLM được dặn trong system prompt phải làm theo quy trình nhiều bước, còn phần mềm parse `Action:` để gọi tool và dừng khi thấy `Final Answer:`.

### Các kỹ thuật: ReAct, Reflexion, ReWOO, Tree search

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "ReACT"
---
flowchart TB
    A["A simple prompting technique to combine (interleave) reasoning and action."]
    subgraph L["Reason + act in a loop"]
        direction TB
        R["Reasoning:<br/>#45; traces help the model induce, track, and update action plans"]
        C["act:<br/>#45; Actions allow it to gather additional information from external sources such as knowledge bases or environments"]
        R ~~~ C
    end
    A ~~~ L
    style A fill:none,stroke:none
```

**ReAct (Reason + Act)** là kỹ thuật phổ biến nhất: một **kỹ thuật prompting đơn giản**, xen kẽ suy luận và hành động trong một vòng lặp.

- **Reasoning:** giúp model suy ra, theo dõi và cập nhật kế hoạch hành động.
- **Act:** hành động giúp thu thập thêm thông tin từ nguồn ngoài như knowledge base hay môi trường.

![Hình 1 của paper ReAct: so sánh Standard, CoT, Act-only và ReAct](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/59-122m24s.jpg)

Paper ReAct (arXiv 2210.03629, lên arXiv tháng 10/2022 và được trình bày ở ICLR 2023) so sánh 4 cách: **Standard**, **CoT (Reason Only)**, **Act-only** (gọi tool, xem observation, lặp lại, rồi trả lời) và **ReAct** (thêm một bước suy luận trước mỗi hành động). Ví dụ HotpotQA, câu hỏi về thiết bị nào khác điều khiển được chương trình mà Apple Remote ban đầu được thiết kế để tương tác:

- Thought 1: cần tìm Apple Remote và chương trình nó được thiết kế cho → Search[Apple Remote] → Obs: Apple Remote được thiết kế để điều khiển chương trình Front Row media center.
- Thought 2: cần tìm Front Row → Search[Front Row] → Obs: không tìm thấy, gợi ý các mục tương tự.
- Thought 3: Front Row không có, cần tìm "Front Row (software)" → Search[Front Row (software)] → Obs: Front Row là phần mềm media center đã ngừng phát triển…
- Thought 4: Front Row được điều khiển bằng Apple Remote hoặc các phím chức năng bàn phím → Finish[keyboard function keys].

Bước suy nghĩ giúp agent nhận ra khi một lượt tìm kiếm thất bại (Thought 3) và đổi query thay vì bỏ cuộc hay bịa câu trả lời.

![Reflexion: tự phản tỉnh dựa trên feedback ngôn ngữ](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/60-125m36s.jpg)

**Reflexion** (arXiv 2303.11366), dựa trên **linguistic feedback**: cải thiện agent bằng cách để LLM chuyển feedback từ các lần thất bại (lỗi, cảnh báo, output của tool) thành bản tóm tắt bằng ngôn ngữ tự nhiên, rồi dùng làm context cho các lần thử sau. Ví dụ: câu hỏi nghề chung của John Lanchester và Alan Dean Foster; lần đầu trả lời sai "novelist, screenwriter", nhận reward 0, tự phản tỉnh rằng đã sai khi giả định cả hai có nhiều nghề, lần sau trả lời "novelist".

![ReWOO: tách planner, worker và solver](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/61-126m48s.jpg)

**ReWOO (Reasoning WithOut Observation)** (arXiv 2305.18323): đề xuất kiến trúc **mô-đun**, tách quá trình suy luận khỏi các observation bên ngoài. Thay vì một LLM vừa suy luận vừa nhận observation (như ReAct), ReWOO có ba thành phần **Planner**, **Worker** và **Solver**, và paper báo cáo hoạt động tốt hơn ReAct.

![Tree search for language model agents](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/62-127m36s.jpg)

**Tree search for agents** (arXiv 2407.01476): chạy tìm kiếm kiểu **best-first search** trong không gian môi trường để khám phá và lập kế hoạch nhiều bước một cách tường minh. Mỗi trạng thái có điểm (value), thuật toán chọn trạng thái có điểm cao nhất trong frontier để mở rộng, và có backtracking. Ví dụ trên hình: GPT-4o agent thường thất bại, GPT-4o agent + search thì thành công.

Tất cả đều có chung lõi: các thành phần đặt trong một **vòng lặp** think → act → observe → think lại.

### Workflows so với multi-step agents

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "Workflows vs. Multi-step agents"
---
flowchart LR
    P["Predictability"] --- PD["workflows offer predictability and consistency for well-<br/>defined tasks, whereas agents are the better option when<br/>flexibility and model-driven decision-making are needed at<br/>scale."]
    A["Adaptability"] --- AD["Agents can adapt to new situations, like answering a<br/>customer's unique question. Workflows are rigid, better for<br/>repeating the same process, like scheduling maintenance."]
    U["agents vs workflow: https://huggingface.co/blog/VirtualOasis/agents-vs-workflows-en"]
    classDef plain fill:none,stroke:none
    class PD,AD,U plain
```

| Khía cạnh | Workflows | Multi-step agents |
|---|---|---|
| **Predictability** | Dự đoán được, nhất quán cho nhiệm vụ đã định nghĩa rõ | Tốt hơn khi cần linh hoạt và để model tự ra quyết định ở quy mô lớn |
| **Adaptability** | Cứng nhắc, hợp với lặp lại cùng một quy trình (như lên lịch bảo trì) | Thích nghi với tình huống mới (như câu hỏi đặc thù của khách) |

Nguồn: bài "agents vs workflows" trên blog Hugging Face.

![Bài viết "Many AI Agents are actually AI Workflows or Automations in disguise!"](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/64-129m44s.jpg)

Có bài viết cho rằng nhiều startup quảng cáo "agent" thật ra là AI workflow. Theo mình, đó cũng là tín hiệu tốt, vì cho thấy chỉ với workflow đã làm được rất nhiều.

### Khi nào dùng multi-step agent

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "When to use multi-step agents"
---
flowchart TB
    W["The autonomous nature of agents means higher costs, and the potential for compounding errors.<br/><br/>challenging due to their dynamic nature. They can be unreliable, illogical, or prone to infinite loops,<br/><br/>When a problem's solution is already well-understood and repeatable, constraining the<br/>agent to a predetermined, fixed workflow is more effective<br/><br/>Agents can be used for open-ended problems where it's difficult to predict the required number of<br/>steps, and where you can't hardcode a fixed path"]
    subgraph EX["Examples"]
        direction TB
        E1["A coding Agent to resolve SWE-bench tasks (involves edits to many files based on a task description)"]
        E2["Robotics and autonomous navigation"]
        E3["Structured information synthesis: generating a complex output like a research report"]
        E1 ~~~ E2 ~~~ E3
    end
    W ~~~ EX
    style W fill:none,stroke:none
```

- Tính tự chủ của agent kéo theo **chi phí cao hơn** và nguy cơ **lỗi cộng dồn**.
- Agent khó làm vì bản chất động: có thể không tin cậy, phi logic, hoặc **mắc kẹt trong vòng lặp vô hạn**.
- Khi lời giải đã rõ và lặp lại được → ràng buộc vào **workflow cố định** hiệu quả hơn.
- Khi bài toán mở, khó đoán trước số bước hay đường đi → dùng **agent**.

**Ví dụ:**

- **Coding agent** giải SWE-bench (sửa nhiều file theo mô tả task): phải lên kế hoạch, viết code, chạy, chạy test, rồi điều chỉnh theo kết quả.
- **Robotics và điều hướng tự động:** không có đường đi định sẵn.
- **Tổng hợp thông tin có cấu trúc:** sinh output phức tạp như báo cáo nghiên cứu (ví dụ Deep Research của ChatGPT).

---

## Mức 5: Multi-agent systems và giao thức A2A

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
title: "5. Multi-agent system"
---
flowchart TB
    N["Single agent may not be capable<br/>One agent may fail or move in an incorrect direction<br/>==#gt; More agents can correct or validate each other<br/><br/><b>Multiple agents working together to complete user's task more reliably.</b>"]
    L["LLM"] <--> MA["Manager<br/>Agent"]
    P["Prompt"] --> MA --> R["Response"]
    MA <--> DR["Deep research<br/>Agent"]
    MA <--> WS["Web search<br/>Agent"]
    MA <--> CA["Coding<br/>Agent"]
    N ~~~ L
    style L fill:#b2f2bb,stroke:#333
    style MA fill:#ffc9c9,stroke:#333
    style DR fill:#ffec99,stroke:#333
    style WS fill:#96f2d7,stroke:#333
    style CA fill:#d0bfff,stroke:#333
    classDef plain fill:none,stroke:none
    class N,P,R plain
```

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
---
flowchart TB
    subgraph BOX[" "]
        L2["LLM"] --> WSA["Web search<br/>Agent"]
        WSA <--> T["Tools"]
        WSA <--> M["Memory"]
    end
    U["https://huggingface.co/learn/agents-course/en/unit2/smolagents/multi_agent_systems"]
    BOX ~~~ U
    style BOX fill:none,stroke:#333,stroke-dasharray: 3 3
    style L2 fill:#b2f2bb,stroke:#333
    style WSA fill:#96f2d7,stroke:#333
    style T fill:#ffec99,stroke:#333
    style M fill:#a5d8ff,stroke:#333
    style U fill:none,stroke:none
```

*Nguồn hình: khoá Agents của Hugging Face (`unit2/smolagents/multi_agent_systems`).*

**Động lực:** một agent có thể không đủ năng lực, có thể thất bại hoặc đi sai hướng → nhiều agent có thể **sửa và kiểm chứng lẫn nhau**. Nhiều agent cùng làm việc để hoàn thành nhiệm vụ một cách tin cậy hơn.

- **Manager agent** điều phối, có LLM riêng để suy luận và lập kế hoạch, quyết định kích hoạt agent nào.
- Các agent con (**Deep research agent**, **Web search agent**, **Coding agent**…) tự chúng là multi-step agent đầy đủ: bên trong web search agent vẫn có LLM, tools, memory và vòng lặp liên tục.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 800
---
flowchart LR
    T["Multi-agent systems are challenging in practice:"]
    T --- C1["Coordination"]
    T --- C2["Memory management"]
    T --- C3["Compounding errors"]
```

Multi-agent cho agency cao nhất nhưng khó làm. Các lab lớn xây chúng rất thận trọng và tốn nhiều công kỹ thuật. Thách thức chính:

- **Coordination:** các agent phải giao tiếp, chia sẻ kết quả và kế hoạch.
- **Memory management:** mỗi agent có memory riêng và không thấy memory của agent khác, dù đôi khi thông tin đó hữu ích.
- **Compounding errors:** lỗi cộng dồn qua vòng lặp, và khi nhiều agent làm việc cùng nhau thì lỗi có thể còn khuếch đại.

![Anthropic: kiến trúc multi-agent research system](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/68-136m56s.jpg)

**Ví dụ thực tế:**

- Anthropic, bài **"How we built our multi-agent research system"**: một **lead agent (orchestrator)** lập chiến lược và khởi tạo song song các **search subagent** để khám phá, có thêm citations subagent và memory, rồi tổng hợp báo cáo cuối. Bài có sơ đồ quy trình đầy đủ.
- OpenAI mở mã nguồn prompt của deep research, gợi ý rằng hệ thống của họ cũng là multi-agent.
- OpenAI có tài liệu **"A practical guide to building agents"**: thách thức, use case, khi nào nên xây agent, chọn model, định nghĩa tool, viết instruction.

### Giao thức A2A

![Agent2Agent (A2A): giao thức mở để các agent giao tiếp](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/69-139m04s.jpg)

Giống như tool cần MCP, các agent cũng cần một giao thức chuẩn để giao tiếp với nhau. **Agent2Agent (A2A)** là *giao thức mở cho phép các AI agent (bất kể ai xây) giao tiếp với nhau*, do Google công bố (từ tháng 6/2025 đã được chuyển cho Linux Foundation quản lý). Hình "How A2A works" có client agent, remote agent, và các khối secure collaboration, task and state management, user experience negotiation, capability discovery. Giao thức có nhiều đối tác cùng đóng góp.

![Bài công bố Agent2Agent Protocol của Google](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/70-139m36s.jpg)

Google công bố A2A ngày **9/4/2025**. Bài công bố trình bày lợi ích, nguyên tắc thiết kế, cách agent khám phá và nói chuyện với nhau. Nếu muốn có cái nhìn tổng quan về các giao thức, các bạn có thể đọc survey **"A Survey of AI Agent Protocols"** (Shanghai Jiao Tong University, 2025), so sánh MCP, A2A, ANP, Agora… và có timeline các giao thức.

---

## Đánh giá agent và các framework

![Agent evaluation và frameworks](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/71-141m52s.jpg)

**Các độ đo quan trọng khi đánh giá agent:**

| Độ đo | Ý nghĩa |
|---|---|
| **Token consumption** | Số token trung bình mỗi request, quyết định chi phí. Muốn agent vừa mạnh vừa rẻ |
| **Tool execution success rate** | Tỷ lệ gọi tool thành công. Setup sai hoặc LLM yếu sẽ gây nhiều lỗi |
| **Observability** | Khi có sự cố, có quan sát được thành phần nào gây lỗi và sửa thế nào |
| **Task success rate** | Trên một benchmark có lời giải đúng (ví dụ benchmark phát triển phần mềm), agent có hoàn thành nhiệm vụ không |

![Galileo Agent Leaderboard trên Hugging Face](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/72-142m32s.jpg)

Giống LLM, agent cũng có leaderboard, ví dụ **Galileo Agent Leaderboard v2** (repo `rungalileo/agent-leaderboard`), có các cột action completion, tool selection quality, chi phí, thời gian, số lượt, và chia theo lĩnh vực (ngân hàng, y tế, bảo hiểm…). Vài dòng đầu của bảng:

| Hạng | Model | Avg action completion | Avg tool selection quality | Avg cost ($) | Avg duration (s) | Avg turns |
|---|---|---|---|---|---|---|
| 1 | gpt-4.1-2025-04-14 | 0.620 | 0.800 | 0.068 | 24.3 | 3.1 |
| 2 | gpt-4.1-mini-2025-04-14 | 0.560 | 0.790 | 0.014 | 26.0 | 3.4 |
| 3 | claude-sonnet-4-20250514 | 0.550 | 0.920 | 0.154 | 66.6 | 2.9 |
| 4 | kimi-k2-instruct | 0.530 | 0.900 | 0.039 | 163.6 | 2.8 |
| 5 | qwen2.5-72b-instruct | 0.510 | 0.800 | 0.036 | 34.7 | 2.6 |

*Lưu ý:* đây là số liệu tại thời điểm biên soạn; leaderboard cập nhật liên tục. Điều đáng học là cách đọc bảng: model đứng đầu về action completion chưa chắc tốt nhất về tool selection, chi phí hay thời gian, nên hãy chọn theo tiêu chí quan trọng với bài toán của các bạn.

![The AI Agent Stack (2025 Jan)](tai-lieu/06-ai-agent-workflow-tool-calling-va-mcp/slides/73-143m12s.jpg)

**Frameworks:** hình "The AI Agent Stack (2025 Jan)" (blog The Nuanced Perspective) tổng hợp các lớp: model serving & inference (Ollama, together.ai, OpenAI, Anthropic…), storage (Chroma, Qdrant, Pinecone…), agent development (Letta, LangGraph, AutoGen, CrewAI, DSPy, Semantic Kernel…), observability (Langfuse, LangSmith, Arize…), tool execution (Composio, Exa…), memory management (Zep, Cognee, mem0…). Ngoài ra còn các công cụ như Rivet, Vellum.

Lý thuyết có nhiều chi tiết, nhưng triển khai thực tế thường đơn giản hơn. Thư viện như **LangChain** (và LangGraph) rất dễ dùng để làm multi-step agent và multi-agent. OpenAI có **Agents SDK**, Google cũng có SDK để xây agent. Có thư viện mã nguồn mở, có thư viện cho nhiều hoặc ít tự do hơn. Project 3 sẽ dùng các framework này để xây multi-step agent.

---

## Lỗi thường gặp và mẹo

- **Model "bịa" kết quả tool.** Nếu chỉ mô tả tool trong prompt mà không có phần mềm dừng vòng sinh, model sẽ in lời gọi `<tool>...</tool>` rồi tự viết tiếp một kết quả đoán mò. Phần mềm phải nhận ra lời gọi tool, dừng sinh, chạy hàm thật, rồi mới đưa kết quả lại cho LLM.
- **Đặt mô tả tool vào system prompt, không phải user prompt.** System prompt được định nghĩa một lần và áp dụng cho mọi request; user prompt chỉ nên chứa câu hỏi.
- **Max tokens quá thấp làm cắt cụt lời gọi tool.** Ví dụ với max tokens 60, lời gọi `get_forecast(37.7749, -122.4194)` có thể bị cắt giữa chừng; tăng lên khoảng 90 là đủ. Ngược lại, max tokens quá cao khiến model nhỏ nói lan man sau khi đã trả lời.
- **Model nhỏ hay "nhắc" đến tool không cần thiết.** Model cỡ 8B đôi khi nói thêm về các tool nó có dù câu hỏi không liên quan; model lớn hơn (như loại 405B) ít bị hơn. Model được fine-tune cho function calling cũng tuân thủ định dạng tốt hơn.
- **Thiết kế đối số tool cho dễ dùng.** Tool nhận vĩ độ/kinh độ buộc model phải tự biết toạ độ; nếu model không chắc, hãy cho thêm một tool (như web search hoặc geocoding) để tra.
- **Đừng tự viết mô tả tool bằng tay khi có nhiều tool.** Dùng docstring + type hints và để auto-formatter (hoặc `@tool` của LangChain) sinh mô tả; vừa nhất quán, vừa tránh lệch giữa mô tả và code.
- **Bắt đầu từ workflow, chỉ lên agent khi cần.** Agent tốn hơn, khó dự đoán, có thể lỗi cộng dồn hoặc lặp vô hạn. Theo kinh nghiệm của mình, nếu bài toán có lời giải rõ và lặp lại được, một workflow tốt sẽ rẻ và tin cậy hơn. Khi dùng agent, nên đặt giới hạn số vòng lặp.
- **Dùng hai LLM riêng cho generator và critic** trong reflection để giảm thiên lệch khi tự đánh giá.

---

## Câu hỏi thường gặp

**Tool calling và function calling có khác nhau không?**
Trong thực tế hai thuật ngữ được dùng thay cho nhau. Tool về bản chất là một hàm (ví dụ hàm Python `add`), và "gọi tool" nghĩa là phần mềm thực thi hàm đó theo yêu cầu của LLM.

**LLM có tự chạy tool không?**
Không. LLM chỉ sinh ra văn bản mô tả lời gọi tool (tên tool và đối số). Phần mềm bao quanh LLM mới là thứ parse lời gọi, chạy hàm và đưa kết quả trở lại context.

**Từ mức nào thì hệ thống được gọi là agent?**
Có nhiều tranh luận. Simple processor chắc chắn không phải agentic system vì không có lập kế hoạch. Workflow có lập kế hoạch nhưng do developer làm trước; multi-step agent mới tự lập và điều chỉnh kế hoạch lúc runtime. Nhiều sản phẩm gắn mác "agent" thực chất là workflow.

**MCP khác auto-formatting ở đâu?**
Auto-formatting chuẩn hoá *cách mô tả* tool trong system prompt. MCP chuẩn hoá *cách tích hợp*: nhà cung cấp dịch vụ expose tool thành MCP server, ứng dụng làm MCP client, nhờ đó giảm từ N × M xuống N + M bản tích hợp.

**Muốn nối database nội bộ của công ty qua MCP thì làm thế nào?**
Viết một local MCP server theo giao thức MCP để expose các hàm truy vấn database, rồi khai báo server đó trong file cấu hình (như `servers.json`) để agent dùng như mọi tool khác.

**ReAct và ReWOO khác nhau thế nào?**
ReAct để một LLM xen kẽ suy luận và hành động, mỗi bước suy luận dựa trên observation vừa nhận. ReWOO tách thành Planner (lập kế hoạch trước), Worker (thực thi tool) và Solver (tổng hợp), nên suy luận không phụ thuộc vào từng observation.

**Vì sao multi-agent khó hơn single agent?**
Các agent phải phối hợp và chia sẻ kết quả, mỗi agent có memory riêng không thấy của nhau, và lỗi có thể cộng dồn rồi khuếch đại khi nhiều agent làm việc cùng nhau.

---

## Tóm tắt

- **Agent** = phần mềm dùng LLM để theo đuổi mục tiêu và hoàn thành nhiệm vụ thay người dùng, biết **plan, reason, gọi tool, dùng memory**. LLM tĩnh, không có autonomy; thêm năng lực (tool, memory, RAG…) và một phần mềm điều phối thì thành agent.
- **5 mức agency:** simple processor → workflows → tool caller → multi-step agent → multi-agent.
- **Simple processor:** phần mềm chạy vòng lặp sinh token (chat template, tokenize, `predict_next`, dừng ở EOS, decode). Không phải agent.
- **Workflows** (developer định sẵn, không planning lúc runtime):
  - **Prompt chaining:** chia thành bước cố định, tuần tự, đổi latency lấy accuracy.
  - **Routing:** phân loại intent (rule, ML, embedding, LLM) rồi chuyển đến nhánh chuyên biệt. Dùng cả để tiết kiệm chi phí.
  - **Reflection:** generator và critic trong vòng lặp. Hai LLM riêng tốt hơn một.
  - **Parallelization:** sectioning (chia việc) hoặc voting (cùng việc nhiều lần), aggregator gộp kết quả.
  - **Orchestrator-workers:** LLM trung tâm chia việc động cho các worker.
- **Tool calling, 3 bước:** viết hàm Python → mô tả tool trong system prompt → khi LLM sinh `<tool>...</tool>`, phần mềm dừng vòng sinh, chạy hàm, đưa kết quả lại cho LLM.
- **Chuẩn hoá:** **auto-formatter** sinh mô tả tool từ docstring và type hints (LangChain `@tool`, `bind_tools`, `invoke` làm sẵn việc này). **MCP** (Anthropic, 11/2024) chuẩn hoá tích hợp: nhà cung cấp expose MCP server, ứng dụng là MCP client, cấu hình trong `servers.json`, giảm N × M tích hợp xuống N + M. Nhiều LLM được **fine-tune cho function calling** để gọi tool tin cậy hơn.
- **Multi-step agent:** workflow **động**, quyết định lúc runtime. Plan → Act → Adapt, vòng **Thought → Action → Observation**, mọi quy tắc nằm trong system prompt (`Thought:`, `Action: {JSON_BLOB}`, `Final Answer:`). Kỹ thuật: **ReAct**, **Reflexion**, **ReWOO**, **tree search**.
- **Workflow hay agent?** Lời giải rõ, lặp lại được thì dùng workflow (dự đoán được, rẻ). Bài toán mở, khó đoán số bước thì dùng agent (coding agent, robotics, deep research). Agent tốn hơn, có thể lỗi cộng dồn hoặc lặp vô hạn.
- **Multi-agent:** manager agent điều phối các agent con. Thách thức: coordination, memory, lỗi cộng dồn. Ví dụ: multi-agent research system của Anthropic. **A2A** (Google, 4/2025) là giao thức cho agent nói chuyện với nhau.
- **Đánh giá agent:** token consumption, tool execution success rate, observability, task success rate, cùng các leaderboard như Galileo. **Framework:** LangChain/LangGraph, OpenAI Agents SDK, SDK của Google…

---

[← Bài trước](05-xay-dung-chatbot-cham-soc-khach-hang-rag.md) · [Mục lục](README.md) · [Bài tiếp →](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md)
