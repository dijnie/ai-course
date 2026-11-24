# Deep Dive Project 2: Build a Customer Support Chatbot — Hướng dẫn chi tiết

[← Bài trước](02-1-ly-thuyet-finetune-prompt-rag.md) · [Mục lục](README.md) · [Bài tiếp →](03-1-ly-thuyet-agent.md)

- **Nguồn:** video `Session 2: Build a Customer Support Chatbot P2.mp4` (2 giờ 17 phút), buổi live sau bài giảng tuần 2. Giảng viên chạy lại notebook `rag_chatbot.ipynb` của Project 2 từng cell một (load PDF, chunking, embedding, FAISS, Ollama, RAG chain, Streamlit), sau đó trả lời câu hỏi từ phút 82.
- **Slide:** 33 ảnh chụp màn hình trong thư mục `slides/`, tên file có dạng `số thứ tự - mốc thời gian trong video`. Hai ảnh trong phần hỏi đáp đã che webcam của học viên.
- **Transcript:** phiên âm tự động bằng Whisper, nằm trong `tai-lieu/02-2-project-chatbot-rag/transcript.txt` và `tai-lieu/02-2-project-chatbot-rag/transcript.json` (có mốc thời gian). Nhiều từ bị nghe sai, ví dụ "face/Phias" là FAISS, "Langchand/line chain" là LangChain, "Olama/Alama" là Ollama, "extremely/streamlet" là Streamlit, "geometry" là Gemma 3, "GTSM/GT is small" là gte-small, "rat/Rack chatbot" là `rag-chatbot`, "Kanda" là conda, "Pi PDF loader" là `PyPDFLoader`, "Rodox" là `raw_docs`, "coin three" là Qwen3, "MTA leaderboard" là MTEB, "scan" là ScaNN, "Open Air" là OpenAI, "Raft/RAC" là RAFT, "Tindai Book Book" là OpenAI Cookbook. Bài này đã sửa theo màn hình.
- **Code:** các đoạn code dưới đây được dựng lại từ màn hình và lời giảng. Giảng viên code trực tiếp và sửa lỗi ngay trong buổi, nên bài ghi lại phiên bản cuối đã chạy được. Chỗ nào màn hình chỉ thấy một phần thì có ghi chú.

## Mục lục

1. [Bối cảnh, dữ liệu và lộ trình](#1-bối-cảnh-dữ-liệu-và-lộ-trình) (00:00)
2. [Chuẩn bị môi trường và import](#2-chuẩn-bị-môi-trường-và-import) (04:00)
3. [Data preparation: load tài liệu](#3-data-preparation-load-tài-liệu) (12:00)
4. [Data preparation: chunking](#4-data-preparation-chunking) (22:30)
5. [Build a retriever: embedding model](#5-build-a-retriever-embedding-model) (26:30)
6. [Build a retriever: FAISS và retriever](#6-build-a-retriever-faiss-và-retriever) (35:00)
7. [Generation engine: Ollama và Gemma 3](#7-generation-engine-ollama-và-gemma-3) (43:00)
8. [Build a RAG: system prompt và PromptTemplate](#8-build-a-rag-system-prompt-và-prompttemplate) (52:00)
9. [Build a RAG: chain và kiểm thử](#9-build-a-rag-chain-và-kiểm-thử) (61:00)
10. [Streamlit UI](#10-streamlit-ui) (73:30)
11. [Hỏi đáp](#11-hỏi-đáp) (82:00)
12. [Tóm tắt nhanh](#12-tóm-tắt-nhanh)

---

## 1. Bối cảnh, dữ liệu và lộ trình

Nội dung tuần 2 (fine-tuning, prompt engineering, RAG) hợp nhất với công ty nhỏ và startup, tức những nơi không muốn tự huấn luyện foundation model. Các startup làm ứng dụng thường bắt đầu bằng RAG, rồi mới chuyển sang parameter-efficient fine-tuning nếu RAG chưa đủ. Project 2 cho thấy việc này đơn giản thế nào trong thực tế khi dựa vào các thư viện có sẵn. Giảng viên nói trước rằng thỉnh thoảng sẽ cố ý làm lệch khỏi lời giải chuẩn để thử nghiệm trực tiếp, và buổi này sẽ ngắn hơn tuần trước vì dùng nhiều thư viện hơn.

![Learning objectives và roadmap 6 bước của notebook](tai-lieu/02-2-project-chatbot-rag/slides/01-01m52s.jpg)

**Mục tiêu học** (theo notebook):

- **Ingest & chunk** tài liệu phi cấu trúc.
- **Embed** các chunk và **index** bằng FAISS.
- **Retrieve** context và **craft prompts**.
- **Chạy** một LLM open-weight cục bộ bằng Ollama.
- **Xây** một chain RAG (Retrieval-Augmented Generation).
- **Đóng gói** vòng hội thoại trong một web UI Streamlit tối giản.

**Lộ trình 6 bước:**

1. Environment setup.
2. Data preparation: (a) load tài liệu nguồn, (b) chunk văn bản.
3. Build a retriever: (a) sinh embedding, (b) dựng FAISS vector index.
4. Build a generation engine: load model Gemma3-1B qua Ollama và chạy sanity check.
5. Build a RAG: nối system prompt, retriever và LLM.
6. (Optional) Streamlit UI: bọc mọi thứ vào một web app đơn giản.

### Dữ liệu: 4 file PDF của một cửa hàng giả tưởng

Giảng viên tự tạo 4 file PDF cho cửa hàng thương mại điện tử giả tưởng **Everstorm Outfitters**, nằm trong thư mục `project_2/data` của repo khoá học:

- `Everstorm_Payment_refund_and_security.pdf`: câu hỏi thường gặp về thanh toán, hoàn tiền.
- `Everstorm_Product_sizing_and_care_guide.pdf`: bảng size và hướng dẫn bảo quản.
- `Everstorm_Return_and_exchange_policy.pdf`: chính sách đổi trả.
- `Everstorm_Shipping_and_Delivery_Policy.pdf`: nơi giao hàng, thời gian xử lý, phí ship, đổi địa chỉ, mất hàng, liên hệ.

![Một trang trong chính sách giao hàng của Everstorm](tai-lieu/02-2-project-chatbot-rag/slides/02-03m52s.jpg)

Các file có bảng biểu và định dạng không hoàn toàn sạch. Điều này là cố ý, để thấy việc load PDF hoạt động thế nào và có những hạn chế gì. Thực tế, công ty có hàng trăm file, không chỉ PDF mà còn ảnh, URL trỏ đến trang có nội dung… Đó là knowledge base nội bộ mà họ muốn "bơm" vào LLM.

---

## 2. Chuẩn bị môi trường và import

### File `environment.yml`

![environment.yml với các phiên bản thư viện cố định](tai-lieu/02-2-project-chatbot-rag/slides/03-05m04s.jpg)

```yaml
name: rag-chatbot
channels:
  - conda-forge
dependencies:
  - python=3.11
  - pip
  - pip:
      - langchain==0.3.25
      - langchain-community==0.3.24
      - sentence-transformers==4.1.0
      - streamlit==1.45.1
      - openai==1.79.0
      - faiss-cpu==1.11.0
      - unstructured==0.17.2
```

Giảng viên nhắc rằng cần bổ sung `ipykernel` (học viên đã góp ý). Lý do cố định phiên bản: nhiều câu hỏi trên portal là lỗi xung đột phiên bản. Các thư viện như LangChain thay đổi liên tục, nên `pip install langchain` bản mới nhất có thể làm hỏng code. Ở công ty, tìm ra nguyên nhân khi một phiên bản mới làm vỡ hệ thống thường tốn rất nhiều thời gian.

Lần này notebook **chạy trên máy cá nhân** (không dùng Colab):

```bash
conda env list                 # xem các môi trường đã có
conda activate rag-chatbot
pip show streamlit             # kiểm tra nhanh phiên bản (1.45.1)
```

Sau đó chọn kernel `rag-chatbot` trong Jupyter (VS Code).

### Import thư viện

![Cell import, có chú thích lý do dùng từng thư viện](tai-lieu/02-2-project-chatbot-rag/slides/04-10m08s.jpg)

```python
import os, pathlib, textwrap, glob

# Load tài liệu từ nhiều nguồn (URL, file text, PDF)
from langchain_community.document_loaders import UnstructuredURLLoader, TextLoader, PyPDFLoader

# Chia văn bản dài thành các chunk nhỏ để embedding
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Vector store để lưu và truy vấn embedding hiệu quả bằng FAISS
from langchain.vectorstores import FAISS

# Sinh text embedding bằng model của OpenAI hoặc Hugging Face
from langchain.embeddings import OpenAIEmbeddings, HuggingFaceEmbeddings, SentenceTransformerEmbeddings

# Dùng LLM cục bộ (ví dụ qua Ollama) để sinh câu trả lời
from langchain.llms import Ollama

# Chain truy hồi kết hợp retriever, prompt và LLM
from langchain.chains import ConversationalRetrievalChain

# Tạo prompt cho hệ thống RAG
from langchain.prompts import PromptTemplate
```

- **LangChain** là framework mã nguồn mở để xây ứng dụng dựa trên LLM: load model, document loader, retrieval (bọc FAISS), tạo chain… Rất tiện cho prototype và ứng dụng nhỏ. Trang *Document loaders* của LangChain liệt kê rất nhiều loại nguồn (CSV, web, PDF…).
- FAISS ở đây được import qua LangChain, nhưng FAISS cũng là thư viện độc lập (của Meta) với tài liệu riêng. Có thể cài FAISS gốc và dùng trực tiếp.
- Học viên sau đó nhận xét đúng rằng notebook chỉ dùng `SentenceTransformerEmbeddings`, còn `OpenAIEmbeddings` và `HuggingFaceEmbeddings` là không cần thiết.

---

## 3. Data preparation: load tài liệu

Chuẩn bị dữ liệu nghĩa là đưa dữ liệu từ nơi lưu trữ vào bộ nhớ ở dạng văn bản (với ảnh thì là dạng pixel), rồi chunk nó. Project này chỉ làm với PDF và text, và hầu hết đều dùng thư viện có sẵn, không phải tự viết từ đầu.

### Lấy danh sách file

![glob lấy đường dẫn 4 file PDF](tai-lieu/02-2-project-chatbot-rag/slides/05-13m20s.jpg)

```python
pdf_paths = glob.glob("data/Everstorm_*.pdf")
raw_docs = []
print(pdf_paths)   # 4 đường dẫn
```

Khi có thêm tài liệu, chỉ cần bỏ vào thư mục `data/`, dòng `glob` sẽ lấy hết.

### Load PDF bằng `PyPDFLoader`

> **Ý chính của giảng viên:** "Không ai được kỳ vọng phải thuộc cách dùng các method hay thư viện này." Chúng thay đổi liên tục và thư viện mới xuất hiện suốt. Cách thực tế là tìm trên Google (ví dụ "pdf loader"). Kết quả đầu tiên là trang của LangChain, điều đó cũng cho thấy ta đang dùng một thư viện hợp lý. Sau đó đọc ví dụ để biết input, output.

Thử với một file trước:

```python
tmp = PyPDFLoader(pdf_paths[0])   # mới chỉ là object loader
tmp = PyPDFLoader(pdf_paths[0]).load()
print(tmp[0].page_content)
```

Kết quả `load()` là một list các `Document`. Mỗi `Document` có `metadata` (producer, creator, title, `source`, `total_pages`… lấy từ chính file) và `page_content` là văn bản thật. Mỗi trang PDF là một `Document`, vì thế dùng `extend` thay vì `append`.

![Vòng lặp load toàn bộ PDF: 8 trang từ 4 file](tai-lieu/02-2-project-chatbot-rag/slides/06-17m36s.jpg)

```python
for path in pdf_paths:
    tmp = PyPDFLoader(path).load()
    raw_docs.extend(tmp)

print(f"Loaded {len(raw_docs)} PDF pages from {len(pdf_paths)} files.")
# Loaded 8 PDF pages from 4 files.
```

Vài dòng cảnh báo `Ignoring wrong pointing object …` của thư viện PDF có thể bỏ qua.

### (Optional) Load trang web

Phần này không bắt buộc, chỉ để cho thấy cách làm tương tự với URL. Giảng viên lấy vài trang tài liệu ngẫu nhiên về shipping và refund (BigCommerce). Có thể thay bằng URL của cửa hàng mình.

![WebBaseLoader: lấy 2 tài liệu từ web](tai-lieu/02-2-project-chatbot-rag/slides/07-21m20s.jpg)

```python
URLS = [
    "https://developer.bigcommerce.com/docs/store-operations/shipping",
    "https://developer.bigcommerce.com/docs/store-operations/orders/refunds",
    # --- Stripe - disputes & chargebacks ---
    # "https://docs.stripe.com/disputes",
    # --- WooCommerce - REST API reference ---
    # "https://woocommerce.github.io/woocommerce-rest-api-docs/v3.html",
]
from langchain_community.document_loaders import WebBaseLoader
loader = WebBaseLoader(URLS)
raw_docs = loader.load()
print(f"Fetched {len(raw_docs)} documents from the web.")
# Fetched 2 documents from the web.
```

Mẫu giống hệt PDF: tạo object loader rồi gọi `load()`. Lời giải tham khảo còn có cơ chế fallback (bắt exception và dùng bản offline) nếu tải web lỗi. Sau khi thử, giảng viên chạy lại cell PDF để `raw_docs` quay về 8 trang PDF, vì phần còn lại của project dựa trên PDF.

---

## 4. Data preparation: chunking

![RecursiveCharacterTextSplitter: 8 trang thành 42 chunk](tai-lieu/02-2-project-chatbot-rag/slides/08-26m32s.jpg)

```python
chunks = []
text_splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=30)
chunks = text_splitter.split_documents(raw_docs)

print(f"✅ {len(chunks)} chunks ready for embedding")   # 42 chunks
print(chunks[0])
```

- `chunk_size` và `chunk_overlap` là hyperparameter. Ở đây bắt đầu với 300 ký tự và overlap 30.
- `split_documents` nhận list `Document` và trả về list `Document` nhỏ hơn. Mỗi chunk vẫn chỉ là một đoạn văn bản (`page_content`) kèm metadata.
- Giảng viên mở lại ví dụ chunking trên Excalidraw của bài giảng: một đoạn văn bị cắt thành 4 mảnh, mảnh sau bắt đầu bằng "form of" mà mảnh trước cũng kết thúc bằng "form of". Phần lặp lại đó chính là overlap.

---

## 5. Build a retriever: embedding model

Retriever giúp pipeline RAG tra cứu nhanh những đoạn context nhỏ, liên quan, lúc truy vấn. Gồm hai phần: (1) load model để sinh embedding, tức biến mỗi chunk thành một vector độ dài cố định mang ngữ nghĩa, và (2) lưu các embedding vào vector database.

### Embedding model là gì

Embedding model biến dữ liệu phi cấu trúc (text, ảnh) thành vector trong một không gian có ý nghĩa: hai đoạn văn hoặc hai ảnh giống nhau sẽ có vector nằm gần nhau. Vì thế embedding dùng được cho tìm kiếm, clustering và gợi ý (tìm những item ở gần một item cho trước). Vector chỉ là một dãy số, con người không đọc hiểu được.

OpenAI có các embedding model như `text-embedding-3-small`. Để so sánh các model, có bảng xếp hạng **MTEB** trên Hugging Face.

![MTEB leaderboard (Multilingual, v2)](tai-lieu/02-2-project-chatbot-rag/slides/09-29m52s.jpg)

Trên màn hình lúc đó: `gemini-embedding-001` đứng đầu, tiếp theo là `Qwen3-Embedding-8B`, `Qwen3-Embedding-4B`, `Qwen3-Embedding-0.6B`. Embedding model nhỏ hơn LLM rất nhiều, vì nhiệm vụ đơn giản hơn: chỉ cần học cách ánh xạ input vào không gian embedding. Model tốt thứ hai chỉ có khoảng 8 tỷ tham số (số tham số của Gemini thì không công bố). Càng xuống dưới bảng, model càng nhỏ và kém hơn nhưng hiệu quả hơn, như `gte-base`, `gte-small`.

### Load `gte-small` và thử

```python
embedding_vector = []
embeddings = SentenceTransformerEmbeddings(model_name="thenlper/gte-small")   # mất ~7 giây
print(embeddings)   # có max_seq_length = 512
```

- `max_seq_length = 512` chính là context window của embedding model. Input dài hơn 512 token sẽ không được xử lý hiệu quả. Các chunk 300 ký tự ở đây đủ ngắn.
- Nên tách cell load model riêng để khỏi phải load lại mỗi lần chạy.

![Thử embed: vector có 384 chiều](tai-lieu/02-2-project-chatbot-rag/slides/10-34m48s.jpg)

```python
text = "Hello world!"
embedding_vector = embeddings.embed_query(text)
print(embedding_vector)
print(len(embedding_vector))   # 384
```

Vậy `gte-small` nhận chuỗi tối đa 512 token và trả về vector **384 chiều**. Về lý thuyết có thể lặp qua từng chunk và gọi `embed_query`, nhưng như vậy không hiệu quả. Phần sau dùng FAISS để làm việc này.

> Trong phần hỏi đáp, giảng viên xin lỗi vì đặt tên biến chưa tốt: ở một bản cell, model được gán vào `embedding_model` nhưng lại gọi `embeddings.embed_query(...)`. Bài này dùng một tên thống nhất là `embeddings`.

---

## 6. Build a retriever: FAISS và retriever

### Từ chunk đến vector database trong một dòng

Theo tài liệu `langchain_community.vectorstores.faiss.FAISS`, `FAISS.from_documents(docs, embedding)` nhận list document và embedding model, rồi trả về vector database. Bên trong, FAISS dùng các cấu trúc dữ liệu (kiểu hashing) để giữ mọi thứ hiệu quả. Dù có hàng triệu chunk và embedding model lớn hơn nhiều, cách này vẫn tương đối nhanh.

FAISS không phải lựa chọn duy nhất. Google có **ScaNN** (Scalable Nearest Neighbors) làm cùng việc.

![Benchmark ScaNN so với các thư viện ANN khác trên glove-100-angular](tai-lieu/02-2-project-chatbot-rag/slides/11-38m24s.jpg)

Biểu đồ trong README của ScaNN so tốc độ (queries per second) theo độ chính xác (Recall@10). ScaNN đứng trên cùng, FAISS (`faiss-ivf`) cũng có mặt. Theo giảng viên, FAISS là thư viện ông thấy được dùng nhiều nhất ở các công ty.

### Tạo retriever

Mục đích của việc embed là để truy vấn sau này: khi có query (ví dụ "red car"), hệ thống ánh xạ nó vào cùng không gian, tìm các điểm gần nhất và trả lại nội dung gốc của chúng.

![FAISS.from_documents, as_retriever với k=8: 42 embedding](tai-lieu/02-2-project-chatbot-rag/slides/12-42m16s.jpg)

```python
vectordb = FAISS.from_documents(chunks, embeddings)
retriever = vectordb.as_retriever(search_kwargs={"k": 8})
print("✅ Vector store with", vectordb.index.ntotal, "embeddings")
# ✅ Vector store with 42 embeddings
```

- `k` là số chunk trả về mỗi lần truy vấn. Tài liệu `as_retriever` ghi mặc định là 4. Ở đây đặt 8.
- `vectordb.index.ntotal = 42`, khớp với số chunk.
- `vectordb` còn có nhiều thứ để khám phá: `similarity_search`, `index` (có `ntotal`, `metric_type`…).

> **Ý chính của giảng viên:** ông cũng phải tra Google để biết cách tạo retriever từ FAISS trong LangChain. "Nhiều thứ phải Google, chúng thay đổi liên tục và tôi cũng hay quên." Đó là quy trình bình thường hằng ngày của mọi người.

---

## 7. Generation engine: Ollama và Gemma 3

Lõi của mọi hệ RAG là một **LLM**. Retriever tìm thông tin liên quan, LLM dùng thông tin đó để sinh câu trả lời mạch lạc theo ngữ cảnh.

![Phần 4 của notebook: Gemma 3 (1B) và Ollama](tai-lieu/02-2-project-chatbot-rag/slides/13-46m08s.jpg)

### Chọn model

Project dùng **Gemma 3 1B**, một model nhỏ. Nó có thể trả lời sai khi câu hỏi phức tạp. Một số học viên đã báo trên portal rằng khi thêm tài liệu hoặc hỏi khó hơn, kết quả không còn hữu ích. Gần như chắc chắn là do model nhỏ.

> **Ý chính của giảng viên:** rất nhiều vấn đề được giải quyết chỉ bằng cách đổi sang model mạnh hơn. Đổi lại là chi phí cao hơn và thời gian xử lý lâu hơn.

Thư viện model của Ollama có GPT-OSS (model open-weight mới nhất của OpenAI), Qwen3, DeepSeek-R1, Gemma 3 (có bản 270M rất nhỏ, và các bản 4B, 12B nếu có GPU hoặc dùng Colab), Llama, Phi… Tất cả đều là model open-weight.

### Ollama và vLLM

**Ollama** là runtime gọn nhẹ để quản lý và phục vụ LLM open-weight trên máy cục bộ. Nó cung cấp:

- REST API đơn giản ở `localhost:11434`, code giao tiếp với model qua HTTP.
- Model registry và công cụ dòng lệnh để pull, chạy, quản lý model.
- Hỗ trợ nhiều model (Gemma, Llama, Mistral, Phi…), rất hợp để thử nghiệm.

Không cần API key hay Internet sau khi model đã tải về. **vLLM** làm cùng việc nhưng có khả năng mở rộng tốt hơn và sẵn sàng cho production hơn. Ở nơi giảng viên làm việc, họ ưu tiên vLLM. Ollama thì tuyệt vời cho thử nghiệm, prototype, phát triển cục bộ.

### Cài đặt và chạy server

![Các bước cài Ollama, chạy server và pull model](tai-lieu/02-2-project-chatbot-rag/slides/14-48m40s.jpg)

```bash
# macOS
brew install ollama
# Linux
curl -fsSL https://ollama.com/install.sh | sh
# Windows: dùng bộ cài ở https://ollama.com/download

# Terminal 1: chạy server, giữ terminal này mở
ollama serve            # lắng nghe ở http://localhost:11434

# Terminal 2: pull model
ollama pull gemma3:1b
ollama pull gemma3:270m # thử thêm bản nhỏ hơn
```

Khi chạy `ollama pull`, terminal của server hiện request `POST /api/pull` với mã 200. Chỉ dùng được model đã pull. Gọi một model chưa pull sẽ báo lỗi.

### Sanity check

![Gọi Gemma 3 1B qua Ollama: model tự giới thiệu](tai-lieu/02-2-project-chatbot-rag/slides/15-52m08s.jpg)

```python
llm = Ollama(model="gemma3:1b", temperature=0.1)

text = "Hi, what is your name?"
response = llm.invoke(text)
response
# 'Hello! I'm Gemma, a large language model created by the Gemma team at Google DeepMind.'
```

`temperature=0.1` bảo model đừng sáng tạo, hãy sinh output nhất quán, dễ đoán nhất. Với câu đơn giản thì khó thấy khác biệt chất lượng giữa model nhỏ và lớn, nhưng với prompt khó thì sẽ thấy rõ.

---

## 8. Build a RAG: system prompt và PromptTemplate

Đã có embedding, retriever và LLM. Giờ ghép chúng lại thành RAG.

### System prompt

![SYSTEM_TEMPLATE trước khi sửa lỗi {source}](tai-lieu/02-2-project-chatbot-rag/slides/16-54m48s.jpg)

```python
SYSTEM_TEMPLATE = """
You are a **Customer Support Chatbot**. Use only the information in CONTEXT to answer.
If the answer is not in CONTEXT, respond with "I'm not sure from the docs."

Rules:
1) Use ONLY the provided <context> to answer.
2) If the answer is not in the context, say: "I don't know based on the retrieved documents."
3) Be concise and accurate. Prefer quoting key phrases from the context.
4) When possible, cite sources as [source: source] using the metadata.

CONTEXT:
{context}

USER:
{question}
"""
```

- Dòng "chỉ dùng thông tin trong CONTEXT" nhằm buộc model bám vào dữ kiện trong knowledge base.
- Dòng "nếu không có trong CONTEXT thì trả lời *I'm not sure from the docs*" rất quan trọng. Bỏ nó đi thì model hallucinate nhiều hơn. Model vẫn sẽ hallucinate, nhưng có lẽ ít hơn.
- Đây là **template**, chưa phải system message. `{context}` và `{question}` sẽ được thay lúc runtime: khi có câu hỏi, retriever lấy tài liệu liên quan để tạo context, còn câu hỏi thật của người dùng thay vào `{question}`.

**Lỗi cố ý giữ lại:** bản gốc ghi `[source: {source}]`. Python coi mọi `{...}` là chỗ cần điền khi format, nên template đòi thêm biến `source`, vốn không tồn tại. Mục đích ở đây chỉ là cho LLM xem ví dụ cách trích dẫn, còn nguồn thật LLM sẽ tự lấy từ context. Cách sửa: bỏ cặp ngoặc nhọn, thành `[source: source]`.

### PromptTemplate

Theo tài liệu LangChain, `PromptTemplate` là object biết cách format template. Ví dụ trong tài liệu: `PromptTemplate.from_template("Say {foo}")` rồi `prompt.format(foo="bar")`.

![Tạo PromptTemplate và thử format](tai-lieu/02-2-project-chatbot-rag/slides/17-60m00s.jpg)

```python
prompt = PromptTemplate(input_variables=["context", "question"], template=SYSTEM_TEMPLATE)
formatted = prompt.format(context="no refund policy", question="what is the refund policy.")
print(formatted)
```

Lúc đầu giảng viên gõ nhầm `"questions"` nên bị lỗi thiếu biến, sửa thành `"question"` thì chạy. Kết quả là system prompt ban đầu với `{context}` đã thành "no refund policy" và `{question}` đã thành câu hỏi. Tạo template một lần, lúc runtime chỉ cần thay bằng context truy hồi được và câu hỏi.

---

## 9. Build a RAG: chain và kiểm thử

### Ghép thành chain

![Sơ đồ RAG: retrieval và generation được bọc trong một chain](tai-lieu/02-2-project-chatbot-rag/slides/18-63m20s.jpg)

`ConversationalRetrievalChain.from_llm` nhận LLM, retriever và prompt template, rồi trả về một **chain**: một object chứa toàn bộ hệ thống trong sơ đồ. Khi biết câu hỏi của người dùng, chỉ cần đưa vào chain, mọi việc còn lại nó lo. Giảng viên nhắc: các API này có thể bị deprecate và thay bằng cách mới theo thời gian, nhưng nếu giữ đúng môi trường conda với các phiên bản đã cố định thì vẫn chạy.

![Code tạo chain hoàn chỉnh](tai-lieu/02-2-project-chatbot-rag/slides/19-66m56s.jpg)

```python
prompt = PromptTemplate(input_variables=["context", "question"], template=SYSTEM_TEMPLATE)

llm = Ollama(model="gemma3:1b", temperature=0.1)

chain = ConversationalRetrievalChain.from_llm(
    llm,
    retriever,
    combine_docs_chain_kwargs={"prompt": prompt},
    return_source_documents=True,
)
```

- `combine_docs_chain_kwargs={"prompt": prompt}` truyền prompt template vào chain. Lần đầu giảng viên truyền sai và bị lỗi, rồi dán lại code đúng.
- `return_source_documents=True` yêu cầu chain trả về các tài liệu đã tìm được, phục vụ việc trích dẫn.

### Kiểm thử với 3 câu hỏi

![Vòng lặp kiểm thử với chat_history](tai-lieu/02-2-project-chatbot-rag/slides/20-70m16s.jpg)

```python
test_questions = [
    "If I'm not happy with my purchase, what is your refund policy and how do I start a return?",
    "How long will delivery take for a standard order, and where can I track my package once it ships?",
    "What's the quickest way to contact your support team, and what are your operating hours?",
]

chat_history = []
for q in test_questions:
    result = chain({"question": q, "chat_history": chat_history})
    chat_history.append((q, result["answer"]))
    print(f"\nQ: {q}\nA: {result['answer'][:350]}...")
```

Lần thử đầu chỉ truyền `question` thì chain báo thiếu `chat_history`. Chain bắt buộc có lịch sử hội thoại, nên truyền cả hai trong một dict. Với Gemma 3 1B trên máy của giảng viên, mỗi lần chạy mất khoảng 17–19 giây. Trên Colab sẽ nhanh hơn nhiều.

![Câu trả lời của chatbot cho 3 câu hỏi](tai-lieu/02-2-project-chatbot-rag/slides/21-70m48s.jpg)

Đánh giá câu trả lời:

- **Refund:** model mở đầu đúng như system prompt yêu cầu ("based on the provided context"). Tài liệu ghi 30 ngày kể từ khi giao hàng để hoàn tiền hoặc đổi size miễn phí. Nhưng model nói hoàn tiền cho hàng lỗi "within 12 days of delivery", và ở lần chạy trước còn nói "3-day return window". Đó là **hallucination**.
- **Delivery:** khá ổn, đưa ra thời gian và cách theo dõi.
- **Contact:** đúng giờ live chat 08:00–18:00 MT và email `logistics@everstorm.example`. Số điện thoại gần đúng nhưng sai vài chữ số so với tài liệu (+1 (406) 555-0199).

Theo giảng viên, đây là vấn đề của model. Đổi sang model 8B trở lên thì những lỗi này sẽ biến mất.

### RAG thực chất là gì

> **Ý chính của giảng viên:** một ứng dụng "RAG-based" thực chất chỉ là một **object chain** (nếu dùng LangChain; thư viện khác cũng thường là một object). Object này giữ ba thứ: một **LLM** cho phần generation, một **retriever** đã chứa ánh xạ từ chunk sang embedding, và một **prompt template**. Muốn dùng thì gửi câu hỏi vào và giữ `chat_history`.

`chat_history` là list các cặp (câu hỏi, câu trả lời) tích luỹ qua từng lượt. Thực tế, lịch sử này được giữ **theo từng người dùng, từng phiên**. Khi người dùng mở phiên mới thì không mang lịch sử cũ sang, trừ khi thiết kế thêm cơ chế memory phức tạp hơn.

---

## 10. Streamlit UI

Streamlit là thư viện rất dễ dùng để làm UI không dành cho production, tiện cho prototype và demo. Cài bằng `pip install streamlit`. Giảng viên dán sẵn code UI và nói lời giải sẽ được phát hành sau buổi học. Cell này ghi code vào `app.py` (bằng heredoc, kết thúc bằng `PY` và `echo "app.py written"`). Phần đầu file gồm import, `st.set_page_config` và `st.title("Customer Support Chatbot")` không hiện đầy đủ trên màn hình.

![Hàm init_chain trong app.py](tai-lieu/02-2-project-chatbot-rag/slides/22-75m04s.jpg)

```python
@st.cache_resource
def init_chain():
    vectordb = FAISS.load_local(
        "faiss_index",
        HuggingFaceEmbeddings(model_name="thenlper/gte-small"),
        allow_dangerous_deserialization=True,
    )
    retriever = vectordb.as_retriever(search_kwargs={"k": 8})
    llm = Ollama(model="gemma3:1b", temperature=0.1)

    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True,
    )

    return ConversationalRetrievalChain.from_llm(
        llm,
        retriever,
        memory=memory,
        # ... phần còn lại bị khuất trên màn hình
    )
```

`ConversationBufferMemory` là một cách đưa memory vào hệ thống. Có thể tìm đọc thêm nếu quan tâm.

![Vòng hội thoại Streamlit](tai-lieu/02-2-project-chatbot-rag/slides/23-75m36s.jpg)

```python
chain = init_chain()

if "history" not in st.session_state:
    st.session_state.history = []

question = st.chat_input("What is in your mind?")
if question:
    with st.spinner("Thinking..."):
        response = chain(
            {
                "question": question,
                "chat_history": st.session_state.history,   # <- supply it
            }
        )
    st.session_state.history.append((question, response["answer"]))

for user, bot in reversed(st.session_state.history):
    st.markdown(f"**You:** {user}")
    st.markdown(bot)
```

Chạy bằng một terminal mới (giữ terminal `ollama serve` mở):

```bash
conda activate rag-chatbot
streamlit run app.py      # mở http://localhost:8501
```

### Lỗi khi chạy và cách sửa

![Lỗi: không mở được faiss_index/index.faiss](tai-lieu/02-2-project-chatbot-rag/slides/24-77m12s.jpg)

Lần chạy đầu báo `RuntimeError: … could not open faiss_index/index.faiss for reading: No such file or directory`. Nguyên nhân: app gọi `FAISS.load_local("faiss_index", …)`, nhưng notebook chưa bao giờ lưu index. Trong notebook không gặp lỗi vì `vectordb` vẫn nằm trong bộ nhớ.

![Thêm vectordb.save_local("faiss_index")](tai-lieu/02-2-project-chatbot-rag/slides/25-79m04s.jpg)

```python
vectordb = FAISS.from_documents(chunks, embeddings)
retriever = vectordb.as_retriever(search_kwargs={"k": 8})
vectordb.save_local("faiss_index")
print("✅ Vector store with", vectordb.index.ntotal, "embeddings")
```

Thư mục `faiss_index/` xuất hiện với hai file `index.faiss` và `index.pkl`. Với 4 PDF thì index lại rất nhanh, nhưng thực tế có hàng triệu tài liệu và bước này rất lâu, nên luôn lưu lại sau khi chạy để lần sau chỉ cần load file.

### Demo

- Hỏi "What is your name?": model **không trả lời**, đúng như system prompt yêu cầu chỉ trả lời dựa trên tài liệu của cửa hàng. Giảng viên khá bất ngờ vì Gemma 1B làm được điều này.
- Hỏi "What is your refund policy?": chain truy hồi chunk, đưa vào LLM và sinh câu trả lời.

![Câu trả lời về chính sách hoàn tiền trên giao diện Streamlit](tai-lieu/02-2-project-chatbot-rag/slides/26-80m40s.jpg)

Câu trả lời liệt kê nhiều mục (Same-Day Scan, Banking Days 5–7 ngày, PayPal, Klarna 2–5 ngày, Shop-Pay tới 10 ngày, ngoại lệ mùa lễ…). Theo giảng viên, nhiều chỗ có lẽ là hallucination. Ông đã thử với Llama 8B và kết quả tốt hơn hẳn.

![Tổng kết của notebook](tai-lieu/02-2-project-chatbot-rag/slides/27-82m00s.jpg)

Kết thúc notebook: đã chuẩn bị tài liệu chính sách (load và chunk), dựng vector store FAISS, cắm Gemma 3 qua LangChain thành một chain RAG có prompt, và kiểm thử đầu-cuối với câu hỏi về hoàn tiền, giao hàng, liên hệ. **Project 3 đã được phát hành.** Tuần tới học agents, workflows và function calling, tuần mà giảng viên thích nhất vì rất sát với các hệ thống startup đang xây.

---

## 11. Hỏi đáp

### Dữ liệu trong SQL hoặc NoSQL database thì làm sao?

![Tìm "embedding model for sql"](tai-lieu/02-2-project-chatbot-rag/slides/28-83m04s.jpg)

Công thức không đổi: load dữ liệu, chuyển thành embedding bằng một model phù hợp với loại dữ liệu đó (có cả embedding model cho SQL, cho ảnh…), rồi chunk, embed, và lúc truy vấn retriever sẽ lấy phần liên quan. Ví dụ hỏi "5 giao dịch gần nhất của tôi", nếu các model đủ mạnh thì retrieval sẽ lấy đúng phần đó từ bảng. NoSQL cũng vậy, và có cả các công trình embed bảng.

Cách khác là cho model **sinh truy vấn**: cấp cho model quyền truy cập database (qua MCP hoặc giao thức khác), model tự quyết định lệnh nào cần chạy để lấy thông tin. Phần này học ở tuần tới.

### Từ "Hello world" ra vector 384 chiều như thế nào?

![Hai câu "Hello world!" và "Hi world." được embed](tai-lieu/02-2-project-chatbot-rag/slides/29-90m32s.jpg)

Ta mã hoá vì không thể tìm kiếm hiệu quả bằng so khớp chuỗi. Embedding model là model chuyên biệt, thường dựa trên Transformer: chuỗi token đi qua các layer, ở cuối model chỉ lấy **một** vector output làm embedding. Khi huấn luyện, loss được thiết kế để các câu giống nghĩa có vector cuối gần nhau. Vì thế dù câu ngắn ("Hello world") hay dài, cả câu đều được ánh xạ thành một vector 384 chiều. "Hello world!" và "Hi world." sẽ cho hai vector rất gần nhau.

Trong RAG: mỗi chunk của PDF (ví dụ đoạn "Who we ship" trong chính sách giao hàng) thành một vector. Câu hỏi "Where are you shipping from?" cũng được embed và sẽ nằm gần chunk đó chứ không gần chunk "Processing time". Retriever trả về chunk gần nhất, và LLM có đủ thông tin trong context window. Một số embedding model không nén mọi thứ vào một vector mà giữ cả một chuỗi vector, nhưng để đơn giản có thể hiểu là một vector.

### Generator là gì?

Generator chính là **LLM**. Khi đã có các chunk liên quan và câu hỏi, LLM sinh ra câu trả lời.

### RAFT có cần thiết không?

RAFT là phương pháp huấn luyện: fine-tune tiếp LLM để nó phân biệt tài liệu nào trong context là liên quan hay không. **Quy tắc chung** cho công ty nhỏ hoặc startup làm prototype: dùng những gì có sẵn (model open-weight, thư viện mã nguồn mở), ghép lại, xem có đạt yêu cầu không. Nếu hỏng thì tìm xem hỏng ở đâu, vì sao, cách sửa dễ nhất là gì. RAFT thường không cần, trừ khi muốn đạt state-of-the-art hoặc dữ liệu, use case rất đặc thù.

### Chatbot khác agent thế nào?

Đúng như học viên hiểu: agent có thêm khả năng **hành động**. Phần này học ở tuần tới.

### Embed cả một chunk nhiều từ thì vẫn dùng attention?

Đúng. Embedding model là một mạng neural đã huấn luyện sẵn (rất có thể là Transformer) với đầy đủ trọng số. Văn bản được tokenize thành chuỗi vector, đi qua từng layer, và vector cuối ở layer cuối là output.

### FAISS dùng độ đo nào? Có nên chọn cosine hay dot product?

![Bảng độ đo khoảng cách vector trong tài liệu Google Cloud Spanner](tai-lieu/02-2-project-chatbot-rag/slides/30-96m48s.jpg)

Giảng viên chia sẻ trang tài liệu Google Cloud so sánh ba hàm: **dot product** (càng lớn càng giống), **cosine distance** = 1 − cosine similarity (càng nhỏ càng giống), **Euclidean distance** (càng nhỏ càng giống). Trang này cũng ghi: nếu các embedding đã chuẩn hoá (độ dài 1), cả ba cho cùng thứ tự kết quả và dot product rẻ nhất. Nếu biết model được huấn luyện với hàm khoảng cách nào thì nên dùng hàm đó.

Giảng viên trả lời là ông "chắc 90%": nên dùng đúng độ đo mà embedding model được huấn luyện. Nếu model học bằng cosine distance thì cũng nên dùng cosine để khoảng cách có ý nghĩa nhất.

### Trích dẫn nguồn và metadata được lưu ở đâu?

Setup trong project chỉ là đồ chơi, trích dẫn sẽ không hoạt động tử tế vì model không biết gì ngoài vài dòng format trong system prompt. Lần chạy trước buổi học, model có đưa nguồn nhưng "rất xấu". Cách làm đúng là xây context cẩn thận hơn: gán số cho từng mảnh, giữ một dictionary riêng để tra ngược, và trong system prompt ghi rõ cách trích dẫn. Anthropic có bài viết về cách làm citation, nên tìm đọc.

Có nên đưa metadata (trang, chương, tác giả, ISBN) vào index riêng ngoài embedding? Theo giảng viên thì có lẽ không cần, tuỳ mức chi tiết muốn trích dẫn. Những gì ông thấy trong thực tế là hướng dẫn thật rõ trong system prompt. Ông chưa thấy cơ chế đánh giá chuẩn cho citation.

### Debug khi kết quả sai thế nào?

![Tìm "retrieval metrics"](tai-lieu/02-2-project-chatbot-rag/slides/31-102m00s.jpg)

**Đánh giá từng phần riêng biệt.** Với retrieval, kiểm tra xem nó có trả về item liên quan không *trước khi* nối với LLM, dùng các độ đo information retrieval quen thuộc (precision, recall, MRR…). Khi đã ghép thành chain thì khó biết lỗi do retrieval hay do LLM yếu, phải kiểm tra thủ công từng trường hợp hỏng. Về logging trong LangChain, giảng viên chưa có nhu cầu đó nên chưa thử, nhưng tin là có, vì LangChain được dùng cả trong production.

### `{context}` có phải là k chunk truy hồi được không?

Đúng. Với `k=8`, retriever trả về 8 chunk giống câu hỏi nhất và chúng được thay vào `{context}`. Thực tế có thể cần **hậu xử lý** trước khi thay, ví dụ bỏ các chunk ít liên quan để khỏi làm LLM rối.

### Prompt engineering nằm ở đâu?

Thuật ngữ này hơi mơ hồ. Cuối cùng nó chỉ là một **system prompt** do ai đó thiết kế. Không cần dùng mọi kỹ thuật: bài toán không có toán học nên thêm chain-of-thought ("think step by step") chỉ thêm phức tạp. Prompt ở đây dùng **role-specific** ("You are a Customer Support Chatbot"), ngắn gọn, có quy tắc. Không dùng few-shot, nhưng có thể thêm ví dụ trích dẫn (như "Returns can be made within 30 days… [nguồn]") nếu muốn citation theo một định dạng cụ thể.

### `chat_history` gửi lại những gì?

Mỗi lượt, cả câu hỏi và câu trả lời được thêm vào lịch sử, để câu hỏi tiếp theo có thể nhắc lại các lượt trước. Ví dụ hỏi chính sách hoàn tiền xong rồi hỏi "nếu quá 7 ngày thì sao?", không có lịch sử thì model không trả lời được.

### Ở công ty có được dùng thoải mái các thư viện, model mã nguồn mở?

![LMArena: cột license của từng model](tai-lieu/02-2-project-chatbot-rag/slides/32-111m12s.jpg)

Tuỳ license. Có model open-weight không cho phép dùng thương mại, khi đó không được dùng để làm sản phẩm có doanh thu. Ở công ty, bộ phận pháp lý quyết định model nào được dùng. Bảng xếp hạng LMArena có cột license (Proprietary, Apache 2.0, MIT…).

### Hallucination quá nhiều với model 1B, phải làm sao?

Hallucination chưa phải bài toán đã giải. Có thể giảm bằng fine-tuning, đổi model lớn hơn, hoặc tăng ngân sách tính toán lúc inference để tự kiểm chứng, nhưng không loại bỏ hoàn toàn. Nhiều thứ trong project chỉ là điểm khởi đầu: `chunk_size=300` là số chọn ngẫu nhiên, chunking đang ở dạng đơn giản nhất. Trang text splitter của LangChain có các cách chia thông minh hơn (theo ý nghĩa logic). Với bài này, giảng viên đã thử Llama 8B và nó không hallucinate email hay số điện thoại với các câu hỏi đơn giản. Từ 4B, 8B đến 30B thì rất khó gặp những lỗi hiển nhiên như vậy.

Còn việc không tuân thủ "I'm not sure from the docs" cũng là do model yếu. Có thể thêm chỉ dẫn ở cuối prompt, ví dụ "nếu không chắc, đừng nói gì khác ngoài *I'm not sure from the docs*". Giảng viên kể có kỹ sư dành 30–40% thời gian gần ngày bàn giao chỉ để chỉnh system prompt.

### FAISS có dùng với vector store trên AWS hoặc Azure?

Có. Embedding thường không tốn nhiều dung lượng. FAISS cho ra hai file (`index.faiss`, `index.pkl`), muốn lưu ở đâu cũng được.

### Gợi ý sản phẩm thì embed thế nào khi mô tả text không phản ánh liên quan?

Đúng là chỉ dùng text có thể không đủ. Mỗi công ty làm khác nhau: Pinterest dựa nhiều vào **cấu trúc đồ thị**, có model riêng xử lý cả đồ thị pin, item, ảnh để sinh embedding. Meta từng embed cả tài khoản. Với một bài đăng mạng xã hội, cách thường dùng là embed media bằng image hoặc video embedding model, embed tiêu đề và mô tả bằng text embedding model, rồi gộp lại hoặc giữ riêng để tìm bài có ảnh giống hoặc tiêu đề giống.

### Lỗi với `langchain.embeddings` dù dùng đúng file YAML?

Nhiều khả năng là vấn đề phiên bản. Giảng viên đề nghị đăng lên kênh chung để người khác cùng hỗ trợ và ông sẽ thử tái hiện.

### Chat history có giới hạn không? Kiểm soát giới hạn token thế nào?

![OpenAI Cookbook: Context Engineering, Short-Term Memory Management with Sessions](tai-lieu/02-2-project-chatbot-rag/slides/33-121m52s.jpg)

Có. Cứ thêm mãi thì sẽ vượt context window của Gemma 3 1B và model hỏng. Phải quản lý: nén lại, hoặc định kỳ cắt bớt (chỉ giữ 100 lượt gần nhất chẳng hạn). Giảng viên gợi ý đọc bài **Context Engineering** trong OpenAI Cookbook (Short-Term Memory Management with Sessions from OpenAI Agents SDK), nói về hai kỹ thuật **trimming** và **compression**.

### LangChain có dùng được cho production?

Giảng viên chưa chắc, cần tìm hiểu thêm và sẽ chia sẻ nếu tìm được framework đáng tin cậy cho production. Học viên khác cũng hỏi về việc lọc embedding theo từng khách hàng hoặc nhân viên (multi-tenant). Câu này cần thảo luận và không có lời giải duy nhất, nên giảng viên đề nghị đăng lên kênh chung.

### Dữ liệu tài chính (Excel, CSV): LLM hiểu sai ngữ cảnh và bịa số liệu?

Lại là best practice: **tìm thành phần có vấn đề trước**. Retrieval có tốt không? Chunk có đủ mịn không? Overlap có hợp lý không? Dữ liệu có thể chunk theo số ký tự hay cần thuật toán chunking thông minh hơn? ANN có đủ tốt không? Embedding model có hợp với loại dữ liệu này không? Và LLM có đủ mạnh không?

Học viên hỏi thêm có nên dùng hàm Python cố định để phân tích (trend, correlation) rồi để LLM tóm tắt, thay vì làm hoàn toàn bằng agent. Giảng viên nói cần thử nghiệm, nhưng nguyên tắc là **giữ hệ thống đơn giản nhất có thể và chỉ tăng độ phức tạp khi cần**. Thêm agent, tool, quyền truy cập dữ liệu thì càng khó đánh giá, vì còn phải đánh giá cả khả năng tool calling của LLM.

### Nên nâng LLM hay nâng embedding model trước?

Học viên nêu: hệ thống ghép embedding model gte-small với LLM 1 tỷ tham số (học viên nói gte-small có 77 triệu tham số, thực tế model này nhỏ hơn nhiều, chỉ khoảng 30 triệu). Giảng viên không biết quy tắc tỷ lệ nào giữa hai thứ. Cách làm là đánh giá từng phần. Ví dụ số điện thoại bị sai: kiểm tra xem chunk chứa số đó có được truy hồi không. Nếu có (và số gần đúng cho thấy là có) thì lỗi nằm ở LLM chứ không phải retriever. Trong môi trường hạn chế tài nguyên, bắt đầu nhỏ và tăng dần từng thành phần đến khi đạt yêu cầu. Embedding model thường nhỏ, không phải nút thắt, nên các công ty thường có thể chọn loại tốt nhất. Nút thắt là LLM.

### Làm sao LangChain biết `{context}` là chỗ để chèn tài liệu truy hồi?

Logic đó nằm bên trong class `ConversationalRetrievalChain`. Nó nhận LLM, retriever và prompt template, biết những biến nào cần thay. Giảng viên thừa nhận không biết chi tiết cách nó gán output của retriever vào `context` thay vì `question`, và hứa sẽ trả lời sau. Câu trả lời nằm trong tài liệu của thư viện.

### LLM có tự kích hoạt retrieval lúc runtime được không? Sao không giữ lịch sử retrieval?

Bản thân LLM chỉ dự đoán token tiếp theo, không thể tự kích hoạt gì. Chính lớp bọc bên ngoài (chain) điều phối tương tác. Về lịch sử retrieval: có thể thử thêm vào, nhưng thường không làm. Luôn cần cân bằng, vì cứ thêm mọi thứ vào context window thì sẽ hết chỗ.

---

## 12. Tóm tắt nhanh

- **Project 2** xây chatbot chăm sóc khách hàng cho cửa hàng giả tưởng Everstorm Outfitters từ 4 file PDF chính sách, chạy hoàn toàn trên máy cá nhân với môi trường conda `rag-chatbot` (phiên bản thư viện cố định để tránh xung đột).
- **Load:** `glob` lấy đường dẫn → `PyPDFLoader(path).load()` → 8 trang từ 4 file. URL thì dùng `WebBaseLoader` với cùng mẫu "tạo loader rồi `load()`".
- **Chunk:** `RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=30)` → 42 chunk.
- **Embed:** `SentenceTransformerEmbeddings("thenlper/gte-small")`, context 512 token, vector 384 chiều. Tham khảo bảng MTEB để chọn model.
- **Index và retriever:** `FAISS.from_documents(chunks, embeddings)` → `as_retriever(search_kwargs={"k": 8})` (mặc định k=4) → nhớ `save_local("faiss_index")`. ScaNN là lựa chọn thay thế.
- **LLM:** `ollama serve` (localhost:11434), `ollama pull gemma3:1b`, `Ollama(model="gemma3:1b", temperature=0.1)`. vLLM hợp với production hơn.
- **Prompt:** system template với vai trò, quy tắc "chỉ dùng context", câu trả lời khi không biết, và chỗ `{context}`, `{question}`. Cẩn thận: mọi `{...}` trong template đều thành biến.
- **Chain:** `ConversationalRetrievalChain.from_llm(llm, retriever, combine_docs_chain_kwargs={"prompt": prompt}, return_source_documents=True)`, gọi với `question` và `chat_history`. RAG thực chất chỉ là object chain giữ LLM, retriever và prompt template.
- **UI:** Streamlit `app.py` với `@st.cache_resource`, `FAISS.load_local`, `ConversationBufferMemory`, `st.chat_input`, chạy bằng `streamlit run app.py`.
- **Bài học:** model 1B hallucinate (sai số ngày, số điện thoại). Đánh giá từng thành phần riêng để biết lỗi ở retrieval hay LLM, giữ hệ thống đơn giản và chỉ tăng độ phức tạp khi cần. Chat history cần cắt hoặc nén để không vượt context window.

---

[← Bài trước](02-1-ly-thuyet-finetune-prompt-rag.md) · [Mục lục](README.md) · [Bài tiếp →](03-1-ly-thuyet-agent.md)
