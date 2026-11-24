# Deep Dive Project 3: Build an Ask-the-Web Agent — Hướng dẫn chi tiết

[← Bài trước](03-1-ly-thuyet-agent.md) · [Mục lục](README.md) · [Bài tiếp →](04-1-ly-thuyet-reasoning-model.md)

- **Nguồn:** video `Session 3: Build an Ask-the-Web Agent P2.mp4` (3 giờ 5 phút), buổi live sau bài giảng tuần 3 (giảng viên mở đầu bằng "welcome to week four" vì buổi này diễn ra đầu tuần kế tiếp). Giảng viên chạy notebook `ask_the_web_agent.ipynb` của Project 3: tự viết tool calling từ đầu, chuẩn hoá bằng `to_schema`, chuyển sang agent ReAct của LangChain, thêm tool tìm kiếm web và chạy UI FastAPI + React. Phần hỏi đáp bắt đầu từ phút 90 và kéo dài đến cuối buổi.
- **Lý thuyết liên quan:** bài giảng tuần 3 nằm ở [Week 3: Agentic Systems](03-1-ly-thuyet-agent.md). Bài này chỉ nhắc lại ngắn gọn và dẫn link khi cần.
- **Slide:** 43 ảnh chụp màn hình trong thư mục `slides/`, tên file có dạng `số thứ tự - mốc thời gian trong video`, sắp theo mạch bài học. Vài ảnh lấy từ lúc giảng viên mở lại notebook trong phần hỏi đáp nên mốc thời gian không tăng dần. Đã bỏ các khung hình có webcam của học viên.
- **Transcript:** phiên âm tự động bằng Whisper, nằm trong `tai-lieu/03-2-project-agent-hoi-web/transcript.txt` và `tai-lieu/03-2-project-agent-hoi-web/transcript.json` (có mốc thời gian). Nhiều từ bị nghe sai, ví dụ "getCurrentBetter/better" là `get_current_weather`/weather, "Olama" là Ollama, "Gemma 31 billion/geometry one billion/JAMA" là Gemma3 1B, "gem theory" là Gemma3, "line chain/Lanchain/Langshan" là LangChain, "Langruff" là LangGraph, "per-pilexity/Perpilexity" là Perplexity, "dgs/.doc.doc.go/doc.com's API" là DDGS/DuckDuckGo, "Quen/Quinn" là Qwen, "toola spec/tooler spec" là `TOOLS_SPEC`, "Twiskima/tooler schema" là `to_schema`/`tool_schema`, "Docker string" là docstring, "in-book/inwoke" là `invoke`, "React" là ReAct, "Lama to 7 billion" là Llama 2 7B, "Unda and list" là `conda env list`, "barmer/Varmir" là warmer, "stream lead" là Streamlit, "Chad Japiti" là ChatGPT, "tick to organize" là Tiktokenizer, "NCP" là MCP, "low-dylancer" là load balancer, "Monte Carlo's research" là Monte Carlo tree search. Bài này đã sửa theo màn hình.
- **Code:** các đoạn code dưới đây được dựng lại từ màn hình và lời giảng. Giảng viên code trực tiếp, gặp lỗi và sửa ngay trong buổi, nên bài ghi lại phiên bản cuối đã chạy được và nêu các lỗi đáng chú ý. Chỗ nào màn hình chỉ thấy một phần thì có ghi chú.

## Mục lục

1. [Bối cảnh và lộ trình](#1-bối-cảnh-và-lộ-trình) (00:00)
2. [Chuẩn bị môi trường](#2-chuẩn-bị-môi-trường) (02:30)
3. [Tool calling từ đầu](#3-tool-calling-từ-đầu) (06:00)
4. [Chuẩn hoá tool calling với `to_schema`](#4-chuẩn-hoá-tool-calling-với-to_schema) (26:30)
5. [LangChain cho tool calling: agent ReAct](#5-langchain-cho-tool-calling-agent-react) (49:00)
6. [Perplexity-style web search](#6-perplexity-style-web-search) (68:00)
7. [UI tối giản: FastAPI và React](#7-ui-tối-giản-fastapi-và-react) (79:30)
8. [Hỏi đáp](#8-hỏi-đáp) (90:00)
9. [Tóm tắt nhanh](#9-tóm-tắt-nhanh)

---

## 1. Bối cảnh và lộ trình

Tuần trước học về agent. Buổi này đi qua project của tuần đó. Giảng viên thông báo Project 4 (deep research) đã được phát hành, cùng với nội dung guided learning mới về **reasoning và thinking model**, chủ đề của tuần tiếp theo.

Project 3 xây một **Ask-the-Web agent**, tức một phiên bản rất đơn giản của Perplexity. Trọng tâm là **tool calling**: đã học trong video lý thuyết, giờ xem nó trông thế nào trong thực tế.

![Learning objectives và roadmap của notebook](tai-lieu/03-2-project-agent-hoi-web/slides/01-02m24s.jpg)

**Mục tiêu học** (theo notebook):

- Hiểu vì sao tool calling hữu ích và LLM gọi tool bên ngoài như thế nào.
- Viết một vòng lặp tối giản để parse output của LLM và chạy một hàm Python.
- Thấy cách **function schema** (docstring và type hint) giúp mở rộng ra nhiều tool.
- Dùng **LangChain** để có sẵn khả năng function calling (ReAct reasoning, memory, multi-step planning).
- Kết hợp LLM với tool tìm kiếm web để làm một ask-the-web agent đơn giản.

**Lộ trình 6 bước:**

1. Environment setup.
2. Viết các tool đơn giản và nối chúng với LLM.
3. Chuẩn hoá tool calling bằng cách viết `to_schema`.
4. Dùng LangChain để bổ sung tool cho LLM.
5. Xây agent tìm kiếm web kiểu Perplexity.
6. (Optional) Backend và frontend UI tối giản.

Project có **hai giai đoạn**:

- **Giai đoạn 1: tự viết tool calling từ đầu.** Việc này có chủ đích: để thấy tool calling không phức tạp. Theo giảng viên, một agent có tool calling chỉ là **một LLM + một vòng lặp + một tập hàm**. Vòng lặp lo phần "multi-step". Hệ thống nâng cao hơn có thêm memory, mà memory về cơ bản chỉ là lưu lịch sử hội thoại.
- **Giai đoạn 2: dùng abstraction.** Dựa vào LangChain (hoặc công cụ khác) để khỏi tự viết phần format, trích schema từ hàm, parse output…

---

## 2. Chuẩn bị môi trường

### File `environment.yml`

![environment.yml của Project 3](tai-lieu/03-2-project-agent-hoi-web/slides/02-03m36s.jpg)

```yaml
name: web_agent
channels:
  - conda-forge
dependencies:
  - python=3.11
  - pip
  - pip:
      - ollama-python==0.1.2
      - ddgs==9.4.0
      - langchain-openai==0.3.27
      - langchain-community==0.3.27
      - openai==1.86.0
      - langchain==0.3.26
      - fastapi==0.116.1
      - uvicorn==0.35.0
      - jupyter==1.1.1
      - ipykernel==6.29.5
```

- Thay đổi duy nhất so với bản phát hành đầu: `ddgs` (thư viện tìm kiếm DuckDuckGo) đã được nâng lên bản mới, nhờ một PR của học viên. Repo đã cập nhật.
- LangChain vừa ra **phiên bản 1.0**, nhưng project cố ý giữ bản 0.3.x. Chừng nào bản cũ còn chạy thì nó giúp tập trung vào nội dung chính, không phải lo xung đột phụ thuộc. Bản mới cũng chưa được kiểm thử kỹ.

### Conda và Ollama

![Lệnh tạo môi trường conda và cài model qua Ollama](tai-lieu/03-2-project-agent-hoi-web/slides/03-04m00s.jpg)

```bash
# Tạo và kích hoạt môi trường conda
conda env create -f environment.yml && conda activate web_agent

# Đăng ký môi trường này làm Jupyter kernel
python -m ipykernel install --user --name=web_agent --display-name "web_agent"

# Kiểm tra nhanh
conda env list
pip show ddgs

# Ollama
ollama serve          # chạy server trong một terminal riêng
ollama list           # xem các model đã pull
ollama pull gemma3:1b
```

Sau đó chọn kernel `web_agent` trong VS Code. Giảng viên tiếp tục dùng **Ollama** vì nó rất tốt cho prototype (xem lại phần Ollama và vLLM ở [Project 2](02-2-project-chatbot-rag.md#7-generation-engine-ollama-và-gemma-3)). Notebook gợi ý bắt đầu với `gemma3:1b` và thử thêm `mistral:7b`, `phi3:mini`, `llama3.2:1b` để so sánh.

> **Ý chính của giảng viên:** Gemma3 1B sẽ **không** chạy tốt, và đó là một phần của bài học. Bắt đầu với nó, hiểu các điểm yếu, rồi mới đổi sang model khác.

---

## 3. Tool calling từ đầu

![Phần 2 của notebook: Tool Calling và 4 bước](tai-lieu/03-2-project-agent-hoi-web/slides/04-07m04s.jpg)

LLM trả lời câu hỏi giỏi nhưng không tự truy cập được dữ liệu bên ngoài như kết quả web, API hay phép tính. Tool calling lấp khoảng trống đó: ta mô tả giao diện của từng tool trong prompt (tool làm gì, nhận tham số nào). Khi model thấy cần tool, nó sinh ra output có cấu trúc như `TOOL_CALL: {"name": "get_current_weather", "args": {"city": "San Francisco"}}`. Code của ta phát hiện output này, chạy hàm tương ứng và đưa kết quả lại cho LLM để hội thoại tiếp tục.

Cốt lõi rất đơn giản: **một LLM, một tập hàm, và giới thiệu các hàm đó cho LLM qua system prompt**. Điều quan trọng là bắt LLM theo một **định dạng rất chặt**, vì sau đó ta phải parse output của nó. Nếu không theo đúng định dạng thì việc parse sẽ hỏng. Lý thuyết đầy đủ ở [Mức 3: Tool calling](03-1-ly-thuyet-agent.md#6-mức-3-tool-calling) của bài giảng tuần 3.

Notebook chia làm 4 bước: (1) viết tool, (2) tạo chỉ dẫn cho LLM, (3) gọi LLM với prompt, (4) parse output và gọi tool.

### Bước 1: viết tool

![Bản đầu của get_current_weather, gõ nhầm uppper nên bị AttributeError](tai-lieu/03-2-project-agent-hoi-web/slides/05-09m12s.jpg)

Có hai lựa chọn: gọi một weather API thật (ví dụ OpenWeatherMap, nhiều API cần kinh độ, vĩ độ), hoặc viết một hàm giả trả về câu cố định. Project cố ý chọn cách thứ hai cho đơn giản.

```python
def get_current_weather(city, unit="celsius"):
    return f"It is 23 {unit[0].upper()} and sunny in {city}"

get_current_weather("San Diego")
# 'It is 23 C and sunny in San Diego'
```

`unit[0].upper()` chỉ để lấy chữ cái đầu (C hoặc F). Lần chạy đầu giảng viên gõ nhầm `uppper` nên bị `AttributeError`, sửa lại thì chạy.

### Bước 2: system prompt và mô tả tool

![SYSTEM_PROMPT, TOOLS_SPEC và USER_QUESTION](tai-lieu/03-2-project-agent-hoi-web/slides/06-13m12s.jpg)

```python
SYSTEM_PROMPT = (
    "You are an assistant that can call tools. "
    "When the user asks something requiring fresh data, respond **only** with a JSON like: "
    'TOOL_CALL:{"name": <tool_name>, "args": { ... }}.'
)

TOOLS_SPEC = """
You can call exactly one tool:
- name: get_current_weather
  description: Return the current weather for a city.
  arguments:
    city: string
    unit: "celsius" | "fahrenheit"  (optional, default "celsius")
"""

USER_QUESTION = "What is the weather in San Diego today?"
```

- Câu đầu cho LLM biết nó có tool. Bản thân LLM không gọi được tool, nó chỉ sinh token. Nó chỉ có thể **bày tỏ ý định** gọi tool.
- Câu thứ hai quy định **định dạng chính xác** khi muốn gọi tool: chuỗi `TOOL_CALL:` rồi tên hàm và tham số. Nếu LLM làm hỏng phần này thì rất khó parse.
- `TOOLS_SPEC` được tách riêng khỏi system prompt cho gọn: muốn thêm tool (ví dụ `web_search`) thì chỉ thêm vào đây, không cần sửa system prompt. Thực tế gần như luôn có nhiều hơn một tool.

### Bước 3: gọi LLM qua Ollama

![Tạo OpenAI client trỏ vào server Ollama](tai-lieu/03-2-project-agent-hoi-web/slides/07-13m36s.jpg)

Ollama có endpoint tương thích OpenAI, nên dùng luôn client của thư viện `openai`:

```python
from openai import OpenAI

client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")

MODEL = "gemma3:1b"

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT + "\n\n" + TOOLS_SPEC},
        {"role": "user", "content": USER_QUESTION},
    ],
    temperature=0.1,
)
raw = response.choices[0].message.content
print("\n Model output:\n", raw)
```

- Định dạng `messages` (mỗi message có `role` và `content`) là chuẩn chung, tìm "messages LLM" là thấy. `TOOLS_SPEC` được nối vào system prompt lúc gửi đi.
- `temperature=0.1` để output nhất quán, đáng tin cậy.
- `response` là một object `ChatCompletion`. Nội dung thật nằm ở `response.choices[0].message.content`.
- Mỗi lần gọi mất khoảng 1–3 giây. Terminal Ollama hiện request với mã 200.

![Gemma3 1B trả về đúng định dạng TOOL_CALL](tai-lieu/03-2-project-agent-hoi-web/slides/08-18m48s.jpg)

Kết quả:

```text
TOOL_CALL:{"name": "get_current_weather", "args": { "city": "San Diego", "unit": "celsius" }}
```

Với LLM đây chỉ là một chuỗi token, nhưng model đã nhận ra cần tool nào, đúng định dạng, đúng thành phố. Đổi câu hỏi sang Boston, rồi "What is the weather in Boston today in Fahrenheit?", Gemma3 1B vẫn làm đúng. Với ví dụ đơn giản này, 1B là đủ.

### Bước 4: parse output và gọi tool

![Parse TOOL_CALL bằng regex rồi gọi hàm](tai-lieu/03-2-project-agent-hoi-web/slides/09-26m00s.jpg)

```python
import re, json

pattern = r'TOOL_CALL:\s*({.*})'
match = re.search(pattern, raw, flags=re.DOTALL)

if match:
    call_json = json.loads(match.group(1))   # chuỗi -> dict
    fn_name = call_json["name"]
    args = call_json.get("args", {})          # mặc định dict rỗng nếu không có args
    result = globals()[fn_name](**args)
    print("Result: ", result)
else:
    print("No tool call detected!")
result
# 'It is 23 F and sunny in Boston'
```

- Phần regex không liên quan đến AI nên giảng viên không đi sâu: pattern bắt chuỗi bắt đầu bằng `TOOL_CALL:` và phần JSON sau đó. Có thể tự đọc thêm về thư viện `re`.
- `match.group(1)` là chuỗi JSON. `json.loads` biến nó thành dict có `name` và `args`.
- `globals()[fn_name](**args)` tìm hàm theo tên rồi truyền dict tham số dưới dạng keyword argument.
- Nhánh `else` là cơ chế dự phòng khi không có tool call.

> **Ý chính của giảng viên:** đây là toàn bộ cách giới thiệu hàm cho LLM và dùng nó. Mọi thư viện hay framework về sau đều làm tương tự, chỉ nâng cao và chi tiết hơn.

---

## 4. Chuẩn hoá tool calling với `to_schema`

### Vấn đề: mọi thứ đang làm thủ công

Muốn thêm tool `web_search`, ta phải viết hàm mới rồi **tự tay** thêm tên, mô tả và tham số vào `TOOLS_SPEC`. Lý tưởng là trích tự động mọi thông tin cần thiết **chỉ từ chính hàm**. Muốn vậy phải thống nhất một quy ước: **tham số có type hint** và **luôn có docstring** mô tả hàm làm gì. Giảng viên sửa lại hàm (logic không đổi, chỉ thêm thông tin):

```python
def get_current_weather(city: str, unit: str = "celsius"):
    "Getting the curernt weather for a given city."
    return f"It is 23 {unit[0].upper()} and sunny in {city}"
```

(Chữ "curernt" là lỗi gõ trên màn hình, được giữ nguyên vì nó xuất hiện cả trong output phía dưới.)

### Hàm `to_schema`

![Hàm to_schema dùng inspect để đọc signature](tai-lieu/03-2-project-agent-hoi-web/slides/10-35m52s.jpg)

```python
from pprint import pprint
import inspect

def to_schema(fn):
    sig = inspect.signature(fn)
    props = {
        name: {
            'type': 'string' if param.annotation is str else 'number',
            'description': f"Argument {name}",
        }
        for name, param in sig.parameters.items()
    }
    tool_schema = {
        "name": fn.__name__,
        "description": (fn.__doc__ or '').strip().split('\n')[0],
        "parameters": {
            'type': 'object',
            'properties': props,
            "required": [n for n, p in sig.parameters.items() if p.default is inspect._empty],
        },
    }
    return tool_schema

tool_schema = to_schema(get_current_weather)
pprint(tool_schema)
```

![Output của to_schema cho get_current_weather](tai-lieu/03-2-project-agent-hoi-web/slides/11-38m24s.jpg)

```python
{'description': 'Getting the curernt weather for a given city.',
 'name': 'get_current_weather',
 'parameters': {'properties': {'city': {'description': 'Argument city', 'type': 'string'},
                               'unit': {'description': 'Argument unit', 'type': 'string'}},
                'required': ['city'],
                'type': 'object'}}
```

- `inspect.signature(fn)` trả về object signature chứa tên và kiểu của từng tham số. Từ đó dựng `props`: mỗi tham số có `type` và `description`.
- `name` lấy từ `fn.__name__`, `description` lấy từ docstring (`fn.__doc__`), có xử lý trường hợp rỗng và chỉ lấy dòng đầu.
- `required` là các tham số không có giá trị mặc định (`inspect._empty`), ở đây chỉ có `city`.
- Một số trường (như `'type': 'object'`) không thật sự cần trong bản đơn giản này. Giảng viên thêm vào để cho thấy có thể đưa vào bất cứ thứ gì, vì cuối cùng tất cả chỉ là một phần của system prompt.

> **Ý chính của giảng viên:** code có hai loại. Phần thuần Python (`inspect`, regex…) thì chỉ cần hiểu trực giác, khi cần thì tra thư viện. Phần liên quan đến AI mới là phần cần hiểu sâu. `to_schema` chỉ viết một lần, rồi chạy cho bao nhiêu hàm cũng được: nó chính là `TOOLS_SPEC` đã được tự động hoá. Ý tưởng này tương ứng với phần auto-formatting ở [bài giảng tuần 3](03-1-ly-thuyet-agent.md#7-chuẩn-hoá-tool-auto-formatting-và-mcp).

### Gửi schema cho model

![messages với tool schema dạng JSON](tai-lieu/03-2-project-agent-hoi-web/slides/12-38m08s.jpg)

```python
functions = [get_current_weather]          # thêm bao nhiêu hàm cũng được
tool_schema = []
for fn in functions:
    tool_schema.append(to_schema(fn))

messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "system", "content": json.dumps(tool_schema)},
    {"role": "user", "content": "How is the weather in Seattle?"},
]
```

Tool schema là một **list** vì thực tế có nhiều tool. Vòng lặp duyệt qua các hàm, gọi `to_schema` và gom vào list, rồi `json.dumps` thành chuỗi. (Màn hình lúc đầu ghi `json.dumps([tool_schema])` khi `tool_schema` còn là một dict. Sau khi đổi sang list thì bỏ cặp ngoặc vuông.)

### Model nhỏ bắt đầu hỏng

```python
# MODEL = "gemma3:1b"
MODEL = "llama3.2:3b"
# MODEL = "llama2:7b"
raw2 = client.chat.completions.create(
    model=MODEL,
    messages=messages,
    temperature=0.1,
)
print(raw2.choices[0].message.content)
```

| Model | Câu hỏi | Kết quả |
|---|---|---|
| `gemma3:1b` | How is the weather in Seattle? | **Sai**: chép lại cả schema (`type object`, `properties`…) vào `args`, không parse được. Hạ temperature cũng không đỡ. |
| `llama3.2:3b` | How is the weather in Seattle? | Đúng tên hàm và `city: Seattle`, phần `unit` chưa chuẩn. Tốt hơn nhiều. |
| `llama2:7b` | How is the weather in Seattle? | Đúng. Llama 2 cũ hơn nhưng có số tham số gấp khoảng hai lần. |
| `llama3.2:3b` | Is Boston warmer today or Seattle? | Sinh ra **hai** tool call (Boston và Seattle), `unit` vẫn chưa chuẩn. |
| `llama2:7b` | Is Boston warmer today or Seattle? | Quay về định dạng cũ, sai. |

![Llama 3.2 3B sinh hai TOOL_CALL cho câu hỏi so sánh](tai-lieu/03-2-project-agent-hoi-web/slides/13-45m52s.jpg)

Lý do Gemma3 1B hỏng: model chỉ có 1 tỷ tham số và không được huấn luyện cho tool calling, nên dễ rối và sinh output không parse được. Thêm hàm thì còn hỏng nhiều hơn.

> **Ý chính của giảng viên:** số tham số rất quan trọng. Thực tế hiếm khi dùng model 1B hay 3B cho agent. Chúng ổn cho hội thoại thường ngày, nhưng khi xây hệ agent nâng cao thì nên vượt xa 1B. Giảng viên cũng khuyên thử **họ model Qwen**, hoạt động khá tốt và ổn định cho tool calling.

### Phần còn thiếu: vòng lặp

Đến đây mới có tool call. Một agent còn phải parse nó, chạy hàm, **đưa output trở lại LLM** (thêm vào context), rồi để LLM sinh tiếp. Với câu hỏi Boston/Seattle, sau khi có hai kết quả thì gửi lại để LLM trả lời bên nào ấm hơn. Giai đoạn 1 không viết phần này vì phần parse đã làm rồi, phần còn lại chỉ là một vòng lặp, và thực tế sẽ dùng thư viện đáng tin cậy hơn. Trong phần hỏi đáp (phút 93), giảng viên ghi pseudocode vòng lặp ngay dưới cell này:

![Pseudocode vòng lặp agent, viết trong phần hỏi đáp](tai-lieu/03-2-project-agent-hoi-web/slides/14-93m12s.jpg)

```python
# for i in range(K):
#     thought, action = llm.invoke(context)
#     observation = run_functions(action)
#     context = context + observation
```

Vòng lặp dừng khi đạt số lần lặp tối đa hoặc khi LLM xuất ra *final answer*. Nếu có nhiều action thì chạy lần lượt từng cái.

---

## 5. LangChain cho tool calling: agent ReAct

Giai đoạn 2: chuyển sang LangChain. Không cần tự dựng `TOOLS_SPEC`, không cần tự viết `to_schema`, cũng không cần tự parse output. Chỉ cần viết hàm. Notebook dùng **ReAct agent** (Reasoning + Acting): xen kẽ bước suy luận và bước dùng tool. Xem lại lý thuyết ở [Mức 4: Multi-step agents](03-1-ly-thuyet-agent.md#8-mức-4-multi-step-agents).

### Đăng ký tool bằng `@tool`

![get_current_weather đã có type hint và docstring](tai-lieu/03-2-project-agent-hoi-web/slides/15-50m00s.jpg)

Đăng ký một hàm làm tool rất đơn giản: import `tool` từ `langchain.tools` và đặt decorator `@tool` trước hàm. LangChain sẽ thêm hàm vào danh sách tool, trích các thông tin cần thiết và đưa vào tool schema. Đây là một cách, còn có các cách khác.

![Thử @tool trực tiếp lên hàm hai tham số](tai-lieu/03-2-project-agent-hoi-web/slides/16-57m28s.jpg)

Giảng viên báo trước cách đầu sẽ hỏng: `get_current_weather` có **hai** tham số.

### Tạo agent

![Danh sách AgentType trong tài liệu LangChain](tai-lieu/03-2-project-agent-hoi-web/slides/17-55m04s.jpg)

`initialize_agent` nhận tool, LLM và kiểu agent. Trang tài liệu `AgentType` liệt kê nhiều kiểu: `ZERO_SHOT_REACT_DESCRIPTION` (zero-shot, suy luận trước khi hành động, hiểu tool qua mô tả), `REACT_DOCSTORE` (có document store để tra cứu), `SELF_ASK_WITH_SEARCH` (tách câu hỏi phức tạp thành các câu hỏi đơn giản rồi dùng search)… Trang này có ghi chú rằng các API này đã deprecated. Bản mới hơn có `create_react_agent` (giảng viên nói "create agent"), chữ ký khác nhưng bên dưới vẫn như nhau, không đổi gì về mặt kiến thức.

![Agent ReAct với Gemma3 1B, gọi invoke sai cú pháp](tai-lieu/03-2-project-agent-hoi-web/slides/18-60m24s.jpg)

```python
from langchain_community.chat_models import ChatOllama
from langchain.agents import initialize_agent, Tool, AgentType

MODEL = "gemma3:1b"
llm = ChatOllama(model=MODEL, temperature=0.1)
tools = [get_weather]

# agent = loop over llm
agent = initialize_agent(
    tools,
    llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
)
agent.invoke({"input": "Do I need an umbrella in Seattle today?"})
```

`tools` chỉ là một list hàm, `llm` là một object `ChatOllama`. Đến lúc này mới chỉ tạo instance. Agent, nói đơn giản, chỉ là **vòng lặp quanh LLM**: nhận LLM và tool, lặp một số lần. `verbose=True` để thấy vòng lặp diễn ra thế nào.

### Chuỗi lỗi và cách sửa

1. **Tool nhận nhiều tham số:** `initialize_agent` báo lỗi vì kiểu agent này mong mỗi tool nhận **một** tham số. Cách sửa là viết **hàm bọc** `get_weather(city)` gọi `get_current_weather(city)` với `unit` mặc định, và đăng ký hàm bọc làm tool.
2. **Thiếu docstring:** LangChain báo tool phải có docstring. Đây đúng là quy ước chuẩn hoá đã nói ở trên. Hàm bên trong không đăng ký làm tool thì không cần docstring. LangChain chỉ thấy `get_weather`, miễn nó có type hint và docstring.
3. **Quên đổi danh sách tool:** vẫn để `tools = [get_current_weather]`, đổi thành `[get_weather]` thì hết lỗi.
4. **`agent.invoke("input": ...)`:** lỗi cú pháp, phải truyền một dict `{"input": ...}`.

Bản cuối của cell tool:

![Bản cuối: hàm bọc get_weather được đăng ký bằng @tool](tai-lieu/03-2-project-agent-hoi-web/slides/23-102m08s.jpg)

```python
from langchain.tools import tool

def get_current_weather(city: str, unit: str = "celsius") -> str:
    return f"It is 23°{unit[0].upper()} and sunny in {city}."

@tool
def get_weather(city: str) -> str:
    """Return the current weather as a human-readable sentence."""
    return get_current_weather(city)
```

In `agent` ra thì thấy một object `AgentExecutor` với **prompt template có sẵn**: "Answer the following questions as best you can. You have access to the following tools: …". Ta không hề đụng đến system prompt, mọi thứ đã được tự động hoá đúng như những gì đã tự làm ở giai đoạn 1.

### Chọn model cho agent

![Lỗi output parsing với Gemma3 1B](tai-lieu/03-2-project-agent-hoi-web/slides/19-60m56s.jpg)

- **`gemma3:1b`:** `ValueError: An output parsing error occurred`. Output của model không theo đúng định dạng mà parser của LangChain (`MRKLOutputParser`) cần.
- **`llama3.2:3b`:** có tiến bộ. Model nghĩ đúng hướng, nhưng viết action thành `get_weather(city: "Seattle")` thay vì tên tool rồi `Action Input` riêng. Agent báo "is not a valid tool" và lặp lại.
- **`llama2:7b`:** cũng không ổn.
- **`gemma3` (tag `latest`, bản lớn hơn, 3.3 GB):** chạy được.

![Llama 3.2 3B lặp lại vì action sai định dạng](tai-lieu/03-2-project-agent-hoi-web/slides/20-63m36s.jpg)

![Gemma3 bản lớn hoàn thành vòng ReAct](tai-lieu/03-2-project-agent-hoi-web/slides/21-64m56s.jpg)

```text
> Entering new AgentExecutor chain...
I need to find out the weather in Seattle to determine if I need an umbrella.
Action: get_weather
Action Input: city=Seattle
Observation: It is 23°C and sunny in city=Seattle.
Thought: I now know the weather in Seattle is sunny, so I don't need an umbrella.
Final Answer: No, you don't need an umbrella in Seattle today.
> Finished chain.
```

Đây chính là ReAct: model sinh **Thought**, rồi **Action**. Lúc đó agent dừng tương tác với LLM, parse action, gửi sang hàm, nhận kết quả. Kết quả được đặt sau `Observation:` và đưa vào context để gửi lại LLM, rồi LLM sinh Thought tiếp theo.

(Ghi chú của người biên soạn: theo thư viện Ollama, tag `gemma3:latest` là bản 4B. Giảng viên chỉ nói đây là bản lớn hơn mặc định.)

> **Ý chính của giảng viên:** mỗi framework đòi một định dạng output nhất định từ LLM. LangChain luôn tìm `Final Answer:`, và cũng cần `Action:` theo đúng mẫu. Nếu LLM không theo, agent có thể lỗi parsing, lặp mãi, hoặc cho câu trả lời sai. Trang thư viện của Ollama có bộ lọc **Tools** để xem model nào được huấn luyện cho tool calling. Llama 3.2 có trong danh sách nhưng vẫn hỏng, vì kích thước.

Câu hỏi phức tạp hơn: "Is boston warmer today or bay area?" Vì hàm luôn trả 23°C, đáp án đúng phải là bằng nhau:

![Agent gọi tool hai lần và kết luận hai nơi bằng nhau](tai-lieu/03-2-project-agent-hoi-web/slides/22-91m20s.jpg)

Agent gọi `get_weather` cho Boston rồi cho Bay Area, và trả lời "They are the same." Đúng.

### Tool cần nhiều tham số thì sao?

Trong lúc chờ UI chạy (phút 85–88), giảng viên giải thích cách "lách" giới hạn một tham số:

![Hàm bọc nhận một chuỗi query rồi tự parse](tai-lieu/03-2-project-agent-hoi-web/slides/24-87m20s.jpg)

```python
@tool
def get_weather(query: str) -> str:
    # parse and extract correct args from query to send to get_current_weather
    """Return the current weather as a human-readable sentence."""
    return get_current_weather(city)   # sau khi parse ra city và unit
```

Cho hàm bọc nhận một chuỗi `query` theo định dạng cố định, ví dụ `"Boston, Celsius"`. Trong hàm, tự parse chuỗi đó ra `city` và `unit` rồi truyền cho `get_current_weather`. Quan trọng là **docstring phải nói rõ định dạng** mà query cần theo, phần còn lại LangChain lo. (Màn hình chỉ có dòng chú thích, chưa có code parse.)

---

## 6. Perplexity-style web search

![Phần 5 của notebook: Perplexity-Style Web Search](tai-lieu/03-2-project-agent-hoi-web/slides/25-69m12s.jpg)

Đến giờ tool vẫn là hàm giả. Giờ thêm một tool tìm kiếm web thật. Mục tiêu không phải làm giống Perplexity (vốn phức tạp hơn nhiều), mà để thấy thêm tool web search vào những gì đã có dễ thế nào: người dùng đặt câu hỏi, agent tương tác với LLM và tool web search, LLM quyết định tìm gì, agent điều phối việc tìm, đưa kết quả vào khung ReAct, cho đến khi LLM đủ tự tin để trả lời.

### Tool `web_search` dùng DDGS

![search_web dùng DDGS và hàm bọc web_search](tai-lieu/03-2-project-agent-hoi-web/slides/26-131m36s.jpg)

```python
from ddgs import DDGS
from langchain.tools import tool

def search_web(query: str, max_results: int = 10) -> str:
    """Return the top `max_results` web results for `query` as a single formatted string. Uses DuckDuckGo's API."""
    result = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            result.append(f"- {r['title']} - {r['href']}")
    return "\n".join(result)

@tool
def web_search(query: str) -> str:
    """Search the web for `query` and return concise results."""
    return search_web(query)
```

- Cách dùng DDGS chỉ cần tra tài liệu, không liên quan đến AI. Hàm trả về top 10 kết quả (tiêu đề và link) gộp thành một chuỗi.
- `search_web` có hai tham số nên lại cần hàm bọc `web_search` một tham số để đăng ký với LangChain.
- Lần chạy đầu bị lỗi `result is not defined` do đặt tên biến không khớp, sửa lại thì chạy.

### Agent tìm kiếm web

![Khởi tạo agent với tool web_search](tai-lieu/03-2-project-agent-hoi-web/slides/27-171m12s.jpg)

```python
from langchain.agents import initialize_agent, AgentType
from langchain.llms import OpenAI   # không dùng tới, chỉ để sẵn nếu muốn đổi thư viện

MODEL = "gemma3"
llm = ChatOllama(model=MODEL, temperature=0.1)
tools = [web_search]
agent = initialize_agent(
    tools, llm, agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=True
)

agent.invoke({"input": "Is boston warmer today or bay area?"})
```

- Dùng `gemma3` bản lớn vì các model nhỏ hơn sẽ lỗi parsing.
- **Temperature:** với hệ thống cần dựa vào dữ kiện (lấy kết quả tìm kiếm thật rồi trả lời) thì nên để thấp cho chắc chắn. Với brainstorm hay viết sáng tạo thì có thể thử cao hơn, nhưng chấp nhận output bất thường.
- Lần này agent **không** có `get_weather`, chỉ có `web_search`.

![Vòng ReAct với kết quả tìm kiếm thật](tai-lieu/03-2-project-agent-hoi-web/slides/28-168m08s.jpg)

Agent tìm "current temperature boston", nhận 10 kết quả (AccuWeather, Weather Underground, National Weather Service…) làm Observation, rồi nghĩ: "I now have the current temperature for Boston from multiple sources. I need to find the current temperature for the Bay Area." Nó tìm tiếp "current temperature bay area", rồi kết luận "Boston (around 78°F) and San Francisco (around 68°F)", **Final Answer: Boston is warmer today.**

Trước khi chạy, giảng viên vừa tra thấy Boston hôm đó khoảng 57°F, nên con số 78°F trong câu trả lời không đáng tin, dù kết luận có thể đúng hay sai tuỳ nguồn. Theo giảng viên, code không sai: vấn đề là các nguồn tìm được không cung cấp đúng ngữ cảnh. Ví dụ có link là dự báo 7 ngày, trong khi câu hỏi về hôm nay.

> **Ý chính của giảng viên:** đây là lý do **context engineering** ngày càng quan trọng. Khác biệt giữa project này và một hệ thống như Perplexity là họ thêm nhiều thành phần để kiểm chứng kết quả có đúng và liên quan không. Model lớn hơn cũng sẽ tự nhận ra nguồn nào ít liên quan.

---

## 7. UI tối giản: FastAPI và React

Giảng viên luôn để UI ở cuối: nó không tốn nhiều thời gian, code không phải production-ready, chỉ để xem hệ thống trông thế nào trên giao diện thật. Lần này dùng **FastAPI + React** thay vì Streamlit như Project 2, để mọi người làm quen với nhiều cách tổ chức project khác nhau.

### Backend `app.py`

![backend/app.py: agent, FastAPI, CORS và endpoint /ask](tai-lieu/03-2-project-agent-hoi-web/slides/29-81m52s.jpg)

```python
agent = initialize_agent(
    # ... tools, llm (phần này bị khuất trên màn hình)
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
)
# ------------------------------- FASTAPI -------------------------------

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class AskRequest(BaseModel):
    question: str

@app.post("/ask")
async def ask(req: AskRequest):
    """Proxy the question to the LangChain agent and return its answer."""
    result = agent.invoke({"input": req.question})
    return {"answer": result["output"]}
```

- Mọi thứ nằm trong một file `app.py`: hàm `search_web`, tool `web_search`, LLM (dùng `llama3` bản latest, mạnh hơn) và agent. Dòng `return` cuối chỉ thấy một phần trên màn hình.
- Giảng viên gợi ý tự viết thêm tool, thêm vào danh sách và xem chất lượng có cải thiện không.
- **FastAPI** rất tốt cho prototype và chạy cục bộ, là một lựa chọn khác ngoài Streamlit. Giảng viên có thấy công ty dùng FastAPI cho production nhưng không dám khuyên, chỉ chia sẻ những gì quan sát được.

### Chạy UI

![Hướng dẫn chạy UI trong notebook](tai-lieu/03-2-project-agent-hoi-web/slides/30-82m40s.jpg)

```bash
# Terminal 1
ollama serve

# Terminal 2
cd frontend && npm install
cd ../backend && uvicorn app:app --reload --port 8000

# Terminal 3
cd frontend && npm run dev
# mở http://localhost:5173/
```

Bản hướng dẫn phát hành ban đầu có một lỗi: bảo chạy `uvicorn` trong thư mục **frontend**, trong khi `app.py` nằm ở **backend** (frontend chỉ có các file Node). Giảng viên đã sửa và xin lỗi.

![Câu trả lời cho câu hỏi về sự kiện thể thao ở Boston](tai-lieu/03-2-project-agent-hoi-web/slides/31-89m28s.jpg)

Hỏi "What are the sport events this weekend in Boston?". Hệ thống chạy chậm vì mọi thứ chạy cục bộ, không có GPU. Perplexity dùng nhiều máy và GPU mạnh hơn nên nhanh hơn nhiều. Trong lúc chờ, terminal Ollama liên tục nhận request, terminal backend in ra vòng Thought → Action → Observation. Kết quả: các trận Boston Red Sox ở Fenway Park, có thể có bóng rổ, bóng bầu dục, khúc côn cầu; agent cũng ghi chú rằng kết quả tìm kiếm không cho thấy sự kiện cụ thể nào khác và gợi ý xem các link.

![Phần tổng kết của notebook](tai-lieu/03-2-project-agent-hoi-web/slides/32-83m20s.jpg)

Tổng kết của notebook: đã xây một **web-enabled agent** theo chuỗi tool calling → JSON schema → LangChain ReAct → web search → UI đơn giản. Có thể thử thêm tool (tin tức, tài chính), thử nhiều tool, nhiều model, và đo độ chính xác so với hallucination. Giảng viên kỳ vọng các project sẽ ngày càng dễ hơn, vì phần nền (Ollama, framework) đã có. Từ giờ trọng tâm là hiểu cách deep research hoạt động, còn code chỉ là ghép các mảnh lại.

---

## 8. Hỏi đáp

### Vòng lặp nằm ở đâu?

Agent multi-step về bản chất là **một vòng lặp**. Trong ReAct, mỗi lượt có **Thought** (LLM suy nghĩ về câu hỏi), **Action** (nếu cần gọi tool), rồi mọi thứ tạm dừng để phần mềm gửi yêu cầu sang tool và lấy kết quả, gọi là **Observation**. Phần mềm đưa Observation vào context và gửi toàn bộ lại cho LLM. LangChain lo vòng lặp này bên trong (xem pseudocode ở [mục 4](#phần-còn-thiếu-vòng-lặp)).

Khi dùng LangChain, ta **không** viết system prompt kiểu `TOOL_CALL` nữa: kiểu agent `ZERO_SHOT_REACT_DESCRIPTION` có system prompt cố định viết sẵn bên trong, in `agent` ra là thấy. Định dạng `TOOL_CALL` ở giai đoạn 1 là do chính system prompt của ta quy định. Nó quan trọng vì khi tự làm từ đầu, ta phải dừng việc sinh token ngay khi gặp `TOOL_CALL`, trích tham số, gọi tool. Vì vậy cần một cấu trúc rất cụ thể, và LLM phải đủ mạnh để theo được.

Giai đoạn 1 để hiểu rằng LangChain "không làm phép màu": nó cũng duyệt danh sách hàm, trích mô tả để dựng system prompt (giống `to_schema`), rồi chạy vòng ReAct khi sinh câu trả lời.

### MCP server có hàng nghìn method thì có phải đọc hết tài liệu?

![servers.json: giới thiệu MCP server cho LLM](tai-lieu/03-2-project-agent-hoi-web/slides/33-99m28s.jpg)

Dù dùng MCP thì cuối cùng vẫn có file `servers.json`, và luôn phải có cách cho LLM biết có những hàm nào, mô tả ra sao. Không có thì LLM phải đoán từ tên. Nhưng tuỳ vai trò:

- **Người dùng AI:** vào trang MCP server, xem cần thêm gì vào file JSON, thêm vào là xong. MCP client tự lo phần còn lại. Đó là sức mạnh của MCP.
- **Người xây AI:** nếu tự làm tool thì phải tự viết mô tả. Nếu dùng MCP server có sẵn nhưng cần tuỳ biến thì phải vào code sửa.

![README của một Slack MCP server](tai-lieu/03-2-project-agent-hoi-web/slides/34-99m52s.jpg)

Giảng viên mở ví dụ một Slack MCP server trên GitHub, có bảng biến môi trường cấu hình. Xem thêm phần MCP ở [bài giảng tuần 3](03-1-ly-thuyet-agent.md#mcp-model-context-protocol).

### Đăng ký MCP server làm tool thế nào? Server đổi tool thì sao?

Thường giống nhau, tuỳ client host. Anthropic có hướng dẫn nhanh để cài MCP cho Claude client. Nếu server thay đổi **tương thích ngược** thì không sao. Nếu đổi chữ ký hay tham số đầu vào thì hệ thống sẽ hỏng vì không gửi request thành công được nữa.

### Công ty có tự viết vòng lặp agent không?

Các **lab tiên tiến** gần như chắc chắn có cài đặt riêng, dùng kỹ thuật chưa công bố, thậm chí không theo ReAct: họ thêm compute lúc inference và thêm verifier để liên tục sửa lỗi. **Startup** làm ứng dụng trên nền có sẵn thì phần lớn dùng thư viện như LangChain. Nếu chỉ thu thập thông tin từ web, nén lại và trả lời thì không có lý do để tự viết. Nếu use case rất đặc thù (như hỏi đáp y khoa) cần nhiều tuỳ biến thì nhiều khả năng sẽ tự làm.

### Gửi prompt tới nhiều model rồi chọn câu trả lời tốt nhất?

![Tìm "monte carlo tree search for inference time scaling"](tai-lieu/03-2-project-agent-hoi-web/slides/35-110m00s.jpg)

Làm được. Đó là một cách đơn giản để tăng **ngân sách compute lúc inference**: gửi tới nhiều model, giữ câu trả lời tốt nhất, bỏ phần còn lại. Có những kỹ thuật thông minh hơn, đều nằm trong guided learning mới (reasoning và thinking model), tập trung vào các kỹ thuật đã được chứng minh hiệu quả ở quy mô lớn, cả lúc training lẫn inference. Giảng viên nhắc đến hướng **Monte Carlo tree search** cho inference-time scaling.

### LangGraph khác LangChain thế nào?

![LangGraph FAQs](tai-lieu/03-2-project-agent-hoi-web/slides/36-114m08s.jpg)

Khoá học không dạy LangGraph. Giảng viên trả lời trước theo hiểu biết của mình (LangGraph hợp với người ít code, xây agent qua giao diện; LangChain cho code và linh hoạt hơn), rồi hỏi ChatGPT để kiểm tra. Câu trả lời của ChatGPT khác: dùng LangChain cho pipeline tuyến tính hoặc rẽ nhánh nhẹ, dùng LangGraph khi cần agent **multi-step có trạng thái**. LangChain là thư viện các khối xây dựng, LangGraph là engine thực thi đồ thị, mỗi node là một hàm. Giảng viên thừa nhận mình chưa hoàn toàn đúng và sẽ đọc thêm.

### Framework nào cho production thay cho LangChain?

Một số công ty nhỏ dùng LangChain, có thể cả trong production, nhưng có những thư viện hiệu quả hơn, được tối ưu cho production. Giảng viên đã liệt kê vài framework trong một thread trên portal và sẽ tag học viên.

### Agent có hỏi lại khi câu hỏi thiếu thông tin?

![ChatGPT trả lời "my car is not starting" mà không hỏi lại](tai-lieu/03-2-project-agent-hoi-web/slides/37-115m52s.jpg)

Giảng viên không chắc. Thử với ChatGPT ("my car is not starting", không nêu hãng xe): nó tự giả định và trả lời luôn, nên model của ta nhiều khả năng cũng vậy. Các cách để có câu hỏi follow-up:

- **Lúc huấn luyện:** dạy model trên dữ liệu có câu hỏi, câu trả lời và câu hỏi follow-up liên quan; trong reinforcement learning thì thưởng cho những lần model đưa ra câu hỏi phù hợp.
- **Thêm một model nhẹ** (Gemma3 1B, thậm chí 270M): sau khi có câu trả lời, gửi riêng cho model này để sinh một hai câu hỏi follow-up rồi nối vào output.
- Học viên gợi ý thêm ví dụ hỏi đáp vào context với chatbot chuyên một lĩnh vực. Giảng viên đồng ý đó là hướng đáng thử, vì ta có toàn quyền với phần lõi.

### API có nhiều endpoint phải gọi theo thứ tự thì LLM biết thế nào?

LLM luôn chỉ có **context** và nhiệm vụ nối thêm token vào cuối. Context gồm toàn bộ hội thoại, các tool có sẵn, các observation… và cả tài liệu về API (endpoint nào cho mục đích gì). Nếu model đủ tốt, nó biết lúc nào cần gọi tool nào với tham số gì. Nếu không đủ tốt thì như đã thấy, context càng phức tạp càng kém.

### Model đóng băng thì "suy nghĩ" kiểu gì? Phần mềm làm hết việc à?

![Sơ đồ phần mềm đứng giữa LLM và tool](tai-lieu/03-2-project-agent-hoi-web/slides/38-123m20s.jpg)

Agent chính là ô **Software** trong sơ đồ: nó đứng giữa LLM và các tool, chỉ điều phối. Nó yêu cầu LLM sinh token. Khi LLM muốn gọi tool, phần mềm tạm dừng, parse, gọi hàm, lấy kết quả, cập nhật context bằng observation rồi gửi lại. Khi LLM xuất final answer, phần mềm dừng và gửi kết quả cho người dùng.

> **Ý chính của giảng viên:** phần mềm chỉ làm việc **điều phối**, nên thường rất đơn giản. **Bộ não vẫn là LLM.** Trong project, agent, code, vòng lặp đều đúng, nhưng chỉ cần dùng model nhỏ là cả hệ thống hỏng. Mỗi khi có LLM mới tốt hơn, ô màu xanh trong sơ đồ được thay bằng thứ mạnh hơn.

### Nên dùng model nào với LangChain?

![Ollama: lọc các model hỗ trợ tools](tai-lieu/03-2-project-agent-hoi-web/slides/39-125m20s.jpg)

Kiểu agent chỉ quy định khung ReAct, được viết sẵn trong system prompt. Hành vi là của model. Trên Ollama, chọn bộ lọc **Tools** để thấy các model được huấn luyện cho tool calling (Llama 3.1 có bản 8B, 70B, 405B…). Lời khuyên: chọn model lớn nhất mà máy chạy được. Trên máy giảng viên, `gemma3` latest và `llama3` latest (4.7 GB, nhiều khả năng nhiều tham số hơn) đều chạy tốt, và đều dưới 10 tỷ tham số.

### Các role system, user là gì? Có role nào khác?

![Tiktokenizer: system và user prompt được định dạng bằng token đặc biệt](tai-lieu/03-2-project-agent-hoi-web/slides/40-127m28s.jpg)

Gần như mọi chat model được huấn luyện để hiểu **system prompt** và **user prompt**, một số còn có developer prompt. **Assistant** là câu trả lời của model, dùng để giữ lịch sử hội thoại. Trên Tiktokenizer (chọn `gpt-4-1106-preview`), system "You are a helpful assistant" và user "what is your name?" được chuyển thành chuỗi có token đặc biệt `<|im_start|>system<|im_sep|>…<|im_end|>`. Model không nhìn thấy list `messages`, nó thấy chuỗi đã định dạng này, và vì được huấn luyện trên dữ liệu như vậy nên phân biệt được từng phần.

System prompt thường **tĩnh**, user prompt là yêu cầu mới nhất. Có thể đổi system prompt mỗi lượt nếu cần, nhưng không khuyến khích. Hãy coi nó là ngữ cảnh bổ sung mà model luôn cần biết, ví dụ "your name is Gemma".

### Có hàng nghìn tool thì system prompt có quá dài?

Đúng là có trade-off: mỗi tool chiếm một phần context window. Cách làm trong production là thêm **thành phần retrieval** riêng (giống bài RAG): dựa vào câu hỏi và context hiện tại, lấy top 10–20 tool liên quan nhất và chỉ đưa những tool đó vào context của lượt đó. Bước retrieval này không làm chậm đáng kể, vì nút thắt thường vẫn là phần generation của LLM. Với LangChain, mỗi lần có danh sách tool mới thì khởi tạo lại agent (giữ context riêng), hoặc dùng cơ chế cập nhật tool động nếu thư viện hỗ trợ.

Học viên hỏi có nên tách spec theo từng tool (weather, traffic, event) không. Tổ chức thế nào cũng được, cuối cùng tất cả phải thành **một chuỗi** đưa vào context window.

### Streaming token hoạt động thế nào?

Đơn giản nhất là sinh xong hết rồi mới hiện. Streaming (như ChatGPT) là hiện từng token ngay khi model sinh ra, với điều kiện không phải thinking model. Đây là chuyện UI, không đổi logic. Giảng viên đoán ChatGPT hiện từng token từ đầu vì model vốn sinh từng token một, và trông thú vị.

### Làm sao giảm độ trễ (10 giây trở lên)?

Chậm vì máy giảng viên không có GPU. Chuyển sang GPU như H100 sẽ nhanh hơn rất nhiều (có thể thử model nhỏ trên Google Colab để thấy). Khi có nhiều request thì cần thêm GPU và một load balancer để phân phối. Agent và thinking model vốn chậm hơn vì có vòng lặp: deep research có thể mất 20 phút trở lên, nút thắt là việc qua lại giữa tìm kiếm web, thu kết quả, gửi cho LLM và LLM suy nghĩ.

### Có cache context không?

![vLLM: Automatic Prefix Caching](tai-lieu/03-2-project-agent-hoi-web/slides/41-141m12s.jpg)

Hệ thống production gần như luôn có caching. Hệ thống giữ cache các context hay gặp. Nếu một phần context đã thấy trước đó thì không phải tính lại key, value, mà lấy từ cache, nên nhanh hơn. Dùng API cũng rẻ hơn vì phần được cache tính giá thấp hơn. Để hiểu cách hệ thống nhận ra phần trùng, giảng viên gợi ý đọc trang **vLLM Automatic Prefix Caching**: vLLM băm mỗi block KV cache theo token trong block và token của phần prefix trước nó.

### Agent đã được dùng thực tế ở đâu?

Giảng viên không chắc về ứng dụng phân tích dữ liệu. Ví dụ rõ ràng: **deep research** (Anthropic, OpenAI, Google, Grok đều có), về bản chất là hệ multi-agent; **agent mode** kết hợp deep research với GUI; các trợ lý lên kế hoạch du lịch. NotebookLM thì giảng viên không chắc có dùng agent không.

### Vì sao MCP giảm từ N×M xuống N+M?

![After MCP: M + N integrations](tai-lieu/03-2-project-agent-hoi-web/slides/42-144m48s.jpg)

Học viên thắc mắc: mỗi công ty vẫn phải viết MCP client, sao không vẫn là N×M? Giải thích:

- **Trước MCP:** mỗi công ty muốn dùng Slack phải tự viết hàm gọi Slack API. Một Slack đã có N tích hợp khác nhau, nhân với M dịch vụ.
- **Sau MCP:** mỗi dịch vụ viết MCP server **một lần** (M phần việc), mỗi công ty viết **một** MCP client (N phần việc). Một client kết nối được với nhiều server. Tổng cộng là M + N.

MCP server thay cho API, và quan trọng hơn là **chuẩn hoá** cách tương tác. MCP không hoàn hảo: nó thêm khái niệm (client, server, host) và có overhead, nhưng nhìn chung lợi nhiều hơn hại.

![langchain-mcp-adapters: load_mcp_tools rồi create_react_agent](tai-lieu/03-2-project-agent-hoi-web/slides/43-151m20s.jpg)

Vì sao project không có phần MCP? Vì một khi hiểu khái niệm thì phần còn lại chỉ là cú pháp, và thay đổi liên tục. Với LangChain, dùng thư viện `langchain-mcp-adapters`:

```python
# Create server parameters for stdio connection
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent

server_params = StdioServerParameters(
    command="python",
    # Make sure to update to the full absolute path to your math_server.py file
    args=["/path/to/math_server.py"],
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        # Initialize the connection
        await session.initialize()

        # Get tools
        tools = await load_mcp_tools(session)

        # Create and run the agent
        agent = create_react_agent("openai:gpt-4.1", tools)
        agent_response = await agent.ainvoke({"messages": "what's (3 + 5) x 12?"})
```

Chỉ cần `load_mcp_tools` rồi tạo ReAct agent như trước với các tool đó.

### LangChain và Ollama có giống nhau không?

Không. **Ollama** chỉ là framework mã nguồn mở để tải và gọi LLM, nó không biết gì về ReAct. **LangChain** cung cấp các khả năng agentic phổ biến (ReAct, tool, memory…) cho cả hệ sinh thái agent.

### Định nghĩa agent và ai chọn tool?

Agent là **một LLM được đặt trong vòng lặp, có quyền dùng tool và có thể có memory** (hội thoại cũ, dữ liệu từ hệ retrieval…). Việc chọn tool đến từ "bộ não" của LLM: mọi thứ được đưa vào context, LLM xử lý tất cả token và quyết định tool nào trong context là ứng viên tốt. Ta thêm giá trị bằng cách quản lý lịch sử hội thoại: bắt đầu bằng system prompt, tool spec, câu hỏi, rồi mỗi lần LLM xuất gì thì nối vào lịch sử, và lịch sử luôn được gửi kèm mỗi request. Về API, chuẩn phổ biến là OpenAI chat completions. Tự viết API riêng cũng được nếu use case đặc thù, nhưng phải tự lo hạ tầng.

### Đánh giá hệ thống nhiều bước thế nào?

Học viên ví dụ một hệ lập kế hoạch học tập (nhận điểm các môn và mục tiêu, phân tích điểm mạnh yếu, lập kế hoạch). Giảng viên thừa nhận rất khó, có nhiều paper về việc vì sao đánh giá agent và multi-agent khó. Không biết lỗi do LLM chọn tool kém, không đủ mạnh, kém với context dài, không theo chỉ dẫn hay không an toàn. Một quyết định gọi tool sai sẽ **tích luỹ lỗi** qua các vòng sau, vì mọi thứ quay lại context window. Chưa có kết luận về cách đánh giá có hệ thống. Cách tốt nhất hiện nay là **đánh giá riêng từng năng lực** của LLM: chọn tool, suy luận, an toàn, nhớ lại từ context. Xem thêm phần đánh giá agent ở [bài giảng tuần 3](03-1-ly-thuyet-agent.md#10-đánh-giá-agent-và-các-framework).

### Context window là gì?

Khi huấn luyện, model được train trên chuỗi có độ dài cố định, ví dụ 4.096 token. Đó là context length hay context window: model xử lý hiệu quả input dài tối đa chừng đó. Nhiều model hiện nay train ở khoảng 100.000 token. System prompt, câu hỏi, tool spec, lịch sử chat, và cả các chunk truy hồi được trong RAG (tham số k), tất cả gộp lại thành context đưa vào LLM.

### Ưu tiên nguồn đáng tin (như AccuWeather) thế nào?

Câu thứ hai của học viên hiểu đúng: việc chọn tool dựa trên phân phối xác suất của token tiếp theo; khi model thấy đến lúc gọi tool thì token đó có xác suất cao. Về ưu tiên nguồn, giảng viên chưa gặp use case này, chỉ chia sẻ suy nghĩ cá nhân:

- Ghi trong system prompt bằng tiếng Anh thông thường những nguồn nên ưu tiên.
- Trước khi đưa observation vào context, gửi riêng phần đó cho một **LLM nhẹ** với system prompt phù hợp để **xếp hạng lại** theo tiêu chí của mình, chỉ giữ top 2–3 kết quả.

Với vai trò developer thì hoàn toàn chen vào được giữa vòng lặp, vì lúc đó tương tác với LLM đang tạm dừng và kết quả DDGS đang trong tay mình.

### Lỗi "Invalid Format: Missing 'Action Input:' after 'Action:'"

Học viên gặp lỗi này khi dùng Gemma3 1B. Giảng viên đoán là do model. Lời khuyên: đổi sang model mạnh hơn về tool calling; chạy thử lời giải đã phát hành để so sánh; và đăng câu hỏi lên portal để người khác cùng hỗ trợ.

### Dữ liệu lai (hoá đơn PDF có bảng và mô tả): embed gì, route thế nào?

- **Embed gì:** embed những gì muốn ảnh hưởng đến retrieval. Nếu chỉ phần mô tả, ghi chú là trọng tâm thì chỉ embed phần đó (số liệu đã có tool database lo). Embed khối lớn thì mất độ chi tiết. Không có đáp án duy nhất, phải thử nghiệm, vì vậy cần một **hệ thống eval** tốt trước. Nhiều công ty giờ xây framework đánh giá trước rồi mới thử các cấu hình.
- **Route câu hỏi:** mô tả trong system prompt khi nào gửi tới tool nào và để LLM quyết định, hoặc thêm một bước riêng với LLM nhẹ làm **router**. Project 5 có làm một router tương tự.

### Tool do nhiều team quản lý, thay đổi riêng rẽ thì sao? Viết unit test thế nào?

Khi tool thay đổi, phải cập nhật agent: cập nhật nếu LangChain cho phép, hoặc khởi tạo lại agent với tool mới. Bên dưới không có gì khác: chỉ là cập nhật system prompt chứa spec của tool. Unit test cho ứng dụng AI là một mô thức khác với kỹ thuật phần mềm truyền thống, ví dụ một test kiểm tra prompt không vượt context window của LLM. Giảng viên hứa tìm và chia sẻ bài viết về chủ đề này.

---

## 9. Tóm tắt nhanh

- **Project 3** xây một Ask-the-Web agent kiểu Perplexity đơn giản, chạy cục bộ với môi trường conda `web_agent` (LangChain 0.3.x cố định, `ddgs`, `openai`, FastAPI) và Ollama.
- **Agent = LLM + vòng lặp + tập hàm** (thêm memory là lịch sử hội thoại). Bộ não là LLM, phần mềm chỉ điều phối.
- **Tool calling từ đầu:** viết hàm → system prompt quy định định dạng `TOOL_CALL:{"name": ..., "args": {...}}` + `TOOLS_SPEC` → gọi `client.chat.completions.create` qua endpoint OpenAI của Ollama (`http://localhost:11434/v1`) → parse bằng regex, `json.loads`, gọi `globals()[fn_name](**args)`.
- **Chuẩn hoá:** quy ước type hint và docstring, `to_schema(fn)` dùng `inspect.signature` để sinh schema (name, description, parameters, required) cho mọi hàm, gửi `json.dumps(list_schema)` trong system message.
- **Kích thước model quyết định:** Gemma3 1B làm được ví dụ đơn giản nhưng hỏng khi schema phức tạp hơn; Llama 3.2 3B tốt hơn và gọi được hai tool; với agent LangChain cần `gemma3` bản lớn hơn hoặc `llama3`. Nên thử họ Qwen và lọc model có nhãn **Tools** trên Ollama.
- **LangChain:** `@tool` + `ChatOllama` + `initialize_agent(tools, llm, agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=True)` + `agent.invoke({"input": ...})`. Tool phải nhận một tham số và có docstring, nên dùng hàm bọc (`get_weather`, `web_search`). LangChain tự dựng system prompt ReAct và tìm `Action:`, `Final Answer:`; model yếu sẽ gây lỗi output parsing.
- **Web search:** `DDGS().text(query, max_results=10)` trả tiêu đề và link. Agent tìm, quan sát, tìm tiếp rồi trả lời, nhưng chất lượng phụ thuộc vào nguồn: context engineering và bước kiểm chứng là điều làm nên khác biệt của Perplexity.
- **UI:** backend FastAPI (`POST /ask` gọi `agent.invoke`, CORS cho `localhost:5173`) chạy bằng `uvicorn app:app --reload --port 8000` trong thư mục `backend`, frontend React chạy bằng `npm run dev`.
- **Hỏi đáp:** MCP giảm tích hợp từ N×M xuống N+M nhờ chuẩn hoá; nhiều tool thì dùng retrieval chọn top tool; production cần GPU, load balancer, prefix caching; đánh giá agent nhiều bước còn khó, nên đánh giá riêng từng năng lực của LLM.

---

[← Bài trước](03-1-ly-thuyet-agent.md) · [Mục lục](README.md) · [Bài tiếp →](04-1-ly-thuyet-reasoning-model.md)
