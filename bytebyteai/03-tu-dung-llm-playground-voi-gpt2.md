# Bài 3: Tự dựng LLM Playground — từ tokenizer đến GPT-2

[← Bài trước](02-nen-tang-llm-tu-du-lieu-den-chatbot.md) · [Mục lục](README.md) · [Bài tiếp →](04-fine-tuning-prompt-engineering-va-rag.md)

Trong bài này, các bạn sẽ đi qua notebook `llm_playground.ipynb` của Project 1 từ đầu đến cuối: tự dựng ba loại tokenizer, tự viết một linear layer, mở GPT-2 ra xem bên trong, đọc xác suất token tiếp theo mà model dự đoán, rồi cho model sinh văn bản và dựng một giao diện playground nhỏ. Project này cố ý đi xuống mức thấp. Khi đã hiểu chắc LLM hoạt động thế nào ở bên trong, các project sau (RAG, agent, reasoning, đa phương thức) sẽ nhẹ hơn rất nhiều, vì chúng đều dùng LLM như một thành phần.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [Bước 1: Tokenizer word-level](#bước-1-tokenizer-word-level)
- [Bước 2: Tokenizer character-level](#bước-2-tokenizer-character-level)
- [Bước 3: Subword tokenizer BPE và tiktoken](#bước-3-subword-tokenizer-bpe-và-tiktoken)
- [Bước 4: Linear layer, viên gạch của mạng neural](#bước-4-linear-layer-viên-gạch-của-mạng-neural)
- [Bước 5: Mở GPT-2 ra xem bên trong](#bước-5-mở-gpt-2-ra-xem-bên-trong)
- [Bước 6: Đọc đầu ra của LLM với logits, softmax và top-k](#bước-6-đọc-đầu-ra-của-llm-với-logits-softmax-và-top-k)
- [Bước 7: Sinh văn bản với Hugging Face](#bước-7-sinh-văn-bản-với-hugging-face)
- [Bước 8: Completion model và instruction-tuned model](#bước-8-completion-model-và-instruction-tuned-model)
- [Bước 9: Dựng giao diện playground (tuỳ chọn)](#bước-9-dựng-giao-diện-playground-tuỳ-chọn)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Tóm tắt](#tóm-tắt)

---

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu tokenization: văn bản thô được chia thành chuỗi token rời rạc như thế nào, và vì sao LLM hiện đại dùng subword tokenizer.
- Nhìn được bên trong GPT-2 và nắm các thành phần của kiến trúc Transformer.
- Tải một LLM đã huấn luyện sẵn bằng Hugging Face và đọc được đầu ra của nó.
- Dùng các chiến lược decoding (greedy, top-k, top-p, temperature) để sinh văn bản.
- Phân biệt completion model với instruction-tuned model.

## Chuẩn bị

Các bạn có hai cách chạy notebook:

| Cách | Ưu điểm | Cần làm |
|---|---|---|
| Google Colab | Miễn phí, có GPU, không cần cài đặt | Bấm "Open in Colab", đổi runtime sang GPU, chạy từng cell |
| Máy cá nhân | Chủ động | Tạo môi trường Conda từ file yaml đi kèm, chọn kernel `llm_playground` trong Jupyter |

Ba thư viện chính:

- **torch** (PyTorch): framework dựng mạng neural. Linear layer, hàm loss, optimizer, quá trình huấn luyện đều có sẵn. Không ai thuộc hết PyTorch, các bạn chỉ cần nắm vài phần chính.
- **transformers** (Hugging Face): lớp trừu tượng để tải model và tokenizer đã huấn luyện sẵn.
- **tiktoken**: thư viện tokenizer của OpenAI.

Kiểm tra môi trường:

```python
import torch, transformers, tiktoken
print("torch", torch.__version__, "| transformers", transformers.__version__)
# torch 2.7.0 | transformers 4.52.0
```

---

## Bước 1: Tokenizer word-level

Tokenization là bước chuyển văn bản thô thành dãy số. Nó có hai pha: **xây dựng** (hay "huấn luyện") tokenizer từ dữ liệu, và **dùng** tokenizer đó lúc inference. Chúng ta bắt đầu với loại đơn giản nhất: word-level tokenizer tách câu theo khoảng trắng, mỗi từ là một token.

### Tạo vocabulary từ corpus

Corpus ở đây chỉ có 3 câu để dễ theo dõi. Trong thực tế, corpus là dữ liệu của cả Internet và vocabulary có hàng nghìn đến hàng trăm nghìn từ.

```python
corpus = [
    "The quick brown fox jumps over the lazy dog",
    "Tokenization converts text to numbers",
    "Large language models predict the next token",
]

PAD, UNK = "[PAD]", "[UNK]"

# Lấy các từ duy nhất. Viết thường hết để "The" và "the" là một token.
words = set()
for doc in corpus:
    words.update(doc.lower().split())

# Vocabulary = special tokens + các từ (sắp xếp để ID giống nhau mỗi lần chạy)
vocab = [PAD, UNK] + sorted(words)

# Hai từ điển hỗ trợ tra cứu hai chiều
word2id = {w: i for i, w in enumerate(vocab)}
id2word = {i: w for w, i in word2id.items()}

print(f"Vocabulary size: {len(vocab)} words")   # 21
print("First 15 vocab entries:", vocab[:15])
```

Kết quả: vocabulary có 21 phần tử (2 special token và 19 từ khác nhau).

> **Ý quan trọng nhất của phần tokenization:** tokenizer chỉ là cái vocabulary này thôi. Khi một công ty phát hành tokenizer, thứ họ phát hành về cơ bản là danh sách token. Vị trí của token trong danh sách chính là ID của nó. `word2id` và `id2word` chỉ là công cụ hỗ trợ tra cứu.

### Encode và decode

`encode` biến câu thành dãy ID, `decode` làm ngược lại.

```python
def encode(text):
    # Từ không có trong vocabulary được thay bằng [UNK]
    return [word2id.get(w, word2id[UNK]) for w in text.lower().split()]

def decode(ids):
    # Bỏ [PAD] khi ghép lại thành câu
    return " ".join(id2word[i] for i in ids if i != word2id[PAD])

# Demo
sample = "The brown unicorn jumps"
ids = encode(sample)
recovered = decode(ids)

print("\nInput text :", sample)
print("Token IDs  :", ids)
print("Decoded    :", recovered)   # "unicorn" không có trong corpus nên thành [UNK]
```

### Hai special token

- **`[UNK]` (unknown):** khi gặp từ chưa từng thấy (ví dụ "unicorn"), encode không bị lỗi mà thay bằng `[UNK]`. Nhưng nếu `[UNK]` xuất hiện quá nhiều thì model mất thông tin và không học được quy luật giữa các từ.
- **`[PAD]` (padding):** khi huấn luyện, chúng ta gửi một batch nhiều câu cùng lúc. Mạng neural cần input có kích thước cố định, nên câu ngắn được đệm thêm `[PAD]` cho bằng câu dài nhất. Model bỏ qua các token này khi học.

### Hạn chế của word-level

1. Vocabulary rất lớn: mỗi từ một ID, với dữ liệu nhiều ngôn ngữ có thể lên hàng trăm nghìn.
2. Lỗi out-of-vocabulary (OOV): từ mới hoặc từ viết sai đều thành `[UNK]`.

---

## Bước 2: Tokenizer character-level

Ở cực ngược lại, mỗi ký tự là một token. Cách làm giống hệt word-level, chỉ khác đơn vị tách.

```python
import string

letters = list(string.ascii_lowercase + string.ascii_uppercase + " ")
special = [PAD, UNK]
vocab = special + letters

char2id = {ch: idx for idx, ch in enumerate(vocab)}
id2char = {idx: ch for ch, idx in char2id.items()}
print(f"Vocabulary size: {len(vocab)}")   # 55

def encode(text):
    return [char2id.get(ch, char2id[UNK]) for ch in text]

def decode(ids):
    # Không có khoảng trắng để tách, nên ghép bằng chuỗi rỗng
    return "".join(id2char[i] for i in ids if i != char2id[PAD])

print(encode("Hi how are you?"))
# [35, 10, 54, 9, 16, 24, 54, 2, 19, 6, 54, 26, 16, 22, 1]
print(decode(encode("Hi how are you?")))   # Hi how are you[UNK]

# Demo
sample = "Hello"
ids = encode(sample)
recovered = decode(ids)

print("\nInput text :", sample)
print("Token IDs  :", ids)
print("Decoded    :", recovered)
```

Kết quả:

```text
Input text : Hello
Token IDs  : [35, 6, 13, 13, 16]
Decoded    : Hello
```

Những điểm cần để ý:

- Vocabulary gồm 52 chữ cái hoa và thường, dấu cách `" "` và 2 special token. Nếu quên thêm dấu cách, mọi khoảng trắng sẽ bị decode thành `[UNK]`.
- `decode` ghép bằng chuỗi rỗng `""` vì dấu cách đã là một token riêng.
- Dấu `?` không có trong vocabulary nên thành `[UNK]` (ID 1, phần tử cuối của dãy ID ở trên).
- ID đi theo thứ tự trong vocabulary: `[PAD]`=0, `[UNK]`=1, `a`–`z` là 2–27, `A`–`Z` là 28–53, dấu cách là 54. Vì vậy "H" có ID 35 và "e" có ID 6.

**Hạn chế:** chuỗi token rất dài, vì mỗi ký tự là một token. LLM phải học quy luật trên những chuỗi rất dài nên kém hiệu quả và khó học hơn. Trong thực tế, cả word-level và character-level đều không được dùng cho LLM hiện đại.

---

## Bước 3: Subword tokenizer BPE và tiktoken

Hầu hết LLM hiện đại dùng **subword tokenizer**, phổ biến nhất là **BPE (Byte-Pair Encoding)** và các biến thể của nó. Đây là điểm cân bằng giữa hai cách trên: vocabulary vừa phải, chuỗi không quá dài, và gần như không có `[UNK]`.

### Xem tokenizer thật tách câu thế nào

![Tiktokenizer tách "how are you?" thành 4 token](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/05-45m28s.jpg)

Nếu các bạn mở trang [tiktokenizer](https://tiktokenizer.vercel.app) và gõ thử vài câu, các bạn sẽ thấy cách các tokenizer của OpenAI tách:

- Từ phổ biến như "how", "are", "you" mỗi từ là một token.
- Từ viết sai như "howw" vẫn giữ được phần có nghĩa ("how") và tách phần thừa thành token riêng, thay vì biến cả từ thành `[UNK]`.
- "unbelievable" bị tách thành vài mảnh phổ biến hơn. Cách tách do dữ liệu và thuật toán quyết định, không phải do con người.

### Thuật toán BPE

1. Bắt đầu từ byte: mỗi ký tự là một token.
2. Đếm mọi cặp token đứng cạnh nhau trong corpus lớn.
3. Gộp cặp phổ biến nhất thành token mới.
4. Lặp lại bước 2 và 3 cho đến khi đạt kích thước vocabulary mong muốn (ví dụ 50K).

Đây là lý do các tokenizer có 50K, 100K hoặc 200K token: đó là kích thước vocabulary được chọn làm điểm dừng.

### Dùng tokenizer của GPT-2 qua Hugging Face

Các bạn không cần tự cài đặt BPE. Mỗi model mã nguồn mở trên Hugging Face đều đi kèm tokenizer đã dùng để huấn luyện nó.

```python
# 1. Tải tokenizer BPE đã huấn luyện sẵn (GPT-2 dùng BPE)
# Tham khảo: https://huggingface.co/docs/transformers/en/fast_tokenizers
from transformers import AutoTokenizer

bpe_tok = AutoTokenizer.from_pretrained("gpt2")
print(bpe_tok)

# 2. Encode / decode
def encode(text):
    return bpe_tok.encode(text)

def decode(ids):
    return bpe_tok.decode(ids)

# 3. Demo
sample = "Unbelievable tokenization powers! 🚀"
ids = encode(sample)
recovered = decode(ids)

print("\nInput text :", sample)
print("Token IDs  :", ids)
print("Tokens     :", bpe_tok.convert_ids_to_tokens(ids))
print("Decoded    :", recovered)
```

Dòng `print(bpe_tok)` in ra cấu hình của tokenizer GPT-2:

```text
GPT2TokenizerFast(name_or_path='gpt2', vocab_size=50257, model_max_length=1024, is_fast=True, padding_side='right', truncation_side='right', ...
    50256: AddedToken("<|endoftext|>", rstrip=False, lstrip=False, single_word=False, normalized=True, special=True),
```

- `vocab_size=50257`, `model_max_length=1024`: GPT-2 được huấn luyện trên chuỗi dài tối đa 1024 token.
- `padding_side='right'`: câu ngắn hơn được đệm `[PAD]` ở bên phải.
- Special token `<|endoftext|>` có ID 50256.

Phần demo in ra:

```text
Tokens     : ['Un', 'bel', 'iev', 'able', 'Ġtoken', 'ization', 'Ġpowers', '!', 'ĠðŁ', 'ļ', 'Ģ']
Decoded    : Unbelievable tokenization powers! 🚀
```

- Ký tự `Ġ` biểu diễn **dấu cách** đứng trước token. Tokenizer ánh xạ mỗi byte sang một ký tự Unicode in được, nên khoảng trắng được hiển thị thành `Ġ`.
- Emoji 🚀 (cùng dấu cách đứng trước) bị tách thành 3 token: `'ĠðŁ'`, `'ļ'`, `'Ģ'`. Mỗi token là một mảnh byte của emoji, nên nhìn không có nghĩa gì. Qua huấn luyện, model học được rằng tổ hợp ID đó mang nghĩa của emoji này. Khi decode, các mảnh byte được ghép lại thành 🚀 như cũ.
- Tokenizer mới hơn (`o200k_base`) tách khác: ví dụ "ievable" là một token thay vì hai ("iev" + "able").

### So sánh tokenizer cũ và mới bằng tiktoken

```python
# Dùng gpt2 và cl100k_base để encode và decode câu sau
# Tham khảo: https://github.com/openai/tiktoken
import tiktoken

sentence = "The 🌟 star-player scored 40 points!"

encodings = [
    ("gpt2", tiktoken.get_encoding("gpt2")),
    ("cl100k_base", tiktoken.get_encoding("cl100k_base")),
]
for name, enc in encodings:
    print(f"\n=== {name} ===")
    print("Vocabulary size:", enc.n_vocab)

    # Encode cùng một câu
    ids = enc.encode(sentence)
    tokens = [enc.decode([i]) for i in ids]   # decode từng ID một
    print(f"sentence splits into {len(ids)} tokens:")
    print(list(zip(tokens, ids)))
```

Dãy ID mà hai encoding trả về cho cùng câu trên:

```text
=== gpt2 ===
Vocabulary size: 50257
[464, 12520, 234, 253, 3491, 12, 7829, 7781, 2319, 2173, 0]

=== cl100k_base ===
Vocabulary size: 100277
[791, 11410, 234, 253, 6917, 43467, 16957, 220, 1272, 3585, 0]
```

Cả hai đều tách câu thành 11 token, nhưng phần lớn ID khác nhau. Cùng một câu, đổi tokenizer là đổi luôn dãy số mà model nhìn thấy.

| Encoding | Dùng cho | Vocabulary size |
|---|---|---|
| `gpt2` | GPT-2 | 50.257 |
| `cl100k_base` | GPT-4 | 100.277 |
| `o200k_base` | Các model OpenAI mới hơn | khoảng 200.000 |

### Tổng kết phần tokenization

- **Word-level:** đơn giản nhưng dễ vỡ (lỗi OOV).
- **Character-level:** bền nhưng chuỗi token dài.
- **BPE / Byte-level BPE:** điểm cân bằng, được hầu hết LLM dùng.
- **tiktoken:** cho thấy model thật tokenize bằng vocabulary subword huấn luyện sẵn như thế nào.

---

## Bước 4: Linear layer, viên gạch của mạng neural

Mọi mạng neural, kể cả Transformer, đều là một chuỗi các layer. Layer cơ bản nhất là linear layer: một ma trận trọng số cộng thêm bias.

![Linear layer: 4 input, nhiều output, mỗi cạnh là một trọng số](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/10-62m08s.jpg)

### Kích thước của một layer do đâu quyết định?

Kích thước ma trận trọng số do số input và số output quyết định. Người thiết kế tự chọn các con số này, nhưng phải **chốt trước** khi dựng mạng. Với LLM, hidden dimension là con số quan trọng nhất: embedding layer biến mỗi ID thành vector có độ dài đó, và mọi layer phía sau đều làm việc ở kích thước này. Nếu các bạn muốn xem ví dụ thật, hãy đọc `model.py` trong repo [openai/gpt-2](https://github.com/openai/gpt-2): `n_embd=768`, `n_head`, `n_layer` đều được chốt từ đầu.

![Linear layer chỉ là một biểu thức toán đi từ x đến y; mạng neural là một biểu thức rất dài](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/24-108m56s.jpg)

*Linear layer chỉ là một biểu thức toán từ x sang y. Cả mạng neural là một biểu thức rất dài ghép từ nhiều biểu thức như vậy.*

### Tự viết một linear layer

```python
import torch
import torch.nn as nn

class Linear(nn.Module):
    def __init__(self, in_features, out_features):
        super().__init__()
        # nn.Parameter đánh dấu đây là tham số sẽ được cập nhật khi huấn luyện
        self.weight = nn.Parameter(torch.randn(out_features, in_features))
        self.bias = nn.Parameter(torch.randn(out_features))

    def forward(self, x):
        # weight có shape (out, in), nên phải chuyển vị để nhân với x (…, in)
        return torch.matmul(x, self.weight.t()) + self.bias

linear = Linear(3, 4)
print(linear.weight)     # ma trận 4 x 3 khởi tạo ngẫu nhiên, mỗi lần chạy một khác
# tensor([[ 0.5303,  1.2929,  0.4406],
#         [ 1.2159,  2.6542,  1.3860],
#         [-0.3636, -0.1298,  0.3892],
#         [ 0.1088,  0.6094, -1.4700]])

x = torch.randn(1, 3)
print(linear(x).shape)   # torch.Size([1, 4])
```

- `nn.Parameter`: đánh dấu tensor là tham số, để optimizer cập nhật nó khi huấn luyện.
- `torch.randn`: khởi tạo trọng số ngẫu nhiên. Trong quá trình huấn luyện, các giá trị này được cập nhật dần.
- `forward`: thuật ngữ của PyTorch, mô tả cách biến đổi input thành output. Với linear layer, đó là phép nhân ma trận `x @ W.T + b`.
- Kết quả mong đợi: input 3 chiều đi qua `Linear(3, 4)` cho output shape `torch.Size([1, 4])`.

### Dùng nn.Linear

Trong thực tế các bạn không bao giờ cần tự viết, chỉ cần gọi `nn.Linear`:

```python
lin = nn.Linear(3, 2)
x = torch.tensor([1.0, -1.0, 0.5])
print("Input  :", x)
print("Weights:", lin.weight)
print("Bias   :", lin.bias)
print("Output :", lin(x))
```

---

## Bước 5: Mở GPT-2 ra xem bên trong

### Tải model và in cấu trúc

```python
import torch
from transformers import GPT2LMHeadModel

# GPT-2 nhỏ nhất: 124 triệu tham số, 12 block
gpt2 = GPT2LMHeadModel.from_pretrained("gpt2")
print(gpt2)            # toàn bộ cấu trúc
print(gpt2.config)     # cấu hình lúc huấn luyện: activation, dropout, vocab_size...

block = gpt2.transformer.h[0]   # block Transformer đầu tiên
for name, module in block.named_children():
    print(name, module.__class__.__name__)
# ln_1 LayerNorm
# attn GPT2Attention
# ln_2 LayerNorm
# mlp  GPT2MLP
```

Trong cấu trúc của GPT-2, các bạn sẽ thấy:

- `wte`: word token embedding, biến ID thành vector.
- `wpe`: word position embedding, mã hoá vị trí.
- `h`: danh sách 12 block. Mỗi block gồm LayerNorm, Attention, LayerNorm, MLP. GPT-2 là model **decoder-only**.

### Cho dữ liệu đi qua một block

```python
seq_len = 8
# ID ngẫu nhiên, nhưng phải nằm trong khoảng [0, vocab_size)
dummy_tokens = torch.randint(0, gpt2.config.vocab_size, (1, seq_len))
print(dummy_tokens)
# tensor([[28522, 13031, 43549, 42227, 49279, 41294,  8107, 20048]])  (mỗi lần chạy một khác)

with torch.no_grad():
    # Embedding của token + embedding của vị trí, giống cách GPT-2 làm
    hidden = gpt2.transformer.wte(dummy_tokens) + gpt2.transformer.wpe(torch.arange(seq_len))
    out = block(hidden)
    if isinstance(out, tuple):   # một số phiên bản transformers trả về tuple
        out = out[0]

print("Output shape:", out.shape)   # (1, 8, 768) = (batch, seq_len, hidden_size)
```

Shape `(1, 8, 768)` gồm: 1 ví dụ, 8 token, mỗi token là vector 768 chiều (hidden dimension của GPT-2). Block Transformer giữ nguyên kích thước, chỉ biến đổi nội dung của vector. Đó là lý do có thể xếp chồng 12 block (hay 96 block ở model lớn) lên nhau.

### Bức tranh toàn cảnh của Transformer decoder-only

```mermaid
flowchart BT
    IN["Hi how are"] --> TOK["Tokenization"]
    TOK --> EMB["Embedding layer"]
    EMB --> INSEQ[/"Input sequence"/]
    subgraph STACK[" "]
        direction BT
        subgraph B1["Transformer block 1"]
            direction BT
            A1["Multi-head Attention"] ~~~ F1["Feed Forward"]
        end
        subgraph BN["Transformer block N"]
            direction BT
            AN["Multi-head Attention"] ~~~ FN["Feed Forward"]
        end
        B1 -.- BN
    end
    INSEQ --> B1
    BN --> OUTSEQ[/"Output sequence"/]
    OUTSEQ --> LIN["Linear"]
    LIN --> P(["next token probabilities"])
    NOTE(["map back to vocabulary"]) -.-> LIN
```

*Luồng dữ liệu: văn bản → tokenizer → embedding → N block Transformer → linear layer cuối → xác suất của token tiếp theo.*

![Bảng các thành phần của Transformer](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/15-158m00s.jpg)

| Thành phần | Làm gì | Vì sao cần |
|---|---|---|
| Token → Embedding | Đổi ID thành vector | Cho model một "tay cầm" dạng số trên mỗi từ |
| Positional Encoding | Thêm thông tin "tôi đang ở vị trí nào" | Trật tự từ có ý nghĩa trong ngôn ngữ |
| Multi-Head Self-Attention | Mỗi token hỏi "nên nhìn vào token nào khác?" | Liên kết các từ trong câu |
| Feed-Forward Network | Hai linear layer chồng nhau, có hàm phi tuyến ở giữa | Trộn thông tin và tăng độ sâu |
| LayerNorm & Residual | Ổn định huấn luyện, giúp gradient lan truyền | Giữ cho mạng rất sâu vẫn huấn luyện được |

---

## Bước 6: Đọc đầu ra của LLM với logits, softmax và top-k

Khi đưa một chuỗi token qua LLM, các bạn nhận về tensor **logits** có shape `(batch_size, seq_len, vocab_size)`. Áp dụng `softmax` lên chiều cuối sẽ biến logits thành xác suất trên toàn bộ vocabulary.

```python
import torch.nn.functional as F
from transformers import GPT2TokenizerFast

tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")

# Tokenize câu đầu vào
text = "Hello my name"
input_ids = tokenizer(text, return_tensors="pt").input_ids   # shape (1, seq_len)

# Đưa dãy ID vào GPT-2 để lấy logits
with torch.no_grad():                    # đang inference, không cần tính gradient
    logits = gpt2(input_ids).logits
print("Logits shape :", logits.shape)    # torch.Size([1, 3, 50257])

# Chỉ lấy vector của token cuối cùng, rồi softmax để ra xác suất
probs = F.softmax(logits[0, -1], dim=-1)   # (vocab_size,)
topk = torch.topk(probs, 5)

print("Top-5 predictions for the next token:")
for idx, p in zip(topk.indices.tolist(), topk.values.tolist()):
    print(f"{tokenizer.decode([idx])!r:12} {p:.2%}")
```

- Trong shape `(1, 3, 50257)`: `1` là số ví dụ, `3` là số token của "Hello my name", `50257` là kích thước vocabulary.
- Model trả về logits cho mọi vị trí, nhưng để đoán token tiếp theo thì chỉ cần vị trí cuối (`logits[0, -1]`).
- `torch.no_grad()`: đang inference nên không cần tính gradient, tiết kiệm bộ nhớ.
- Kết quả mong đợi: với "Hello my name", GPT-2 đoán token tiếp theo là **" is"** với xác suất khoảng **77%**. Nếu input chỉ là "Hello" thì model kém chắc chắn hơn nhiều.

> **Điều cần nhớ:** language model không có gì bí ẩn. Nó là một tổ hợp khổng lồ của những layer nhỏ, dễ hiểu, được huấn luyện để đoán token tiếp theo trong một chuỗi token.

---

## Bước 7: Sinh văn bản với Hugging Face

Ở bước 6, chúng ta tự lấy logits, softmax và top-k để đoán **một** token. Sinh văn bản là lặp lại việc đó: chọn một token, nối vào input, đoán tiếp. Hugging Face gói tất cả vào hàm `generate`, chúng ta chỉ cần truyền tham số.

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

MODELS = {"gpt2": "gpt2"}
tokenizers, models = {}, {}
device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")

for key, mid in MODELS.items():
    tok = AutoTokenizer.from_pretrained(mid)
    mdl = AutoModelForCausalLM.from_pretrained(mid).eval().to(device)
    if tok.pad_token is None:          # GPT-2 không có pad token, dùng tạm EOS
        tok.pad_token = tok.eos_token
    mdl.config.pad_token_id = tok.pad_token_id
    tokenizers[key], models[key] = tok, mdl
    print(f"Loaded {mid} as {key}")   # Loaded gpt2 as gpt2

def generate(model_key, prompt, strategy="greedy", max_new_tokens=100):
    tok, mdl = tokenizers[model_key], models[model_key]
    enc = tok(prompt, return_tensors="pt").to(mdl.device)
    gen_args = dict(**enc, max_new_tokens=max_new_tokens, pad_token_id=tok.pad_token_id)
    if strategy == "greedy":
        gen_args["do_sample"] = False
    elif strategy == "top_k":
        gen_args.update(dict(do_sample=True, top_k=50, temperature=0.9))
    elif strategy == "top_p":
        gen_args.update(dict(do_sample=True, top_p=0.9, temperature=0.9))
    out = mdl.generate(**gen_args)
    return tok.decode(out[0], skip_special_tokens=True)

tests = ["Once upon a time", "What is 2+2?", "Suggest a party theme."]
for prompt in tests:
    print(f"== GPT-2 | greedy ==\n{generate('gpt2', prompt, 'greedy', 80)}\n")
```

Các dòng quan trọng:

- `MODELS`: từ điển key → tên model trên Hugging Face. Model và tokenizer luôn được tải theo cặp.
- `device`: dùng `cuda` nếu có GPU NVIDIA, `mps` nếu là Mac Apple Silicon, còn lại dùng `cpu`. Notebook gốc dùng `cuda`, nếu không có thì `cpu`. Khi demo trên Mac, giảng viên đổi sang `mps`. Code ở trên gộp cả ba lựa chọn.
- `tok.pad_token = tok.eos_token`: GPT-2 không có pad token riêng nên dùng tạm token kết thúc.
- `strategy` quyết định cách chọn token ở mỗi bước:
  - **Greedy** (`do_sample=False`): luôn chọn token có xác suất cao nhất, cho kết quả cố định.
  - **Top-k:** lấy mẫu ngẫu nhiên trong k token xác suất cao nhất.
  - **Top-p (nucleus):** lấy mẫu trong nhóm token nhỏ nhất có tổng xác suất vượt p.
  - **Temperature:** cao thì phân phối "phẳng" hơn, kết quả sáng tạo hơn; thấp thì ổn định, dễ đoán.
- Danh sách tham số đầy đủ có trong tài liệu [Text generation của Hugging Face](https://huggingface.co/docs/transformers/main_classes/text_generation).

Kết quả mong đợi: GPT-2 chỉ **viết tiếp** câu, ví dụ "Once upon a time, the world was a place of great beauty and great danger…".

**Tự thử:** sửa danh sách `tests`, đổi chiến lược (`greedy`, `top_k`, `top_p`; muốn thử beam search thì tự thêm một nhánh `elif strategy == "beam": gen_args.update(dict(do_sample=False, num_beams=5))`), chỉnh temperature trong khoảng 0.2–2.0 và các ngưỡng k, p. Mình đặc biệt khuyên các bạn so sánh cùng một prompt với `greedy` và `top_p` (0.9).

### Chọn chiến lược decoding và tham số

![Khoảng temperature và top-p gợi ý theo từng loại tác vụ](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/30-132m40s.jpg)

- **Đừng dùng greedy trong production:** nó dễ bị lặp vòng.
- **Top-p** là lựa chọn tốt nhất hiện nay. Ngoài ra còn speculative decoding, nhưng đó là kỹ thuật tăng tốc inference (model nhỏ đoán trước, model lớn kiểm tra), không phải một cách chọn token khác.
- Không có con số đúng cho mọi trường hợp. Muốn sáng tạo thì tăng temperature, muốn ổn định thì giảm. Ví dụ, tạo dataset hoặc viết caption cho ảnh nên dùng temperature thấp.

| Tác vụ | Temperature | Top-p | Ghi chú |
|---|---|---|---|
| Sinh code | 0.2 | 0.1 | Bám quy ước, ổn định, đúng cú pháp |
| Viết sáng tạo | 0.7 | 0.8 | Đa dạng, khám phá hơn |
| Chatbot | 0.5 | 0.5 | Cân bằng giữa mạch lạc và đa dạng |

Nếu có hệ thống đánh giá (ground truth, LLM-as-a-judge), hãy thử nhiều cặp giá trị và chọn cặp cho điểm cao nhất. Nếu không có, các bạn có thể nhìn kết quả bằng mắt rồi chọn.

---

## Bước 8: Completion model và instruction-tuned model

GPT-2 chỉ viết tiếp văn bản. Nó không trò chuyện và không làm theo yêu cầu. **Instruction-tuned LLM** (ví dụ Qwen-Chat) trải qua thêm giai đoạn **post-training** sau khi có base model, nên chúng:

- Đọc cả prompt như một **yêu cầu**, chứ không chỉ là văn bản để bắt chước.
- Giữ **chế độ hội thoại**: trả lời câu hỏi, làm theo các bước, hỏi lại khi chưa rõ.
- **Từ chối** hoặc trả lời an toàn khi yêu cầu không phù hợp.
- Giữ một **persona** nhất quán (ví dụ "Assistant") thay vì trôi sang viết tiếp truyện.

Notebook gốc so sánh GPT-2 với Qwen1.5-1.8B-Chat (tiêu đề notebook ghi "Qwen1.5-8B", nhưng dòng Qwen1.5 không có cỡ 8B; cỡ gần nhất là 1,8 tỷ tham số). Model này chạy được trên Colab có GPU, nhưng quá nặng với laptop thông thường. Nếu chạy trên máy cá nhân, các bạn có thể dùng hai model nhỏ: **Qwen3-0.6B** và **Gemma-3-270M** (Google). Code giống hệt bước 7, chỉ thêm model vào `MODELS` (ví dụ một mục với key `"qwen"`), rồi chạy:

```python
tests = [("Once upon a time", "greedy"), ("What is 2+2?", "top_k"), ("Suggest a party theme.", "top_p")]
for prompt, strategy in tests:
    for key in ["qwen"]:
        print(f"\n== {key.upper()} | {strategy} ==")
        print(generate(key, prompt, strategy, 80))
```

Kết quả khi chạy với Qwen3-0.6B (cắt bớt):

```text
The following generation flags are not valid and may be ignored: ['temperature', 'top_p', 'top_k']. Set `TRANSFORMERS_VERBOSITY=info` for more details.

== QWEN | greedy ==
Once upon a time, there were 3000 people in a town. The number of people who are in the town is 3000. The number of people who are in the town is 3000. The ...

== QWEN | top_k ==
What is 2+2? What is 2+2?

**Solve this puzzle!**

2 + 2 = ?

**What is 2 + 2 + 2?**

**Solve this puzzle!**

2 + 2 + 2 = ?
```

Dòng cảnh báo đầu tiên đến từ lượt greedy: model có sẵn cấu hình sampling mặc định (`temperature`, `top_p`, `top_k`), nhưng greedy không lấy mẫu nên các tham số này bị bỏ qua. Có thể mặc kệ cảnh báo này.

Nhận xét:

- Văn bản mạch lạc hơn GPT-2 rõ rệt.
- Nhưng hàm `generate()` đưa prompt thô vào model mà không bọc bằng chat template, nên model vẫn viết tiếp chứ không trả lời. Với greedy, model lặp lại "The number of people who are in the town is 3000…". Với "What is 2+2?", model tự viết thêm các câu đố "Solve this puzzle!".
- Muốn thấy model trả lời đúng kiểu chat, hãy dùng bản đã post-train và bọc prompt bằng `tok.apply_chat_template(...)`. Cách đặt tên mỗi họ một khác: có họ gắn hậu tố `Instruct`, `Chat` hoặc `-it` cho bản chat, có họ (như Qwen3) để bản chat không hậu tố và gắn `-Base` cho bản base; hãy đọc model card.

---

## Bước 9: Dựng giao diện playground (tuỳ chọn)

Bước cuối dựng một giao diện đơn giản bằng `ipywidgets`: ô nhập prompt, chọn model, chọn chiến lược, thanh trượt temperature và nút Generate. Đây không phải trọng tâm của khoá, chỉ để các bạn cảm nhận một playground trông như thế nào và tự chơi với các tham số.

```python
import ipywidgets as widgets
from IPython.display import display, Markdown

prompt_box = widgets.Textarea(value="Tell me a joke", description="Prompt:")
model_dropdown = widgets.Dropdown(options=["gpt2", "google/gemma-3-270m"], description="Model:")
strategy_dropdown = widgets.Dropdown(options=["Greedy", "Top-k", "Top-p"], description="Strategy:")
temperature_slider = widgets.FloatSlider(value=1.0, min=0.1, max=2.0, step=0.1, description="Temp:")
generate_button = widgets.Button(description="Generate", button_style="primary")
output_area = widgets.Output()

def on_generate(_):
    with output_area:
        output_area.clear_output()
        try:
            # generate_playground: giống generate() ở phần 7 nhưng nhận thêm temperature
            result = generate_playground(
                model_dropdown.value,
                prompt_box.value,
                strategy_dropdown.value,
                temperature_slider.value,
            )
            display(Markdown(f"**Output:**\n\n{result}"))
        except Exception as e:
            print("Error:", e)

generate_button.on_click(on_generate)

ui = widgets.VBox([
    prompt_box,
    widgets.HBox([model_dropdown, strategy_dropdown, temperature_slider]),
    generate_button,
    output_area,
])
display(ui)
```

- `generate_playground` là biến thể của `generate()` ở bước 7, nhận thêm tham số temperature.
- `on_click` gắn hàm `on_generate` vào nút; kết quả hiển thị dạng Markdown trong `output_area`.

![GPT-2 bị lặp vòng khi được yêu cầu "Tell me a joke"](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/20-90m40s.jpg)

![Kết quả của Gemma-3-270M ở temperature 1.9](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/21-92m08s.jpg)

Những gì các bạn sẽ quan sát được:

- **GPT-2 + greedy** dễ bị **kẹt trong vòng lặp**: "I'm not sure if you're aware of it." lặp đi lặp lại. Đây là lỗi điển hình của greedy decoding. Đổi sang top-k thì đỡ lặp.
- **Gemma-3-270M** cho câu có nghĩa hơn, nhưng vẫn chỉ viết tiếp vì không phải bản chat.
- **Temperature thấp:** kết quả ổn định, dễ đoán. **Temperature cao:** sáng tạo hơn, nhưng quá cao (ví dụ 1.9) thì câu không còn nghĩa.

---

## Lỗi thường gặp và mẹo

- **Quên dấu cách trong vocabulary character-level:** nếu vocabulary chỉ có 52 chữ cái và 2 special token (tổng 54), mọi khoảng trắng trong "Hi how are you" sẽ bị decode thành `[UNK]`. Thêm `" "` vào vocabulary là hết lỗi.
- **Tên thuộc tính không khớp trong class `Linear`:** đặt `self.weights` trong `__init__` nhưng gọi `self.weight` trong `forward` sẽ gây lỗi `has no attribute`. Hai chỗ phải cùng tên.
- **ID ngẫu nhiên ngoài vocabulary:** khi tạo token giả để thử model, ID phải nằm trong `[0, vocab_size)`, nếu không embedding layer sẽ báo lỗi.
- **Block trả về tuple:** một số phiên bản `transformers` trả về tuple thay vì tensor; lấy phần tử `[0]` như trong code bước 5.
- **Thiếu pad token:** GPT-2 không có pad token; gán `tok.pad_token = tok.eos_token` trước khi sinh văn bản.
- **Model quá nặng cho máy:** model cỡ gần 2 tỷ tham số (như Qwen1.5-1.8B-Chat) nên chạy trên GPU; trên laptop hãy dùng model nhỏ như Qwen3-0.6B hoặc Gemma-3-270M, hoặc chạy trên Colab.
- **Model nhỏ không trả lời câu hỏi:** nếu model chỉ viết tiếp, kiểm tra xem đó có phải bản `Instruct`/`Chat` không.
- **Model và tokenizer phải đi theo cặp:** luôn tải tokenizer cùng tên với model.

---

## Câu hỏi thường gặp

### Embedding layer để làm gì khi đã có ID dạng số?

ID chỉ là vị trí trong vocabulary nên **không mang nghĩa**: "hi" có thể là 10, "hello" có thể là 2000, dù hai từ gần nghĩa. Embedding layer là một **bảng tra cứu** (không phải tìm kiếm tương đồng): hàng i chứa vector của token có ID i. Các vector này là tham số và được cập nhật khi huấn luyện, nên dần dần những từ gần nghĩa sẽ có vector nằm gần nhau. Nhờ vậy, thay "hi" bằng "hello" thì output gần như không đổi.

*Lưu ý:* embedding **layer** (một phần của LLM, huấn luyện cùng Transformer) khác với embedding **model** (một model riêng chuyên biến câu thành vector, các bạn sẽ dùng trong RAG ở Project 2).

### LLM gồm những phần nào? Parameter khác hyperparameter thế nào?

- Cốt lõi của LLM là **Transformer**: embedding layer, các block Transformer và linear layer cuối, tức là mọi phần có tham số. Tokenizer thường không được tính là một phần của model.
- **Parameter:** được học trong quá trình huấn luyện, không chỉnh tay.
- **Hyperparameter:** đặt cố định từ đầu (hidden dimension, số block, số head…) và không đổi trong suốt quá trình huấn luyện.

### Multi-head attention hoạt động thế nào? Chọn bao nhiêu head, bao nhiêu block?

![Bảng siêu tham số của các model GPT-3 (paper 2005.14165)](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/26-112m56s.jpg)

- Không cần làm gì đặc biệt khi huấn luyện: tham số attention được cập nhật cùng vòng lặp huấn luyện như mọi tham số khác.
- Multi-head nghĩa là thực hiện nhiều phép attention song song. Người ta **hy vọng** mỗi head tập trung vào một khía cạnh khác nhau, nhưng không ai biết chính xác head nào làm gì, kể cả sau khi huấn luyện xong.
- Số head, số block (layer) và hidden dimension đều là **hyperparameter**. Muốn model mạnh hơn thì tăng tất cả, và chi phí cũng tăng theo. Ví dụ GPT-3 Small có 12 layer và 12 head, GPT-3 175B có 96 layer và 96 head. Mỗi kích thước được huấn luyện riêng. Backpropagation đi qua toàn bộ block về đến embedding.

### Trọng số Q, K, V của attention được tính ra thế nào?

Giống mọi tham số khác: ban đầu là số ngẫu nhiên. Mỗi bước huấn luyện, loss được lan truyền ngược để tính gradient, rồi từng tham số được chỉnh một chút để lần sau đoán chính xác hơn. Không thể diễn giải chính xác mỗi ma trận học được điều gì.

### Huấn luyện (pre-training, fine-tuning) trông như thế nào trong code?

Ở dạng pseudocode:

```python
# Cần có: tokenizer, dữ liệu Internet, model

# Huấn luyện
ids = tokenizer(internet_data)        # dãy ID dài khoảng 15 nghìn tỷ
for batch_ids in ids:                 # mỗi lần lấy một đoạn, ví dụ 1000 ID: [1, 4, 5, 3, ...]
    out = model(batch_ids)
    loss = loss_fn(out, gt)           # gt: token đúng tiếp theo (ground truth)
    loss.backward()                   # tính gradient cho mọi tham số
    optimizer.step()                  # cập nhật tham số

# Ví dụ một batch: các câu không cần liên quan đến nhau
[
    "hi how are",
    "today's podcast is about",
    "let me share the cooking ...",
]
```

- Về ý tưởng chỉ có vậy. Cái khó nằm ở **quy mô**: tránh bug, huấn luyện phân tán, độ chính xác số (precision)…
- **Pre-training và SFT dùng đúng vòng lặp này**, chỉ khác dữ liệu huấn luyện.
- **Batch:** gửi nhiều ví dụ cùng lúc (ví dụ "hi how are", "today's podcast is about", "let me share the cooking…") để huấn luyện nhanh và hội tụ nhanh hơn. Các ví dụ trong batch **không cần liên quan đến nhau**. Mỗi câu được xử lý độc lập, attention chỉ diễn ra bên trong từng câu, sau đó gradient của cả batch được cộng dồn hoặc lấy trung bình để cập nhật tham số.

### Vocabulary chỉ 50K–200K token, sao dữ liệu huấn luyện lại có 15 nghìn tỷ token?

```mermaid
flowchart TB
    DS["<b>Datasets:</b><br/>C4<br/>Dolma<br/>RefinedWeb<br/>FineWeb"]
    subgraph PIPE["The FineWeb pipeline"]
        direction LR
        U["URL Filtering"] --> TE["Text Extraction"] --> LF["Language Filtering"] --> GF["Gopher Filtering"]
        GF --> MH["MinHash dedup"] --> C4["C4 Filters"] --> CF["Custom Filters"] --> PII["PII Removal"]
    end
    FW["<b>FineWeb</b><br/>- 44 TB disk space<br/>- 15 trillion tokens"]
    DS ~~~ PIPE
    PIPE ~~~ FW
```

Hai con số này khác nhau về bản chất:

- **Vocabulary** (50K, 100K, 200K) là số **token khác nhau** mà tokenizer biết.
- **15 nghìn tỷ token** là **độ dài** của toàn bộ dữ liệu sau khi tokenize. Ví dụ FineWeb chiếm 44 TB đĩa và cho ra khoảng 15 nghìn tỷ token. Cùng một token xuất hiện lặp lại rất nhiều lần. Mỗi token vẫn chỉ là một số trong khoảng `[0, vocab_size)`.

### Dữ liệu huấn luyện hàng chục TB được lưu ở đâu?

Dữ liệu được chia nhỏ (shard), lưu bằng định dạng hiệu quả như Parquet trên S3 hoặc kho lưu trữ tương tự. Các công ty có cả đội 10–20 người chỉ để làm **data pipeline**: đọc file, chuẩn bị sẵn batch tiếp theo, để GPU không phải chờ dữ liệu.

### Có nên tự huấn luyện hoặc mở rộng tokenizer cho domain riêng?

Thường là không. Tokenizer là phần "nhàm chán" nhất, ít công ty đầu tư vào nó. Mình khuyên các bạn bắt đầu từ tokenizer mới nhất của OpenAI (khoảng 200K token), vậy là đủ cho hầu hết trường hợp. Chỉ khi domain thật sự đặc thù (ví dụ một "ngôn ngữ" chưa có trên Internet) mới cần thêm token mới rồi huấn luyện tiếp model. Ví dụ: Google đưa **semantic ID** của video vào vocabulary của LLM và huấn luyện tiếp để gợi ý video tốt hơn.

"Huấn luyện tokenizer" chỉ có nghĩa là duyệt corpus để tạo ra vocabulary.

### Đổi model có phải đổi tokenizer không?

Có. Mỗi model gắn với đúng tokenizer đã dùng khi huấn luyện nó. Cùng một câu, tokenizer khác sẽ cho dãy ID khác, và model sẽ đoán sai. Vì vậy trong code, model và tokenizer luôn được tải theo cặp. Embedding layer cũng cố định theo tokenizer đó.

### Ảnh và video được tokenize thế nào?

![Paper VQ-VAE: biến ảnh thành dãy ID rời rạc](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/29-125m28s.jpg)

Quy trình vẫn y hệt, chỉ thay tokenizer: một tokenizer khác biến pixel thành dãy ID. Từ đó trở đi, việc huấn luyện giống hệt language model. Tài liệu đọc thêm: paper ViT và VQ-VAE.

### Model nào tốt cho dữ liệu đa phương thức (ảnh, video)?

![LM Arena: bảng xếp hạng Vision Arena](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/27-100m40s.jpg)

Đó là các vision language model, được huấn luyện trên cả token văn bản lẫn token hình ảnh. Ví dụ **Qwen3-VL** (mã nguồn mở, phát hành tháng 9/2025). Xem bảng xếp hạng **Vision** trên [Arena](https://arena.ai) (tên cũ: LM Arena) để so sánh model mở và model đóng.

### Hallucination xảy ra vì sao? Có cách nào giảm?

![Bài "Why language models hallucinate" của OpenAI](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/28-122m00s.jpg)

Theo bài nghiên cứu [Why language models hallucinate](https://openai.com/index/why-language-models-hallucinate/) của OpenAI: cách **đánh giá** hiện tại thưởng cho việc đoán. Giống bài thi trắc nghiệm không trừ điểm câu sai, thí sinh không biết vẫn cứ khoanh bừa. LLM cũng học được rằng khi không chắc thì cứ trả lời. Cách sửa ở mức model là đổi cơ chế đánh giá để phạt việc đoán sai.

Ở mức hệ thống có hai hướng:

- **RAG:** tìm kiếm và neo câu trả lời vào nguồn đáng tin.
- **Reasoning model:** tăng thời gian tính toán lúc inference, để model tự suy nghĩ, kiểm tra lại, quay lui và tìm kiếm thêm.

### Áp dụng được cho bài toán chuỗi thời gian (ví dụ dự đoán giá cổ phiếu) không?

![Paper T5: đưa mọi bài toán về dạng text-to-text](tai-lieu/03-tu-dung-llm-playground-voi-gpt2/slides/31-148m32s.jpg)

Một baseline đơn giản là đưa bài toán về dạng **text-to-text**: đưa dãy giá cùng các sự kiện và metadata vào, model trả về giá của kỳ tiếp theo. Đọc thêm paper **T5** để xem cách một Transformer xử lý nhiều tác vụ (dịch, phân tích cảm xúc…) theo cùng một khung text-to-text.

---

## Tóm tắt

- **Tokenizer chỉ là vocabulary** (danh sách token), cộng thêm các hàm encode và decode.
- **Special token:** `[UNK]` thay cho từ lạ, `[PAD]` đệm các câu trong batch cho bằng độ dài.
- **Word-level** dễ gặp OOV, **character-level** cho chuỗi quá dài, **BPE** là lựa chọn của LLM hiện đại (GPT-2: 50.257 token, cl100k: 100.277, o200k: khoảng 200K).
- **Linear layer** = `x @ W.T + b`, với kích thước do input và output quyết định. Dùng `nn.Linear` thay vì tự viết.
- **GPT-2 nhỏ nhất:** 124 triệu tham số, 12 block (LayerNorm, Attention, LayerNorm, MLP), hidden size 768, decoder-only.
- **Đầu ra của LLM:** logits `(batch, seq_len, vocab_size)`. Lấy vị trí cuối, áp softmax để ra xác suất, rồi chọn token tiếp theo.
- **Decoding:** greedy dễ lặp, nên dùng top-p trong thực tế. Temperature cao thì sáng tạo hơn, temperature thấp thì ổn định hơn.
- **Base/completion model** chỉ viết tiếp văn bản. **Instruction-tuned model** (sau post-training) mới trả lời theo yêu cầu.
- **Huấn luyện** = tokenize, chia batch, forward, tính loss, backward, `optimizer.step()`. Pre-training và SFT dùng cùng vòng lặp, chỉ khác dữ liệu.
- **Model và tokenizer luôn đi theo cặp.**

---

[← Bài trước](02-nen-tang-llm-tu-du-lieu-den-chatbot.md) · [Mục lục](README.md) · [Bài tiếp →](04-fine-tuning-prompt-engineering-va-rag.md)
