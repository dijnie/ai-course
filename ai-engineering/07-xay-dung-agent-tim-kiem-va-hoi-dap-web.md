# Bài 7: Xây dựng Agent tìm kiếm và hỏi đáp trên web — từ tool calling đến LangChain

[← Bài trước](06-ai-agent-workflow-tool-calling-va-mcp.md) · [Mục lục](README.md) · [Bài tiếp →](08-reasoning-model-va-inference-time-scaling.md)

Trong bài này các bạn sẽ xây một **Ask-the-Web agent**: một phiên bản rất đơn giản của Perplexity, nhận câu hỏi, tự tìm kiếm trên web và trả lời. Trọng tâm là **tool calling**. Các bạn đã gặp nó ở phần lý thuyết tuần 3 ([Week 3: Agentic Systems](06-ai-agent-workflow-tool-calling-va-mcp.md)), giờ là lúc xem nó trông thế nào trong code thật.

Bài đi theo hai giai đoạn. Ở giai đoạn đầu, các bạn tự viết tool calling từ con số không để thấy rằng nó không có gì bí ẩn. Ở giai đoạn sau, các bạn chuyển sang LangChain để khỏi phải tự lo phần định dạng, trích schema và parse output, rồi gắn thêm tool tìm kiếm web và một giao diện FastAPI + React. Mọi thứ chạy cục bộ với Ollama.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Tool calling hoạt động thế nào](#tool-calling-hoạt-động-thế-nào)
- [Bước 1: Viết tool đầu tiên](#bước-1-viết-tool-đầu-tiên)
- [Bước 2: Viết system prompt và mô tả tool](#bước-2-viết-system-prompt-và-mô-tả-tool)
- [Bước 3: Gọi LLM qua Ollama](#bước-3-gọi-llm-qua-ollama)
- [Bước 4: Parse output và gọi tool](#bước-4-parse-output-và-gọi-tool)
- [Bước 5: Chuẩn hoá tool bằng `to_schema`](#bước-5-chuẩn-hoá-tool-bằng-to_schema)
- [Bước 6: Khép vòng lặp agent](#bước-6-khép-vòng-lặp-agent)
- [Bước 7: Agent ReAct với LangChain](#bước-7-agent-react-với-langchain)
- [Bước 8: Thêm tool tìm kiếm web](#bước-8-thêm-tool-tìm-kiếm-web)
- [Bước 9: UI tối giản với FastAPI và React](#bước-9-ui-tối-giản-với-fastapi-và-react)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này các bạn sẽ:

- Hiểu vì sao tool calling hữu ích và LLM "gọi" một tool bên ngoài như thế nào.
- Tự viết một vòng tối giản để parse output của LLM và chạy một hàm Python.
- Thấy cách **function schema** (docstring và type hint) giúp mở rộng ra nhiều tool.
- Dùng **LangChain** để có sẵn function calling cùng ReAct reasoning, memory, multi-step planning.
- Kết hợp LLM với tool tìm kiếm web để làm một ask-the-web agent đơn giản, có giao diện web.

Lộ trình của notebook `ask_the_web_agent.ipynb` gồm 6 phần: chuẩn bị môi trường; viết tool đơn giản và nối với LLM; chuẩn hoá tool calling bằng `to_schema`; dùng LangChain để bổ sung tool cho LLM; xây agent tìm kiếm web kiểu Perplexity; và (tuỳ chọn) backend, frontend tối giản. Trong bài này, các phần đó được chia nhỏ thành 9 bước.

## Chuẩn bị

### File `environment.yml`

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

Hai điều cần để ý:

- `ddgs` là thư viện tìm kiếm DuckDuckGo. Hãy dùng đúng bản trong file (9.4.0), bản cũ hơn đã được thay.
- LangChain đã có **phiên bản 1.0**, nhưng project cố ý giữ bản 0.3.x. Chừng nào bản cũ còn chạy tốt, nó giúp các bạn tập trung vào nội dung chính thay vì xử lý xung đột phụ thuộc. Bản mới cũng chưa được kiểm thử kỹ với project này.

### Tạo môi trường conda và cài model qua Ollama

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

Sau đó chọn kernel `web_agent` trong VS Code (hoặc Jupyter). Project tiếp tục dùng **Ollama** vì nó rất tiện cho prototype; xem lại phần Ollama và vLLM ở [Project 2](05-xay-dung-chatbot-cham-soc-khach-hang-rag.md). `ollama pull` tải model về máy để chạy cục bộ, không cần gọi API. Notebook gợi ý bắt đầu với `gemma3:1b` vì nó nhẹ và chạy được trên hầu hết các máy, rồi thử thêm `mistral:7b`, `phi3:mini`, `llama3.2:1b` để so sánh.

> **Mẹo:** Gemma3 1B sẽ **không** chạy tốt ở các bước sau, và đó là một phần của bài học. Hãy bắt đầu với nó, quan sát nó hỏng ở đâu, rồi mới đổi sang model lớn hơn. Các bạn nên pull sẵn `llama3.2:3b`, `llama2:7b` và `gemma3` (bản `latest`) để so sánh.

## Tool calling hoạt động thế nào

LLM trả lời câu hỏi giỏi nhưng không tự truy cập được dữ liệu bên ngoài như kết quả web, API hay phép tính. Tool calling lấp khoảng trống đó: ta mô tả giao diện của từng tool trong prompt (tool làm gì, nhận tham số nào). Khi model thấy cần tool, nó sinh ra output có cấu trúc, ví dụ `TOOL_CALL: {"name": "get_current_weather", "args": {"city": "San Francisco"}}`. Code của ta phát hiện output này, chạy hàm tương ứng và đưa kết quả lại cho LLM để hội thoại tiếp tục.

Cốt lõi rất đơn giản: **một LLM, một tập hàm, và giới thiệu các hàm đó cho LLM qua system prompt**. Bản thân LLM không gọi được hàm nào, nó chỉ sinh token. Nó chỉ có thể **bày tỏ ý định** gọi tool, còn phần mềm bao quanh mới thực sự chạy hàm. Vì phần mềm phải parse output của LLM, điều quan trọng nhất là bắt LLM theo một **định dạng rất chặt**. Lệch định dạng là parse hỏng. Lý thuyết đầy đủ nằm ở mục "Mức 3: Tool calling" của [bài giảng tuần 3](06-ai-agent-workflow-tool-calling-va-mcp.md).

Mở rộng ra, một agent có tool calling chỉ là **một LLM + một vòng lặp + một tập hàm**. Vòng lặp lo phần "nhiều bước". Hệ thống nâng cao hơn có thêm memory, mà memory về cơ bản chỉ là lưu lịch sử hội thoại.

Tool calling tự viết đi qua 4 bước, tương ứng Bước 1 đến Bước 4 bên dưới:

1. Viết tool.
2. Tạo chỉ dẫn cho LLM (system prompt và mô tả tool).
3. Gọi LLM với prompt đó.
4. Parse output và gọi tool.

## Bước 1: Viết tool đầu tiên

Với tool thời tiết, các bạn có hai lựa chọn: gọi một weather API thật (ví dụ OpenWeatherMap; nhiều API cần kinh độ, vĩ độ), hoặc viết một hàm giả trả về câu cố định. Ở đây ta chọn cách thứ hai cho đơn giản, vì mục tiêu là hiểu cơ chế tool calling chứ không phải tích hợp API.

```python
# Yêu cầu: hàm tên get_current_weather, nhận city và unit (mặc định "celsius"),
# trả về một câu ngắn mô tả thời tiết.
def get_current_weather(city, unit="celsius"):
    return f"It is 23 {unit[0].upper()} and sunny in {city}"

get_current_weather("San Diego")
# 'It is 23 C and sunny in San Diego'
```

`unit[0].upper()` chỉ lấy chữ cái đầu của đơn vị (C hoặc F). Hàm luôn trả 23 độ và trời nắng, bất kể thành phố nào. Hãy nhớ chi tiết này, nó sẽ giúp các bạn kiểm tra câu trả lời của agent ở Bước 7.

## Bước 2: Viết system prompt và mô tả tool

```python
# Thử nghiệm với các system prompt và user prompt khác nhau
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

- Câu đầu của `SYSTEM_PROMPT` cho LLM biết nó có tool.
- Câu thứ hai quy định **định dạng chính xác** khi muốn gọi tool: chuỗi `TOOL_CALL:` rồi tên hàm và tham số dạng JSON. Nếu LLM làm sai phần này thì rất khó parse.
- `TOOLS_SPEC` được tách riêng khỏi system prompt: muốn thêm tool (ví dụ `web_search`) thì chỉ cần thêm vào đây, không đụng đến system prompt. Thực tế gần như luôn có nhiều hơn một tool.

## Bước 3: Gọi LLM qua Ollama

Ollama có endpoint tương thích OpenAI, nên các bạn dùng luôn client của thư viện `openai`, chỉ cần trỏ `base_url` vào server Ollama:

```python
from openai import OpenAI

client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")

# Gửi SYSTEM_PROMPT + USER_QUESTION cho model rồi in response thô
# Tham khảo: https://platform.openai.com/docs/api-reference/chat/create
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

- Định dạng `messages` (mỗi message có `role` và `content`) là chuẩn chung của các chat model. `TOOLS_SPEC` được nối vào system prompt lúc gửi đi.
- `temperature=0.1` giúp output nhất quán, đáng tin cậy, đúng thứ ta cần khi phải parse.
- `response` là một object `ChatCompletion`. Nội dung thật nằm ở `response.choices[0].message.content`.
- Mỗi lần gọi mất khoảng 1–3 giây. Terminal chạy `ollama serve` sẽ hiện request với mã 200.

Kết quả Gemma3 1B trả về:

```text
Model output:
TOOL_CALL:{"name": "get_current_weather", "args": { "city": "San Diego", "unit": "celsius" }}
```

Với LLM đây chỉ là một chuỗi token, nhưng model đã nhận ra cần tool nào, theo đúng định dạng, đúng thành phố. Các bạn có thể đổi câu hỏi sang Boston, rồi "What is the weather in Boston today in Fahrenheit?": Gemma3 1B vẫn làm đúng. Với ví dụ một tool đơn giản như thế này, model 1B là đủ.

## Bước 4: Parse output và gọi tool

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
# Với câu hỏi "What is the weather in Boston today in Fahrenheit?":
# 'It is 23 F and sunny in Boston'
```

- Regex bắt chuỗi bắt đầu bằng `TOOL_CALL:` và phần JSON phía sau. Phần này là Python thuần, không liên quan đến AI; nếu cần, các bạn tra thêm thư viện `re`.
- `match.group(1)` là chuỗi JSON. `json.loads` biến nó thành dict có `name` và `args`.
- `globals()[fn_name](**args)` tìm hàm theo tên rồi truyền dict tham số dưới dạng keyword argument.
- Nhánh `else` là đường dự phòng khi model không gọi tool.

Đây là toàn bộ cách giới thiệu một hàm cho LLM và dùng nó. Mọi thư viện, framework về sau đều làm đúng việc này, chỉ chi tiết và chắc chắn hơn.

## Bước 5: Chuẩn hoá tool bằng `to_schema`

### Quy ước: type hint và docstring

Đến giờ mọi thứ vẫn thủ công. Muốn thêm tool `web_search`, các bạn phải viết hàm mới rồi **tự tay** thêm tên, mô tả và tham số vào `TOOLS_SPEC`. Cách tốt hơn là trích tự động mọi thông tin cần thiết **chỉ từ chính hàm**. Muốn vậy phải thống nhất một quy ước: **mọi tham số có type hint** và **hàm luôn có docstring** mô tả nó làm gì. Logic của hàm không đổi, chỉ thêm thông tin:

```python
def get_current_weather(city: str, unit: str = "celsius"):
    "Getting the curernt weather for a given city."
    return f"It is 23 {unit[0].upper()} and sunny in {city}"

get_current_weather("San Diego")   # 'It is 23 C and sunny in San Diego'
```

*Lưu ý:* docstring có lỗi gõ "curernt". Nó được giữ nguyên để khớp với output schema bên dưới.

### Viết hàm `to_schema`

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

Kết quả:

```text
{'description': 'Getting the curernt weather for a given city.',
 'name': 'get_current_weather',
 'parameters': {'properties': {'city': {'description': 'Argument city',
                                        'type': 'string'},
                               'unit': {'description': 'Argument unit',
                                        'type': 'string'}},
                'required': ['city'],
                'type': 'object'}}
```

- `inspect.signature(fn)` trả về object signature chứa tên và kiểu của từng tham số. Từ đó dựng `props`: mỗi tham số có `type` và `description`.
- `name` lấy từ `fn.__name__`; `description` lấy dòng đầu của docstring (`fn.__doc__`), có xử lý trường hợp không có docstring.
- `required` là các tham số không có giá trị mặc định (`inspect._empty`), ở đây chỉ có `city`.
- Một số trường như `'type': 'object'` không thật sự cần trong bản đơn giản này. Chúng được thêm vào để cho thấy các bạn có thể đưa vào bất cứ thông tin gì, vì cuối cùng tất cả chỉ là một phần của system prompt.

`to_schema` viết một lần, chạy cho bao nhiêu hàm cũng được: nó chính là `TOOLS_SPEC` đã được tự động hoá. Ý tưởng này tương ứng với phần auto-formatting trong mục "Chuẩn hoá tool: auto-formatting và MCP" ở [bài giảng tuần 3](06-ai-agent-workflow-tool-calling-va-mcp.md).

> **Mẹo đọc code:** code trong project có hai loại. Phần thuần Python (`inspect`, regex…) các bạn chỉ cần hiểu trực giác, khi cần thì tra tài liệu thư viện. Phần liên quan đến AI (prompt, định dạng, vòng lặp) mới là phần cần hiểu sâu.

### Gửi schema cho model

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
messages
```

Tool schema là một **list** vì thực tế có nhiều tool. Vòng lặp duyệt qua các hàm, gọi `to_schema` cho từng hàm và gom vào list, rồi `json.dumps` thành chuỗi để đưa vào system message. Khi in `messages` ra, các bạn sẽ thấy schema giờ chỉ là một chuỗi JSON nằm trong system message thứ hai:

```text
[{'role': 'system',
  'content': 'You are an assistant that can call tools. When the user asks something requiring fresh data, respond **only** with a JS...
 {'role': 'system',
  'content': '[{"name": "get_current_weather", "description": "Getting the curernt weather for a given city.", "parameters": {"type": ...
 {'role': 'user', 'content': 'How is the weather in Seattle?'}]
```

### So sánh các model

Giờ các bạn gửi `messages` cho vài model khác nhau để so sánh:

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

Với câu hỏi so sánh (đổi nội dung user message thành `"Is Boston warmer today or Seattle?"`), Llama 3.2 3B trả về hai tool call trên cùng một dòng:

```text
TOOL_CALL:{"name": "get_current_weather", "args": {"city": "Boston", "unit": "F"}}; TOOL_CALL:{"name": "get_current_weather", "args": ...
```

`"unit": "F"` là lý do bảng ghi `unit` chưa chuẩn: tool spec chỉ chấp nhận `"celsius"` hoặc `"fahrenheit"`.

Gemma3 1B hỏng vì model chỉ có 1 tỷ tham số và không được huấn luyện cho tool calling, nên dễ rối khi prompt có schema phức tạp hơn và sinh output không parse được. Thêm hàm thì còn hỏng nhiều hơn.

Bài học ở đây: **số tham số rất quan trọng**. Thực tế hiếm khi dùng model 1B hay 3B cho agent. Chúng ổn cho hội thoại thường ngày, nhưng khi xây hệ agent thì nên dùng model lớn hơn nhiều. Mình khuyên các bạn thử thêm **họ model Qwen**, hoạt động khá tốt và ổn định cho tool calling.

## Bước 6: Khép vòng lặp agent

Đến đây các bạn mới có tool call. Một agent còn phải parse nó, chạy hàm, **đưa output trở lại LLM** (thêm vào context), rồi để LLM sinh tiếp. Với câu hỏi Boston/Seattle, sau khi có hai kết quả thì gửi lại để LLM trả lời bên nào ấm hơn. Phần parse các bạn đã có ở Bước 4; phần còn lại chỉ là một vòng lặp (dạng pseudocode):

```python
# for i in range(K):
#     thought, action = llm.invoke(context)
#     observation = run_functions(action)
#     context = context + observation
```

Vòng lặp dừng khi đạt số lần lặp tối đa `K` hoặc khi LLM xuất ra *final answer*. Nếu một lượt có nhiều action thì chạy lần lượt từng cái. Trong ReAct, mỗi lượt gồm **Thought** (LLM suy nghĩ về câu hỏi), **Action** (nếu cần gọi tool), rồi việc sinh token tạm dừng để phần mềm gọi tool và lấy kết quả, gọi là **Observation**. Observation được nối vào context và toàn bộ được gửi lại cho LLM.

Project không tự viết vòng lặp này, vì thực tế các bạn sẽ dùng một thư viện đáng tin cậy hơn. Đó là việc của Bước 7.

```mermaid
sequenceDiagram
    participant S as Software
    participant L as LLM
    participant A as Add.py<br/>def add(x, y):<br/>return x + y
    Note left of S: System prompt<br/>You can use a tool called add to add two<br/>numbers. It takes two inputs: number 1 and<br/>number 2. It returns their sum. Use it like this:<br/><br/>#lt;tool#gt;<br/>add(n1, n2)<br/>#lt;/tool#gt;<br/><br/>Just replace n1 and n2 with the numbers you<br/>want to add.
    Note left of S: User prompt<br/>What is 1482493 + 183753
    S->>L: system prompt + user prompt
    L->>S: The answer is<br/>#lt;tool#gt;<br/>add(1482493, 183753)<br/>#lt;/tool#gt;
    S->>A: add(1482493, 183753)
    A->>S: 1666246
    Note left of S: The answer is 1666246
```

*Agent chính là ô Software: nó đứng giữa LLM và các tool và chỉ làm việc điều phối.*

Phần mềm yêu cầu LLM sinh token. Khi LLM muốn gọi tool, phần mềm tạm dừng, parse, gọi hàm, lấy kết quả, cập nhật context bằng observation rồi gửi lại. Khi LLM xuất final answer, phần mềm dừng và trả kết quả cho người dùng. Vì phần mềm chỉ điều phối nên nó thường rất đơn giản. **Bộ não vẫn là LLM.** Các bạn sẽ thấy rõ điều này ở các bước sau: agent, code, vòng lặp đều đúng, nhưng chỉ cần dùng model nhỏ là cả hệ thống hỏng. Mỗi khi có LLM mới tốt hơn, các bạn thay ô LLM trong sơ đồ bằng thứ mạnh hơn.

## Bước 7: Agent ReAct với LangChain

Giờ chuyển sang LangChain. Các bạn không cần tự dựng `TOOLS_SPEC`, không cần tự viết `to_schema`, cũng không cần tự parse output hay viết vòng lặp. Chỉ cần viết hàm. Notebook dùng **ReAct agent** (Reasoning + Acting): xen kẽ bước suy luận và bước dùng tool. Xem lại lý thuyết ở mục "Mức 4: Multi-step agents" của [bài giảng tuần 3](06-ai-agent-workflow-tool-calling-va-mcp.md).

### Đăng ký tool bằng `@tool`

Cách đơn giản nhất để đăng ký một hàm làm tool: import `tool` từ `langchain.tools` và đặt decorator `@tool` trước hàm. LangChain sẽ thêm hàm vào danh sách tool, trích các thông tin cần thiết (tên, docstring, tham số) và đưa vào tool schema, đúng việc `to_schema` đã làm ở Bước 5.

Có một ràng buộc quan trọng: kiểu agent dùng ở đây mong mỗi tool nhận **đúng một tham số**, trong khi `get_current_weather` có hai (`city` và `unit`). Đặt `@tool` thẳng lên nó sẽ lỗi:

```python
from langchain.tools import tool

# Cách này lỗi khi tạo agent ở bước sau: agent mong tool chỉ nhận một tham số
@tool
def get_current_weather(city: str, unit: str = "celsius") -> str:
    """Return the current weather as a human-readable sentence."""
    return f"It is 23°{unit[0].upper()} and sunny in {city}."
```

Cách giải là viết một **hàm bọc** `get_weather(city)` chỉ nhận một tham số, gọi `get_current_weather(city)` với `unit` mặc định, và đăng ký hàm bọc làm tool. Hàm bọc phải có docstring (LangChain bắt buộc); hàm bên trong không đăng ký làm tool thì không cần, vì LangChain chỉ nhìn thấy `get_weather`.

```python
from langchain.tools import tool

def get_current_weather(city: str, unit: str = "celsius") -> str:
    return f"It is 23°{unit[0].upper()} and sunny in {city}."

@tool
def get_weather(city: str) -> str:
    """Return the current weather as a human-readable sentence."""
    return get_current_weather(city)
```

### Tạo agent với `initialize_agent`

![Danh sách AgentType trong tài liệu LangChain](tai-lieu/07-xay-dung-agent-tim-kiem-va-hoi-dap-web/slides/17-55m04s.jpg)

`initialize_agent` nhận danh sách tool, LLM và kiểu agent. Tài liệu `AgentType` liệt kê nhiều kiểu, ví dụ:

- `ZERO_SHOT_REACT_DESCRIPTION`: zero-shot, suy luận trước khi hành động, hiểu tool qua mô tả.
- `REACT_DOCSTORE`: có document store để tra cứu.
- `SELF_ASK_WITH_SEARCH`: tách câu hỏi phức tạp thành các câu hỏi đơn giản rồi dùng search.

Các API này đã được đánh dấu deprecated. Từ LangChain 1.0 (tháng 10/2025), API được khuyến nghị là `create_agent` trong `langchain.agents`; `create_react_agent` của LangGraph cũng đã bị deprecated. Chữ ký khác nhưng bên dưới vẫn là cùng một cơ chế, kiến thức không đổi.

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

- `tools` chỉ là một list hàm đã đăng ký (`get_weather`, không phải `get_current_weather`). `llm` là một object `ChatOllama`.
- Agent, nói đơn giản, là **vòng lặp quanh LLM**: nhận LLM và tool, lặp một số lần. `verbose=True` để các bạn thấy từng vòng diễn ra thế nào.
- `agent.invoke` nhận một **dict** `{"input": ...}`.

Nếu in `agent` ra, các bạn sẽ thấy một object `AgentExecutor` với **prompt template có sẵn**: "Answer the following questions as best you can. You have access to the following tools: …". Các bạn không hề viết system prompt; LangChain đã tự động hoá đúng những gì các bạn tự làm ở Bước 2 đến Bước 5. Nói cách khác, LangChain "không làm phép màu": nó duyệt danh sách hàm, trích mô tả để dựng system prompt, rồi chạy vòng ReAct khi sinh câu trả lời.

### Chọn model cho agent

Nếu các bạn chạy cell trên với các model khác nhau, kết quả sẽ như sau:

- **`gemma3:1b`:** `ValueError: An output parsing error occurred`. Output của model không theo đúng định dạng mà parser của LangChain (`MRKLOutputParser`) cần.
- **`llama3.2:3b`:** tiến bộ hơn. Model nghĩ đúng hướng, nhưng viết action thành `get_weather(city: "Seattle")` thay vì tên tool rồi `Action Input` riêng. Agent báo "is not a valid tool" và lặp lại.
- **`llama2:7b`:** cũng không ổn.
- **`gemma3`** (tag `latest`, bản 4B, khoảng 3.3 GB): chạy được.

Với `gemma3:1b`, cuối traceback là thông báo lỗi kèm đúng dòng action mà parser không đọc được:

```text
ValueError: An output parsing error occurred. In order to pass this error back to the agent and have it try again, pass `handle_parsi...
Action: get_weather(city: 'Seattle')`
For troubleshooting, visit: https://python.langchain.com/docs/troubleshooting/errors/OUTPUT_PARSING_FAILURE
```

Với `llama3.2:3b`, agent không lỗi ngay nhưng lặp đi lặp lại cùng một action sai định dạng (model còn tự bịa ra cả dòng `Question:`):

```text
> Entering new AgentExecutor chain...
Question: What is the current weather in Seattle?
Thought: Hmm, let me check. *uses get_weather*
Action: get_weather(city: "Seattle")
Action Input: None
Observation: get_weather(city: "Seattle") is not a valid tool, try one of [get_weather].
Thought:Question: What is the current weather in Seattle?
Thought: Hmm, let me check. *uses get_weather*
Action: get_weather(city: "Seattle")
Action Input: None
Observation: get_weather(city: "Seattle") is not a valid tool, try one of [get_weather].
Thought:
...
```

Với `gemma3` bản latest, vòng ReAct chạy trọn vẹn:

```text
> Entering new AgentExecutor chain...
I need to find out the weather in Seattle to determine if I need an umbrella.
Action: get_weather
Action Input: city=Seattle
Observation: It is 23°C and sunny in city=Seattle.
Thought:I now know the weather in Seattle is sunny, so I don't need an umbrella.
Final Answer: No, you don't need an umbrella in Seattle today.

> Finished chain.
```

`agent.invoke` trả về một dict chứa cả câu hỏi lẫn câu trả lời:

```text
{'input': 'Do I need an umbrella in Seattle today?',
 'output': "No, you don't need an umbrella in Seattle today."}
```

Để ý `Action Input: city=Seattle`: model truyền nguyên chuỗi `city=Seattle` làm tham số, nên Observation thành "sunny in city=Seattle". Agent vẫn chạy được vì hàm giả không kiểm tra tên thành phố.

Đây chính là ReAct: model sinh **Thought**, rồi **Action**. Lúc đó agent dừng tương tác với LLM, parse action, gửi sang hàm, nhận kết quả. Kết quả được đặt sau `Observation:` và đưa vào context để gửi lại LLM, rồi LLM sinh Thought tiếp theo, cho đến khi có `Final Answer:`.

Mỗi framework đòi một định dạng output nhất định từ LLM. LangChain luôn tìm `Final Answer:` và cần `Action:` theo đúng mẫu. Nếu LLM không theo, agent có thể lỗi parsing, lặp mãi, hoặc cho câu trả lời sai. Kiểu agent chỉ quy định khung ReAct (viết sẵn trong system prompt); hành vi thực tế là của model.

Nếu các bạn hỏi một câu khó hơn như "Is boston warmer today or bay area?", hãy nhớ rằng hàm luôn trả 23°C, đáp án đúng phải là bằng nhau.

Agent sẽ gọi `get_weather` cho Boston, rồi cho Bay Area, và trả lời "They are the same." Đúng.

```text
> Entering new AgentExecutor chain...
I need to find out the weather in both Boston and the Bay Area to compare their temperatures.
Action: get_weather
Action Input: city=boston
Observation: It is 23°C and sunny in city=boston.
Thought:I now know the temperature in Boston. Let's get the weather for the Bay Area.
Action: get_weather
Action Input: city=bay area
Observation: It is 23°C and sunny in city=bay area.
Thought:Both Boston and the Bay Area have the same temperature today.
Final Answer: They are the same.

> Finished chain.
```

> **Mẹo chọn model:** trên trang thư viện của Ollama, chọn bộ lọc **Tools** để chỉ xem các model được huấn luyện cho tool calling (ví dụ Llama 3.1 có bản 8B, 70B, 405B).
>
> ![Ollama: lọc các model hỗ trợ tools](tai-lieu/07-xay-dung-agent-tim-kiem-va-hoi-dap-web/slides/39-125m20s.jpg)
>
> Nhãn Tools là điều kiện cần chứ chưa đủ: Llama 3.2 có trong danh sách nhưng bản 3B vẫn hỏng vì quá nhỏ. Lời khuyên của mình: chọn model lớn nhất mà máy các bạn chạy được. `gemma3` latest và `llama3` latest (khoảng 4.7 GB) đều chạy tốt trên máy không có GPU, và đều dưới 10 tỷ tham số.

### Tool cần nhiều tham số thì sao?

Nếu tool thật sự cần nhiều tham số, các bạn có thể "lách" giới hạn một tham số bằng cách cho hàm bọc nhận một chuỗi `query` theo định dạng cố định, ví dụ `"Boston, Celsius"`, rồi tự parse trong hàm:

```python
@tool
def get_weather(query: str) -> str:
    # Parse query để lấy đúng tham số rồi truyền cho get_current_weather
    """Return the current weather as a human-readable sentence."""
    return get_current_weather(city)   # sau khi parse ra city và unit
```

Đây là khung sườn: phần parse `query` ra `city` và `unit` các bạn tự viết. Quan trọng là **docstring phải nói rõ định dạng** mà query cần theo, để LLM sinh đúng chuỗi; phần còn lại LangChain lo.

## Bước 8: Thêm tool tìm kiếm web

Đến giờ tool vẫn là hàm giả. Giờ thêm một tool tìm kiếm web thật (DuckDuckGo), đưa cho agent theo đúng cách tool calling như trước. Agent mạnh hơn hẳn khi tra được thông tin mới trên web thay vì chỉ dựa vào kiến thức có sẵn trong model. Mục tiêu không phải làm giống Perplexity (vốn phức tạp hơn nhiều), mà để thấy thêm web search vào những gì đã có dễ thế nào: người dùng đặt câu hỏi, LLM quyết định tìm gì, agent thực hiện việc tìm và đưa kết quả vào khung ReAct, lặp lại cho đến khi LLM đủ tự tin để trả lời.

Notebook dẫn link ví dụ tới trang PyPI của `duckduckgo-search` (https://pypi.org/project/duckduckgo-search/). Đó là tên cũ của thư viện; môi trường của project giờ dùng `ddgs`.

### Tool `web_search` dùng DDGS

```python
from ddgs import DDGS
from langchain.tools import tool

def search_web(query: str, max_results: int = 10) -> str:
    """Return the top `max_results` web results for `query` as a single formatted string. Uses DuckDuckGo's API."""
    result = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            result.append(f"- {r['title']} — {r['href']}")
    return "\n".join(result)

@tool
def web_search(query: str) -> str:
    """Search the web for `query` and return concise results."""
    return search_web(query)
```

- Cách dùng DDGS chỉ cần tra tài liệu, không liên quan đến AI. `search_web` trả về top 10 kết quả (tiêu đề và link) gộp thành một chuỗi.
- `search_web` có hai tham số, nên lại cần một hàm bọc `web_search` nhận một tham số để đăng ký với LangChain, giống `get_weather` ở Bước 7.

### Agent tìm kiếm web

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
- Lần này agent **chỉ** có `web_search`, không có `get_weather`.
- **Temperature:** với hệ thống dựa vào dữ kiện (lấy kết quả tìm kiếm thật rồi trả lời), hãy để thấp cho chắc chắn. Với brainstorm hay viết sáng tạo, các bạn có thể thử cao hơn, nhưng phải chấp nhận output bất thường.

Agent sẽ tìm "current temperature boston", nhận 10 kết quả (AccuWeather, Weather Underground, National Weather Service…) làm Observation, rồi nghĩ: "I now have the current temperature for Boston from multiple sources. I need to find the current temperature for the Bay Area." Nó tìm tiếp "current temperature bay area", rồi đưa ra kết luận kiểu "Boston (around 78°F) and San Francisco (around 68°F)", **Final Answer: Boston is warmer today.** Kết quả tìm kiếm thật thay đổi theo thời điểm chạy, nên output của các bạn sẽ khác. Trong buổi học, output như sau (các URL dài được cắt bớt):

```text
> Entering new AgentExecutor chain...
I need to find out the current temperatures in Boston and the Bay Area to determine which location is warmer.
Action: web_search
Action Input: "current temperature boston"
Observation: - Boston, MA Current Weather | AccuWeather — https://www.accuweather.com/en/us/boston/02108/current-weather/348735
- Boston, MA Weather Conditions | Weather Underground — https://www.wunderground.com/weather/us/ma/boston
- Weather for Boston, Massachusetts, USA — https://www.timeanddate.com/weather/usa/boston
- Weather Forecast and Conditions for Boston, Massachusetts ... — https://weather.com/weather/today/l/Boston+Massachusetts?...
- 7-Day Forecast 42.36N 71.07W - National Weather ServiceBoston, MA Weather Conditions | Weather UndergroundWeather for Boston, ...
- Boston, Massachusetts | Current Weather Forecasts, Live Radar ... — https://www.weatherbug.com/weather-forecast/now/boston-ma-...
- Weather today - Boston, MA — https://www.weather-atlas.com/en/massachusetts-usa/boston
- 10-Day Weather Forecast for Boston, Massachusetts - The Weather Channel | weather.com — https://weather.com/weather/tenday/l/...
- Boston, MA weather forecast - NBC10 Boston — https://www.nbcboston.com/weather/
- Weather Forecast and Conditions for Faneuil Hall, Boston, Massachusetts - The Weather Channel | Weather.com — https://weather.com/...
Thought:I now have the current temperature for Boston from multiple sources. I need to find the current temperature for the Bay Area.
Action: web_search
Action Input: "current temperature bay area"
Observation: - Past Weather in San Francisco BayArea, California, USA... — https://www.timeanddate.com/weather/@10630414/historic...
- bay.weatherstem.com — https://bay.weatherstem.com/
- Maps show how the BayArea has been unusually cold this summer — https://www.sfchronicle.com/weather/article/temperature-bay-area-...
- Roller coaster temps come to the BayArea weather forecast — https://www.sfgate.com/weather/article/humidity-rain-bay-area-...
- Bayareatemperature map - Map of bayareatemperature (California... — https://maps-san-francisco.com/bay-area-temperature-map
- World Water Temperature & from Global Sea Temperatures — https://www.seatemperature.org/
...
Thought:I now have the current temperature for Boston (around 78°F) and San Francisco (around 68°F).
Final Answer: Boston is warmer today.
```

### Vì sao kết quả chưa đáng tin: context engineering

Chính mình cũng không chắc kết luận này đúng hay sai, vì câu trả lời chỉ đáng tin bằng các nguồn mà agent tìm được. Các con số 78°F và 68°F vì vậy chưa thể coi là chính xác. Code không sai: vấn đề là các nguồn tìm được không cung cấp đúng ngữ cảnh. Ví dụ có link là dự báo 7 ngày, trong khi câu hỏi là về hôm nay. Hơn nữa `search_web` chỉ trả tiêu đề và link, nên LLM có rất ít dữ kiện thật để dựa vào.

Đây là lý do **context engineering** ngày càng quan trọng. Khác biệt giữa project này và một hệ thống như Perplexity là họ thêm nhiều thành phần để kiểm chứng kết quả có đúng và liên quan không. Model lớn hơn cũng tự nhận ra nguồn nào ít liên quan tốt hơn.

## Bước 9: UI tối giản với FastAPI và React

UI luôn để cuối: nó không tốn nhiều thời gian, code không nhằm production, chỉ để xem hệ thống trông thế nào trên một giao diện thật. Lần này dùng **FastAPI + React** thay vì Streamlit như Project 2, để các bạn làm quen với một cách tổ chức project khác: backend Python và frontend Node tách riêng.

### Backend `app.py`

```python
agent = initialize_agent(
    tools,
    llm,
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

- Mọi thứ nằm trong một file `backend/app.py`: hàm `search_web`, tool `web_search`, LLM và agent, giống hệt Bước 8. Đoạn trên chỉ trích phần cuối; `tools = [web_search]` và `llm` được tạo phía trên như ở Bước 8. LLM trong file dùng `llama3` bản latest, mạnh hơn. Nếu file `app.py` các bạn tải về vẫn có dòng `from duckduckgo_search import DDGS` (bản đầu của project dùng thư viện `duckduckgo-search`), hãy đổi thành `from ddgs import DDGS` cho khớp với môi trường đã cài `ddgs`.
- CORS cho phép frontend ở `http://localhost:5173` gọi sang backend.
- Endpoint `POST /ask` nhận `{"question": ...}`, chuyển cho `agent.invoke` và trả về `{"answer": ...}` lấy từ `result["output"]`.
- **FastAPI** rất tiện cho prototype và chạy cục bộ, là một lựa chọn ngoài Streamlit. Có công ty dùng FastAPI cho production, nhưng hãy tự đánh giá theo yêu cầu của hệ thống các bạn.

### Chạy UI

Frontend React gửi câu hỏi của người dùng tới backend FastAPI và hiển thị câu trả lời của agent. Cần ba terminal:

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

`uvicorn` phải chạy trong thư mục **backend** (nơi có `app.py`); thư mục frontend chỉ chứa các file Node.

![Câu trả lời cho câu hỏi về sự kiện thể thao ở Boston](tai-lieu/07-xay-dung-agent-tim-kiem-va-hoi-dap-web/slides/31-89m28s.jpg)

Khi các bạn hỏi "What are the sport events this weekend in Boston?" trên máy cục bộ không có GPU, câu trả lời sẽ mất khá lâu. Trong lúc chờ, terminal Ollama liên tục nhận request, còn terminal backend in ra vòng Thought → Action → Observation. Kết quả mong đợi: các trận Boston Red Sox ở Fenway Park, có thể có bóng rổ, bóng bầu dục, khúc côn cầu; agent cũng ghi chú rằng kết quả tìm kiếm không cho thấy sự kiện cụ thể nào khác và gợi ý xem các link.

### Hướng mở rộng

Các bạn đã xây một **web-enabled agent** theo chuỗi tool calling → JSON schema → LangChain ReAct → web search → UI đơn giản. Những kỹ thuật này cũng là nền tảng của nhiều agent và chatbot đang chạy trong production. Một số hướng để tự thử tiếp:

- Viết thêm tool (tin tức, tài chính…), thêm vào danh sách `tools` và xem chất lượng có cải thiện không.
- Thử kết hợp nhiều tool trong cùng một agent, thử nhiều model.
- Đo độ chính xác so với tỉ lệ hallucination.

Từ các project sau, phần nền (Ollama, framework) đã có sẵn, nên code chủ yếu là ghép các mảnh lại. Trọng tâm chuyển sang hiểu cách các hệ phức tạp hơn như deep research hoạt động.

## Lỗi thường gặp và mẹo

- **`ValueError: An output parsing error occurred`** hoặc **`Invalid Format: Missing 'Action Input:' after 'Action:'`**: gần như luôn do model quá nhỏ (ví dụ Gemma3 1B), không theo được định dạng ReAct mà `MRKLOutputParser` cần. Đổi sang model mạnh hơn về tool calling (`gemma3` latest, `llama3`, họ Qwen). Nếu vẫn lỗi, chạy lời giải mẫu của project để so sánh.
- **Agent lặp mãi với "is not a valid tool"**: model viết action kiểu gọi hàm (`get_weather(city: "Seattle")`) thay vì tên tool rồi `Action Input` riêng. Cũng là dấu hiệu model chưa đủ mạnh.
- **Lỗi khi đặt `@tool` lên hàm nhiều tham số**: `ZERO_SHOT_REACT_DESCRIPTION` mong tool nhận một tham số. Viết hàm bọc một tham số (`get_weather`, `web_search`).
- **LangChain báo tool thiếu docstring**: mọi hàm đăng ký bằng `@tool` phải có docstring, vì đó là mô tả LLM sẽ đọc.
- **Vẫn lỗi sau khi viết hàm bọc**: kiểm tra `tools = [...]` đã đổi sang hàm bọc (`[get_weather]`) chưa, không phải hàm gốc.
- **`agent.invoke` báo lỗi cú pháp**: phải truyền dict, `agent.invoke({"input": "..."})`.
- **`NameError` trong `search_web`**: tên biến gom kết quả phải khớp nhau (`result` khi khai báo, khi `append` và khi `join`).
- **`AttributeError` trong `get_current_weather`**: kiểm tra chính tả `unit[0].upper()`.
- **`uvicorn` không tìm thấy `app`**: chạy lệnh trong thư mục `backend`, không phải `frontend`.
- **Model trả lời sai dù code đúng**: trước khi nghi code, hãy nghi model và context. Thử model lớn hơn, và kiểm tra Observation có chứa đúng thông tin cần thiết không.

## Câu hỏi thường gặp

### Khi dùng LangChain, định dạng `TOOL_CALL` đi đâu?

Các bạn không viết system prompt kiểu `TOOL_CALL` nữa. Kiểu agent `ZERO_SHOT_REACT_DESCRIPTION` có system prompt cố định viết sẵn bên trong (in `agent` ra là thấy), dùng định dạng `Action:` / `Action Input:` / `Final Answer:`. Định dạng `TOOL_CALL` ở Bước 2 là do chính system prompt của các bạn quy định. Nó quan trọng vì khi tự làm từ đầu, các bạn phải dừng việc sinh token ngay khi gặp `TOOL_CALL`, trích tham số, gọi tool. Vì vậy cần một cấu trúc rất cụ thể, và LLM phải đủ mạnh để theo được.

### Định nghĩa agent là gì, và ai chọn tool?

Agent là **một LLM được đặt trong vòng lặp, có quyền dùng tool và có thể có memory** (hội thoại cũ, dữ liệu từ hệ retrieval…). Việc chọn tool đến từ "bộ não" của LLM: mọi thứ được đưa vào context, LLM xử lý tất cả token và quyết định tool nào là ứng viên tốt. Về mặt kỹ thuật, quyết định này nằm ở phân phối xác suất của token tiếp theo: khi model thấy đến lúc gọi tool, token tương ứng có xác suất cao.

Phần các bạn đóng góp là quản lý lịch sử hội thoại: bắt đầu bằng system prompt, tool spec, câu hỏi; mỗi lần LLM xuất gì thì nối vào lịch sử; và lịch sử luôn được gửi kèm mỗi request. Về API, chuẩn phổ biến là OpenAI chat completions. Tự định nghĩa API riêng cũng được nếu use case đặc thù, nhưng các bạn phải tự lo hạ tầng.

### LangChain và Ollama có giống nhau không?

Không. **Ollama** chỉ là framework mã nguồn mở để tải và chạy LLM, nó không biết gì về ReAct. **LangChain** cung cấp các khả năng agentic phổ biến (ReAct, tool, memory…) và làm việc với nhiều nguồn LLM, trong đó có Ollama.

### LangGraph khác LangChain thế nào?

![LangGraph FAQs](tai-lieu/07-xay-dung-agent-tim-kiem-va-hoi-dap-web/slides/36-114m08s.jpg)

LangChain là thư viện các khối xây dựng, hợp với pipeline tuyến tính hoặc rẽ nhánh nhẹ. LangGraph là engine thực thi đồ thị, mỗi node là một hàm, hợp khi các bạn cần agent **nhiều bước có trạng thái**. Khoá học không dùng LangGraph; nếu cần, hãy đọc trang FAQ chính thức của LangGraph.

### Công ty có tự viết vòng lặp agent không?

Tuỳ loại. Các **lab tiên tiến** gần như chắc chắn có cài đặt riêng, dùng kỹ thuật chưa công bố, thậm chí không theo ReAct: họ thêm compute lúc inference và thêm verifier để liên tục sửa lỗi. **Startup** làm ứng dụng trên nền có sẵn thì phần lớn dùng thư viện như LangChain. Nếu chỉ thu thập thông tin từ web, nén lại và trả lời thì không có lý do để tự viết. Nếu use case rất đặc thù (như hỏi đáp y khoa) cần nhiều tuỳ biến thì nhiều khả năng các bạn sẽ tự làm. Với production, ngoài LangChain còn có những framework được tối ưu hơn, đáng để tìm hiểu.

### API có nhiều endpoint phải gọi theo thứ tự thì LLM biết thế nào?

LLM luôn chỉ có **context** và nhiệm vụ nối thêm token vào cuối. Context gồm toàn bộ hội thoại, các tool có sẵn, các observation, và cả tài liệu về API (endpoint nào cho mục đích gì, gọi theo thứ tự nào). Nếu model đủ tốt, nó biết lúc nào cần gọi tool nào với tham số gì. Nếu không, như các bạn đã thấy ở Bước 5 và Bước 7, context càng phức tạp model càng kém.

### Các role system, user là gì? Có role nào khác?

![Tiktokenizer: system và user prompt được định dạng bằng token đặc biệt](tai-lieu/07-xay-dung-agent-tim-kiem-va-hoi-dap-web/slides/40-127m28s.jpg)

Gần như mọi chat model được huấn luyện để hiểu **system prompt** và **user prompt**, một số còn có developer prompt. **Assistant** là câu trả lời của model, dùng để giữ lịch sử hội thoại. Trên Tiktokenizer (chọn `gpt-4-1106-preview`), system "You are a helpful assistant" và user "what is your name?" được chuyển thành chuỗi có token đặc biệt `<|im_start|>system<|im_sep|>…<|im_end|>`. Model không nhìn thấy list `messages`, nó thấy chuỗi đã định dạng này, và vì được huấn luyện trên dữ liệu như vậy nên phân biệt được từng phần.

System prompt thường **tĩnh**, user prompt là yêu cầu mới nhất. Các bạn có thể đổi system prompt mỗi lượt nếu cần, nhưng không nên. Hãy coi nó là ngữ cảnh bổ sung mà model luôn cần biết, ví dụ "your name is Gemma".

### Context window là gì?

Khi huấn luyện, model được train trên chuỗi có độ dài cố định, ví dụ 4.096 token. Đó là context length hay context window: độ dài input tối đa model xử lý hiệu quả. Nhiều model hiện nay có context window từ khoảng 100.000 đến hơn 1 triệu token. System prompt, câu hỏi, tool spec, lịch sử chat, và cả các chunk truy hồi được trong RAG (tham số k), tất cả gộp lại thành context đưa vào LLM.

### Có hàng nghìn tool thì system prompt có quá dài không?

Có trade-off thật: mỗi tool chiếm một phần context window. Cách làm trong production là thêm một **thành phần retrieval** riêng (giống RAG ở Project 2): dựa vào câu hỏi và context hiện tại, lấy top 10–20 tool liên quan nhất và chỉ đưa những tool đó vào context của lượt đó. Bước retrieval này không làm chậm đáng kể, vì nút thắt thường vẫn là phần generation của LLM. Với LangChain, mỗi lần có danh sách tool mới thì khởi tạo lại agent (giữ context riêng), hoặc dùng cơ chế cập nhật tool động nếu thư viện hỗ trợ.

Các bạn tổ chức spec theo kiểu nào cũng được (ví dụ tách theo nhóm weather, traffic, event); cuối cùng tất cả vẫn phải thành **một chuỗi** đưa vào context window.

### Tool do nhiều team quản lý và thay đổi riêng rẽ thì sao? Unit test thế nào?

Khi tool thay đổi, các bạn phải cập nhật agent: cập nhật tool nếu thư viện cho phép, hoặc khởi tạo lại agent với tool mới. Bên dưới không có gì khác: chỉ là cập nhật phần system prompt chứa spec của tool. Unit test cho ứng dụng AI là một mô thức khác với kỹ thuật phần mềm truyền thống, ví dụ một test kiểm tra prompt (cộng tool spec) không vượt context window của LLM.

### MCP server có hàng nghìn method thì có phải đọc hết tài liệu?

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 600}}}%%
flowchart LR
    subgraph S3["3#46; Introduce tools (MCP servers) to your LLM"]
        direction TB
        L["LLM"] <---> SW["Software"]
        SW <---> J1["<div style='text-align:left'>#quot;mcpServers#quot;: {<br/>&nbsp;&nbsp;#quot;github#quot;: {<br/>&nbsp;&nbsp;&nbsp;&nbsp;#quot;command#quot;: #quot;npx#quot;,<br/>&nbsp;&nbsp;&nbsp;&nbsp;#quot;args#quot;: [#quot;-y#quot;, #quot;@modelcontextprotocol/server-github#quot;],<br/>&nbsp;&nbsp;&nbsp;&nbsp;#quot;env#quot;: {<br/>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;#quot;GITHUB_PERSONAL_ACCESS_TOKEN#quot;: #quot;#lt;YOUR_TOKEN#gt;#quot;<br/>&nbsp;&nbsp;&nbsp;&nbsp;}<br/>&nbsp;&nbsp;}<br/>}</div><i>servers.json</i>"]
    end
    subgraph S4["4#46; Easily add, remove, or update tools"]
        J2["<div style='text-align:left'>#quot;mcpServers#quot;: {<br/>&nbsp;&nbsp;#quot;github#quot;: {<br/>&nbsp;&nbsp;&nbsp;&nbsp;#quot;command#quot;: #quot;npx#quot;,<br/>&nbsp;&nbsp;&nbsp;&nbsp;#quot;args#quot;: [#quot;-y#quot;, #quot;@modelcontextprotocol/server-github#quot;],<br/>&nbsp;&nbsp;&nbsp;&nbsp;#quot;env#quot;: {<br/>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;#quot;GITHUB_PERSONAL_ACCESS_TOKEN#quot;: #quot;#lt;YOUR_TOKEN#gt;#quot;<br/>&nbsp;&nbsp;&nbsp;&nbsp;}<br/>&nbsp;&nbsp;},<br/>&nbsp;&nbsp;#quot;slack#quot;: {<br/>&nbsp;&nbsp;&nbsp;&nbsp;...<br/>&nbsp;&nbsp;},<br/>&nbsp;&nbsp;#quot;get_weather#quot;: {<br/>&nbsp;&nbsp;&nbsp;&nbsp;...<br/>&nbsp;&nbsp;}<br/>}</div><i>servers.json</i>"]
    end
    S3 ~~~ S4
```

Dù dùng MCP thì cuối cùng vẫn có một file cấu hình như `servers.json`, và luôn phải có cách cho LLM biết có những hàm nào, mô tả ra sao; nếu không, LLM chỉ đoán được từ tên. Cấu hình trong sơ đồ chỉ để minh hoạ: gói `@modelcontextprotocol/server-github` đã bị deprecated, server GitHub chính thức hiện là `github/github-mcp-server`. Việc các bạn phải làm tuỳ vai trò:

- **Người dùng AI:** vào trang của MCP server, xem cần thêm gì vào file JSON, thêm vào là xong. MCP client tự lo phần còn lại. Đó là sức mạnh của MCP.
- **Người xây AI:** nếu tự làm tool thì phải tự viết mô tả. Nếu dùng MCP server có sẵn nhưng cần tuỳ biến thì phải sửa code của nó.

![README của một Slack MCP server](tai-lieu/07-xay-dung-agent-tim-kiem-va-hoi-dap-web/slides/34-99m52s.jpg)

*Ví dụ trang README của một Slack MCP server trên GitHub (bên dưới README có hướng dẫn cài đặt và các biến môi trường cấu hình).* Xem thêm mục "MCP: Model Context Protocol" ở [bài giảng tuần 3](06-ai-agent-workflow-tool-calling-va-mcp.md).

### Đăng ký MCP server làm tool thế nào? Server đổi tool thì sao?

Cách đăng ký thường giống nhau và tuỳ client host; ví dụ Anthropic có hướng dẫn nhanh để cài MCP server cho Claude client. Nếu server thay đổi **tương thích ngược** thì không sao. Nếu đổi chữ ký hay tham số đầu vào thì hệ thống sẽ hỏng vì không gửi request thành công được nữa.

### Vì sao MCP giảm tích hợp từ N×M xuống N+M?

```mermaid
---
title: After MCP
---
flowchart RL
    R(["== M + N integrations"])
    SL["Slack"]
    GD["Google Drive"]
    DB[("Database")]
    subgraph MCP[" "]
        direction TB
        S1["Slack<br/>MCP Server"]
        S2["Drive<br/>MCP Server 1"]
        S3["Drive<br/>MCP Server 2"]
        S4["DB<br/>MCP Server"]
    end
    C1["Company 1<br/>tools"]
    C2["Company 2<br/>tools"]
    CD["..."]
    CN["Company N<br/>tools"]
    R ~~~ GD
    SL <--> S1
    GD <--> S2
    GD <--> S3
    DB <--> S4
    S1 -- "MCP Protocol" --> C1
    S3 -- "MCP Protocol" --> C1
    S2 --> C2
    S3 ~~~ CD
    S2 --> CN
    S4 --> CN
    style MCP stroke-dasharray: 5 5
    style CD fill:#fff,stroke:#fff
```

Câu hỏi hay gặp: mỗi công ty vẫn phải viết MCP client, sao không vẫn là N×M?

- **Trước MCP:** mỗi công ty muốn dùng Slack phải tự viết hàm gọi Slack API. Riêng Slack đã có N tích hợp khác nhau, nhân với M dịch vụ.
- **Sau MCP:** mỗi dịch vụ viết MCP server **một lần** (M phần việc), mỗi công ty viết **một** MCP client (N phần việc). Một client kết nối được với nhiều server. Tổng cộng là M + N.

MCP server thay cho API, và quan trọng hơn là **chuẩn hoá** cách tương tác. MCP không hoàn hảo: nó thêm khái niệm (client, server, host) và có overhead, nhưng nhìn chung lợi nhiều hơn hại.

### Dùng MCP tool trong LangChain thế nào?

Project không có phần MCP vì một khi hiểu khái niệm thì phần còn lại chỉ là cú pháp, và cú pháp thay đổi liên tục. Với LangChain, dùng thư viện `langchain-mcp-adapters`:

```python
# Tạo tham số cho kết nối stdio tới MCP server
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent

server_params = StdioServerParameters(
    command="python",
    # Đổi thành đường dẫn tuyệt đối tới file math_server.py của các bạn
    args=["/path/to/math_server.py"],
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        # Khởi tạo kết nối
        await session.initialize()

        # Lấy danh sách tool từ server
        tools = await load_mcp_tools(session)

        # Tạo và chạy agent
        agent = create_react_agent("openai:gpt-4.1", tools)
        agent_response = await agent.ainvoke({"messages": "what's (3 + 5) x 12?"})
```

Chỉ cần `load_mcp_tools` để biến các method của MCP server thành tool, rồi tạo ReAct agent với các tool đó như trước.

> **Cập nhật (11/2026):** đoạn code trên theo README tại thời điểm ghi hình. README hiện tại của `langchain-mcp-adapters` dùng `from langchain.agents import create_agent` và `agent = create_agent("openai:gpt-4.1", tools)`, vì `langgraph.prebuilt.create_react_agent` đã bị deprecated từ LangGraph 1.0.

### Ưu tiên nguồn đáng tin (như AccuWeather) thế nào?

Hai hướng đáng thử:

- Ghi trong system prompt, bằng tiếng Anh thông thường, những nguồn nên ưu tiên.
- Trước khi đưa observation vào context, gửi riêng phần đó cho một **LLM nhẹ** với system prompt phù hợp để **xếp hạng lại** theo tiêu chí của các bạn, chỉ giữ top 2–3 kết quả.

Là developer, các bạn hoàn toàn chen vào được giữa vòng lặp, vì lúc đó tương tác với LLM đang tạm dừng và kết quả DDGS đang nằm trong tay các bạn.

### Agent có hỏi lại khi câu hỏi thiếu thông tin không?

![ChatGPT trả lời "my car is not starting" mà không hỏi lại](tai-lieu/07-xay-dung-agent-tim-kiem-va-hoi-dap-web/slides/37-115m52s.jpg)

Thường là không. Nếu các bạn hỏi ChatGPT "my car is not starting" mà không nêu hãng xe, nó sẽ tự giả định và trả lời luôn; model của các bạn nhiều khả năng cũng vậy. Các cách để có câu hỏi follow-up:

- **Lúc huấn luyện:** dạy model trên dữ liệu có câu hỏi, câu trả lời và câu hỏi follow-up liên quan; trong reinforcement learning thì thưởng cho những lần model đưa ra câu hỏi phù hợp.
- **Thêm một model nhẹ** (Gemma3 1B, thậm chí 270M): sau khi có câu trả lời, gửi riêng cho model này để sinh một hai câu hỏi follow-up rồi nối vào output.
- **Thêm ví dụ vào context:** với chatbot chuyên một lĩnh vực, đưa các ví dụ hỏi đáp có câu hỏi làm rõ vào context. Đây là hướng đáng thử vì các bạn có toàn quyền với phần lõi.

### Gửi prompt tới nhiều model rồi chọn câu trả lời tốt nhất có được không?

![Tìm "monte carlo tree search for inference time scaling"](tai-lieu/07-xay-dung-agent-tim-kiem-va-hoi-dap-web/slides/35-110m00s.jpg)

Được. Đó là một cách đơn giản để tăng **ngân sách compute lúc inference**: gửi tới nhiều model, giữ câu trả lời tốt nhất, bỏ phần còn lại. Có những kỹ thuật thông minh hơn, đã được chứng minh hiệu quả ở quy mô lớn cả lúc training lẫn inference, ví dụ dùng **Monte Carlo tree search** cho inference-time scaling. Các kỹ thuật này thuộc chủ đề reasoning và thinking model ở [tuần 4](08-reasoning-model-va-inference-time-scaling.md).

### Dữ liệu lai (hoá đơn PDF có bảng và mô tả): embed gì, route thế nào?

- **Embed gì:** embed những gì các bạn muốn ảnh hưởng đến retrieval. Nếu chỉ phần mô tả, ghi chú là trọng tâm thì chỉ embed phần đó (số liệu đã có tool database lo). Embed khối quá lớn thì mất độ chi tiết. Không có đáp án duy nhất, phải thử nghiệm, nên các bạn cần một **hệ thống eval** tốt trước. Nhiều công ty giờ xây framework đánh giá trước rồi mới thử các cấu hình.
- **Route câu hỏi:** mô tả trong system prompt khi nào gửi tới tool nào và để LLM quyết định, hoặc thêm một bước riêng với một LLM nhẹ làm **router**. Project 5 có làm một router tương tự.

### Đánh giá hệ thống agent nhiều bước thế nào?

Rất khó, và có nhiều paper bàn về việc vì sao đánh giá agent và multi-agent khó. Lấy ví dụ một hệ lập kế hoạch học tập (nhận điểm các môn và mục tiêu, phân tích điểm mạnh yếu, lập kế hoạch): khi kết quả sai, các bạn không biết lỗi do LLM chọn tool kém, không đủ mạnh, kém với context dài, không theo chỉ dẫn hay không an toàn. Một quyết định gọi tool sai sẽ **tích luỹ lỗi** qua các vòng sau, vì mọi thứ quay lại context window. Chưa có cách đánh giá hệ thống nào được thống nhất. Cách tốt nhất hiện nay là **đánh giá riêng từng năng lực** của LLM: chọn tool, suy luận, an toàn, nhớ lại từ context. Xem thêm mục "Đánh giá agent và các framework" ở [bài giảng tuần 3](06-ai-agent-workflow-tool-calling-va-mcp.md).

### Làm sao giảm độ trễ (10 giây trở lên)?

Khi các bạn chạy cục bộ trên CPU, hệ thống sẽ chậm. Chuyển sang GPU như H100 sẽ nhanh hơn rất nhiều (các bạn có thể thử model nhỏ trên Google Colab có GPU để thấy khác biệt). Perplexity nhanh vì dùng nhiều máy và GPU mạnh. Khi có nhiều request đồng thời thì cần thêm GPU và một load balancer để phân phối. Agent và thinking model vốn chậm hơn vì có vòng lặp: deep research có thể mất 20 phút trở lên, nút thắt là việc qua lại giữa tìm kiếm web, thu kết quả, gửi cho LLM và LLM suy nghĩ.

### Streaming token hoạt động thế nào?

Cách đơn giản nhất là sinh xong hết rồi mới hiện. Streaming (như ChatGPT) là hiện từng token ngay khi model sinh ra, với điều kiện không phải thinking model đang ở pha suy nghĩ. Đây là chuyện UI, không đổi logic của agent. Nó tự nhiên vì model vốn sinh từng token một.

### Có cache context không?

![vLLM: Automatic Prefix Caching](tai-lieu/07-xay-dung-agent-tim-kiem-va-hoi-dap-web/slides/41-141m12s.jpg)

Hệ thống production gần như luôn có caching. Hệ thống giữ cache các phần context hay gặp. Nếu một phần context đã thấy trước đó thì không phải tính lại key, value mà lấy từ cache, nên nhanh hơn. Dùng API cũng rẻ hơn vì phần được cache tính giá thấp hơn. Để hiểu cách hệ thống nhận ra phần trùng, hãy đọc trang **vLLM Automatic Prefix Caching**: vLLM băm mỗi block KV cache theo token trong block và token của phần prefix trước nó.

### Agent đã được dùng thực tế ở đâu?

Ví dụ rõ ràng nhất là **deep research** (Anthropic, OpenAI, Google, Grok đều có), về bản chất là hệ multi-agent. Ngoài ra có **agent mode** kết hợp deep research với thao tác trên giao diện đồ hoạ, và các trợ lý lên kế hoạch du lịch.

## Tóm tắt

- **Agent = LLM + vòng lặp + tập hàm** (thêm memory là lịch sử hội thoại). Bộ não là LLM, phần mềm chỉ điều phối.
- **Môi trường:** conda `web_agent` (LangChain 0.3.x cố định, `ddgs`, `openai`, FastAPI) và Ollama chạy cục bộ.
- **Tool calling tự viết:** viết hàm → system prompt quy định định dạng `TOOL_CALL:{"name": ..., "args": {...}}` + `TOOLS_SPEC` → gọi `client.chat.completions.create` qua endpoint OpenAI của Ollama (`http://localhost:11434/v1`) → parse bằng regex, `json.loads`, gọi `globals()[fn_name](**args)`.
- **Chuẩn hoá:** quy ước type hint và docstring; `to_schema(fn)` dùng `inspect.signature` để sinh schema (name, description, parameters, required) cho mọi hàm, gửi `json.dumps(list_schema)` trong system message.
- **Kích thước model quyết định:** Gemma3 1B làm được ví dụ đơn giản nhưng hỏng khi schema phức tạp hơn; Llama 3.2 3B tốt hơn và gọi được hai tool; agent LangChain cần `gemma3` latest hoặc `llama3`. Thử họ Qwen và lọc model có nhãn **Tools** trên Ollama, chọn model lớn nhất máy chạy được.
- **LangChain:** `@tool` + `ChatOllama` + `initialize_agent(tools, llm, agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=True)` + `agent.invoke({"input": ...})`. Tool phải nhận một tham số và có docstring, nên dùng hàm bọc (`get_weather`, `web_search`). LangChain tự dựng system prompt ReAct và tìm `Action:`, `Final Answer:`; model yếu gây lỗi output parsing.
- **Web search:** `DDGS().text(query, max_results=10)` trả tiêu đề và link. Agent tìm, quan sát, tìm tiếp rồi trả lời, nhưng chất lượng phụ thuộc vào nguồn: context engineering và bước kiểm chứng là điều làm nên khác biệt của Perplexity.
- **UI:** backend FastAPI (`POST /ask` gọi `agent.invoke`, CORS cho `localhost:5173`) chạy bằng `uvicorn app:app --reload --port 8000` trong thư mục `backend`; frontend React chạy bằng `npm run dev`.
- **Mở rộng:** MCP giảm tích hợp từ N×M xuống N+M nhờ chuẩn hoá, dùng trong LangChain qua `langchain-mcp-adapters`; nhiều tool thì dùng retrieval chọn top tool; production cần GPU, load balancer, prefix caching; đánh giá agent nhiều bước còn khó, nên đánh giá riêng từng năng lực của LLM.

---

[← Bài trước](06-ai-agent-workflow-tool-calling-va-mcp.md) · [Mục lục](README.md) · [Bài tiếp →](08-reasoning-model-va-inference-time-scaling.md)
