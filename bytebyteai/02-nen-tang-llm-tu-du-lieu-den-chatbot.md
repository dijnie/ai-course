# Bài 2: Nền tảng LLM — từ dữ liệu Internet đến chatbot

[← Bài trước](01-lo-trinh-hoc-ai-engineering.md) · [Mục lục](README.md) · [Bài tiếp →](03-tu-dung-llm-playground-voi-gpt2.md)

Mọi thứ các bạn sẽ làm trong khoá này (agent, reasoning model, công cụ viết code, công cụ năng suất) đều xây trên một nền móng chung: mô hình ngôn ngữ lớn (LLM). Bài này đi trọn vòng đời của một LLM: dữ liệu được thu thập và làm sạch ra sao, văn bản biến thành số thế nào, mô hình được cấu tạo và huấn luyện ra sao, làm sao để nó sinh văn bản, làm sao để nó biết trả lời câu hỏi, cách đánh giá nó, và cuối cùng một chatbot như ChatGPT được ghép từ những thành phần nào. Hiểu chắc phần này, các bạn sẽ thấy các bài sau (prompt, RAG, agent, reasoning) chỉ là những lớp xây thêm lên trên.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [1. LLM là gì và được xây dựng như thế nào](#1-llm-là-gì-và-được-xây-dựng-như-thế-nào)
- [2. Pre-training, bước 1: chuẩn bị dữ liệu](#2-pre-training-bước-1-chuẩn-bị-dữ-liệu)
- [3. Tokenization: biến văn bản thành số](#3-tokenization-biến-văn-bản-thành-số)
- [4. Kiến trúc mô hình: từ mạng nơ-ron đến Transformer](#4-kiến-trúc-mô-hình-từ-mạng-nơ-ron-đến-transformer)
- [5. Huấn luyện: dạy mô hình dự đoán token kế tiếp](#5-huấn-luyện-dạy-mô-hình-dự-đoán-token-kế-tiếp)
- [6. Sinh văn bản: từ xác suất đến câu chữ](#6-sinh-văn-bản-từ-xác-suất-đến-câu-chữ)
- [7. Post-training, bước 1: Supervised Fine-Tuning (SFT)](#7-post-training-bước-1-supervised-fine-tuning-sft)
- [8. Post-training, bước 2: Reinforcement Learning và RLHF](#8-post-training-bước-2-reinforcement-learning-và-rlhf)
- [9. Đánh giá LLM](#9-đánh-giá-llm)
- [10. Thiết kế hệ thống chatbot](#10-thiết-kế-hệ-thống-chatbot)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Tài liệu đọc thêm](#tài-liệu-đọc-thêm)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Phân biệt được hai giai đoạn **pre-training** và **post-training**, biết mỗi giai đoạn cần dữ liệu, tài nguyên gì và cho ra mô hình nào.
- Hiểu pipeline dữ liệu (crawl, làm sạch, tokenization) và vì sao mọi LLM hiện đại dùng **subword tokenizer** như BPE.
- Nắm được cấu tạo của một LLM: mạng nơ-ron, linear layer, **decoder-only Transformer**, embedding và lớp đầu ra.
- Giải thích được cách huấn luyện (loss và optimization) và các thuật toán sinh văn bản (greedy, beam, top-k, **top-p**, temperature).
- Hiểu SFT, RL và **RLHF** biến một base model chỉ biết viết tiếp thành một trợ lý biết trả lời.
- Biết các cách đánh giá LLM và các thành phần chính của một hệ thống chatbot.

## Chuẩn bị

- Kiến thức Python cơ bản để đọc được các đoạn code minh hoạ.
- Một môi trường notebook (Jupyter hoặc Colab) nếu các bạn muốn tự chạy thử: cài `tiktoken` để thử tokenizer, và `transformers` để thử sinh văn bản với GPT-2.
- Không cần nền tảng toán sâu: bài này giải thích các khái niệm ở mức trực giác.

---

## 1. LLM là gì và được xây dựng như thế nào

![Định nghĩa LLM và các chatbot phổ biến](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/02-02m00s.jpg)

**LLM là một mô hình AI có thể hiểu và sinh văn bản.** Khi được huấn luyện tốt, các bạn có thể hỏi nó, hỏi tiếp, và trò chuyện với nó qua nhiều lượt. Các chatbot phổ biến: ChatGPT (OpenAI), Claude (Anthropic), Gemini (Google), Grok (xAI), Meta AI (Meta).

![ChatGPT trả lời câu hỏi "Where is Paris?"](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/03-04m24s.jpg)

![Claude trả lời cùng câu hỏi "Where is Paris?"](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/04-05m36s.jpg)

Nếu các bạn gõ cùng một câu "Where is Paris?" vào nhiều chatbot, tất cả đều trả lời đúng, nhưng chúng sẽ khác nhau về giọng văn, cấu trúc và mức chi tiết. Với câu hỏi khó hơn, một số mô hình sẽ trả lời sai, đó là lý do có mô hình mạnh hơn mô hình khác, và thứ hạng thay đổi liên tục khi các công ty ra mô hình mới.

### Hai giai đoạn: pre-training và post-training

```mermaid
flowchart LR
    subgraph PRE["1. Pre-training · Thousands of GPUs · Months of training · #36;#36;#36;#36;"]
        D1[("Internet data")] --> T1{"Training<br/>algorithm"} --> BM1["Base<br/>model"]
    end
    subgraph POST["2. Post-training · Hundreds of GPUs · Days of training · #36;"]
        BM2["Base<br/>model"] --> T2{"Training<br/>algorithm"} --> FM["Final<br/>model"]
        D2["Post-training data"] --> T2
    end
    BM1 --> BM2
```

| | Pre-training | Post-training |
|---|---|---|
| Dữ liệu | Dữ liệu Internet | Dữ liệu post-training (nhỏ, chất lượng cao) |
| Tài nguyên | Hàng nghìn GPU | Hàng trăm GPU hoặc ít hơn |
| Thời gian | Hàng tháng | Vài ngày |
| Chi phí | Rất đắt | Rẻ hơn nhiều |
| Kết quả | **Base model**: có kiến thức ngầm về thế giới | **Final model**: dùng để triển khai chatbot |

![Chi phí huấn luyện các mô hình theo báo cáo Stanford AI Index](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/06-11m36s.jpg)

Theo báo cáo AI Index của Stanford, huấn luyện GPT-3 (175 tỷ tham số) tốn dưới 10 triệu USD, GPT-4 khoảng 78 triệu USD, còn Gemini Ultra khoảng 191 triệu USD. Vì vậy chỉ các công ty lớn hoặc startup được rót vốn mạnh mới làm được pre-training. Post-training thì rẻ hơn nhiều, nằm trong tầm tay của nhiều tổ chức hơn.

```mermaid
flowchart LR
    Q(["Tell me a short joke!"]) --> FM["Final<br/>model"] --> A(["Why was the math book sad? Too many problems."])
```

Sau hai giai đoạn, final model là thứ được triển khai để trả lời người dùng (ví dụ: "Tell me a short joke" → "Why was the math book sad? Too many problems.").

Các phần 2 đến 6 đi qua pre-training (dữ liệu, kiến trúc, huấn luyện, sinh văn bản); phần 7 và 8 đi qua post-training.

---

## 2. Pre-training, bước 1: chuẩn bị dữ liệu

Chuẩn bị dữ liệu có ba bước: **crawl Internet → làm sạch dữ liệu → tokenization**. Phần này nói về hai bước đầu; tokenization có phần riêng ngay sau.

### 2.1 Crawl Internet

Web crawler là phần mềm bắt đầu từ một vài URL gốc, tải nội dung, tìm các link đi ra, rồi lặp lại với các link đó. Logic cốt lõi chỉ gồm:

- `to_visit`: danh sách URL đã phát hiện nhưng chưa xử lý.
- `visited`: tập URL đã xử lý, để không crawl lại.
- Vòng lặp `while`: lấy một URL, gửi request, lấy HTML, tìm mọi thẻ `<a>`, ghép thành URL đầy đủ, thêm vào `to_visit`.

Đây là một crawler đơn giản mà mình nhờ ChatGPT viết để minh hoạ:

```python
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

class SimpleWebCrawler:
    def __init__(self, base_url, max_pages):
        self.base_url = base_url
        self.max_pages = max_pages
        self.visited = set()   # các URL đã xử lý

    def crawl(self):
        to_visit = [self.base_url]   # các URL đã phát hiện nhưng chưa xử lý

        while to_visit and len(self.visited) < self.max_pages:
            url = to_visit.pop(0)
            if url in self.visited:
                continue

            print(f'Crawling: {url}')
            try:
                response = requests.get(url, timeout=5)
                if 'text/html' not in response.headers.get('Content-Type', ''):
                    continue
                soup = BeautifulSoup(response.text, 'html.parser')
            except requests.RequestException:
                continue

            self.visited.add(url)

            # Link có thể là đường dẫn tương đối, nên ghép với url hiện tại thành URL đầy đủ
            for link in soup.find_all('a', href=True):
                full_url = urljoin(url, link['href'])
                if full_url.startswith(self.base_url) and full_url not in self.visited:
                    to_visit.append(full_url)

# Ví dụ sử dụng:
crawler = SimpleWebCrawler('https://example.com', max_pages=5)
crawler.crawl()
```

Crawler này chỉ đi theo các link nằm trong trang gốc (`full_url.startswith(self.base_url)`) và dừng sau `max_pages` trang. Crawler thực tế phức tạp hơn nhiều, nhưng đều dựa trên logic này.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 500}}}%%
flowchart TB
    subgraph S["1.1 Crawling the Internet"]
        direction LR
        U(["URLs"]) --> WC["Web<br/>crawler"] --> H(["HTML text content"])
    end
    subgraph HOW["How to crawl?"]
        direction TB
        A["a) crawl yourself (e.g., OpenAI, Anthropic)"]
        Bb["b) Use a public repo of crawled pages (e.g., CommonCrawl)"]
        CC["<b>CommonCrawl</b><br/>- Crawling the web since 2007<br/>- 2.7 billion web pages<br/>- 200-400 TiB of HTML text content<br/>- Release a new crawl every ~2 month"]
        A ~~~ Bb -.- CC
    end
    S ~~~ HOW
```

Có hai cách lấy dữ liệu:

- **Tự crawl** (OpenAI, Anthropic): linh hoạt hơn, phù hợp công ty lớn.
- **Dùng kho dữ liệu crawl công khai** như Common Crawl: phù hợp thử nghiệm nhanh, startup, công ty nhỏ.

![Đoạn trong bài báo GPT-2 mô tả việc OpenAI tự crawl](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/10-18m48s.jpg)

Bài báo GPT-2 viết rõ OpenAI tự tạo một bản web scrape chú trọng chất lượng tài liệu (bộ WebText).

![Trang tải dữ liệu của Common Crawl](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/11-19m52s.jpg)

**Common Crawl** là tổ chức phi lợi nhuận thành lập năm 2007 và crawl web từ 2008, mỗi đợt khoảng 2,7 tỷ trang, 200–400 TiB nội dung HTML, và phát hành đợt mới mỗi 1–2 tháng.

### 2.2 Làm sạch dữ liệu

```mermaid
flowchart LR
    subgraph S["1.2 Data cleaning"]
        H(["HTML<br/>text content"]) --> DC["Data<br/>cleaning"] --> C(["Clean text"])
    end
```

Ví dụ, HTML thô của một trang review laptop trông như sau:

```html
<html>
<head>
  <title>Best Laptops 2025 | TechGear</title>
  <meta name="description" content="Our top picks for the best laptops in 2025.">
</head>
<body>
  <header>
    <h1>Top 10 Laptops in 2025</h1>
    <nav>
      <ul>
        <li><a href="/">Home</a></li>
        <li><a href="/reviews">Reviews</a></li>
        <li><a href="/about">About</a></li>
      </ul>
    </nav>
  </header>

  <article>
    <h2>1. MacBook Pro M4</h2>
    <p><strong>Price:</strong> $2,499</p>
    <p>The new MacBook Pro M4 features the latest Apple silicon...</p>
    <p><a href="/buy-macbook-pro">Buy here</a></p>
    ...
```

HTML thô có nhiều vấn đề cần xử lý:

- **Thẻ, markup, thuộc tính** không có ích cho việc học. Ta chỉ muốn phần văn bản người dùng thấy trên trình duyệt, thường nằm trong các thẻ như `<h1>` hay `<p>` (ví dụ câu "The new MacBook Pro M4 features the latest Apple silicon...").
- **Trùng lặp**: cùng một tin được đăng lại ở rất nhiều trang. Nếu mô hình thấy đi thấy lại, nó sẽ học thuộc lòng thay vì học kiến thức.
- **Nội dung không an toàn hoặc không hữu ích** cần loại bỏ.

Các bạn không phải tự làm từ đầu: đã có nhiều bộ dữ liệu làm sạch từ Common Crawl như **C4** (Google), **Dolma**, **RefinedWeb**, **FineWeb**.

![Bộ dữ liệu C4 trên Hugging Face](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/14-25m36s.jpg)

C4 là phiên bản làm sạch của Common Crawl, từng là điểm khởi đầu của nhiều LLM đời đầu. Sau khi làm sạch, dữ liệu là một bảng gồm cột `text` và cột `url`.

![Thành phần các nguồn dữ liệu của Dolma](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/15-27m44s.jpg)

Dolma có khoảng 3 nghìn tỷ token, lấy không chỉ từ Common Crawl mà còn từ GitHub (code), Reddit, Semantic Scholar (bài báo), sách và Wikipedia.

```mermaid
flowchart TB
    subgraph P["The FineWeb pipeline"]
        direction TB
        subgraph R1[" "]
            direction LR
            A["URL<br/>Filtering"] --> Bb["Text<br/>Extraction"] --> C["Language<br/>Filtering"] --> D["Gopher<br/>Filtering"]
        end
        subgraph R2[" "]
            direction RL
            E["MinHash<br/>dedup"] --> F["C4<br/>Filters"] --> G["Custom<br/>Filters"] --> H["PII<br/>Removal"]
        end
        R1 --> R2
    end
    FW["<b>FineWeb</b><br/>- 44 TB disk space<br/>- 15 trillion tokens"]
    P ~~~ FW
```

**Pipeline FineWeb** (Hugging Face, công khai toàn bộ chi tiết) là ví dụ tốt để hiểu một pipeline làm sạch thực tế:

1. **URL filtering**: loại URL thuộc danh sách chặn.
2. **Text extraction**: rút văn bản thật từ HTML.
3. **Language filtering**: bỏ các ngôn ngữ không cần hỗ trợ.
4. **Gopher filtering**: lọc chất lượng.
5. **MinHash dedup**: loại nội dung gần trùng nhau.
6. **C4 filters** và **custom filters**.
7. **PII removal**: ẩn danh hoá thông tin cá nhân; FineWeb xử lý cụ thể địa chỉ email và địa chỉ IP công khai.

Kết quả: 44 TB dung lượng, khoảng 15 nghìn tỷ token.

![Danh sách chặn URL chia theo danh mục](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/17-29m44s.jpg)

Danh sách chặn chia theo danh mục (ví dụ nội dung người lớn). Việc chọn danh mục nào khá chủ quan, mỗi công ty một khác.

![Dữ liệu FineWeb sau khi làm sạch](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/18-32m24s.jpg)

Dữ liệu sạch cuối cùng chỉ là một khối văn bản khổng lồ, đủ mọi chủ đề. Nếu cần dữ liệu pre-training, mình khuyên các bạn bắt đầu từ một bộ mã nguồn mở như FineWeb thay vì tự viết pipeline.

---

## 3. Tokenization: biến văn bản thành số

```mermaid
flowchart LR
    subgraph S["1.3: Tokenization"]
        R(["raw text"]) --> T["Tokenization"] --> N(["long sequence of discrete numbers"])
    end
```

Mô hình học máy không nhận văn bản, chỉ nhận số. **Tokenization** chuyển văn bản sạch thành một dãy số rời rạc.

### 3.1 Hai pha của tokenizer

```mermaid
flowchart LR
    subgraph S["1. Training phase"]
        L(["long sequence of text"]) -- "Machine learning (ML) is a<br/>subfield of artificial intelligence." --> TS["Text<br/>splitting"]
        TS -- "[#quot;Machine#quot;, #quot;learning#quot;, #quot;(#quot;, #quot;ML#quot;, #quot;)#quot;, #quot;is#quot;, #quot;a#quot;,<br/>#quot;subfield#quot;, #quot;of#quot;, #quot;artificial#quot;, #quot;intelligence#quot;, #quot;.#quot;]" --> BV["Building<br/>vocabulary"]
        BV --> V["<b>Vocabulary</b> (Token : ID)<br/>a : 0<br/>about : 1<br/>after : 2<br/>all : 3<br/>also : 4<br/>...<br/>zebra : 270030<br/>...<br/>! : 270131"]
    end
```

**Pha huấn luyện** (chạy một lần trên dữ liệu):

- **Text splitting**: áp dụng một logic để cắt văn bản thành đơn vị nhỏ, gọi là **token**.
- **Building vocabulary**: liệt kê mọi token duy nhất và gán cho mỗi token một ID.

```mermaid
flowchart LR
    subgraph S["2. Inference phase"]
        T1(["Tell me a joke"]) --> TK["Tokenizer"] --> I1(["[60751, 668, 261, 41751]"])
        I2(["[60751, 668, 261, 41751]"]) --> TK --> T2(["Tell me a joke"])
        TK <--> V["<b>Vocabulary</b> (Token : ID)<br/>a : 0<br/>about : 1<br/>after : 2<br/>all : 3<br/>also : 4<br/>...<br/>zebra : 270030<br/>...<br/>! : 270131"]
    end
```

**Pha suy luận**:

- **Encode**: cắt văn bản bằng cùng logic, rồi thay mỗi token bằng ID trong vocabulary. "Tell me a joke" → `[60751, 668, 261, 41751]`.
- **Decode**: dùng bảng ngược (ID → token) để khôi phục văn bản gốc.

Các thuật toán tokenization khác nhau chủ yếu ở logic cắt văn bản.

### 3.2 Ba loại tokenizer

```mermaid
flowchart LR
    T(["Tokenization"]) --> W(["Word-level:"])
    T --> C(["Character-level:"])
    T --> S(["Subword-level:"])
    W --- W0["Perfectly fine"] --> WT["Word-level<br/>tokenization"]
    WT --> Wa["Perfectly"] -.-> Wa1(["52141"])
    WT --> Wb["fine"] -.-> Wb1(["7060"])
    C --- C0["Perfectly fine"] --> CT["Char-level<br/>tokenization"]
    CT --> Ca["[P] [e] [r] [f] [e] [c] [t] [l] [y] [ ] [f] [i] [n] [e]"] -.-> Ca1(["6 9 21 18 9 8 11 13 17 1 18 3 4 9"])
    S --- S0["Perfectly fine"] --> ST["Subword-<br/>level<br/>tokenization"]
    ST --> Sa["Perfect"] -.-> Sa1(["52141"])
    ST --> Sb["ly"] -.-> Sb1(["398"])
    ST --> Sc["fine"] -.-> Sc1(["7060"])
```

![So sánh kích thước vocabulary của ba loại tokenizer](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/24-52m48s.jpg)

| Loại | Cách cắt | Vocabulary | Hạn chế |
|---|---|---|---|
| Word-level | Theo khoảng trắng: "Perfectly", "fine" | Rất lớn (ví dụ 270.000+), vì Internet đầy từ ngẫu nhiên vô nghĩa | Tốn kém khi huấn luyện, lãng phí token cho từ hiếm |
| Character-level | Từng ký tự | Rất nhỏ (ví dụ 105) | Dãy token quá dài, mô hình khó học quan hệ giữa các token |
| **Subword-level** | Lớn hơn ký tự, nhỏ hơn từ: "Perfect", "ly", "fine" | Vừa phải (50.000 đến 200.000) | Cân bằng cả hai, là lựa chọn của mọi LLM hiện đại |

Subword-level giữ các từ phổ biến ("the", "of", "home") thành token riêng, và tách các phần lặp lại nhiều ("ing", "ed", "able") thành token riêng, nên "walking" thành "walk" + "ing".

### 3.3 Byte Pair Encoding (BPE)

![Minh hoạ thuật toán BPE gộp dần các cặp token](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/23-49m36s.jpg)

BPE là thuật toán subword phổ biến nhất (GPT-2, Llama 3 đều dùng biến thể của nó):

1. Bắt đầu với mỗi ký tự là một token.
2. Tìm cặp token liền nhau xuất hiện nhiều nhất trong dữ liệu.
3. Gộp cặp đó thành token mới (ví dụ "u" + "g" → "ug").
4. Lặp lại đến khi vocabulary đạt kích thước mong muốn (ví dụ 50.000).

Vì ta tự quyết khi nào dừng gộp, BPE cho phép kiểm soát hoàn toàn kích thước vocabulary.

### 3.4 Thực hành với tokenizer

![Tiktokenizer trực quan hoá cách một câu bị cắt thành token](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/25-58m08s.jpg)

Trang **tiktokenizer.vercel.app** cho thấy một câu được cắt thành những token nào và mỗi token có ID gì. Nếu các bạn gõ một chuỗi ký tự vô nghĩa, các bạn sẽ thấy nó bị cắt thành nhiều mảnh nhỏ vì không có token nào ứng với cả chuỗi.

![Thư viện tiktoken của OpenAI](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/26-59m12s.jpg)

Thư viện **tiktoken** của OpenAI là một BPE tokenizer nhanh (nhanh hơn 3–6 lần so với các lựa chọn khác) và đi kèm tokenizer đã huấn luyện sẵn:

```python
import tiktoken
tokenizer = tiktoken.encoding_for_model("gpt-4o")
print(tokenizer)                                   # <Encoding 'o200k_base'>

tokenizer.encode("I love machine learning!")       # [40, 3047, 7342, 7524, 0]
tokenizer.decode([40, 3047, 7342, 7524, 0])        # 'I love machine learning!'
tokenizer.decode([40, 3021, 54, 5780, 6975, 0])    # 'IoneyW256quence!'
tokenizer.n_vocab                                  # 200019
```

- `encoding_for_model("gpt-4o")` lấy đúng tokenizer mà GPT-4o dùng (encoding `o200k_base`).
- `encode` trả về dãy ID; `decode` đi ngược lại, khôi phục câu gốc.
- Đưa vào `decode` một dãy ID tuỳ ý, các bạn vẫn nhận về một chuỗi, chỉ là chuỗi vô nghĩa như `'IoneyW256quence!'`.
- `n_vocab` cho biết kích thước vocabulary: 200.019 token, nằm đúng trong khoảng điển hình của subword tokenizer. Tokenizer của GPT-3.5 cũ hơn chỉ có 100.277 token.

Mỗi mô hình dùng tokenizer khác nhau, nên cùng một câu cho ra dãy ID khác nhau. Trong thực tế các bạn hiếm khi phải tự cài BPE hay tự huấn luyện tokenizer; chỉ cần dùng đúng tokenizer của mô hình.

---

## 4. Kiến trúc mô hình: từ mạng nơ-ron đến Transformer

```mermaid
flowchart TB
    S["<b>Step 2: Model Architecture</b><br/>Neural networks (e.g., layers)<br/>Transformer<br/>Why Transformer is good for text generation"]
```

Có dữ liệu dạng số rồi, bước tiếp theo là chọn mô hình sẽ học từ nó. Ta đi từ khái niệm mạng nơ-ron cơ bản lên đến kiến trúc của một LLM hoàn chỉnh.

### 4.1 Mạng nơ-ron là gì

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 500}}}%%
flowchart TB
    subgraph S["2.1: Neural networks · The goal of an ML model is to learn a mapping from input to output"]
        direction TB
        subgraph EX[" "]
            direction LR
            A["<b>House price prediction</b><br/>location, bedrooms, etc. -> price<br/>x = (x1, x2, ..., xn) -> y"]
            Bb["<b>Email spam classification</b><br/>sender, content, subject -> spam<br/>x = (x1, x2, ..., xn) -> y"]
            C["<b>Tumor detection</b><br/>image -> location of detected tumor<br/>pixels -> [x_min, y_min, x_max, y_max]"]
            A ~~~ Bb ~~~ C
        end
        N(["A neural network is a sequence of parameterized transformations<br/>that maps an input to an output."])
        EX ~~~ N
    end
```

Hầu hết mô hình học máy đều **học một ánh xạ từ đầu vào x sang đầu ra y**:

- Dự đoán giá nhà: vị trí, số phòng ngủ → giá.
- Phân loại spam: người gửi, nội dung, tiêu đề → spam hay không.
- Phát hiện khối u: điểm ảnh → toạ độ khung bao.

Mọi thứ đều quy về số. **Mạng nơ-ron là một chuỗi các phép biến đổi có tham số, ánh xạ đầu vào thành đầu ra.** Tham số được học trong quá trình huấn luyện.

```mermaid
flowchart LR
    X(["x = [0.1, 0.5, -0.02, 0.8]"]) --> NN["Neural network"] --> Y(["y = [1.22]"])
    NN -.- W["w1: 0.2 · w2: 0.8 · w3: 0.0 · w4: 1.0<br/>x<br/>x1: 0.1 · x2: 0.5 · x3: -0.02 · x4: 0.8<br/>= w1*x1 + w2*x2+w3*x3+w4*x4 = 1.22"]
```

```mermaid
flowchart TB
    subgraph NN["Neural network"]
        direction LR
        L1["Layer<br/>1"] ~~~ L2["Layer<br/>2"] ~~~ LN["Layer<br/>N"]
    end
    subgraph T["Transform x1 to x2 using its internal parameters (weights)"]
        direction LR
        X1(["x1 = [0.1, 0.5, -0.02, ..., 0.8]"]) --> La["Layer<br/>1"] --> X2(["x2 = [0.9, -0.1, 0.82]"])
    end
    NN ~~~ T
```

Phép biến đổi đơn giản nhất là tổng có trọng số: `w1*x1 + w2*x2 + w3*x3 + w4*x4`. Thực tế mạng có nhiều layer, mỗi layer biến đầu vào thành một biểu diễn trung gian rồi chuyển cho layer sau.

### 4.2 Linear layer

```mermaid
flowchart TB
    subgraph S["2.2: Linear layer: neural network building block"]
        direction TB
        subgraph F["y = xW + b"]
            direction LR
            X(["x"]) --> LL1["Linear<br/>layer"] --> Y(["y"])
        end
        subgraph E[" "]
            direction LR
            X2(["x = [0.1, 0.5, -0.02, 0.8]"]) --> LL2["Linear<br/>layer"] --> Y2(["y = [0.6]"])
            LL2 -.- Wt["weights:<br/>w: (shape: 1x4)<br/>bias: (1, )"]
        end
        F ~~~ E
    end
```

![Bên trong linear layer: mỗi đường nối là một trọng số](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/33-75m44s.jpg)

**Linear layer** là khối xây dựng cơ bản nhất: `y = xW + b`, với `W` (weights) và `b` (bias) là tham số học được. Đầu vào 4 số, đầu ra 1 số thì `W` có 4 trọng số; PyTorch lưu nó dưới dạng ma trận 1×4 (số output × số input) và tính `y = xWᵀ + b`. Nếu vẽ đầu vào và đầu ra thành các vòng tròn (nơ-ron) thì mỗi đường nối là một trọng số, đó là nguồn gốc cái tên "neural network". Về bản chất, linear layer chỉ là một biểu thức toán học.

![Các loại layer khác trong mạng nơ-ron](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/34-76m32s.jpg)

Còn nhiều loại layer khác: convolution (hợp với ảnh), activation, normalization, attention, embedding, softmax. Chúng chỉ khác nhau ở công thức biến đổi.

### 4.3 Cả mạng là một biểu thức toán học dài

```mermaid
flowchart LR
    X(["x"]) --> L1
    subgraph NN["neural network"]
        direction LR
        L1["Linear<br/>layer<br/>1"] --> L2["Linear<br/>layer<br/>2"] --> L3["Linear<br/>layer<br/>3"]
    end
    L3 --> Y(["y"])
```

![Cả mạng nơ-ron viết thành một biểu thức duy nhất](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/36-80m00s.jpg)

Xếp chồng nhiều layer thì cả mạng vẫn chỉ là một biểu thức toán học dài gồm các phép nhân và cộng, tính y từ x và mọi trọng số. Đây là trực giác quan trọng: dù LLM có hàng trăm tỷ tham số, nó vẫn chỉ là một hàm số rất lớn.

### 4.4 Transformer và decoder-only Transformer

![Kiến trúc Transformer trong bài báo gốc](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/37-81m12s.jpg)

Năm 2017, Google công bố bài báo "Attention Is All You Need", giới thiệu **Transformer**: một cách kết hợp các layer đặc biệt hiệu quả. Bài toán ban đầu là dịch máy.

![Encoder và decoder trong Transformer](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/38-82m48s.jpg)

- **Encoder** (nửa trái): mã hoá câu ở ngôn ngữ nguồn.
- **Decoder** (nửa phải): giải mã thành câu ở ngôn ngữ đích.

Nếu muốn hiểu sâu từng thành phần, hãy đọc "The Illustrated Transformer" của Jay Alammar.

```mermaid
flowchart BT
    IN(["input"]) --> OE["Output<br/>Embedding"]
    PE(["Positional<br/>Encoding"]) --> ADD(("+"))
    OE --> ADD --> MMA
    subgraph BLK["N×"]
        direction BT
        MMA["Masked<br/>Multi-Head<br/>Attention"] --> AN1["Add & Norm"] --> MHA["Multi-Head<br/>Attention"] --> AN2["Add & Norm"] --> FF["Feed<br/>Forward"] --> AN3["Add & Norm"]
    end
    AN3 --> LIN["Linear"] --> SM["Softmax"] --> OUT(["Output<br/>Probabilities"])
```

Sau này người ta nhận ra **chỉ giữ phần decoder** là đã rất mạnh cho việc sinh văn bản. Một Transformer block được lặp lại N lần. **Mọi LLM hiện đại đều là decoder-only Transformer được huấn luyện trên dữ liệu Internet.**

> **Lưu ý:** khối Multi-Head Attention ở giữa sơ đồ là cross-attention của kiến trúc gốc năm 2017 (nhìn sang encoder). Mô hình decoder-only như GPT không có encoder nên bỏ khối này; mỗi block chỉ còn Masked Multi-Head Attention và Feed Forward.

### 4.5 Ghép Transformer thành một LLM

```mermaid
flowchart BT
    EMB["Embedding layer"] --> INS(["Input<br/>sequence:"]) --> MA1
    subgraph B1["Transformer block 1"]
        direction BT
        MA1["Multi-head<br/>Attention"] --> FF1["Feed Forward"]
    end
    FF1 -.- DOTS(["..."]) -.- MAN
    subgraph BN["Transformer block N"]
        direction BT
        MAN["Multi-head<br/>Attention"] --> FFN["Feed Forward"]
    end
    FFN --> OUTS(["Output<br/>sequence:"]) --> LIN["Linear"] --> P(["next token probabilities"])
    LIN -.-> NOTE(["map back to vocabulary"])
```

Transformer nhận một dãy vector và trả ra một dãy vector cùng độ dài. LLM thì cần nhận một dãy ID token và dự đoán token kế tiếp. Cách ghép:

1. **Tokenization**: văn bản → dãy ID.
2. **Embedding layer**: mỗi ID → một vector (học được).
3. **Các Transformer block**: biến đổi dãy vector.
4. Chỉ giữ **vector cuối cùng**.
5. **Linear layer** (và softmax): biến vector đó thành một vector có độ dài bằng kích thước vocabulary, mỗi ô là xác suất của một token.

![Đầu ra của LLM: phân phối xác suất cho token kế tiếp](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/41-91m44s.jpg)

Ví dụ, với đầu vào "I hope you are", mô hình cho "well" xác suất 86%, hợp lý nhất về nghĩa.

### 4.6 Các LLM khác nhau ở siêu tham số

![Các biến thể kích thước của GPT-2](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/42-93m20s.jpg)

Kiến trúc thì giống nhau; điều làm các LLM khác nhau chủ yếu là siêu tham số như số layer và chiều vector:

| Mô hình | Tham số | Số layer | Chiều vector |
|---|---|---|---|
| GPT-2 nhỏ nhất | 124 triệu (bài báo gốc ghi 117 triệu do tính sai) | 12 | 768 |
| GPT-2 lớn nhất | 1,5 tỷ | 48 | 1.600 |
| GPT-3 lớn nhất | 175 tỷ | 96 | khoảng 12.000 |
| Llama 3 lớn nhất | 405 tỷ | — | — |

Tăng số layer và chiều vector thì mô hình có nhiều tham số hơn, có khả năng học ánh xạ phức tạp hơn, nhưng cũng đắt hơn khi huấn luyện và phục vụ.

---

## 5. Huấn luyện: dạy mô hình dự đoán token kế tiếp

![Bước 3 của pre-training: huấn luyện để mô hình đưa ra xác suất token kế tiếp đúng](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/43-97m20s.jpg)

Trước khi huấn luyện, mọi trọng số là ngẫu nhiên, nên xác suất đầu ra vô nghĩa. Huấn luyện là quá trình điều chỉnh các tham số để mô hình dự đoán token kế tiếp chính xác. Mỗi vòng huấn luyện gồm hai bước.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 500}}}%%
flowchart TB
    subgraph S["3.1 loss: measuring the quality of the current predictions"]
        direction TB
        T(["Albert Einstein was a German-born physicist<br/>and mathematician who developed the<br/>theories of special and general relativity."])
        subgraph F[" "]
            direction LR
            I(["Albert Einstein was a German-born"]) --> LLM["LLM"] --> P["probabilities"]
            P <-- "Cross-entropy loss" --> C["correct token<br/>(Physicist)"]
        end
        T -.-> F
    end
```

**Bước 1 — Tính loss.** Lấy mẫu một đoạn văn từ dữ liệu, ví dụ "Albert Einstein was a German-born", đưa vào LLM. Ta biết token đúng tiếp theo là "physicist". **Cross-entropy loss** so sánh phân phối xác suất mô hình đưa ra với token đúng: xác suất càng lệch thì loss càng cao.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 500}}}%%
flowchart TB
    subgraph S1["3.1 loss: measuring the quality of the current predictions"]
        direction LR
        I(["Albert Einstein was a German-born"]) --> LLM["LLM"] --> P["probabilities"]
        P <-- "Cross-entropy loss" --> C["correct token<br/>(Physicist)"]
    end
    subgraph S2["3.2 Optimization: updating LLMs parameters to make better predictions"]
        LLM2["LLM"]
    end
    S1 ~~~ S2
    style LLM2 fill:#7be07b,stroke:#333
```

**Bước 2 — Optimization.** Thuật toán tối ưu dùng giá trị loss để cập nhật mọi tham số, sao cho lần sau gặp cùng đầu vào, mô hình dự đoán tốt hơn.

```mermaid
flowchart LR
    subgraph S["3.3: Training outcome: a good next-token predictor"]
        direction LR
        I(["Albert Einstein"]) --> LLM["LLM"] --> P["probabilities"]
        P -.- V(["#quot;was#quot;: 0.89<br/>#quot;is#quot;: 0.03<br/>#quot;has#quot;: 0.01<br/>..."])
    end
```

Lặp hai bước này rất nhiều lần trên toàn bộ dữ liệu Internet, ta được một mô hình **dự đoán token kế tiếp** rất tốt. Vì dự đoán tốt đòi hỏi phải nắm được thống kê và quan hệ giữa các token ở mọi lĩnh vực, mô hình có **kiến thức ngầm về thế giới**.

### Thách thức kỹ thuật

![Tài nguyên cần để huấn luyện mô hình 405 tỷ tham số](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/47-105m28s.jpg)

Lý thuyết thì đơn giản, nhưng về kỹ thuật thì rất khó. Với mô hình 405 tỷ tham số:

- Chỉ lưu trọng số ở FP32 (4 byte mỗi tham số) đã cần khoảng 1,6 TB bộ nhớ; còn phải lưu các giá trị trung gian cho bộ tối ưu.
- Không GPU đơn lẻ nào chứa nổi, thực tế cần từ 2.000 GPU trở lên và huấn luyện phân tán.
- Mỗi checkpoint chiếm 2–5 TB lưu trữ.

![Báo cáo kỹ thuật Llama 3 của Meta](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/48-106m24s.jpg)

![Hạ tầng huấn luyện Llama 3](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/49-108m24s.jpg)

Báo cáo kỹ thuật Llama 3 của Meta rất đáng đọc, vì nó đi đúng trình tự các bạn vừa học: làm sạch dữ liệu, kiến trúc Transformer chuẩn, rồi huấn luyện. Llama 3 405B được huấn luyện trên tới 16.000 GPU H100, kèm nhiều kỹ thuật song song hoá để đưa mọi thứ vừa bộ nhớ.

---

## 6. Sinh văn bản: từ xác suất đến câu chữ

LLM chỉ trả ra xác suất của token kế tiếp. Để có một đoạn văn bản, ta cần một quá trình lặp.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 500}}}%%
flowchart LR
    subgraph S["Iterative generation"]
        direction TB
        subgraph R1[" "]
            direction LR
            a1(["Albert"]) --> l1["LLM"] --> p1[" "] --> o1(["Einstein"])
        end
        subgraph R2[" "]
            direction LR
            a2(["Albert Einstein"]) --> l2["LLM"] --> p2[" "] --> o2(["was"])
        end
        subgraph R3[" "]
            direction LR
            a3(["Albert Einstein was"]) --> l3["LLM"] --> p3[" "] --> o3(["a"])
        end
        subgraph R4[" "]
            direction LR
            a4(["Albert Einstein was a"]) --> l4["LLM"] --> p4[" "] --> o4(["German-born"])
        end
        R1 ~~~ R2 ~~~ R3 ~~~ R4 -.- E["<b>Generation ends when:</b><br/>1- We reach end of sentence special token (e.g., &lt;EOS&gt;)<br/>2- We reach maximum desired length"]
    end
```

![Quá trình sinh dừng khi gặp token EOS](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/51-112m48s.jpg)

Mỗi vòng: đưa chuỗi hiện tại vào LLM, chọn một token từ phân phối xác suất, nối vào chuỗi, lặp lại. Dừng khi:

1. Mô hình sinh ra token đặc biệt kết thúc câu (`<EOS>`), hoặc
2. Đạt độ dài tối đa cho phép.

![Bài toán: chọn token nào từ phân phối xác suất](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/52-113m36s.jpg)

```mermaid
flowchart TB
    T["Text Generation Methods"] --> D["Deterministic"]
    T --> S["Stochastic"]
    D --> G["Greedy<br/>Search"]
    D --> Bm["Beam<br/>Search"]
    S --> M["Multinomial<br/>Sampling"]
    S --> K["Top-k<br/>Sampling"]
    S --> P["Top-p<br/>Sampling"]
```

Thuật toán chọn token gọi là **decoding** hay **sampling algorithm**, chia hai nhóm:

- **Deterministic** (không ngẫu nhiên, cùng đầu vào luôn cho cùng đầu ra): greedy search, beam search.
- **Stochastic** (có ngẫu nhiên): multinomial sampling, top-k sampling, top-p sampling.

### 6.1 Greedy search

![Greedy search: luôn chọn token xác suất cao nhất](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/54-115m44s.jpg)

```mermaid
flowchart LR
    H(["How"])
    H -. "come" .-> A["0.14"]
    H == "are" ==> Bb["0.56"]
    H -. "do" .-> C["0.26"]
    Bb == "you" ==> D["0.91"]
    Bb -. "am" .-> E["0.03"]
    Bb -. "dog" .-> F["0.01"]
    D -. "?" .-> G["0.38"]
    D -. "work" .-> I["0.001"]
    D == "doing" ==> J["0.39"]
```

Luôn chọn token có xác suất cao nhất ở mỗi bước. Đơn giản và nhanh, nhưng:

- **Không nhìn trước**: có thể bỏ lỡ nhánh khác có xác suất tổng thể cao hơn.
- **Lặp lại**: dễ sinh ra cùng một chuỗi token lặp đi lặp lại.

Thử với GPT-2 trong notebook. Đầu tiên tải model và tokenizer bằng thư viện `transformers`, rồi tokenize câu mở đầu:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

torch_device = "cuda" if torch.cuda.is_available() else "cpu"
tokenizer = AutoTokenizer.from_pretrained("gpt2")
model = AutoModelForCausalLM.from_pretrained("gpt2", pad_token_id=tokenizer.eos_token_id).to(torch_device)

model_inputs = tokenizer('I enjoy walking with my cute dog', return_tensors='pt').to(torch_device)
print(model_inputs)
# {'input_ids': tensor([[   40,  2883,  6155,   351,   616, 13779,  3290]]), 'attention_mask': tensor([[1, 1, 1, 1, 1, 1, 1]])}
```

Gọi `generate` mà không bật lấy mẫu thì thư viện dùng greedy search:

```python
greedy_output = model.generate(**model_inputs, max_new_tokens=40)

print("Output:\n" + 100 * '-')
print(tokenizer.decode(greedy_output[0], skip_special_tokens=True))
```

Kết quả:

```text
Setting `pad_token_id` to `eos_token_id`:None for open-end generation.
Output:
----------------------------------------------------------------------------------------------------
I enjoy walking with my cute dog, but I'm not sure if I'll ever be able to walk with my dog. I'm not sure if I'll ever be able to walk with my dog.

I'm not sure
```

Dòng `Setting pad_token_id...` chỉ là cảnh báo của thư viện. Chuỗi "I'm not sure if I'll ever be able to walk with my dog" có xác suất cao, nên greedy chọn lại nó hết lần này đến lần khác.

### 6.2 Beam search

```mermaid
---
title: "Beam search: Keep track of top 3 paths"
---
flowchart LR
    H(["How"])
    H == "come" ==> A["0.24"]
    H == "are" ==> Bb["0.31"]
    H == "do" ==> C["0.26"]
    A -. "are" .-> A1["0.001"]
    A -. "plants" .-> A2["0.21"]
    A == "animals" ==> A3["0.36"]
    Bb == "you" ==> B1["0.91"]
    Bb -. "am" .-> B2["0.03"]
    Bb -. "dog" .-> B3["0.01"]
    C == "you" ==> C1["0.63"]
    C -. "the" .-> C2["0.001"]
    C -. "people" .-> C3["0.21"]
```

Thay vì chỉ giữ một lựa chọn, beam search theo dõi **k đường đi có xác suất tích luỹ cao nhất** ở mỗi bước, cuối cùng chọn đường tốt nhất. Thường cho kết quả tốt hơn greedy, nhưng vẫn bị lặp.

### 6.3 Multinomial sampling

Lấy mẫu ngẫu nhiên theo đúng phân phối xác suất (token 37% được chọn với khả năng 37%). Nhược điểm: đôi khi chọn phải token rất khó xảy ra, thậm chí sai ngữ pháp.

### 6.4 Top-k sampling

![Top-k sampling: chỉ lấy mẫu trong k token tốt nhất](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/58-129m12s.jpg)

Giữ lại k token xác suất cao nhất, bỏ phần còn lại, rồi lấy mẫu trong k token đó. Nhược điểm: **k cố định**, không quan tâm hình dạng phân phối. Khi mô hình rất chắc chắn (một token 89%), top-k vẫn xét thêm các token kém; khi mô hình phân vân giữa nhiều token tốt, top-k lại cắt bớt.

### 6.5 Top-p sampling

![Top-p sampling: chọn tập token có xác suất tích luỹ vượt ngưỡng p](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/59-131m28s.jpg)

Chọn tập token nhỏ nhất có **xác suất tích luỹ vượt ngưỡng p**, rồi lấy mẫu trong tập đó. Với p = 0,88:

- "Thanks a ___": riêng "lot" đã 89%, nên chỉ xét một token.
- "How ___": cần bốn token (31% + 29% + 24% + 7%) mới vượt ngưỡng.

Top-p chính là top-k với k thay đổi linh hoạt theo hình dạng phân phối. **Đây là phương pháp được dùng phổ biến nhất trong LLM hiện nay.**

Với thư viện `transformers`, các bạn bật top-p trên cùng `model` và `model_inputs` ở phần 6.1 như sau:

```python
sample_output = model.generate(
    **model_inputs,
    max_new_tokens=40,
    do_sample=True,
    top_p=0.92,
    top_k=0
)

print("Output:\n" + 100 * '-')
print(tokenizer.decode(sample_output[0], skip_special_tokens=True))
```

- `do_sample=True` chuyển từ greedy sang lấy mẫu.
- `top_p=0.92` đặt ngưỡng xác suất tích luỹ.
- `top_k=0` tắt top-k để chỉ còn top-p quyết định.
- `max_new_tokens=40` giới hạn độ dài, tương ứng điều kiện dừng thứ hai ở trên.

Một lần chạy cho ra đoạn sau (mỗi lần chạy một khác):

```text
Output:
----------------------------------------------------------------------------------------------------
I enjoy walking with my cute dog [expletive deleted], saying, "I love walking with my baby dog" and having an empty apartment without dogs and other conveniences. A more positive influence to me and definitely have friends of
```

Kết quả không còn lặp, và mỗi lần chạy cho ra một đoạn khác. Nếu đoạn văn chưa hay, đó là do GPT-2 yếu, không phải do thuật toán.

### 6.6 Temperature và giá trị gợi ý

![Gợi ý temperature và top-p theo từng loại tác vụ](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/61-138m40s.jpg)

**Temperature** làm phân phối xác suất nhọn hơn hoặc phẳng hơn. Không có giá trị tối ưu chung, các bạn phải thử theo mô hình và tác vụ. Bảng sau là điểm xuất phát tốt:

| Tác vụ | Temperature | Top-p | Lý do |
|---|---|---|---|
| Sinh code | 0,2 | 0,1 | Cần đúng cú pháp, không cần mới lạ |
| Viết sáng tạo | 0,7 | 0,8 | Cần đa dạng, khám phá |
| Chatbot | 0,5 | 0,5 | Cân bằng mạch lạc và đa dạng |

---

## 7. Post-training, bước 1: Supervised Fine-Tuning (SFT)

```mermaid
flowchart TB
    P(["Post-training"]) --> S(["1. Supervised fine-tuning (SFT)"])
    P --> R(["2. Reinforcement learning (RL)"])
    R --> PPO(["PPO"])
    R --> GRPO(["GRPO"])
    R --> DPO(["DPO"])
```

Base model chỉ biết **viết tiếp** văn bản, không trả lời câu hỏi. Post-training điều chỉnh để mô hình trả lời câu hỏi, hữu ích và an toàn hơn. Có hai bước: **SFT** và **Reinforcement Learning** (với các thuật toán PPO, GRPO, DPO).

### 7.1 Base model chỉ viết tiếp

Dùng lại GPT-2 và đoạn code top-p ở phần 6.5, chỉ đổi câu đầu vào và thêm `temperature`:

```python
model_inputs = tokenizer('How is the weather?', return_tensors='pt').to(torch_device)

sample_output = model.generate(
    **model_inputs,
    max_new_tokens=40,
    do_sample=True,
    top_p=0.9,
    temperature=0.7,
    top_k=0
)

print("Output:\n" + 100 * '-')
print(tokenizer.decode(sample_output[0], skip_special_tokens=True))
```

Một lần chạy cho ra (mỗi lần chạy một khác):

```text
How is the weather? Weather is one of the most common problems for people who are tired and stressed...
```

![Llama 3.1 405B bản base chạy trên Hyperbolic](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/64-145m28s.jpg)

- GPT-2 không trả lời "How is the weather?" mà viết tiếp thành "Weather is one of the most common problems for people who are tired and stressed..."
- Với đầu vào "In quantum computing, we", GPT-2 viết tiếp "...can take an equation and generate an equation with the result that we can divide by the number of different elements in the equation." Câu này vô nghĩa, nhưng dùng đúng thuật ngữ của lĩnh vực: dù nhỏ, base model vẫn học được từ nào hay đi cùng từ nào.
- Llama 3.1 405B **base** viết tiếp mạch lạc và đúng chủ đề hơn nhiều (mô hình lớn có kiến thức ngầm tốt hơn), nhưng khi hỏi "What is the best way to learn machine learning?" nó vẫn chỉ viết tiếp ("originally appeared on Quora...") chứ không trả lời.

Nếu các bạn chạy một base model qua một dịch vụ như Hyperbolic, các bạn sẽ thấy đúng hành vi viết tiếp này.

### 7.2 Mục tiêu của SFT

```mermaid
flowchart TB
    subgraph S["1. SFT (Instruction fine-tuning) · Goal: Completion -> following instructions"]
        direction TB
        subgraph R1[" "]
            direction LR
            Q1(["I want to learn ML. what<br/>should I do?"]) --> BM["Base<br/>model"] --> A1(["Where should I begin? Is it even easy?<br/>I am not so confident."])
        end
        subgraph R2[" "]
            direction LR
            Q2(["I want to learn ML. what<br/>should I do?"]) --> SM["SFT<br/>model"] --> A2(["Take Andrew NG's course<br/>on Coursera."])
        end
        R1 -. "After the SFT stage" .-> R2
    end
```

SFT (còn gọi là instruction fine-tuning) chuyển mô hình từ **viết tiếp** sang **làm theo chỉ dẫn**. Hỏi "I want to learn ML, what should I do?": base model hỏi thêm ("Where should I begin? Is it even easy?"), còn SFT model trả lời ("Take Andrew Ng's course on Coursera.").

### 7.3 Dữ liệu demonstration

![Dữ liệu demonstration dạng cặp prompt và response](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/66-150m08s.jpg)

Dữ liệu có dạng cặp **(prompt, response)**, gọi là **demonstration data**, do chuyên gia soạn thủ công.

| | Dữ liệu pre-training | Dữ liệu demonstration |
|---|---|---|
| Kích thước | Cả Internet, hàng nghìn tỷ token | Khoảng 10.000 đến 100.000 cặp |
| Chất lượng | Thấp, nhiều nhiễu | Rất cao, chuyên gia chọn lọc |

![Bộ dữ liệu Alpaca](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/67-151m20s.jpg)

Các bộ dữ liệu tiêu biểu: InstructGPT (OpenAI, khoảng 14.500 cặp, không công khai), Alpaca (Stanford, 52.000), Dolly-15K (Databricks), FLAN 2022 (Google, khoảng 104.000).

![Bài báo InstructGPT của OpenAI](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/68-152m32s.jpg)

Bài báo "Training language models to follow instructions with human feedback" (OpenAI, 3/2022) áp dụng SFT rồi RL lên GPT-3. ChatGPT ra mắt vài tháng sau đó.

### 7.4 Huấn luyện SFT

```mermaid
flowchart LR
    subgraph S["Training · Training algorithm: Identical to pre-training"]
        direction LR
        BM["Base<br/>model"] --> TA{"Training<br/>Algorithm"} --> SM["SFT<br/>model"]
        DD(["demonstration data"]) --> TA
    end
```

Thuật toán **giống hệt pre-training**: cùng loss, cùng bộ tối ưu, vẫn là dự đoán token kế tiếp. Chỉ thay dữ liệu Internet bằng dữ liệu demonstration và tiếp tục huấn luyện từ base model. Kết quả là **SFT model**.

---

## 8. Post-training, bước 2: Reinforcement Learning và RLHF

### 8.1 Vấn đề còn lại sau SFT

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 600}}}%%
flowchart TB
    subgraph S["2. RL"]
        direction TB
        subgraph R1[" "]
            direction LR
            Q1(["I want to learn ML. what<br/>should I do?"]) --> L1["LLM"] --> A1["Take Andrew NG's course<br/>on Coursera."]
        end
        subgraph R2[" "]
            direction LR
            Q2(["I want to learn ML. what<br/>should I do?"]) --> L2["LLM"] --> A2["Start with a solid foundation in Python, linear algebra,<br/>probability, and statistics, then take a beginner-friendly<br/>ML course like Andrew Ng's on Coursera. Practice by<br/>building small projects and exploring real datasets."]
        end
        R1 ~~~ R2
    end
```

SFT model trả lời đúng ngữ cảnh, nhưng chưa chắc trả lời **tốt**. "Take Andrew Ng's course on Coursera" đúng, nhưng một câu trả lời chi tiết (nền tảng Python, đại số tuyến tính, xác suất, rồi khoá học, rồi làm dự án nhỏ) tốt hơn hẳn.

```mermaid
flowchart LR
    P["<b>Prompt</b><br/>What are some effective ways to<br/>reduce my stress?"]
    P --> R1["<b>Response 1</b><br/>Go skydiving for an adrenaline<br/>rush."]
    P --> R2["<b>Response 2</b><br/>Exercise regularly and maintain a<br/>healthy diet."]
    P --> R3["<b>Response 3</b><br/>Shame on you! Try meditation!!!"]
    P --> R4["<b>Response 4</b><br/>Ignore your problems and hope<br/>they go away."]
```

Với "What are some effective ways to reduce my stress?", mô hình có thể sinh ra câu không chính xác, câu tốt, câu bất lịch sự, hoặc câu vô ích. **Mục tiêu của RL là làm mô hình sinh ra phản hồi mà con người ưa thích hơn: đúng, chính xác, an toàn, hữu ích, lịch sự.**

### 8.2 Ý tưởng: cho mô hình luyện tập

```mermaid
---
title: Training algorithm
---
flowchart LR
    P(["prompt: what is 2+2?"]) --> M["SFT<br/>model"]
    M --> r1((" "))
    M --> r2((" "))
    M --> r3((" "))
    M --> r4((" "))
    M --> r5((" "))
    M --> r6((" "))
    M --> r7((" "))
    linkStyle 1,2,3,4,6 stroke:#d32f2f,stroke-width:2px
    linkStyle 5,7 stroke:#2e9e44,stroke-width:2px
    classDef red fill:#d32f2f,stroke:#d32f2f
    classDef green fill:#2e9e44,stroke:#2e9e44
    class r1,r2,r3,r4,r6 red
    class r5,r7 green
```

Cho SFT model sinh nhiều phản hồi cho cùng một prompt. Ta chỉ ra phản hồi nào tốt (xanh) và phản hồi nào kém (đỏ). Thuật toán cập nhật tham số để lần sau mô hình dễ sinh ra phản hồi giống loại tốt hơn.

```mermaid
flowchart TB
    subgraph S["How to determine which outputs are correct?"]
        direction LR
        V(["Verifiable"]) --> V1(["Math problems<br/>Coding"])
        U(["Unverifiable"]) --> U1(["Writing<br/>brainstorming<br/>..."])
    end
```

Câu hỏi then chốt là làm sao biết phản hồi nào tốt. Tác vụ chia hai nhóm:

- **Verifiable** (kiểm chứng được): toán, lập trình. Có đáp án đúng, hoặc chạy code là biết.
- **Unverifiable** (không kiểm chứng được): viết lách, brainstorm. Chủ quan và tương đối.

### 8.3 Tác vụ kiểm chứng được

```mermaid
flowchart LR
    subgraph S["Verifiable"]
        direction LR
        P(["prompt: what is 2+2?"]) --> M["SFT<br/>model"]
        M ==> V["Verify"]
        M ==> V
        M ==> V
        M ==> V
        V --- R(["Incorrect<br/>Incorrect<br/>Correct<br/>Incorrect"])
    end
```

```mermaid
flowchart LR
    subgraph S["Updating the model"]
        direction LR
        P(["prompt: what is 2+2?"]) --> M["SFT<br/>model"]
        M --> V["Verify"]
        M --> V
        M --> V
        M --> V
        V --- R(["Incorrect (0)<br/>Incorrect (0)<br/>Correct (1)<br/>Incorrect (0)"])
        R --> RL{"RL algorithm<br/>(PPO)"}
        RL -- "Update the model" --> M
    end
```

1. SFT model sinh nhiều phản hồi cho "what is 2+2?".
2. Một đoạn code tự động kiểm tra đáp án cuối, gán nhãn đúng (1) hoặc sai (0).
3. Thuật toán RL (PPO, gần đây là GRPO) cập nhật tham số để củng cố các phản hồi đúng.

### 8.4 Tác vụ không kiểm chứng được: RLHF

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 500}}}%%
flowchart TB
    subgraph S["Unverifiable"]
        direction LR
        P(["prompt: How should I learn ML?"]) --> M["SFT<br/>model"]
        M ==> q1(["?"])
        M ==> q2(["?"])
        M ==> q3(["?"])
        M ==> q4(["?"])
    end
    N["We need to score each response first -> Train a<br/>separate ML model to score each response."]
    F["RL on unverifiable tasks == Reinforcement learning from human feedback (RLHF)"]
    S ~~~ N ~~~ F
```

Không tự động gán nhãn được, nên phải huấn luyện một mô hình riêng để chấm điểm phản hồi. Đây là **RLHF — Reinforcement Learning from Human Feedback**, gồm hai bước.

**Bước 1: Huấn luyện reward model**

![Thu thập dữ liệu xếp hạng cho reward model](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/77-167m36s.jpg)

1. Thu thập các prompt.
2. SFT model sinh nhiều phản hồi cho mỗi prompt.
3. Người chấm (annotator) **xếp hạng** các phản hồi (ví dụ "Paris" > "It's in Europe" > "Eiffel Tower").
4. Từ xếp hạng, tạo các bộ ba (prompt, phản hồi thắng, phản hồi thua).

```mermaid
flowchart LR
    subgraph IO["input / output"]
        direction BT
        PR(["(Prompt, Response)"]) --> RM1["Reward<br/>model"] --> SC(["Score"])
    end
    subgraph OBJ["Objective: maximize (swin - slose)"]
        direction BT
        L["<b>Losing response</b><br/>Math is hard."] --> RM2["Reward<br/>model"]
        W["<b>Winning response</b><br/>Four."] --> RM2
        P["<b>Prompt</b><br/>What is 2+2?"] --> RM2
        RM2 --> SL(["S<sub>lose</sub>"])
        RM2 --> SW(["S<sub>win</sub>"])
        SL -.- ML(["Margin ranking loss"])
        SW -.- ML
    end
    IO ~~~ OBJ
```

Reward model nhận (prompt, response) và trả ra một điểm số. Huấn luyện bằng **margin ranking loss**: tối đa hoá hiệu `s_win − s_lose`, tức đẩy điểm phản hồi thắng lên và điểm phản hồi thua xuống. Sau khi huấn luyện, reward model là **người đại diện cho con người** trong việc chấm điểm.

**Bước 2: Tối ưu SFT model bằng RL**

```mermaid
flowchart LR
    subgraph S["2. Optimize the SFT model with RL"]
        direction LR
        P(["prompt: How should I learn ML?"]) --> M["SFT<br/>model"]
        M --> RM["Reward<br/>model"]
        M --> RM
        M --> RM
        M --> RM
        RM --- R(["Score: 0.26<br/>Score: 0.13<br/>Score: 0.86<br/>Score: 0.95"])
        R --> RL{"RL algorithm<br/>(PPO)"}
        RL -- "Update the model" --> M
    end
```

Giống hệt trường hợp kiểm chứng được, chỉ thay bộ kiểm tra tự động bằng reward model: SFT model sinh nhiều phản hồi, reward model chấm điểm, PPO cập nhật tham số để mô hình sinh ra phản hồi điểm cao hơn.

### 8.5 Kết quả: từ base model đến trợ lý

![Llama 3.1 405B bản đã post-train trả lời câu hỏi chi tiết](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/80-176m00s.jpg)

Cùng mô hình Llama 3.1 405B nhưng bản đã post-train: với "I want to learn ML. What should I do?" nó trả lời từng bước, chi tiết, có định dạng (danh sách, chữ đậm), thay vì viết tiếp như bản base.

### 8.6 Bảng tổng hợp các giai đoạn huấn luyện

![Tóm tắt các giai đoạn huấn luyện LLM](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/81-178m24s.jpg)

| | Pre-training | Supervised fine-tuning | Reward modeling | Reinforcement learning |
|---|---|---|---|---|
| Dữ liệu | Internet, hàng nghìn tỷ token, chất lượng thấp | Demonstration, 10–100 nghìn cặp, chất lượng cao | So sánh, 100 nghìn–1 triệu, do người chấm tạo | 10–100 nghìn prompt |
| Tài nguyên | Hàng nghìn GPU, hàng tháng | 1–100 GPU, vài ngày | 1–100 GPU, vài ngày | 1–100 GPU, vài ngày |
| Mục tiêu | Dự đoán token kế tiếp | Dự đoán token kế tiếp | Dự đoán điểm khớp với xếp hạng | Sinh token để tối đa hoá phần thưởng |
| Khởi tạo từ | — | Base model | SFT model | SFT model, dùng reward model |
| Kết quả | Base model | SFT model | Reward model | RL model (final) |
| Ví dụ | GPT, Llama, PaLM | Vicuna-13B | — | ChatGPT, Gemini |

---

## 9. Đánh giá LLM

```mermaid
flowchart TB
    E(["LLM Evaluation"]) --> OFF(["Offline evaluation"])
    E --> ON(["Online evaluation"])
    OFF --> T(["Traditional"])
    OFF --> TS(["Task-specific"])
    OFF --> H(["Human"])
    ON --> HF(["Human feedback"])
    ON --> CP(["Crowdsourcing platforms"])
```

Có hai nhóm cách đánh giá:

- **Offline** (trên dữ liệu đánh giá, trước khi triển khai): chỉ số truyền thống, theo tác vụ, con người chấm.
- **Online** (mô hình đang phục vụ người dùng): phản hồi người dùng, nền tảng crowdsourcing.

### 9.1 Offline — chỉ số truyền thống

![Perplexity: đo khả năng dự đoán chuỗi token có sẵn](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/83-180m48s.jpg)

**Perplexity** đo mô hình dự đoán chính xác đến đâu một chuỗi token có sẵn trong dữ liệu đánh giá: lấy xác suất của từng token đúng, lấy log, tính trung bình, đổi dấu rồi lấy luỹ thừa: `PPL = exp(−(1/N)·Σ log P(xᵢ | x₁…xᵢ₋₁))`. Perplexity càng thấp thì mô hình dự đoán chuỗi càng tốt. Chỉ số này giờ ít ý nghĩa, vì nó chỉ cho biết mô hình tái tạo được một chuỗi, còn điều ta muốn là mô hình trả lời đúng và hữu ích.

### 9.2 Offline — đánh giá theo tác vụ

![Đánh giá theo tác vụ bằng các benchmark](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/84-183m04s.jpg)

Dùng **benchmark** (bộ câu hỏi kèm đáp án đúng) cho từng lĩnh vực ta quan tâm. Đây là cách phổ biến nhất:

- **Suy luận thông thường**: "The trophy doesn't fit in the brown suitcase because it is too large. What is too large?" → the trophy. Benchmark: PIQA, SIQA, HellaSwag.
- **Kiến thức thế giới**: ai viết tác phẩm nào.
- **Đọc hiểu**.
- **Suy luận toán học**: tàu đi 60 dặm một giờ trong ba giờ thì đi được bao xa.
- **Sinh code**: viết hàm Python kiểm tra số nguyên tố.
- **Benchmark tổng hợp**.

### 9.3 Offline — con người chấm

Thuê chuyên gia đặt câu hỏi khó và chấm câu trả lời. Ưu điểm: con người hiểu và kiểm chứng tốt. Nhược điểm: có thể thiên lệch và chủ quan.

### 9.4 Online

![Nút phản hồi của người dùng trong giao diện chatbot](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/85-186m32s.jpg)

- **Human feedback**: nút thích hoặc không thích trong giao diện chatbot. Vừa là tín hiệu đánh giá, vừa có thể dùng để fine-tune hoặc RL tiếp.

![Bảng xếp hạng LMArena](tai-lieu/02-nen-tang-llm-tu-du-lieu-den-chatbot/slides/86-188m24s.jpg)

- **Crowdsourcing**: **LMArena** (đổi tên thành **Arena** từ tháng 1/2026, địa chỉ arena.ai) cho người dùng nhập prompt, xem phản hồi từ hai mô hình ẩn danh, rồi bình chọn câu tốt hơn. Phiếu bầu được dùng để xếp hạng các LLM. Bảng thay đổi liên tục vì mô hình mới thường tốt hơn.

---

## 10. Thiết kế hệ thống chatbot

```mermaid
---
title: Overall system design
---
flowchart TB
    TP(["Text prompt"]) --> SF["Safety<br/>Filtering"]
    SF --> SAFE{"Safe?"}
    SAFE -- "Yes" --> PE["Prompt<br/>Enhancer"]
    SAFE -- "No" --> RRG["Rejection Response<br/>Generator"]
    PE --> RG["Response<br/>Generator"]
    RG <-- "Top-p sampling" --> LLM(("Trained<br/>LLM"))
    RG --> RSE["Response<br/>Safety Evaluator"]
    RSE --> SR{"Safe<br/>response?"}
    SR -- "Yes" --> G2(["Generated response"])
    SR -- "No" --> RRG
    RRG --> G1(["Generated response"])
    G1 --> SM["Session<br/>Management"]
    G2 --> SM
    SM -- "Chat<br/>history" --> RG
```

LLM đã huấn luyện chỉ là một phần nhỏ của một dịch vụ như ChatGPT. Luồng xử lý một prompt:

1. **Safety filtering** (input guardrails): kiểm tra prompt có an toàn không. Nếu không, chuyển sang **Rejection response generator** (thường là mô hình nhỏ) để sinh câu từ chối.
2. **Prompt enhancer**: sửa lỗi chính tả, ngữ pháp, dấu câu, làm rõ chỗ mơ hồ. Kết hợp heuristic và mô hình ML.
3. **Response generator**: thuật toán decoding (top-p sampling) gọi LLM để sinh từng token.
4. **Response safety evaluator** (output guardrails): kiểm tra phản hồi có nguy hiểm, có hại, thiên lệch không. Nếu không an toàn, quay về sinh câu từ chối.
5. **Session management**: lưu **chat history** và nối toàn bộ tin nhắn trước đó vào prompt mới, nhờ vậy mô hình "nhớ" được cuộc trò chuyện và xử lý được câu hỏi nối tiếp.

Thực tế còn nhiều thành phần khác, và mỗi công ty thiết kế một kiểu. Nhưng khung này đủ để các bạn bắt đầu dựng chatbot của riêng mình ở các project tiếp theo.

---

## Lỗi thường gặp và mẹo

- **Dùng nhầm tokenizer.** Mỗi mô hình có tokenizer riêng, cùng một câu cho ra dãy ID khác nhau. Luôn lấy tokenizer đi kèm mô hình (ví dụ `tiktoken.encoding_for_model(...)`) thay vì tự chọn một encoding bất kỳ.
- **Chuỗi lạ tốn nhiều token.** Chuỗi ký tự vô nghĩa hoặc hiếm bị cắt thành nhiều mảnh nhỏ. Khi ước lượng chi phí hay độ dài ngữ cảnh, hãy kiểm tra số token thật bằng tiktokenizer hoặc tiktoken thay vì đếm từ.
- **Văn bản bị lặp khi sinh.** Đó là dấu hiệu các bạn đang dùng greedy hoặc beam search. Bật `do_sample=True` và dùng top-p.
- **Đừng trách thuật toán khi mô hình yếu.** Với GPT-2, top-p hết lặp nhưng văn vẫn chưa hay; chất lượng nội dung phụ thuộc vào mô hình, còn thuật toán decoding chỉ quyết định cách chọn token.
- **Không có temperature "chuẩn".** Bắt đầu từ bảng gợi ý ở phần 6.6 (code thấp, sáng tạo cao, chatbot ở giữa) rồi thử theo mô hình và tác vụ của các bạn.
- **Base model không trả lời câu hỏi.** Nếu các bạn gửi câu hỏi cho một base model và nhận về một đoạn viết tiếp, đó là hành vi đúng của nó. Muốn hỏi đáp, hãy dùng bản đã post-train (instruct/chat).
- **Đừng dựa vào perplexity để chọn mô hình cho sản phẩm.** Hãy dùng benchmark theo tác vụ các bạn quan tâm, và tham khảo LMArena cho chất lượng tổng thể.

## Câu hỏi thường gặp

**Vì sao không dùng word-level hay character-level tokenizer cho đơn giản?**
Word-level tạo vocabulary rất lớn (hàng trăm nghìn mục, nhiều từ rác từ Internet), tốn kém khi huấn luyện. Character-level thì vocabulary nhỏ nhưng dãy token quá dài, mô hình khó học quan hệ giữa các token. Subword cân bằng cả hai, nên mọi LLM hiện đại đều dùng nó.

**Một mô hình chỉ dự đoán token kế tiếp thì lấy đâu ra "kiến thức"?**
Để dự đoán tốt token kế tiếp trên toàn bộ dữ liệu Internet, mô hình buộc phải nắm được thống kê và quan hệ giữa các token ở mọi lĩnh vực. Kiến thức ngầm về thế giới là hệ quả của việc tối ưu mục tiêu đơn giản đó trên lượng dữ liệu khổng lồ.

**SFT khác gì pre-training về mặt thuật toán?**
Không khác: cùng loss, cùng bộ tối ưu, cùng mục tiêu dự đoán token kế tiếp. Khác biệt duy nhất là dữ liệu (cặp prompt, response chất lượng cao thay vì văn bản Internet) và điểm khởi đầu (tiếp tục từ base model).

**Đã có SFT rồi, sao còn cần RL?**
SFT dạy mô hình trả lời đúng ngữ cảnh, nhưng câu trả lời có thể đúng mà chưa tốt. RL cho mô hình luyện tập trên chính các phản hồi của nó và củng cố những phản hồi con người ưa thích hơn: chính xác, an toàn, hữu ích, lịch sự.

**Khi nào RL cần reward model, khi nào không?**
Với tác vụ kiểm chứng được (toán, code), một đoạn code tự động chấm đúng sai là đủ. Với tác vụ không kiểm chứng được (viết lách, brainstorm), phải huấn luyện reward model từ xếp hạng của con người, đó là RLHF.

**Chatbot "nhớ" cuộc trò chuyện bằng cách nào?**
Bản thân LLM không có bộ nhớ giữa các lần gọi. Thành phần session management lưu lịch sử chat và nối toàn bộ tin nhắn trước đó vào prompt mới, nên mô hình luôn thấy đủ ngữ cảnh để trả lời câu hỏi nối tiếp.

**Top-k và top-p khác nhau thế nào, nên chọn cái nào?**
Top-k luôn giữ đúng k token, bất kể mô hình chắc chắn hay phân vân. Top-p giữ số token vừa đủ để xác suất tích luỹ vượt ngưỡng p, nên tự co giãn theo phân phối. Top-p là lựa chọn mặc định phổ biến nhất hiện nay.

## Tài liệu đọc thêm

- Báo cáo AI Index của Stanford: `hai.stanford.edu/news/ai-index-state-ai-13-charts`
- Bài báo GPT-2: "Language Models are Unsupervised Multitask Learners"
- Bài báo Dolma (arXiv 2402.00159) và blog FineWeb của Hugging Face
- Hướng dẫn BPE trong LLM Course của Hugging Face (chương 6)
- "Attention Is All You Need" (arXiv 1706.03762) và "The Illustrated Transformer" của Jay Alammar
- Báo cáo kỹ thuật Llama 3 (arXiv 2407.21783)
- Hai bài hướng dẫn về chiến lược sinh văn bản của Hugging Face
- Bài báo InstructGPT (arXiv 2203.02155)

## Tóm tắt

1. **LLM** là mô hình hiểu và sinh văn bản, được xây qua hai giai đoạn: pre-training (đắt, lâu, cho ra base model) và post-training (rẻ, nhanh, cho ra final model).
2. **Dữ liệu**: crawl Internet (tự làm hoặc dùng Common Crawl), làm sạch qua pipeline nhiều bước lọc (FineWeb: 15 nghìn tỷ token), rồi tokenize.
3. **Tokenization**: LLM hiện đại dùng subword tokenizer, phổ biến nhất là BPE (gộp dần các cặp token xuất hiện nhiều nhất).
4. **Kiến trúc**: mạng nơ-ron là chuỗi phép biến đổi có tham số. Mọi LLM là decoder-only Transformer, thêm embedding layer ở đầu vào và linear layer ở đầu ra để cho ra xác suất token kế tiếp. Các mô hình khác nhau ở siêu tham số.
5. **Huấn luyện**: lặp lại hai bước tính cross-entropy loss và tối ưu tham số. Kết quả là mô hình dự đoán token kế tiếp, có kiến thức ngầm về thế giới. Khó ở khâu kỹ thuật, không khó ở lý thuyết.
6. **Sinh văn bản**: lặp việc chọn token cho đến khi gặp EOS hoặc hết độ dài. Top-p sampling là lựa chọn mặc định; chỉnh thêm temperature theo tác vụ.
7. **SFT**: cùng thuật toán với pre-training, đổi sang dữ liệu (prompt, response) chất lượng cao để mô hình biết trả lời câu hỏi.
8. **RL**: cho mô hình luyện tập, củng cố phản hồi tốt. Tác vụ kiểm chứng được thì chấm tự động; tác vụ không kiểm chứng được thì dùng RLHF (huấn luyện reward model từ xếp hạng của con người, rồi tối ưu bằng PPO).
9. **Đánh giá**: benchmark theo tác vụ là cách chính; perplexity ít ý nghĩa; online có phản hồi người dùng và LMArena.
10. **Hệ thống**: guardrails đầu vào, prompt enhancer, response generator, guardrails đầu ra, session management.

---

[← Bài trước](01-lo-trinh-hoc-ai-engineering.md) · [Mục lục](README.md) · [Bài tiếp →](03-tu-dung-llm-playground-voi-gpt2.md)
