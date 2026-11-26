# Bài 10: Sinh ảnh và video bằng AI — từ VAE, GAN, Diffusion đến Text-to-Image và Text-to-Video

[← Bài trước](09-xay-dung-he-thong-deep-research.md) · [Mục lục](README.md) · [Bài tiếp →](11-xay-dung-agent-da-phuong-thuc-sinh-anh-video.md)

Trong bốn tuần vừa qua, chúng ta làm việc với văn bản: LLM, RAG, agent, reasoning model. Bài này chuyển sang một chủ đề khác nhưng rất quan trọng: **sinh ảnh và sinh video**. Các bạn sẽ đi qua bốn họ mô hình sinh ảnh (VAE, GAN, autoregressive, diffusion), hiểu vì sao diffusion thắng thế, rồi học từng bước cách xây một model text-to-image: dữ liệu, kiến trúc (U-Net, DiT), huấn luyện, sampling và đánh giá. Cuối bài, các bạn sẽ thấy text-to-video thực chất là text-to-image mở rộng thêm chiều thời gian, cùng những kỹ thuật giúp bài toán đắt đỏ này khả thi: latent diffusion, compression network và super-resolution.

Đây cũng là nền tảng lý thuyết cho Project 5, nơi các bạn xây một multi-modal generation agent: một hệ thống giống ChatGPT nhưng đơn giản hơn nhiều, tự nhận diện yêu cầu là câu hỏi thông thường, sinh ảnh hay sinh video, rồi gọi model tương ứng.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Chuẩn bị](#chuẩn-bị)
- [1. Sinh ảnh bằng AI làm được gì](#1-sinh-ảnh-bằng-ai-làm-được-gì)
- [2. VAE: Variational Autoencoder](#2-vae-variational-autoencoder)
- [3. GAN: Generative Adversarial Networks](#3-gan-generative-adversarial-networks)
- [4. Autoregressive modeling](#4-autoregressive-modeling)
- [5. Diffusion models](#5-diffusion-models)
- [6. So sánh bốn cách tiếp cận](#6-so-sánh-bốn-cách-tiếp-cận)
- [7. Từ sinh ảnh ngẫu nhiên đến text-to-image](#7-từ-sinh-ảnh-ngẫu-nhiên-đến-text-to-image)
- [8. Các model text-to-image hiện nay](#8-các-model-text-to-image-hiện-nay)
- [9. Xây model text-to-image bước 1: chuẩn bị dữ liệu](#9-xây-model-text-to-image-bước-1-chuẩn-bị-dữ-liệu)
- [10. Bước 2: kiến trúc U-Net và DiT](#10-bước-2-kiến-trúc-u-net-và-dit)
- [11. Bước 3: huấn luyện diffusion](#11-bước-3-huấn-luyện-diffusion)
- [12. Bước 4: diffusion sampling](#12-bước-4-diffusion-sampling)
- [13. Đánh giá model text-to-image](#13-đánh-giá-model-text-to-image)
- [14. Các model text-to-video hiện nay](#14-các-model-text-to-video-hiện-nay)
- [15. Từ ảnh sang video: latent diffusion và compression network](#15-từ-ảnh-sang-video-latent-diffusion-và-compression-network)
- [16. Chuẩn bị dữ liệu video](#16-chuẩn-bị-dữ-liệu-video)
- [17. Mở rộng DiT cho video](#17-mở-rộng-dit-cho-video)
- [18. Huấn luyện model video và các thách thức](#18-huấn-luyện-model-video-và-các-thách-thức)
- [19. Sinh video](#19-sinh-video)
- [20. Thiết kế một hệ thống sinh video hoàn chỉnh](#20-thiết-kế-một-hệ-thống-sinh-video-hoàn-chỉnh)
- [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Tóm tắt](#tóm-tắt)

---

## Mục tiêu

Sau bài này, các bạn sẽ:

- Phân biệt được bốn họ mô hình sinh ảnh (VAE, GAN, autoregressive, diffusion), biết ưu nhược điểm của từng họ và vì sao các model tốt nhất hiện nay đều dựa trên diffusion.
- Tự cài đặt và chạy được một VAE nhỏ trên MNIST bằng PyTorch.
- Nắm được bốn bước xây một model text-to-image: chuẩn bị dữ liệu, kiến trúc (U-Net, DiT), huấn luyện bằng forward/backward process, và sampling.
- Biết cách đánh giá model text-to-image bằng Inception Score, FID và CLIP similarity score.
- Hiểu cách mở rộng text-to-image thành text-to-video: latent diffusion, compression network (VAE), DiT cho dữ liệu 3D, super-resolution không gian và thời gian.
- Hình dung được toàn bộ hệ thống sinh video kiểu Sora, từ ô nhập prompt đến video cuối cùng.

## Chuẩn bị

- Kiến thức nền từ [tuần 1](02-nen-tang-llm-tu-du-lieu-den-chatbot.md): neural network, vòng lặp huấn luyện PyTorch, Transformer và self-attention.
- Kiến thức về embedding và CLIP từ [tuần 2](04-fine-tuning-prompt-engineering-va-rag.md).
- Để chạy ví dụ VAE: Python, PyTorch, matplotlib và một GPU có CUDA (đoạn code gọi `.to('cuda')`). Google Colab với GPU miễn phí là đủ.

---

## 1. Sinh ảnh bằng AI làm được gì

![ChatGPT sinh sơ đồ "System design of a multi-step agent"](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/02-04m56s.jpg)

*Ảnh do ChatGPT (GPT-4o) sinh từ một prompt yêu cầu vẽ sơ đồ thiết kế hệ thống của một multi-step agent.*

Nếu các bạn muốn thấy model sinh ảnh hiện nay mạnh đến đâu, hãy đưa cho ChatGPT một prompt khó, ví dụ: *"I want you to generate an image to show a diagram showing the system design of a multi-step agent"*. Sinh ảnh mèo hay chó dễ hơn nhiều so với sinh một **sơ đồ**: mọi mũi tên, mọi thành phần phải hợp lý về logic, và ảnh cần **render nhiều chữ**.

Khi nhận prompt này, model không trả lời bằng chữ mà tự nhận ra đây là yêu cầu sinh ảnh và chuyển sang chế độ sinh ảnh (hiện một ảnh mờ trong lúc chờ, thường mất từ vài giây đến vài chục giây tuỳ dịch vụ). Kết quả thường là một ảnh có các khối "Environment", "Agent", "Policy", "Value", các mũi tên state, action, reward và tiêu đề "SYSTEM DESIGN OF A MULTI-STEP AGENT". Chính tả đúng, mũi tên hợp lý.

ChatGPT có thể sinh **hai ảnh** để các bạn chọn, và ảnh thứ hai thường khác hẳn: vẫn liên quan đến prompt nhưng có thể có lỗi nhỏ, ví dụ một mũi tên không trỏ đúng vào khối Environment. Đây là đặc điểm chung của model sinh: mỗi lần lấy mẫu cho một kết quả khác nhau.

Để hiểu vì sao đạt được chất lượng này, ta cần đi qua lịch sử của các kỹ thuật sinh ảnh. Có thể chia chúng thành **bốn nhóm**: VAE, GAN, autoregressive modeling và diffusion models. Hầu hết model sinh ảnh, sinh video tiên tiến nhất hiện nay đều dựa trên **diffusion**, nên bài này dành phần lớn cho diffusion và chỉ điểm qua ba nhóm còn lại.

---

## 2. VAE: Variational Autoencoder

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>VAE</b><br/>Encoder: a neural network that maps an input image into a lower-dimensional space<br/>Decoder: another neural network that maps the encoded representation into an image"]
    subgraph TR["VAE training"]
        direction LR
        I1["Image"] --> E1["Encoder"] --> Z1["[ . . . . . ]"] --> D1["Decoder"] --> R1["Reconstructed<br/>image"]
    end
    subgraph INF["VAE inference"]
        direction LR
        E2["Encoder<br/>(crossed out)"] ~~~ S1
        S1["sampled from a multivariate<br/>Gaussian distribution"] -.-> RV["Random<br/>vector"]
        RV --> D2["Decoder"] --> G1["Generated<br/>image"]
    end
    N ~~~ TR
    TR ~~~ INF
    classDef removed stroke-dasharray:4 4,fill:#eee,color:#888
    class E2 removed
```

VAE là một trong những nỗ lực đầu tiên sinh được ảnh thật bằng neural network. Khi mới xuất hiện, cộng đồng rất hào hứng vì lần đầu tiên có một mạng neural sinh được nội dung một cách hợp lý.

![Paper "Auto-Encoding Variational Bayes" (Kingma và Welling)](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/04-07m20s.jpg)

Ý tưởng được giới thiệu trong paper **Auto-Encoding Variational Bayes** (Kingma và Welling, 2013, arXiv 1312.6114). Autoencoder đơn giản đã có từ những năm 1980; paper này làm cho ý tưởng trở nên **xác suất** (probabilistic), nhờ đó model học được phân phối dữ liệu và có thể **lấy mẫu** (sample) ra dữ liệu mới giống phân phối gốc. Paper nặng toán vì cách diễn giải xác suất, nhưng ý tưởng cốt lõi rất đơn giản:

- **Encoder:** một neural network ánh xạ ảnh đầu vào vào một **không gian ít chiều hơn**. Trong các cài đặt ban đầu, đầu ra là một vector 1D gọn và nén, kỳ vọng giữ được mọi chi tiết quan trọng của ảnh.
- **Decoder:** một neural network khác ánh xạ biểu diễn đã mã hoá đó trở lại thành ảnh có **cùng kích thước** với ảnh đầu vào.

**Huấn luyện VAE:** đưa ảnh qua encoder rồi decoder để được ảnh tái tạo (reconstructed image). Loss đo khác biệt giữa ảnh tái tạo và ảnh gốc, ví dụ **MSE** (lấy hiệu từng pixel, bình phương rồi cộng lại). Optimizer cập nhật tham số của cả encoder và decoder để ảnh tái tạo ngày càng giống ảnh gốc.

**Sinh ảnh với VAE (inference):** sau khi huấn luyện, **bỏ encoder**, chỉ giữ decoder. Thay vì mã hoá một ảnh, ta **lấy mẫu ngẫu nhiên một vector** từ phân phối Gaussian nhiều chiều rồi đưa vào decoder. Ảnh sinh ra là ảnh mới, không có trong dữ liệu huấn luyện, nhưng giống phân phối huấn luyện. Ví dụ, nếu huấn luyện trên ảnh chó ngoài trời thì ảnh sinh ra rất có thể cũng là một con chó ngoài trời.

### Thực hành: VAE trên MNIST

![Bộ dữ liệu MNIST trên TensorFlow Datasets](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/05-13m52s.jpg)

**MNIST** là cơ sở dữ liệu chữ số viết tay: 60.000 ảnh huấn luyện, 10.000 ảnh test, ảnh đen trắng 28×28. Mục tiêu là huấn luyện VAE học phân phối này để sinh ra ảnh chữ số trông như viết tay nhưng không có trong dữ liệu gốc.

VAE **rất dễ cài đặt**: nó chỉ là một class Python kế thừa `nn.Module` của PyTorch, với `__init__` và `forward` như mọi model PyTorch. Các đoạn code dưới đây giả định các bạn đã import `torch`, `torch.nn as nn`, `torch.optim as optim`, `matplotlib.pyplot as plt`, và có một `loader` (DataLoader của MNIST với batch size 100).

**Bước 1: định nghĩa model.**

![Class VAE trong notebook MNIST](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/06-16m08s.jpg)

```python
class VAE(nn.Module):

    def __init__(self, input_dim=784, hidden_dim=400, latent_dim=200):
        super(VAE, self).__init__()

        # encoder
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Linear(hidden_dim, latent_dim),
            nn.LeakyReLU(0.2)
            )

        # latent mean and variance
        self.mean_layer = nn.Linear(latent_dim, 2)
        self.logvar_layer = nn.Linear(latent_dim, 2)

        # decoder
        self.decoder = nn.Sequential(
            nn.Linear(2, latent_dim),
            nn.LeakyReLU(0.2),
            nn.Linear(latent_dim, hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Linear(hidden_dim, input_dim),
            nn.Sigmoid()
            )

    def encode(self, x):
        x = self.encoder(x)
        mean, logvar = self.mean_layer(x), self.logvar_layer(x)
        return mean, logvar

    def reparameterization(self, mean, var):
        epsilon = torch.randn_like(var).to('cuda')
        z = mean + var*epsilon
        return z

    def decode(self, x):
        return self.decoder(x)

    def forward(self, x):
        mean, logvar = self.encode(x)
        z = self.reparameterization(mean, logvar)
        x_hat = self.decode(z)
        return x_hat, mean, logvar
```

- **Encoder** gồm hai linear layer xen kẽ phi tuyến (LeakyReLU): 784 → 400 → 200. Con số 784 là 28 × 28.
- **Decoder** làm ngược lại, từ chiều nhỏ lên chiều lớn; layer cuối đưa về đúng `input_dim` để ảnh ra cùng kích thước ảnh vào, và `Sigmoid` đưa giá trị pixel về khoảng 0 đến 1.
- **Phần xác suất:** model không xuất một vector mà xuất **hai vector**, một là mean, một là log của variance, tức một **phân phối**. Ở đây kích thước là 2, nên mỗi ảnh được ánh xạ thành một điểm trong không gian 2 chiều.
- **`forward`:** mã hoá để lấy mean và logvar, **lấy mẫu ngẫu nhiên** một điểm từ phân phối đó (`mean + var * epsilon`, với `epsilon` ngẫu nhiên), rồi giải mã để được `x_hat`, tức ảnh tái tạo.

*Lưu ý:* hàm `forward` truyền `logvar` vào tham số tên `var` và dùng trực tiếp. Công thức reparameterization chuẩn là `z = mean + exp(0.5 * logvar) * epsilon`. Xem thêm ở [Lỗi thường gặp và mẹo](#lỗi-thường-gặp-và-mẹo).

**Bước 2: loss và vòng lặp huấn luyện.**

![Loss function và vòng lặp huấn luyện VAE](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/07-19m44s.jpg)

```python
model = VAE().to('cuda')
optimizer = optim.Adam(model.parameters(), lr=1e-3)

def loss_function(x, x_hat, mean, log_var):
    reproduction_loss = nn.functional.binary_cross_entropy(x_hat, x, reduction='sum')
    KLD = - 0.5 * torch.sum(1+ log_var - mean.pow(2) - log_var.exp())

    return reproduction_loss + KLD

def train(model, optimizer, epochs, x_dim=784):
    model.train()
    for epoch in range(epochs):
        overall_loss = 0
        for batch_idx, (x, _) in enumerate(loader):
            x = x.view(100, x_dim).to('cuda')

            optimizer.zero_grad()

            x_hat, mean, log_var = model(x)
            loss = loss_function(x, x_hat, mean, log_var)

            overall_loss += loss.item()

            loss.backward()
            optimizer.step()

        print("\tEpoch", epoch + 1, "\tAverage Loss: ", overall_loss/(batch_idx*100))
    return overall_loss
```

- Loss gồm hai phần: **binary cross-entropy** giữa ảnh ra và ảnh vào (`reproduction_loss`), cộng với **KL divergence** (`KLD`) đo khoảng cách giữa phân phối (mean, variance) mà encoder xuất ra và phân phối chuẩn (mean 0, variance 1). VAE có thể dùng nhiều loại loss tái tạo khác nhau, MSE cũng là lựa chọn phổ biến.
- Vòng lặp huấn luyện là vòng lặp PyTorch chuẩn (xem lại phần huấn luyện ở [tuần 1](02-nen-tang-llm-tu-du-lieu-den-chatbot.md)): lặp qua các epoch, mỗi lần lấy một batch từ data loader, tính loss, `backward()`, `step()`.
- Dòng `x.view(100, x_dim)` đổi batch 100 ảnh 28×28 thành 100 vector 784 chiều, vì layer đầu của encoder chỉ nhận đầu vào một chiều.
- Gọi `train(model, optimizer, epochs=50)` để huấn luyện 50 epoch. Nên lưu model sau khi huấn luyện (ví dụ vào `mnist_autoencoder.pt`) và lần sau nạp lại nếu file đã có, thay vì huấn luyện lại từ đầu.

**Bước 3: bỏ encoder, dùng decoder để sinh chữ số mới.**

![Bỏ encoder, dùng decoder để sinh chữ số mới](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/08-20m40s.jpg)

```python
MEAN=.2
LOG_VAR=0

z_sample = torch.tensor([[MEAN,LOG_VAR]],dtype=torch.float32).to('cuda')
x_decoded = model.decode(z_sample)
digit = x_decoded.detach().cpu().reshape(28,28)
plt.imshow(digit, cmap='gray')
plt.axis('off')
plt.show()
```

Ở bước này encoder không còn được dùng. Ta tự tạo một điểm `z_sample` trong không gian 2 chiều rồi đưa vào decoder. Ở đây hai toạ độ được gán cố định, nhưng các bạn hoàn toàn có thể chọn ngẫu nhiên. Kết quả là một ảnh giống số **2**; rất khó có ảnh nào trong dữ liệu huấn luyện giống hệt như vậy, nên đây là ảnh mới. Hãy thử thay `MEAN` và `LOG_VAR` để xem chữ số thay đổi thế nào.

### Latent space của VAE

![VAE Latent Space Explorer](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/09-23m12s.jpg)

Nếu nhìn vào **latent space** đã học (không gian 2D sau khi mã hoá), các ảnh huấn luyện tạo thành các **cụm**: tất cả số 1 nằm một vùng, số 3 một vùng… Encoder cố tách các chữ số ra để decoder dễ tái tạo. Chọn một điểm bất kỳ trong không gian này sẽ ra một ảnh:

- Vùng trắng nghĩa là không có ảnh huấn luyện nào được mã hoá ở đó, nên ảnh sinh ra là ảnh mới.
- Ở giữa các cụm (ví dụ giữa 8, 6, 5), ảnh có thể khó đọc.
- Càng xa tâm, ảnh càng kỳ lạ.

**VAE ngày nay:** VAE gần như **không còn được dùng để sinh ảnh** vì mẫu sinh ra thường **mờ** và thiếu chi tiết. Tuy nhiên VAE vẫn rất mạnh và vẫn có mặt trong các diffusion model cho ảnh và video với một vai trò khác: làm compression network, sẽ học ở [mục 15](#15-từ-ảnh-sang-video-latent-diffusion-và-compression-network).

---

## 3. GAN: Generative Adversarial Networks

GAN là một kỹ thuật mang tính cách mạng vào thời điểm ra đời: trước đó, công cụ tốt nhất là VAE với ảnh nhỏ, mờ, chất lượng thấp, còn GAN đột nhiên thay đổi được điều đó.

![Paper "Generative Adversarial Nets" (2014)](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/10-25m52s.jpg)

Ý tưởng do **Ian Goodfellow** và các cộng sự ở Université de Montréal đưa ra trong paper **Generative Adversarial Nets** (2014). Paper nhanh chóng trở thành một trong những paper phổ biến nhất trong lịch sử thị giác máy tính và neural network, được trích dẫn rất nhiều lần. Về toán, GAN đơn giản hơn VAE nhiều và dựa nhiều vào **lý thuyết trò chơi**.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>GANs</b><br/>Generator: A neural network that converts a random noise into an image.<br/>Discriminator: Another neural network that determines whether a given image is real or artificially generated."]
    subgraph TR["GAN training"]
        direction LR
        RV1["Random<br/>vector"] --> G1["Generator"] --> GI1["Generated<br/>image"] --> D1["Discriminator"]
        RI["Real<br/>image"] --> D1
        D1 --> F["Fake"]
        D1 --> R["Real"]
    end
    subgraph INF["GAN inference"]
        direction LR
        RV2["Random<br/>vector"] --> G2["Generator"] --> GI2["Generated<br/>image"] ~~~ D2["Discriminator<br/>(crossed out)"]
    end
    N ~~~ TR
    TR ~~~ INF
    classDef removed stroke-dasharray:4 4,fill:#eee,color:#888
    class D2 removed
```

GAN có hai thành phần, đều là neural network:

- **Generator:** biến một vector nhiễu ngẫu nhiên thành ảnh.
- **Discriminator:** một bộ phân loại, xác định ảnh đầu vào là **thật** (từ tập dữ liệu) hay **giả** (do generator sinh ra).

**Huấn luyện GAN:** hai thành phần "đấu" với nhau. Generator cố sinh ảnh ngày càng tốt, discriminator ngày càng giỏi phân biệt thật giả.

- **Loss của generator:** discriminator càng bị đánh lừa thì loss của generator càng thấp.
- **Loss của discriminator:** đây là bài toán phân loại nên dùng **cross-entropy**; phân loại đúng ảnh giả là giả, ảnh thật là thật thì loss thấp.
- Optimizer cập nhật tham số của cả hai **đồng thời và lặp đi lặp lại**.

Huấn luyện GAN có nhiều khó khăn như **mode collapse** và **vanishing gradients**. Nếu quan tâm, các bạn có thể đọc khoá **GAN** của Google (trong mục Machine Learning, Advanced courses), phần Common Problems nói về các vấn đề này và cách khắc phục. Bài này không đi sâu vì GAN không còn được dùng trong các model text-to-image, text-to-video tiên tiến.

**Sinh ảnh với GAN (inference):** bỏ discriminator, chỉ giữ generator, lấy mẫu nhiễu từ cùng phân phối chuẩn đã dùng khi huấn luyện, và generator sinh ra ảnh trông như dữ liệu huấn luyện.

![StyleGAN2: Official TensorFlow Implementation](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/12-32m24s.jpg)

GAN có rất nhiều biến thể (trang Wikipedia liệt kê conditional GAN, DCGAN, SAGAN, VAEGAN, TransGAN, FlowGAN, bidirectional GAN, CycleGAN…), phần lớn là cải tiến dần so với paper gốc. Đến **StyleGAN** của NVIDIA (rồi StyleGAN2, StyleGAN3), ảnh khuôn mặt trông thật hơn hẳn so với chữ số viết tay của VAE. Điểm thú vị của StyleGAN là cho phép **chỉnh thuộc tính khuôn mặt** (cười, buồn, đeo kính…), vì phân phối học được rất **mượt**: đi trên nó không có bước nhảy, và một số chiều tương ứng với những thuộc tính nhất định.

---

## 4. Autoregressive modeling

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>Auto-regressive modeling</b><br/>image generation is formulated as a sequence generation task,<br/>each part of an image is generated sequentially."]
    subgraph TR["Autoregressive training"]
        direction LR
        RI["Real image"] -- "Convert to sequence" --> S1["1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9"]
        S1 --> M1["Model"] --> S2["2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | ."]
    end
    subgraph INF["Autoregressive inference"]
        direction LR
        SEED["random seed<br/>to start"] -.-> IN["[ ] [ ] [ ] ... [ ]"]
        IN --> M2["Model"] --> OUT["[ ] [ ] [ ] ... [.]<br/>(ends with the end token)"]
        OUT -. "fed back as input" .-> IN
        OUT -- "Convert back to image" --> GI["Generated<br/>image"]
    end
    N ~~~ TR
    TR ~~~ INF
```

Autoregressive modeling đặt bài toán theo cách khác: **sinh ảnh là bài toán sinh chuỗi**, mỗi phần của ảnh được sinh **lần lượt**. Mỗi ảnh có thể coi là một chuỗi pixel, hoặc một chuỗi patch (ví dụ patch 3×3 pixel).

- **Huấn luyện:** chuyển ảnh thật thành chuỗi (1, 2, 3, …, mỗi số là một pixel), rồi huấn luyện model học **phân phối có điều kiện** và cách các pixel đồng xuất hiện (co-occurrence), giống hệt cách LLM học dự đoán token tiếp theo.
- **Sinh ảnh:** bắt đầu từ một pixel khởi tạo ngẫu nhiên, model sinh từng pixel một, mỗi pixel **có điều kiện trên mọi pixel đã sinh trước đó**, cho đến end token. Sau đó chuyển chuỗi ngược lại thành ảnh.

![PixelCNN (arXiv 1606.05328)](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/14-36m32s.jpg)

Ý tưởng này xuất hiện trong paper **Conditional Image Generation with PixelCNN Decoders** (DeepMind, 2016). Model dùng **CNN** để quét ảnh và học tính cục bộ, dự đoán mỗi pixel từ các pixel lân cận đã sinh. Paper này chưa dùng Transformer.

![Paper "Image Transformer" (Google Brain, 2018)](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/15-37m36s.jpg)

Paper **Image Transformer** (Google Brain, 2018) giữ ý tưởng của PixelCNN nhưng thay CNN bằng **Transformer**. Transformer được thiết kế cho chuỗi (xem lại [tuần 1](02-nen-tang-llm-tu-du-lieu-den-chatbot.md)): self-attention cho phép chú ý đến mọi pixel đã sinh để dự đoán pixel tiếp theo. Điểm mới của paper chủ yếu là thay backbone.

**Lợi thế lớn của Transformer: dễ thêm điều kiện.** Ta có thể chỉ định loại ảnh muốn sinh (chó, mèo, đĩa…) bằng các **cross-attention layer** để model chú ý đến điều kiện đó trong suốt quá trình sinh. Mở rộng tự nhiên là dùng **mô tả bằng văn bản** làm điều kiện: văn bản được tokenize thành chuỗi số, và khi dự đoán pixel tiếp theo, model cross-attend đến chuỗi đó. Đây chính là **text-to-image**.

![DALL·E: "an armchair in the shape of an avocado"](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/16-40m56s.jpg)

Nỗ lực thành công đầu tiên dùng Transformer cho text-to-image là **DALL·E** của OpenAI (công bố ngày 5/1/2021, paper *Zero-Shot Text-to-Image Generation*): Transformer dự đoán lần lượt từng image token, có điều kiện trên văn bản. Ví dụ nổi tiếng là "an armchair in the shape of an avocado".

**Ưu điểm** của autoregressive: dùng được Transformer, nhờ self-attention nên sinh ảnh chất lượng cao, độ phân giải cao và **mạch lạc** (các pixel hợp lý khi nhìn tổng thể), và **linh hoạt** khi thêm điều kiện như văn bản. Tuy vậy, gần như mọi model text-to-image và text-to-video tiên tiến hiện nay **không** dựa trên autoregressive mà dựa trên diffusion.

---

## 5. Diffusion models

![Diffusion models: diffusion training và diffusion inference](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/17-43m20s.jpg)

Diffusion models coi sinh ảnh là một **quá trình lặp**: một neural network khử nhiễu (denoise) ảnh từng bước, biến nhiễu thành một ảnh có nghĩa.

- **Huấn luyện:** lấy ảnh gốc trong dữ liệu huấn luyện, **thêm nhiễu** qua nhiều bước cho đến khi được ảnh nhiễu (vẫn còn chút dấu vết của ảnh gốc). Rồi huấn luyện diffusion model dự đoán nhiễu, hoặc dự đoán phiên bản ít nhiễu hơn một chút. Dùng model này lặp đi lặp lại sẽ khử nhiễu dần đến khi được ảnh rõ. Tham số được cập nhật sao cho ảnh tái tạo gần ảnh gốc nhất.
- **Sinh ảnh:** bắt đầu từ **nhiễu ngẫu nhiên**, đưa qua diffusion model nhiều lần để khử nhiễu từng bước, cuối cùng được một ảnh mới, chưa từng thấy, nhưng xấp xỉ phân phối dữ liệu huấn luyện.

Diffusion là nền tảng của hầu hết model text-to-image và text-to-video tốt nhất hiện nay, nên phần còn lại của bài tập trung vào cách xây, huấn luyện và dùng diffusion model.

![DDPM (arXiv 2006.11239): mẫu CelebA-HQ 256×256](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/18-45m28s.jpg)

Hai paper nền tảng các bạn nên biết:

- Diffusion được giới thiệu lần đầu năm **2015** trong paper *Deep Unsupervised Learning using Nonequilibrium Thermodynamics* (Stanford, UC Berkeley), rất nặng lý thuyết: forward process, backward process, học phân phối dữ liệu…
- Năm **2020**, paper **Denoising Diffusion Probabilistic Models (DDPM)** của UC Berkeley lần đầu dùng diffusion sinh thành công ảnh độ phân giải cao hơn. Ảnh mẫu 256×256 trên CelebA-HQ trông như thật, gây bất ngờ lớn cho cộng đồng lúc đó.

![DALL·E 2: các mẫu 1024×1024](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/19-47m20s.jpg)

Không lâu sau, OpenAI công bố **DALL·E 2**. Khác DALL·E 1 (autoregressive), DALL·E 2 chuyển sang **diffusion** do thành công của phương pháp này, vẫn có điều kiện trên văn bản. Ví dụ "a teddy bear on a skateboard in Times Square" trông tự nhiên và chất lượng cao. Từ MNIST đến đây chỉ mất vài năm, và ngày nay các model còn sinh ảnh chất lượng cao hơn, nhanh hơn và rẻ hơn nhiều.

---

## 6. So sánh bốn cách tiếp cận

```mermaid
flowchart LR
    subgraph T2I["Text-to-Image"]
        direction LR
        V["VAE"] ~~~ G["GANs"] ~~~ A["Auto-regressive"] ~~~ D["Diffusion"]
    end
    classDef red fill:#f9c6cf,stroke:#333,color:#000
    classDef green fill:#b9f6c1,stroke:#333,color:#000
    class V,G red
    class A,D green
```

| Đặc điểm | VAE | GAN | Autoregressive | Diffusion |
|---|---|---|---|---|
| Quality | Low | Moderate | High | Exceptional |
| Speed | Fast | Fast | Slow | Slow |
| Training stability | Stable | Unstable | Stable | Stable |
| Control over generation | Limited | Limited | Flexible | Moderate |
| Facial manipulation | No | Yes | No | No |
| Novelty | Limited | Limited | High | High |
| Resource intensity | Moderate | Moderate | High | High |

Hai dòng quan trọng nhất là **chất lượng** và **tốc độ**:

- **Chất lượng:** VAE và GAN không còn đáp ứng nhu cầu hiện nay (GAN tốt hơn VAE nhưng vẫn chưa đủ). Autoregressive và diffusion đều rất ấn tượng; nhiều công ty, startup và paper nhận thấy **diffusion cho ảnh đẹp và chất lượng hơn**, dù thỉnh thoảng vẫn có cách tiếp cận lai hoặc dựa trên autoregressive.
- **Tốc độ:** ngược lại, VAE và GAN nhanh, còn autoregressive và diffusion **chậm**. Vì vậy tăng tốc sinh ảnh là một hướng nghiên cứu rất sôi động (xem [mục 12](#12-bước-4-diffusion-sampling)).

---

## 7. Từ sinh ảnh ngẫu nhiên đến text-to-image

```mermaid
flowchart TB
    subgraph A[" "]
        direction LR
        DM1["Diffusion<br/>Model"] --> O1["Output image"]
    end
    VS(["vs."])
    subgraph B[" "]
        direction LR
        P["A dog playing!"] --> DM2["Diffusion<br/>Model"] --> O2["Output image"]
    end
    A ~~~ VS
    VS ~~~ B
```

Các kỹ thuật trên, sau khi huấn luyện, sinh ảnh **ngẫu nhiên**: bắt đầu từ nhiễu và cho ra một ảnh bất kỳ xấp xỉ dữ liệu huấn luyện, người dùng không kiểm soát được kết quả. Ví dụ trang **This Person Does Not Exist** (từ thời GAN): mỗi lần tải lại trang, GAN sinh một khuôn mặt người không có thật, nhưng các bạn không chỉ định được giới tính hay thuộc tính như đeo kính.

Vì vậy ngành chuyển sang **text-to-image (T2I)**: vẫn là cùng kỹ thuật (autoregressive hoặc diffusion) nhưng mở rộng thành **sinh có điều kiện**, người dùng cung cấp văn bản làm điều kiện (ví dụ "A dog playing!"). Phần lớn paper và model hiện nay là text-to-image, nên phần còn lại của bài cũng tập trung vào T2I.

---

## 8. Các model text-to-image hiện nay

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    subgraph OA["OpenAI's DALL-E — https://openai.com/index/dall-e-3/"]
        D["DALL·E 1 (2021) --> 256 × 256 px<br/>DALL·E 2 (2022) --> 256px, 512px, 1024px<br/>DALL·E 3 (2023) --> 1024 × 1024 px (square), 1792 × 1024 px (landscape), 1024 × 1792 px (portrait)<br/>GPT-4o and GPT-image-1 (2025)"]
    end
    subgraph GI["Google's Imagen — https://deepmind.google/models/imagen/"]
        I["Imagen 1 (2022) --> 64 x 64 (1024px after two super-res stages)<br/>Imagen 2 (2023-24) --> 1024 × 1024 px (can be up-scaled 2K or 4K)<br/>Imagen 3 (2024) --> 1024 × 1024 px (1:1, 3:4, 4:3, 9:16, 16:9)<br/>Imagen 4 Ultra (June 2025)"]
    end
    OA ~~~ GI
```

| OpenAI | Độ phân giải | Google | Độ phân giải |
|---|---|---|---|
| DALL·E 1 (2021) | 256×256 px | Imagen 1 (2022) | 64×64 (1024 px sau hai tầng super-resolution) |
| DALL·E 2 (2022) | 256, 512, 1024 px | Imagen 2 (2023–24) | 1024×1024 (có thể upscale lên 2K hoặc 4K) |
| DALL·E 3 (2023) | 1024×1024 (vuông), 1792×1024 (ngang), 1024×1792 (dọc) | Imagen 3 (2024) | 1024×1024 (tỉ lệ 1:1, 3:4, 4:3, 9:16, 16:9) |
| GPT-4o và GPT-image-1 (2025) | | Imagen 4 Ultra (tháng 6/2025) | |

Mỗi thế hệ mới đều tốt hơn rõ rệt: độ phân giải cao hơn, nhiều tỉ lệ khung hình hơn.

### OpenAI

![DALL·E 2: "A photorealistic image of an astronaut riding a horse"](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/23-54m32s.jpg)

**DALL·E 2** chủ yếu giống DALL·E 1, khác biệt chính là chuyển từ autoregressive sang diffusion, nhờ đó chất lượng tăng mạnh và sinh được ảnh 512 và 1K. Ví dụ "a photorealistic image of an astronaut riding a horse" bám sát văn bản và chất lượng cao.

![Kiến trúc unCLIP trong paper DALL·E 2](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/24-56m00s.jpg)

Điểm hay của DALL·E 2 là có **paper kỹ thuật** (*Hierarchical Text-Conditional Image Generation with CLIP Latents*). Kiến trúc unCLIP dùng CLIP (đã học ở [tuần 2](04-fine-tuning-prompt-engineering-va-rag.md)) cùng các thành phần bổ sung như **prior**: phía trên đường chấm là quá trình huấn luyện CLIP, phía dưới là quá trình text-to-image, trong đó CLIP text embedding đi qua prior để thành image embedding, rồi decoder diffusion sinh ảnh. Phần diffusion trong bài này chồng lấn nhiều với DALL·E 2; nếu muốn biết các chi tiết riêng như prior, các bạn có thể đọc paper.

**DALL·E 3** (2023) sinh được 1K và nhiều tỉ lệ khung hình (vuông, ngang, dọc). Trang giới thiệu chỉ có ví dụ, không có chi tiết kỹ thuật.

![Ví dụ sinh ảnh của GPT-4o: bảng trắng viết tay](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/25-58m08s.jpg)

Năm 2025, OpenAI ra **GPT-4o image generation** (tháng 3) rồi đưa **gpt-image-1** lên API (khoảng tháng 4). Hai model này cũng không có chi tiết kỹ thuật công khai, nhưng rất giỏi **render chữ**, điểm mà các model trước thường kém (sai chính tả, chữ vô nghĩa). Trong ví dụ bảng trắng viết tay, chữ gần như không có lỗi và nội dung bám một chủ đề có nghĩa.

> **Cập nhật (11/2026):** OpenAI đã ra thế hệ kế tiếp là **gpt-image-2** (ChatGPT Images 2.0, tháng 4/2026). Bài này giữ các ví dụ từ giữa năm 2025; hãy xem trang model của OpenAI để biết model hiện hành.

![GPT-ImgEval (arXiv 2504.02782): ba kiến trúc phỏng đoán cho GPT-4o](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/26-59m20s.jpg)

Paper **GPT-ImgEval** đánh giá và "dịch ngược" để phỏng đoán cách GPT-4o sinh ảnh. Hình 1 liệt kê ba kiểu pipeline: (a) AR + diffusion head, (b) native AR, (c) stitching AR + diffusion. Tóm lại, nhóm tác giả cho rằng có thể đó là **kiến trúc lai**: phần autoregressive giúp model render chữ tốt, còn một decoder diffusion giúp sinh ảnh rất chất lượng. Đây chỉ là phỏng đoán nhưng đáng đọc.

### Thử nghiệm: cùng một prompt trên nhiều model

Cách tốt nhất để cảm nhận khác biệt giữa các model là chạy cùng một prompt. Nếu các bạn đưa prompt *"a taco studying machine learning at sunrise on a mountaintop"* cho ChatGPT, Gemini và FLUX, cả ba đều cho ảnh hợp lý, nhưng khác nhau rõ ở bố cục và độ chân thực:

![ChatGPT (o3) sinh ảnh "a taco studying machine learning at sunrise on a mountaintop"](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/27-60m00s.jpg)

**ChatGPT (dùng gpt-image-1):** kết quả hợp lý, bám prompt, nhưng có thể tốt hơn: chiếc laptop quay sai hướng, lẽ ra chiếc taco phải nhìn vào laptop.

![Gemini 2.5 Pro sinh ảnh taco](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/30-63m36s.jpg)

**Gemini 2.5 Pro:** model suy nghĩ trước (phần thinking cho thấy nó quyết định gọi tool `image_generation`), đúng như cơ chế [tool calling](06-ai-agent-workflow-tool-calling-va-mcp.md) và [reasoning](08-reasoning-model-va-inference-time-scaling.md) đã học. Ở ví dụ này, ảnh của Gemini tốt hơn ảnh của ChatGPT: taco nhìn vào cuốn sách machine learning, laptop có sơ đồ, sách xếp chồng hợp lý về vật lý.

![FLUX Playground sinh ảnh taco](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/31-65m52s.jpg)

**FLUX:** chiếc taco nhìn vào thiết bị đang cầm nên bố cục hợp lý hơn ảnh của OpenAI, dù chiếc taco trông kém thật hơn của Google. Đánh giá kiểu này mang tính chủ quan, nên khi chọn model cho sản phẩm, các bạn hãy tự thử với các prompt của chính mình.

### Google

![Ví dụ sinh bằng Imagen 4 Ultra trên Google for Developers](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/28-61m28s.jpg)

Google bắt đầu với **Imagen 1** (2022, chỉ 64×64), rồi Imagen 2 (1K), Imagen 3 (1K, nhiều tỉ lệ), và (tính đến giữa năm 2025) mới nhất là **Imagen 4** và **Imagen 4 Ultra**; từ cuối năm 2025 Google còn có dòng sinh ảnh dựa trên Gemini là Nano Banana, Nano Banana Pro và Nano Banana 2 (tháng 2/2026). Imagen 4 ấn tượng không kém model của OpenAI: render chữ rất tốt, bám prompt cao, sinh được nhiều phong cách và lĩnh vực.

![Thông số Imagen 4 trên Vertex AI](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/29-62m08s.jpg)

Khi dùng Imagen 4 qua Vertex AI, các bạn cần biết các thông số:

- **Độ phân giải theo tỉ lệ:** 1:1 1024×1024, 3:4 896×1280, 4:3 1280×896, 9:16 768×1408, 16:9 1408×768.
- **Ngôn ngữ prompt:** English, Chinese, Hindi, Japanese, Korean, Portuguese, Spanish.
- **Giới hạn:** 20 request API mỗi phút mỗi project, 1 ảnh mỗi request text-to-image, ảnh tải lên tối đa 10 MB, prompt tối đa 480 token.

### FLUX và các model khác

Ngoài OpenAI và Google còn rất nhiều công ty xây model riêng: **FLUX**, **Midjourney**, **Stable Diffusion**… FLUX của **Black Forest Labs** gần đây rất ấn tượng. FLUX Playground cho 200 credit miễn phí khi tạo tài khoản và có bốn chế độ:

- **Generate:** sinh ảnh từ prompt.
- **Edit:** sửa ảnh tải lên.
- **Fill:** inpainting (vẽ lại một vùng trong ảnh).
- **Expand:** outpainting (mở rộng ảnh ra ngoài khung).

Ngoài ra có các nền tảng cho dùng thử và so sánh nhiều model ảnh, video (ví dụ Qwen-Image) trên cùng một giao diện, tiện để các bạn thử nhanh trước khi chọn.

![Từ MNIST năm 2015 đến ảnh taco năm 2025](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/32-66m08s.jpg)

*Chỉ trong khoảng 10 năm, ta đi từ chữ số viết tay mờ của VAE đến những ảnh như chiếc taco.*

### Leaderboard text-to-image

![Text-to-image leaderboard trên LMArena](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/33-67m20s.jpg)

Giống như LLM ([tuần 1](02-nen-tang-llm-tu-du-lieu-den-chatbot.md)), text-to-image cũng có **leaderboard** trên LMArena:

| Hạng | Model | Score | Tổ chức |
|---|---|---|---|
| 1 | gpt-image-1 | 1135 | OpenAI |
| 2 | imagen-4.0-generate-preview-06-06 | 1115 | Google |
| 3 | flux-1-kontext-max | 1071 | Black Forest Labs |
| 3 | flux-1-kontext-pro | 1067 | Black Forest Labs |
| 3 | seedream-3 | 1065 | ByteDance |
| 4 | imagen-3.0-generate-002 | 1060 | Google |

*Lưu ý:* leaderboard thay đổi liên tục; bảng trên là ảnh chụp giữa năm 2025.

Các model trong top 10 đều có giấy phép **Proprietary** (đóng). Model mở đầu tiên trong danh sách là một bản FLUX, tiếp theo là một model Stable Diffusion mở, nhưng có thể có khoảng cách chất lượng lớn so với model tốt nhất.

---

## 9. Xây model text-to-image bước 1: chuẩn bị dữ liệu

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    subgraph Q["How to build a Text-to-Image model?"]
        direction TB
        S1["1- Data preparation"] ~~~ S2["2- Model architecture"] ~~~ S3["3- Diffusion training"] ~~~ S4["4- Diffusion sampling"]
    end
```

Giống mọi model machine learning, xây một model text-to-image dựa trên diffusion có **bốn khía cạnh**. Các mục 9 đến 12 đi lần lượt qua từng khía cạnh:

1. **Data preparation:** dùng dữ liệu gì, chuẩn bị thế nào.
2. **Model architecture:** ghép các layer nào thành model.
3. **Diffusion training:** đầu vào, đầu ra, loss là gì, tối ưu cái gì.
4. **Diffusion sampling:** sau khi huấn luyện, sinh ảnh mới thế nào.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    subgraph TOP["1#46; Data preparation"]
        direction LR
        P["Text prompt:<br/>#quot;A boat on an ocean#quot;"] --> SYS["Text-to-Image<br/>System"] --> IMG["[image of a boat<br/>on an ocean]"]
        IMG -- "==>" --- PAIRS["millions of image-caption pairs"]
    end
    TP["<b>text preparation</b><br/>handle missing captions<br/>enhance captions<br/>remove poorly-matched pairs"]
    IP["<b>image preparation</b><br/>filter small images<br/>filter duplicated images<br/>filter inappropriate images<br/>filter low-aesthetic images<br/>adjust dimensions"]
    TOP -.-> TP
    TOP -.-> IP
    subgraph PIPE[" "]
        direction LR
        OI["Original<br/>image"] --> RS["Resize"] --> CC["Center Crop"] --> NP["Normalize<br/>Pixels"] --> PI["Prepared<br/>image"]
    end
    IP ~~~ PIPE
```

Hệ thống nhận prompt ("A boat on an ocean") và sinh ảnh, nên dữ liệu huấn luyện phải có cùng dạng: **hàng triệu cặp ảnh và caption**. Ảnh thu từ internet thường kèm tiêu đề hoặc caption do người dùng viết, nhưng nhiều cặp bị nhiễu, nên cần chuẩn bị cả phần chữ lẫn phần ảnh.

### Chuẩn bị phần văn bản

| Vấn đề | Cách xử lý |
|---|---|
| **Thiếu caption** | Bỏ ảnh đi (không lý tưởng vì mất dữ liệu quý), hoặc tốt hơn là dùng model đã huấn luyện sẵn để **sinh caption chi tiết**: các model captioning chuyên dụng, multimodal LLM như ChatGPT, hoặc model mở như Qwen |
| **Caption kém** (quá ngắn, mơ hồ, sai) | **Enhance captions:** đưa mọi ảnh qua vision language model để sinh lại caption chi tiết, chính xác hơn |
| **Cặp không khớp** | Dùng model như **CLIP** (hai encoder cho text và ảnh) đo mức độ text mô tả đúng ảnh, rồi loại các cặp khớp kém |

### Chuẩn bị phần ảnh

- **Lọc ảnh nhỏ:** ảnh quá nhỏ ít tín hiệu để học.
- **Lọc ảnh trùng lặp (deduplication):** embed ảnh bằng model đã huấn luyện sẵn, phân cụm, rồi trong mỗi cụm chỉ giữ một vài ảnh (trường hợp cực đoan là một ảnh mỗi cụm).
- **Lọc ảnh không phù hợp:** bạo lực, khoả thân và các nhóm nội dung không mong muốn khác.
- **Lọc ảnh kém thẩm mỹ** bằng model chấm điểm thẩm mỹ.
- **Điều chỉnh kích thước:** ảnh internet có đủ cỡ, mà model thường cần đầu vào cố định. Pipeline: ảnh gốc → **Resize** về kích thước hoặc tỉ lệ cố định → **Center Crop** thành ảnh vuông → **Normalize Pixels** để huấn luyện ổn định hơn → ảnh đã chuẩn bị.

### Bộ dữ liệu mở

![Blog LAION: LAION-Aesthetics, LAION-5B, LAION-400M](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/36-78m24s.jpg)

Các bạn không nhất thiết phải tự thu thập từ đầu. Bộ dữ liệu mở nổi tiếng nhất là của **LAION**: **LAION-400M** (2021, 400 triệu cặp ảnh và text) và **LAION-5B** (2022, 5,85 tỉ cặp). Quy mô rất quan trọng để diffusion model hoạt động tốt và tổng quát hoá. Các công ty lớn như Google còn có dữ liệu nội bộ, dùng được nếu giấy phép cho phép.

![Paper "High-Resolution Image Synthesis with Latent Diffusion Models" (arXiv 2112.10752)](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/37-79m20s.jpg)

Để tham khảo cách huấn luyện diffusion model và lọc dữ liệu trong thực tế, hãy đọc paper **High-Resolution Image Synthesis with Latent Diffusion Models** (LMU Munich, IWR Heidelberg và Runway ML). **Stable Diffusion** của Stability AI được xây dựng dựa trên paper này. Paper làm việc trong latent space, khác một chút so với phần text-to-image ở đây; các bạn sẽ học latent space ở phần text-to-video.

Kết quả của bước này là các cặp prompt và ảnh rất sạch, có thể kết hợp dữ liệu mở (LAION-5B, LAION-400M) với dữ liệu nội bộ.

---

## 10. Bước 2: kiến trúc U-Net và DiT

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    subgraph IO["2#46; Model architecture — Diffusion Input-output"]
        direction LR
        NI["Noisy image<br/>from previous step"] --> DM["Diffusion<br/>Model"] --> PN["Predicted<br/>noise"] -- "Noise removal" --> RI["Refined<br/>image"]
        TXT["A boat on<br/>an ocean"] --> TE["Text Encoder"] --> DM
        EQ["[noisy image] − [predicted noise] = [refined image]"] -.- RI
    end
    ARCH["Diffusion architectures:<br/>1- U-Net<br/>2- Diffusion Transformer"]
    IO ~~~ ARCH
```

Kiến trúc là cách ghép các layer (xem lại phần kiến trúc ở [tuần 1](02-nen-tang-llm-tu-du-lieu-den-chatbot.md)) thành model. Trước hết, hãy xác định **đầu vào và đầu ra** của diffusion model:

- **Đầu vào:** ảnh nhiễu từ bước trước, cùng văn bản (ví dụ "A boat on an ocean") đã đi qua text encoder.
- **Đầu ra:** model dự đoán **nhiễu**. Lấy ảnh nhiễu trừ nhiễu dự đoán, ta được ảnh rõ hơn (refined image).

Hai kiến trúc phổ biến cho sinh ảnh là **U-Net** và **Diffusion Transformer (DiT)**.

### U-Net

![Paper U-Net (2015): kiến trúc hình chữ U](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/39-83m44s.jpg)

U-Net ra đời trong paper *U-Net: Convolutional Networks for Biomedical Image Segmentation* (2015), ban đầu không phải để sinh ảnh mà để phân đoạn ảnh y sinh. Nhưng kiến trúc có những đặc điểm khiến nó rất hợp với sinh ảnh. Nó gồm các **convolution layer** (trượt kernel qua ảnh), **downsampling** (thu nhỏ feature map) và **upsampling** (phóng to lại). Đi xuống, ảnh nhỏ dần còn số kênh (độ sâu feature) tăng dần; đi lên thì ngược lại.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart LR
    subgraph OUT["UNet: A sequence of downsampling blocks, followed by a sequence of upsampling blocks"]
        IMG["Image<br/>64 × 64 × 3"] --> D1
        subgraph UN["U-Net"]
            subgraph DB["Downsampling blocks"]
                D1["D"] --> D2["D"] -- "..." --> D3["D"]
            end
            subgraph UB["Upsampling blocks"]
                U1["U"] --> U2["U"] -- "..." --> U3["U"]
            end
            D3 --> U1
        end
        U3 --> PN["Predicted noise<br/>64 × 64 × 3"]
        FM["Intermediate feature maps:<br/>32×32×128, 16×16×256, 8×8×512, 4×4×1024,<br/>8×8×512, 16×16×256, 32×32×128"] -.- UN
    end
```

Theo dõi kích thước tensor qua U-Net trong hình:

- Ảnh đầu vào **64×64×3**.
- Qua các **downsampling block (D)**: 32×32×128 → 16×16×256 → 8×8×512 → 4×4×1024 (rất sâu).
- Qua các **upsampling block (U)**: 8×8×512 → 16×16×256 → 32×32×128.
- Đầu ra **predicted noise 64×64×3**, **cùng kích thước với đầu vào**.

Đó là lý do U-Net hợp với diffusion: đầu vào là ảnh, đầu ra là ảnh cùng kích thước.

- Mỗi **downsampling block** là chuỗi convolution, có thể kèm normalization và activation.
- Mỗi **upsampling block** dùng **transposed convolution** để tăng kích thước, kèm normalization và phi tuyến.

U-Net gốc **không có điều kiện**. Để thêm văn bản, ta mã hoá văn bản bằng **text encoder** (một text embedding model đã huấn luyện sẵn như ở [tuần 2](04-fine-tuning-prompt-engineering-va-rag.md), văn bản nghĩa gần nhau thì vector gần nhau), rồi thêm các layer như **cross-attention** để khi học feature mới, model chú ý đến các token văn bản.

### DiT: Diffusion Transformer

![Paper "Scalable Diffusion Models with Transformers" (arXiv 2212.09748)](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/41-87m36s.jpg)

Paper **DiT** (*Scalable Diffusion Models with Transformers*, Peebles và Xie) chuyển từ model dựa trên convolution sang model **hoàn toàn dựa trên Transformer**. Các model gần đây đều dựa trên DiT thay cho U-Net, vì self-attention giúp ảnh chất lượng hơn nhiều, và Transformer **scale** tốt: càng nhiều dữ liệu, càng nhiều compute thì model càng tốt.

```mermaid
flowchart BT
    subgraph RIGHT["Patchify"]
        direction BT
        II["Input image<br/>48 × 48"] --> DV
        subgraph PAT[" "]
            direction BT
            DV["Divide"] --> FL["Flatten"] --> PR["Projection"]
        end
        PR --> SEQ["Sequence of patch embeddings<br/>1, 2, 3, ..., 9 (each of size c)"]
        DV -.- G["3 × 3 patches"]
        FL -.- F["16 × 16 --> 256"]
    end
    subgraph LEFT["DiT"]
        direction BT
        NI["Noisy image"] --> PA
        subgraph DIT[" "]
            direction BT
            PA["Patchify"] --> PE["Positional Encoding"] --> TR["Transformer"] --> UP["Unpatchify"]
        end
        UP --> PN["Predicted noise"]
        C["Conditions<br/>(e.g., text prompt)"] --> TR
    end
```

Kiến trúc DiT đơn giản hoá, đọc từ dưới lên:

1. **Noisy image** là đầu vào.
2. **Patchify:** Transformer cần chuỗi token, mà ảnh là pixel 2D, nên phải chuyển thành chuỗi vector. Với ảnh đầu vào 48×48:
   - **Divide:** chia logic thành 3×3 = 9 patch, mỗi patch 16×16.
   - **Flatten:** duỗi mỗi patch 16×16 thành vector 256 chiều.
   - **Projection:** một linear layer chiếu vector về kích thước mong muốn `c`, vì `c` chính là kích thước đầu vào của Transformer và ảnh hưởng đến các siêu tham số của nó.
   - Kết quả là **chuỗi 9 patch embedding**, mỗi embedding đại diện một vùng ảnh.
3. **Positional Encoding:** gắn thông tin vị trí. Với ảnh 2D có hai lựa chọn: **1D** (đánh số 1, 2, …, 9) hoặc **2D** (mỗi patch có hàng và cột: (1,1), (1,2), (1,3), (2,1)…).
4. **Transformer:** chuỗi các Transformer block biến đổi các patch embedding. **Conditions** (ví dụ text prompt) được đưa vào Transformer qua **cross-attention**.
5. **Unpatchify:** ngược lại với patchify, chuyển chuỗi vector thành **predicted noise** có cùng kích thước ảnh.

---

## 11. Bước 3: huấn luyện diffusion

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>Training</b><br/>1#46; Forward process<br/>2#46; Backward process"]
    subgraph FP["Forward process"]
        direction LR
        F0["x<sub>0</sub>"] --> F1["x<sub>1</sub>"] -- "Noise addition<br/>..." --> F2["x<sub>t-1</sub>"] --> F3["x<sub>t</sub>"]
    end
    subgraph BP["Backward process"]
        direction RL
        B3["x<sub>t</sub>"] --> DMb["Diffusion<br/>Model"] --> B2["x<sub>t-1</sub>"] -- "Noise reduction<br/>..." --> B1["x<sub>1</sub>"] --> DMa["Diffusion<br/>Model"] --> B0["x<sub>0</sub>"]
    end
    N ~~~ FP
    FP ~~~ BP
```

Dù dùng U-Net hay DiT, đầu vào và đầu ra đều giống nhau: ảnh nhiễu vào, ảnh (hoặc nhiễu) cùng kích thước ra. Huấn luyện bằng diffusion có hai quá trình:

- **Forward process:** từ ảnh sạch `x_0`, thêm nhiễu ngẫu nhiên lặp lại `t` lần để được `x_1`, …, `x_t`. `t` được **lấy mẫu ngẫu nhiên**, lúc thêm ít nhiễu, lúc thêm nhiều.
- **Backward process:** đây là nơi việc học thực sự diễn ra. `x_t` cùng các điều kiện (văn bản) được đưa vào diffusion model để khử nhiễu một chút. Có paper cho model xuất ảnh đã khử nhiễu, có paper cho model xuất **nhiễu cần loại bỏ**; nhiều paper cho thấy **dự đoán nhiễu** giúp huấn luyện tốt hơn.

**Loss** của hầu hết diffusion model là **MSE** giữa nhiễu thật (ground truth) và nhiễu dự đoán, tính trên từng pixel.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    L["<b>For each training pair:</b><br/>1#46; Noise addition: Randomly sample a timestep and use it to add noise to the input image.<br/>2#46; Preparation of conditioning signals<br/>3#46; Noise prediction: The model receives the noisy image as input and predicts the added noise<br/>4#46; Loss calculation: MSE between the actual noise and the predicted noise"]
    subgraph LOOP["Training loop"]
        direction LR
        DS["<b>Training dataset</b><br/>ID 1: [image], caption #quot;A boat in an ocean#quot;<br/>ID 2: ..."] --> FWD["Forward<br/>Process"]
        TS["Timestep<br/>Sampling"] -- "t=800" --> FWD
        FWD -- "1#46; Noise addition" --> NIMG["Noised image<br/>at t=800"]
        NIMG --> DM["Diffusion<br/>Model"]
        DM -- "3#46; Noise prediction" --> PN["[predicted noise]"]
        T8["t=800"] --> TE["Timestep<br/>Encoder"]
        CAP["A boat in an<br/>ocean"] --> TXE["Text<br/>Encoder"]
        TE -- "2#46; Preparation of<br/>conditioning signals" --> DM
        TXE --> DM
        FWD -.- EQ["[image] + [noise] = [noised image]"]
        EQ <-- "4#46; Loss calculation" --> PN
    end
    L ~~~ LOOP
```

Với mỗi cặp (ảnh, caption) trong dữ liệu, một bước huấn luyện gồm bốn việc:

1. **Noise addition:** lấy mẫu ngẫu nhiên một timestep và dùng nó để thêm nhiễu vào ảnh đầu vào. Timestep thường nằm trong khoảng 1 đến 1000: 1000 là rất nhiều nhiễu, 1 là một bước nhiễu. Ví dụ `t = 800` qua forward process cho ảnh nhiễu ở `t = 800`.
2. **Preparation of conditioning signals:** caption ("A boat in an ocean") qua **text encoder** (ví dụ CLIP) thành chuỗi vector; timestep qua **timestep encoder**. Timestep là điều kiện bắt buộc, vì nó cho model biết ảnh nhiễu đến mức nào để dự đoán nhiễu phù hợp.
3. **Noise prediction:** diffusion model nhận ảnh nhiễu và các điều kiện, đi qua các layer (patchify, Transformer, unpatchify) và dự đoán nhiễu đã thêm.
4. **Loss calculation:** MSE giữa nhiễu thật (đã biết từ việc 1) và nhiễu dự đoán. Optimizer cập nhật tham số để lần sau dự đoán chính xác hơn.

Lặp vòng này trên toàn bộ dữ liệu, model sẽ giỏi dự đoán nhiễu từ ảnh nhiễu, timestep và caption. Nếu muốn hiểu lý thuyết xác suất phía sau (ví dụ vì sao nên dự đoán nhiễu thay vì ảnh), các bạn có thể đọc paper DDPM.

---

## 12. Bước 4: diffusion sampling

```mermaid
flowchart LR
    subgraph S["Sampling"]
        direction LR
        RNS["Random Noise<br/>Sampler"] --> X999["x<sub>999</sub>"] --> DM1["Diffusion<br/>Model"] --> X998["x<sub>998</sub>"] -- "..." --> DM2["Diffusion<br/>Model"] --> X0["x<sub>0</sub>"]
        P1["Input text<br/>prompt"] --> DM1
        P2["Input text<br/>prompt"] --> DM2
    end
```

Sau khi huấn luyện, sampling khá đơn giản và là một **quá trình lặp**:

1. **Random Noise Sampler** sinh nhiễu ngẫu nhiên `x_999` (nhiễu hoàn toàn nên timestep là 999).
2. Đưa vào diffusion model cùng **input text prompt** và timestep. Model dự đoán nhiễu, trừ đi để được `x_998` ít nhiễu hơn (đã thấy chút dấu vết hình ảnh).
3. Lặp lại cho đến `x_1`; bước cuối cho ra `x_0` rõ nét, không còn nhiễu.

Vì khi huấn luyện timestep lấy trong khoảng 1 đến 1000, sampling truyền thống cũng mất **1000 bước**, nên rất chậm. Các cải tiến:

- Paper **DDIM** đặt lại bài toán sampling, loại bỏ tính ngẫu nhiên, giảm từ 1000 xuống còn khoảng **50 bước**.
- **Distillation** và **consistency models** giảm tiếp xuống 20 hoặc 10 bước, cực đoan là 2 hoặc 1 bước.
- Trong thực tế, các công ty thường dùng **20 đến 50 bước** để cân bằng chất lượng và tốc độ.

Đến đây các bạn đã có đủ bốn bước xây text-to-image dựa trên diffusion: chuẩn bị dữ liệu (kèm dữ liệu mở), dùng U-Net hoặc DiT (model mới đều là DiT), huấn luyện qua forward và backward process, rồi sinh ảnh bằng diffusion sampling.

---

## 13. Đánh giá model text-to-image

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart LR
    subgraph E["Evaluation"]
        direction TB
        A["#45; Image quality"] ~~~ B["#45; Image diversity"] ~~~ C["#45; Image-text alignment"]
    end
```

Đánh giá một model T2I theo ba khía cạnh:

- **Image quality:** chất lượng ảnh sinh ra.
- **Image diversity:** model phải sinh được ảnh **đa dạng**. Nếu ảnh mèo nào cũng cùng phong cách, cùng màu, cùng ngoài trời thì không tốt.
- **Image-text alignment:** ảnh phải khớp với prompt; chất lượng và đa dạng tốt mà không đúng yêu cầu thì vô dụng.

### Inception Score (IS)

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>Image quality and diversity: Inception score (IS)</b><br/>1- Generating images<br/>2- Computing class probabilities<br/>3- Calculating the marginal distribution<br/>4- Computing KL divergence<br/>5- Calculating the Inception score"]
    subgraph FLOW[" "]
        direction LR
        M["Model"] -- "(1)" --> IMGS["[generated<br/>images]"]
        IMGS -- "(2)" --> INC["Inception<br/>V3"] --> PROB["[class probability<br/>histogram<br/>per image]"]
        PROB -- "(3)" --> MARG["Marginal<br/>distribution"]
        MARG -- "(4) KL-divergence" --> KL["KL(image histogram, marginal) = Score<br/>KL(image histogram, marginal) = Score<br/>...<br/>KL(image histogram, marginal) = Score"]
        KL -- "(5)" --> IS["Inception<br/>score"]
    end
    N ~~~ FLOW
```

IS đo cả chất lượng và độ đa dạng, gồm năm bước:

1. **Generating images:** dùng model sinh ảnh từ một tập prompt.
2. **Computing class probabilities:** đưa ảnh qua **Inception V3**, một model phân loại đã huấn luyện sẵn (khoảng 1000 lớp), để được phân phối xác suất lớp cho từng ảnh. Phân phối **nhọn** nghĩa là ảnh rõ ràng thuộc một lớp (tốt); phân phối **phẳng** nghĩa là không rõ ảnh là gì.
3. **Calculating the marginal distribution:** có thể hình dung là trung bình các phân phối trên. Nếu ảnh đa dạng, phân phối biên phải **phẳng** (ảnh phủ mọi lớp).
4. **Computing KL divergence** giữa phân phối của từng ảnh và phân phối biên, ra một score cho mỗi ảnh. Ta muốn các score này **cao** (từng ảnh nhọn, phân phối biên phẳng).
5. **Calculating the Inception score:** lấy trung bình các KL divergence trên mọi ảnh rồi lấy hàm mũ: IS = exp(E[KL(p(y|x) ‖ p(y))]).

### FID

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>FID</b><br/>1- Generating images<br/>2- Extracting features<br/>3- Calculating mean and covariance<br/>4- Computing Fréchet distance"]
    subgraph FLOW[" "]
        direction LR
        M["Model"] -- "(1)" --> FI["Fake images"]
        FI -- "(2)" --> INC["Inception<br/>V3"]
        RI["Real images"] --> INC
        INC --> FF["Fake image<br/>features"]
        INC --> RF["Real image<br/>features"]
        FF -- "(3)" --> FS["Fake mean<br/>Fake covariance"]
        RF -- "(3)" --> RS["Real mean<br/>Real covariance"]
        FS -- "(4)" --> FID["FID score"]
        RS -- "(4)" --> FID
    end
    N ~~~ FLOW
```

**FID** cũng đo chất lượng và độ đa dạng, cũng dựa vào Inception V3, nhưng **so với ảnh thật**:

1. **Generating images:** sinh ảnh (fake images).
2. **Extracting features:** đưa cả ảnh giả và ảnh thật qua Inception V3 để lấy vector feature (vector 2048 chiều từ lớp pooling cuối, không phải xác suất lớp).
3. **Calculating mean and covariance** của feature ảnh giả và của feature ảnh thật, đại diện cho thống kê của mỗi nhóm.
4. **Computing Fréchet distance** giữa hai bộ thống kê, ra **FID score**: cho biết thống kê của ảnh giả gần thống kê ảnh thật đến đâu, tức ảnh giả "thật" đến mức nào.

Khác với IS (càng cao càng tốt), FID là khoảng cách nên **càng thấp càng tốt**.

### Image-text alignment

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart LR
    subgraph OUT["Image-text alignment: Use a pre-trained model like CLIP to measure alignment"]
        T1["A boat on an ocean"] --> TE
        T2["A boat in lake"] --> TE
        T3["A train in city"] --> TE
        IMG["[image of a boat<br/>on an ocean]"] --> IE
        subgraph CLIP["CLIP model"]
            TE["Text<br/>Encoder"]
            IE["Image<br/>Encoder"]
        end
        TE --> V["[text embedding] × 3"]
        IE --> V4["[image embedding]"]
        V -.-> ES
        V4 -.-> ES
        ES["<b>Embedding space</b><br/>points for the image, #quot;A boat on an ocean#quot; and #quot;A boat in lake#quot; lie close together;<br/>the point for #quot;A train in city#quot; lies apart"]
    end
```

Metric phổ biến là **CLIP similarity score**. CLIP có text encoder và image encoder được huấn luyện để dùng chung một không gian embedding (xem [tuần 2](04-fine-tuning-prompt-engineering-va-rag.md)). Với mỗi prompt, ta lấy ảnh do model sinh ra, ánh xạ cả hai vào không gian embedding và đo khoảng cách: gần thì khớp cao, xa thì ảnh không đúng prompt. Trong hình, ảnh chiếc thuyền nằm gần "A boat on an ocean" và "A boat in lake", xa "A train in city".

---

## 14. Các model text-to-video hiện nay

![Paper "Video Diffusion Models"](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/50-114m16s.jpg)

Ngay sau thành công của diffusion với ảnh, paper **Video Diffusion Models** của Google mở rộng U-Net cho dữ liệu video. Kết quả lúc đó ấn tượng nhưng ngày nay trông khá đơn giản.

```mermaid
flowchart TB
    subgraph TV["Text-to-video existing models"]
        direction LR
        GV["<b>Google Veo</b><br/>Veo 3"] ~~~ OS["<b>OpenAI's Sora</b><br/>OpenAI Sora"] ~~~ O["Kling<br/>Wan<br/>Seedance<br/>..."]
    end
```

Tương tự ảnh, các công ty bắt đầu xây và cải tiến dòng text-to-video riêng:

- **Google Veo:** Veo 1, Veo 2, **Veo 3** (tháng 5/2025) sinh được cả **âm thanh** cùng video; bản kế tiếp là Veo 3.1 (cuối năm 2025).
- **OpenAI Sora:** công bố tháng 2/2024 với bài viết *Video generation models as world simulators*. Bài không có chi tiết kiến trúc, chỉ nói Sora dựa trên diffusion và dùng một **compressor** để nén pixel vào latent space nhỏ hơn. Cộng đồng có dự án **Open-Sora** để tái tạo gần giống Sora.
- Các công ty khác: **Kling**, **Wan**, **Seedance** (ByteDance)…

![Sora sinh video taco từ cùng prompt](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/52-118m56s.jpg)

Tại thời điểm bài giảng (giữa năm 2025), Sora có trong giao diện ChatGPT: trang Explore để xem nội dung đã sinh, ô mô tả video, và các tuỳ chọn loại (video), tỉ lệ khung hình (dọc, vuông, ngang), độ phân giải (tối đa khoảng 1K), thời lượng (5 đến 20 giây) và số video (1, 2 hoặc 4). Nếu các bạn dùng lại prompt taco với độ phân giải cao, 10 giây, video sinh ra có thể khá "ngớ ngẩn": chiếc taco đột nhiên biến mất, laptop xoay rồi taco lại xuất hiện. Model rất ấn tượng nhưng chưa hoàn hảo, nhất là với những lĩnh vực mà dữ liệu huấn luyện chưa phủ tốt. Giữ cho vật thể nhất quán qua các frame là một trong những điểm khó nhất của sinh video.

> **Cập nhật (11/2026):** OpenAI ra Sora 2 cuối tháng 9/2025, rồi thông báo ngừng Sora vào ngày 24/3/2026. Phần mô tả giao diện ở trên chỉ còn giá trị minh hoạ.

![Artificial Analysis Video Arena Leaderboard (Text to Video)](tai-lieu/10-mo-hinh-sinh-anh-va-video-diffusion-dit/slides/53-119m36s.jpg)

Leaderboard video (Artificial Analysis Video Arena trên Hugging Face):

| Hạng | Model | Arena ELO | Phát hành |
|---|---|---|---|
| 1 | Seedance 1.0 (ByteDance Seed) | 1,287 | 6/2025 |
| 2 | Veo 3 Preview (No Audio) (Google) | 1,242 | 5/2025 |
| 3 | Waver 1.0 (ByteDance) | 1,194 | 7/2025 |
| 4 | Veo 3 Fast Preview (No Audio) (Google) | 1,193 | 5/2025 |
| 6 | Veo 2 (Google) | 1,134 | 12/2024 |
| 8 | Wan 2.2 A14B (Alibaba) | 1,115 | 7/2025 |
| 10 | Sora (OpenAI) | 1,046 | 12/2024 |

*Lưu ý:* bảng trên là ảnh chụp giữa năm 2025, thứ hạng thay đổi rất nhanh.

Sora chỉ đứng thứ 10, không còn thuộc nhóm tiên tiến nhất. Các model video tốt nhất đều đóng; model mở đầu tiên là **Wan** của Alibaba, mới ra mà đã vào top 10.

---

## 15. Từ ảnh sang video: latent diffusion và compression network

```mermaid
flowchart TB
    subgraph L["Text-to-video input and output"]
        direction LR
        P["#quot;A dog playing fetch in a<br/>park on a sunny day#quot;<br/><br/>Text prompt"] --> SYS["Text-to-Video<br/>System"] --> GV["Generated video"]
    end
    EQ(["=="])
    subgraph R[" "]
        direction LR
        P1["Text prompt"] --> TI["Text-to-Image<br/>System"] --> I1["[one image]"]
        P2["Text prompt"] --> TVS["Text-to-Video<br/>System"] --> V2["[video]"]
        V2 --- FR["120 frames"]
        FR -.-> EXP["Expensive"]
    end
    L ~~~ EQ
    EQ ~~~ R
```

Text-to-video rất giống text-to-image: đầu vào là prompt ("A dog playing fetch in a park on a sunny day"), đầu ra là video, tức một **chuỗi frame** (ví dụ 120 frame). T2I sinh một ảnh, còn T2V phải sinh hàng trăm ảnh nên **đắt hơn rất nhiều**. Về bản chất vẫn là bài toán sinh (chuỗi) ảnh, nên phần lớn kiến trúc và chi tiết huấn luyện giữ nguyên như diffusion cho ảnh. Phần này tập trung vào những gì **khác**.

### Latent Diffusion Model (LDM)

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart LR
    subgraph OUT["Latent Diffusion Model (LDM): operate in a lower-dimensional latent space rather than directly in the pixel space."]
        OV["Original video"] -- "Compression" --> LAT
        subgraph LS["Latent space"]
            LAT["Latent<br/>representations"] -- "+ noise" --> LDM["Latent<br/>Diffusion<br/>Model"] --> PN["Predicted<br/>noise"]
        end
    end
```

Ý tưởng khác biệt chính trong text-to-video là **latent diffusion model**: thay vì làm việc trong **pixel space**, ta làm việc trong một **latent space ít chiều hơn**. Video gốc được nén (compression) thành latent representation, thêm nhiễu, và latent diffusion model dự đoán nhiễu trong latent space. Việc này quan trọng vì video có rất nhiều dư thừa: các pixel lân cận thường giống nhau, hai frame liền nhau cũng rất giống nhau.

### Compression network

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>Compression network</b><br/>a neural network that maps video pixels to a latent space."]
    subgraph A[" "]
        direction LR
        OV["Original video"] --> VE["Visual<br/>Encoder"] --> LAT["Latent<br/>representation"] --> VD["Visual<br/>Decoder"] --> RV["Reconstructed video"]
    end
    subgraph B[" "]
        direction LR
        RAW["input: a raw video<br/>120 × 1280 × 720"] --> VE2["Visual<br/>Encoder"] --> OUT["15 × 160 × 90"]
        RAW -.-> PX1["110,592,000<br/>pixels"]
        OUT -.-> PX2["216,000<br/>pixels"]
    end
    NOTE["output: a compressed latent representation,<br/>reducing both its frame count (temporal dimension)<br/>and its resolution (spatial dimensions).<br/><br/>==> 512 times more efficient"]
    N ~~~ A
    A ~~~ B
    B ~~~ NOTE
```

Compression network là một neural network ánh xạ pixel video vào latent space, gồm hai phần:

- **Visual encoder:** từ pixel space (video gốc) sang latent representation.
- **Visual decoder:** từ latent representation trở lại pixel space (video tái tạo).

Cấu trúc này chính là **VAE** đã học ở [mục 2](#2-vae-variational-autoencoder). VAE không còn dùng để sinh ảnh hay video, nhưng VAE hoặc các biến thể của nó được dùng làm **compression network**.

**Nén giúp được bao nhiêu?** Hãy tính cho video 1280 × 720, 120 frame:

| | Số frame | Độ phân giải | Tổng số "pixel" |
|---|---|---|---|
| Video gốc (pixel space) | 120 | 1280 × 720 | 110.592.000 |
| Sau VAE, downsampling 8 theo không gian và thời gian | 15 | 160 × 90 | 216.000 |

Diffusion model chỉ phải xử lý lượng dữ liệu nhỏ hơn khoảng **512 lần** (8 × 8 × 8). Vì vậy ngay cả bài viết về Sora cũng nhắc đến compression network.

---

## 16. Chuẩn bị dữ liệu video

Huấn luyện diffusion model trong latent space cũng có bốn bước: data preparation, model architecture, training và sampling, và chồng lấn nhiều với text-to-image. Các mục 16 đến 19 chỉ tập trung vào phần khác biệt.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>Data preparation</b><br/>#45; Filter inappropriate videos<br/>#45; Standardize videos<br/>#45; Precompute video representations in the latent space"]
    F["<b>Filtering:</b><br/>#45; Filter inappropriate videos<br/>#45; Remove low-quality or short videos<br/>#45; Remove duplicated videos (deduplication)<br/>#45; Remove harmful videos"]
    S["<b>Standardizing:</b><br/>#45; Adjust video length: Split longer videos into five-second clips<br/>#45; Standardize frame rate: Re-encode the videos to a fixed FPS<br/>#45; Adjust video dimensions: Resize and crop videos to a standard size"]
    subgraph PIPE["Data preparation pipeline"]
        direction LR
        O["Original training videos"] -- "Filtering" --> V1["[videos]"] -- "Standardizing" --> V2["[videos]"] -- "Precomputing<br/>latents" --> LT["[latents]"] --> ST[("Storage")]
    end
    N ~~~ F
    F ~~~ S
    S ~~~ PIPE
```

Dữ liệu là các cặp **caption và video**. Pipeline: original training videos → **Filtering** → **Standardizing** → **Precomputing latents** → **Storage**.

**Filtering:**

- Lọc video không phù hợp (dùng model đã huấn luyện sẵn để phát hiện vấn đề giấy phép, logo, bạo lực, khoả thân…).
- Loại video chất lượng thấp hoặc quá ngắn.
- Loại video trùng hoặc gần trùng (deduplication).
- Loại video có hại.

**Standardizing** (video có đủ thời lượng, độ phân giải, định dạng):

- **Điều chỉnh độ dài:** cắt video dài thành clip ngắn, thường 5 giây (có thể 10 giây).
- **Chuẩn hoá frame rate:** encode lại video về một FPS cố định.
- **Điều chỉnh kích thước:** resize và crop về kích thước chuẩn, giống như với ảnh.

**Precompute latents:** dùng VAE đã huấn luyện trên video để chuyển mọi video thành latent representation **ngay trong bước chuẩn bị dữ liệu**, trước khi huấn luyện diffusion model chính, rồi lưu vào storage.

**Caption:** giống ảnh, đảm bảo caption chính xác và chi tiết (nếu không thì dùng vision language model để caption lại), rồi đưa qua text encoder thành chuỗi vector. Dữ liệu huấn luyện cuối cùng là các **video latent** cùng **caption embedding** để làm điều kiện.

---

## 17. Mở rộng DiT cho video

```mermaid
flowchart BT
    subgraph MA["Model architecture: Same DiT can be extended to work with video inputs"]
        direction BT
        NI["Noisy image"] --> PA
        subgraph DIT["DiT"]
            direction BT
            PA["Patchify"] --> PE["Positional Encoding"] --> TR["Transformer"] --> UP["Unpatchify"]
        end
        UP --> PN["Predicted noise"]
        C["Conditions<br/>(e.g., text prompt)"] --> TR
    end
```

Vài công trình đầu mở rộng U-Net cho video bằng cách chèn thêm các layer liên quan đến video, nhưng vì DiT đã thành kiến trúc chuẩn nên ở đây ta tập trung vào DiT. Video là chuỗi ảnh nên là dữ liệu **3D** (thêm chiều thời gian). Cần sửa ba chỗ: patchify, positional encoding và unpatchify.

### Sửa patchify

```mermaid
flowchart BT
    subgraph VIDS["Modify patchify: video"]
        direction BT
        V["Video"] --> D2
        subgraph P2["Patchify"]
            direction BT
            D2["Divide"] --> F2["Flatten"] --> PR2["Projection"]
        end
        PR2 --> E2["Patch embedding<br/>c × 18"]
        D2 -.- G2["3 × 3 × 2 cubes"]
    end
    subgraph IMGS["Modify patchify: image"]
        direction BT
        I["Image"] --> D1
        subgraph P1["Patchify"]
            direction BT
            D1["Divide"] --> F1["Flatten"] --> PR1["Projection"]
        end
        PR1 --> E1["Patch embedding<br/>c × 9"]
        D1 -.- G1["3 × 3 patches"]
    end
```

Với ảnh, Divide chia thành patch 2D, Flatten duỗi mỗi patch, Projection chiếu về kích thước mong muốn. Với video, Divide chia theo **cả không gian lẫn thời gian**, nên mỗi patch là một **khối lập phương** (cube). Khối đó vẫn duỗi được thành vector 1D, và từ đây mọi thứ giống ảnh. Khác biệt duy nhất là **độ dài chuỗi**: ảnh có 9 patch thì chuỗi dài 9, còn video trong ví dụ có 3 × 3 × 2 = **18** patch.

### Sửa positional encoding

```mermaid
flowchart BT
    subgraph VID["Positional encoding function: video"]
        direction BT
        C["1,1,1 | 1,1,2 | 1,1,3<br/>1,2,1 | 1,2,2 | 1,2,3<br/>...<br/><br/>3D encoding<br/>of a video"] --> FC["F(i, j, k) -> v<sub>i,j,k</sub>"]
        D["1 | 2 | 3<br/>4 | 5 | 6<br/>...<br/><br/>1D encoding<br/>of a video"] --> FD["F(i) -> v<sub>i</sub>"]
    end
    subgraph IMG["Positional encoding function: image"]
        direction BT
        A["1,1 | 1,2 | 1,3<br/>2,1 | 2,2 | 2,3<br/>3,1 | 3,2 | 3,3<br/><br/>2D encoding<br/>of an image"] --> FA["F(i, j) -> v<sub>i,j</sub>"]
        B["1 | 2 | 3<br/>4 | 5 | 6<br/>7 | 8 | 9<br/><br/>1D encoding<br/>of an image"] --> FB["F(i) -> v<sub>i</sub>"]
    end
    classDef fn fill:#f9c6cf,stroke:#b55,color:#000
    class FA,FB,FC,FD fn
```

Ta cần một hàm ánh xạ vị trí thành vector (có thể là hàm cố định hoặc hàm học được). Có nhiều cách thiết kế:

| Dữ liệu | 1D encoding | Encoding nhiều chiều |
|---|---|---|
| Ảnh | Đánh số 1…9, hàm `F(i) → v_i` | 2D: mỗi patch có (hàng, cột) như (1,1), (1,2)…, hàm `F(i, j) → v_{i,j}` |
| Video | Đánh số 1…18, hàm `F(i) → v_i` | 3D: mỗi khối có (hàng, cột, thời gian) như (1,1,1), (1,1,2)…, hàm `F(i, j, k) → v_{i,j,k}` |

### Sửa unpatchify

Unpatchify phải xuất ra video 3D; phần cần sửa chủ yếu là bước **reshape** để predicted noise có cùng hình dạng với đầu vào 3D.

Sau ba thay đổi này, cùng một DiT hỗ trợ được cả đầu vào 2D lẫn 3D. Điều kiện và các phần khác giữ nguyên: Transformer cross-attend đến các conditioning signal.

---

## 18. Huấn luyện model video và các thách thức

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart LR
    subgraph T["Training"]
        A["Very similar to training an image diffusion model.<br/><br/>For each training pair:<br/>#45; Noise addition<br/>#45; Noise prediction<br/>#45; Loss calculation"]
    end
    subgraph C["Training challenges"]
        B["#45; Lack of large-scale video-text data<br/>#45; Computational cost of high-resolution video generation"]
    end
    T ~~~ C
```

Huấn luyện **rất giống** huấn luyện diffusion cho ảnh: với mỗi cặp dữ liệu, thêm nhiễu vào video, model dự đoán nhiễu, tính loss (MSE) và optimizer cập nhật tham số DiT. Nhưng chiều thời gian làm chuỗi rất dài, kéo theo hai thách thức:

- **Thiếu dữ liệu video-text quy mô lớn:** với ảnh có bộ dữ liệu mở 5 tỉ cặp, với video thì không có thứ tương tự.
- **Chi phí tính toán** khi sinh video, nhất là video độ phân giải cao.

### Giải pháp cho thiếu dữ liệu

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>Lack of large-scale video-text data</b><br/>Train on both images and videos"]
    subgraph S1["Strategy 1"]
        direction LR
        IT1[("Image–text<br/>pairs")] --> TR["Training"]
        VT1[("Video–text<br/>pairs")] --> TR
        TR --> VM1(["Video<br/>DiT Model"])
    end
    subgraph S2["Strategy 2"]
        direction LR
        IT2[("Image–text<br/>pairs")] --> PT["Pretraining"] --> IM(["Image<br/>DiT Model"]) --> FT["Finetuning"] --> VM2(["Video<br/>DiT Model"])
        VT2[("Video–text<br/>pairs")] --> FT
    end
    N ~~~ S1
    S1 ~~~ S2
```

Huấn luyện trên **cả ảnh lẫn video**. Làm được vì ảnh có thể coi là video chỉ có một frame.

- **Strategy 1:** gộp cặp ảnh-text và cặp video-text, huấn luyện một Video DiT model trên tất cả.
- **Strategy 2:** **pretrain** trên cặp ảnh-text để được Image DiT model, rồi **fine-tune** trên cặp video-text để được Video DiT model. Cách này có thể hội tụ nhanh hơn: model học thông tin không gian (khái niệm, màu sắc, vật thể) trước, rồi học khía cạnh thời gian (chuyển động, hành động) sau.

### Giải pháp cho chi phí tính toán

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>More efficient training</b><br/>#45; Employ an LDM-based approach<br/>#45; Precompute video representations:<br/>#45; Utilize a spatial super-resolution model:<br/>#45; Utilize a temporal super-resolution model:<br/>#45; Use distributed training"]
    LDM["Latent<br/>Diffusion Model<br/>(DiT)"] -- "(1) Generated video (latent space): 40 × 23 × 8" --> VD["Visual<br/>Decoder"]
    VD -- "(2) Generated video (pixel space): 320 × 180 × 60" --> SSR["Spatial<br/>Super-Resolution<br/>(4X upsampling)"]
    SSR -- "(3) 1280 × 720 × 60" --> TSR["Temporal<br/>Super-Resolution<br/>(2X upsampling)"]
    TSR -- "(4)" --> FV["Final video<br/>1280 × 720 × 120"]
    N ~~~ LDM
```

- **Dùng LDM:** huấn luyện compression network (VAE) và chỉ huấn luyện diffusion model trong latent space.
- **Precompute video representations** trong bước chuẩn bị dữ liệu, không tính latent lúc huấn luyện.
- **Spatial super-resolution model:** model riêng chỉ để tăng độ phân giải không gian.
- **Temporal super-resolution model:** model riêng chỉ để tăng số frame.
- **Distributed training** và các kỹ thuật khác.

Ghép lại, pipeline sinh video hiệu quả trông như sau:

1. **Latent Diffusion Model (DiT)** sinh video trong latent space (khối 40 × 23 × 8), nhỏ và chưa xem được. Đây là số minh hoạ đã làm tròn: 180/8 = 22,5 và 60/8 = 7,5.
2. **Visual Decoder** của VAE đưa về pixel space: 320 × 180, 60 frame. Đã là video xem được, nhưng độ phân giải thấp và chỉ 60 frame.
3. **Spatial Super-Resolution (4X upsampling)** tăng độ phân giải lên 1280 × 720, giữ nguyên 60 frame.
4. **Temporal Super-Resolution (2X upsampling)** giữ nguyên độ phân giải, tăng lên 120 frame. Ví dụ model sinh 12 FPS thì temporal super-resolution nâng lên 24 FPS, FPS mong muốn.

---

## 19. Sinh video

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%
flowchart TB
    N["<b>Generation</b><br/>1- Iteratively denoises the sample until a fully denoised video representation in the latent space is obtained<br/>2- Decode the denoised latents to pixel space"]
    subgraph FLOW[" "]
        direction LR
        RN["Random<br/>latent noise"] --> L1["Latent<br/>Diffusion<br/>Model"] --> L2["Latent<br/>Diffusion<br/>Model"] -- "..." --> L3["Latent<br/>Diffusion<br/>Model"] --> DL["Denoised<br/>latents"] --> VD["Visual<br/>Decoder"] --> GV["Generated video"]
        TE1["a dog walking outside<br/>--> Text Encoder"] --> L1
        TE2["a dog walking outside<br/>--> Text Encoder"] --> L2
        TE3["a dog walking outside<br/>--> Text Encoder"] --> L3
    end
    N ~~~ FLOW
```

Quá trình sinh gần như không đổi so với text-to-image, chỉ khác là nhiễu ngẫu nhiên giờ là **3D** và nằm trong **latent space** (không gian mà diffusion model được huấn luyện):

1. Lấy mẫu **random latent noise**.
2. Prompt ("a dog walking outside") qua **text encoder** thành điều kiện cho **latent diffusion model**.
3. Model khử nhiễu lặp lại nhiều bước cho đến khi được **denoised latents** (biểu diễn video đã khử nhiễu hoàn toàn trong latent space).
4. **Visual decoder** của VAE giải mã latent sang pixel space thành **generated video**.

Nếu muốn video độ phân giải cao hơn, nối tiếp (cascade) thêm các model spatial và temporal super-resolution.

---

## 20. Thiết kế một hệ thống sinh video hoàn chỉnh

```mermaid
flowchart TB
    subgraph SD["ML System Design"]
        U(("User"))
        U <-- "(1) Type prompt" --> AC["Prompt<br/>Auto-Complete"]
        U -- "(2) Submit prompt" --> PSS["Prompt Safety<br/>Service"]
        PSS --> S1{"Safe?"}
        S1 -- "Yes (3a)" --> PE["Prompt<br/>Enhancer"]
        S1 -- "No (3b)" --> RJ1["Reject<br/>request"]
        PE -- "(4)" --> VG["Video<br/>Generator"]
        VG <-- "(5a)" --> TE(["Text<br/>Encoder"])
        VG <-- "(5b)" --> LDM(["LDM"])
        VG -- "(6)" --> VD["Visual<br/>Decoder"]
        VD -- "(7)" --> HD["Harm<br/>Detector"]
        HD --> S2{"Safe?"}
        S2 -- "Yes (8a)" --> SSR["Spatial<br/>Super-Resolution"]
        S2 -- "No (8b)" --> RJ2["Reject<br/>request"]
        SSR -- "(9)" --> TSR["Temporal<br/>Super-Resolution"]
        TSR -- "(10)" --> OUT["Generated<br/>video"]
    end
```

Model latent diffusion chỉ là **một thành phần nhỏ** trong toàn bộ hệ thống như Sora (điều này cũng đúng với hệ thống text-to-image). Các bước khi người dùng nhập prompt:

1. **Prompt Auto-Complete:** khi người dùng gõ, gợi ý cách hoàn thành prompt (có thể là heuristic hoặc machine learning), giống autocomplete của Google. Thành phần này chủ yếu cho tiện.
2. **Prompt Safety Service** (guardrail đầu vào): khi người dùng gửi prompt, dịch vụ này kiểm tra prompt có an toàn không. **3b:** không an toàn (ví dụ yêu cầu video không phù hợp) thì **từ chối**. **3a:** an toàn thì chuyển tiếp.
3. **Prompt Enhancer:** prompt gốc có thể mơ hồ, sai chính tả, sai ngữ pháp, thiếu chi tiết; thành phần này viết lại và bổ sung chi tiết khi cần.
4. **Video Generator:** tương tác với **text encoder (5a)** và **LDM (5b)** đã huấn luyện để lấy mẫu, đầu ra nằm trong latent space.
5. **Visual Decoder** của VAE chuyển đầu ra sang pixel space.
6. **Harm Detector** (guardrail đầu ra): đôi khi model vẫn sinh nội dung không phù hợp. **8b:** không an toàn thì từ chối. **8a:** an toàn thì đi tiếp.
7. **Spatial Super-Resolution (9)** tăng độ phân giải không gian, rồi **Temporal Super-Resolution (10)** tăng FPS, ra **generated video** cuối cùng.

Cùng tư duy hệ thống này được áp dụng ở Project 5: các bạn nạp một số model sinh ảnh, sinh video thật, và xây cơ chế giống ChatGPT, trong đó prompt là câu hỏi thông thường thì trả lời, là yêu cầu sinh ảnh thì gọi model ảnh, là yêu cầu sinh video thì chuyển sang model video.

---

## Lỗi thường gặp và mẹo

- **Công thức reparameterization trong VAE.** Encoder xuất `logvar` (log của variance), nên khi lấy mẫu phải đổi về độ lệch chuẩn: `z = mean + exp(0.5 * logvar) * epsilon`. Đoạn code MNIST ở trên truyền thẳng `logvar` vào vị trí của độ lệch chuẩn; model vẫn chạy và sinh được chữ số, nhưng đó không phải công thức chuẩn. Khi tự viết VAE, hãy dùng công thức đúng.
- **Batch size cứng trong vòng lặp.** `x.view(100, x_dim)` giả định mọi batch có đúng 100 ảnh. Nếu các bạn đổi batch size của `loader`, hoặc batch cuối bị thiếu ảnh, hãy dùng `x.view(-1, x_dim)` hoặc đặt `drop_last=True` cho DataLoader.
- **Code gắn cứng `'cuda'`.** Các đoạn code gọi `.to('cuda')` trực tiếp, nên sẽ lỗi trên máy không có GPU. Hãy chạy trên môi trường có GPU (ví dụ Colab) hoặc thay bằng biến `device`.
- **Lưu model sau khi huấn luyện.** Huấn luyện 50 epoch mất thời gian; lưu trọng số (ví dụ `mnist_autoencoder.pt`) rồi nạp lại ở lần chạy sau.
- **Đừng tin một ảnh duy nhất.** Mỗi lần lấy mẫu cho kết quả khác nhau, và lỗi logic nhỏ (mũi tên trỏ sai, vật thể quay sai hướng, vật thể biến mất giữa video) rất hay gặp. Khi so sánh model, hãy chạy nhiều mẫu với cùng prompt.
- **Chú ý giới hạn API.** Ví dụ Imagen 4 trên Vertex AI giới hạn 20 request mỗi phút mỗi project, 1 ảnh mỗi request, prompt tối đa 480 token. Thiết kế ứng dụng (retry, hàng đợi) theo các giới hạn này.
- **Cân bằng số bước sampling.** Nhiều bước hơn thường cho chất lượng tốt hơn nhưng chậm hơn; 20 đến 50 bước là khoảng thực tế phổ biến.

---

## Câu hỏi thường gặp

**VAE đã lỗi thời, vậy có cần học không?**
Có. VAE không còn dùng để sinh ảnh trực tiếp vì ảnh mờ, nhưng nó là compression network trong các latent diffusion model cho ảnh và video. Không có VAE nén dữ liệu khoảng 512 lần, huấn luyện model video sẽ cực kỳ tốn kém.

**Vì sao diffusion model dự đoán nhiễu thay vì dự đoán trực tiếp ảnh sạch?**
Cả hai cách đều có paper sử dụng, nhưng nhiều nghiên cứu cho thấy dự đoán nhiễu giúp huấn luyện tốt hơn. Lý giải xác suất chi tiết nằm trong paper DDPM.

**Vì sao timestep phải là một điều kiện của model?**
Cùng một model phải khử nhiễu ở mọi mức, từ ảnh gần như toàn nhiễu (`t` gần 1000) đến ảnh gần sạch (`t` nhỏ). Timestep cho model biết ảnh đang nhiễu đến mức nào để dự đoán lượng nhiễu phù hợp.

**Vì sao sinh ảnh bằng diffusion chậm, và làm sao tăng tốc?**
Sampling truyền thống đi ngược từng bước trong 1000 timestep, mỗi bước là một lần chạy model. DDIM giảm xuống khoảng 50 bước; distillation và consistency models giảm tiếp còn 10 đến 20, thậm chí 1 đến 2 bước.

**Văn bản được đưa vào model sinh ảnh như thế nào?**
Văn bản đi qua một text encoder (ví dụ CLIP) thành chuỗi vector. Trong U-Net hoặc DiT, các layer cross-attention cho phép model chú ý đến các vector này khi khử nhiễu.

**IS và FID khác nhau thế nào?**
Cả hai dùng Inception V3 và đo chất lượng lẫn độ đa dạng. IS chỉ nhìn ảnh sinh ra (phân phối lớp của từng ảnh so với phân phối biên, càng cao càng tốt). FID so thống kê feature của ảnh sinh với ảnh thật (khoảng cách Fréchet, càng thấp càng tốt). Cả hai đều không đo việc ảnh có khớp prompt hay không; việc đó dùng CLIP similarity score.

**Không có đủ dữ liệu video-text thì huấn luyện model video thế nào?**
Tận dụng dữ liệu ảnh, coi ảnh là video một frame: hoặc huấn luyện chung ảnh và video, hoặc pretrain trên ảnh rồi fine-tune trên video. Cách thứ hai giúp model học nội dung không gian trước, chuyển động sau.

**Vì sao không sinh thẳng video 1280 × 720, 120 frame bằng một model?**
Quá đắt. Hệ thống thực tế sinh video nhỏ trong latent space, decode ra độ phân giải thấp và FPS thấp, rồi dùng các model spatial và temporal super-resolution riêng để nâng lên kích thước và FPS mong muốn.

---

## Tóm tắt

- **Bốn họ mô hình sinh ảnh:** VAE (encoder nén ảnh, decoder tái tạo; sinh ảnh chỉ dùng decoder với vector ngẫu nhiên, ảnh thường mờ), GAN (generator đấu với discriminator; huấn luyện không ổn định; StyleGAN chỉnh được thuộc tính khuôn mặt), autoregressive (sinh ảnh như sinh chuỗi pixel; PixelCNN, Image Transformer, DALL·E 1), diffusion (khử nhiễu lặp; DDPM, DALL·E 2). Diffusion cho chất lượng tốt nhất nhưng chậm.
- **Text-to-image** là sinh có điều kiện: văn bản qua text encoder, model chú ý đến nó qua cross-attention.
- **Các model T2I:** OpenAI (DALL·E 1/2/3, GPT-4o, gpt-image-1), Google (Imagen 1 đến 4), FLUX của Black Forest Labs, Midjourney, Stable Diffusion. Trên LMArena giữa năm 2025, gpt-image-1 đứng đầu, sau là Imagen 4 và FLUX Kontext; phần lớn model tốt nhất là đóng.
- **Xây T2I bốn bước:** (1) dữ liệu: hàng triệu cặp ảnh-caption; sinh lại caption thiếu hoặc kém, loại cặp không khớp bằng CLIP; lọc ảnh nhỏ, trùng, không phù hợp, kém thẩm mỹ; resize, center crop, normalize; dữ liệu mở như LAION-400M, LAION-5B. (2) kiến trúc: U-Net (downsampling rồi upsampling, đầu ra cùng kích thước) hoặc DiT (patchify → positional encoding → Transformer có cross-attention → unpatchify); model mới đều dùng DiT. (3) huấn luyện: forward process thêm nhiễu với timestep ngẫu nhiên (1 đến 1000), model dự đoán nhiễu với điều kiện là caption và timestep, loss MSE. (4) sampling: từ nhiễu khử dần qua nhiều bước; DDIM, distillation, consistency models giảm số bước; thực tế dùng 20 đến 50 bước.
- **Đánh giá T2I:** Inception Score và FID (cùng dựa trên Inception V3) đo chất lượng và đa dạng; CLIP similarity score đo mức khớp giữa ảnh và văn bản.
- **Text-to-video** là text-to-image cho chuỗi frame, đắt hơn rất nhiều. Ý tưởng chính là **latent diffusion**: VAE nén video (hệ số 8 theo không gian và thời gian, 110.592.000 → 216.000, nhỏ hơn khoảng 512 lần), diffusion chạy trong latent space.
- **Dữ liệu video:** lọc, chuẩn hoá (clip 5 giây, FPS cố định, kích thước chuẩn), precompute latent. **Kiến trúc:** DiT với patchify theo khối 3D, positional encoding 1D hoặc 3D, unpatchify xuất 3D.
- **Thách thức huấn luyện video:** thiếu dữ liệu (huấn luyện chung ảnh và video, hoặc pretrain ảnh rồi fine-tune video) và chi phí (LDM, precompute latent, spatial và temporal super-resolution, distributed training).
- **Hệ thống hoàn chỉnh** như Sora: prompt auto-complete → prompt safety service → prompt enhancer → video generator (text encoder + LDM) → visual decoder → harm detector → spatial và temporal super-resolution. Leaderboard video giữa năm 2025 do Seedance 1.0 và Veo 3 dẫn đầu, Sora đứng thứ 10, Wan của Alibaba là model mở tốt nhất.

---

[← Bài trước](09-xay-dung-he-thong-deep-research.md) · [Mục lục](README.md) · [Bài tiếp →](11-xay-dung-agent-da-phuong-thuc-sinh-anh-video.md)
