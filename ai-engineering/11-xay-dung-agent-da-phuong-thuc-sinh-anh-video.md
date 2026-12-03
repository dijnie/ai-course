# Bài 11: Xây dựng agent đa phương thức sinh ảnh và video

[← Bài trước](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md) · [Mục lục](README.md) · [Bài tiếp →](12-phan-tich-10-du-an-ai-thuc-te.md)

Bốn project đầu xoay quanh LLM và **sinh văn bản**, vì phần lớn ứng dụng AI hiện nay dựa trên sinh văn bản. Nhưng còn một mảng lớn khác là **sinh ảnh và video**: các công ty thiên về sáng tạo như Adobe, Canva và nhiều startup dịch vụ sáng tạo dựa chủ yếu vào nhóm kỹ thuật này. Trong bài này các bạn sẽ dùng model diffusion huấn luyện sẵn để sinh ảnh và video, rồi ghép chúng với một LLM nhỏ làm **router** để có một agent đa phương thức: hỏi gì cũng được, yêu cầu văn bản thì trả lời bằng văn bản, yêu cầu ảnh thì sinh ảnh, yêu cầu video thì sinh video. Cuối cùng, các bạn bọc agent bằng giao diện Gradio.

Lý thuyết nền (diffusion, U-Net/DiT, sampling, đánh giá, text-to-video) nằm ở [Week 5: Image và Video Generation](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md); mẫu routing dùng LLM ở [phần Routing (Mức 2: Workflows) của bài giảng tuần 3](06-ai-agent-workflow-tool-calling-va-mcp.md#routing). Bài này chỉ nhắc lại ngắn gọn khi cần.

## Mục lục

1. [Mục tiêu](#mục-tiêu)
2. [Chuẩn bị](#chuẩn-bị)
3. [Ôn nhanh: diffusion và sampling](#ôn-nhanh-diffusion-và-sampling)
4. [Hệ thống các bạn sẽ xây](#hệ-thống-các-bạn-sẽ-xây)
5. [Bước 1: Thiết lập môi trường trên Google Colab](#bước-1-thiết-lập-môi-trường-trên-google-colab)
6. [Bước 2: Load Stable Diffusion XL tiết kiệm bộ nhớ](#bước-2-load-stable-diffusion-xl-tiết-kiệm-bộ-nhớ)
7. [Bước 3: Sinh ảnh đầu tiên](#bước-3-sinh-ảnh-đầu-tiên)
8. [Bước 4: Thí nghiệm với số bước suy luận](#bước-4-thí-nghiệm-với-số-bước-suy-luận)
9. [Bước 5: Load model text-to-video](#bước-5-load-model-text-to-video)
10. [Bước 6: Sinh clip, xem khung hình và xuất MP4](#bước-6-sinh-clip-xem-khung-hình-và-xuất-mp4)
11. [Bước 7: Load LLM làm bộ não của agent](#bước-7-load-llm-làm-bộ-não-của-agent)
12. [Bước 8: Viết các hàm trợ giúp](#bước-8-viết-các-hàm-trợ-giúp)
13. [Bước 9: Router phân loại yêu cầu](#bước-9-router-phân-loại-yêu-cầu)
14. [Bước 10: Ghép thành multimodal agent](#bước-10-ghép-thành-multimodal-agent)
15. [Bước 11: Chạy thử agent](#bước-11-chạy-thử-agent)
16. [Bước 12: Giao diện Gradio](#bước-12-giao-diện-gradio)
17. [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
18. [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
19. [Tóm tắt](#tóm-tắt)

---

## Mục tiêu

Sau bài này, các bạn sẽ:

- Load và chạy model **text-to-image** (Stable Diffusion XL) bằng thư viện `diffusers`, hiểu pipeline tải về những gì.
- Hiểu ảnh hưởng của **số bước suy luận** (DDPM, DDIM, consistency models) lên chất lượng và tốc độ.
- Xử lý lỗi **CUDA out of memory** bằng float16, attention slicing và CPU offload.
- Sinh clip ngắn bằng model **text-to-video**, chuyển khung hình thành ảnh và xuất MP4.
- Xây một **multi-modal agent** dùng LLM nhỏ làm router giữa Q&A, sinh ảnh và sinh video, rồi bọc bằng giao diện **Gradio**.

## Chuẩn bị

- Tài khoản **Google Colab**. Model sinh ảnh và video nặng hơn LLM nhỏ rất nhiều nên cần GPU; GPU **T4** miễn phí của Colab đủ để chạy project (với các kỹ thuật tiết kiệm bộ nhớ ở Bước 2).
- Tài khoản **Hugging Face** và một access token (tạo ở `huggingface.co/settings/tokens`).
- Notebook `multimodal_agent.ipynb` của Project 5. Notebook là bản template có các ô `YOUR CODE HERE`; bài này đi qua lời giải từng ô.
- Kiến thức nền: `transformers` từ các project trước, diffusion từ [bài giảng tuần 5](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md).

---

## Ôn nhanh: diffusion và sampling

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 460}}}%%
flowchart LR
    W["Week 5: Image and Video Generation"]
    W --> OV["Overview"]
    W --> GM["Generative models"]
    W --> TI["Text-to-image"]
    W --> TV["Text-to-video"]
    GM --> GM1["VAEs"]
    GM --> GM2["GANS"]
    GM --> GM3["Auto-regressive Transformers"]
    GM --> GM4["Diffusion Models"]
    TI --> TI1["Data preparation"]
    TI --> TI2["Model architecture (Unet, DiT, etc.)"]
    TI --> TI3["Forward and backward process"]
    TI --> TI4["Sampling process"]
    TV --> TV1["Latent diffusion models"]
    TV --> TV2["Compression models"]
    TV --> TV3["Super-resolution models"]
```

Những gì cần nhớ từ bài giảng tuần 5:

- Các kỹ thuật sinh ảnh gồm VAE, GAN, autoregressive và **diffusion model**. Diffusion cho chất lượng cao nhất hiện nay (một số công ty dùng thêm kỹ thuật lai, nhưng có thể coi diffusion là state of the art).
- **Text-to-image** chỉ là thêm văn bản vào để điều khiển việc sinh ảnh.
- Kiến trúc model: U-Net và DiT. Trong thực tế U-Net giờ hiếm khi được dùng, ngành đã chuyển sang **DiT** (kiến trúc transformer).

Khi chuyển sang code, các bạn không cần tự cài DiT hay vòng lặp diffusion: cũng như các project trước, thư viện của Hugging Face đã trừu tượng hoá sẵn. Việc của các bạn là load model huấn luyện sẵn, hiểu text-to-image hoạt động thế nào, và đặc biệt là hiểu **quá trình sampling**.

![Diffusion training và diffusion inference](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/02-05m04s.jpg)

**Sampling** bắt đầu từ **nhiễu thuần tuý**. Model được huấn luyện để khử nhiễu từng bước: đưa ảnh nhiễu vào, model dự đoán nhiễu, lấy đầu vào trừ đi nhiễu dự đoán thì được ảnh ít nhiễu hơn, rồi lặp lại. Paper DDPM gốc dùng **1000 bước** để đi từ nhiễu đến ảnh rõ. Vì sinh một ảnh như vậy quá lâu, nhiều công trình sau tập trung vào hiệu quả, ví dụ **DDIM** chỉ cần khoảng **50 bước**, và các công trình sau nữa còn giảm thêm. Cũng như top-p hay top-k sampling ở LLM, vòng lặp này đã được Hugging Face cài sẵn. Lý thuyết chi tiết ở [mục 12 bài giảng tuần 5](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md#12-bước-4-diffusion-sampling).

---

## Hệ thống các bạn sẽ xây

Đây là project cuối của khoá. Mục tiêu là hiểu cách ghép nhiều loại model vào chung một hệ thống routing, hệ thống này tự quyết định dùng modality nào dựa trên ý định của người dùng. Project gồm bốn phần:

- Dùng model **text-to-image** để sinh ảnh từ văn bản.
- Sinh đoạn clip ngắn bằng model **text-to-video**.
- Xây một **multi-modal agent** trả lời câu hỏi thông thường và điều hướng các yêu cầu sinh media.
- Xây giao diện **Gradio** đơn giản để tương tác với agent.

Lộ trình: 1. Environment setup, 2. Text-to-Image, 3. Text-to-Video, 4. Multimodal Agent, 5. Gradio UI, 6. Celebrate. Hai phần text-to-image và text-to-video chủ yếu là thử các hyperparameter để thấy chúng tạo khác biệt gì; phần agent ghép tất cả lại với một **router** là một LLM nhẹ.

Nếu các bạn dùng ChatGPT, các bạn đã gặp cơ chế này:

![ChatGPT: "how are you?" trả về văn bản, "generate an image of a dog" trả về ảnh](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/04-06m56s.jpg)

Khi các bạn hỏi "how are you?", ChatGPT trả về văn bản, vì câu hỏi chỉ cần văn bản. Còn khi các bạn yêu cầu "generate an image of a dog" thì giao diện khác hẳn và trả về ảnh: bên dưới có một cơ chế hoặc model nhận ra đây là yêu cầu sinh ảnh và chuyển nó sang một model ảnh thay vì model văn bản. *Lưu ý:* OpenAI không công bố chi tiết cơ chế bên dưới; đây chỉ là mô hình tư duy hợp lý.

![ChatGPT từ chối sinh video và gợi ý dùng Runway, Pika hoặc Stable Video Diffusion](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/05-07m12s.jpg)

Nếu các bạn yêu cầu "generate a video of a dog", ChatGPT sẽ trả lời không thể trực tiếp sinh video. Hệ thống các bạn xây trong project, tuy đơn giản hơn nhiều, lại làm được việc này.

---

## Bước 1: Thiết lập môi trường trên Google Colab

Model text-to-image và text-to-video tốn nhiều tính toán và chạy tốt nhất trên GPU, nên notebook nên chạy trên Google Colab hoặc một môi trường khác có GPU. Mọi model đều được tải từ Hugging Face, nên cần xác thực. Các bước:

1. Mở notebook trong Google Colab.
2. Tạo tài khoản Hugging Face, vào **Access Tokens** (`huggingface.co/settings/tokens`) và tạo token.
3. Đăng nhập Hugging Face trong notebook.
4. Bật GPU: **Runtime → Change runtime type → GPU** (chọn **T4**).

**Chọn model trên Hugging Face.** Tìm "text to image models" trên Hugging Face sẽ ra rất nhiều model. Mình khuyên các bạn thử vài model: FLUX (đặc biệt các bản mới) rất tốt, các model của Qwen cũng rất mạnh, Stable Diffusion, và nhiều model khá độc đáo khác. Mỗi trang model có hướng dẫn và model ID để dùng. Một số model yêu cầu đăng nhập và chấp nhận điều khoản, nên các bạn cần token.

Đăng nhập Hugging Face:

```python
from huggingface_hub import login

login(token="hf_...")   # thay bằng token của các bạn
```

Tốt hơn nữa, đừng viết token thẳng vào notebook (nhất là khi chia sẻ notebook): lưu nó vào mục **Secrets** của Colab với tên `HF_TOKEN`, thư viện Hugging Face sẽ tự đọc.

Tiếp theo, import thư viện và kiểm tra GPU:

```python
import torch, diffusers, transformers, os, random, gc
print('torch', torch.__version__, '| CUDA:', torch.cuda.is_available())
# torch 2.8.0+cu126 | CUDA: True
```

- `torch`: các thao tác PyTorch cơ bản.
- `transformers`: thư viện của Hugging Face các bạn đã dùng ở các project trước, ở đây dùng để load LLM làm router.
- `diffusers`: có thể coi là "phiên bản sinh ảnh và video của `transformers`", dùng để load và chạy model diffusion.
- `os`, `random`, `gc`: tiện ích nhỏ.

Trên Colab hầu hết thư viện đã có sẵn. Kết quả `CUDA: True` nghĩa là notebook đang chạy trên GPU.

---

## Bước 2: Load Stable Diffusion XL tiết kiệm bộ nhớ

Notebook dùng **Stable Diffusion XL (SDXL)** của Stability AI, một model diffusion mã nguồn mở cho ảnh chất lượng cao và chi tiết, inference tương đối hiệu quả so với các phiên bản trước. Tài liệu `diffusers` ở `huggingface.co/docs/diffusers/main/index`.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 460}}}%%
flowchart LR
    subgraph IO["Diffusion Input-output"]
        direction LR
        TXT["A boat on<br/>an ocean"] --> TE["Text Encoder"]
        NI["Noisy image<br/>from previous step"] --> DM["Diffusion<br/>Model"]
        TE --> DM
        DM --> PN["Predicted<br/>noise"]
        PN -- "Noise removal<br/>(noisy image − predicted noise<br/>= refined image)" --> RI["Refined<br/>image"]
    end
    ARCH["Diffusion architectures:<br/>1- U-Net<br/>2- Diffusion Transformer (DiT)"]
```

### Vì sao load mặc định dễ hết bộ nhớ

Nếu load SDXL theo cách mặc định trên GPU miễn phí, các bạn gần như chắc chắn gặp **CUDA out of memory**: model lớn, GPU không đủ bộ nhớ. Có hai hướng xử lý.

**1. Load với độ chính xác thấp hơn.** Mặc định trọng số mạng nơ-ron (cả LLM lẫn diffusion) được lưu ở **float32**, mỗi tham số tốn 4 byte. Chuyển sang **float16** thì mỗi tham số chỉ còn 2 byte: model cần 20 GB bộ nhớ giờ chỉ còn khoảng 10 GB. Điều này rất quan trọng, vì ngay cả GPU mạnh như H100 cũng chỉ có khoảng 80 GB, và các bạn còn phải chừa bộ nhớ cho quá trình sinh. Tham số `variant='fp16'` yêu cầu tải bản trọng số đã lưu sẵn ở fp16, nên tải về nhẹ hơn.

**2. Dùng attention hiệu quả hơn.** Chi phí attention tăng theo bình phương độ dài chuỗi (S²). Ảnh và video được chuyển thành chuỗi vector để transformer xử lý; với ảnh, video độ phân giải cao thì chuỗi rất dài, nên tính attention score (trong DiT, hay trong các khối attention của U-Net như ở SDXL) tốn nhiều thời gian và bộ nhớ. **Attention thường là nút thắt cổ chai.** Lưu ý: SDXL là latent diffusion với backbone U-Net, chưa phải DiT; các model mới hơn như SD3 và FLUX mới dùng transformer.

![Paper FlashAttention-3 (arXiv 2407.08608)](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/16-28m56s.jpg)

- **FlashAttention** là công trình nhiều công ty dựa vào trong thực tế; bản mới là FlashAttention-3 (arXiv 2407.08608). Paper khá khó nếu các bạn không có nền tảng phần cứng: nó khai thác đặc điểm thiết kế của GPU ở tầng rất thấp để attention nhanh và tốn ít bộ nhớ hơn. Ngoài ra còn các biến thể làm attention tuyến tính.
- Trong thực tế, gần như luôn phải dùng attention hiệu quả, cả khi huấn luyện lẫn khi chạy model; nếu không, model quá đắt hoặc thậm chí không load nổi.
- Đây cũng là một lý do khiến độ dài video mà các model sinh trực tiếp bị giới hạn (ban đầu khoảng 2 giây, rồi 5 giây, đến cỡ 10 giây): attention là nút thắt, model lớn và bộ nhớ GPU có hạn.

### Code load model

```python
from diffusers import DiffusionPipeline
# Define the Stable Diffusion XL model ID from Hugging Face and load the pre-trained model

model_id = 'stabilityai/stable-diffusion-xl-base-1.0'
pipe_img = DiffusionPipeline.from_pretrained(model_id, dtype=torch.float16, variant='fp16')\
    .to('cuda' if torch.cuda.is_available() else 'cpu')
pipe_img.enable_attention_slicing()
```

- `DiffusionPipeline.from_pretrained(...)` load pipeline sinh ảnh đã huấn luyện, rất giống `from_pretrained` khi làm với văn bản.
- Mặc định model nằm trên CPU nên rất chậm; `.to('cuda')` chuyển model sang GPU nếu có, nếu không thì dùng CPU.
- `enable_attention_slicing()` tính attention theo từng phần nhỏ thay vì một lần, giảm bộ nhớ đỉnh đổi lại chậm hơn một chút.

Output của ô này trong buổi học:

```text
/usr/local/lib/python3.12/dist-packages/huggingface_hub/utils/_auth.py:94: UserWarning:
The secret `HF_TOKEN` does not exist in your Colab secrets.
...
Please note that authentication is recommended but still optional to access public models or datasets.
  warnings.warn(
Keyword arguments {'dtype': torch.float16} are not expected by StableDiffusionXLPipeline and will be ignored.
Loading pipeline components...: 43%  3/7
```

Cảnh báo `HF_TOKEN` chỉ báo rằng Colab Secrets chưa có token; notebook đã đăng nhập bằng `login()` nên vẫn chạy được.

> *Lưu ý:* dòng `Keyword arguments {'dtype': torch.float16} are not expected by StableDiffusionXLPipeline and will be ignored.` nghĩa là phiên bản `diffusers` đang **bỏ qua** `dtype` và model vẫn load ở float32, rất dễ hết bộ nhớ. Nếu gặp cảnh báo này, hãy dùng tên tham số `torch_dtype=torch.float16`. Điều tương tự áp dụng cho ô load model text-to-video ở Bước 5.

### Pipeline tải về những gì

Lần load đầu khá lâu vì model có hàng tỉ tham số. Trong buổi học, lần chạy đầu tiên load theo cách mặc định (`DiffusionPipeline.from_pretrained(model_id).to(...)`, chưa có float16) và in ra tiến trình tải từng file:

```text
model_index.json: 100%                        609/609
Fetching 19 files:  21%                       4/19
text_encoder/model.safetensors: 100%          492M/492M
tokenizer_config.json: 100%                   737/737
text_encoder_2/model.safetensors:  98%        2.71G/2.78G
config.json: 100%                             575/575
merges.txt:                                   525k/?
special_tokens_map.json: 100%                 472/472
vocab.json:                                   1.06M/?
scheduler_config.json: 100%                   479/479
...
```

Pipeline tải về:

- **Text encoder** và tokenizer của nó (SDXL có hai text encoder, `text_encoder` và `text_encoder_2`): mô tả văn bản đi qua text encoder (thường được huấn luyện riêng) thành một chuỗi vector. Chuỗi vector này cùng với nhiễu đi vào diffusion model; đó là cách văn bản điều khiển việc sinh ảnh (xem [mục 10 bài giảng tuần 5](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md#10-bước-2-kiến-trúc-u-net-và-dit)).
- Các file **config** chứa hyperparameter của model.
- Các file **safetensors** chứa trọng số thật, cần khoảng 10 GB dung lượng.

---

## Bước 3: Sinh ảnh đầu tiên

```python
# Generate and display an image from a text prompt using the loaded pipeline
prompt = "cinematic photograph of a futuristic neon cityscape at dusk, 35mm lens"
image = pipe_img(prompt).images[0]
image
```

- Prompt có thể là bất kỳ mô tả nào; các bạn có thể nhờ một chatbot viết giúp một prompt chi tiết.
- Pipeline có thể trả về nhiều ảnh và làm việc theo batch, nên lấy `.images[0]`.

Khi gọi `pipe_img(prompt)`: prompt đi qua text encoder thành chuỗi vector; chuỗi vector cùng model đi vào một vòng lặp bắt đầu từ nhiễu ngẫu nhiên; mỗi bước khử nhiễu một chút, ảnh rõ dần và ngày càng khớp với mô tả. Toàn bộ vòng lặp (đưa đầu vào cho model, trừ nhiễu, đưa ảnh ít nhiễu hơn vào lại...) đã được Hugging Face cài sẵn. Nếu tò mò, các bạn có thể đọc mã nguồn của diffusion pipeline; vòng lặp đó khá đơn giản.

Thanh tiến trình sẽ hiển thị **50** bước, là số bước mặc định của SDXL. Scheduler mặc định trong config của `stable-diffusion-xl-base-1.0` là `EulerDiscreteScheduler`; scheduler là thành phần quyết định cách đi qua các bước khử nhiễu (xem Bước 5).

---

## Bước 4: Thí nghiệm với số bước suy luận

### DDPM và DDIM

![Paper DDPM (arXiv 2006.11239): T = 1000 bước](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/11-20m24s.jpg)

- **DDPM** (arXiv 2006.11239) là paper đưa diffusion model sinh ảnh đạt chất lượng tốt. Dựa trên lý thuyết, paper đặt **T = 1000** bước khử nhiễu.
- **DDIM** (arXiv 2010.02502) chỉ thay đổi quá trình inference để đi từ 1000 bước xuống khoảng **50 bước**, nhanh hơn rất nhiều.

![Paper DDIM: Table 2, reconstruction error theo số bước S trên CIFAR-10](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/12-21m12s.jpg)

Table 2 của DDIM cho reconstruction error trên tập test CIFAR-10 theo số bước S:

| S | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|----|----|----|-----|-----|-----|------|
| Error | 0.014 | 0.0065 | 0.0023 | 0.0009 | 0.0004 | 0.0001 | 0.0001 |

Nhiều bước hơn thì sai số thấp hơn, nhưng có **đánh đổi giữa chất lượng với chi phí và thời gian**; 50 là con số hợp lý. (Bảng này đo sai số khi mã hoá rồi tái tạo ảnh qua S bước, không trực tiếp đo chất lượng ảnh sinh ra, nhưng cho thấy rõ xu hướng.)

### Chạy thí nghiệm

Số bước càng tăng thì ảnh càng đẹp; càng giảm thì ảnh kém hơn nhưng sinh nhanh hơn. Notebook gợi ý thử 10, 25 và 50 bước; ví dụ dưới dùng 5, 15 và 30 để chạy nhanh hơn. Phần vẽ hình đã có sẵn, các bạn chỉ cần cài phần lõi.

```python
import matplotlib.pyplot as plt

# Generate an image for different values of num_inference_steps (e.g., 10, 25, 50) and compare sharpness and detail
images = []

prompt = "cinematic photograph of a futuristic neon cityscape at dusk, 35mm lens"
steps_list = [5, 15, 30]  # try changing these values

for steps in steps_list:
    image = pipe_img(prompt=prompt, num_inference_steps=steps, guidance_scale=7.5).images[0]
    images.append((steps, image))

# Plot results side-by-side
plt.figure(figsize=(12, 4))
for i, (steps, img) in enumerate(images, 1):
    plt.subplot(1, len(images), i)
    plt.imshow(img)
    plt.axis("off")
    plt.title(f"{steps} steps")
plt.tight_layout()
plt.show()
```

- `num_inference_steps` là tham số `diffusers` cung cấp để điều khiển số bước khử nhiễu.
- `guidance_scale` điều khiển mức độ bám theo prompt; muốn hiểu "guidance" là gì, hãy đọc paper **Classifier-Free Diffusion Guidance**.
- Nhớ lấy `.images[0]` như ở Bước 3. Thiếu nó thì `image` là object output chứ không phải ảnh, và `plt.imshow` sẽ báo lỗi.
- Tên tham số thay đổi theo phiên bản và công cụ. Cách tốt nhất là tra tài liệu, không cần thuộc lòng.
- Phần 2.4 (tuỳ chọn) trực quan hoá quá trình khử nhiễu qua cả 50 bước; logic giống hệt, chỉ là lưu lại ảnh ở từng bước.

### Kết quả

![Kết quả với 5, 15 và 30 bước](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/14-53m52s.jpg)

![Ảnh sinh với 50 bước khử nhiễu, độ phân giải cao](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/15-54m16s.jpg)

- **50 bước:** ảnh độ phân giải cao, chất lượng tốt. Đây là đầu ra mong đợi.
- **30 bước** chưa bằng 50: một số vùng chưa rõ. **15 bước** kém hơn nữa, **5 bước** thì không chấp nhận được. Nếu in ra ảnh ở bước 1 hoặc 2, các bạn chỉ thấy nhiễu.
- Vượt quá 50 bước có thể đẹp hơn nhưng không đáng kể. **50 là chuẩn hay dùng trong thực tế.**

### Ít bước hơn nữa: consistency models

Các công ty sinh ảnh đầu tư nhiều vào hiệu quả, nên model triển khai thực tế thường cần **ít hơn 50 bước**.

![Paper Consistency Models (arXiv 2303.01469)](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/18-52m16s.jpg)

**Consistency Models** (arXiv 2303.01469, Yang Song, Prafulla Dhariwal, Mark Chen, Ilya Sutskever) đề xuất cách giảm số bước suy luận xuống vài bước, thậm chí **1 bước**. Nhiều paper tiếp nối theo cùng hướng này.

---

## Bước 5: Load model text-to-video

Mọi thứ các bạn vừa học với ảnh áp dụng y hệt cho video, chỉ là model được huấn luyện trên video. Model tốt nhất hiện nay vẫn là **DiT** (riêng model nhỏ dùng trong notebook này, ModelScope text-to-video 1.7B, là một 3D U-Net đời cũ hơn).

```mermaid
flowchart BT
    subgraph MP["Modify patchify"]
        direction BT
        VID["Video"] --> PV
        subgraph PV["Patchify"]
            direction BT
            DV["Divide"] ~~~ FV["Flatten"] ~~~ PRV["Projection"]
        end
        PV --> EV["Patch embedding<br/>(C × 18)"]
        IMG["Image"] --> PI
        subgraph PI["Patchify"]
            direction BT
            DI["Divide"] ~~~ FI["Flatten"] ~~~ PRI["Projection"]
        end
        PI --> EI["Patch embedding<br/>(C × 9)"]
    end
```

Khác biệt chính giữa model text-to-image và text-to-video nằm ở **patchify**. Với ảnh, patchify chia ảnh thành các patch rồi làm phẳng thành chuỗi vector. Video có thêm **chiều thời gian**, nhưng vẫn chia và làm phẳng được, cuối cùng cũng thành chuỗi vector. Phần còn lại (positional encoding, transformer, unpatchify) rất giống nhau: dữ liệu huấn luyện là video thay cho ảnh, patchifier khác đi, còn kiến trúc model trùng nhiều. Lý thuyết ở [mục 17 bài giảng tuần 5](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md#17-mở-rộng-dit-cho-video).

![Trang model text-to-video-ms-1.7b trên Hugging Face](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/20-59m04s.jpg)

Hugging Face có nhiều model text-to-video (CogVideo là một lựa chọn rất tốt). Project dùng `damo-vilab/text-to-video-ms-1.7b`. Model T2V mở rộng ý tưởng diffusion từ ảnh tĩnh sang chuỗi chuyển động: thay vì một khung hình, nó tạo một loạt khung hình liên tục thể hiện chuyển động khớp với prompt. Các model này nặng hơn và thường chỉ sinh clip ngắn (khoảng 2–10 giây).

Đặt việc load model, vốn rất tốn thời gian, vào **một ô riêng**:

```python
from diffusers import DiffusionPipeline, DPMSolverMultistepScheduler

video_model_id = 'damo-vilab/text-to-video-ms-1.7b'

# Load the model with FP16 precision for efficiency
pipe_vid = DiffusionPipeline.from_pretrained(video_model_id, dtype=torch.float16, variant='fp16')
```

Phần cuối output khi load:

```text
unet/diffusion_pytorch_model.fp16.safetensors: 100%   2.82G/2.82G
config.json: 100%                                     657/657
Keyword arguments {'dtype': torch.float16} are not expected by TextToVideoSDPipeline and will be ignored.
Loading pipeline components...: 100%                  5/5
The TextToVideoSDPipeline has been deprecated and will not receive bug fixes or feature ...
```

Ô tiếp theo cấu hình scheduler và tiết kiệm bộ nhớ:

```python
pipe_vid.scheduler = DPMSolverMultistepScheduler.from_config(pipe_vid.scheduler.config)
pipe_vid.enable_model_cpu_offload()
```

- **Scheduler** quyết định các bước suy luận: đi từ nhiễu thuần đến ảnh sạch thế nào và mỗi bước nhảy đến timestep nào. Có scheduler đi đều từ timestep 1000 xuống 0, có scheduler nhảy kiểu 1000 → 900 → 700. Model này dùng `DPMSolverMultistepScheduler`, giúp sampling ổn định và nhanh hơn. Dòng đầu tạo scheduler này từ config scheduler đi kèm model.
- `enable_model_cpu_offload()` giữ các thành phần của pipeline trên CPU và chỉ chuyển từng thành phần lên GPU khi cần, giảm bộ nhớ GPU. Vì vậy ô load không cần `.to('cuda')`.
- Output khi load có cảnh báo `The TextToVideoSDPipeline has been deprecated and will not receive bug fixes or feature updates`. Pipeline vẫn chạy được, nhưng với dự án thật các bạn nên chọn model mới hơn.

---

## Bước 6: Sinh clip, xem khung hình và xuất MP4

### Sinh một clip

```python
# Step 1: Write a text prompt describing the video you want to generate
# Step 2: Run the text-to-video pipeline with your chosen prompt
prompt = "astronaut walking on Mars at sunrise"
vid_frames = pipe_vid(prompt, num_frames=16, num_inference_steps=25).frames[0]
print(vid_frames.shape)
```

Kết quả:

```text
100%  25/25 [01:00<00:00, 2.42s/it]
(16, 256, 256, 3)
```

- Sinh 16 khung hình với 25 bước suy luận.
- Tuỳ thứ pipeline trả về mà cần lấy đúng phần khung hình, ở đây là `.frames[0]`.
- Kết quả mong đợi: 25 bước mất khoảng **1 phút** trên T4; shape **(16, 256, 256, 3)** là 16 khung hình, độ phân giải mặc định 256×256, 3 kênh RGB.

### Xem một khung hình

Trước khi xuất cả video, hãy xem thử một khung hình để kiểm tra màu sắc, độ phân giải và vị trí của chủ thể.

```python
import numpy as np
from PIL import Image

# Step 1: Select one frame from vid_frames (e.g., index 0)
# Step 2: Convert float [0,1] frame to uint8 [0,255]
# Step 3: Display as a PIL image
Image.fromarray(np.array(vid_frames[0] * 255, dtype=np.uint8))
```

In `vid_frames[0]` ra, các bạn chỉ thấy một mảng số thực, giá trị pixel nằm trong khoảng **0 đến 1** (giá trị cụ thể mỗi lần sinh một khác):

```text
array([[[0.5129277 , 0.45824248, 0.42858395],
        [0.50836444, 0.45331785, 0.42652667],
        [0.511701  , 0.45868906, 0.42672703],
        ...,
        [0.46434355, 0.40114743, 0.37109554],
        [0.46416244, 0.41131392, 0.3773444 ],
        [0.4674205 , 0.41646492, 0.3856267 ]],
       ...
```

Hầu hết thư viện hiển thị ảnh cần giá trị trong khoảng **0 đến 255**, nên nhân với 255 và đổi sang `uint8`. Kết quả là khung hình đầu tiên: phi hành gia trên sao Hoả.

### Xuất MP4 và xem video

```python
# Step 1: Use diffusers.utils.export_to_video to write vid_frames to an MP4
# Step 2: Capture and print the saved video path
from diffusers.utils import export_to_video
video_path = export_to_video(vid_frames)
video_path
# '/tmp/tmpj67nim8j.mp4'
```

Sau đó phát video ngay trong notebook để kiểm tra chuyển động và độ nhất quán giữa các khung hình:

```python
# Display the saved MP4 inline
from IPython.display import Video

Video(video_path, embed=True)
```

![Video phi hành gia được nhúng trong notebook](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/26-70m16s.jpg)

- Xuất video là việc thuần kỹ thuật phần mềm, có nhiều thư viện làm được; `export_to_video` của `diffusers` làm cho cả chuỗi khung hình những gì các bạn vừa làm cho một khung hình, rồi lưu file MP4 và trả về đường dẫn.
- `IPython.display.Video` với `embed=True` nhúng video ngay trong notebook. Các bạn cũng có thể tải file từ đường dẫn về và mở bằng trình phát.
- Video chỉ dài khoảng 1 giây (16 khung hình), chất lượng và độ phân giải không cao vì đây là model nhỏ, hiệu quả.

> **Điều quan trọng:** mục đích không phải là có được video này, mà là nắm quy trình sinh video. Phần khó là đi từ con số 0 đến một pipeline chạy được. Muốn video đẹp hơn, các bạn chỉ cần **đổi model** sang model huấn luyện sẵn mạnh hơn (hoặc tự huấn luyện), phần còn lại giữ nguyên.

Phần 3.6 (tuỳ chọn): tăng `num_frames` hoặc giảm `num_inference_steps` để thử đánh đổi giữa độ dài clip và chất lượng; tăng lên 50 bước có thể cho video đẹp hơn.

---

## Bước 7: Load LLM làm bộ não của agent

Giờ các bạn ghép mọi thứ thành một hệ thống: nhận yêu cầu của người dùng và xác định cần trả lời bằng văn bản hay cần sinh ảnh hoặc video. Thành phần còn thiếu là **một LLM quyết định loại của truy vấn**, chính là mẫu routing dùng LLM router ở [tuần 3](06-ai-agent-workflow-tool-calling-va-mcp.md#routing). LLM này đồng thời trả lời các câu hỏi thông thường.

Dùng một LLM nhỏ, `gemma-3-1b-it` (bản instruction-tuned), làm "bộ não chat" mặc định; giữ logic load đơn giản để sau này đổi sang model chat nhỏ gọn khác dễ dàng.

```python
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch, textwrap, json, re

# Load google/gemma-3-1b-it using Hugging Face
model_id = "google/gemma-3-1b-it"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    device_map="auto",
)
gemma_llm = pipeline("text-generation", model=model, tokenizer=tokenizer)
```

Đoạn code load tokenizer, load trọng số model ở float16 nếu có GPU (`device_map="auto"` tự đặt model lên thiết bị phù hợp), rồi tạo pipeline `text-generation`. Model nặng khoảng 2 GB.

---

## Bước 8: Viết các hàm trợ giúp

```python
def generate_media(prompt: str, mode: str):
    # Produce either an image or a short video clip from a text prompt.
    if mode == "image":
        return pipe_img(prompt).images[0]
    else:
        frames = pipe_vid(prompt, num_frames=16, num_inference_steps=25).frames[0]
        return frames

def llm_generate(prompt, max_new_tokens=64, temperature=0.7):
    # Return a response to the prompt with the loaded gemma
    output = gemma_llm(prompt, max_new_tokens=max_new_tokens, do_sample=True, temperature=temperature)
    return output[0][0]["generated_text"][-1]["content"]
```

- `generate_media` là một hàm điều hướng đơn giản: `mode` là `"image"` thì gửi prompt đến pipeline ảnh, ngược lại (video) thì gửi đến pipeline video. Số khung hình giữ nhỏ để chạy nhanh. Trường hợp văn bản được xử lý ở chỗ khác.
- `llm_generate` xử lý yêu cầu dạng văn bản bằng Gemma, sampling với `temperature`.
- Cách trích câu trả lời `output[0][0]["generated_text"][-1]["content"]` không phải để đoán: hãy **in output ra xem cấu trúc** rồi mới biết lấy phần nào. Cấu trúc này ứng với đầu vào là một batch gồm một danh sách message (xem Bước 9): `output[0]` là kết quả của phần tử đầu trong batch, `[0]` là chuỗi sinh đầu tiên, `"generated_text"` là cả hội thoại, `[-1]` là message cuối do model sinh ra.

---

## Bước 9: Router phân loại yêu cầu

Hàm `classify_prompt` làm năm việc: (1) viết system prompt giải thích cách phân loại yêu cầu (qa, image, video); (2) định dạng message của system và người dùng làm đầu vào cho LLM; (3) sinh câu trả lời bằng `llm_generate()` và phân tích bằng regex; (4) trích hai trường `"type"` và `"expanded_prompt"`; (5) trả về dict kết quả, hoặc mặc định `{"type": "qa"}` khi thất bại.

```python
def classify_prompt(prompt: str):
    """Classify the user prompt into QA, image, or video."""
    system = textwrap.dedent("""You are a routing assistant for a multimodal generation system.
      Decide whether the USER request is:
        • a factual or conversational question  →  type = "qa"
        • an IMAGE generation request           →  type = "image"
        • a VIDEO generation request            →  type = "video"
      If it is for image or video, produce an improved, vivid, detailed `expanded_prompt`.
      Respond ONLY in this format: {"type": "...", "expanded_prompt": "..."}
    """)

    messages = [
        [
            {
                "role": "system",
                "content": [{"type": "text", "text": system},]
            },
            {
                "role": "user",
                "content": [{"type": "text", "text": prompt},]
            },
        ],
    ]

    response = llm_generate(messages, temperature=0.2)
    match = re.search(r'"type"\s*:\s*"([^"]+)"\s*,\s*"expanded_prompt"\s*:\s*"([^"]+)', response)
    if match:
        try:
            result = {
                "type": match.group(1),
                "expanded_prompt": match.group(2)
            }
            return result
        except Exception:
            pass
    # fallback
    return {"type": "qa"}
```

- System prompt nói rất rõ vai trò (routing assistant), ba loại cần phân biệt và **định dạng trả lời bắt buộc**. Với yêu cầu ảnh hoặc video, model còn viết lại prompt chi tiết, sống động hơn (`expanded_prompt`), giúp model diffusion cho kết quả tốt hơn.
- Message người dùng chính là prompt cần phân loại.
- Temperature thấp (0.2) vì phân loại cần ổn định, không cần sáng tạo.
- Regex trích loại (`qa`, `image`, `video`) và prompt mở rộng từ câu trả lời. Regex không đòi dấu `"` đóng sau `expanded_prompt`, nên vẫn trích được khi câu trả lời bị cắt ngang do chạm giới hạn `max_new_tokens=64`. Không trích được thì **fallback** về `qa`: hệ thống luôn trả lời được thay vì hỏng.

---

## Bước 10: Ghép thành multimodal agent

Agent nhận một prompt, gửi cho `classify_prompt` để biết loại tác vụ, rồi gọi module tương ứng: QA dùng LLM chat, image dùng model text-to-image, video dùng model text-to-video.

```python
def multimodal_agent(user_prompt: str):
    # Step 1: Classify the request
    # Step 2: Route the prompt and generate output
    decision = classify_prompt(user_prompt)
    kind = decision.get('type', 'qa')
    if kind == 'qa':
        system = "You are a helpful assistant."
        messages = [
            [
                {
                    "role": "system",
                    "content": [{"type": "text", "text": system},]
                },
                {
                    "role": "user",
                    "content": [{"type": "text", "text": user_prompt},]
                },
            ],
        ]
        return llm_generate(messages)
    else:
        return generate_media(decision['expanded_prompt'], mode=kind)
```

- Không có trường `type` thì mặc định là Q&A.
- Q&A: gửi lại cho `llm_generate` với system prompt đơn giản "You are a helpful assistant."
- Không phải Q&A thì là yêu cầu sinh media; `generate_media` chọn model ảnh hay video dựa trên `mode`, và nhận `expanded_prompt` thay vì prompt gốc.
- Đây là một cách cài đơn giản; các bạn hoàn toàn có thể module hoá gọn hơn. Bước tiếp theo để cải thiện: prompt tốt hơn, guardrail, trích dẫn nguồn.

---

## Bước 11: Chạy thử agent

```python
from diffusers.utils import export_to_video
from IPython.display import display, Video

# Step 1: Define a few diverse prompts (QA, image, video)
# Step 2: For each prompt, call multimodal_agent and inspect the returned result
for p in [
    "What's the capital of Iceland?",
    "Generate an image of a neon dragon flying over Tokyo at night",
    "Create a short video of a paper plane folding itself"
]:
    result = multimodal_agent(p)
    print('\nPROMPT:', p)
    if isinstance(result, str):
        print(result)
    else:
        if hasattr(result, 'save'):
            display(result)
        else:
            vid = export_to_video(result)
            print(f"video path: {vid}")
            display(Video(vid, embed=True))
```

- Kết quả là chuỗi thì đó là câu trả lời Q&A, in ra. Ngược lại là media: có phương thức `save` thì là ảnh PIL, hiển thị luôn; còn lại là khung hình video, xuất ra MP4 rồi nhúng vào notebook.
- Nếu GPU không đủ bộ nhớ để giữ cả hai model ảnh và video, các bạn có thể tạm bỏ prompt của loại model chưa load khỏi danh sách. Trong buổi học, SDXL chưa được load nên prompt sinh ảnh đã bị bỏ, chỉ còn hai prompt.
- Sau đó hãy thay các prompt mẫu bằng prompt của các bạn và kiểm tra agent có chọn đúng nhánh xử lý không.

Kết quả trong buổi học:

```text
PROMPT: What's the capital of Iceland?
The capital of Iceland is **Reykjavík**.
100%  25/25 [01:09<00:00, 2.60s/it]

PROMPT: Create a short video of a paper plane folding itself
video path: /tmp/tmpz2jd0y_e.mp4
```

- "What's the capital of Iceland?" được trả lời rất nhanh.
- Prompt video được nhận diện đúng là yêu cầu sinh video, chuyển đến model video, chạy 25 bước khử nhiễu (khoảng 1 phút) rồi xuất ra file MP4; video được nhúng ngay dưới đường dẫn.

Người dùng chỉ viết yêu cầu bằng văn bản; agent tự xác định bản chất yêu cầu và model cần dùng. Video chưa đẹp, nhưng việc **cả hệ thống chạy được từ đầu đến cuối** mới là phần khó nhất.

---

## Bước 12: Giao diện Gradio

Phần cuối dựng một giao diện web Gradio đơn giản để các bạn (hoặc người dùng) dùng agent ngay trên trình duyệt.

```python
import gradio as gr
with gr.Blocks() as demo:
    gr.Markdown('# Multimodal Agent')
    inp = gr.Textbox(placeholder='Ask or create...')
    btn = gr.Button('Submit')
    out_text = gr.Markdown()
    out_img = gr.Image()
    out_vid = gr.Video()

    def handle(prompt):
        res = multimodal_agent(prompt)
        if isinstance(res, str):
            return res, None, None
        elif hasattr(res, 'save'):
            return '', res, None
        else:
            vid = export_to_video(res)
            return '', None, vid

    btn.click(handle, inp, [out_text, out_img, out_vid])

demo.launch()
```

Đây vẫn là logic ở Bước 11, gói trong hàm `handle`: luôn trả về ba đầu ra (văn bản, ảnh, video) và để trống hai cái không dùng. `btn.click` nối nút Submit với `handle`, đầu vào là ô văn bản, đầu ra là ba thành phần hiển thị.

![Giao diện Multimodal Agent chạy trên link gradio.live](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/35-86m00s.jpg)

Trên Colab, Gradio tự đặt `share=True` và tạo một public URL dạng `*.gradio.live` (hết hạn sau 1 tuần). Giao diện có ô nhập "Ask or create...", nút Submit và các vùng Image, Video để hiển thị kết quả. Mở link đó là các bạn sinh được ảnh và video ngay trên trình duyệt.

Notebook kết thúc với phần Congratulations: các bạn đã xây xong một multi-modal agent hiểu nhiều loại yêu cầu và điều hướng chúng đến đúng model. Gợi ý mở rộng: thử các model T2I, T2V khác; làm hệ thống hiệu quả hơn, ví dụ **dùng một LLM nhẹ riêng cho routing và một LLM mạnh hơn cho QA**. Đây chỉ là prototype, nhưng các kỹ thuật này chính là nền của nhiều agent và chatbot trong production; phần còn lại là tối ưu hiệu năng, dọn code và có **cơ chế fallback** cho mọi tình huống có thể xảy ra.

---

## Lỗi thường gặp và mẹo

- **CUDA out of memory khi load model.** Load ở float16 kèm `variant='fp16'`, bật `enable_attention_slicing()` cho SDXL và `enable_model_cpu_offload()` cho model video. Kiểm tra output có cảnh báo `dtype` bị bỏ qua không; nếu có, dùng `torch_dtype=torch.float16`. Trước khi chạy lại, restart session để chắc bộ nhớ GPU đã trống.
- **Hết RAM khi tải model trên Colab miễn phí.** Đây là giới hạn của gói miễn phí; tài nguyên được cấp thay đổi theo thời điểm. Giữ cả SDXL, model video và LLM cùng lúc khá nặng, nên các bạn có thể làm từng phần, restart giữa các phần. Với việc nghiêm túc, hãy thuê GPU theo giờ từ nhà cung cấp cloud.
- **Tách ô load model.** Đặt việc load model (rất tốn thời gian) vào một ô riêng và các thao tác khác sang ô sau. Khi có lỗi chính tả hay lỗi logic, các bạn không phải chờ tải lại model, prototype nhanh hơn nhiều.
- **OOM là chuyện thường ở quy mô lớn.** Khi huấn luyện model text-to-video lớn, xử lý CUDA out of memory (tìm nút thắt và cách làm hiệu quả hơn) có thể chiếm tới khoảng 20% thời gian.
- **Chọn GPU trong runtime chưa đủ.** Các bạn vẫn phải chuyển model sang GPU bằng `.to('cuda')` (hoặc dùng `device_map`, CPU offload); xem phần hỏi đáp bên dưới.
- **Lấy sai phần output.** Pipeline ảnh trả về object có `.images`, pipeline video trả về `.frames`, pipeline văn bản trả về cấu trúc lồng nhau. Luôn in output ra xem trước khi trích.
- **Khung hình hiển thị sai.** Giá trị pixel trong khoảng 0–1 phải nhân 255 và đổi sang `uint8` trước khi đưa vào `Image.fromarray`.
- **Token Hugging Face.** Dùng Colab Secrets (`HF_TOKEN`) thay vì dán thẳng token vào notebook.

---

## Câu hỏi thường gặp

### Model trên Hugging Face có phải đều là open-weight?

Đúng. Để Hugging Face host model cho người dùng tải về thì model phải **open-weight**. Khi gọi `from_pretrained`, bên dưới là tải toàn bộ model, nên các bạn có thể xem mọi trọng số, thậm chí fine-tune. Cần chú ý **license**: có model cho phép dùng thương mại, có model không.

Access token chủ yếu để xác thực. Với các model lớn có rủi ro nhất định, thường có bước xác thực và chấp nhận điều khoản; ví dụ Meta yêu cầu điền form khi tải Llama.

### Đã chọn GPU T4 trong runtime, sao vẫn phải `.to('cuda')`?

Đổi runtime chỉ cho các bạn **quyền truy cập** accelerator; có GPU không có nghĩa là nó sẽ được dùng. Mọi thứ cuối cùng đều là tensor: model là tensor, prompt qua tokenizer thành chuỗi token biểu diễn bằng số trong tensor. Muốn dùng GPU, TPU hay accelerator nào thì phải **chủ động chuyển tensor sang đó**, và chuyển ngược về CPU nếu muốn tính toán trên CPU (một số tác vụ xử lý dữ liệu vẫn cần chạy trên CPU).

### Có nên checkpoint từng bước inference để chạy tiếp khi lỗi?

Trong thực tế gần như không ai làm vậy:

- Công ty có **GPU chuyên dụng** cho inference, mọi thứ đã được test, và có các giới hạn đầu vào. Ví dụ người dùng dán một đoạn văn rất dài là chuyện thường gặp trong production; text encoder sinh ra chuỗi ID quá dài và hệ thống hỏng. Nên luôn có các kiểm tra đơn giản như cắt bớt hoặc viết lại văn bản.
- Lỗi chủ yếu đến từ **GPU hỏng**, khá phổ biến. Nền tảng giám sát sức khoẻ của tất cả GPU và **chuyển yêu cầu sang GPU khác** khi một GPU hỏng; thường có hàng chục đến hàng trăm GPU chỉ dành cho inference.
- Checkpoint ở inference phức tạp hơn nhiều so với giá trị nó mang lại: tốn thêm bộ nhớ lưu trữ cho mỗi người dùng, trong khi chỉ tiết kiệm vài giây.

### Chọn số bước suy luận thế nào?

**Bắt đầu từ 50**, vì đó là mức DDIM đề xuất và chất lượng gần như không giảm. Rồi xem chất lượng và tốc độ: quá chậm thì giảm dần hoặc chuyển sang model hoạt động tốt với ít bước (ví dụ consistency models); chất lượng chưa tốt thì tăng số bước hoặc đổi model. Có thể vượt 50, nhưng đến một lúc chất lượng gần như không tăng thêm, chỉ chậm đi.

Mỗi prompt không cần số bước khác nhau. Nếu model cho ảnh tốt ở 60 bước với một prompt thì rất có thể cũng tốt với các prompt khác. Trong thực tế người ta chốt một con số rồi giữ cố định.

### Pipeline của Hugging Face làm gì, model làm gì?

```python
class ImageGenerationPipeline():
    def __init__(self, model_id):
        # load model
        self.model = ...
        self.num_inference_steps = 25
    def __call__(self, prompt, num_inference_steps):
        # generate image
        for i in range(num_inference_steps):
            # denoise
            image = self.model(prompt, image)
        return image
```

Pipeline chỉ là một lớp Python: khởi tạo thì load model theo ID; khi gọi với prompt thì chạy vòng `for` qua `num_inference_steps`, mỗi vòng đưa prompt và ảnh trước đó vào model để lấy ảnh đã khử nhiễu, cuối cùng trả về ảnh rõ. Model có thể là bất kỳ model nào; `num_inference_steps` là tham số do phần cài đặt của Hugging Face đặt ra. Ở công cụ khác tên có thể khác (`num_steps`...), nhưng luôn có tham số tương ứng.

### Vì sao huấn luyện bằng cách khử nhiễu lại hiệu quả?

![Diffusion training và inference](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/41-108m32s.jpg)

Trực giác: các bạn muốn một model nhận một ảnh và trả về ảnh **ít nhiễu hơn một chút**. Việc này học được, vì nếu ảnh còn tín hiệu thì mạng nơ-ron học được cách làm nó bớt nhiễu, và các bạn **có sẵn ground truth** (phiên bản ít nhiễu hơn của chính ảnh đó). Có model như vậy rồi, chỉ cần đặt nó vào vòng lặp để khử nhiễu từng bước.

Còn khi bắt đầu từ nhiễu thuần, không có pattern nào?

- Với **text-to-image**, văn bản vẫn điều khiển được dù nhiễu ban đầu hoàn toàn ngẫu nhiên, vì model đã được huấn luyện trên các cặp như vậy: nhiễu thuần cùng mô tả văn bản. Model đã học được rằng với mô tả này, dù đầu vào là nhiễu, nên khử nhiễu theo hướng nào.
- Với **sinh ảnh không điều kiện**, trong lúc huấn luyện cũng có lúc đưa vào nhiễu thuần, nên model học được hướng trừ nhiễu dần đến một ảnh rõ.

![Blog NVIDIA: quỹ đạo khử nhiễu theo thời gian](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/42-111m52s.jpg)

Hình minh hoạ trên blog kỹ thuật của NVIDIA cho thấy model học một **quỹ đạo** (trajectory): bắt đầu từ nhiễu ngẫu nhiên là đứng ở một điểm nào đó, và model biết đi theo hướng nào để đến một ảnh rõ. Về bản chất, model học một **phân phối có điều kiện** dựa trên ảnh nhiễu và văn bản; huấn luyện trên hàng tỉ ví dụ thì model học được cách trừ nhiễu đúng hướng cho mỗi prompt, kể cả khi đầu vào chỉ là nhiễu.

### Vì sao cùng một prompt lại ra ảnh khác nhau?

Từ nhiễu ngẫu nhiên, model "chọn" một trong vô số khả năng. Khi không có văn bản thì hoàn toàn không điều khiển được (vấn đề của các model sinh ảnh rất sớm): lúc ra con chó, lúc ra văn phòng, lúc ra điện thoại, tuỳ dữ liệu huấn luyện; model có xu hướng "lấy trung bình" dữ liệu, nên dữ liệu có nhiều ô tô thì hay ra ô tô. Có văn bản thì bớt ngẫu nhiên vì các bạn nói được "tôi muốn con chó", nhưng vẫn không kiểm soát hết chi tiết.

![ChatGPT sinh hai ảnh chó khác nhau cho cùng một yêu cầu](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/43-119m28s.jpg)

Nếu các bạn yêu cầu ChatGPT "generate an image of a dog", nó thường đưa ra hai ảnh khác nhau, vì bên dưới chạy model hai lần với **hai nhiễu khởi đầu khác nhau**; các bạn hỏi lại thì gần như không thể ra đúng ảnh cũ. Cách để tái tạo đúng kết quả là **cố định random seed** (để nhiễu khởi đầu giống hệt) và đảm bảo quá trình sampling không có tính ngẫu nhiên. Với `diffusers`, các bạn làm được việc này vì các bạn kiểm soát pipeline; ChatGPT không cho người dùng truy cập các thiết lập đó.

### Vì sao `classify_prompt` và `multimodal_agent` dùng hai system prompt khác nhau?

Vì hai chỗ giải hai bài toán khác nhau. Trong `classify_prompt`, mục tiêu là **phân loại**, nên system prompt hướng dẫn phân loại. Trong `multimodal_agent`, đã biết là Q&A nên chỉ cần "You are a helpful assistant." (thậm chí không bắt buộc). `generate_media` thì không cần system prompt, vì model ảnh và video được huấn luyện trên **cặp caption và ảnh/video**, chỉ nhận một mô tả, không được huấn luyện để xử lý system prompt.

### Có cách nào kiểm tra độ an toàn của ảnh sinh ra?

Các bạn có thể tự làm: viết một hàm mới và load một **vision language model** (VLM), ví dụ chọn từ leaderboard vision trên LMArena; dòng **Qwen-VL** là một ứng viên tốt. VLM nhận cả văn bản lẫn ảnh, nên các bạn gửi ảnh vừa sinh kèm chỉ dẫn kiểu "ảnh này có nội dung bạo lực hay nội dung X không". Cách cài rất giống những gì các bạn đã làm: load một model khác và gửi cả nội dung sinh ra lẫn chỉ dẫn.

### Có sửa được ảnh vừa sinh mà không huấn luyện lại không?

Tuỳ model. Model text-to-image ban đầu được huấn luyện trên **cặp ảnh và mô tả**; mô tả không có dạng "hãy sửa", nên yêu cầu kiểu "làm toà nhà to hơn" nằm ngoài phân phối dữ liệu huấn luyện và model không xử lý được. Các model sau này được huấn luyện thêm trên bộ ba **ảnh đầu vào, chỉ dẫn sửa, ảnh đã sửa**, nên sửa được. Hầu hết model ảnh state of the art hiện nay có khả năng này.

![ChatGPT: "can you edit this and make the dog smaller and white"](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/40-99m44s.jpg)

Nếu các bạn gửi ChatGPT yêu cầu "can you edit this and make the dog smaller and white", nó sẽ hiểu các bạn nói về ảnh nào, gửi ảnh cùng chỉ dẫn cho model bên dưới, và model sinh ảnh mới với điều kiện là chỉ dẫn và ảnh cũ. SDXL trong notebook không làm được việc này. Muốn biết model nào có khả năng sửa ảnh, hãy đọc trang dự án, mô tả hoặc paper của model.

### Làm sao để model sinh ảnh đúng thương hiệu hoặc tuân thủ quy định?

Câu trả lời nằm ở **dữ liệu huấn luyện**. Huấn luyện trên tập ảnh lớn, rồi fine-tune trên một tập nhỏ có đặc điểm mong muốn (logo, phong cách...), thì model rất có thể sinh ra loại ảnh đó.

![DreamBooth: Fine Tuning Text-to-Image Diffusion Models for Subject-Driven Generation](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/46-144m56s.jpg)

Ví dụ **DreamBooth** (Google Research): fine-tune model chỉ trên ảnh của một con chó cụ thể, rồi model sinh được con chó đó trong nhiều bối cảnh khác nhau; thay con chó bằng bất cứ thứ gì để tuỳ biến model. Với tuân thủ thì ngược lại: muốn model **không** sinh logo (vì lý do sở hữu trí tuệ) thì đảm bảo dữ liệu huấn luyện không có những ví dụ đó.

Chi phí không cao: bắt đầu từ một model text-to-image tốt, fine-tune trên khoảng 20 ảnh trong khoảng 20 phút. Tuỳ biến model cần ít GPU, miễn dữ liệu chất lượng cao.

### Đánh giá ảnh sinh ra thế nào?

Có ba khía cạnh: **chất lượng**, **đa dạng** và **khớp ảnh-văn bản**.

- Chất lượng: **FID** là metric rất phổ biến, ngay cả các paper sinh ảnh mới nhất vẫn báo cáo FID. FID cũng phản ánh phần nào độ đa dạng.
- Khớp ảnh-văn bản: ảnh phải tuân theo prompt (hỏi chó thì không ra mèo), thường đo bằng **CLIP score**.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 460}}}%%
flowchart LR
    subgraph ITA["Image-text alignment: Use a pre-trained model like CLIP to measure alignment"]
        direction LR
        IMG["(image)"] --> IE
        T3["A train in city"] --> TE
        T2["A boat in lake"] --> TE
        T1["A boat on an ocean"] --> TE
        subgraph CLIP["CLIP model"]
            IE["Image<br/>Encoder"]
            TE["Text<br/>Encoder"]
        end
        IE --> ES["Embedding space"]
        TE --> ES
    end
```

CLIP có không gian embedding chung: prompt đi qua text encoder, ảnh đi qua image encoder, rồi đo khoảng cách giữa hai embedding; khớp tốt thì khoảng cách nhỏ. Lý thuyết ở [mục 13 bài giảng tuần 5](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md#13-đánh-giá-model-text-to-image).

Trong sản phẩm thật, đánh giá diễn ra liên tục cho cả ba chế độ văn bản, ảnh, video:

- **Offline evaluation** trước khi triển khai: mọi thành phần (model ảnh, video, văn bản, và cả cơ chế routing như `classify_prompt`) được đánh giá độc lập; thêm **safety evaluation** để đảm bảo đầu ra an toàn.
- Sau triển khai: **giám sát liên tục** tốc độ sinh và các bất thường, phân tích lỗi trong production để tìm nguyên nhân.

### Diffusion có điền được phần giữa khung hình đầu và cuối của video không?

Được, chỉ cần **huấn luyện model theo cách đó**, và đây là use case phổ biến (Runway có tính năng extend video). Ví dụ muốn tính năng "đưa vài khung hình đầu, model hoàn thành phần còn lại" thì khi huấn luyện, giữ vài khung hình rõ, thêm nhiễu vào các khung hình còn lại và yêu cầu model dự đoán phần nhiễu.

![Emu Video của Meta: Factorizing Text-to-Video Generation by Explicit Image Conditioning](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/45-136m56s.jpg)

**Emu Video** của Meta là tài liệu tốt để hiểu cách huấn luyện model vượt ra ngoài text-to-video thuần, gồm nối tiếp video, inpainting, outpainting...

Model sinh video hiện nay cũng không còn dùng CNN: chúng dựa trên **transformer thuần**, phần lớn công ty đã bỏ hẳn các lớp convolution, rất giống sinh văn bản.

### Sao `diffusers` không tự chuyển latent về CPU sau mỗi bước?

Khi trực quan hoá cả 50 bước (phần 2.4), các bạn phải tự chuyển latent tensor sang CPU sau mỗi bước để tránh đầy bộ nhớ GPU. Những thứ chưa có đồng thuận về cách làm tốt nhất thường không được thư viện cung cấp; mỗi nhóm muốn làm khác nhau tuỳ hạ tầng và thuật toán. Các hệ thống production lớn thậm chí không dùng diffusion pipeline của thư viện: họ có model riêng và tự tối ưu việc di chuyển tính toán giữa các accelerator.

Tương tự, việc model này trả về NumPy array còn model khác trả về ảnh PIL là do các thư viện xử lý ảnh có giả định khác nhau khi được viết ra. Ngay cả NumPy và PyTorch, vốn rất giống nhau, cũng có hàm cùng tên nhưng khác hành vi. Hãy luôn kiểm tra kiểu dữ liệu đầu ra.

### Ảnh biến thành mô hình 3D là công nghệ gì?

Có hẳn chủ đề **text-to-3D**, giống text-to-image và text-to-video: đầu vào là văn bản, đầu ra là tài nguyên 3D. Cũng có **image-to-3D**. Các bài toán này chỉ khác nhau ở đầu vào và đầu ra.

![Paper Shap-E: Generating Conditional 3D Implicit Functions (arXiv 2305.02463)](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/48-150m24s.jpg)

Ví dụ là **Shap-E** của OpenAI (arXiv 2305.02463), một model text-to-3D nay đã khá cũ, dùng diffusion. Khác biệt chính là dữ liệu (văn bản vào, 3D ra) và cần một cách biểu diễn hoặc tokenizer cho dữ liệu 3D.

![Trang Image-to-3D trên Hugging Face](tai-lieu/11-xay-dung-agent-da-phuong-thuc-sinh-anh-video/slides/49-152m16s.jpg)

Trong thực tế, đi từ ảnh sang 3D phổ biến và hiệu quả hơn, nên người ta thường dựng pipeline **text → image → 3D**. Hugging Face có trang riêng cho text-to-3D và image-to-3D cùng danh sách model.

### Khi nào dùng Hugging Face, Ollama, LangChain hay PyTorch?

Câu hỏi đầu tiên là các bạn làm việc với **văn bản** hay **ảnh, video**:

- Văn bản: thư viện `transformers` của Hugging Face (như bốn project đầu), hoặc inference engine như Ollama để chạy model huấn luyện sẵn.
- Ảnh và video: `diffusers` của Hugging Face, như trong bài này, để load, chạy hoặc fine-tune các model open-weight.
- **LangChain** tập trung vào **agent**: công cụ để xây và triển khai agent, không phải để huấn luyện hay xây model.
- PyTorch là tầng thấp bên dưới tất cả, dùng khi các bạn cần tự cài hoặc huấn luyện model.
- Các nhà cung cấp inference như Together AI có sẵn nhiều model ảnh, VLM, text-to-image qua API.

Tóm lại, xác định các bạn đang xây gì (agent, model văn bản, hay sinh ảnh/video) rồi chọn công cụ tương ứng.

---

## Tóm tắt

- **Multi-modal agent** = một router LLM quyết định yêu cầu là Q&A, sinh ảnh hay sinh video, rồi gọi đúng model, giống cách ChatGPT chuyển yêu cầu sinh ảnh sang model ảnh.
- **Text-to-image:** `DiffusionPipeline.from_pretrained('stabilityai/stable-diffusion-xl-base-1.0')`, gọi `pipe_img(prompt).images[0]`. Pipeline tải text encoder, tokenizer, config và safetensors (khoảng 10 GB); vòng lặp khử nhiễu đã được `diffusers` cài sẵn.
- **Số bước suy luận:** DDPM dùng 1000 bước, DDIM giảm còn khoảng 50; SDXL mặc định 50 bước. 5 bước không dùng được, 30 chưa bằng 50, trên 50 cải thiện không đáng kể. Consistency models giảm xuống vài bước hoặc 1 bước.
- **Bộ nhớ:** float16 (2 byte/tham số thay vì 4) với `variant='fp16'`, `enable_attention_slicing()`, `enable_model_cpu_offload()`; attention O(S²) là nút thắt, FlashAttention là lời giải phổ biến. Kiểm tra cảnh báo `dtype` bị bỏ qua (dùng `torch_dtype`). Tách ô load model riêng.
- **Text-to-video:** về lý thuyết khác text-to-image chủ yếu ở patchify (thêm chiều thời gian) của DiT. Notebook dùng `damo-vilab/text-to-video-ms-1.7b` (một 3D U-Net) với `DPMSolverMultistepScheduler`; 16 khung hình, 25 bước, khoảng 1 phút, shape (16, 256, 256, 3). Nhân 255 và đổi `uint8` để xem khung hình, `export_to_video` ra MP4, `Video(..., embed=True)` để xem. Muốn video đẹp hơn chỉ cần đổi model.
- **Agent:** `gemma-3-1b-it` qua `pipeline("text-generation")`; `generate_media` cho ảnh/video, `llm_generate` cho văn bản; `classify_prompt` yêu cầu trả `{"type", "expanded_prompt"}` với temperature 0.2, trích bằng regex, fallback về `qa`; `multimodal_agent` điều hướng; Gradio `gr.Blocks` với ba đầu ra văn bản, ảnh, video.
- **Mở rộng:** cố định seed để tái tạo kết quả; sửa ảnh, điền khung hình hay tuỳ biến thương hiệu (DreamBooth) đều là chuyện cách huấn luyện và dữ liệu; kiểm tra an toàn bằng VLM; đánh giá bằng FID và CLIP score; text-to-3D và image-to-3D cùng một khuôn với dữ liệu khác.

---

[← Bài trước](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md) · [Mục lục](README.md) · [Bài tiếp →](12-phan-tich-10-du-an-ai-thuc-te.md)
