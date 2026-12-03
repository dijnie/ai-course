# Bài 5: Tự xây chatbot chăm sóc khách hàng bằng RAG

[← Bài trước](04-fine-tuning-prompt-engineering-va-rag.md) · [Mục lục](README.md) · [Bài tiếp →](06-ai-agent-workflow-tool-calling-va-mcp.md)

Ở bài lý thuyết tuần 2, các bạn đã biết có ba cách để "adapt" một LLM cho bài toán riêng: fine-tuning, prompt engineering và RAG. Với công ty nhỏ và startup, những nơi không muốn tự huấn luyện foundation model, RAG gần như luôn là điểm khởi đầu; chỉ khi RAG chưa đủ thì mới cân nhắc parameter-efficient fine-tuning. Trong bài này, các bạn sẽ tự tay xây một chatbot chăm sóc khách hàng trả lời dựa trên tài liệu chính sách của một cửa hàng, chạy hoàn toàn trên máy cá nhân, và sẽ thấy việc này đơn giản thế nào khi dựa vào các thư viện có sẵn.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Kiến trúc tổng quan](#kiến-trúc-tổng-quan)
- [Bước 1: Thiết lập môi trường](#bước-1-thiết-lập-môi-trường)
- [Bước 2: Import thư viện](#bước-2-import-thư-viện)
- [Bước 3: Load tài liệu](#bước-3-load-tài-liệu)
- [Bước 4: Chia văn bản thành chunk](#bước-4-chia-văn-bản-thành-chunk)
- [Bước 5: Sinh embedding](#bước-5-sinh-embedding)
- [Bước 6: Dựng FAISS index và retriever](#bước-6-dựng-faiss-index-và-retriever)
- [Bước 7: Chạy LLM cục bộ bằng Ollama](#bước-7-chạy-llm-cục-bộ-bằng-ollama)
- [Bước 8: Viết system prompt và PromptTemplate](#bước-8-viết-system-prompt-và-prompttemplate)
- [Bước 9: Ghép chain RAG và kiểm thử](#bước-9-ghép-chain-rag-và-kiểm-thử)
- [Bước 10: Đóng gói giao diện bằng Streamlit](#bước-10-đóng-gói-giao-diện-bằng-streamlit)
- [Đánh giá và debug hệ thống RAG](#đánh-giá-và-debug-hệ-thống-rag)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ biết cách:

- **Ingest và chunk** tài liệu phi cấu trúc (PDF, trang web).
- **Embed** các chunk và **index** chúng bằng FAISS.
- **Retrieve** context liên quan và **viết prompt** cho chatbot.
- **Chạy** một LLM open-weight cục bộ bằng Ollama.
- **Ghép** retriever, prompt và LLM thành một chain RAG (Retrieval-Augmented Generation).
- **Đóng gói** vòng hội thoại trong một web UI Streamlit tối giản.

## Chuẩn bị

- Máy cá nhân có cài **conda** (Miniconda hoặc Anaconda) và Jupyter (ví dụ trong VS Code). Project này chạy cục bộ, không dùng Colab.
- **Ollama** để chạy LLM cục bộ (hướng dẫn cài ở Bước 7).
- Repo khoá học, trong đó có notebook `rag_chatbot.ipynb`, file `environment.yml` và thư mục `project_2/data` chứa dữ liệu.
- Kiến thức nền về RAG, embedding và chunking từ bài lý thuyết tuần 2.

## Kiến trúc tổng quan

Notebook đi theo lộ trình 6 phần:

1. **Environment setup.**
2. **Data preparation:** (a) load tài liệu nguồn, (b) chunk văn bản.
3. **Build a retriever:** (a) sinh embedding, (b) dựng FAISS vector index.
4. **Build a generation engine:** load model Gemma 3 1B qua Ollama và chạy sanity check.
5. **Build a RAG:** nối system prompt, retriever và LLM.
6. **(Tuỳ chọn) Streamlit UI:** bọc mọi thứ vào một web app đơn giản.

```mermaid
---
title: Retrieval-Augmented Generation (RAG)
---
flowchart TB
    DB[("Document database<br/>(PDFs, Images, HTMLs, etc.)")]
    Q["What is the<br/>refund policy?"]
    subgraph CH["chain"]
        R["Retrieval"]
        G["Generation"]
    end
    A["You can return items for<br/>any reason within 30 days<br/>of your purchase"]
    DB <--> R
    Q --> R
    Q --> G
    R -- "[retrieved 1]<br/>[retrieved 2]<br/>...<br/>[retrieved k]" --> G
    G --> A
```

*Retriever tìm các chunk liên quan đến câu hỏi, LLM (generator) dùng chúng làm context để sinh câu trả lời. Cả hai được bọc trong một chain.*

### Dữ liệu: bộ tài liệu của Everstorm Outfitters

Dữ liệu là 4 file PDF của cửa hàng thương mại điện tử giả tưởng **Everstorm Outfitters**, nằm trong `project_2/data`:

- `Everstorm_Payment_refund_and_security.pdf`: câu hỏi thường gặp về thanh toán, hoàn tiền.
- `Everstorm_Product_sizing_and_care_guide.pdf`: bảng size và hướng dẫn bảo quản.
- `Everstorm_Return_and_exchange_policy.pdf`: chính sách đổi trả.
- `Everstorm_Shipping_and_Delivery_Policy.pdf`: nơi giao hàng, thời gian xử lý, phí ship, đổi địa chỉ, mất hàng, liên hệ.

![Một trang trong chính sách giao hàng của Everstorm](tai-lieu/05-xay-dung-chatbot-cham-soc-khach-hang-rag/slides/02-03m52s.jpg)

Các file có bảng biểu và định dạng không hoàn toàn sạch. Điều này là cố ý, để các bạn thấy việc load PDF hoạt động thế nào và có những hạn chế gì. Ngoài thực tế, công ty có hàng trăm file, không chỉ PDF mà còn ảnh, URL trỏ đến các trang nội dung… Đó chính là knowledge base nội bộ mà họ muốn "bơm" vào LLM.

## Bước 1: Thiết lập môi trường

Tạo môi trường conda từ file `environment.yml` với các phiên bản thư viện cố định:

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

Các bạn nên bổ sung thêm `ipykernel` để Jupyter nhận được môi trường này làm kernel.

**Vì sao phải cố định phiên bản?** Các thư viện như LangChain thay đổi liên tục. `pip install langchain` bản mới nhất rất dễ làm hỏng code viết cho bản cũ, và phần lớn lỗi người học gặp ở project này là xung đột phiên bản. Ở công ty cũng vậy: tìm ra nguyên nhân khi một phiên bản mới làm vỡ hệ thống thường tốn rất nhiều thời gian.

Kích hoạt môi trường và kiểm tra nhanh:

```bash
conda env list                 # xem các môi trường đã có
conda activate rag-chatbot
pip show streamlit             # kiểm tra nhanh phiên bản (1.45.1)
```

Sau đó chọn kernel `rag-chatbot` trong Jupyter.

## Bước 2: Import thư viện

```python
# Thư viện chuẩn để xử lý file và văn bản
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

- **LangChain** là framework mã nguồn mở để xây ứng dụng dựa trên LLM: load model, document loader, retrieval (bọc FAISS), tạo chain… Rất tiện cho prototype và ứng dụng nhỏ. Trang *Document loaders* trong tài liệu LangChain liệt kê rất nhiều loại nguồn (CSV, web, PDF…).
- **FAISS** ở đây được import qua LangChain, nhưng nó cũng là một thư viện độc lập của Meta với tài liệu riêng; các bạn có thể cài FAISS gốc và dùng trực tiếp.
- Notebook thực ra chỉ dùng `SentenceTransformerEmbeddings`; `OpenAIEmbeddings` và `HuggingFaceEmbeddings` không bắt buộc ở bước này.

> **Mẹo:** không ai cần thuộc lòng cách dùng các class và method này. Chúng thay đổi liên tục và thư viện mới xuất hiện suốt. Cách làm thực tế hằng ngày là tìm kiếm (ví dụ "pdf loader", "langchain faiss retriever"), mở trang tài liệu, đọc ví dụ để biết input và output. Nếu kết quả đầu tiên là trang của LangChain, đó cũng là dấu hiệu các bạn đang dùng một thư viện phổ biến.

## Bước 3: Load tài liệu

Chuẩn bị dữ liệu nghĩa là đưa dữ liệu từ nơi lưu trữ vào bộ nhớ ở dạng văn bản (với ảnh thì là dạng pixel), rồi chunk nó. Project này chỉ làm với PDF và text, và hầu hết đều dùng thư viện có sẵn.

### Lấy danh sách file

```python
pdf_paths = glob.glob("data/Everstorm_*.pdf")
raw_docs = []
print(pdf_paths)   # 4 đường dẫn
```

Kết quả là list 4 đường dẫn (một đoạn của dòng in ra; thứ tự do `glob` trả về nên có thể khác trên máy các bạn):

```text
... 'data/Everstorm_Product_sizing_and_care_guide.pdf', 'data/Everstorm_Shipping_and_Delivery_Policy.pdf' ...
```

Khi có thêm tài liệu, các bạn chỉ cần bỏ vào thư mục `data/`, dòng `glob` sẽ tự lấy hết.

### Load PDF bằng `PyPDFLoader`

Các bạn nên thử với một file trước để hiểu cấu trúc dữ liệu trả về:

```python
tmp = PyPDFLoader(pdf_paths[0])   # mới chỉ là object loader
tmp = PyPDFLoader(pdf_paths[0]).load()
print(tmp[0].page_content)
```

Tạo `PyPDFLoader(...)` mới chỉ có object loader; phải gọi `load()` mới đọc file. Kết quả là một list các `Document`. Mỗi `Document` có:

- `metadata`: producer, creator, title, `source`, `total_pages`… lấy từ chính file.
- `page_content`: văn bản thật của trang.

Mỗi trang PDF là một `Document`, vì thế khi gộp nhiều file các bạn dùng `extend` thay vì `append`:

```python
for path in pdf_paths:
    tmp = PyPDFLoader(path).load()
    raw_docs.extend(tmp)

print(f"Loaded {len(raw_docs)} PDF pages from {len(pdf_paths)} files.")
```

Kết quả:

```text
Ignoring wrong pointing object 81 0 (offset 0)
Ignoring wrong pointing object 76 0 (offset 0)
Ignoring wrong pointing object 80 0 (offset 0)
Loaded 8 PDF pages from 4 files.
```

Kết quả mong đợi: 8 trang từ 4 file. Các dòng cảnh báo `Ignoring wrong pointing object …` đến từ thư viện đọc PDF, có thể bỏ qua.

### (Tuỳ chọn) Load trang web

Với URL, mẫu làm giống hệt PDF: tạo object loader rồi gọi `load()`. Ví dụ dưới đây lấy vài trang tài liệu về shipping và refund của BigCommerce; các bạn có thể thay bằng URL của cửa hàng mình.

```python
URLS = [
    # --- BigCommerce - shipping & refunds ---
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

Trong code thật, các bạn nên có cơ chế fallback: bắt exception khi tải web lỗi và dùng một bản offline thay thế.

> **Lưu ý:** cell này gán đè `raw_docs`. Phần còn lại của project dựa trên 8 trang PDF, nên sau khi thử xong, hãy chạy lại cell load PDF để `raw_docs` quay về dữ liệu PDF.

## Bước 4: Chia văn bản thành chunk

```python
chunks = []
text_splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=30)
chunks = text_splitter.split_documents(raw_docs)

print(f"✅ {len(chunks)} chunks ready for embedding")
print(chunks[0])
```

Kết quả (cắt bớt):

```text
✅ 42 chunks ready for embedding
page_content='Everstorm  Outfitters    RETURN  &  EXCHANGE  POLICY    Document  ROX-2025-05   Easy-Fit  Promise    If ...
```

- `chunk_size` và `chunk_overlap` là hyperparameter. Ở đây bắt đầu với 300 ký tự và overlap 30 ký tự. Con số 300 chỉ là điểm khởi đầu, các bạn nên thử nghiệm thêm.
- `split_documents` nhận list `Document` và trả về list `Document` nhỏ hơn. Mỗi chunk vẫn chỉ là một đoạn văn bản (`page_content`) kèm metadata.
- **Overlap** là phần văn bản lặp lại giữa hai chunk liền kề. Ví dụ một đoạn văn bị cắt thành 4 mảnh: mảnh trước kết thúc bằng "form of" và mảnh sau cũng bắt đầu bằng "form of". Nhờ vậy, ý nằm ở ranh giới không bị cắt mất ngữ cảnh.

Kết quả mong đợi: 42 chunk.

`RecursiveCharacterTextSplitter` là một cách chia đơn giản: nó thử tách lần lượt theo đoạn (`\n\n`), dòng (`\n`), dấu cách rồi mới đến từng ký tự, sao cho mỗi chunk không vượt quá `chunk_size` ký tự. Trang *Text splitters* của LangChain có các cách chia thông minh hơn, theo cấu trúc hoặc ý nghĩa logic của văn bản.

## Bước 5: Sinh embedding

Retriever giúp pipeline RAG tra cứu nhanh những đoạn context nhỏ, liên quan, lúc truy vấn. Nó gồm hai phần: (1) một model sinh embedding, biến mỗi chunk thành một vector độ dài cố định mang ngữ nghĩa, và (2) một vector database lưu các embedding đó. Bước này làm phần (1).

### Embedding model là gì

Embedding model biến dữ liệu phi cấu trúc (text, ảnh) thành vector trong một không gian có ý nghĩa: hai đoạn văn hoặc hai ảnh giống nhau sẽ có vector nằm gần nhau. Vì thế embedding dùng được cho tìm kiếm, clustering và gợi ý (tìm những item ở gần một item cho trước). Vector chỉ là một dãy số, con người không đọc hiểu được.

Ta cần mã hoá như vậy vì không thể tìm kiếm theo nghĩa bằng cách so khớp chuỗi. Embedding model thường dựa trên Transformer: văn bản được tokenize thành chuỗi vector, đi qua các layer (có attention), và ở cuối model chỉ lấy **một** vector output làm embedding. Khi huấn luyện, loss được thiết kế để các câu giống nghĩa có vector cuối nằm gần nhau. Vì vậy dù câu ngắn ("Hello world") hay một chunk dài nhiều từ, cả đoạn đều được ánh xạ thành một vector có cùng số chiều. Một số embedding model giữ cả một chuỗi vector thay vì một vector duy nhất, nhưng để đơn giản các bạn có thể hình dung là một vector.

### Chọn model trên bảng MTEB

OpenAI có các embedding model như `text-embedding-3-small`. Để so sánh các model, các bạn dùng bảng xếp hạng **MTEB** trên Hugging Face.

![MTEB leaderboard (Multilingual, v2)](tai-lieu/05-xay-dung-chatbot-cham-soc-khach-hang-rag/slides/09-29m52s.jpg)

*Đầu bảng là `gemini-embedding-001`, tiếp theo là `Qwen3-Embedding-8B`, `Qwen3-Embedding-4B`, `Qwen3-Embedding-0.6B`.*

Embedding model nhỏ hơn LLM rất nhiều vì nhiệm vụ đơn giản hơn: chỉ cần học cách ánh xạ input vào không gian embedding. Model đứng thứ hai chỉ khoảng 8 tỷ tham số (số tham số của Gemini không được công bố). Càng xuống dưới bảng, model càng nhỏ, kém hơn nhưng hiệu quả hơn, như `gte-base`, `gte-small` (khoảng 30 triệu tham số).

### Load `gte-small` và thử

```python
embedding_vector = []
embeddings = SentenceTransformerEmbeddings(model_name="thenlper/gte-small")   # mất ~7 giây
print(embeddings)   # có max_seq_length = 512
```

- `max_seq_length = 512` chính là context window của embedding model. Input dài hơn 512 token sẽ bị cắt bớt (truncate): phần vượt quá không được đưa vào embedding. Các chunk 300 ký tự của ta đủ ngắn.
- Nên để việc load model ở một cell riêng, để không phải load lại mỗi lần chạy các cell phía sau.
- Khi load, notebook in ra vài cảnh báo như `LangChainDeprecationWarning` (class này đã bị deprecate trong LangChain) và `TqdmWarning`. Code vẫn chạy bình thường, các bạn có thể bỏ qua.

```python
text = "Hello world!"
embedding_vector = embeddings.embed_query(text)
print(embedding_vector)
print(len(embedding_vector))   # 384
```

Vậy `gte-small` nhận chuỗi tối đa 512 token và trả về vector **384 chiều**. Hãy dùng một tên biến thống nhất (`embeddings`) cho model trong toàn notebook để tránh nhầm.

Embed thêm một câu gần nghĩa để so sánh:

```python
# Embedding cho từng câu
embedding_vector = embeddings.embed_query("Hello world!")
embedding_vector2 = embeddings.embed_query("Hi world.")
print(len(embedding_vector))   # 384
```

Hai câu "Hello world!" và "Hi world." cho hai vector rất gần nhau trong không gian 384 chiều: đo khoảng cách giữa chúng sẽ ra một số rất nhỏ.

Trong RAG, mỗi chunk của PDF (ví dụ đoạn "Who we ship" trong chính sách giao hàng) thành một vector. Câu hỏi "Where are you shipping from?" cũng được embed và sẽ nằm gần chunk đó chứ không gần chunk "Processing time". Retriever trả về chunk gần nhất, và LLM có đủ thông tin trong context window để trả lời.

Về lý thuyết, các bạn có thể lặp qua từng chunk và gọi `embed_query`, nhưng như vậy không hiệu quả. Bước sau để FAISS làm việc này.

## Bước 6: Dựng FAISS index và retriever

### FAISS và các thư viện ANN

Theo tài liệu `langchain_community.vectorstores.faiss.FAISS`, `FAISS.from_documents(docs, embedding)` nhận list document và embedding model, rồi trả về một vector database. Thư viện FAISS có các cấu trúc dữ liệu chuyên dụng cho tìm kiếm láng giềng gần đúng (ANN) như IVF hay HNSW, nên kể cả khi có hàng triệu chunk và embedding model lớn hơn nhiều, việc tìm kiếm vẫn tương đối nhanh. Lưu ý: `FAISS.from_documents` của LangChain mặc định tạo index phẳng `IndexFlatL2`, tức so sánh chính xác với mọi vector theo khoảng cách Euclid; với 42 chunk thì như vậy là đủ, còn muốn dùng ANN thì phải tự tạo index tương ứng.

FAISS không phải lựa chọn duy nhất. Google có **ScaNN** (Scalable Nearest Neighbors) làm cùng việc.

![Benchmark ScaNN so với các thư viện ANN khác trên glove-100-angular](tai-lieu/05-xay-dung-chatbot-cham-soc-khach-hang-rag/slides/11-38m24s.jpg)

*Biểu đồ trong README của ScaNN so tốc độ (queries per second) theo độ chính xác (Recall@10). ScaNN đứng trên cùng, FAISS (`faiss-ivf`) cũng có mặt.*

Theo kinh nghiệm của mình, FAISS là thư viện được dùng nhiều nhất ở các công ty.

### Tạo index, lưu lại và tạo retriever

Mục đích của việc embed là để truy vấn: khi có query (ví dụ "red car"), hệ thống ánh xạ nó vào cùng không gian, tìm các điểm gần nhất và trả lại nội dung gốc của chúng.

```python
# Các bước cần làm:
#   1. Dựng FAISS index từ list chunk và embedding của chúng.
#   2. Tạo retriever với k phù hợp (ví dụ 8).
#   3. Lưu vector store xuống máy (ví dụ vào thư mục "faiss_index").
#   4. In một dòng xác nhận số embedding đã lưu.

vectordb = FAISS.from_documents(chunks, embeddings)
retriever = vectordb.as_retriever(search_kwargs={"k": 8})
vectordb.save_local("faiss_index")
print("✅ Vector store with", vectordb.index.ntotal, "embeddings")
# ✅ Vector store with 42 embeddings
```

- `from_documents` embed toàn bộ chunk và dựng index trong một dòng.
- `as_retriever(search_kwargs={"k": 8})`: `k` là số chunk trả về mỗi lần truy vấn. Mặc định là 4, ở đây đặt 8.
- `save_local("faiss_index")` ghi index ra thư mục `faiss_index/` (nằm cạnh notebook) gồm hai file `index.faiss` và `index.pkl`. Bước này bắt buộc nếu các bạn làm Streamlit app ở Bước 10, vì app sẽ load index từ file.
- Kết quả mong đợi: `✅ Vector store with 42 embeddings`, khớp với số chunk.

Với 4 PDF thì index lại rất nhanh, nhưng ngoài thực tế có hàng triệu tài liệu và bước này rất lâu. Vì vậy luôn lưu index sau khi dựng, để lần sau chỉ cần load file.

`vectordb` còn nhiều thứ để khám phá: `similarity_search`, `index` (có `ntotal`, `metric_type`…).

### Chọn độ đo khoảng cách

![Bảng độ đo khoảng cách vector trong tài liệu Google Cloud Spanner](tai-lieu/05-xay-dung-chatbot-cham-soc-khach-hang-rag/slides/30-96m48s.jpg)

Có ba hàm thường dùng để so vector:

| Độ đo | Ý nghĩa |
|-------|---------|
| Dot product | Càng lớn càng giống |
| Cosine distance = 1 − cosine similarity | Càng nhỏ càng giống |
| Euclidean distance | Càng nhỏ càng giống |

Nếu các embedding đã được chuẩn hoá (độ dài 1), cả ba cho cùng thứ tự kết quả và dot product là rẻ nhất. Nguyên tắc chung: **dùng đúng độ đo mà embedding model được huấn luyện**. Nếu model học bằng cosine distance thì nên dùng cosine để khoảng cách có ý nghĩa nhất.

## Bước 7: Chạy LLM cục bộ bằng Ollama

Lõi của mọi hệ RAG là một **LLM**, còn gọi là **generator**. Retriever tìm thông tin liên quan, LLM dùng thông tin đó cùng câu hỏi để sinh câu trả lời mạch lạc theo ngữ cảnh.

### Chọn model

Project dùng **Gemma 3 1B**, một model nhỏ, chạy được trên laptop. Đổi lại, nó dễ trả lời sai khi câu hỏi phức tạp hoặc khi các bạn thêm nhiều tài liệu. Nếu chatbot của các bạn cho kết quả kém, gần như chắc chắn nguyên nhân là model nhỏ.

> **Kinh nghiệm:** rất nhiều vấn đề được giải quyết chỉ bằng cách đổi sang model mạnh hơn. Cái giá là chi phí cao hơn và thời gian xử lý lâu hơn.

Thư viện model của Ollama ([ollama.com/library](https://ollama.com/library), có ghi kích thước từng model) có GPT-OSS (model open-weight của OpenAI), Qwen3, DeepSeek-R1, Gemma 3 (có bản 270M rất nhỏ, và các bản 4B, 12B nếu có GPU), Llama, Phi… Tất cả đều là model open-weight.

### Ollama và vLLM

**Ollama** là runtime gọn nhẹ để quản lý và phục vụ LLM open-weight trên máy cục bộ. Nó cung cấp:

- REST API đơn giản ở `localhost:11434`; code giao tiếp với model qua HTTP.
- Model registry và công cụ dòng lệnh để pull, chạy, quản lý model.
- Hỗ trợ nhiều model (Gemma, Llama, Mistral, Phi…), rất hợp để thử nghiệm.

Sau khi model đã tải về, các bạn không cần API key hay Internet. Tài liệu và mã nguồn của Ollama nằm ở [github.com/ollama/ollama](https://github.com/ollama/ollama). **vLLM** làm cùng việc nhưng mở rộng tốt hơn và sẵn sàng cho production hơn. Mình khuyên dùng Ollama cho thử nghiệm, prototype và phát triển cục bộ; khi lên production thì cân nhắc vLLM.

### Cài đặt và chạy server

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

Lệnh `ollama pull gemma3:1b` tải bản 1B của Gemma 3 về máy; sau đó Ollama tự lo việc load model vào bộ nhớ và cache. Khi chạy `ollama pull`, terminal của server hiện request `POST /api/pull` với mã 200. Các bạn chỉ dùng được model đã pull; gọi một model chưa pull sẽ báo lỗi.

### Sanity check

```python
llm = Ollama(model="gemma3:1b", temperature=0.1)

text = "Hi, what is your name?"
response = llm.invoke(text)
response
# 'Hello! I'm Gemma, a large language model created by the Gemma team at Google DeepMind.'
```

`temperature=0.1` bảo model đừng sáng tạo, hãy sinh output nhất quán, dễ đoán nhất. Đó là điều các bạn muốn ở một chatbot chăm sóc khách hàng. Với câu đơn giản như trên thì khó thấy khác biệt giữa model nhỏ và lớn, nhưng với prompt khó thì sẽ thấy rõ.

## Bước 8: Viết system prompt và PromptTemplate

Đã có embedding, retriever và LLM. Giờ cần một prompt để ghép chúng lại.

### System prompt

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

- **Vai trò** ("You are a Customer Support Chatbot") định hướng giọng điệu và phạm vi trả lời.
- **"Chỉ dùng thông tin trong CONTEXT"** buộc model bám vào dữ kiện trong knowledge base.
- **Câu trả lời khi không biết** ("I'm not sure from the docs") rất quan trọng. Bỏ nó đi thì model hallucinate nhiều hơn. Có nó, model vẫn có thể hallucinate, nhưng ít hơn.
- Đây là **template**, chưa phải system message. `{context}` và `{question}` được thay lúc runtime: retriever lấy các chunk liên quan để tạo context, câu hỏi thật của người dùng thay vào `{question}`.

> **Cẩn thận với dấu ngoặc nhọn:** mọi `{...}` trong template đều bị coi là biến cần điền. Nếu các bạn viết ví dụ trích dẫn là `[source: {source}]`, template sẽ đòi thêm biến `source` vốn không tồn tại và báo lỗi. Ở đây ta chỉ muốn cho LLM xem ví dụ định dạng trích dẫn, nên viết `[source: source]` không có ngoặc nhọn.

### Bàn thêm về prompt engineering

Prompt engineering cuối cùng chỉ là việc thiết kế một **system prompt** tốt cho bài toán. Không cần dùng mọi kỹ thuật: bài toán này không có suy luận toán học nên thêm chain-of-thought ("think step by step") chỉ làm phức tạp thêm. Prompt ở đây dùng kỹ thuật **role-specific**, ngắn gọn, có quy tắc rõ ràng. Không dùng few-shot, nhưng các bạn có thể thêm một ví dụ trích dẫn (như "Returns can be made within 30 days… [nguồn]") nếu muốn citation theo một định dạng cụ thể.

### PromptTemplate

`PromptTemplate` là object của LangChain biết cách format template. Ví dụ trong tài liệu: `PromptTemplate.from_template("Say {foo}")` rồi `prompt.format(foo="bar")`.

```python
prompt = PromptTemplate(input_variables=["context", "question"], template=SYSTEM_TEMPLATE)
formatted = prompt.format(context="no refund policy", question="what is the refund policy.")
print(formatted)
```

Kết quả là system prompt với `{context}` đã thành "no refund policy" và `{question}` đã thành câu hỏi. Tên trong `input_variables` phải khớp chính xác với tên trong template (`"question"`, không phải `"questions"`), nếu không sẽ bị lỗi thiếu biến. Các bạn tạo template một lần; lúc runtime chỉ cần thay bằng context truy hồi được và câu hỏi.

## Bước 9: Ghép chain RAG và kiểm thử

### Tạo chain

`ConversationalRetrievalChain.from_llm` nhận LLM, retriever và prompt template, rồi trả về một **chain**: một object chứa toàn bộ hệ thống trong sơ đồ kiến trúc. Khi có câu hỏi của người dùng, các bạn chỉ cần đưa vào chain, mọi việc còn lại nó lo.

```python
# Các bước cần làm:
#   1. Tạo PromptTemplate dùng SYSTEM_TEMPLATE đã định nghĩa, với input variables là "context" và "question".
#   2. Khởi tạo LLM qua Ollama với model gemma3:1b và temperature thấp (ví dụ 0.1) để câu trả lời ổn định, bám tài liệu.
#   3. Tạo ConversationalRetrievalChain từ LLM, retriever và prompt ở trên, đặt tên là "chain".

prompt = PromptTemplate(input_variables=["context", "question"], template=SYSTEM_TEMPLATE)

llm = Ollama(model="gemma3:1b", temperature=0.1)

chain = ConversationalRetrievalChain.from_llm(
    llm,
    retriever,
    combine_docs_chain_kwargs={"prompt": prompt},
    return_source_documents=True,
)
```

- `combine_docs_chain_kwargs={"prompt": prompt}` là cách truyền prompt template vào chain.
- `return_source_documents=True` yêu cầu chain trả về các tài liệu đã truy hồi, phục vụ việc trích dẫn và debug.
- Chain tự biết đưa các chunk truy hồi được vào `{context}` và câu hỏi vào `{question}`; logic này nằm trong class `ConversationalRetrievalChain` (chi tiết xem tài liệu của thư viện). Với `k=8`, `{context}` chính là 8 chunk giống câu hỏi nhất.

Các API này đã bị deprecate: từ LangChain 1.0 (tháng 10/2025), `ConversationalRetrievalChain` và các import kiểu `langchain.chains`, `langchain.llms` được chuyển sang gói `langchain-classic`, còn cách mới là LCEL/LangGraph, nhưng nếu các bạn giữ đúng môi trường conda với phiên bản đã cố định thì code vẫn chạy.

### Kiểm thử với 3 câu hỏi

```python
test_questions = [
    "If I'm not happy with my purchase, what is your refund policy and how do I start a return?",
    "How long will delivery take for a standard order, and where can I track my package once it ships?",
    "What's the quickest way to contact your support team, and what are your operating hours?",
]

# Các bước cần làm:
#   1. Khởi tạo list chat_history rỗng.
#   2. Lặp qua test_questions, đưa từng câu hỏi cùng chat history hiện tại vào chain, rồi append câu trả lời mới.
#   3. In từng câu hỏi và câu trả lời của LLM để kiểm tra chain chạy đúng.

chat_history = []
for q in test_questions:
    result = chain({"question": q, "chat_history": chat_history})
    chat_history.append((q, result["answer"]))
    print(f"\nQ: {q}\nA: {result['answer'][:350]}...")
```

- Chain bắt buộc có cả `question` và `chat_history` trong dict đầu vào; thiếu `chat_history` sẽ báo lỗi.
- Sau mỗi lượt, cặp (câu hỏi, câu trả lời) được thêm vào `chat_history`.
- Với Gemma 3 1B trên laptop, mỗi lần chạy cell mất khoảng 17–19 giây. Trên máy có GPU sẽ nhanh hơn nhiều.

### Đọc kết quả một cách phản biện

Kết quả của một lần chạy trong buổi học (mỗi câu trả lời bị cắt ở 350 ký tự và hiển thị không hết trên màn hình; model sinh câu trả lời khác nhau mỗi lần chạy):

```text
Q: If I'm not happy with my purchase, what is your refund policy and how do I start a return?
A: Okay, here's the refund policy and return process, based on the provided context:

**Refund Policy**

We offer refunds for defective or warranty-related items within 12 days of delivery.  If you're not satisfied, you can ...

Q: How long will delivery take for a standard order, and where can I track my package once it ships?
A: A standard order will take approximately 7.95 days to arrive, and you can track your package through the live chat ...

Q: What's the quickest way to contact your support team, and what are your operating hours?
A: You can contact our support team through chat at 08:00–18:00 MT. You can also email us at logistics@everstorm.examp...
```

Đừng chỉ nhìn xem chatbot "có trả lời"; hãy so với tài liệu gốc:

- **Refund:** model mở đầu đúng như system prompt yêu cầu ("based on the provided context"). Tài liệu ghi 30 ngày kể từ khi giao hàng để hoàn tiền hoặc đổi size miễn phí, nhưng model nói hoàn tiền cho hàng lỗi "within 12 days of delivery". Con số 12 không có trong tài liệu, đó là **hallucination**. Ở lần chạy trước đó, model lại trả lời đúng: "**30-Day Return Window:** You have 30 days from…".
- **Delivery:** con số "approximately 7.95 days" là sai. Trong PDF chính sách giao hàng, 7.95 là phí ship Standard trong nước Mỹ (USD, cho đơn dưới $75), còn thời gian giao Standard tính theo vùng, từ 2–3 ngày làm việc (West Coast US) đến 7–10 ngày (AU/NZ). Model cũng nói theo dõi đơn qua live chat, trong khi tài liệu ghi link theo dõi được gửi qua email khi tạo nhãn vận chuyển.
- **Contact:** đúng giờ live chat 08:00–18:00 MT và email `logistics@everstorm.example`. Số điện thoại gần đúng nhưng sai vài chữ số so với tài liệu (+1 (406) 555-0199).

Đây là giới hạn của model 1B. Với model từ 8B trở lên (ví dụ Llama 8B), các lỗi hiển nhiên như sai email hay số điện thoại với câu hỏi đơn giản gần như biến mất.

### RAG thực chất là gì

Nhìn lại, một ứng dụng "RAG-based" thực chất chỉ là một **object chain** (trong LangChain; các thư viện khác cũng thường gói thành một object). Object này giữ ba thứ:

1. Một **LLM** cho phần generation.
2. Một **retriever** đã chứa ánh xạ từ chunk sang embedding.
3. Một **prompt template**.

Muốn dùng, các bạn gửi câu hỏi vào và giữ `chat_history`. Bản thân LLM chỉ dự đoán token tiếp theo, không thể tự kích hoạt retrieval; chính lớp bọc bên ngoài (chain) điều phối toàn bộ tương tác.

**`chat_history`** là list các cặp (câu hỏi, câu trả lời) tích luỹ qua từng lượt, để câu hỏi tiếp theo có thể nhắc đến các lượt trước. Nếu người dùng hỏi chính sách hoàn tiền xong rồi hỏi tiếp "nếu quá 7 ngày thì sao?", không có lịch sử thì model không biết "quá 7 ngày" là nói về cái gì. Trong thực tế, lịch sử này được giữ **theo từng người dùng, từng phiên**; phiên mới không mang lịch sử cũ sang, trừ khi các bạn thiết kế thêm cơ chế memory.

## Bước 10: Đóng gói giao diện bằng Streamlit

Bước này tuỳ chọn. **Streamlit** là thư viện rất dễ dùng để làm UI cho prototype và demo (không dành cho production). Cài bằng `pip install streamlit` (đã có trong `environment.yml`).

Code UI được ghi vào file `app.py`. Trong notebook, cell này là một cell `%%bash` dùng heredoc: mở đầu bằng `cat > app.py <<'PY'`, kết thúc bằng dòng `PY` rồi `echo "app.py written"`, nên chạy cell là file được ghi ra cạnh notebook. Đầu file gồm các import, `st.set_page_config` và `st.title("Customer Support Chatbot")`. Phần chính là hàm khởi tạo chain:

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
    )
```

- `@st.cache_resource` giữ chain trong bộ nhớ, để Streamlit không load lại model và index mỗi lần người dùng tương tác.
- `FAISS.load_local("faiss_index", ...)` đọc index đã lưu ở Bước 6, với cùng embedding model `thenlper/gte-small`. `allow_dangerous_deserialization=True` cho phép đọc file `index.pkl`; chỉ bật với index do chính các bạn tạo.
- `ConversationBufferMemory` là một cách đưa memory hội thoại vào chain.

*Lưu ý:* khác với Bước 9, `from_llm` ở đây không nhận `combine_docs_chain_kwargs`, nên app dùng prompt mặc định của LangChain chứ không dùng `SYSTEM_TEMPLATE`. Muốn app trả lời theo đúng system prompt của các bạn, hãy thêm `combine_docs_chain_kwargs={"prompt": prompt}` như ở Bước 9 (và tạo `prompt` trong `app.py`).

Vòng hội thoại:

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

- `st.session_state.history` giữ lịch sử hội thoại của phiên hiện tại.
- `st.chat_input` tạo ô nhập câu hỏi; `st.spinner` hiện trạng thái chờ trong lúc chain chạy.
- Lịch sử được hiển thị ngược, lượt mới nhất ở trên.

Chạy app bằng một terminal mới (giữ terminal `ollama serve` mở):

```bash
conda activate rag-chatbot
streamlit run app.py      # mở http://localhost:8501
```

Khi app đã chạy, nếu các bạn hỏi:

- "What is your name?": model sẽ **không trả lời**, vì prompt yêu cầu chỉ trả lời dựa trên context truy hồi từ tài liệu của cửa hàng. Đây là điểm đáng chú ý, vì ngay cả model 1B cũng tuân thủ được quy tắc này.
- "What is your refund policy?": chain sẽ truy hồi chunk, đưa vào LLM và sinh câu trả lời.

![Câu trả lời về chính sách hoàn tiền trên giao diện Streamlit](tai-lieu/05-xay-dung-chatbot-cham-soc-khach-hang-rag/slides/26-80m40s.jpg)

*Câu trả lời liệt kê nhiều mục (Same-Day Scan, Banking Days 5–7 ngày, PayPal, Klarna 2–5 ngày, Shop-Pay tới 10 ngày, ngoại lệ mùa lễ…), trong đó nhiều chỗ có thể là hallucination. Với Llama 8B, kết quả tốt hơn hẳn.*

Đến đây các bạn đã có một chatbot RAG hoàn chỉnh: tài liệu chính sách được load và chunk, vector store FAISS, Gemma 3 cắm qua LangChain thành một chain có prompt, kiểm thử đầu-cuối với câu hỏi về hoàn tiền, giao hàng, liên hệ, và một giao diện web để trò chuyện.

## Đánh giá và debug hệ thống RAG

Khi chatbot trả lời sai, câu hỏi đầu tiên luôn là: **lỗi nằm ở thành phần nào?**

### Đánh giá từng thành phần riêng biệt

- **Retrieval:** kiểm tra xem retriever có trả về chunk liên quan không *trước khi* nối với LLM, bằng các độ đo information retrieval quen thuộc như precision, recall, MRR.
- **Generation:** khi đã ghép thành chain thì khó biết lỗi do retrieval hay do LLM yếu. Lúc đó, hãy kiểm tra thủ công từng trường hợp hỏng, dùng `return_source_documents=True` để xem chain đã lấy những chunk nào.

Ví dụ với số điện thoại bị sai: kiểm tra xem chunk chứa số đó có được truy hồi không. Nếu có (và việc số gần đúng cho thấy là có), lỗi nằm ở LLM chứ không phải retriever.

### Danh sách kiểm tra khi kết quả kém

Áp dụng cho mọi loại dữ liệu, kể cả dữ liệu khó như bảng tài chính (Excel, CSV) nơi LLM dễ hiểu sai ngữ cảnh và bịa số liệu:

1. Retrieval có trả về đúng chunk không?
2. Chunk có đủ mịn không? Overlap có hợp lý không?
3. Dữ liệu có chunk theo số ký tự được không, hay cần thuật toán chunking thông minh hơn?
4. Thuật toán ANN có đủ tốt không?
5. Embedding model có hợp với loại dữ liệu này không?
6. LLM có đủ mạnh không?

### Nâng LLM hay embedding model trước?

Không có quy tắc tỷ lệ cố định giữa kích thước embedding model và LLM. Trong môi trường hạn chế tài nguyên, hãy bắt đầu nhỏ và tăng dần từng thành phần cho đến khi đạt yêu cầu, dựa trên kết quả đánh giá từng phần. Embedding model thường nhỏ và không phải nút thắt, nên các công ty thường có thể chọn loại tốt nhất. Nút thắt thường là LLM.

### Giảm hallucination

Hallucination chưa phải bài toán đã được giải. Các bạn có thể giảm nó bằng fine-tuning, đổi model lớn hơn, hoặc tăng ngân sách tính toán lúc inference để model tự kiểm chứng, nhưng không loại bỏ hoàn toàn được. Với model từ 4B, 8B đến 30B, những lỗi hiển nhiên như sai email hay số điện thoại rất khó gặp.

Nếu model không tuân thủ câu "I'm not sure from the docs", đó cũng thường là do model yếu. Các bạn có thể nhấn mạnh thêm ở cuối prompt, ví dụ: nếu không chắc, đừng nói gì khác ngoài *I'm not sure from the docs*. Đừng coi nhẹ việc chỉnh prompt: trong các dự án thật, kỹ sư có thể dành 30–40% thời gian giai đoạn cuối chỉ để tinh chỉnh system prompt.

### Giữ hệ thống đơn giản

Nguyên tắc chung cho công ty nhỏ hoặc startup làm prototype: dùng những gì có sẵn (model open-weight, thư viện mã nguồn mở), ghép lại, xem có đạt yêu cầu không. Nếu hỏng thì tìm xem hỏng ở đâu, vì sao, và cách sửa dễ nhất là gì. **Giữ hệ thống đơn giản nhất có thể và chỉ tăng độ phức tạp khi cần.** Ví dụ, với phân tích dữ liệu, dùng hàm Python cố định để tính trend, correlation rồi để LLM tóm tắt thường dễ kiểm soát hơn một agent tự làm mọi thứ. Thêm agent, tool, quyền truy cập dữ liệu thì hệ thống càng khó đánh giá, vì các bạn còn phải đánh giá cả khả năng tool calling của LLM.

## Lỗi thường gặp và mẹo

- **`RuntimeError: … could not open faiss_index/index.faiss for reading: No such file or directory`** khi chạy Streamlit app. Nguyên nhân: app gọi `FAISS.load_local("faiss_index", …)` nhưng notebook chưa lưu index. Trong notebook không gặp lỗi vì `vectordb` vẫn nằm trong bộ nhớ. Cách sửa: thêm `vectordb.save_local("faiss_index")` như ở Bước 6.

  Giao diện Streamlit hiện lỗi như sau (đã rút gọn đường dẫn):

  ```text
  RuntimeError: Error in faiss::FileIOReader::FileIOReader(const char *) at .../faiss/impl/io.cpp:68: Error: 'f' failed: could not open faiss_index/index.faiss for reading: No such file or directory

  Traceback:
  File ".../app.py", line 32, in <module>
      chain = init_chain()
  ...
  File ".../app.py", line 13, in init_chain
      vectordb = FAISS.load_local(
  ...
      index = faiss.read_index(str(path / f"{index_name}.faiss"))
  ```

- **Lỗi import hoặc lỗi khi gọi `langchain.embeddings`, `langchain.llms`…** gần như luôn là vấn đề phiên bản. Các bạn hãy kiểm tra mình đang dùng đúng kernel `rag-chatbot` và các phiên bản trong `environment.yml`.
- **Template đòi biến lạ** (ví dụ `source`): có một cặp `{...}` thừa trong template. Bỏ ngoặc nhọn ở những chỗ chỉ là ví dụ.
- **Lỗi thiếu biến khi `prompt.format`**: tên trong `input_variables` không khớp với template (ví dụ `"questions"` thay vì `"question"`).
- **Chain báo thiếu `chat_history`**: luôn truyền dict có cả `question` và `chat_history` (list rỗng ở lượt đầu).
- **Gọi model chưa pull**: Ollama báo lỗi. Chạy `ollama pull <model>` trước, và giữ `ollama serve` chạy suốt thời gian dùng notebook hoặc app.
- **`raw_docs` bị gán đè** sau khi thử `WebBaseLoader`: chạy lại cell load PDF.
- **Câu trả lời sai số liệu, ngày tháng, số điện thoại**: model 1B quá nhỏ. Thử Gemma 3 4B, Llama 8B hoặc lớn hơn nếu máy cho phép.
- **Tách cell load model** (embedding, LLM) khỏi các cell thử nghiệm để không phải load lại nhiều lần.

## Câu hỏi thường gặp

### Dữ liệu nằm trong SQL hoặc NoSQL database thì làm RAG thế nào?

Công thức không đổi: load dữ liệu, chunk, embed bằng một model phù hợp với loại dữ liệu đó (có embedding model cho SQL, cho ảnh, và có cả các công trình embed bảng), rồi lúc truy vấn retriever lấy phần liên quan. Ví dụ hỏi "5 giao dịch gần nhất của tôi", nếu các model đủ mạnh thì retrieval sẽ lấy đúng phần đó từ bảng.

Cách khác là cho model **sinh truy vấn**: cấp cho model quyền truy cập database (qua MCP hoặc giao thức khác), model tự quyết định lệnh nào cần chạy để lấy thông tin. Cách này thuộc về agent, sẽ học ở tuần 3.

### Chatbot khác agent thế nào?

Agent có thêm khả năng **hành động** (gọi tool, truy cập hệ thống bên ngoài), còn chatbot RAG chỉ truy hồi và sinh câu trả lời. Chi tiết ở bài lý thuyết tuần 3.

### Có cần dùng RAFT không?

RAFT là phương pháp fine-tune tiếp LLM để nó phân biệt tài liệu nào trong context là liên quan hay không. Thường không cần, trừ khi các bạn muốn đạt state-of-the-art hoặc dữ liệu, use case rất đặc thù. Hãy bắt đầu bằng các thành phần có sẵn trước.

### `{context}` có phải là k chunk truy hồi được không?

Đúng. Với `k=8`, retriever trả về 8 chunk giống câu hỏi nhất và chúng được thay vào `{context}`. Trong thực tế có thể cần **hậu xử lý** trước khi thay, ví dụ bỏ các chunk ít liên quan để không làm LLM rối.

### Làm trích dẫn nguồn (citation) thế nào cho tử tế?

Setup trong project chỉ là đồ chơi: model không biết gì về nguồn ngoài vài dòng định dạng trong system prompt, nên trích dẫn sẽ không ổn định. Cách làm đúng là xây context cẩn thận hơn: gán số cho từng mảnh context, giữ một dictionary riêng để tra ngược từ số về nguồn (trang, file), và ghi rõ cách trích dẫn trong system prompt. Anthropic có bài viết về cách làm citation, rất nên đọc.

Có cần đưa metadata (trang, chương, tác giả, ISBN) vào một index riêng ngoài embedding không? Thường là không, tuỳ mức chi tiết các bạn muốn trích dẫn; cách phổ biến là hướng dẫn thật rõ trong system prompt.

### Chat history có giới hạn không? Kiểm soát giới hạn token thế nào?

![OpenAI Cookbook: Context Engineering, Short-Term Memory Management with Sessions](tai-lieu/05-xay-dung-chatbot-cham-soc-khach-hang-rag/slides/33-121m52s.jpg)

Có. Cứ thêm mãi thì lịch sử sẽ vượt context window của model (Gemma 3 1B khá nhỏ) và chatbot hỏng. Các bạn phải quản lý nó: định kỳ cắt bớt (chỉ giữ N lượt gần nhất, ví dụ 100) hoặc nén lại. Bài **Context Engineering** trong OpenAI Cookbook (Short-Term Memory Management with Sessions from OpenAI Agents SDK) trình bày hai kỹ thuật này: **trimming** và **compression**.

### Sao không giữ cả lịch sử retrieval trong context?

Có thể thử, nhưng thường không làm. Context window có hạn, nên luôn phải cân bằng: cứ thêm mọi thứ vào thì sẽ hết chỗ cho thông tin thực sự cần.

### FAISS có dùng được với lưu trữ trên AWS hoặc Azure?

Có. Embedding thường không tốn nhiều dung lượng, và FAISS lưu index thành hai file (`index.faiss`, `index.pkl`), các bạn muốn để ở đâu cũng được.

### Làm gợi ý sản phẩm thì embed thế nào khi mô tả text không phản ánh đủ mức liên quan?

Chỉ dùng text thường không đủ. Mỗi công ty làm khác nhau: Pinterest dựa nhiều vào **cấu trúc đồ thị**, có model riêng xử lý đồ thị pin, item, ảnh để sinh embedding; Meta từng embed cả tài khoản người dùng. Với một bài đăng mạng xã hội, cách thường dùng là embed media bằng image hoặc video embedding model, embed tiêu đề và mô tả bằng text embedding model, rồi gộp lại hoặc giữ riêng để tìm bài có ảnh giống hoặc tiêu đề giống.

### Có được dùng thoải mái model open-weight trong sản phẩm thương mại?

![LMArena: cột license của từng model](tai-lieu/05-xay-dung-chatbot-cham-soc-khach-hang-rag/slides/32-111m12s.jpg)

Tuỳ license. Có model open-weight không cho phép dùng thương mại, khi đó không được dùng để làm sản phẩm có doanh thu. Bảng xếp hạng LMArena (đổi tên thành Arena từ tháng 1/2026, địa chỉ arena.ai) có cột license (Proprietary, Apache 2.0, MIT…) để các bạn tra nhanh. Ở công ty, bộ phận pháp lý thường là nơi quyết định model nào được dùng.

## Tóm tắt

- **Bài toán:** chatbot chăm sóc khách hàng cho cửa hàng giả tưởng Everstorm Outfitters từ 4 file PDF chính sách, chạy hoàn toàn cục bộ trong môi trường conda `rag-chatbot` với phiên bản thư viện cố định.
- **Load:** `glob` lấy đường dẫn → `PyPDFLoader(path).load()` → 8 trang từ 4 file. URL thì dùng `WebBaseLoader` với cùng mẫu "tạo loader rồi `load()`".
- **Chunk:** `RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=30)` → 42 chunk.
- **Embed:** `SentenceTransformerEmbeddings("thenlper/gte-small")`, context 512 token, vector 384 chiều. Tham khảo bảng MTEB để chọn model.
- **Index và retriever:** `FAISS.from_documents(chunks, embeddings)` → `as_retriever(search_kwargs={"k": 8})` (mặc định k=4) → luôn `save_local("faiss_index")`. ScaNN là lựa chọn thay thế. Dùng đúng độ đo khoảng cách mà embedding model được huấn luyện.
- **LLM:** `ollama serve` (localhost:11434), `ollama pull gemma3:1b`, `Ollama(model="gemma3:1b", temperature=0.1)`. vLLM hợp với production hơn.
- **Prompt:** vai trò, quy tắc "chỉ dùng context", câu trả lời khi không biết, chỗ `{context}` và `{question}`. Mọi `{...}` trong template đều thành biến.
- **Chain:** `ConversationalRetrievalChain.from_llm(llm, retriever, combine_docs_chain_kwargs={"prompt": prompt}, return_source_documents=True)`, gọi với `question` và `chat_history`. RAG thực chất là một object chain giữ LLM, retriever và prompt template.
- **UI:** Streamlit `app.py` với `@st.cache_resource`, `FAISS.load_local`, `ConversationBufferMemory`, `st.chat_input`, chạy bằng `streamlit run app.py`.
- **Bài học:** model 1B hallucinate (sai số ngày, số điện thoại). Đánh giá từng thành phần riêng để biết lỗi ở retrieval hay LLM, giữ hệ thống đơn giản và chỉ tăng độ phức tạp khi cần, cắt hoặc nén chat history để không vượt context window.

---

[← Bài trước](04-fine-tuning-prompt-engineering-va-rag.md) · [Mục lục](README.md) · [Bài tiếp →](06-ai-agent-workflow-tool-calling-va-mcp.md)
