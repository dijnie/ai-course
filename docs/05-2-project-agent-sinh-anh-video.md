# Deep Dive Project 5: Build a Multi-modal Generation Agent — Hướng dẫn chi tiết

[← Bài trước](05-1-ly-thuyet-sinh-anh-video.md) · [Mục lục](README.md) · [Bài tiếp →](06-demo-capstone.md)

- **Nguồn:** video `Session 5: Project 5 Build a Multi-modal Generation Agent.mp4` (2 giờ 44 phút), buổi deep dive cuối cùng của khoá, diễn ra sau bài giảng tuần 5. Màn hình cho thấy buổi học diễn ra ngày thứ Bảy 8/11/2025, một ngày trước demo day của capstone project. Giảng viên chạy notebook `multimodal_agent.ipynb` của Project 5 trên Google Colab (GPU T4 miễn phí): sinh ảnh bằng Stable Diffusion XL, sinh video bằng `damo-vilab/text-to-video-ms-1.7b`, rồi ghép hai model này với một LLM nhỏ (Gemma 3 1B) làm router để có một agent đa phương thức, cuối cùng bọc bằng giao diện Gradio. Colab nhiều lần hết RAM hoặc GPU nên phần sinh ảnh không chạy được trực tiếp; giảng viên cho xem ảnh chụp kết quả đã chạy trước buổi học. Từ phút 86 là phần thông báo cuối khoá, từ phút 95 đến hết là hỏi đáp.
- **Lý thuyết liên quan:** bài giảng tuần 5 nằm ở [Week 5: Image và Video Generation](05-1-ly-thuyet-sinh-anh-video.md) (diffusion, U-Net/DiT, sampling, đánh giá, text-to-video). Router dựa trên mẫu routing ở [mục 5.2 bài giảng tuần 3](03-1-ly-thuyet-agent.md#52-routing). Bài này chỉ nhắc lại ngắn gọn và dẫn link khi cần.
- **Slide:** 50 ảnh chụp màn hình trong thư mục `slides/`, tên file có dạng `số thứ tự - mốc thời gian trong video`, sắp theo mạch bài học. Vài ảnh được xếp theo chủ đề nên mốc thời gian không tăng dần (ví dụ kết quả thí nghiệm số bước suy luận ở phút 53 được đặt cạnh đoạn code viết ở phút 22). Đã che Hugging Face token trong ô `login(...)`, avatar tài khoản trên trình duyệt, Colab và ChatGPT, và link chia sẻ Gradio. Đã bỏ các khung hình có trang quản lý access token, trang tìm kiếm Google có avatar, thanh lịch sử chat của ChatGPT, bảng tính capstone có tên học viên và bình luận có tên người khác.
- **Transcript:** phiên âm tự động bằng Whisper, nằm trong `tai-lieu/05-2-project-agent-sinh-anh-video/transcript.txt` và `tai-lieu/05-2-project-agent-sinh-anh-video/transcript.json` (có mốc thời gian). Nhiều từ bị nghe sai, ví dụ "chagepit/trackypity/JADGPT" là ChatGPT, "Open Air" là OpenAI, "sorta model" là model Sora, "Kerzur/Keraset/Kercer" là Cursor, "call app/Cola/Kola" là Colab, "a game face/Hugging phase/Pagging Face/Hagen-Face/Hocking phase" là Hugging Face, "coin" là Qwen, "decibel diffusion/Estable Diffusion" là Stable Diffusion, "stable diffusion Excel" là Stable Diffusion XL (SDXL), "texting folder/texting coder" là text encoder, "unit" là U-Net, "DIT" là DiT, "DDIN" là DDIM, "Kuda out of memory/CUDAI-acob memory" là CUDA out of memory, "attentionless list" là attention slicing, "numinferencing steps/num in parents' steps" là `num_inference_steps`, "pipe bit" là `pipe_vid`, "feed frames/with frames" là `vid_frames`, "gm3 1b" là `gemma-3-1b-it`, "neuron dragon" là neon dragon, "Clippascope" là CLIP score, "image in order" là image encoder, "we got dream with/this remove" là DreamBooth, "EMU 3" là Emu Video, "one way and well" là Runway, "LMRN" là LMArena, "LAMO" là Llama, "Lanchain" là LangChain, "open-era's model" là model của OpenAI (Shap-E), "money tour" là monitor, "Genoa" là GenAI, "web coding" là vibe coding. Bài này đã sửa theo màn hình.
- **Code:** các đoạn code dưới đây được dựng lại từ màn hình. Notebook là bản template có các ô `YOUR CODE HERE`; giảng viên điền lời giải (nhiều đoạn dán từ bản solution) và đôi khi sửa lại khi gặp lỗi. Bài ghi lại phiên bản cuối thấy trên màn hình. Chỗ nào chỉ thấy một phần thì có ghi chú.

## Mục lục

1. [Mở đầu và ôn lại lý thuyết tuần 5](#1-mở-đầu-và-ôn-lại-lý-thuyết-tuần-5) (00:00)
2. [Project 5 và ví dụ routing trong ChatGPT](#2-project-5-và-ví-dụ-routing-trong-chatgpt) (05:00)
3. [Chuẩn bị môi trường trên Google Colab](#3-chuẩn-bị-môi-trường-trên-google-colab) (07:30)
4. [Text-to-image: load Stable Diffusion XL](#4-text-to-image-load-stable-diffusion-xl) (12:00)
5. [Sinh ảnh, DDPM/DDIM và số bước suy luận](#5-sinh-ảnh-ddpmddim-và-số-bước-suy-luận) (16:00)
6. [CUDA out of memory: float16, attention slicing, FlashAttention](#6-cuda-out-of-memory-float16-attention-slicing-flashattention) (24:30)
7. [Hỏi đáp giữa giờ](#7-hỏi-đáp-giữa-giờ) (37:30)
8. [Text-to-video](#8-text-to-video) (56:30)
9. [Multimodal generation agent](#9-multimodal-generation-agent) (71:00)
10. [Giao diện Gradio](#10-giao-diện-gradio) (85:30)
11. [Thông báo cuối khoá](#11-thông-báo-cuối-khoá) (86:30)
12. [Hỏi đáp](#12-hỏi-đáp) (95:00)
13. [Tóm tắt nhanh](#13-tóm-tắt-nhanh)

---

## 1. Mở đầu và ôn lại lý thuyết tuần 5

Đây là buổi deep dive cuối cùng. Giảng viên nói ông có "cảm xúc lẫn lộn": vui vì cả lớp đã đi hết các project, nhưng tiếc vì đây là buổi cuối. Phần thông báo và lời chào được để dành đến cuối buổi.

Bốn tuần đầu khoá học tập trung vào LLM và **sinh văn bản**, vì phần lớn ứng dụng và startup AI hiện nay dựa trên sinh văn bản. Nhưng còn một mảng khác là **sinh ảnh và video**. Các công ty thiên về sáng tạo như Adobe, Canva và nhiều startup dịch vụ sáng tạo dựa chủ yếu vào nhóm kỹ thuật này. Project 5 tên là "multi-modal generation agent", nhưng cốt lõi của nó là sinh ảnh và video.

![Bài giảng tuần 5 trên Excalidraw: mục lục các phần đã học](tai-lieu/05-2-project-agent-sinh-anh-video/slides/01-03m28s.jpg)

Nhắc lại nhanh những gì bài giảng đã đi qua (chi tiết ở [bài giảng tuần 5](05-1-ly-thuyet-sinh-anh-video.md)):

- Các kỹ thuật sinh ảnh: VAE, GAN, autoregressive, và cuối cùng là **diffusion model**, hướng cho chất lượng cao nhất hiện nay (một số công ty dùng thêm kỹ thuật lai, nhưng có thể coi diffusion là state of the art).
- **Text-to-image** chỉ thêm văn bản vào để điều khiển việc sinh ảnh.
- Kiến trúc U-Net và DiT, forward/backward pass, quá trình diffusion thuận và ngược, và **diffusion sampling**.

Khi chuyển sang code, ta không cần lo nhiều chi tiết như vậy. U-Net giờ hiếm khi được dùng, ngành đã chuyển sang **DiT**, tức là kiến trúc transformer. Và cũng như các project trước, đã có nhiều thư viện trừu tượng hoá sẵn, nên không cần tự cài DiT. Project này dùng model đã huấn luyện sẵn, load nó lên, xem text-to-image hoạt động thế nào, và đặc biệt là hiểu rõ hơn **quá trình sampling**.

![Diffusion training và diffusion inference](tai-lieu/05-2-project-agent-sinh-anh-video/slides/02-05m04s.jpg)

**Ôn lại sampling.** Sau khi huấn luyện xong, quá trình sampling bắt đầu từ **nhiễu thuần tuý**. Model được huấn luyện để khử nhiễu từng bước: đưa ảnh nhiễu vào, model dự đoán nhiễu, lấy đầu vào trừ đi nhiễu dự đoán thì được ảnh ít nhiễu hơn, rồi lặp lại. Paper DDPM gốc đề xuất **1000 bước** để đi từ nhiễu đến ảnh rõ. Vì sinh một ảnh mất quá lâu, nhiều công trình sau đó tập trung vào hiệu quả, ví dụ paper **DDIM** cho phép chỉ cần khoảng **50 bước**, và các công trình sau nữa còn giảm thêm. Cũng như top-p hay top-k sampling ở LLM, vòng lặp này đã được Hugging Face cài sẵn. Lý thuyết ở [mục 11 bài giảng tuần 5](05-1-ly-thuyet-sinh-anh-video.md#11-bước-4-diffusion-sampling).

---

## 2. Project 5 và ví dụ routing trong ChatGPT

![Trang GitHub của Project 5: mục tiêu học và lộ trình](tai-lieu/05-2-project-agent-sinh-anh-video/slides/03-05m52s.jpg)

Theo notebook, project gồm:

- Dùng model **text-to-image** để sinh ảnh từ văn bản.
- Sinh đoạn clip ngắn bằng model **text-to-video**.
- Xây một **multi-modal agent** trả lời câu hỏi thông thường và điều hướng các yêu cầu sinh media.
- Xây giao diện **Gradio** đơn giản để tương tác với agent.

**Lộ trình:** 1. Environment setup, 2. Text-to-Image, 3. Text-to-Video, 4. Multimodal Agent, 5. Gradio UI, 6. Celebrate.

Phần text-to-image và text-to-video chủ yếu là thử các hyperparameter để xem chúng tạo khác biệt gì. Cuối cùng, ta ghép tất cả lại và thêm một **router** (có thể là một LLM nhẹ): người dùng hỏi gì cũng được, yêu cầu thuần văn bản thì trả lời bằng văn bản, yêu cầu sinh ảnh thì sinh ảnh, yêu cầu sinh video thì sinh video.

![ChatGPT: "how are you?" trả về văn bản, "generate an image of a dog" trả về ảnh](tai-lieu/05-2-project-agent-sinh-anh-video/slides/04-06m56s.jpg)

Giảng viên minh hoạ bằng ChatGPT. Hỏi "how are you?" thì nhận về văn bản, vì bản chất câu hỏi chỉ cần văn bản. Hỏi "generate an image of a dog" thì giao diện khác hẳn và trả về ảnh. Bên dưới có một cơ chế hoặc model xác định đây là yêu cầu sinh ảnh, và yêu cầu không còn được gửi đến model GPT-5 như trước mà đến một model ảnh (giảng viên đoán là GPT Image, model ảnh mới của OpenAI, nhưng không chắc OpenAI làm gì bên dưới).

![ChatGPT từ chối sinh video và gợi ý dùng Runway, Pika hoặc Stable Video Diffusion](tai-lieu/05-2-project-agent-sinh-anh-video/slides/05-07m12s.jpg)

Khi yêu cầu "generate a video of a dog", ChatGPT trả lời không thể trực tiếp sinh hay render video. Hệ thống ta xây trong project, tuy đơn giản hơn nhiều, lại làm được việc này.

---

## 3. Chuẩn bị môi trường trên Google Colab

![Phần 1 - Environment Setup của notebook trên Colab](tai-lieu/05-2-project-agent-sinh-anh-video/slides/06-08m40s.jpg)

Giảng viên tải project về và mở trong Cursor, nhưng chạy trên **Google Colab**, vì model sinh ảnh và video nặng hơn nhiều và cần GPU mạnh. Ông lưu ý trước: trong buổi này có lúc sẽ cài cách đơn giản trước, gặp vấn đề hiệu năng rồi mới quay lại sửa. Việc này là có chủ ý.

Các bước trong notebook:

1. Mở project trong Google Colab.
2. Tạo tài khoản Hugging Face và tạo access token ở `huggingface.co/settings/tokens`.
3. Dán token vào ô bên dưới để đăng nhập.
4. Bật GPU trong Colab: **Runtime → Change runtime type → GPU**.

**Chọn model trên Hugging Face.** Tìm "text to image models" trên Hugging Face sẽ ra danh sách rất nhiều model. Giảng viên khuyên nên thử vài model: FLUX (đặc biệt các bản mới) rất tốt, các model Qwen "luôn tuyệt vời", Stable Diffusion, và nhiều model khá độc đáo. Mỗi trang model có hướng dẫn và model ID để dùng. Một số model yêu cầu đăng nhập, và để đăng nhập Hugging Face thì cần token. Giảng viên làm trực tiếp: vào **Access Tokens**, làm mới (refresh) một token cũ, sao chép và dán vào notebook.

![Đăng nhập Hugging Face, import thư viện và kiểm tra GPU (token đã được che)](tai-lieu/05-2-project-agent-sinh-anh-video/slides/07-11m36s.jpg)

```python
from huggingface_hub import login

login(token="hf_...")   # dán token của bạn (trên ảnh đã che)
```

```python
import torch, diffusers, transformers, os, random, gc
print('torch', torch.__version__, '| CUDA:', torch.cuda.is_available())
# torch 2.8.0+cu126 | CUDA: True
```

- `torch`: các thao tác PyTorch cơ bản.
- `transformers`: thư viện của Hugging Face đã dùng ở các project trước, ở đây dùng để load LLM làm router.
- `diffusers`: có thể coi là "phiên bản sinh ảnh và video của transformers" do Hugging Face cung cấp, dùng để load và chạy model diffusion.
- `os`, `random`, `gc`: tiện ích nhỏ.

Trên Colab hầu hết thư viện đã có sẵn. Kết quả `CUDA: True` nghĩa là đang chạy trên GPU. Giảng viên kiểm tra lại **Change runtime type**: đã chọn **T4**.

> **Lưu ý từ người biên soạn:** không nên viết token trực tiếp vào notebook như trên màn hình, nhất là khi notebook được chia sẻ hoặc ghi hình. Có thể lưu token vào mục Secrets của Colab với tên `HF_TOKEN` (cảnh báo trong output ở mục 4 cũng gợi ý cách này).

---

## 4. Text-to-image: load Stable Diffusion XL

Notebook chọn **Stable Diffusion XL (SDXL)** của Stability AI, một model diffusion mã nguồn mở cho ảnh chất lượng cao và chi tiết, inference tương đối hiệu quả so với các phiên bản trước. Tài liệu `diffusers` ở `huggingface.co/docs/diffusers/main/index`.

![Model architecture: diffusion input-output với text encoder](tai-lieu/05-2-project-agent-sinh-anh-video/slides/08-15m12s.jpg)

Phiên bản đầu tiên giảng viên viết:

```python
from diffusers import DiffusionPipeline
# Define the Stable Diffusion XL model ID from Hugging Face and load the pre-trained model

model_id = 'stabilityai/stable-diffusion-xl-base-1.0'
pipe_img = DiffusionPipeline.from_pretrained(model_id)\
    .to('cuda' if torch.cuda.is_available() else 'cpu')
```

- `DiffusionPipeline.from_pretrained(...)` dùng để load pipeline sinh ảnh đã huấn luyện, rất giống `from_pretrained` khi làm với văn bản.
- Mặc định model nằm trên CPU nên rất chậm; `.to('cuda')` chuyển model sang GPU của Colab nếu có, nếu không thì dùng CPU.
- Load mất khá lâu vì các model này có hàng tỉ tham số, trọng số nặng nhiều GB.

![Pipeline đang tải các thành phần: text encoder, tokenizer, config, safetensors](tai-lieu/05-2-project-agent-sinh-anh-video/slides/09-16m56s.jpg)

Trong lúc chờ, giảng viên giải thích những gì pipeline đang tải về:

- **Text encoder** (và tokenizer của nó): mô tả văn bản đi qua text encoder (thường được huấn luyện riêng), đầu ra là một chuỗi vector. Chuỗi vector này cùng với nhiễu thuần tuý đi vào diffusion model. Đây là cách văn bản điều khiển việc sinh ảnh (xem [mục 9 bài giảng tuần 5](05-1-ly-thuyet-sinh-anh-video.md#9-bước-2-kiến-trúc-model--u-net-và-dit)).
- Các file config chứa hyperparameter của model.
- Các file safetensors chứa trọng số thật, thường cần khoảng 10 GB dung lượng.

---

## 5. Sinh ảnh, DDPM/DDIM và số bước suy luận

### Sinh một ảnh

![Phần 2.2 Generate an image và 2.3 Experimenting with inference steps](tai-lieu/05-2-project-agent-sinh-anh-video/slides/10-19m44s.jpg)

```python
# Generate and display an image from a text prompt using the loaded pipeline
prompt = 'cinematic photograph of a futuristic neon cityscape at dusk, 35mm lens'
image = pipe_img(prompt).images[0]
image
```

- Prompt giống trong bản solution sẽ phát hành, để thống nhất. Giảng viên nhờ ChatGPT viết ra một prompt ngẫu nhiên.
- Hugging Face đã trừu tượng hoá toàn bộ vòng lặp: đưa đầu vào cho model, trừ nhiễu, lấy ảnh ít nhiễu hơn, đưa lại vào model... Ai muốn biết cách cài có thể đọc mã nguồn của diffusion pipeline, vòng lặp đó "rất đơn giản".
- Pipeline có thể trả về nhiều thứ và làm việc theo batch, nên lấy `.images[0]`.

Khi gọi `pipe_img(prompt)`: prompt đi qua text encoder thành chuỗi vector; chuỗi vector cùng model đi vào một vòng lặp bắt đầu từ nhiễu ngẫu nhiên; mỗi bước khử nhiễu một chút, ảnh rõ dần và ngày càng khớp với câu mô tả. Số bước của vòng lặp là cố định và phụ thuộc vào cách model được huấn luyện.

### DDPM và DDIM

![Paper DDPM (arXiv 2006.11239): T = 1000 bước](tai-lieu/05-2-project-agent-sinh-anh-video/slides/11-20m24s.jpg)

- **DDPM** (arXiv 2006.11239) là paper đưa diffusion model sinh ảnh đạt chất lượng hợp lý. Dựa trên lý thuyết, paper đặt **T = 1000** bước khử nhiễu.
- **DDIM** (arXiv 2010.02502) chỉ thay đổi quá trình inference để đi từ 1000 bước xuống **50 bước**, nhanh và hiệu quả hơn rất nhiều.

![Paper DDIM: Table 2, reconstruction error theo số bước S trên CIFAR-10](tai-lieu/05-2-project-agent-sinh-anh-video/slides/12-21m12s.jpg)

Giảng viên chỉ vào Table 2 của DDIM: reconstruction error trên tập test CIFAR-10 theo số bước S.

| S | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|----|----|----|-----|-----|-----|------|
| Error | 0.014 | 0.0065 | 0.0023 | 0.0009 | 0.0004 | 0.0001 | 0.0001 |

Nhiều bước hơn thì sai số thấp hơn, ảnh rõ hơn, nhưng có **đánh đổi giữa chất lượng và chi phí, thời gian**. Theo giảng viên, 50 là con số hợp lý. (Bảng này đo sai số khi mã hoá rồi tái tạo ảnh qua S bước, không phải trực tiếp đo chất lượng ảnh sinh ra.)

Thanh tiến trình khi sinh ảnh hiển thị **50** bước. Giảng viên nói pipeline mặc định dựa trên DDIM với 50 bước. *(Ghi chú của người biên soạn: theo hiểu biết của tôi, scheduler mặc định trong config của `stable-diffusion-xl-base-1.0` là `EulerDiscreteScheduler` chứ không phải DDIM; giá trị mặc định 50 bước thì đúng.)*

### Thí nghiệm số bước suy luận (2.3)

Số bước càng tăng thì ảnh càng đẹp; số bước càng giảm thì ảnh kém hơn nhưng sinh nhanh hơn. Notebook gợi ý thử 10, 25 và 50 bước; để buổi live nhanh hơn, giảng viên dùng **5, 15 và 30**. Phần vẽ hình đã có sẵn, chỉ cần cài phần lõi.

![Code thí nghiệm với steps_list = [5, 15, 30]](tai-lieu/05-2-project-agent-sinh-anh-video/slides/13-52m48s.jpg)

```python
import matplotlib.pyplot as plt

# Generate an image for different values of num_inference_steps (e.g., 10, 25, 50)
images = []

prompt = "cinematic photograph of a futuristic neon cityscape at dusk, 35mm lens"
steps_list = [5, 15, 30]  # try changing these values

for steps in steps_list:
    image = pipe_img(prompt=prompt, num_inference_steps=steps, guidance_scale=7.5)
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
- `guidance_scale`: giảng viên không đi sâu, gợi ý đọc paper **Classifier-Free Diffusion Guidance** để hiểu "guidance" là gì.
- Trên ảnh chụp, dòng `image = pipe_img(...)` chưa có `.images[0]` như ô trước. Nếu chạy đúng như vậy, `image` sẽ là object output chứ không phải ảnh, nên cần thêm `.images[0]` (giảng viên không chạy được ô này trong buổi học).
- Tên tham số thay đổi theo phiên bản và công cụ. Cách tốt nhất là tra tài liệu, giảng viên nói chính ông cũng không thuộc hết các tên này.
- Phần 2.4 (optional, trực quan hoá quá trình diffusion qua 50 bước) không làm trong buổi học; logic giống hệt, chỉ là duyệt qua tất cả các bước.

**Kết quả (phút 53).** Colab liên tục sập nên giảng viên cho xem ảnh chụp kết quả đã chạy trước buổi học:

![Kết quả với 5, 15 và 30 bước](tai-lieu/05-2-project-agent-sinh-anh-video/slides/14-53m52s.jpg)

![Ảnh sinh với 50 bước khử nhiễu, độ phân giải cao](tai-lieu/05-2-project-agent-sinh-anh-video/slides/15-54m16s.jpg)

- **50 bước:** ảnh độ phân giải cao, chất lượng khá tốt. Đây là đầu ra mong đợi.
- **30 bước** không bằng 50: một số vùng chưa rõ. **15 bước** kém hơn nữa, **5 bước** thì chất lượng không chấp nhận được. Nếu in ra bước 1 hoặc 2 thì chỉ thấy nhiễu thuần.
- Vượt quá 50 bước có thể đẹp hơn nhưng không đáng kể. **50 là chuẩn hay dùng trong thực tế.**

---

## 6. CUDA out of memory: float16, attention slicing, FlashAttention

Lần chạy đầu báo lỗi **CUDA out of memory**, như giảng viên đã dự đoán: model lớn, GPU miễn phí không đủ mạnh, nên load kiểu mặc định sẽ không chạy được. Hai cách làm hiệu quả hơn:

### Load với độ chính xác thấp hơn

Mặc định model mạng nơ-ron (cả LLM lẫn diffusion) được lưu ở **float32**, tức mỗi tham số tốn 4 byte. Đặt `dtype` thành **float16** thì mỗi tham số chỉ còn 2 byte: model cần 20 GB bộ nhớ thì giờ chỉ còn khoảng 10 GB. Điều này rất quan trọng, vì GPU tốt nhất như H100 cũng chỉ có khoảng 80 GB, và còn cần chừa bộ nhớ cho quá trình sinh. Giảng viên nhắc tới tham số `variant` nhưng không giải thích; ý chính là load ở kiểu độ chính xác thấp hơn.

### Attention hiệu quả hơn

Attention có độ phức tạp tăng theo bình phương độ dài chuỗi (S²). Ảnh và video được chuyển thành chuỗi vector để transformer xử lý; với ảnh, video độ phân giải cao thì chuỗi rất dài, nên tính attention score trong DiT tốn nhiều thời gian và bộ nhớ. **Attention thường là nút thắt cổ chai.**

![Paper FlashAttention-3 (arXiv 2407.08608)](tai-lieu/05-2-project-agent-sinh-anh-video/slides/16-28m56s.jpg)

- **FlashAttention** là công trình mà nhiều công ty dựa vào trong thực tế; hiện có FlashAttention-3 (arXiv 2407.08608). Paper khó nếu không có nền tảng phần cứng: nó khai thác đặc điểm thiết kế của GPU ở tầng rất thấp để attention hiệu quả hơn. Ngoài ra còn các biến thể làm attention tuyến tính.
- Trong thực tế, gần như luôn phải dùng attention hiệu quả, cả khi huấn luyện lẫn khi dùng model; nếu không, model quá đắt hoặc thậm chí không load nổi.
- Theo giảng viên, đây là lý do độ dài video do các công ty sinh ra bị giới hạn: ban đầu 2 giây, rồi 5 giây, và ông cho rằng hiện chưa công ty nào sinh trực tiếp bằng foundation model quá khoảng 10 giây. Attention là nút thắt, model lớn và bộ nhớ GPU có hạn.

Phiên bản load cuối cùng:

![Load SDXL với float16, variant fp16 và attention slicing](tai-lieu/05-2-project-agent-sinh-anh-video/slides/17-41m20s.jpg)

```python
from diffusers import DiffusionPipeline
# Define the Stable Diffusion XL model ID from Hugging Face and load the pre-trained model

model_id = 'stabilityai/stable-diffusion-xl-base-1.0'
pipe_img = DiffusionPipeline.from_pretrained(model_id, dtype=torch.float16, variant='fp16')\
    .to('cuda' if torch.cuda.is_available() else 'cpu')
pipe_img.enable_attention_slicing()
```

`enable_attention_slicing()` bật attention slicing; giảng viên chỉ giải thích ở mức cao là giúp attention hiệu quả hơn. Ông restart session để chắc bộ nhớ trống rồi chạy lại.

> **Quan sát từ màn hình:** output của ô này có dòng cảnh báo `Keyword arguments {'dtype': torch.float16} are not expected by StableDiffusionXLPipeline and will be ignored.`, nghĩa là phiên bản `diffusers` trên Colab lúc đó đã **bỏ qua** tham số `dtype`. *(Ghi chú của người biên soạn: với các phiên bản `diffusers` phổ biến, tham số đúng là `torch_dtype=torch.float16`. Việc `dtype` bị bỏ qua có thể là một phần lý do Colab liên tục hết bộ nhớ.)* Ô load model text-to-video ở mục 8 cũng hiện cảnh báo tương tự.

### Best practice: tách ô load model

Giảng viên rút ra một kinh nghiệm (và thừa nhận lúc đầu không làm theo): **đặt việc load model, vốn rất tốn thời gian, vào một ô riêng**, thậm chí không chuyển sang CUDA trong ô đó. Các thao tác khác để sang ô sau. Nếu có lỗi chính tả hay lỗi gì đó thì không phải chờ tải lại model, prototype nhanh hơn.

Dù vậy Colab vẫn sập nhiều lần (hết RAM khi tải model). Giảng viên cho rằng đó là giới hạn của bản Colab miễn phí; có lúc Colab cấp GPU mạnh hơn và mọi thứ chạy dễ dàng. Ông kể khi huấn luyện foundation model text-to-video ở Adobe, ông mất khoảng 20% thời gian xử lý lỗi CUDA out of memory: phải tìm ra nút thắt và cách làm hiệu quả hơn.

---

## 7. Hỏi đáp giữa giờ

Trong lúc chờ model tải, giảng viên nhận câu hỏi liên quan đến text-to-image.

### Model trên Hugging Face có phải đều là open-weight?

Đúng. Một thư viện như Hugging Face muốn host model để người dùng tải về thì model đó phải **open-weight**. Khi gọi `from_pretrained`, bên dưới là tải toàn bộ model, nên ta có thể xem mọi trọng số, thậm chí fine-tune. Cần chú ý **license**: có model cho phép dùng thương mại, có model không.

**Access token để làm gì?** Chủ yếu để xác thực. Với các model lớn có rủi ro nhất định, thường luôn có bước xác thực và chấp nhận điều khoản; ví dụ khi Meta phát hành Llama cũng yêu cầu điền form.

### Đã chọn GPU T4 trong runtime, sao vẫn phải `.to('cuda')`?

Vẫn phải làm. Đổi runtime chỉ cho ta **quyền truy cập** accelerator. Việc có GPU (trên cloud hay vật lý) không có nghĩa là nó sẽ được dùng. Mọi thứ cuối cùng đều là tensor: model là tensor, câu prompt qua tokenizer thành chuỗi token biểu diễn bằng số trong tensor. Muốn dùng GPU, TPU hay accelerator nào thì phải **chủ động chuyển tensor sang đó**, và chuyển ngược về CPU nếu muốn tính toán trên CPU (một số tác vụ xử lý dữ liệu thỉnh thoảng cần chạy trên CPU).

### Có checkpoint từng bước để khi lỗi thì chạy tiếp từ bước hỏng?

Câu hỏi về inference cho người dùng (pipeline RAG hay sinh ảnh hỏng giữa chừng). Theo giảng viên, trong thực tế việc này hiếm khi xảy ra:

- Công ty có **GPU chuyên dụng** cho inference, mọi thứ đã được test, và có các giới hạn như bỏ hoặc xử lý chuỗi token vượt độ dài cho phép. Người dùng dán cả đoạn văn rất dài là chuyện thường gặp trong production; text encoder sinh ra chuỗi ID rất dài và hệ thống hỏng. Nên luôn có các câu `if` đơn giản, ví dụ cắt bớt hoặc viết lại văn bản.
- Lỗi chủ yếu đến từ **GPU hỏng**, khá phổ biến. Nền tảng của công ty giám sát sức khoẻ của tất cả GPU và **chuyển yêu cầu sang GPU khác** khi một GPU hỏng; thường có hàng chục đến hàng trăm GPU chỉ dành cho inference.
- Checkpoint ở inference phức tạp hơn nhiều so với giá trị nó mang lại: cần thêm bộ nhớ lưu trữ cho mỗi người dùng, trong khi chỉ tiết kiệm vài giây. Giảng viên chưa thấy ai checkpoint ở inference.

Các công ty sinh ảnh còn đầu tư nhiều vào hiệu quả, nên model triển khai thực tế thường cần **ít hơn 50 bước**.

![Paper Consistency Models (arXiv 2303.01469)](tai-lieu/05-2-project-agent-sinh-anh-video/slides/18-52m16s.jpg)

Giảng viên giới thiệu **Consistency Models** (arXiv 2303.01469, Yang Song, Prafulla Dhariwal, Mark Chen, Ilya Sutskever): đề xuất cách giảm số bước suy luận xuống vài bước, thậm chí **1 bước**. Có nhiều paper tiếp nối cùng mục đích.

---

## 8. Text-to-video

Mọi thứ học với ảnh áp dụng y hệt cho video, chỉ là model được huấn luyện cho video. Model tốt nhất hiện nay vẫn là **DiT**, kiến trúc dựa trên transformer.

![Modify patchify: patchify cho ảnh và cho video](tai-lieu/05-2-project-agent-sinh-anh-video/slides/19-58m32s.jpg)

Khác biệt duy nhất giữa model text-to-image và text-to-video nằm ở **patchify**. Với ảnh, ảnh đi qua patchify thành chuỗi vector. Với video có thêm **chiều thứ ba** (thời gian), nhưng vẫn chia và làm phẳng được, và cuối cùng cũng được chuỗi vector. Phần còn lại (positional encoding, transformer, unpatchify) rất giống nhau. Dữ liệu huấn luyện là video thay cho ảnh, patchifier khác đi, còn kiến trúc model thường rất giống hoặc trùng nhiều. Lý thuyết ở [mục 16 bài giảng tuần 5](05-1-ly-thuyet-sinh-anh-video.md#16-text-to-video-mở-rộng-dit-cho-video).

![Trang model text-to-video-ms-1.7b trên Hugging Face](tai-lieu/05-2-project-agent-sinh-anh-video/slides/20-59m04s.jpg)

Hugging Face cũng có nhiều model text-to-video; giảng viên từng dùng CogVideo và đánh giá rất tốt. Project dùng `damo-vilab/text-to-video-ms-1.7b`.

### 3.1: Load model T2V

![Phần 3 - Text-to-Video và ô load model](tai-lieu/05-2-project-agent-sinh-anh-video/slides/21-57m12s.jpg)

Theo notebook: model T2V mở rộng ý tưởng diffusion từ ảnh tĩnh sang chuỗi chuyển động; thay vì một khung hình, nó tạo một loạt khung hình liên tục thể hiện chuyển động khớp với prompt. Các model này nặng hơn và thường chỉ sinh clip ngắn (khoảng 2–10 giây). Model này dùng scheduler chuyên biệt (`DPMSolverMultistepScheduler`) giúp sampling ổn định và nhanh hơn.

Làm theo best practice ở mục 6, ô đầu tiên chỉ load model:

```python
from diffusers import DiffusionPipeline, DPMSolverMultistepScheduler

video_model_id = 'damo-vilab/text-to-video-ms-1.7b'

# Load the model with FP16 precision for efficiency
pipe_vid = DiffusionPipeline.from_pretrained(video_model_id, dtype=torch.float16, variant='fp16')
```

Ô tiếp theo cấu hình scheduler và tiết kiệm bộ nhớ:

```python
pipe_vid.scheduler = DPMSolverMultistepScheduler.from_config(pipe_vid.scheduler.config)
pipe_vid.enable_model_cpu_offload()
```

(Dòng đầu bị cắt ở mép ô trên màn hình; phần `pipe_vid.scheduler.config` được đọc từ một khung hình khác khi giảng viên cuộn ngang.)

- **Scheduler** là thứ quyết định các bước suy luận: đi từ nhiễu thuần đến ảnh sạch thế nào và mỗi bước nhảy đến timestep nào. Có scheduler đi đều từ timestep 1000 xuống 0, có scheduler nhảy kiểu 1000 → 900 → 700. Giảng viên không đi sâu, chỉ gợi ý tìm hiểu thêm về các loại scheduler.
- Dòng thứ nhất load config của scheduler mà model được huấn luyện cùng; dòng thứ hai là tối ưu hiệu năng.
- Output khi load có cảnh báo `The TextToVideoSDPipeline has been deprecated and will not receive bug fixes or feature updates`.

### 3.2: Sinh một clip

![Ô 3.2 Generate a clip](tai-lieu/05-2-project-agent-sinh-anh-video/slides/22-63m36s.jpg)

```python
# Step 1: Write a text prompt describing the video you want to generate
# Step 2: Run the text-to-video pipeline with your chosen prompt
prompt = "astronaut walking on Mars at sunrise"
vid_frames = pipe_vid(prompt, num_frames=16, num_inference_steps=25).frames[0]
print(vid_frames.shape)
```

![Kết quả: 25 bước trong khoảng 1 phút, shape (16, 256, 256, 3)](tai-lieu/05-2-project-agent-sinh-anh-video/slides/23-65m44s.jpg)

- Prompt cũng lấy từ ChatGPT. Chọn 16 khung hình và 25 bước suy luận.
- Tuỳ thứ pipeline trả về mà cần lấy đúng phần khung hình, ở đây là `.frames[0]`.
- 25 bước mất khoảng **1 phút** ngay trên Colab. Shape **(16, 256, 256, 3)**: 16 khung hình, độ phân giải mặc định 256×256, 3 kênh RGB.

### 3.3: Xem một khung hình

![Ô 3.3 Frame inspection: in giá trị pixel trong khoảng 0–1](tai-lieu/05-2-project-agent-sinh-anh-video/slides/24-66m48s.jpg)

```python
import numpy as np
from PIL import Image

# Step 1: Select one frame from vid_frames (e.g., index 0)
# Step 2: Convert float [0,1] frame to uint8 [0,255]
# Step 3: Display as a PIL image
Image.fromarray(np.array(vid_frames[0] * 255, dtype=np.uint8))
```

In `vid_frames[0]` ra chỉ thấy một mảng số thực, là giá trị pixel trong khoảng **0 đến 1**. Hầu hết thư viện hiển thị cần giá trị trong khoảng **0 đến 255**, nên nhân với 255 và đổi sang kiểu số nguyên (`uint8`). Kết quả là khung hình đầu tiên: phi hành gia trên sao Hoả.

### 3.4 và 3.5: Xuất MP4 và xem video

![Ô 3.4 export_to_video và ô 3.5 Video inspection](tai-lieu/05-2-project-agent-sinh-anh-video/slides/25-68m56s.jpg)

```python
# Step 1: Use diffusers.utils.export_to_video to write vid_frames to an MP4
# Step 2: Capture and print the saved video path
from diffusers.utils import export_to_video
video_path = export_to_video(vid_frames)
video_path
# '/tmp/tmpj67nim8j.mp4'
```

```python
# Display the saved MP4 inline
from IPython.display import Video

Video(video_path, embed=True)
```

![Video phi hành gia được nhúng trong notebook](tai-lieu/05-2-project-agent-sinh-anh-video/slides/26-70m16s.jpg)

- Xuất video là việc thuần kỹ thuật phần mềm, có thể dùng nhiều thư viện; giảng viên dùng `export_to_video` của `diffusers`. Hàm này làm cho cả video những gì ta vừa làm cho một khung hình, rồi lưu file và trả về đường dẫn.
- Giảng viên mất một lúc mới tìm ra cách hiển thị: `IPython.display.Video` với `embed=True`. Cũng có thể tải file từ đường dẫn về và mở bằng trình phát.
- Video chỉ dài khoảng 1 giây (16 khung hình), chất lượng và độ phân giải không cao vì model là loại hiệu quả, nhỏ.

> **Ý chính của giảng viên:** mục đích không phải là có được video này, mà là thấy quy trình sinh video. Phần khó là đi từ con số 0 đến kết quả như vậy. Để đi từ đây đến một video thật đẹp chỉ cần **đổi model** sang model huấn luyện sẵn mạnh hơn (hoặc tự huấn luyện), phần còn lại giữ nguyên.

Phần 3.6 (optional) gợi ý tăng `num_frames` hoặc giảm `num_inference_steps` để thử đánh đổi giữa độ dài clip và chất lượng; tăng lên 50 bước có thể cho video đẹp hơn.

---

## 9. Multimodal generation agent

Phần cuối ghép mọi thứ lại thành một hệ thống duy nhất: nhận yêu cầu của người dùng và xác định yêu cầu đó cần trả lời bằng văn bản hay cần sinh ảnh hoặc video. Để làm được, cần thêm một thành phần: **một LLM quyết định loại của truy vấn**. Đây chính là mẫu routing dùng LLM router ở [tuần 3](03-1-ly-thuyet-agent.md#52-routing).

### 4.1: Load LLM cho câu hỏi chung

![Load google/gemma-3-1b-it bằng transformers](tai-lieu/05-2-project-agent-sinh-anh-video/slides/27-72m40s.jpg)

Notebook: dùng một LLM nhỏ làm "bộ não chat" mặc định, bắt đầu với `gemma-3-1b-it` (bản instruction-tuned), giữ logic load đơn giản và có thể đổi sang model chat nhỏ gọn khác sau.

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

Load tokenizer, trọng số model kèm vài thiết lập hiệu năng, rồi tạo pipeline `text-generation` (Gemma là model sinh văn bản). Model nặng khoảng 2 GB.

### 4.2: Các hàm trợ giúp

![generate_media và llm_generate](tai-lieu/05-2-project-agent-sinh-anh-video/slides/28-76m24s.jpg)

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

- `generate_media` là hàm routing đơn giản: `mode` là `"image"` thì gửi prompt đến pipeline ảnh, ngược lại (giả định là video) thì gửi đến pipeline video. Giảng viên cố ý giữ số khung hình nhỏ để chạy nhanh. Trường hợp văn bản được xử lý ở chỗ khác. (Lúc gõ trực tiếp, màn hình có lỗi chính tả `.immages[0]`; bản code giảng viên mở lại trong phần hỏi đáp đã là `.images[0]`. Nhánh ảnh không được chạy trong buổi học vì model ảnh không load được.)
- `llm_generate` xử lý yêu cầu dạng văn bản bằng Gemma. Lời giảng có đoạn nói về greedy sampling, nhưng code trên màn hình dùng `do_sample=True` với `temperature`.
- Cách trích nội dung trả lời `output[0][0]["generated_text"][-1]["content"]` cần **in output ra để xem cấu trúc** rồi mới biết lấy phần nào; giảng viên đã kiểm tra trước. Cấu trúc này ứng với đầu vào là một batch gồm một danh sách message (xem `classify_prompt` bên dưới).

### Router: `classify_prompt`

![classify_prompt: system prompt và messages](tai-lieu/05-2-project-agent-sinh-anh-video/slides/29-78m32s.jpg)

Các bước theo notebook: (1) viết system prompt giải thích cách phân loại yêu cầu (qa, image, video); (2) định dạng message của người dùng và system làm đầu vào cho LLM; (3) sinh câu trả lời bằng `llm_generate()` và phân tích bằng regex; (4) trích hai trường `"type"` và `"expanded_prompt"`; (5) trả về dict kết quả, hoặc mặc định `{"type": "qa"}` khi thất bại.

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
    match = re.search(r'"type"\s*:\s*"([^"]+)"\s*,\s*"expanded_prompt"\s*:\s*"([^"]+)"', response)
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

![Phần cuối của classify_prompt: regex và fallback](tai-lieu/05-2-project-agent-sinh-anh-video/slides/30-79m36s.jpg)

- System prompt nói rất rõ vai trò (routing assistant), ba loại cần phân biệt, và **định dạng trả lời bắt buộc**. Với yêu cầu ảnh hoặc video, model còn viết lại prompt chi tiết, sống động hơn (`expanded_prompt`).
- Message người dùng chính là prompt cần phân loại.
- Temperature thấp (0.2) cho việc phân loại.
- Regex chỉ để trích loại (`qa`, `image`, `video`) và prompt mở rộng từ câu trả lời; không trích được thì mặc định là `qa`.

### 4.3: Agent

![multimodal_agent: phân loại rồi điều hướng](tai-lieu/05-2-project-agent-sinh-anh-video/slides/31-81m12s.jpg)

Notebook: agent nhận một prompt, gửi cho `classify_prompt` để biết loại tác vụ, rồi gọi module tương ứng: QA dùng LLM chat, image dùng model text-to-image, video dùng model text-to-video. Bắt đầu với bản đơn giản, sau đó cải thiện bằng prompt tốt hơn, guardrail và trích dẫn nguồn.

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

- Không có trường `type` (lỗi hoặc không phân tích được) thì mặc định là Q&A.
- Q&A: gửi lại cho `llm_generate` với system prompt đơn giản "You are a helpful assistant."
- Không phải Q&A thì chắc chắn là yêu cầu sinh media; `generate_media` quyết định gửi đến model ảnh hay video dựa trên `mode`.
- Giảng viên nói còn nhiều cách cài gọn gàng, module hoá tốt hơn; đây chỉ là một cách.

### 4.4: Chạy thử

![Ô 4.4 Test the agent với ba prompt](tai-lieu/05-2-project-agent-sinh-anh-video/slides/32-82m48s.jpg)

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

- Kết quả là chuỗi thì đó là câu trả lời Q&A, in ra. Ngược lại là media: có phương thức `save` thì là ảnh PIL, hiển thị luôn; còn lại là khung hình video, xuất ra MP4 rồi hiển thị.
- Vì model ảnh chưa load được, giảng viên **bỏ prompt sinh ảnh** khỏi danh sách trước khi chạy.

![Kết quả: câu trả lời Reykjavík và video máy bay giấy](tai-lieu/05-2-project-agent-sinh-anh-video/slides/33-85m20s.jpg)

- "What's the capital of Iceland?" trả lời rất nhanh: `The capital of Iceland is **Reykjavík**.`
- Prompt video được nhận diện đúng là yêu cầu sinh video, chuyển đến model video, chạy 25 bước khử nhiễu (khoảng 1 phút) rồi xuất ra `/tmp/....mp4`.
- Toàn bộ chỉ là viết yêu cầu bằng văn bản; agent tự xác định bản chất yêu cầu và model cần dùng. Video "không thật đẹp", nhưng giảng viên nhấn mạnh việc **cả hệ thống chạy được** mới là phần khó nhất.

---

## 10. Giao diện Gradio

![Ô 5 - Interactive Web UI với Gradio](tai-lieu/05-2-project-agent-sinh-anh-video/slides/34-85m36s.jpg)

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

Giảng viên không viết lại phần này: đó vẫn là logic ở 4.4, được gói gọn trong hàm `handle`, trả về ba đầu ra (văn bản, ảnh, video) và để trống hai cái không dùng.

![Giao diện Multimodal Agent chạy trên link gradio.live (link đã được che)](tai-lieu/05-2-project-agent-sinh-anh-video/slides/35-86m00s.jpg)

Trên Colab, Gradio tự đặt `share=True` và tạo một public URL dạng `*.gradio.live` (hết hạn sau 1 tuần). Giao diện có ô nhập "Ask or create...", nút Submit, và các vùng Image, Video để hiển thị kết quả.

![Phần Congratulations cuối notebook](tai-lieu/05-2-project-agent-sinh-anh-video/slides/36-86m24s.jpg)

Notebook kết thúc với gợi ý: thử các model T2I, T2V khác; làm hệ thống hiệu quả hơn, ví dụ **dùng một LLM nhẹ riêng cho routing và một LLM mạnh hơn cho QA**. Theo giảng viên, đây chỉ là prototype, nhưng phần lõi giống hệ thống thật; phần còn lại là tối ưu hiệu năng, dọn code và có **cơ chế fallback** cho mọi tình huống có thể xảy ra.

---

## 11. Thông báo cuối khoá

![End of The Course Checklist](tai-lieu/05-2-project-agent-sinh-anh-video/slides/37-86m56s.jpg)

- **Final project:** thêm capstone project vào bảng tính chung.
- **Đăng ký thuyết trình:** bảng tính có hai cột, trình bày ngày 9/11 hoặc ngày 30/11. Dự án đã sẵn sàng thì trình bày ngày mai (9/11); muốn làm thêm thì chọn buổi 30/11. Ai muốn trình bày ngày mai phải đánh dấu trước vì lịch sẽ được chốt trong ngày. Buổi 30/11 hoàn toàn tuỳ chọn, cũng được ghi hình. Các phần trình bày của demo day được tóm tắt ở [Capstone Project Demos](06-demo-capstone.md).
- **Course survey:** giảng viên nhấn mạnh nhiều lần, đề nghị ưu tiên điền khảo sát để cải thiện nội dung và hình thức khoá học.
- **GitHub:** repo sẽ chuyển sang private trong ngày và gửi lời mời cho học viên. Lý do: giảng viên muốn đẩy lời giải lên cho học viên nhưng không muốn các khoá sau dễ dàng thấy lời giải.
- **Portal và community:** học viên vẫn giữ quyền truy cập toàn bộ tài liệu, kể cả các cập nhật sau này.
- **Chứng chỉ** được cấp vào ngày 9/11.

![Trang capstone project với file Additional Links.zip](tai-lieu/05-2-project-agent-sinh-anh-video/slides/38-91m04s.jpg)

- **Tài liệu đọc thêm:** trong khoá có nhiều yêu cầu về các chủ đề như security, AI eval, RAG... Giảng viên tạo khoảng 24–26 file PDF, mỗi file là một danh sách đọc (chủ yếu là link), nén trong `Additional Links.zip` ở mục files của bài capstone project.

![Trang Deep-Dive Project 5 có file multimodal_agent_solution.ipynb](tai-lieu/05-2-project-agent-sinh-anh-video/slides/39-104m00s.jpg)

- **Lời giải:** đã được gỡ khỏi repo vì lý do trên, nhưng có sẵn trong mục files của từng bài deep dive trên portal (ví dụ `multimodal_agent_solution.ipynb` của Project 5). Sau khi repo chuyển private, lời giải sẽ được đẩy lại.
- **Sau khoá học:** khoá kết thúc chính thức vào ngày mai, nhưng giảng viên khuyến khích mọi người tiếp tục đóng góp vào cộng đồng: hỏi khi có câu hỏi, trả lời khi biết câu trả lời, chia sẻ tài liệu. Ông vẫn sẽ trả lời, có thể chậm hơn trước.

Giảng viên cảm ơn cả lớp; ông nói mình cũng học được rất nhiều khi phải nghiên cứu để trả lời chính xác các câu hỏi. Ngày mai ông không trình bày gì, chỉ có các nhóm thuyết trình.

---

## 12. Hỏi đáp

### Có thư viện nào kiểm tra độ an toàn của ảnh sinh ra không?

Giảng viên không chắc có công cụ dựng sẵn. Cách tự làm: viết một hàm mới và load một **vision language model** (VLM), ví dụ chọn từ leaderboard vision trên LMArena; một ứng viên tốt là dòng **Qwen-VL** (transcript nghe không rõ tên, chỉ nghe được "VL", viết tắt của vision language). VLM nhận cả văn bản lẫn ảnh, nên ta gửi ảnh vừa sinh kèm chỉ dẫn kiểu "xem ảnh này có nội dung bạo lực hay nội dung X không". Về cách cài, nó rất giống phần đã làm: chỉ load model khác và gửi cả nội dung sinh ra lẫn chỉ dẫn.

### Có sửa được ảnh vừa sinh mà không huấn luyện lại không?

Tuỳ model. Model text-to-image ban đầu được huấn luyện trên **cặp ảnh và mô tả**; mô tả không có dạng "hãy sửa", nên yêu cầu kiểu "làm toà nhà to hơn" có phân phối khác dữ liệu huấn luyện và model không xử lý được. Về sau, model được huấn luyện thêm trên bộ ba **ảnh đầu vào, chỉ dẫn sửa, ảnh đã sửa**; model như vậy thì sửa được. Hầu hết model ảnh state of the art hiện nay có khả năng này.

![ChatGPT: "can you edit this and make the dog smaller and white"](tai-lieu/05-2-project-agent-sinh-anh-video/slides/40-99m44s.jpg)

Ví dụ trong ChatGPT: "can you edit this and make the dog smaller and white". Nó hiểu ngay ta nói về ảnh nào, gửi ảnh cùng chỉ dẫn cho model bên dưới, và model sinh ảnh mới với điều kiện là chỉ dẫn và ảnh cũ. SDXL trong notebook không làm được việc này. Muốn biết model nào có khả năng này thì đọc trang dự án, mô tả hoặc paper của model.

### Mua compute unit của Colab thì được bao nhiêu thời gian?

Giảng viên chưa từng trả tiền cho Colab nên không biết cách tính compute unit. Nói chung, hoặc mua GPU vật lý, hoặc **thuê GPU** (ví dụ H100) từ nhà cung cấp cloud như AWS hoặc các startup cung cấp hạ tầng inference (ông nhắc đến Together AI nhưng nói không quảng cáo cho ai). Giá thuê tính **theo giờ** (con số trong transcript không rõ; kết quả tìm kiếm trên màn hình ghi khoảng 2 USD/giờ cho GPU H200 on-demand). Có GPU rồi thì load model, huấn luyện, chạy inference model lớn trên đó. Để thử nghiệm vì tò mò thì Colab được, nhưng làm prototype thật hay hệ thống production thì thường phải thuê GPU. Một học viên chia sẻ đã mua gói nhỏ nhất 9,99 USD vì Colab liên tục sập.

### Chọn số bước suy luận thế nào?

**50 là chuẩn**, vì DDIM đề xuất và đó là mức mà chất lượng giảm ít nhất. Bắt đầu từ 50 rồi xem có ổn về chất lượng và tốc độ không: quá chậm thì giảm dần hoặc chuyển sang model hoạt động tốt với ít bước hơn (ví dụ consistency models); chất lượng chưa tốt thì tăng số bước hoặc đổi model. Có thể vượt 50 (giảng viên không nhớ giới hạn), nhưng đến một lúc chất lượng gần như không tăng thêm, chỉ chậm đi.

**Mỗi prompt có cần số bước khác nhau không?** Không. Nếu 60 bước cho ảnh tốt thì thường đúng với mọi prompt, vì model sinh được ảnh tốt cho một prompt ở 60 bước thì rất có thể cũng làm được với các prompt khác. Trong thực tế người ta chốt một con số rồi giữ cố định.

### Vì sao huấn luyện bằng cách khử nhiễu lại hiệu quả?

![Diffusion training và inference trên Excalidraw](tai-lieu/05-2-project-agent-sinh-anh-video/slides/41-108m32s.jpg)

Trực giác: ta muốn huấn luyện một model mà khi nhận một ảnh thì trả về ảnh **ít nhiễu hơn một chút**. Việc này khả thi, vì nếu ảnh còn tín hiệu thì mạng nơ-ron học được cách làm nó bớt nhiễu, và ta **có sẵn ground truth** (phiên bản ít nhiễu hơn của chính ảnh đó). Cuối cùng chỉ cần một model làm ảnh nhiễu bớt nhiễu một chút, rồi đặt nó vào vòng lặp để khử nhiễu từng bước.

**Còn khi bắt đầu từ nhiễu thuần, không thấy pattern nào?**

- Với **text-to-image**, văn bản vẫn điều khiển được dù nhiễu ban đầu hoàn toàn ngẫu nhiên, vì model đã được huấn luyện trên những cặp như vậy: nhiễu thuần cùng mô tả văn bản. Model đã thấy rằng với mô tả này, dù đầu vào là nhiễu, thì nên khử nhiễu theo hướng nào.
- Với **sinh ảnh thuần** (không có văn bản), trong lúc huấn luyện cũng không phải lúc nào cũng đưa ảnh còn tín hiệu; thỉnh thoảng đưa cả nhiễu thuần, nên model học được hướng trừ nhiễu dần đến một ảnh rõ.

![Blog NVIDIA: quỹ đạo khử nhiễu theo thời gian](tai-lieu/05-2-project-agent-sinh-anh-video/slides/42-111m52s.jpg)

Giảng viên mở một hình động trên blog kỹ thuật của NVIDIA để minh hoạ: model học **quỹ đạo** (trajectory); bắt đầu từ nhiễu ngẫu nhiên là đứng ở một điểm nào đó, và model đã biết đi theo hướng nào để đến một ảnh rõ. Về bản chất, model học một **phân phối có điều kiện** dựa trên ảnh nhiễu và văn bản; huấn luyện trên hàng tỉ ví dụ thì model học được cách trừ nhiễu đúng hướng cho mỗi prompt, kể cả khi đầu vào chỉ là nhiễu.

### Khi nào dùng Hugging Face, Ollama, LangChain, PyTorch?

Câu hỏi đầu tiên là làm việc với **văn bản** hay **ảnh, video**:

- Văn bản: thư viện Hugging Face như `transformers` (như bốn tuần đầu), hoặc inference engine như Ollama để load model huấn luyện sẵn.
- Ảnh và video: cần bộ công cụ khác, ví dụ `diffusers` của Hugging Face dùng hôm nay, nơi host các model open-weight để load, chạy hoặc fine-tune.
- **LangChain** tập trung vào **agent**: cung cấp công cụ để xây và triển khai agent, không phải để huấn luyện hay xây model text-to-video.
- Các nhà cung cấp inference như Together AI có nhiều model ảnh, VLM, text-to-image...

Tóm lại, xác định mình đang xây gì (agent, model văn bản, hay sinh ảnh/video) rồi chọn công cụ tương ứng.

### Từ nhiễu ngẫu nhiên, model "chọn" một trong vô số khả năng?

Đúng vậy. Khi không có văn bản thì càng tệ: hoàn toàn không điều khiển được, đó là vấn đề của các model sinh ảnh rất sớm. Bắt đầu từ nhiễu ngẫu nhiên, lúc ra con chó, lúc ra văn phòng, lúc ra điện thoại, tuỳ dữ liệu huấn luyện; model có xu hướng "lấy trung bình" dữ liệu, nên nếu dữ liệu có nhiều ô tô thì hay ra ô tô. Có văn bản thì bớt ngẫu nhiên vì nói được "tôi muốn con chó", nhưng vẫn không kiểm soát hết.

![ChatGPT sinh hai ảnh chó khác nhau cho cùng một yêu cầu](tai-lieu/05-2-project-agent-sinh-anh-video/slides/43-119m28s.jpg)

Ví dụ: ChatGPT đưa ra hai ảnh cho cùng yêu cầu "generate an image of a dog", vì bên dưới chạy model hai lần với **hai nhiễu khởi đầu khác nhau**. Hỏi lại lần nữa gần như không thể ra đúng ảnh cũ. Cách duy nhất để tái tạo đúng kết quả là, với vai trò developer, **cố định random seed** (để nhiễu khởi đầu giống hệt) và đảm bảo quá trình sampling không có tính ngẫu nhiên. ChatGPT không cho người dùng truy cập những thiết lập này.

### Hugging Face làm gì, model làm gì?

![Mã giả ImageGenerationPipeline giảng viên viết để giải thích](tai-lieu/05-2-project-agent-sinh-anh-video/slides/44-123m52s.jpg)

Giảng viên viết nhanh một lớp mã giả để minh hoạ pipeline:

```python
class ImageGenerationPipeline():
    def __init__(self, model_id):
        # load model
        self.model = ....
        self.num_inference_steps = 25
    def __call__(self, prompt, num_inference_steps):
        # generate image
        for i in range(num_inference_steps):
            # denosie
            image = self.model(prompt, image)
        return image
```

Pipeline chỉ là một lớp Python: khởi tạo thì load model theo ID; khi gọi với prompt thì chạy vòng `for` qua `num_inference_steps`, mỗi vòng đưa prompt và ảnh trước đó vào model để lấy ảnh đã khử nhiễu, cuối cùng trả về ảnh rõ. Model có thể là bất kỳ model nào, còn `num_inference_steps` là tham số mà phần cài đặt của Hugging Face đưa ra. Đổi sang công cụ khác thì tên có thể khác (`num_steps`...), nhưng luôn nên tìm tham số tương ứng.

### Vì sao có hai system prompt khác nhau?

Vì hai chỗ giải quyết hai bài toán khác nhau. Trong `classify_prompt`, mục tiêu là **phân loại**, nên system prompt hướng dẫn phân loại. Trong `multimodal_agent`, ta đã biết là yêu cầu Q&A nên chỉ cần "You are a helpful assistant." (thậm chí không bắt buộc). `generate_media` thì không cần system prompt, vì model ảnh và video được huấn luyện trên **cặp caption và ảnh/video**, nên chỉ nhận một mô tả; chúng không được huấn luyện để xử lý system prompt.

### Kiến thức khoá học có đủ để đi phỏng vấn?

Tuỳ công ty và vị trí. Công ty nhỏ thường phỏng vấn theo nhu cầu riêng (ví dụ viết CUDA kernel), khi đó câu hỏi sẽ rất sâu về GPU. Nói chung, phỏng vấn AI thường có phần **machine learning system design** (hay AI system design). Nếu nắm hết khái niệm trong các buổi guided learning thì về lý thuyết đã biết những gì họ có thể hỏi, với vị trí điển hình ở công ty lớn, không quá senior. Trọng tâm tuỳ vị trí: vị trí GenAI hỏi nhiều về GenAI; nhiều vị trí ở Meta thuộc nhóm search và recommendation nên hỏi nhiều về chủ đề đó (giảng viên kể nhiều người nhắn rằng cuốn sách machine learning system design interview giúp họ vào Meta). Nếu vị trí nhấn mạnh một chủ đề thì cần đọc thêm paper và tài liệu.

**Có phải code trong phỏng vấn không?** System design là mặc định và thường là lý thuyết. Thỉnh thoảng có ML coding, nhưng không phải dự án lớn; các project trong khoá chủ yếu để hiểu khái niệm và làm prototype. ML coding interview thường gần với Project 1: cài một thứ đơn giản, ví dụ cài attention.

### Diffusion có điền được phần giữa khung hình đầu và cuối của video không?

Được, chỉ cần **huấn luyện model theo cách đó**, và đây là use case phổ biến (Runway có tính năng extend video). Ví dụ muốn cung cấp tính năng "đưa vài khung hình đầu, model hoàn thành phần còn lại" thì khi huấn luyện, đưa vài khung hình rõ, thêm nhiễu vào các khung hình còn lại và yêu cầu model dự đoán phần nhiễu.

![Emu Video của Meta: Factorizing Text-to-Video Generation by Explicit Image Conditioning](tai-lieu/05-2-project-agent-sinh-anh-video/slides/45-136m56s.jpg)

Giảng viên giới thiệu trang **Emu Video** của Meta (lúc đầu ông gọi là "Emu 3", trang mở ra là Emu Video) để hiểu cách huấn luyện model vượt ra ngoài text-to-video thuần, gồm nối tiếp video, inpainting, outpainting...

**Model sinh video hiện nay có còn dùng CNN không?** Theo những gì giảng viên biết, tất cả đều dựa trên transformer, và là **transformer thuần**: phần lớn công ty đã bỏ hẳn các lớp convolution, rất giống sinh văn bản.

### Sao `diffusers` không tự chuyển latent về CPU sau mỗi bước?

Câu hỏi về phần 2.4: phải tự chuyển latent tensor sang CPU sau mỗi bước để tránh đầy bộ nhớ GPU. Theo giảng viên, những thứ chưa có đồng thuận về cách làm tốt nhất thường không được thư viện cung cấp; mỗi công ty, mỗi nhóm muốn làm khác nhau tuỳ hạ tầng và thuật toán. Không phải vì lý do bảo mật. Các hệ thống production lớn thậm chí không dùng diffusion pipeline: ông "chắc 99%" OpenAI không dùng, họ có model riêng và tự tìm cách hiệu quả nhất để di chuyển tính toán giữa các accelerator.

**Vì sao model trả về NumPy array, model khác trả về ảnh PIL?** Các thư viện xử lý ảnh có giả định khác nhau khi được viết ra, và sự khác biệt này sẽ còn lâu. Ngay cả NumPy và PyTorch, vốn rất giống nhau, cũng có hàm cùng tên nhưng khác chức năng.

### Làm sao để model sinh ảnh đúng thương hiệu hoặc tuân thủ quy định?

Câu trả lời nằm ở **dữ liệu huấn luyện**. Huấn luyện trên tập ảnh lớn, rồi fine-tune trên một tập nhỏ có đặc điểm mong muốn (logo, phong cách...), thì model rất có thể sinh ra loại ảnh đó.

![DreamBooth: Fine Tuning Text-to-Image Diffusion Models for Subject-Driven Generation](tai-lieu/05-2-project-agent-sinh-anh-video/slides/46-144m56s.jpg)

Ví dụ **DreamBooth** (Google Research): fine-tune model chỉ trên ảnh của một con chó cụ thể, rồi model sinh được con chó đó trong nhiều bối cảnh khác nhau; thay con chó bằng bất cứ thứ gì để tuỳ biến model. Về tuân thủ thì ngược lại: muốn model **không** sinh logo (vì lý do sở hữu trí tuệ) thì đảm bảo dữ liệu huấn luyện không có những ví dụ đó.

Chi phí không cao: bắt đầu từ một model text-to-image tốt, áp dụng kỹ thuật này trên khoảng 20 ảnh và huấn luyện khoảng 20 phút, "một ngày làm việc". Tuỳ biến model cần ít GPU, miễn dữ liệu chất lượng cao.

### Đánh giá ảnh sinh ra thế nào?

Ba khía cạnh: **chất lượng**, **đa dạng**, và **khớp ảnh-văn bản**.

- Chất lượng: **FID** là metric rất phổ biến, ngay cả các paper sinh ảnh mới nhất vẫn báo cáo FID. FID cũng đo được phần nào độ đa dạng.
- Khớp ảnh-văn bản: muốn ảnh tuân theo prompt (hỏi chó thì không ra mèo), thường đo bằng **CLIP score**.

![Image-text alignment: dùng CLIP đo độ khớp](tai-lieu/05-2-project-agent-sinh-anh-video/slides/47-148m56s.jpg)

CLIP có không gian embedding chung: prompt đi qua text encoder, ảnh đi qua image encoder, rồi đo khoảng cách. Khớp tốt thì khoảng cách nhỏ. Lý thuyết ở [mục 12 bài giảng tuần 5](05-1-ly-thuyet-sinh-anh-video.md#12-đánh-giá-model-text-to-image).

### Ảnh biến thành mô hình 3D là công nghệ gì?

Có hẳn chủ đề **text-to-3D**, giống text-to-image và text-to-video: đầu vào là văn bản, đầu ra là tài nguyên 3D. Cũng có **image-to-3D**. Tất cả chỉ khác nhau ở đầu vào và đầu ra.

![Paper Shap-E: Generating Conditional 3D Implicit Functions (arXiv 2305.02463)](tai-lieu/05-2-project-agent-sinh-anh-video/slides/48-150m24s.jpg)

Ví dụ là **Shap-E** của OpenAI (arXiv 2305.02463), một model text-to-3D, giờ đã khá cũ. Giảng viên đoán nó rất có thể là diffusion model, vì các model tốt nhất đều là diffusion. Khác biệt chính là dữ liệu (văn bản vào, 3D ra) và cần một cách biểu diễn hoặc tokenizer cho dữ liệu 3D.

![Trang Image-to-3D trên Hugging Face](tai-lieu/05-2-project-agent-sinh-anh-video/slides/49-152m16s.jpg)

Trong thực tế, đi từ ảnh sang 3D phổ biến và hiệu quả hơn, nên người ta thường dựng pipeline **text → image → 3D**. Hugging Face có trang riêng cho text-to-3D và image-to-3D cùng danh sách model.

### Có cuộc thi AI nào nên theo dõi?

![Trang competitions của Kaggle](tai-lieu/05-2-project-agent-sinh-anh-video/slides/50-156m08s.jpg)

Giảng viên từng thi nhiều cuộc thi lập trình (cấu trúc dữ liệu...) nhưng ít thi AI. Học viên nhắc đến **Kaggle**, nơi trước đây có nhiều cuộc thi về vision và có lẽ giờ chuyển sang AI. Ông lưu ý các cuộc thi có thể quá tập trung vào một bài toán cụ thể nên không chắc hữu ích nếu mục tiêu là xây prototype.

### Ở công ty có dùng Colab hay Jupyter không?

Colab thì gần như không, vì công ty không muốn code nằm trên cloud bên ngoài (có thể Colab có gói doanh nghiệp, giảng viên không rõ), và Colab có nhiều giới hạn. Người ta dùng IDE và hạ tầng của công ty; Google có IDE riêng tương tự VS Code. **VS Code** là lựa chọn tốt để bắt đầu; **Cursor** là bản clone của VS Code kèm dịch vụ agent và autocomplete theo gói trả phí (không bắt buộc phải mua). Trong IDE, khi thử nghiệm hay làm prototype vẫn thường dùng Jupyter Notebook.

**Sản phẩm thật có evaluator cho cả ba chế độ văn bản, ảnh, video không?** Có, đánh giá diễn ra liên tục:

- **Offline evaluation** trước khi triển khai: mọi thành phần (model ảnh, video, văn bản, và cả cơ chế routing `classify_prompt`) được đánh giá độc lập; thêm **safety evaluation** để đảm bảo đầu ra an toàn.
- Sau triển khai: **giám sát liên tục** tốc độ sinh, các bất thường, và phân tích lỗi trong production để tìm nguyên nhân.

### Làm sao "future-proof" sự nghiệp trong thời AI?

Giảng viên trả lời thẳng là **ông không biết**, vì đây cũng là lần đầu ông thấy thay đổi nhanh như vậy và không muốn nói điều có thể sai sau 2–5 năm. Chiến lược ngắn hạn có thể là học AI để trở thành AI engineer hoặc researcher giỏi, có lẽ an toàn hơn những chuyên môn dễ bị tự động hoá. Về dài hạn, nên học thứ khó bị thay thế, nhưng không ai biết AI sẽ thay thế gì và khi nào. Nhiều dự đoán kiểu "2 năm nữa sẽ thế này" thường sai, nên cách tốt nhất là thích nghi ngắn hạn, học những gì hữu ích cho công ty và sự nghiệp trong tương lai gần. Cách nghĩ khác là theo **đam mê**: làm điều mình thích và cứ tiếp tục làm.

---

## 13. Tóm tắt nhanh

- **Project 5** xây một multi-modal generation agent: một router LLM quyết định yêu cầu là Q&A, sinh ảnh hay sinh video, rồi gọi đúng model, giống cách ChatGPT chuyển yêu cầu sinh ảnh sang model ảnh. Chạy trên Google Colab (GPU T4), đăng nhập Hugging Face bằng token (nên dùng Colab Secrets thay vì dán thẳng vào code).
- **Text-to-image:** `DiffusionPipeline.from_pretrained('stabilityai/stable-diffusion-xl-base-1.0')`, gọi `pipe_img(prompt).images[0]`. Pipeline tải text encoder, tokenizer, config, safetensors (khoảng 10 GB); vòng lặp khử nhiễu đã được `diffusers` cài sẵn.
- **Số bước suy luận:** DDPM dùng 1000 bước, DDIM giảm còn khoảng 50; `num_inference_steps` mặc định 50. Thí nghiệm 5/15/30/50 bước: 5 bước không dùng được, 30 chưa bằng 50, trên 50 cải thiện không đáng kể. 50 là chuẩn thực tế; consistency models giảm xuống vài bước hoặc 1 bước.
- **Bộ nhớ:** CUDA out of memory trên GPU miễn phí. Load ở float16 (2 byte/tham số thay vì 4), `variant='fp16'`, `enable_attention_slicing()`; attention O(S²) là nút thắt, FlashAttention-3 là ví dụ attention hiệu quả. Màn hình cho thấy `dtype` bị phiên bản `diffusers` trên Colab bỏ qua (tham số quen thuộc là `torch_dtype`). Best practice: tách ô load model riêng.
- **Text-to-video:** khác text-to-image chủ yếu ở patchify (thêm chiều thời gian), vẫn là DiT. `damo-vilab/text-to-video-ms-1.7b` với `DPMSolverMultistepScheduler` và `enable_model_cpu_offload()`; 16 khung hình, 25 bước, khoảng 1 phút, shape (16, 256, 256, 3). Nhân 255 và đổi `uint8` để xem khung hình, `export_to_video` ra MP4, `IPython.display.Video(..., embed=True)` để xem. Muốn video đẹp hơn chỉ cần đổi model.
- **Agent:** `gemma-3-1b-it` qua `pipeline("text-generation")`; `generate_media` (ảnh/video), `llm_generate` (văn bản); `classify_prompt` dùng system prompt yêu cầu trả JSON `{"type", "expanded_prompt"}`, temperature 0.2, regex để trích, mặc định `qa`; `multimodal_agent` gọi Q&A hoặc `generate_media(expanded_prompt, mode=kind)`. Thử nghiệm: trả lời Reykjavík và sinh video máy bay giấy. Gradio `gr.Blocks` với ba đầu ra văn bản, ảnh, video.
- **Hỏi đáp:** dùng VLM để kiểm tra an toàn ảnh; sửa ảnh chỉ được nếu model được huấn luyện với chỉ dẫn sửa; thuê GPU theo giờ thay vì Colab cho việc nghiêm túc; nhiễu khởi đầu khác nhau nên kết quả khác nhau, muốn tái tạo thì cố định seed; điền khung hình giữa hay tuỳ biến thương hiệu (DreamBooth) đều là chuyện cách huấn luyện và dữ liệu; đánh giá ảnh bằng FID (chất lượng, đa dạng) và CLIP score (khớp văn bản); text-to-3D (Shap-E) và image-to-3D cũng là diffusion với dữ liệu khác; phỏng vấn AI thường có ML system design.

---

[← Bài trước](05-1-ly-thuyet-sinh-anh-video.md) · [Mục lục](README.md) · [Bài tiếp →](06-demo-capstone.md)
