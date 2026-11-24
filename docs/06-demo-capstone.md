# Capstone Project Demo Day — 10 dự án cuối khoá của học viên

[← Bài trước](05-2-project-agent-sinh-anh-video.md) · [Mục lục](README.md)

- **Nguồn:** video `introduction.mp4` (2 giờ 18 phút), buổi demo capstone project ngày 9/11 của khoá "Become an AI Engineer". Giảng viên Ali Aminian điều phối, học viên lần lượt chia sẻ màn hình và trình bày dự án. Đây không phải bài giảng lý thuyết, nên bài này ghi lại từng dự án: bài toán, kiến trúc, tech stack, demo, bài học kinh nghiệm và phần hỏi đáp.
- **Slide:** 37 ảnh chụp màn hình trong thư mục `slides/`, tên file có dạng `số thứ tự - mốc thời gian trong video`. Thứ tự ảnh theo mạch bài học. Dự án Compliance Officer bị gián đoạn rồi trình bày lại sau, nên có vài chỗ mốc thời gian không tăng dần. Hai ảnh 30 và 31 được cắt bỏ phần terminal để không lộ thông tin tài khoản cá nhân.
- **Transcript:** phiên âm tự động bằng Whisper, nằm trong `tai-lieu/06-demo-capstone/transcript.txt` và `tai-lieu/06-demo-capstone/transcript.json` (có mốc thời gian). Một số từ bị nghe sai (ví dụ "fast CPI" là FastAPI, "byte" là Vite, "SERP" là SerpAPI, "quadrant/coderint" là Qdrant, "Langruff" là LangGraph, "O llama/Alama/OlaMah" là Ollama, "VV8" là Weaviate, "face" là FAISS, "fee/feed" là Phi-4, "schema" là Gemma, "Mr. Seven" là Mistral 7B, "five, three minutes" là Phi-3 mini, "remote to" là Remotive, "React Retry" là ReAct retry, "security at-girl" là SEC EDGAR, "rack" là RAG). Bài này đã sửa theo màn hình.
- **Code:** chỉ những đoạn hiện rõ trên màn hình mới được chép lại. Phần lớn dự án chỉ được demo qua giao diện, nên bài không dựng lại code không nhìn thấy.

## Mục lục

1. [Mở đầu và thể thức buổi demo](#1-mở-đầu-và-thể-thức-buổi-demo) (00:00)
2. [AI Travel Planner](#2-ai-travel-planner) (03:00)
3. [SQL Query Buddy](#3-sql-query-buddy) (15:30)
4. [Agentic AI Career Assistant](#4-agentic-ai-career-assistant) (30:00)
5. [10K IQ: Financial Agent](#5-10k-iq-financial-agent) (41:00)
6. [Customer Service Bot cho spa](#6-customer-service-bot-cho-spa) (59:30)
7. [AI Photography Coach](#7-ai-photography-coach) (67:30)
8. [SQL Query Generator và Order Management Agent (MCP)](#8-sql-query-generator-và-order-management-agent-mcp) (84:30)
9. [Compliance Officer](#9-compliance-officer) (97:30)
10. [AI Book Discovery Chat](#10-ai-book-discovery-chat) (111:00)
11. [QuizMaster AI](#11-quizmaster-ai) (121:30)
12. [So sánh và bài học chung](#12-so-sánh-và-bài-học-chung)
13. [Tóm tắt nhanh](#13-tóm-tắt-nhanh)

---

## 1. Mở đầu và thể thức buổi demo

![Capstone Projects Dashboard: danh sách dự án đăng ký trình bày ngày 9/11](tai-lieu/06-demo-capstone/slides/01-01m20s.jpg)

Giảng viên mở bảng **Capstone Projects Dashboard** (Google Sheets), lọc các dự án đánh dấu "Yes" ở cột "Present on Nov 9?". Thể thức:

- Trình bày lần lượt từ trên xuống. Ai vắng mặt đến lượt thì bỏ qua, cuối buổi quay lại.
- Mỗi dự án khoảng **10 phút trình bày** và **2–3 phút hỏi đáp**.
- Giá trị lớn nhất của buổi này là **feedback**. Có hai kênh: góp ý trực tiếp trong chat (người điều phối gõ tên dự án đang trình bày để sau này lọc lịch sử chat), và đăng lên kênh capstone project trên course portal sau buổi học.
- Dự án ở giai đoạn nào cũng được trình bày: hoàn chỉnh, làm dở, hay mới chỉ là ý tưởng.

---

## 2. AI Travel Planner

**Nhóm:** John Spenceley, Mohammed Mozumder, Yichi Zhang, Franklin Ekwe. **Mục tiêu:** trợ lý du lịch lên kế hoạch chuyến bay, khách sạn và lịch trình từng ngày.

![Giao diện AI Travel Planner: form nhập chuyến đi và phần AI chọn chuyến bay](tai-lieu/06-demo-capstone/slides/02-14m48s.jpg)

### 2.1. Tech stack

| Thành phần | Công nghệ |
|---|---|
| Frontend | React + Vite |
| Backend | FastAPI (Python) |
| Dữ liệu chuyến bay, khách sạn | **SerpAPI** (chạy Google search, vì Google Flights và Google Hotels không có API tốt) |
| Agent | **CrewAI** (multi-agent orchestration) |
| LLM | Gemini |
| Kiểm tra dữ liệu | Pydantic |

### 2.2. Demo

Người dùng nhập sân bay đi `SFO`, sân bay đến `ORD` (Chicago), ngày đi 21/12/2025, ngày về 27/12/2025, địa điểm khách sạn Chicago, rồi bấm **Search Trips**.

- **Chuyến bay:** SerpAPI trả về ba lựa chọn (United $619, United $737, American $814). AI chọn chuyến 1 và giải thích theo từng tiêu chí: **giá** rẻ nhất, **thời gian bay** ngắn nhất (262 phút so với 265 và 274 phút), **bay thẳng**, cùng hạng Economy.

![AI chọn khách sạn Happy Homes và giải thích lý do](tai-lieu/06-demo-capstone/slides/03-11m44s.jpg)

- **Khách sạn:** AI chọn **Happy Homes** ($90/đêm) dù có lựa chọn rẻ hơn ($63, một hostel), vì Happy Homes có rating 4.8, cao nhất trong 18 khách sạn.

![Lịch trình từng ngày do AI tạo](tai-lieu/06-demo-capstone/slides/04-09m04s.jpg)

- **Lịch trình:** AI viết lịch trình 6 ngày: ngày đầu di chuyển từ sân bay về khách sạn (taxi, ride share, hoặc tàu CTA Blue Line), các ngày sau đi Art Institute of Chicago, bảo tàng, mua sắm…

### 2.3. Hướng phát triển

Deploy lên AWS, gom các điểm tham quan gần nhau vào cùng một ngày, mua vé trực tiếp (tích hợp Stripe hoặc cổng thanh toán khác), và tinh chỉnh prompt theo sở thích người dùng (người ưu tiên rating, người ưu tiên giá). Hệ thống có thể "nhớ" sở thích qua thời gian, hoặc hỏi sở thích ở bước onboarding. Nhóm dự định demo bản "thương mại" vào 30/11 và có ý định lập công ty nếu cộng đồng ủng hộ.

### 2.4. Hỏi đáp

- **Thêm tuỳ chọn sở thích?** Học viên gợi ý một ô nhập tự do cho sở thích (bảo tàng, thiên nhiên, món ăn…) và cho phép ngày linh hoạt ±3 ngày như các trang đặt vé thông thường. Nhóm đồng ý, có thể đặt ở mức cài đặt chung của app hoặc mỗi lần điền form.
- **Dữ liệu chuyến bay, khách sạn lấy từ đâu, có tốn phí không?** SerpAPI có gói miễn phí. Kết quả SerpAPI được đưa vào prompt cho CrewAI sinh câu trả lời. Phần tốn tiền là LLM, khoảng một đến vài cent mỗi request.

---

## 3. SQL Query Buddy

**Người trình bày:** Siddartha Thota. **Mục tiêu:** hỏi dữ liệu bằng tiếng Anh thường, hệ thống tự sinh SQL, chạy query và đưa ra nhận định, giống như trò chuyện với một data analyst.

![Giao diện SQL Query Buddy với các câu hỏi mẫu](tai-lieu/06-demo-capstone/slides/05-17m20s.jpg)

### 3.1. Demo

Cơ sở dữ liệu bán lẻ có vài bảng nối với nhau bằng primary key và foreign key. Người dùng hỏi, ví dụ:

- "Show me the top 5 customers by total purchase amount."
- "Which product category made the most revenue this quarter?" → Electronics.
- "Show total sales per region for 2024." → California, Florida, Illinois, Texas. Phần insight nói California chiếm 57% doanh thu.

Mỗi câu trả lời gồm câu SQL đã sinh, bảng kết quả và đoạn **AI-generated insights**. Có **conversation history** để hỏi tiếp.

### 3.2. Kiến trúc

![README: kiến trúc SQL Generator, Schema Embedder, Database Manager, Insights Engine](tai-lieu/06-demo-capstone/slides/06-23m52s.jpg)

Theo README trên màn hình:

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

Điểm hay: **dữ liệu và metadata đều do LLM sinh**. Script `generate_data.py` đọc `schema.sql` (5 bảng), dùng prompt để LLM sinh dữ liệu (100 khách hàng, 20 nhân viên bán hàng, 50 sản phẩm, 500 đơn hàng, dữ liệu 2023–2025) và sinh luôn `schema_metadata.json` mô tả bảng, cột, quan hệ. File metadata này được embed vào vector DB.

### 3.3. Chỉnh prompt để LLM sinh SQL đúng ý

![Câu hỏi "salesperson nào bán nhiều nhất tháng trước" trả về cả tên lẫn ID](tai-lieu/06-demo-capstone/slides/07-24m48s.jpg)

Người trình bày thêm các quy tắc vào prompt, ví dụ:

- Khi lọc theo danh mục, luôn đưa điều kiện danh mục vào (ví dụ `electronics`).
- Với câu hỏi về khách hàng, nhân viên, sản phẩm, **luôn trả về tên chứ không chỉ ID**. Trước đó, câu "Which salesperson generated the highest sales last month?" chỉ trả `salesperson_id`. Sau khi sửa, kết quả có cả tên (Michael Davis, $275.75).
- Đưa câu query mẫu vào prompt để LLM "nối các điểm" thay vì bịa.

Hệ thống chưa hoàn hảo. Nếu retry vẫn lỗi hoặc không có dữ liệu thì chỉ trả câu SQL kèm kết quả rỗng.

### 3.4. Hỏi đáp

- **Agent có thể ghi hoặc xoá dữ liệu không?** Không, hệ thống chỉ đọc. (Người hỏi nhắc đến sự cố một AI agent xoá cả database.)
- **RAG dùng thế nào?** Vector DB chỉ chứa **schema metadata**, không chứa dữ liệu thật. Khi hỏi "salesperson nào bán nhiều nhất tháng trước", RAG lấy mô tả bảng salesperson và orders rồi gửi cho LLM cùng schema và query mẫu.
- **Database lớn thì sao?** Không ảnh hưởng nhiều, vì RAG không lưu dữ liệu mà chỉ lưu schema, query mẫu và quan hệ. Độ khó phụ thuộc vào độ phức tạp của quan hệ giữa các bảng.
- **Có hỏi tiếp được không, ví dụ "chi tiết California"?** Được, nhờ chat memory giữ ngữ cảnh câu trước.

---

## 4. Agentic AI Career Assistant

**Người trình bày:** Prathamesh Bongale. **Mục tiêu:** đưa CV vào, hệ thống tự tìm việc phù hợp và soạn email ứng tuyển.

![Notebook job_app_no_agent: chức năng và hướng thương mại hoá](tai-lieu/06-demo-capstone/slides/08-33m52s.jpg)

### 4.1. Luồng xử lý

1. Đọc CV (PDF hoặc TXT), chia chunk, embed và lưu vào **FAISS**.
2. Dùng conversational retrieval chain để tóm tắt CV (8–10 câu), xác định chức danh và **7–8 kỹ năng chính**.
3. Gọi API việc làm thật **Remotive** với các kỹ năng đó, giới hạn top 5 công việc.
4. Trả về tên công việc, công ty, URL, rồi dùng LLM **soạn email ứng tuyển** cho từng công ty. Email được lưu thành file text, người dùng tự gửi.

![Notebook trên Google Colab: các bước và lệnh cài đặt](tai-lieu/06-demo-capstone/slides/09-35m28s.jpg)

Có hai phiên bản: notebook Jupyter chạy local (theo header, soạn email bằng `Gemma3:4b`) và notebook trên Google Colab. Người trình bày nói bản Colab dùng model Gemma 2B instruct và tái sử dụng một phần code từ bài hướng dẫn của giảng viên. Các bước trên Colab: cài thư viện, upload CV, build FAISS index, tóm tắt và trích kỹ năng, gọi Remotive API, sinh danh sách việc làm và email.

```python
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
# ... (phần còn lại của cell không hiện trên màn hình)
```

### 4.2. Khó khăn: agent bị out of memory

Bản đầu dùng LangChain agent có tool. Model cứ "Thought:" rồi treo, cuối cùng **hết bộ nhớ** (OOM) khi vừa suy nghĩ vừa gọi tool, dù đã thử nhiều model khác nhau. Giải pháp tạm thời: bỏ agent, chuyển sang **pipeline RAG cố định** (tên notebook là `job_app_no_agent`). Giảng viên nhận xét chuyện phải đổi hướng như vậy là bình thường trong thực tế.

### 4.3. Hướng phát triển

Deploy lên AWS ECS + API Gateway + DynamoDB (multi-tenant); tích hợp LinkedIn, Indeed, Greenhouse; xác thực OAuth để gửi email trực tiếp cho nhà tuyển dụng; chat kiểu "tìm vị trí Staff Engineer ở Qualcomm lương trên 180k"; gợi ý mức lương để đàm phán dựa trên levels.fyi; dashboard theo dõi số việc đã xem, đã nộp, tỷ lệ được phỏng vấn; phát hiện kỹ năng còn thiếu và gợi ý khoá học (ByteByteGo, Coursera, Udemy); agent luyện phỏng vấn.

### 4.4. Hỏi đáp

- **Tự động gửi email mà người dùng không biết có rủi ro không?** Có. Vì vậy hiện tại hệ thống chỉ tải nội dung về để người dùng xem lại trước khi gửi. Người trình bày sẽ cân nhắc thêm nếu thương mại hoá.

---

## 5. 10K IQ: Financial Agent

**Người trình bày:** Harpreet. **Mục tiêu:** phân tích tài chính bằng AI, trả lời có **trích dẫn nguồn** từ báo cáo 10-K của SEC. Đây là dự án được giảng viên khen là "gần như production-ready", đã có tên miền và chạy trên cloud GPU.

### 5.1. Bài toán

![The Problem: vì sao LLM đa dụng không phù hợp cho tài chính](tai-lieu/06-demo-capstone/slides/10-43m52s.jpg)

Theo một khảo sát, **47% người trưởng thành ở Mỹ dùng ChatGPT để xin lời khuyên về cổ phiếu**. Nhưng LLM đa dụng có ba vấn đề:

- **Hallucination:** bịa ra con số mà không có nguồn.
- **Không có trích dẫn:** không kiểm chứng được.
- **Dữ liệu lỗi thời:** bị giới hạn bởi training cutoff. Ví dụ, khi được yêu cầu chỉ dùng báo cáo 10-K, ChatGPT lấy báo cáo 2024 trong khi đã có bản 2025.

Giải pháp: grounding LLM bằng dữ liệu tài chính cụ thể (RAG trên các báo cáo 10-K).

### 5.2. Demo

![10kiq.com trả lời câu hỏi về Apple, có trích dẫn Item 8 và điểm tin cậy cho từng nguồn](tai-lieu/06-demo-capstone/slides/11-46m08s.jpg)

Hỏi "What is Apple's revenue?" thì hệ thống chạy qua các bước: tiền xử lý câu hỏi → kiểm tra đã có dữ liệu chưa (chưa thì tải về và embed) → embed câu hỏi → tìm chunk trong vector DB → gửi chunk cho LLM. Panel **Debug Logs** hiện thời gian của từng bước để người dùng (và chính người làm) thấy hệ thống đang làm gì.

Câu trả lời có trích dẫn (ví dụ "10-K Item 8"), phần business context (growth drivers, headwinds), và danh sách nguồn kèm **confidence score**. Ngưỡng được đặt là 50%: chỉ dùng chunk có score trên 50%. Hiện hỗ trợ năm công ty: Apple, Microsoft, Pfizer, Robinhood, Amazon.

> Lưu ý quan trọng người trình bày nhấn mạnh: **phải embed câu hỏi bằng đúng embedding model đã dùng để embed các chunk**, nếu không thì không tra cứu vector DB được.

### 5.3. Phiên bản 1: RAG đơn giản

![Architecture v1.0: Simple RAG Pipeline](tai-lieu/06-demo-capstone/slides/12-47m44s.jpg)

- Luồng: User Query → **một RAG agent duy nhất** (Embed → Search → Generate) → Response + Citations, có Debug Panel.
- **Giới hạn:** không có conversation memory (hỏi tiếp "iPhone revenue bao nhiêu?" thì không biết là đang nói về Apple), một agent làm mọi việc, output chỉ là text đơn giản.
- **Stack:** FastAPI, Qdrant, Ollama; model `llama3.1:8b` (máy local yếu nên dùng bản 3B), embedding `nomic-embed-text`.

### 5.4. Phiên bản 2: multi-agent có checkpointing

![Architecture v2.0: Multi-Agent with Checkpointing](tai-lieu/06-demo-capstone/slides/13-51m04s.jpg)

| Lớp | Thành phần |
|---|---|
| Frontend (React + Vite) | Chat UI có streaming, quản lý session |
| Backend (FastAPI + **LangGraph**) | **Lead Agent** (điều phối), **Planner** (deterministic), **RAG Agent** (vector search), **Synthesizer** (structured output), **PostgreSQL Checkpointer** (bộ nhớ hội thoại) |
| Data layer | PostgreSQL (metadata các báo cáo 10-K), **Qdrant** (vector 768 chiều), Ollama `llama3.1:8b` |

Cải tiến chính: checkpointing, multi-agent, deterministic planning (nhanh hơn 40%), structured JSON output.

**Checkpointing của LangGraph** lưu trạng thái của graph ở mỗi bước. Nhờ đó hệ thống có bộ nhớ hội thoại, và mỗi phiên chat có session ID và thread ID riêng, nên có thể mở nhiều phiên song song (ví dụ một phiên hỏi về Apple, một phiên hỏi "CEO của Microsoft là ai?"). Vector ban đầu có 384 chiều, sau khi có GPU mạnh hơn thì tăng lên **768 chiều** để semantic search chính xác hơn.

![Sequence diagram của một câu hỏi](tai-lieu/06-demo-capstone/slides/14-52m40s.jpg)

Luồng một câu hỏi:

1. Frontend lấy session ID từ local storage nếu là câu hỏi tiếp, nếu không thì tạo mới, rồi gửi lên backend.
2. Một **singleton checkpointer** tải trạng thái LangGraph của phiên chat đó để làm ngữ cảnh.
3. **Planner** lập kế hoạch cho câu hỏi.
4. **RAG search:** vector search có lọc metadata (ví dụ công ty = Apple, mục cần tìm), lấy top-k chunk và lọc theo confidence score.
5. Gửi chunk + system prompt + user prompt cho LLM, nhận câu trả lời đã định dạng.
6. Lưu checkpoint.

### 5.5. Vì sao chọn stack này

![Why This Stack?](tai-lieu/06-demo-capstone/slides/15-54m00s.jpg)

| Lựa chọn | Lý do |
|---|---|
| **Local LLM (Ollama)** | Riêng tư và chủ động, không tốn chi phí theo token, hạ tầng tự host, hiệu năng dự đoán được |
| **PostgreSQL + Qdrant** | Lưu cả metadata lẫn vector, lưu checkpoint hội thoại, vector search nhanh (dưới 1 giây) |
| **LangGraph** | Pattern sẵn sàng cho production, checkpointing có sẵn, kiến trúc async-first (chạy nhiều agent cùng lúc), quản lý state. Người trình bày đã so sánh LangChain với LangGraph và chọn LangGraph vì cần nhiều trạng thái graph và rẽ nhánh. |

Nguyên tắc chính: *"Build to learn, not just to deploy. Self-hosting maximizes learning opportunities."* Tự host giúp gặp và học được nhiều chi tiết mà dùng dịch vụ có sẵn sẽ bỏ qua.

### 5.6. Hai bài học kỹ thuật

![Key Challenge: truy vấn nhiều công ty](tai-lieu/06-demo-capstone/slides/16-55m04s.jpg)

**Bài học 1: cấu trúc dữ liệu đơn giản thắng kiến trúc phức tạp.** Câu hỏi "So sánh doanh thu Apple và Microsoft" lấy top-5 chunk thì được 5 chunk của Apple và **0 chunk của Microsoft**, vì vector search thiên về công ty được nhắc trước. Phản xạ đầu tiên là thiết kế lại thành multi-agent, nhưng cách giải hoá ra đơn giản hơn nhiều: **đổi list thành dictionary**, trích ticker từ câu hỏi, tìm riêng cho mỗi công ty (top-5 mỗi công ty), rồi gộp lại thành 10 chunk. Kết quả: Apple 5 chunk, Microsoft 5 chunk.

> "Simplicity wins: Data structure > Complex architecture."

![Deterministic planning và LLM-based routing](tai-lieu/06-demo-capstone/slides/17-55m52s.jpg)

**Bài học 2: dùng logic deterministic thay cho LLM khi có thể.** Slide so sánh:

| Cách làm | Chi tiết | Thời gian trung bình |
|---|---|---|
| LLM-based routing | LLM quyết định intent và trích ticker | 50 giây. Ban đầu tưởng "thông minh", nhưng tốn thêm hơn 20 giây chỉ để parse đơn giản |
| **Deterministic planning** | Regex để nhận intent, so khớp chuỗi để tìm ticker | 30 giây, **nhanh hơn 40%**. Phần parse chỉ mất mili giây thay vì vài giây |

> "Prefer deterministic logic over LLM calls when possible. Use LLMs only when truly needed — for understanding, not parsing."

![Model Selection & Performance Testing](tai-lieu/06-demo-capstone/slides/18-58m24s.jpg)

Slide "Model Selection & Performance Testing" chỉ hiện thoáng qua vì hết giờ (người trình bày không giải thích). Trên slide: thử 6 cấu hình trên câu hỏi tài chính thật. `llama3.1:8b` thắng với tốc độ trung bình 30 giây, độ chính xác 72,5%, độ dao động thấp (8,7 giây). Kết luận trên slide: "Bigger ≠ Better", model 8B tốt hơn model 72B (nhanh hơn 23 lần), và dùng một loại model đồng nhất tốt hơn trộn nhiều model.

Người trình bày còn mở một Google Sheet ý tưởng tính năng công khai để mọi người đóng góp.

### 5.7. Hỏi đáp

- **Chạy local hay trên cloud?** Trên cloud. Trang 10kiq chạy trên một GPU thuê từ Vast.ai (người trình bày gọi là card "Pro 4000"). Vì chỉ có một GPU nên hiệu năng chưa cao. Tối ưu inference là việc tiếp theo.
- **Dữ liệu được đưa vào vector DB thế nào?** Xử lý **offline**: tải trước báo cáo 10-K của năm công ty từ website SEC (EDGAR), chia chunk, embed bằng embedding model rồi nạp vào vector DB. Lúc truy vấn chỉ cần embed câu hỏi bằng cùng model rồi tìm. Có lọc metadata nên không gian tìm kiếm nhỏ, chạy trên laptop cũng dưới 1 giây.

---

## 6. Customer Service Bot cho spa

**Người trình bày:** Anand. **Mục tiêu:** chatbot chăm sóc khách hàng cho một phòng massage hư cấu tên "Serenity". Khách nhắn qua **Telegram**, nhân viên theo dõi trên giao diện admin.

![Bên trái là Telegram của khách, bên phải là trang Clinic Admin của nhân viên](tai-lieu/06-demo-capstone/slides/19-65m52s.jpg)

### 6.1. Demo

- Tin nhắn giữa khách và LLM trên Telegram được **stream** sang giao diện admin theo thời gian thực.
- Câu hỏi thông tin (dịch vụ, có chỗ đậu xe không…) được trả lời bằng **RAG**.
- Yêu cầu **đặt, huỷ, đổi lịch** do **agent layer** xử lý tự động. Người trình bày cố tình chọn một khung giờ đã có người đặt, và agent từ chối đúng. Chọn lại giờ khác thì đặt thành công (Signature Therapeutic Massage, 14/11, 14:00–15:15), và lịch hẹn hiện ngay trên trang admin.
- Hỏi câu không có trong dữ liệu ("Do you offer discounts?") thì bot **không bịa** mà trả lời không có thông tin và gợi ý liên hệ phòng khám.

Người trình bày tóm tắt: dự án áp dụng nội dung tuần 2 (RAG) và tuần 3 (agent), phần còn lại là web development.

### 6.2. Hỏi đáp

- **Indexing làm thế nào?** Offline. Tạo dữ liệu giả rồi dùng Jupyter notebook để index. Retrieval và generation nằm trong backend. Trong agent layer, **RAG là một tool** mà agent có thể gọi. Vector store là **Weaviate**, chọn vì hỗ trợ **hybrid search** và **metadata filtering** sẵn có.
- **Tích hợp lịch hẹn thế nào?** Backend dùng **PostgreSQL**. Mỗi phòng khám có một bảng giờ làm việc. Trong luồng đặt lịch, agent truy vấn bảng này để kiểm tra khung giờ có hợp lệ không, rồi lưu lịch hẹn vào bảng.

---

## 7. AI Photography Coach

**Người trình bày:** Prasad Tilloo. **Mục tiêu:** trợ lý học nhiếp ảnh có hai chức năng: hỏi đáp dựa trên tài liệu đã kiểm chứng (RAG), và lên danh sách cảnh chụp sáng tạo bằng chain-of-thought.

**Động lực:** học nhiếp ảnh rất dễ "ngợp", và câu trả lời của các công cụ AI tổng quát không có nguồn, có thể là hallucination. Cần thông tin được grounding vào tài liệu chuẩn.

### 7.1. Kiến trúc

![How It Works: PDFs, FAISS, TinyLlama, LangChain, Output](tai-lieu/06-demo-capstone/slides/20-70m48s.jpg)

- **Offline ingestion:** gom các PDF hướng dẫn nhiếp ảnh miễn phí, công khai (không vi phạm bản quyền), index và embed vào **FAISS**.
- **Online:** câu hỏi được embed, FAISS semantic search lấy khoảng 3 tài liệu liên quan, ghép thành context cùng prompt, đưa vào **TinyLlama**. Toàn bộ do **LangChain** điều phối.
- Chạy hoàn toàn local trên CPU của một chiếc MacBook Air cũ, không gọi API nào. TinyLlama chỉ khoảng 670 MB (theo lời người trình bày). Người trình bày đã thử GPU trên Colab nhưng không thành.
- Áp dụng các bài: lesson 1 (dùng LLM, chat completion), RAG, và chain-of-thought (lesson 4).

| Tab | Luồng | Temperature |
|---|---|---|
| **Tab 1: Q&A Mode** | Câu hỏi → tìm trong PDF → sinh câu trả lời | Thấp, để câu trả lời bám sát tài liệu |
| **Tab 2: Shot Planning** | Chủ đề → chain-of-thought → danh sách cảnh chụp có cấu trúc | Cao hơn, để câu trả lời sáng tạo hơn |

### 7.2. Tab 1: hỏi đáp có nguồn

![Câu trả lời về quy tắc một phần ba kèm các nguồn RAG](tai-lieu/06-demo-capstone/slides/21-74m40s.jpg)

Hỏi "How do I use the rule of thirds?". Sau vài giây, model trả lời và liệt kê **nguồn** (tên file PDF và đoạn văn được trích) trong mục "Show Sources (RAG Retrieval)".

### 7.3. Tab 2: danh sách cảnh chụp bằng chain-of-thought

![Creative Shot List Generator](tai-lieu/06-demo-capstone/slides/22-75m12s.jpg)

Prompt template gán vai trò **photography director**, có câu kích hoạt chain-of-thought "Let's think through this step by step", và yêu cầu xác định mood và tone, rồi lần lượt các shot: wide-angle establishing, medium action, close-up, và cuối cùng là hero shot. Người trình bày có mở code template này trên màn hình, nhưng các frame chụp được không thấy rõ nội dung, nên bài không chép lại.

![Kết quả: danh sách cảnh chụp cho chủ đề "Urban street photography in Tokyo at night"](tai-lieu/06-demo-capstone/slides/23-77m28s.jpg)

Với chủ đề chụp phố đêm Tokyo, model trả về danh sách cảnh chụp có thứ tự: shot 1 góc rộng để làm nổi bối cảnh đô thị, các shot tiếp theo cận cảnh chủ thể… Có thể tải danh sách về.

### 7.4. Hướng phát triển và hỏi đáp

- **Hướng phát triển:** thêm vision model (ví dụ LLaVA hoặc Gemini) để người dùng upload ảnh và nhận góp ý. Có thể sinh ảnh minh hoạ cho bố cục được gợi ý. Ứng dụng không phụ thuộc domain, áp dụng được cho lĩnh vực khác.
- **Góp ý từ học viên:** người làm sáng tạo rất nhạy cảm với việc đưa dữ liệu ra ngoài, nên chạy local là điểm mạnh. Nên thêm ảnh ví dụ cho mỗi gợi ý, nhưng cần GPU mà vẫn phải giữ local, đó là điều cần cân nhắc.
- **PDF có lưu vào database không?** Không. PDF nằm trong thư mục `data`, script ingest đọc chúng rồi tạo FAISS index. Dữ liệu duy nhất được lưu là FAISS index (các embedding).

---

## 8. SQL Query Generator và Order Management Agent (MCP)

**Người trình bày:** Chetan Vartak. Hai demo nhỏ, chạy bằng dòng lệnh, chưa có UI. (Dự án Compliance Officer lẽ ra trình bày trước, nhưng người trình bày gặp sự cố chia sẻ màn hình nên được dời xuống sau.)

### 8.1. Demo 1: SQL Query Generator bằng RAG

![Sequence diagram của rag_app](tai-lieu/06-demo-capstone/slides/24-87m28s.jpg)

Cùng ý tưởng với SQL Query Buddy, nhưng có điểm khác:

1. Người dùng chạy `python app.py`, chọn provider (`ollama` hoặc `gemini`), nhập câu hỏi.
2. App gọi `embeddings.ollama_embed(prompt)` để lấy embedding từ Ollama local.
3. `db.retrieve_context(vector)`: **pgvector** similarity search trong PostgreSQL, lấy top-k chunk schema.
4. Ghép prompt (câu hỏi + schema context), gửi **Gemini** để sinh SQL.
5. `db.execute_sql_query(SQL)` chạy câu SQL, rồi nhờ LLM viết câu trả lời cuối cùng bằng ngôn ngữ tự nhiên dựa trên kết quả.

![Câu hỏi mẫu về Lifetime Value và percentile 95](tai-lieu/06-demo-capstone/slides/25-88m40s.jpg)

Câu hỏi mẫu kiểu business analyst: *"Calculates the Lifetime Value (LTV) for every customer, finds the 95th percentile of that LTV, and returns a list of all customer_ids, LTV and loyalty tier whose LTV exceeds this threshold."* Hệ thống in câu SQL đã sinh và kết quả.

Khác với SQL Query Buddy, hệ thống này **chưa giới hạn ở thao tác đọc**: nó có thể thay đổi dữ liệu. Người trình bày chưa quyết định nên làm công cụ cho data analyst (chỉ đọc) hay cho database administrator (có quyền thay đổi).

### 8.2. Demo 2: Order Management Agent với MCP

![Sequence diagram: agent, MCP server, API và LLM](tai-lieu/06-demo-capstone/slides/26-90m32s.jpg)

Kiến trúc ba lớp:

- **FastAPI** của một ứng dụng quản lý đơn hàng (order, product, shipment…).
- **MCP server** đặt trên lớp API: mọi API được expose thành tool qua MCP (ví dụ `create_order`, `check_inventory`, `normalize_address`).
- **Agent** nói chuyện với MCP server và với LLM. Luồng: LLM phân tích prompt (ví dụ "Create order for customer id 7 for product id 3 with quantity 2") → agent `GET /tools` để lấy danh sách tool → chọn tool theo intent → `POST /invoke` → MCP map sang lệnh gọi API backend → kết quả được LLM diễn đạt lại thành câu trả lời thân thiện.

**Use case:** nhân viên call center. Khi khách gọi đến, nhân viên phải thao tác trên năm ứng dụng khác nhau. Một agent như vậy giúp họ xử lý yêu cầu nhanh hơn nhiều.

Demo trực tiếp **bị lỗi**: agent tìm được đơn hàng nhưng không trả về câu trả lời. Giảng viên nhắc đây là chuyện bình thường với mọi hệ thống, chính giảng viên cũng gặp sự cố tương tự (model sinh ảnh không tải được) ở buổi trước.

### 8.3. Hỏi đáp

- **Schema được đưa vào prompt thủ công hay tự động?** Toàn bộ file SQL schema được nạp vào vector DB một lần, **mỗi bảng là một dòng**. Khi truy vấn bằng embedding, hệ thống trả về nhiều chunk tuỳ số lượng cần. Với câu hỏi cần JOIN (ví dụ customer và address), cả hai cấu trúc bảng đều được lấy ra và gửi cho LLM để sinh SQL. Demo MCP thì không dùng RAG.

---

## 9. Compliance Officer

**Người trình bày:** Shital Sawant, làm trong lĩnh vực **Data Loss Prevention (DLP)**.

### 9.1. Mục tiêu

![Goals: Playground và AI as a Compliance Officer](tai-lieu/06-demo-capstone/slides/27-98m00s.jpg)

![Playground: môi trường phát triển có đo lường](tai-lieu/06-demo-capstone/slides/28-98m24s.jpg)

**Mục tiêu 1: dựng một "playground"** giống môi trường kỹ sư dùng ở công ty: quy trình phát triển chuyên nghiệp, đủ tài nguyên, có thể thử nhiều model, chi phí hợp lý, và quan trọng nhất là **có đo lường** (accuracy, latency, cost) để cải thiện dần. Cụ thể: VS Code kết nối qua SSH tới một VM trên GCP, Ollama host các model.

![Compliance Officer: các quy định bảo vệ dữ liệu và mục tiêu dự án](tai-lieu/06-demo-capstone/slides/29-99m12s.jpg)

**Mục tiêu 2: AI làm compliance officer.** Có nhiều quy định bảo vệ dữ liệu (PII, PHI, PCI, GDPR…). Dự án cần:

- **Phát hiện thuộc tính được bảo vệ:** tên, địa chỉ, email, đơn thuốc, chẩn đoán…
- **Phát hiện domain:** y tế, tài chính…
- Kết hợp hai thứ: ví dụ có dữ liệu sức khoẻ kèm chẩn đoán thì đó là PHI (protected health information). Tóm lại: **quy định = PII + domain**.

### 9.2. So sánh model bằng CLI

Một công cụ dòng lệnh nhỏ cho phép đổi model và chạy cùng một đoạn text. Phần chạy thử đọc được trên màn hình:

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

Hai model cho kết quả khác nhau. Câu hỏi đặt ra: **làm sao đánh giá model một cách có hệ thống** để tự tin rằng kết quả đủ tốt cho production?

### 9.3. Prompt và structured output

![System prompt của DLP extractor](tai-lieu/06-demo-capstone/slides/30-104m40s.jpg)

System prompt (file `pii/prompts.py`, phần đọc được trên màn hình):

```text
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
... (phần còn lại bị cắt khỏi màn hình)
```

Prompt ban đầu được ChatGPT giúp soạn, sau đó chỉnh qua nhiều vòng. Prompt có các phần system, assistant và human template. Người trình bày nhấn mạnh: phải biết rõ mình muốn gì thì mới kiểm soát được output của AI.

**Vấn đề định dạng output:** bản đầu dùng graph (LangGraph) trả về hai thuộc tính, nhưng mỗi model trả về một định dạng khác nhau, và code parse ngày càng phức tạp, không thể bảo trì cho production. Giải pháp theo chuẩn ngành là **structured output**: Ollama hỗ trợ truyền **JSON schema** cho model. Sau khi tinh chỉnh, model trả về JSON đúng định dạng. Schema được khai báo bằng Pydantic trong `json_graph.py`:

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

**Thách thức tiếp theo:** prompt có thể rất dài, phải đảm bảo không vượt context window mà vẫn giữ độ chính xác. Hướng giải quyết: dùng model lớn có context window lớn để sinh ví dụ few-shot, hoặc fine-tune một model.

### 9.4. Đánh giá có hệ thống

![report.csv: so sánh phi4 và gemma3 bằng TP, FP, FN, TN, F-score và latency](tai-lieu/06-demo-capstone/slides/31-107m04s.jpg)

1. **Dữ liệu:** gom từ internet và từ các bộ dữ liệu công khai của một số sản phẩm (có cả mẫu positive là dữ liệu cần bảo vệ, và mẫu negative). Gộp thành một file CSV có nhãn (`labeled_set.csv`) gồm nội dung text, vị trí… Khoảng 50 mẫu.
2. **`evaluate.py`:** chạy mọi mẫu qua cả hai model. Kết quả mỗi model được thêm thành các cột mới trong `results.csv`.
3. **`report.py`:** tính các metric và ghi ra `report.csv`.

Để đơn giản, tiêu chí đánh giá được rút gọn thành **một giá trị Boolean**: văn bản này có cần bảo vệ hay không (chưa đánh giá từng thuộc tính hay domain, đó là bước tiếp theo).

| Model | TP | FP | FN | TN | F-score | Avg duration (s) | P90 duration (s) |
|---|---|---|---|---|---|---|---|
| phi4:14b-q8_0 | 16 | 2 | 11 | 18 | 0.7111 | 1.5094 | 1.9954 |
| gemma3:4b | 18 | 3 | 9 | 17 | **0.75** | **1.0868** | **1.2182** |

- **F-score** là độ đo hay dùng cho bài toán phân loại, càng cao càng tốt. Với số liệu trên, F1 = 2·TP / (2·TP + FP + FN), ví dụ phi4 là 32/45 ≈ 0,711.
- Kết quả bất ngờ: **Gemma 3 4B nhỉnh hơn Phi-4 14B** dù nhỏ hơn nhiều.
- **Latency:** chạy Ollama ở chế độ verbose thì response metadata có trường `total_duration`, dùng để tính latency. Người trình bày nói "1,5 milliseconds" cho model lớn, nhưng cột trên màn hình là `Avg_Duration_s`, tức **khoảng 1,5 giây** mỗi request cho Phi-4 và khoảng 1,1 giây cho Gemma.
- Mục tiêu: F-score khoảng **0,9**, vì đây là dữ liệu huấn luyện, dữ liệu thực tế sẽ cho kết quả kém hơn.

### 9.5. Hỏi đáp

- **Dự án này dùng vào đâu?** DLP là lĩnh vực ngăn thông tin người dùng bị rò rỉ ra ngoài. DLP đã trải qua nhiều giai đoạn, machine learning đã ảnh hưởng nhiều, và giờ AI có thể làm DLP linh hoạt hơn: nhiều chức năng có sẵn nhờ LLM mà lập trình viên không cần code riêng. Thách thức là làm cho nó thực tế với ứng dụng doanh nghiệp: phải tốt cả về **accuracy** lẫn **latency**, vì latency là nơi tốn chi phí nhiều nhất. Latency cao thì không thể dùng AI. Bước tiếp theo: prompt engineering, sau đó là fine-tuning.

---

## 10. AI Book Discovery Chat

**Người trình bày:** Sivaraja Sivabada (nhóm số 28, trình bày thêm cuối buổi).

![Giao diện AI Book Discovery Chat](tai-lieu/06-demo-capstone/slides/32-116m48s.jpg)

Mục tiêu: một chatbot giúp tìm sách theo chủ đề, sở thích hoặc tác giả, đồng thời gom lại những gì đã học trong khoá. Người trình bày đã thử nhiều API thư viện sách (có các file `gutendex_api.py`, `openlibrary_api.py` trong project), nhưng tạm chọn **Google Books API** vì dữ liệu hiển thị lên UI tốt nhất.

![HOW_IT_WORKS.md: kiến trúc ứng dụng](tai-lieu/06-demo-capstone/slides/33-118m00s.jpg)

**Kiến trúc** (theo `HOW_IT_WORKS.md`):

1. Frontend `index.html` gọi backend FastAPI (`main.py`, cổng 8000), endpoint `/api/chat`.
2. `ai_chat.py` gọi **Ollama LLM**. LLM tự chuyển câu hỏi tự nhiên thành tham số cho API.
3. `books_api.py` gọi **Google Books API**.
4. Vector store **ChromaDB** (`vector_store_simple`) để semantic search theo sở thích. LangChain tạm bị gỡ vì lỗi tương thích.

**Demo:** tìm "sách trí tuệ nhân tạo của tác giả Ali Aminian". Hệ thống không tìm đúng theo tên tác giả mà trả về 10 cuốn có ngữ cảnh gần nhất. Sau đó yêu cầu tóm tắt cuốn "Understanding Artificial Intelligence" thì nhận được bản tóm tắt. Người trình bày thấy điểm thú vị là hệ thống còn gợi ý sách và chủ đề liên quan, và điều này chỉ có sau khi thêm vector database. Mọi thứ đều miễn phí: API, vector DB, LLM chạy local.

### Hỏi đáp

- **Sách được lấy lúc gọi hay đã index trước?** Vector DB bắt đầu rỗng, không index trước, vì Google Books có quá nhiều sách. Từ lần gọi đầu tiên, kết quả được lưu dần vào vector DB và dùng làm ngữ cảnh cho các lần sau.
- **Câu hỏi tự nhiên được dịch thành API request thế nào?** LLM xử lý: nó trích từ câu hỏi các tham số cần truyền vào API.

---

## 11. QuizMaster AI

**Người trình bày:** Bhanu Anishetty (dự án làm cùng Sumana Potluru). **Mục tiêu:** tự sinh câu hỏi trắc nghiệm từ tài liệu khoá học để học viên tự kiểm tra kiến thức. Người trình bày kể mình thường phải đọc lại nhiều lần mới nắm được khái niệm, nên muốn có công cụ tự đánh giá.

![README của QuizMaster AI](tai-lieu/06-demo-capstone/slides/34-124m16s.jpg)

Ý tưởng lớn là đọc toàn bộ slide, sơ đồ, PDF của khoá (tuần 1–6) để sinh câu hỏi cả dạng factual lẫn reasoning. Bản POC hiện tại thu hẹp lại:

- **Corpus:** chỉ một trang lịch học của khoá "Become an AI Engineer", in ra thành PDF.
- Trích kiến thức có cấu trúc từ PDF, chia thành text chunk, build **FAISS** vector index.
- **Engine sinh câu hỏi:** lấy chunk liên quan rồi tạo câu hỏi trắc nghiệm bằng model Ollama (**mistral:7b** và **phi3:mini**). Output được chuẩn hoá thành JSON có cấu trúc để UI luôn hiển thị nhất quán.
- **UI Streamlit**, chạy hoàn toàn local, không gọi API.

![Trang lịch học khoá Become an AI Engineer được dùng làm corpus](tai-lieu/06-demo-capstone/slides/35-125m12s.jpg)

### 11.1. Code sinh câu hỏi

![generate_questions.py: retrieval và parse câu hỏi](tai-lieu/06-demo-capstone/slides/36-130m48s.jpg)

Phần đọc được trong `scripts/generate_questions.py`:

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

def retrieve_context(query, top_k=3):
    """Retrieve top-k chunks most relevant to a query."""
    query_vec = embedder.encode([query])
    D, I = index.search(query_vec, top_k)
    results = [records[i] for i in I[0] if i < len(records)]
    return "\n\n".join([r["text"] for r in results])

def parse_questions_to_json(raw_text):
    """Parse quiz text in the standardized format with 'Answer: X'"""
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
        # ... (phần còn lại không hiện trên màn hình)
```

Ba file chính:

- `app/quiz_app.py`: nhận chủ đề và model, hiển thị quiz, quản lý session state (câu trả lời, bài nộp, điểm), ghi kết quả vào CSV.
- `scripts/generate_questions.py`: lấy chunk từ vector store, đưa cho model, parse output thành JSON, trả về cho Streamlit.
- `scripts/ollama_utils.py`: model mặc định, nạp model, prompt template, gọi inference local qua Ollama.

### 11.2. Demo

![Quiz chủ đề "Reasoning Models" sinh bằng mistral:7b](tai-lieu/06-demo-capstone/slides/37-135m36s.jpg)

Chọn chủ đề "Reasoning Models" với `mistral:7b`. Lần này sinh quiz chậm hơn nhiều so với lúc thử trước (thường 30–40 giây), có lẽ do chia sẻ màn hình chiếm bộ nhớ. Các câu hỏi bám đúng nội dung trang lịch học, ví dụ "Bài nào được xếp lịch vào thứ Bảy, 1/11?", "Khoá học có bao nhiêu phần?". Sau khi nộp bài, điểm được lưu vào CSV, và sidebar cập nhật lịch sử: chủ đề, model, điểm, phần trăm, điểm cao nhất.

**Hướng phát triển:** mở rộng corpus ra toàn bộ tài liệu khoá học (kể cả sơ đồ và video), biến thành công cụ sinh đề thi, thậm chí cấp chứng chỉ. Người trình bày làm trong ngành sản xuất, nơi nhân viên phải thi về quy trình an toàn hằng tuần, nên công cụ này cũng dùng được ở đó, hoặc để phụ huynh kiểm tra kiến thức con từ sách giáo khoa.

### Hỏi đáp

- **Đưa slide vào bằng cách nào?** Hiện tại là chụp hoặc in trang ra PDF. Sau này sẽ trích từ nhiều slide và ảnh, kể cả sơ đồ.
- **Góp ý về video:** nên dùng **transcript** của video làm nguồn cho RAG thay vì xử lý video trực tiếp.

Buổi demo kéo dài quá giờ khoảng 20 phút. Sẽ có thêm một buổi demo nữa (30/11) cho các dự án chưa trình bày.

---

## 12. So sánh và bài học chung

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
- **Agent dễ gặp sự cố:** OOM, treo ở "Thought:", demo MCP lỗi. Một pipeline cố định đôi khi là lựa chọn thực tế hơn.
- **An toàn khi cho AI thao tác dữ liệu:** giới hạn quyền chỉ đọc cho text-to-SQL, không tự động gửi email khi người dùng chưa xem lại.
- **Local LLM (Ollama)** được ưa chuộng vì riêng tư, không tốn phí token và giúp học được nhiều hơn.

---

## 13. Tóm tắt nhanh

- **Buổi học:** demo capstone project ngày 9/11 của khoá "Become an AI Engineer". Mỗi dự án khoảng 10 phút trình bày và 2–3 phút hỏi đáp. Feedback gửi qua chat và kênh capstone trên course portal.
- **AI Travel Planner:** React + FastAPI + CrewAI + Gemini + SerpAPI. AI chọn chuyến bay, khách sạn và viết lịch trình, có giải thích lý do.
- **SQL Query Buddy:** text-to-SQL bằng RAG trên schema metadata (ChromaDB), GPT-4, ReAct retry, chỉ đọc. Dữ liệu và metadata đều do LLM sinh.
- **Career Assistant:** RAG trên CV (FAISS), lấy kỹ năng, gọi Remotive API, soạn email. Agent bị OOM nên chuyển sang pipeline cố định.
- **10K IQ:** RAG trên báo cáo 10-K có trích dẫn và confidence score. Phát triển từ v1 (một agent) lên v2 (LangGraph multi-agent, PostgreSQL checkpointer, Qdrant 768 chiều, llama3.1:8b). Bài học: dict thay list để truy vấn nhiều công ty, deterministic planning nhanh hơn 40%.
- **Customer Service Bot:** Telegram + trang admin, RAG (Weaviate hybrid search) là một tool của agent, đặt lịch kiểm tra bảng giờ làm việc trong PostgreSQL, không bịa khi thiếu thông tin.
- **AI Photography Coach:** FAISS + TinyLlama + LangChain chạy trên CPU. Tab hỏi đáp có nguồn (temperature thấp), tab danh sách cảnh chụp bằng chain-of-thought (temperature cao).
- **SQL Generator + OM Agent:** pgvector + Gemini cho text-to-SQL. Agent gọi tool qua MCP server đặt trên FastAPI cho nhân viên call center (demo bị lỗi).
- **Compliance Officer:** phát hiện PII/PHI bằng prompt + structured output của Ollama. Đánh giá trên khoảng 50 mẫu có nhãn: gemma3:4b đạt F-score 0,75 và khoảng 1,1 giây mỗi request, nhỉnh hơn phi4:14b (0,71 và khoảng 1,5 giây).
- **AI Book Discovery Chat:** Ollama chuyển câu hỏi thành tham số Google Books API, ChromaDB lưu dần kết quả để gợi ý sách liên quan.
- **QuizMaster AI:** FAISS + sentence-transformers + Mistral 7B/Phi-3 mini sinh câu hỏi trắc nghiệm từ tài liệu khoá học, parse bằng regex thành JSON, lưu điểm vào CSV.

---

[← Bài trước](05-2-project-agent-sinh-anh-video.md) · [Mục lục](README.md)
