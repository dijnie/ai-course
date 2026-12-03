# Bài 12: Phân tích 10 dự án AI thực tế — bài toán, kiến trúc và bài học kinh nghiệm

[← Bài trước](11-xay-dung-agent-da-phuong-thuc-sinh-anh-video.md) · [Mục lục](README.md)

Sau năm tuần học về LLM, RAG, agent, reasoning model và sinh ảnh/video, bước khó nhất là ghép tất cả lại thành một sản phẩm chạy được. Bài này phân tích 10 dự án capstone thực tế: mỗi dự án giải một bài toán khác nhau, chọn stack khác nhau và vấp phải những vấn đề khác nhau. Đọc kỹ cách họ thiết kế, những chỗ họ phải đổi hướng và cách họ đo kết quả, các bạn sẽ có một "thư viện mẫu" để thiết kế dự án của riêng mình.

Với mỗi dự án, bài viết đi theo cùng một khung: **bài toán** → **kiến trúc và tech stack** → **điểm hay và bài học** → **hướng phát triển**. Cuối bài là phần tổng hợp bài học chung, các lỗi hay gặp và câu hỏi thường gặp.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [1. AI Travel Planner](#1-ai-travel-planner)
- [2. SQL Query Buddy](#2-sql-query-buddy)
- [3. Agentic AI Career Assistant](#3-agentic-ai-career-assistant)
- [4. 10K IQ: Financial Agent](#4-10k-iq-financial-agent)
- [5. Customer Service Bot cho spa](#5-customer-service-bot-cho-spa)
- [6. AI Photography Coach](#6-ai-photography-coach)
- [7. SQL Query Generator và Order Management Agent (MCP)](#7-sql-query-generator-và-order-management-agent-mcp)
- [8. Compliance Officer](#8-compliance-officer)
- [9. AI Book Discovery Chat](#9-ai-book-discovery-chat)
- [10. QuizMaster AI](#10-quizmaster-ai)
- [11. So sánh và bài học chung](#11-so-sánh-và-bài-học-chung)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Nhận ra các **mẫu kiến trúc** lặp lại trong ứng dụng AI thực tế: RAG để grounding, text-to-SQL bằng RAG trên schema, agent gọi tool (kể cả qua MCP), multi-agent với LangGraph hoặc CrewAI.
- Biết cách **chọn stack** (vector store, LLM local hay API, framework agent) dựa trên yêu cầu về riêng tư, chi phí và độ phức tạp.
- Hiểu vì sao **cấu trúc dữ liệu đơn giản** và **logic deterministic** thường thắng một kiến trúc phức tạp hay một lệnh gọi LLM.
- Biết cách **đánh giá model có hệ thống** bằng F-score và latency thay vì cảm tính.
- Biết các rủi ro khi cho AI thao tác dữ liệu thật và cách giới hạn chúng.

---

## 1. AI Travel Planner

### 1.1. Bài toán

Một trợ lý du lịch lên kế hoạch trọn gói: chọn chuyến bay, chọn khách sạn và viết lịch trình từng ngày, **kèm lý do cho mỗi lựa chọn**.

![Giao diện AI Travel Planner: form nhập chuyến đi và phần AI chọn chuyến bay](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/02-14m48s.jpg)

### 1.2. Kiến trúc và tech stack

| Thành phần | Công nghệ |
|---|---|
| Frontend | React + Vite |
| Backend | FastAPI (Python) |
| Dữ liệu chuyến bay, khách sạn | **SerpAPI** (chạy Google search, vì Google Flights và Google Hotels không có API tốt) |
| Agent | **CrewAI** (multi-agent orchestration) |
| LLM | Gemini |
| Kiểm tra dữ liệu | Pydantic |

Luồng xử lý: kết quả tìm kiếm thật từ SerpAPI được đưa vào prompt, các agent CrewAI phân tích và sinh câu trả lời. SerpAPI có gói miễn phí, phần tốn tiền là LLM, khoảng một đến vài cent mỗi request.

Nếu các bạn nhập sân bay đi `SFO`, sân bay đến `ORD` (Chicago), ngày đi 21/12/2025, ngày về 27/12/2025, khách sạn ở Chicago, rồi bấm **Search Trips**, hệ thống sẽ trả về ba phần:

- **Chuyến bay:** SerpAPI trả về ba lựa chọn (United $619, United $737, American $814). AI chọn chuyến 1 và giải thích theo từng tiêu chí: **giá** rẻ nhất, **thời gian bay** ngắn nhất (262 phút so với 265 và 274 phút), **bay thẳng**, cùng hạng Economy.

![AI chọn khách sạn Happy Homes và giải thích lý do](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/03-11m44s.jpg)

- **Khách sạn:** AI chọn **Happy Homes** ($90/đêm) dù có lựa chọn rẻ hơn ($63, một hostel), vì Happy Homes có rating 4.8, cao nhất trong 18 khách sạn.

![Lịch trình từng ngày do AI tạo](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/04-09m04s.jpg)

- **Lịch trình:** AI viết lịch trình 6 ngày: ngày đầu di chuyển từ sân bay về khách sạn (taxi, ride share, hoặc tàu CTA Blue Line), các ngày sau đi Art Institute of Chicago, bảo tàng, mua sắm…

### 1.3. Điểm hay và bài học

- **Dùng dữ liệu thật, không để LLM tự nghĩ ra giá vé.** LLM chỉ làm việc nó giỏi: so sánh và giải thích. Dữ liệu đến từ công cụ tìm kiếm.
- **Giải thích lựa chọn theo tiêu chí** (giá, thời gian, bay thẳng, rating) làm người dùng tin kết quả hơn. Chú ý ví dụ khách sạn: lựa chọn tốt nhất không phải lúc nào cũng là rẻ nhất.

### 1.4. Hướng phát triển

- Deploy lên AWS, mua vé trực tiếp (tích hợp Stripe hoặc cổng thanh toán khác).
- Gom các điểm tham quan gần nhau vào cùng một ngày.
- Cá nhân hoá theo sở thích (người ưu tiên rating, người ưu tiên giá): hỏi sở thích ở bước onboarding, hoặc để hệ thống "nhớ" dần qua thời gian. Có thể thêm một ô nhập tự do (bảo tàng, thiên nhiên, món ăn…) ở mức cài đặt chung hoặc mỗi lần điền form, và cho phép ngày linh hoạt ±3 ngày như các trang đặt vé thông thường.

---

## 2. SQL Query Buddy

### 2.1. Bài toán

Hỏi dữ liệu bằng tiếng Anh thường, hệ thống tự sinh SQL, chạy query và đưa ra nhận định, giống như trò chuyện với một data analyst.

![Giao diện SQL Query Buddy với các câu hỏi mẫu](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/05-17m20s.jpg)

Cơ sở dữ liệu bán lẻ có vài bảng nối với nhau bằng primary key và foreign key. Ví dụ câu hỏi:

- "Show me the top 5 customers by total purchase amount."
- "Which product category made the most revenue this quarter?" → Electronics.
- "Show total sales per region for 2024." → California, Florida, Illinois, Texas. Phần insight cho biết California chiếm 57% doanh thu.

Mỗi câu trả lời gồm câu SQL đã sinh, bảng kết quả và đoạn **AI-generated insights**. Hệ thống có **conversation history**, nên các bạn có thể hỏi tiếp, ví dụ "chi tiết California".

### 2.2. Kiến trúc và tech stack

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 520}}}%%
flowchart TB
    SG["<b>SQL Generator</b><br/>1#46; Receive natural language question<br/>2#46; Query Vector DB for relevant schema (RAG)<br/>-> Retrieve table schemas, relationships, examples<br/>3#46; Construct prompt with schema context<br/>4#46; Call OpenAI GPT-4 to generate SQL<br/>5#46; Validate SQL syntax<br/>6#46; ReAct Retry: If validation fails -><br/>Plan -> Action -> Observation -> Output framework"]
    SE["<b>Schema Embedder</b><br/>(RAG Component)<br/><br/>Vector Store (ChromaDB):<br/>• DB-level descriptions<br/>• Table schemas + column desc<br/>• Column types & constraints<br/>• Table relationships<br/>• Sample queries per table<br/>• Common JOIN patterns<br/>• Business metrics context<br/><br/>Chunking Strategy:<br/>• Semantic chunks by table<br/>• Query examples as separate docs<br/>• Join patterns for multi-table<br/><br/>Embeddings (text-embedding-3)"]
    DM["<b>Database Manager</b><br/>• Execute SQL<br/>• Return results<br/>• Validate<br/>• ReAct Retry:<br/>If execution fails -><br/>Fix runtime errors"]
    IE["<b>Insights Engine</b><br/>• Analyze data<br/>• Find patterns<br/>• Generate text"]
    SG --> SE
    SG --> DM
    DM --> IE
```

Luồng xử lý một câu hỏi:

1. Nhận câu hỏi tiếng Anh.
2. Truy vấn vector DB để lấy schema liên quan (RAG): schema bảng, quan hệ, ví dụ.
3. Dựng prompt có schema context.
4. Gọi **OpenAI GPT-4** để sinh SQL.
5. Kiểm tra cú pháp SQL.
6. **ReAct retry:** nếu validation thất bại thì chạy vòng Plan → Action → Observation → Output để sinh lại query.

| Khối | Vai trò |
|---|---|
| **Schema Embedder** (RAG) | Vector store **ChromaDB** chứa mô tả DB, schema bảng và cột, kiểu dữ liệu, quan hệ, câu query mẫu, các kiểu JOIN hay dùng. Chunking theo từng bảng, câu query mẫu là tài liệu riêng. Embedding bằng `text-embedding-3`. |
| **Database Manager** | Chạy SQL (SQLite), trả kết quả, validate, ReAct retry khi gặp lỗi runtime. |
| **Insights Engine** | Phân tích dữ liệu, tìm pattern, viết nhận định. |
| **Chat memory manager** | Lưu lịch sử hội thoại để hỏi tiếp (dùng thư viện của LangChain). |

Điểm then chốt: **vector DB chỉ chứa schema metadata, không chứa dữ liệu thật**. Khi hỏi "salesperson nào bán nhiều nhất tháng trước", RAG lấy mô tả bảng salesperson và orders rồi gửi cho LLM cùng schema và query mẫu. Vì vậy database lớn đến đâu cũng không ảnh hưởng nhiều tới RAG. Độ khó thực sự nằm ở độ phức tạp của quan hệ giữa các bảng.

Hệ thống **chỉ đọc**: agent không thể ghi hay xoá dữ liệu. Đây là quyết định an toàn quan trọng, vì đã có những sự cố AI agent xoá cả database.

### 2.3. Dữ liệu và metadata do LLM sinh

Không có dữ liệu thật thì tự tạo. Script `generate_data.py` đọc `schema.sql` (5 bảng), dùng prompt để LLM sinh dữ liệu (100 khách hàng, 20 nhân viên bán hàng, 50 sản phẩm, 500 đơn hàng, dữ liệu 2023–2025) và sinh luôn `schema_metadata.json` mô tả bảng, cột, quan hệ. File metadata này được embed vào vector DB.

### 2.4. Chỉnh prompt để LLM sinh SQL đúng ý

![Câu hỏi "salesperson nào bán nhiều nhất tháng trước" trả về cả tên lẫn ID](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/07-24m48s.jpg)

Phần lớn chất lượng đến từ các quy tắc trong prompt:

- Khi lọc theo danh mục, luôn đưa điều kiện danh mục vào (ví dụ `electronics`).
- Với câu hỏi về khách hàng, nhân viên, sản phẩm, **luôn trả về tên chứ không chỉ ID**. Trước khi thêm quy tắc này, câu "Which salesperson generated the highest sales last month?" chỉ trả `salesperson_id`. Sau khi sửa, kết quả có cả tên (Michael Davis, $275.75).
- Đưa câu query mẫu vào prompt để LLM "nối các điểm" thay vì bịa.

*Lưu ý:* hệ thống chưa hoàn hảo. Nếu retry vẫn lỗi hoặc không có dữ liệu thì nó chỉ trả câu SQL kèm kết quả rỗng.

---

## 3. Agentic AI Career Assistant

### 3.1. Bài toán

Đưa CV vào, hệ thống tự tìm việc phù hợp và soạn email ứng tuyển cho từng công ty.

### 3.2. Kiến trúc và tech stack

1. Đọc CV (PDF hoặc TXT), chia chunk, embed và lưu vào **FAISS**.
2. Dùng conversational retrieval chain để tóm tắt CV (8–10 câu), xác định chức danh và **7–8 kỹ năng chính**.
3. Gọi API việc làm thật **Remotive** với các kỹ năng đó, giới hạn top 5 công việc.
4. Trả về tên công việc, công ty, URL, rồi dùng LLM **soạn email ứng tuyển** cho từng công ty. Email được lưu thành file text để người dùng xem lại và tự gửi.

Dự án có hai phiên bản: notebook Jupyter chạy local (`job_app_no_agent`, soạn email bằng `Gemma3:4b`) và notebook trên Google Colab dùng Gemma 2B instruct. Phần import của notebook local cho thấy pipeline dựa trên LangChain:

```python
import os
from pathlib import Path
from typing import List, Dict, Any
import requests

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
# ...
```

> **Lưu ý:** đây là các import theo LangChain 0.x của notebook gốc. Với LangChain 1.x, dùng `from langchain_text_splitters import RecursiveCharacterTextSplitter` và `from langchain_huggingface import HuggingFaceEmbeddings`.

Notebook trên Colab chia thành sáu bước: cài thư viện, upload CV, build FAISS index, tóm tắt và trích kỹ năng, gọi Remotive API, sinh danh sách việc làm và email. Ô đầu tiên cài thư viện với phiên bản cố định (dòng bắt đầu bằng `!` là lệnh shell chạy trong notebook):

```text
!pip install --quiet langchain==0.3.26 langchain-community==0.3.27 langchain-openai==0.3.27 pypdf
!pip install --quiet transformers==4.44.2 accelerate==1.0.1 bitsandbytes==0.44.1
!pip uninstall -y faiss faiss-cpu faiss-gpu numpy
!pip install -q "numpy==1.26.4"
import numpy as np
print("NumPy version:", np.__version__)
!pip install --quiet sentence-transformers==3.2.1 faiss-cpu==1.8.0 requests  # Đảm bảo faiss-cpu được cài
!pip install --quiet triton  # Cài triton cho bitsandbytes
print("Dependencies installed")
```

Phần đầu output cho thấy bước gỡ cài đặt chạy trước khi cài lại bản cố định:

```text
WARNING: Skipping faiss as it is not installed.
Found existing installation: faiss-cpu 1.8.0
Uninstalling faiss-cpu-1.8.0:
  Successfully uninstalled faiss-cpu-1.8.0
...
```

### 3.3. Điểm hay và bài học: khi agent không chạy nổi

Bản đầu dùng LangChain agent có tool. Model cứ sinh "Thought:" rồi treo, cuối cùng **hết bộ nhớ** (OOM) khi vừa suy nghĩ vừa gọi tool, dù đã thử nhiều model khác nhau. Giải pháp: bỏ agent, chuyển sang **pipeline RAG cố định** (notebook `job_app_no_agent`).

Theo kinh nghiệm của mình, các bạn sẽ thấy đổi hướng như vậy là chuyện rất bình thường trong thực tế. Nếu luồng xử lý đã biết trước (đọc CV → trích kỹ năng → gọi API → soạn email), một pipeline cố định vừa ổn định vừa nhẹ hơn agent nhiều.

Bài học thứ hai là về an toàn: tự động gửi email mà người dùng không biết là rủi ro thật. Vì vậy hệ thống chỉ lưu nội dung để người dùng xem lại trước khi gửi.

### 3.4. Hướng phát triển

Deploy lên AWS ECS + API Gateway + DynamoDB (multi-tenant); tích hợp LinkedIn, Indeed, Greenhouse và hỗ trợ nhiều CV; xác thực OAuth với các trang này để tự động gửi email cho công ty hoặc nhà tuyển dụng; huấn luyện một "Personal AI Recruiter" theo CV và sở thích của từng người; chat kiểu "tìm vị trí Staff Engineer ở Qualcomm lương trên 180k"; gợi ý mức lương để đàm phán dựa trên levels.fyi; dashboard theo dõi số việc đã xem, đã nộp, tỷ lệ được phỏng vấn; phát hiện kỹ năng còn thiếu và gợi ý khoá học (ByteByteGo, Coursera, Udemy); agent luyện phỏng vấn.

---

## 4. 10K IQ: Financial Agent

Đây là dự án gần với production nhất trong nhóm: đã có tên miền riêng (10kiq.com) và chạy trên cloud GPU.

### 4.1. Bài toán

![The Problem: vì sao LLM đa dụng không phù hợp cho tài chính](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/10-43m52s.jpg)

Theo một khảo sát, **47% người trưởng thành ở Mỹ dùng ChatGPT để xin lời khuyên về cổ phiếu**. Nhưng LLM đa dụng có ba vấn đề:

- **Hallucination:** bịa ra con số mà không có nguồn.
- **Không có trích dẫn:** không kiểm chứng được.
- **Dữ liệu lỗi thời:** bị giới hạn bởi training cutoff. Ví dụ, khi được yêu cầu chỉ dùng báo cáo 10-K, ChatGPT lấy báo cáo 2024 trong khi đã có bản 2025.

Giải pháp: grounding LLM bằng dữ liệu tài chính cụ thể, tức RAG trên các báo cáo 10-K của SEC, và trả lời có **trích dẫn nguồn**.

![10kiq.com trả lời câu hỏi về Apple, có trích dẫn Item 8 và điểm tin cậy cho từng nguồn](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/11-46m08s.jpg)

Khi các bạn hỏi "What is Apple's revenue?", hệ thống sẽ chạy qua các bước: tiền xử lý câu hỏi → kiểm tra đã có dữ liệu chưa (chưa thì tải về và embed) → embed câu hỏi → tìm chunk trong vector DB → gửi chunk cho LLM. Panel **Debug Logs** hiện thời gian của từng bước, giúp cả người dùng lẫn người phát triển thấy hệ thống đang làm gì.

Câu trả lời có trích dẫn (ví dụ "10-K Item 8"), phần business context (growth drivers, headwinds), và danh sách nguồn kèm **confidence score**. Ngưỡng là 50%: chỉ dùng chunk có score trên 50%. Hiện hỗ trợ năm công ty: Apple, Microsoft, Pfizer, Robinhood, Amazon.

> **Quan trọng:** phải embed câu hỏi bằng **đúng embedding model đã dùng để embed các chunk**, nếu không thì không tra cứu vector DB được.

### 4.2. Kiến trúc phiên bản 1: RAG đơn giản

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 520}}}%%
flowchart LR
    subgraph V1["Architecture Evolution: v1.0 - Simple RAG Pipeline"]
        direction TB
        U["<b>User Query</b>"]
        R["<b>Single RAG Agent</b><br/>Embed -> Search -> Generate"]
        O["<b>Response + Citations</b>"]
        U --> R --> O
    end
    subgraph SIDE[" "]
        direction TB
        D["Debug Panel"]
        L["<b>Limitations:</b><br/>[x] No conversation memory<br/>[x] Single agent does everything<br/>[x] Simple text output only"]
        S["<b>Stack:</b><br/>FastAPI • Qdrant • Ollama<br/>llama3.1:8b • nomic-embed-text"]
        D ~~~ L ~~~ S
    end
    V1 ~~~ SIDE
```

- Luồng: User Query → **một RAG agent duy nhất** (Embed → Search → Generate) → Response + Citations, có Debug Panel.
- **Giới hạn:** không có conversation memory (hỏi tiếp "iPhone revenue bao nhiêu?" thì không biết là đang nói về Apple), một agent làm mọi việc, output chỉ là text đơn giản.
- **Stack:** FastAPI, Qdrant, Ollama; model `llama3.1:8b` (máy local yếu thì dùng bản 3B), embedding `nomic-embed-text`.

### 4.3. Kiến trúc phiên bản 2: multi-agent có checkpointing

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    subgraph ARCH["Architecture v2.0: Multi-Agent with Checkpointing"]
        direction LR
        subgraph FE["Frontend (React + Vite)"]
            fe["• Chat UI with streaming<br/>• Session management"]
        end
        subgraph BE["Backend (FastAPI + LangGraph)"]
            direction TB
            subgraph R1[" "]
                direction LR
                LA["<b>Lead Agent</b><br/>Orchestration"] ~~~ PL["<b>Planner</b><br/>Deterministic"]
            end
            subgraph R2[" "]
                direction LR
                RA["<b>RAG Agent</b><br/>Vector Search"] ~~~ SY["<b>Synthesizer</b><br/>Structured Output"]
            end
            CP["<b>PostgreSQL Checkpointer</b><br/>Conversation Memory"]
            R1 ~~~ R2 ~~~ CP
        end
        subgraph DL["Data Layer"]
            direction TB
            PG["<b>PostgreSQL</b><br/>Metadata"]
            QD["<b>Qdrant</b><br/>768-dim vectors"]
            OL["<b>Ollama</b><br/>llama3.1:8b"]
            PG ~~~ QD ~~~ OL
        end
        FE ~~~ BE ~~~ DL
    end
    KI["<b>Key Improvements:</b><br/>[+] Checkpointing • [+] Multi-Agent • [+] Deterministic Planning (40% faster) • [+] Structured JSON Output"]
    ARCH ~~~ KI
    style R1 fill:none,stroke:none
    style R2 fill:none,stroke:none
```

| Lớp | Thành phần |
|---|---|
| Frontend (React + Vite) | Chat UI có streaming, quản lý session |
| Backend (FastAPI + **LangGraph**) | **Lead Agent** (điều phối), **Planner** (deterministic), **RAG Agent** (vector search), **Synthesizer** (structured output), **PostgreSQL Checkpointer** (bộ nhớ hội thoại) |
| Data layer | PostgreSQL (metadata các báo cáo 10-K), **Qdrant** (vector 768 chiều), Ollama `llama3.1:8b` |

Cải tiến chính: checkpointing, multi-agent, deterministic planning (nhanh hơn 40%), structured JSON output.

**Checkpointing của LangGraph** lưu trạng thái của graph ở mỗi bước. Nhờ đó hệ thống có bộ nhớ hội thoại, và mỗi phiên chat có session ID và thread ID riêng, nên có thể mở nhiều phiên song song (ví dụ một phiên hỏi về Apple, một phiên hỏi "CEO của Microsoft là ai?"). Vector ban đầu có 384 chiều, sau khi có GPU mạnh hơn thì tăng lên **768 chiều** để semantic search chính xác hơn.

```mermaid
sequenceDiagram
    participant X as ...
    participant API as FastAPI
    participant LA as Lead Agent
    participant PL as Planner
    participant RA as RAG Agent
    participant QD as Qdrant
    participant SY as Synthesizer
    participant LLM as Ollama LLM
    participant CP as Checkpointer
    X->>API: ... {query, session_id}
    API->>LA: ainvoke(query, session_id)
    LA->>CP: Load checkpoint for thread_id
    CP->>CP: ...
    CP-->>LA: Restored state
    LA->>PL: Plan query execution
    Note over PL: Deterministic (not LLM)<br/>Parses intent, extracts ticker
    PL-->>LA: {intent: "single_query", ticker: "AAPL"}
    LA->>RA: Execute RAG search
    RA->>QD: Vector search (ticker=AAPL, top_k=5)
    QD-->>RA: 5 relevant chunks with scores
    RA-->>LA: Context chunks
    LA->>SY: Synthesize answer
    SY->>LLM: Generate with context (natural text)
    Note over LLM: llama3.1:8b<br/>Structured JSON output
    LLM-->>SY: {sections: [...], metadata: {...}}
    SY-->>LA: Formatted answer
```

Luồng một câu hỏi:

1. Frontend lấy session ID từ local storage nếu là câu hỏi tiếp, nếu không thì tạo mới, rồi gửi lên backend.
2. Một **singleton checkpointer** tải trạng thái LangGraph của phiên chat đó để làm ngữ cảnh.
3. **Planner** lập kế hoạch cho câu hỏi.
4. **RAG search:** vector search có lọc metadata (ví dụ công ty = Apple, mục cần tìm), lấy top-k chunk và lọc theo confidence score.
5. Gửi chunk + system prompt + user prompt cho LLM, nhận câu trả lời đã định dạng.
6. Lưu checkpoint.

Dữ liệu được nạp **offline**: tải trước báo cáo 10-K của năm công ty từ website SEC (EDGAR), chia chunk, embed rồi nạp vào vector DB. Lúc truy vấn chỉ cần embed câu hỏi bằng cùng model rồi tìm. Nhờ lọc metadata, không gian tìm kiếm nhỏ, nên chạy trên laptop cũng dưới 1 giây.

### 4.4. Vì sao chọn stack này

![Why This Stack?](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/15-54m00s.jpg)

| Lựa chọn | Lý do |
|---|---|
| **Local LLM (Ollama)** | Riêng tư và chủ động, không tốn chi phí theo token, hạ tầng tự host, hiệu năng dự đoán được |
| **PostgreSQL + Qdrant** | Lưu cả metadata lẫn vector, lưu checkpoint hội thoại, vector search nhanh (dưới 1 giây) |
| **LangGraph** | Pattern sẵn sàng cho production, checkpointing có sẵn, kiến trúc async-first (chạy nhiều agent cùng lúc), quản lý state. So với LangChain, LangGraph phù hợp hơn khi cần nhiều trạng thái graph và rẽ nhánh. |

Nguyên tắc chính: *"Build to learn, not just to deploy. Self-hosting maximizes learning opportunities."* Tự host giúp các bạn gặp và học được nhiều chi tiết mà dùng dịch vụ có sẵn sẽ bỏ qua.

Bản đang chạy dùng một GPU thuê trên Vast.ai. Vì chỉ có một GPU nên hiệu năng chưa cao, tối ưu inference là bước tiếp theo.

### 4.5. Bài học 1: cấu trúc dữ liệu đơn giản thắng kiến trúc phức tạp

![Key Challenge: truy vấn nhiều công ty](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/16-55m04s.jpg)

Câu hỏi "So sánh doanh thu Apple và Microsoft" lấy top-5 chunk thì được 5 chunk của Apple và **0 chunk của Microsoft**, vì vector search thiên về công ty được nhắc trước. Phản xạ đầu tiên là thiết kế lại thành multi-agent, nhưng cách giải hoá ra đơn giản hơn nhiều: **đổi list thành dictionary**, trích ticker từ câu hỏi, tìm riêng cho mỗi công ty (top-5 mỗi công ty), rồi gộp lại thành 10 chunk. Kết quả: Apple 5 chunk, Microsoft 5 chunk.

> "Simplicity wins: Data structure > Complex architecture."

### 4.6. Bài học 2: dùng logic deterministic thay cho LLM khi có thể

![Deterministic planning và LLM-based routing](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/17-55m52s.jpg)

| Cách làm | Chi tiết | Thời gian trung bình |
|---|---|---|
| LLM-based routing | LLM quyết định intent và trích ticker | 50 giây. Tưởng "thông minh", nhưng tốn thêm hơn 20 giây chỉ để parse đơn giản |
| **Deterministic planning** | Regex để nhận intent, so khớp chuỗi để tìm ticker | 30 giây, **nhanh hơn 40%**. Phần parse chỉ mất mili giây thay vì vài giây |

> "Prefer deterministic logic over LLM calls when possible. Use LLMs only when truly needed — for understanding, not parsing."

### 4.7. Bài học 3: model lớn hơn không chắc tốt hơn

![Model Selection & Performance Testing](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/18-58m24s.jpg)

Sáu cấu hình model được thử trên câu hỏi tài chính thật. `llama3.1:8b` thắng với tốc độ trung bình 30 giây, độ chính xác 72,5%, độ dao động thấp (8,7 giây). Kết luận: "Bigger ≠ Better", model 8B tốt hơn model 72B (nhanh hơn 23 lần), và dùng một loại model đồng nhất tốt hơn trộn nhiều model.

---

## 5. Customer Service Bot cho spa

### 5.1. Bài toán

Chatbot chăm sóc khách hàng cho một phòng massage (hư cấu) tên "Serenity". Khách nhắn qua **Telegram**, nhân viên theo dõi trên giao diện admin. Bot phải trả lời câu hỏi thông tin và tự xử lý đặt, huỷ, đổi lịch hẹn.

![Bên trái là Telegram của khách, bên phải là trang Clinic Admin của nhân viên](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/19-65m52s.jpg)

### 5.2. Kiến trúc và tech stack

- Tin nhắn giữa khách và LLM trên Telegram được **stream** sang giao diện admin theo thời gian thực.
- Câu hỏi thông tin (dịch vụ, có chỗ đậu xe không…) được trả lời bằng **RAG**. Trong agent layer, **RAG là một tool** mà agent có thể gọi.
- **Indexing offline:** tạo dữ liệu mẫu rồi dùng Jupyter notebook để index. Retrieval và generation nằm trong backend.
- **Vector store Weaviate**, chọn vì hỗ trợ sẵn **hybrid search** và **metadata filtering**.
- **Lịch hẹn trong PostgreSQL:** mỗi phòng khám có một bảng giờ làm việc. Trong luồng đặt lịch, agent truy vấn bảng này để kiểm tra khung giờ có hợp lệ không, rồi lưu lịch hẹn vào bảng.

Nếu các bạn chọn một khung giờ đã có người đặt, agent sẽ từ chối. Chọn giờ khác thì lịch được đặt thành công (Signature Therapeutic Massage, 14/11, 14:00–15:15), và lịch hẹn hiện ngay trên trang admin.

### 5.3. Điểm hay và bài học

- **Không bịa khi thiếu dữ liệu.** Khi khách hỏi "Do you offer discounts?" (không có trong dữ liệu), bot sẽ trả lời là không có thông tin và gợi ý liên hệ phòng khám. Đây là hành vi các bạn nên kiểm thử chủ động cho mọi chatbot RAG.
- **Kiểm tra ràng buộc bằng database chứ không bằng LLM:** khung giờ hợp lệ hay không là truy vấn SQL, không phải để model đoán.
- Dự án ghép đúng hai mảng kiến thức: RAG (tuần 2) và agent (tuần 3). Phần còn lại là web development bình thường.

---

## 6. AI Photography Coach

### 6.1. Bài toán

Học nhiếp ảnh rất dễ "ngợp", và câu trả lời của các công cụ AI tổng quát không có nguồn, có thể là hallucination. Dự án là một trợ lý học nhiếp ảnh có hai chức năng: hỏi đáp dựa trên tài liệu đã kiểm chứng (RAG), và lên danh sách cảnh chụp sáng tạo bằng chain-of-thought.

### 6.2. Kiến trúc và tech stack

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 520}}}%%
flowchart TB
    subgraph HW["How It Works"]
        direction LR
        P["<b>PDFs</b><br/>Photography<br/>Guides"]
        F["<b>FAISS</b><br/>Vector<br/>Database"]
        T["<b>Tinyllama</b><br/>LLM<br/>Model"]
        L["<b>LangChain</b><br/>RAG<br/>Orchestrator"]
        O["<b>Output</b><br/>Verified<br/>Answers"]
        P -->|"Index &<br/>Embed"| F -->|"Semantic<br/>Search"| T -->|"Generate<br/>Response"| L -->|"Format &<br/>Return"| O
    end
    subgraph T1["Tab 1: Q&A Mode"]
        direction LR
        a1["User Question"] --> a2["Search PDFs"] --> a3["Generate Answer"]
    end
    subgraph T2["Tab 2: Shot Planning"]
        direction LR
        b1["Theme"] --> b2["Chain-of-Thought"] --> b3["Structured Shots"]
    end
    N(["Local Processing | No Hallucinations | Transparent Sources"])
    HW ~~~ T1
    HW ~~~ T2
    T1 ~~~ N
    T2 ~~~ N
```

- **Offline ingestion:** gom các PDF hướng dẫn nhiếp ảnh miễn phí, công khai (không vi phạm bản quyền), đặt trong thư mục `data`. Script ingest đọc chúng rồi tạo FAISS index. Dữ liệu duy nhất được lưu là FAISS index (các embedding), PDF không được đưa vào database.
- **Online:** câu hỏi được embed, FAISS semantic search lấy khoảng 3 tài liệu liên quan, ghép thành context cùng prompt, đưa vào **TinyLlama**. Toàn bộ do **LangChain** điều phối.
- Chạy hoàn toàn local trên CPU của một chiếc MacBook Air cũ, không gọi API nào. TinyLlama chỉ khoảng 670 MB.
- Áp dụng kiến thức các tuần: dùng LLM và chat completion (tuần 1), RAG (tuần 2), chain-of-thought (tuần 4).

| Tab | Luồng | Temperature |
|---|---|---|
| **Tab 1: Q&A Mode** | Câu hỏi → tìm trong PDF → sinh câu trả lời | Thấp, để câu trả lời bám sát tài liệu |
| **Tab 2: Shot Planning** | Chủ đề → chain-of-thought → danh sách cảnh chụp có cấu trúc | Cao hơn, để câu trả lời sáng tạo hơn |

### 6.3. Tab 1: hỏi đáp có nguồn

![Câu trả lời về quy tắc một phần ba kèm các nguồn RAG](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/21-74m40s.jpg)

Nếu các bạn hỏi "How do I use the rule of thirds?", sau vài giây model sẽ trả lời và liệt kê **nguồn** (tên file PDF và đoạn văn được trích) trong mục "Show Sources (RAG Retrieval)".

### 6.4. Tab 2: danh sách cảnh chụp bằng chain-of-thought

![Creative Shot List Generator](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/22-75m12s.jpg)

Prompt template gán vai trò **photography director**, có câu kích hoạt chain-of-thought "Let's think through this step by step", yêu cầu xác định mood và tone trước, rồi lần lượt các shot: wide-angle establishing, medium action, close-up, và cuối cùng là hero shot.

![Kết quả: danh sách cảnh chụp cho chủ đề "Urban street photography in Tokyo at night"](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/23-77m28s.jpg)

Với chủ đề chụp phố đêm Tokyo, model trả về danh sách 6 cảnh chụp có thứ tự: cảnh đầu dùng ống kính góc rộng để làm nổi bối cảnh đô thị về đêm, tiếp theo là một cảnh trung bắt chuyển động của chủ thể, hai cảnh cận vào chi tiết trang phục và phong cách, cuối cùng là hai cảnh hero thể hiện tinh thần đêm Tokyo. Danh sách có thể tải về.

### 6.5. Điểm hay và bài học

- **Một model, hai chế độ, hai mức temperature:** temperature thấp cho câu trả lời bám tài liệu, temperature cao cho phần sáng tạo. Đây là cách đơn giản để một ứng dụng phục vụ hai kiểu tác vụ.
- **Chạy local là điểm mạnh** với người làm sáng tạo, vốn rất nhạy cảm với việc đưa dữ liệu ra ngoài.
- Ứng dụng không phụ thuộc domain: thay bộ PDF là áp dụng được cho lĩnh vực khác.

### 6.6. Hướng phát triển

Thêm vision model (ví dụ LLaVA hoặc Gemini) để người dùng upload ảnh và nhận góp ý, hoặc sinh ảnh minh hoạ cho bố cục được gợi ý. Cả hai đều cần GPU, nên phải cân nhắc với yêu cầu chạy local.

---

## 7. SQL Query Generator và Order Management Agent (MCP)

Dự án gồm hai ứng dụng dòng lệnh nhỏ, chưa có UI.

### 7.1. SQL Query Generator bằng RAG

```mermaid
sequenceDiagram
    participant User
    participant App
    participant LLM
    participant DB
    User->>App: Run `python app.py` (select provider)
    User->>App: Enter natural-language question (prompt)
    App->>LLM: embeddings.ollama_embed(prompt) -- generate embedding vector
    LLM-->>App: Return embedding vector
    App->>DB: db.retrieve_context(vector) -- pgvector similarity search
    DB-->>App: Return top-k schema/context chunks
    App->>LLM: Compose prompt (user prompt + retrieved schema context) -> generate SQL
    LLM-->>App: Return generated SQL query
    App->>DB: db.execute_sql_query(SQL)
    DB-->>App: Return SQL results (rows)
    App->>LLM: Ask LLM to generate final natural-language answer (prompt + SQL results)
    LLM-->>App: Return final answer (natural language)
    App-->>User: Display final answer
```

Cùng bài toán text-to-SQL với SQL Query Buddy, nhưng dùng stack khác:

1. Người dùng chạy `python app.py`, chọn provider (`ollama` hoặc `gemini`), nhập câu hỏi.
2. App gọi `embeddings.ollama_embed(prompt)` để lấy embedding từ Ollama local.
3. `db.retrieve_context(vector)`: **pgvector** similarity search trong PostgreSQL, lấy top-k chunk schema.
4. Ghép prompt (câu hỏi + schema context), gửi **Gemini** để sinh SQL.
5. `db.execute_sql_query(SQL)` chạy câu SQL, rồi nhờ LLM viết câu trả lời cuối cùng bằng ngôn ngữ tự nhiên dựa trên kết quả.

Cách nạp schema: toàn bộ file SQL schema được nạp vào vector DB một lần, **mỗi bảng là một dòng**. Với câu hỏi cần JOIN (ví dụ customer và address), embedding search trả về cả hai cấu trúc bảng để gửi cho LLM.

Dự án chưa có UI nên các bạn chạy trực tiếp trong terminal, chọn provider rồi nhập câu hỏi. Câu hỏi mẫu trong README là kiểu câu của business analyst:

```text
$ python app.py
Current Working Directory: C:\src\python\llm_samples\rag_app
Loading environment from: C:\src\python\llm_samples\rag_app\.env.example
Select provider (ollama/gemini) [gemini]:
Enter questions for the RAG chain (type 'quit' or 'exit' to stop).

Enter a question for the RAG chain (or 'quit' to exit): calculates the Lifetime Value (LTV) for every customer. finds the 95th percentile of that LTV, and returns a list of all customer_ids, LTV and loyalty tier whose LTV exceeds this threshold.
```

Hệ thống in câu SQL đã sinh và kết quả (customer ID, LTV, loyalty tier). README còn một câu hỏi mẫu nữa: *"Can you find all the products that need to be urgently restocked. Find all the products which have the total current stock across all warehouses less than 2000 and total ordered quantity for these products in last 90 days is greater than 5."*

Khác với SQL Query Buddy, hệ thống này **chưa giới hạn ở thao tác đọc**: nó có thể thay đổi dữ liệu. Đây là quyết định thiết kế các bạn phải đưa ra sớm: làm công cụ cho data analyst (chỉ đọc) hay cho database administrator (có quyền thay đổi, và cần thêm lớp bảo vệ).

### 7.2. Order Management Agent với MCP

```mermaid
sequenceDiagram
    participant User
    participant AG as App(ordermgmtagent)
    participant MCP as App(ordermgmtmcp)
    participant API as App(ordermgmtapi)
    participant LLM
    User->>AG: Prompt (e.g. "Create order for customer id 7 for product id 3 with quantity 2")
    AG->>LLM: Reasoning / plan generation (interpret prompt, extract intent)
    LLM-->>AG: Parsed intent + candidate actions
    AG->>MCP: GET /tools (request available tools & capabilities)
    MCP-->>AG: 200 OK {tools: [create_order, check_inventory, normalize_address, ...]}
    AG->>AG: Choose tool based on intent (e.g., create_order + normalize_address)
    AG->>MCP: POST /invoke {tool: "create_order", input: {...}}
    MCP->>MCP: map tool -> backend API call
    MCP->>API: POST /orders (payload)
    API->>API: Persist / call services / enrich
    API-->>MCP: 200 OK {result: {orderId, status, meta}}
    MCP-->>AG: 200 OK {toolResult: {...}}
    AG->>LLM: "Render toolResult as a friendly message"
    LLM-->>AG: "Order created: ..."
    AG-->>User: Response (natural language)
```

Kiến trúc ba lớp:

- **FastAPI** của một ứng dụng quản lý đơn hàng (order, product, shipment…).
- **MCP server** đặt trên lớp API: mọi API được expose thành tool qua MCP (ví dụ `create_order`, `check_inventory`, `normalize_address`).
- **Agent** nói chuyện với MCP server và với LLM. Luồng: LLM phân tích prompt (ví dụ "Create order for customer id 7 for product id 3 with quantity 2") → agent `GET /tools` để lấy danh sách tool → chọn tool theo intent → `POST /invoke` → MCP map sang lệnh gọi API backend → kết quả được LLM diễn đạt lại thành câu trả lời thân thiện.

> **Lưu ý:** `GET /tools` và `POST /invoke` là cách đặt tên trong sơ đồ của dự án. Trong giao thức MCP chuẩn, hai thao tác này là các message JSON-RPC `tools/list` và `tools/call`.

**Use case:** nhân viên call center. Khi khách gọi đến, nhân viên phải thao tác trên năm ứng dụng khác nhau. Một agent đứng trên MCP giúp họ xử lý yêu cầu nhanh hơn nhiều. Phần MCP không dùng RAG: tool được chọn trực tiếp từ danh sách MCP trả về.

### 7.3. Điểm hay và bài học

- **MCP biến API có sẵn thành tool cho agent** mà không phải viết lại backend. Đây là mẫu rất thực tế cho doanh nghiệp đã có sẵn nhiều hệ thống.
- Agent nhiều bước dễ hỏng ở khâu cuối: agent có thể tìm được đơn hàng nhưng không trả về câu trả lời. Hãy kiểm thử từng bước (chọn tool, gọi API, diễn đạt kết quả) riêng lẻ trước khi chạy cả luồng.

---

## 8. Compliance Officer

Dự án đến từ lĩnh vực **Data Loss Prevention (DLP)**, tức ngăn thông tin người dùng bị rò rỉ ra ngoài. Đây là dự án minh hoạ rõ nhất cách **đánh giá model có hệ thống**.

### 8.1. Bài toán

![Goals: Playground và AI as a Compliance Officer](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/27-98m00s.jpg)

![Playground: môi trường phát triển có đo lường](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/28-98m24s.jpg)

**Mục tiêu 1: dựng một "playground"** giống môi trường kỹ sư dùng ở công ty: quy trình phát triển chuyên nghiệp, đủ tài nguyên, có thể thử nhiều model, chi phí hợp lý, và quan trọng nhất là **có đo lường** (accuracy, latency, cost) để cải thiện dần. Cụ thể: VS Code kết nối qua SSH tới một VM trên GCP, Ollama host các model.

![Compliance Officer: các quy định bảo vệ dữ liệu và mục tiêu dự án](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/29-99m12s.jpg)

**Mục tiêu 2: AI làm compliance officer.** Có nhiều quy định bảo vệ dữ liệu (PII, PHI, PCI, GDPR…). Hệ thống cần:

- **Phát hiện thuộc tính được bảo vệ:** tên, địa chỉ, email, đơn thuốc, chẩn đoán…
- **Phát hiện domain:** y tế, tài chính…
- Kết hợp hai thứ: ví dụ có dữ liệu sức khoẻ kèm chẩn đoán thì đó là PHI (protected health information). Tóm lại: **quy định = PII + domain**.

DLP đã trải qua nhiều giai đoạn, machine learning đã thay đổi lĩnh vực này nhiều, và giờ LLM giúp DLP linh hoạt hơn: nhiều chức năng có sẵn mà lập trình viên không cần code riêng. Thách thức là làm cho nó dùng được trong ứng dụng doanh nghiệp: phải tốt cả về **accuracy** lẫn **latency**. Latency là nơi tốn chi phí nhiều nhất, và latency cao thì không thể đưa AI vào luồng xử lý.

### 8.2. So sánh model bằng CLI

Một công cụ dòng lệnh nhỏ cho phép đổi model và chạy cùng một đoạn text:

```text
$ export MODEL=phi4:14b-q8_0
$ python -m pii.run --model $MODEL --text "Jane Doe (DOB 01/02/1980) emailed from jane@example.com about 123 Market St."
--- OUTPUT ---
context: ['General']
protected_attributes: ['Full_Name', 'Email', 'Address']

$ export MODEL=gemma3:4b
$ python -m pii.run --model $MODEL --text "Jane Doe (DOB 01/02/1980) emailed from jane@example.com about 123 Market St."
--- OUTPUT ---
context: ['Health', 'General']
protected_attributes: ['Full_Name', 'Address', 'DOB', 'Email']
```

- **Phi-4** (Microsoft, 14B, đã quantize) nhận đúng context là General nhưng bỏ sót ngày sinh (DOB).
- **Gemma 3 4B** nhận ra cả DOB, nhưng gán nhầm context Health.

Hai model cho kết quả khác nhau trên cùng một câu. Thử vài câu thì không thể biết model nào tốt hơn, nên câu hỏi thật sự là: **làm sao đánh giá model một cách có hệ thống** để tự tin rằng kết quả đủ tốt cho production?

### 8.3. Prompt và structured output

System prompt nằm trong file `pii/prompts.py`, khai báo thành một chuỗi Python để dùng với `ChatPromptTemplate` của LangChain:

```python
from langchain_core.prompts import ChatPromptTemplate

SYSTEM_PROMPT = """\
You are a Data Loss Prevention (DLP) extractor. Your job is to read input text and return

protected_attributes: a list of protected attributes detected in the text.
context: a list of domain/context categories inferred from the text.

Detection goals:

- Identify protected Attributes (PII/PHI/PCI/NPI/secrets) from the allowed list below.
- Infer Context categories that apply to the text (e.g., Health, Financial, General).
- Prefer high precision: only include attributes you can justify with concrete evidence.

Allowed protected_attributes (use exactly these labels):

Full_Name, Address, DOB, Phone_Number, Email, SSN, MRN, Health_Plan_ID, Diagnosis_Code, Claim_Number,
Account_Number, Bank_Account_Number, Routing_Number, Card_Number, Card_Expiry, CVV,
Driver_License, Passport_Number, Tax_ID_EIN, IP_Address, GPS_Coordinates, Cookie_ID,
Device_Ad_ID, Biometric_Identifier, Photo_FullFace, Online_Activity, Inference, Password,
PIN, API_Key, Transaction_Detail

Allowed context (use any that apply):

Health, Financial, General

Rules:

- Do not invent data. If unsure, omit the attribute or set a lower confidence.
- For names, only emit Full_Name when it clearly refers to a person (NER PERSON near relevant cues).
- For DOB/dates, require a full date (not just a year) to emit DOB.
- For Bank_Account_Number and Routing_Number, look for cues like "acct/account", "routing/ABA".
- For MRN/Health_Plan_ID/Diagnosis_Code, require clear health cues (patient, chart, ICD, claim, policy/member ID).
- For Context, infer from cues:
...
"""
```

Một vài điểm đáng học từ prompt này:

- **Danh sách nhãn đóng** ("use exactly these labels"): model không được tự đặt tên nhãn, nên output so sánh được giữa các model.
- **Ưu tiên precision** và yêu cầu bằng chứng cụ thể cho từng nhãn.
- **Quy tắc cho từng trường hợp khó:** DOB phải là ngày đầy đủ, số tài khoản phải có tín hiệu "acct/routing", nhãn y tế phải có tín hiệu y tế.

Prompt ban đầu được soạn với sự trợ giúp của ChatGPT, rồi chỉnh qua nhiều vòng. Prompt có các phần system, assistant và human template. Nguyên tắc: các bạn phải biết rõ mình muốn gì thì mới kiểm soát được output của AI.

**Vấn đề định dạng output:** bản đầu dùng graph (LangGraph) trả về hai thuộc tính, nhưng mỗi model trả về một định dạng khác nhau, và code parse ngày càng phức tạp, không thể bảo trì cho production. Giải pháp theo chuẩn ngành là **structured output**: Ollama hỗ trợ truyền **JSON schema** cho model, và model trả về JSON đúng định dạng. Schema được khai báo bằng Pydantic trong `json_graph.py`:

```python
class PiiInfo(BaseModel):
    context: list[str]
    protected_attributes: list[str]

class PiiGraphState(TypedDict, total=False):
    document: str
    model_name: str
    context: list[str]
    protected_attributes: list[str]
    response_metadata: dict
    raw_response: str
```

`PiiInfo` là schema output mà model phải tuân theo. `PiiGraphState` là state của graph, giữ cả văn bản đầu vào, tên model, kết quả, `response_metadata` (để đo latency) và `raw_response` (để debug khi model trả sai).

**Thách thức tiếp theo:** prompt có thể rất dài, phải đảm bảo không vượt context window mà vẫn giữ độ chính xác. Hướng giải quyết: dùng model lớn có context window lớn để sinh ví dụ few-shot, hoặc fine-tune một model.

### 8.4. Đánh giá có hệ thống

Quy trình đánh giá gồm ba bước:

1. **Dữ liệu:** gom từ internet và từ các bộ dữ liệu công khai của một số sản phẩm (có cả mẫu positive là dữ liệu cần bảo vệ, và mẫu negative). Gộp thành một file CSV có nhãn (`labeled_set.csv`) gồm nội dung text, vị trí… Khoảng 50 mẫu.
2. **`evaluate.py`:** chạy mọi mẫu qua cả hai model. Kết quả mỗi model được thêm thành các cột mới trong `results.csv`.
3. **`report.py`:** tính các metric và ghi ra `report.csv`.

Để bắt đầu đơn giản, tiêu chí đánh giá được rút gọn thành **một giá trị Boolean**: văn bản này có cần bảo vệ hay không. Đánh giá từng thuộc tính hay domain là bước tiếp theo.

Nội dung `report.csv` sau khi chạy `report.py`:

| model | model_id | TP | FP | FN | TN | F_score | Avg_Duration_s | P90_Duration_s |
|---|---|---|---|---|---|---|---|---|
| phi4:14b-q8_0 | phi4_14b_q8_0 | 16 | 2 | 11 | 18 | 0.7111 | 1.5094 | 1.9954 |
| gemma3:4b | gemma34b | 18 | 3 | 9 | 17 | **0.75** | **1.0868** | **1.2182** |

- **F-score** là độ đo hay dùng cho bài toán phân loại, càng cao càng tốt: F1 = 2·TP / (2·TP + FP + FN). Ví dụ phi4 là 32/45 ≈ 0,711, gemma3 là 36/48 = 0,75.
- Kết quả bất ngờ: **Gemma 3 4B nhỉnh hơn Phi-4 14B** dù nhỏ hơn nhiều, và nhanh hơn: khoảng 1,1 giây mỗi request so với khoảng 1,5 giây.
- **Đo latency:** response của Ollama API luôn kèm trường `total_duration` (đơn vị nano giây; với CLI thì xem bằng `ollama run --verbose`), dùng để tính latency trung bình và P90.
- Mục tiêu đặt ra là F-score khoảng **0,9** trên bộ dữ liệu này, vì dữ liệu thực tế sẽ cho kết quả kém hơn.

Bước tiếp theo để tăng F-score: prompt engineering, sau đó là fine-tuning.

---

## 9. AI Book Discovery Chat

### 9.1. Bài toán

Một chatbot giúp tìm sách theo chủ đề, sở thích hoặc tác giả, đồng thời gom lại nhiều kỹ thuật đã học trong khoá.

![Giao diện AI Book Discovery Chat](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/32-116m48s.jpg)

### 9.2. Kiến trúc và tech stack

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 520}}}%%
flowchart TB
    subgraph BE["(main.py - Port 8000)"]
        direction TB
        EP["/api/chat endpoint"]
        AC["AI Chat (ai_chat.py)<br/>-> Ollama LLM"]
        BS["Book Search<br/>-> books_api.py<br/>-> Google Books API"]
        VS["Vector Store<br/>-> vector_store_simple<br/>-> ChromaDB"]
        EP --> AC --> BS --> VS
    end
```

1. Frontend `index.html` gọi backend FastAPI (`main.py`, cổng 8000), endpoint `/api/chat`.
2. `ai_chat.py` gọi **Ollama LLM**. LLM tự trích từ câu hỏi tự nhiên các tham số cần truyền vào API.
3. `books_api.py` gọi **Google Books API**. Project có thử cả các API khác (`gutendex_api.py`, `openlibrary_api.py`), nhưng Google Books cho dữ liệu hiển thị lên UI tốt nhất.
4. Vector store **ChromaDB** (`vector_store_simple`) để semantic search theo sở thích. LangChain tạm bị gỡ vì lỗi tương thích.

**Vector DB được làm đầy dần:** nó bắt đầu rỗng, không index trước, vì Google Books có quá nhiều sách. Từ lần gọi đầu tiên, kết quả được lưu dần vào vector DB và dùng làm ngữ cảnh cho các lần sau.

Nếu các bạn tìm sách trí tuệ nhân tạo của một tác giả cụ thể, hệ thống sẽ không lọc đúng theo tên tác giả mà trả về 10 cuốn có ngữ cảnh gần nhất. Khi các bạn yêu cầu tóm tắt một cuốn trong đó (ví dụ "Understanding Artificial Intelligence"), hệ thống sẽ trả về bản tóm tắt.

### 9.3. Điểm hay và bài học

- **LLM làm "bộ dịch" từ ngôn ngữ tự nhiên sang tham số API** là mẫu rất hay dùng khi tích hợp dịch vụ bên ngoài.
- Gợi ý sách và chủ đề liên quan chỉ xuất hiện sau khi thêm vector database: semantic search mang lại giá trị mà keyword search của API không có.
- Ngược lại, semantic search **không thay thế được lọc chính xác**: tìm theo tên tác giả nên là một tham số lọc, không phải một truy vấn ngữ nghĩa.
- Toàn bộ stack miễn phí: API, vector DB, LLM chạy local.

---

## 10. QuizMaster AI

### 10.1. Bài toán

Tự sinh câu hỏi trắc nghiệm từ tài liệu khoá học để người học tự kiểm tra kiến thức, thay vì phải đọc đi đọc lại nhiều lần.

Ý tưởng lớn là đọc toàn bộ slide, sơ đồ, PDF của khoá để sinh câu hỏi cả dạng factual lẫn reasoning. Theo README, QuizMaster AI là một proof-of-concept chạy local làm trong khoá học, xây hoàn toàn trên Ollama, FAISS và Streamlit. Bản POC thu hẹp lại để chạy được trước:

- **Corpus:** chỉ một trang lịch học của khoá, in ra thành PDF.
- Trích kiến thức có cấu trúc từ PDF, chia thành text chunk, build **FAISS** vector index.
- **Engine sinh câu hỏi:** lấy chunk liên quan rồi tạo câu hỏi trắc nghiệm bằng model Ollama (**mistral:7b** và **phi3:mini**). Prompt cố định định dạng câu hỏi trắc nghiệm (README gọi là *deterministic prompting*), và output được chuẩn hoá thành JSON có cấu trúc để UI luôn hiển thị nhất quán.
- Mỗi quiz được lưu kèm tên model, thời điểm sinh và chủ đề.
- **UI Streamlit**, chạy hoàn toàn local, không gọi API.

![Trang lịch học của khoá được dùng làm corpus](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/35-125m12s.jpg)

### 10.2. Kiến trúc và code sinh câu hỏi

Ba file chính:

- `app/quiz_app.py`: nhận chủ đề và model, hiển thị quiz, quản lý session state (câu trả lời, bài nộp, điểm), ghi kết quả vào CSV.
- `scripts/generate_questions.py`: lấy chunk từ vector store, đưa cho model, parse output thành JSON, trả về cho Streamlit.
- `scripts/ollama_utils.py`: model mặc định, nạp model, prompt template, gọi inference local qua Ollama.

Phần chính của `scripts/generate_questions.py`:

```python
VECTORSTORE_PATH = "data/vectorstore/faiss_index.bin"
RECORDS_PATH = "data/vectorstore/records.pkl"
OUTPUT_DIR = "outputs/questions"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

print("Loading FAISS index and metadata...")
index = faiss.read_index(VECTORSTORE_PATH)
with open(RECORDS_PATH, "rb") as f:
    records = pickle.load(f)

embedder = SentenceTransformer(EMBED_MODEL)
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ----------------------------
# HÀM RETRIEVAL
# ----------------------------
def retrieve_context(query, top_k=3):
    """Retrieve top-k chunks most relevant to a query."""
    query_vec = embedder.encode([query])
    D, I = index.search(query_vec, top_k)
    results = [records[i] for i in I[0] if i < len(records)]
    return "\n\n".join([r["text"] for r in results])


# ----------------------------
# SINH CÂU HỎI (bản cập nhật)
# ----------------------------
def parse_questions_to_json(raw_text):
    """
    Parse quiz text in the standardized format with 'Answer: X'
    """
    questions = {"multiple_choice": [], "short_answer": []}
    mcq_pattern = re.compile(
        r"(\d+\..*?(?:\n\s*[A-D]\).*?){2,}\n\s*Answer:\s*([A-D]))",
        re.S | re.I,
    )
    for match in mcq_pattern.finditer(raw_text):
        block = match.group(1)
        correct = match.group(2).upper().strip()
        lines = [l.strip() for l in block.splitlines() if l.strip()]
        question = lines[0]
        options = {}
        for l in lines[1:]:
            ...
```

Những dòng quan trọng:

- FAISS index (`faiss_index.bin`) chỉ chứa vector. Nội dung text của từng chunk nằm riêng trong `records.pkl`, nên `retrieve_context` dùng chỉ số `I[0]` mà `index.search` trả về để tra lại text. Điều kiện `i < len(records)` loại các chỉ số không hợp lệ.
- Câu hỏi được embed bằng đúng model `all-MiniLM-L6-v2` đã dùng khi build index.
- `parse_questions_to_json` dùng regex để bắt mỗi khối câu hỏi: số thứ tự, ít nhất hai lựa chọn `A)`–`D)`, và dòng `Answer: X`. Prompt yêu cầu model trả lời theo định dạng chuẩn này, nhờ đó code parse ổn định.

### 10.3. Kết quả

![Quiz chủ đề "Reasoning Models" sinh bằng mistral:7b](tai-lieu/12-phan-tich-10-du-an-ai-thuc-te/slides/37-135m36s.jpg)

Khi các bạn chọn chủ đề "Reasoning Models" với `mistral:7b`, sinh một quiz thường mất 30–40 giây và chậm hơn nhiều khi máy đang thiếu bộ nhớ. Các câu hỏi bám đúng nội dung corpus, ví dụ "Bài nào được xếp lịch vào thứ Bảy, 1/11?", "Khoá học có bao nhiêu phần?". Sau khi nộp bài, điểm được lưu vào CSV, và sidebar cập nhật lịch sử: chủ đề, model, điểm, phần trăm, điểm cao nhất.

### 10.4. Hướng phát triển

- Mở rộng corpus ra toàn bộ tài liệu khoá học, kể cả sơ đồ và ảnh. Hiện tại slide được đưa vào bằng cách chụp hoặc in ra PDF.
- Với video, nên dùng **transcript** làm nguồn cho RAG thay vì xử lý video trực tiếp.
- Biến thành công cụ sinh đề thi, ví dụ cho các bài kiểm tra quy trình an toàn định kỳ trong ngành sản xuất, hoặc để phụ huynh kiểm tra kiến thức con từ sách giáo khoa.

---

## 11. So sánh và bài học chung

| Dự án | Kỹ thuật chính | Vector store | LLM | Chạy ở đâu |
|---|---|---|---|---|
| AI Travel Planner | Multi-agent (CrewAI), dữ liệu thật từ SerpAPI | Không | Gemini | Local, dự định lên AWS |
| SQL Query Buddy | RAG trên schema, ReAct retry, chat memory | ChromaDB | GPT-4 | Local |
| Career Assistant | RAG trên CV, gọi Remotive API | FAISS | Gemma (local/Colab) | Local, Colab |
| 10K IQ | Multi-agent LangGraph, checkpointing, metadata filter | Qdrant | llama3.1:8b (Ollama) | Cloud GPU (Vast.ai) |
| Customer Service Bot | RAG làm tool của agent, đặt lịch qua DB | Weaviate (hybrid search) | Không nêu | Local |
| AI Photography Coach | RAG + chain-of-thought, chỉnh temperature | FAISS | TinyLlama | Local CPU |
| SQL Generator + OM Agent | RAG trên schema, MCP server trên API | pgvector | Gemini, Ollama | Local |
| Compliance Officer | Structured output, đánh giá F-score và latency | Không | Phi-4, Gemma 3 (Ollama) | VM trên GCP |
| AI Book Discovery Chat | LLM sinh tham số API, cache dần vào vector DB | ChromaDB | Ollama | Local |
| QuizMaster AI | RAG sinh câu hỏi, parse thành JSON | FAISS | Mistral 7B, Phi-3 mini | Local |

**Những bài học lặp lại qua nhiều dự án:**

- **RAG là nền tảng chung:** hầu hết dự án dùng RAG để grounding và tránh hallucination. Với bài toán text-to-SQL, chỉ cần embed **schema và query mẫu**, không cần embed dữ liệu.
- **Cùng một embedding model** cho lúc index và lúc truy vấn.
- **Đơn giản trước:** đổi cấu trúc dữ liệu (list sang dict) hiệu quả hơn thiết kế lại kiến trúc. Regex và so khớp chuỗi nhanh hơn gọi LLM để parse.
- **Structured output** (JSON schema, Pydantic) giúp code ổn định khi đổi model.
- **Model lớn hơn không chắc tốt hơn:** Gemma 3 4B thắng Phi-4 14B trong bài toán DLP, llama3.1:8b thắng model 72B trong 10K IQ. Phải **đo** (F-score, latency, độ dao động) chứ không đoán.
- **Agent dễ gặp sự cố:** OOM, treo ở "Thought:", không trả về câu trả lời ở bước cuối. Một pipeline cố định đôi khi là lựa chọn thực tế hơn.
- **An toàn khi cho AI thao tác dữ liệu:** giới hạn quyền chỉ đọc cho text-to-SQL, không tự động gửi email khi người dùng chưa xem lại.
- **Local LLM (Ollama)** được ưa chuộng vì riêng tư, không tốn phí token và giúp học được nhiều hơn.

---

## Lỗi thường gặp và mẹo

- **Agent treo ở "Thought:" rồi hết bộ nhớ (OOM).** Model nhỏ chạy local thường không đủ sức vừa suy luận vừa gọi tool. Nếu luồng xử lý đã cố định, hãy chuyển sang pipeline (như Career Assistant). Nếu vẫn cần agent, thử model lớn hơn hoặc giảm số tool.
- **Vector search không trả kết quả hợp lý.** Kiểm tra đầu tiên: câu hỏi có được embed bằng đúng embedding model đã dùng để index không.
- **Câu hỏi so sánh nhiều thực thể chỉ lấy được chunk của một thực thể.** Tách truy vấn theo từng thực thể (top-k mỗi thực thể) rồi gộp lại, như cách 10K IQ đổi list thành dict.
- **Code parse output ngày càng phức tạp khi đổi model.** Dùng structured output với JSON schema (Ollama hỗ trợ sẵn) và khai báo schema bằng Pydantic, thay vì parse text tự do.
- **Text-to-SQL trả ID thay vì tên, hoặc bịa bảng.** Thêm quy tắc vào prompt ("luôn trả về tên") và đưa câu query mẫu vào context.
- **LLM bị dùng cho việc parse đơn giản.** Nhận intent, trích ticker hay mã định danh bằng regex/so khớp chuỗi chỉ mất mili giây, trong khi một lệnh gọi LLM tốn vài giây.
- **Sinh nội dung bằng model local rất chậm.** Thời gian inference phụ thuộc nhiều vào bộ nhớ còn trống. Đóng bớt ứng dụng nặng khi chạy, và đo thời gian trước để biết mức bình thường.
- **Không có dữ liệu thật để phát triển.** Dùng LLM sinh dữ liệu mẫu và metadata từ schema, như SQL Query Buddy.

---

## Câu hỏi thường gặp

**Với text-to-SQL, có cần đưa dữ liệu thật vào vector DB không?**
Không. Chỉ cần embed schema metadata (mô tả bảng, cột, quan hệ) và các câu query mẫu. Vì vậy kích thước database hầu như không ảnh hưởng tới RAG. Thứ làm bài toán khó lên là độ phức tạp của quan hệ giữa các bảng.

**Nên chunk schema thế nào?**
Cách đơn giản và hiệu quả là mỗi bảng một chunk, câu query mẫu là tài liệu riêng. Câu hỏi cần JOIN sẽ lấy về chunk của tất cả các bảng liên quan.

**Có nên cho agent text-to-SQL quyền ghi hoặc xoá dữ liệu?**
Mặc định nên chỉ đọc. Chỉ mở quyền thay đổi khi đối tượng dùng là database administrator và có thêm lớp bảo vệ, vì AI agent xoá nhầm dữ liệu là rủi ro có thật.

**Làm sao để chatbot hỏi tiếp được ("chi tiết California", "còn iPhone thì sao?")?**
Cần bộ nhớ hội thoại: chat memory của LangChain cho trường hợp đơn giản, hoặc checkpointer của LangGraph (ví dụ lưu vào PostgreSQL) khi cần nhiều phiên song song, mỗi phiên có session ID và thread ID riêng.

**Dữ liệu cho RAG nên nạp lúc nào?**
Thường là offline: tải tài liệu, chia chunk, embed và nạp vào vector DB trước. Ngoại lệ là khi nguồn quá lớn để index hết (như Google Books): khi đó lưu dần kết quả từ mỗi lần gọi API vào vector DB và dùng làm ngữ cảnh cho các lần sau.

**Làm sao để LLM chuyển câu hỏi tự nhiên thành lệnh gọi API?**
Cho LLM trích các tham số cần thiết từ câu hỏi, rồi code của các bạn gọi API với các tham số đó. Với nhiều API, MCP là cách chuẩn hoá: expose mỗi API thành một tool để agent tự chọn.

**Chọn vector store nào?**
FAISS và ChromaDB đủ cho dự án nhỏ, chạy local. Qdrant phù hợp khi cần lọc metadata và tốc độ cao. Weaviate có sẵn hybrid search và metadata filtering. pgvector tiện khi các bạn đã dùng PostgreSQL.

**Đánh giá một model phân loại (như phát hiện PII) thế nào?**
Chuẩn bị bộ dữ liệu có nhãn gồm cả mẫu positive và negative, chạy mọi mẫu qua từng model, tính TP/FP/FN/TN và F-score, đồng thời đo latency trung bình và P90. Bắt đầu với tiêu chí đơn giản (một giá trị Boolean) rồi chi tiết dần.

**Vì sao nhiều dự án chọn LLM local qua Ollama?**
Riêng tư (dữ liệu không ra ngoài), không tốn phí theo token, hiệu năng dự đoán được, và tự host giúp các bạn học được nhiều chi tiết hơn. Đổi lại các bạn phải tự lo phần cứng và tối ưu inference.

---

## Tóm tắt

- **AI Travel Planner:** React + FastAPI + CrewAI + Gemini + SerpAPI. AI chọn chuyến bay, khách sạn và viết lịch trình dựa trên dữ liệu thật, có giải thích lý do.
- **SQL Query Buddy:** text-to-SQL bằng RAG trên schema metadata (ChromaDB), GPT-4, ReAct retry, chỉ đọc. Dữ liệu và metadata đều do LLM sinh.
- **Career Assistant:** RAG trên CV (FAISS), trích kỹ năng, gọi Remotive API, soạn email. Agent bị OOM nên chuyển sang pipeline cố định.
- **10K IQ:** RAG trên báo cáo 10-K có trích dẫn và confidence score. Phát triển từ v1 (một agent) lên v2 (LangGraph multi-agent, PostgreSQL checkpointer, Qdrant 768 chiều, llama3.1:8b). Bài học: dict thay list để truy vấn nhiều công ty, deterministic planning nhanh hơn 40%, model 8B thắng 72B.
- **Customer Service Bot:** Telegram + trang admin, RAG (Weaviate hybrid search) là một tool của agent, đặt lịch kiểm tra bảng giờ làm việc trong PostgreSQL, không bịa khi thiếu thông tin.
- **AI Photography Coach:** FAISS + TinyLlama + LangChain chạy trên CPU. Tab hỏi đáp có nguồn (temperature thấp), tab danh sách cảnh chụp bằng chain-of-thought (temperature cao).
- **SQL Generator + OM Agent:** pgvector + Gemini cho text-to-SQL. Agent gọi tool qua MCP server đặt trên FastAPI, phục vụ nhân viên call center.
- **Compliance Officer:** phát hiện PII/PHI bằng prompt + structured output của Ollama. Đánh giá trên khoảng 50 mẫu có nhãn: gemma3:4b đạt F-score 0,75 và khoảng 1,1 giây mỗi request, nhỉnh hơn phi4:14b (0,71 và khoảng 1,5 giây).
- **AI Book Discovery Chat:** Ollama chuyển câu hỏi thành tham số Google Books API, ChromaDB lưu dần kết quả để gợi ý sách liên quan.
- **QuizMaster AI:** FAISS + sentence-transformers + Mistral 7B/Phi-3 mini sinh câu hỏi trắc nghiệm từ tài liệu khoá học, parse bằng regex thành JSON, lưu điểm vào CSV.
- **Bài học chung:** RAG để grounding, đơn giản trước, deterministic khi có thể, structured output để ổn định, đo chứ không đoán, và luôn giới hạn quyền của AI trên dữ liệu thật.

---

[← Bài trước](11-xay-dung-agent-da-phuong-thuc-sinh-anh-video.md) · [Mục lục](README.md)
