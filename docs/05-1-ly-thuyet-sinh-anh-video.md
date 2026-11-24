# Week 5: Image và Video Generation — VAE, GAN, Autoregressive, Diffusion, Text-to-Image và Text-to-Video

[← Bài trước](04-2-project-deep-research.md) · [Mục lục](README.md) · [Bài tiếp →](05-2-project-agent-sinh-anh-video.md)

- **Nguồn:** video `Session 5: Guided Learning Image and Video Generation.mp4` (2 giờ 28 phút), bài giảng guided learning của tuần 5, cũng là tuần lý thuyết cuối cùng của khoá. Video gồm vài đoạn ghi hình nối tiếp nhau (giảng viên chào lại ở phút 48 và phút 114) nhưng là một mạch bài giảng liền. Project 5 (xây một multi-modal generation agent) chỉ được giới thiệu ở đầu và cuối buổi. Video không có phần hỏi đáp.
- **Slide:** 65 ảnh chụp màn hình trong thư mục `slides/`, tên file có dạng `số thứ tự - mốc thời gian trong video`. Đã che avatar tài khoản trên trang Gemini, Google Cloud và Sora, và bỏ các khung hình có tên người dùng khác (trang Explore của Sora) hoặc có avatar tài khoản trên trang tìm kiếm Google.
- **Transcript:** phiên âm tự động bằng Whisper, nằm trong `tai-lieu/05-1-ly-thuyet-sinh-anh-video/transcript.txt` và `tai-lieu/05-1-ly-thuyet-sinh-anh-video/transcript.json` (có mốc thời gian). Nhiều từ bị nghe sai, ví dụ "TragedyPT/chat GPT" là ChatGPT, "Jan Goodflow" là Ian Goodfellow, "Stelcan/style game" là StyleGAN, "mod collapse" là mode collapse, "co-accumbrances" là co-occurrences, "self-antuation" là self-attention, "Dali/Dolly/Doley/W1/W2" là DALL·E 1/2, "Imagine" là Imagen, "unit" là U-Net, "DIT/the IT" là DiT, "Apache/on-patchify" là patchify/unpatchify, "Lion" là LAION, "Sable Diffusion" là Stable Diffusion, "Estability AI" là Stability AI, "Quen/Quinn" là Qwen, "C-Dream" là Seedream, "C-dance" là Seedance, "Vio/V01/V03" là Veo, "Qwing" là Kling, "Van" là Wan, "Bight Dance" là ByteDance, "SOAR blog" là blog của Sora, "crossing entropy/cross-intropy" là cross-entropy, "MSL loss" là MSE loss, "talk-oh" là taco, "missuspelling" là misspelling. Bài này đã sửa theo màn hình.
- **Code:** đoạn code VAE được chép lại từ notebook MNIST mà giảng viên mở trên màn hình (trang ghi chú khoá SD312 của USNA). Phần cuối của một vài ô bị webcam che, có ghi chú ở chỗ đó. Các sơ đồ còn lại được mô tả lại từ slide Excalidraw.

## Mục lục

1. [Tổng quan tuần 5 và demo sinh ảnh](#1-tổng-quan-tuần-5-và-demo-sinh-ảnh) (00:00)
2. [VAE: Variational Autoencoder](#2-vae-variational-autoencoder) (05:30)
3. [GAN: Generative Adversarial Networks](#3-gan-generative-adversarial-networks) (24:30)
4. [Autoregressive modeling](#4-autoregressive-modeling) (33:00)
5. [Diffusion models](#5-diffusion-models) (42:00)
6. [So sánh bốn cách tiếp cận và chuyển sang text-to-image](#6-so-sánh-bốn-cách-tiếp-cận-và-chuyển-sang-text-to-image) (48:00)
7. [Bức tranh text-to-image: OpenAI, Google, FLUX và leaderboard](#7-bức-tranh-text-to-image-openai-google-flux-và-leaderboard) (53:00)
8. [Xây text-to-image bước 1: chuẩn bị dữ liệu](#8-xây-text-to-image-bước-1-chuẩn-bị-dữ-liệu) (68:30)
9. [Bước 2: kiến trúc model — U-Net và DiT](#9-bước-2-kiến-trúc-model--u-net-và-dit) (80:30)
10. [Bước 3: diffusion training](#10-bước-3-diffusion-training) (93:00)
11. [Bước 4: diffusion sampling](#11-bước-4-diffusion-sampling) (101:00)
12. [Đánh giá model text-to-image](#12-đánh-giá-model-text-to-image) (105:00)
13. [Bức tranh text-to-video: Veo, Sora và leaderboard](#13-bức-tranh-text-to-video-veo-sora-và-leaderboard) (114:00)
14. [Text-to-video: latent diffusion và compression network](#14-text-to-video-latent-diffusion-và-compression-network) (120:00)
15. [Text-to-video: chuẩn bị dữ liệu](#15-text-to-video-chuẩn-bị-dữ-liệu) (126:30)
16. [Text-to-video: mở rộng DiT cho video](#16-text-to-video-mở-rộng-dit-cho-video) (130:00)
17. [Text-to-video: training và các thách thức](#17-text-to-video-training-và-các-thách-thức) (136:30)
18. [Text-to-video: generation](#18-text-to-video-generation) (142:30)
19. [Thiết kế hệ thống sinh video](#19-thiết-kế-hệ-thống-sinh-video) (143:30)
20. [Tóm tắt nhanh](#20-tóm-tắt-nhanh)

---

## 1. Tổng quan tuần 5 và demo sinh ảnh

![Agenda tuần 5: Image and Video Generation](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/01-01m20s.jpg)

Tuần 5 là tuần cuối cùng có bài giảng lý thuyết, với một chủ đề hơi khác các tuần trước nhưng rất quan trọng: **sinh ảnh và sinh video**. Nội dung gồm:

- **Overview** về các cách tiếp cận sinh nội dung: **VAE**, **GAN**, **autoregressive** và **diffusion**.
- **Text-to-image:** chuẩn bị dữ liệu, kiến trúc model (U-Net, DiT…), forward process và backward process trong diffusion, quá trình sampling.
- **Text-to-video:** latent diffusion model, compression model, super-resolution model. Mở rộng text-to-image thành text-to-video, khác biệt giữa hai bài toán, các thách thức về tính toán và cách giải quyết.
- **Project 5:** xây một **multi-modal generation agent**, tức một hệ thống giống ChatGPT nhưng đơn giản hơn nhiều. Người dùng có thể hỏi câu hỏi thông thường, yêu cầu sinh ảnh hoặc sinh video; agent nhận diện loại yêu cầu và gọi model tương ứng. Project này ghép lại rất nhiều thứ đã học trong khoá.

### Demo: sinh sơ đồ trong ChatGPT

![ChatGPT sinh sơ đồ "System design of a multi-step agent"](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/02-04m56s.jpg)

Giảng viên dùng đúng giao diện ChatGPT (GPT-4o) quen thuộc, nhưng lần này yêu cầu sinh ảnh: *"I want you to generate an image to show a diagram showing the system design of a multi-step agent"*. Đây là prompt khó, vì sinh ảnh mèo hay chó dễ hơn nhiều so với sinh một **sơ đồ**: mọi mũi tên, mọi thành phần phải hợp lý về logic, và ảnh cần **render nhiều chữ**.

Sau khi bấm Enter, model không trả lời bằng chữ mà nhận ra đây là yêu cầu sinh ảnh và chuyển sang chế độ sinh ảnh (hiện ảnh mờ "getting started", thường mất từ vài giây đến vài chục giây tuỳ dịch vụ). Kết quả (lấy từ một phiên chạy trước buổi học) là một ảnh có chữ "Environment", "Agent", "Policy", "Value", các mũi tên state, action, reward và tiêu đề "SYSTEM DESIGN OF A MULTI-STEP AGENT". Chính tả đúng, mũi tên hợp lý. Mặc định ChatGPT sinh **hai ảnh** để người dùng chọn; ảnh thứ hai khác hẳn, vẫn liên quan đến prompt nhưng có một mũi tên không trỏ đúng vào khối Environment.

---

## 2. VAE: Variational Autoencoder

Các kỹ thuật sinh ảnh mà cộng đồng nghiên cứu và các công ty phát triển qua nhiều năm có thể chia thành **bốn nhóm**: VAE, GAN, autoregressive modeling và diffusion models. Hầu hết model sinh ảnh, sinh video tiên tiến nhất hiện nay đều dựa trên **diffusion**, nên bài giảng dành phần lớn thời gian cho diffusion và chỉ điểm qua ba nhóm còn lại.

![VAE: encoder, decoder, VAE training và VAE inference](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/03-06m32s.jpg)

VAE là một trong những nỗ lực đầu tiên sinh được ảnh thật. Khi mới xuất hiện, cộng đồng rất hào hứng vì đó là lần đầu có một neural network hợp lý sinh được nội dung.

![Paper "Auto-Encoding Variational Bayes" (Kingma và Welling)](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/04-07m20s.jpg)

Ý tưởng được giới thiệu trong paper **Auto-Encoding Variational Bayes** (2013, arXiv 1312.6114). Trước đó đã có các phiên bản autoencoder đơn giản hơn từ những năm 1980; paper này làm cho ý tưởng trở nên **xác suất** (probabilistic), nhờ đó model học được phân phối dữ liệu và có thể **lấy mẫu** (sample) ra dữ liệu mới giống phân phối gốc. Paper nặng toán vì có cách diễn giải xác suất, nhưng ý tưởng cốt lõi rất đơn giản:

- **Encoder:** một neural network ánh xạ ảnh đầu vào vào một **không gian ít chiều hơn**. Trong các cài đặt ban đầu, đầu ra là một vector 1D gọn và nén, kỳ vọng giữ được mọi chi tiết quan trọng của ảnh.
- **Decoder:** một neural network khác ánh xạ biểu diễn đã mã hoá đó trở lại thành ảnh có **cùng kích thước** với ảnh đầu vào.

**VAE training:** đưa ảnh qua encoder rồi decoder để được ảnh tái tạo (reconstructed image). Loss đo khác biệt giữa ảnh tái tạo và ảnh gốc, ví dụ **MSE** (lấy hiệu từng pixel, bình phương rồi cộng lại). Optimizer cập nhật tham số của cả encoder và decoder để ảnh tái tạo ngày càng giống ảnh gốc.

**VAE inference:** sau khi huấn luyện, **bỏ encoder**, chỉ giữ decoder. Thay vì mã hoá một ảnh, ta **lấy mẫu ngẫu nhiên một vector** từ phân phối Gaussian nhiều chiều rồi đưa vào decoder. Ảnh sinh ra là ảnh mới, không có trong dữ liệu huấn luyện, nhưng giống phân phối huấn luyện. Ví dụ, nếu huấn luyện trên ảnh chó ngoài trời thì ảnh sinh ra rất có thể cũng là một con chó ngoài trời.

### Ví dụ: VAE trên MNIST

![Bộ dữ liệu MNIST trên TensorFlow Datasets](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/05-13m52s.jpg)

**MNIST** là cơ sở dữ liệu chữ số viết tay: 60.000 ảnh huấn luyện, 10.000 ảnh test, ảnh đen trắng 28×28. Mục tiêu là huấn luyện VAE học phân phối này để sinh ra ảnh chữ số trông như viết tay nhưng không có trong dữ liệu gốc.

Giảng viên không đi vào mọi chi tiết, chỉ muốn cho thấy VAE **rất dễ cài đặt**. VAE chỉ là một class Python kế thừa `nn.Module` của PyTorch, với `__init__` và `forward` như mọi model PyTorch.

![Class VAE trong notebook MNIST](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/06-16m08s.jpg)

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
- **Decoder** làm ngược lại, từ chiều nhỏ lên chiều lớn, layer cuối đưa về đúng `input_dim` để ảnh ra cùng kích thước ảnh vào.
- **Phần xác suất:** model không xuất một vector mà xuất **hai vector**, một là mean, một là log của variance, tức một **phân phối**. Ở đây kích thước là 2, nên mỗi ảnh được ánh xạ thành một điểm trong không gian 2 chiều.
- **`forward`:** mã hoá để lấy mean và logvar, **lấy mẫu ngẫu nhiên** một điểm từ phân phối đó (`mean + var * epsilon`, với `epsilon` ngẫu nhiên), rồi giải mã để được `x_hat`, tức ảnh tái tạo.

*Ghi chú của người biên soạn (không có trong bài giảng):* trong notebook, `forward` truyền `logvar` vào tham số tên `var` và dùng trực tiếp. Công thức reparameterization chuẩn là `z = mean + exp(0.5 * logvar) * epsilon`.

![Loss function và vòng lặp huấn luyện VAE](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/07-19m44s.jpg)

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

- Loss ở đây dùng **binary cross-entropy** giữa ảnh ra và ảnh vào (notebook gọi là `reproduction_loss`), cộng với **KL divergence** (`KLD`) đo khoảng cách giữa phân phối (mean, variance) và phân phối chuẩn (mean 0, variance 1). VAE có thể dùng nhiều loss khác nhau.
- Vòng lặp huấn luyện là vòng lặp PyTorch chuẩn (xem lại [tuần 1, phần huấn luyện](01-1-ly-thuyet-nen-tang-llm.md#5-huấn-luyện-mô-hình)): lặp qua các epoch, mỗi lần lấy một batch từ data loader. Dòng `x.view(100, x_dim)` đổi ảnh 28×28 thành vector 784 chiều, vì layer đầu của encoder chỉ nhận một chiều.
- Sau đó notebook nạp model đã lưu (`mnist_autoencoder.pt`) nếu có, nếu không thì gọi `train(model, optimizer, epochs=50)` và lưu lại. Ô này bị webcam che một phần.

![Bỏ encoder, dùng decoder để sinh chữ số mới](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/08-20m40s.jpg)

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

Huấn luyện xong, notebook "vứt" encoder đi và chỉ chơi với decoder. Ở đây mean và log variance được gán cố định, nhưng có thể chọn ngẫu nhiên. Kết quả là một ảnh giống số **2**; rất khó có ảnh nào trong dữ liệu huấn luyện giống hệt như vậy, nên đây là ảnh mới.

![VAE Latent Space Explorer](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/09-23m12s.jpg)

Nếu nhìn vào **latent space** đã học (không gian 2D sau khi mã hoá), các ảnh huấn luyện tạo thành các **cụm**: tất cả số 1 nằm một vùng, số 3 một vùng… Encoder cố tách các chữ số ra để decoder dễ tái tạo. Chọn một điểm bất kỳ trong không gian này sẽ ra một ảnh: vùng trắng nghĩa là không có ảnh huấn luyện nào được mã hoá ở đó, nên ảnh sinh ra là ảnh mới; ở giữa các cụm (ví dụ giữa 8, 6, 5) ảnh có thể khó đọc; càng xa tâm thì ảnh càng kỳ lạ.

**VAE ngày nay:** VAE gần như **không còn được dùng để sinh ảnh** vì mẫu sinh ra thường **mờ** và thiếu chi tiết. (Transcript ghi "the samples are not blurry", nhưng ngữ cảnh cho thấy giảng viên muốn nói mẫu bị mờ.) Tuy nhiên VAE vẫn rất mạnh và vẫn có mặt trong diffusion model cho ảnh và video, với một vai trò khác, sẽ thấy ở [mục 14](#14-text-to-video-latent-diffusion-và-compression-network).

---

## 3. GAN: Generative Adversarial Networks

GAN là một kỹ thuật mang tính cách mạng vào thời điểm ra đời: trước đó, công cụ tốt nhất là VAE với ảnh nhỏ, mờ, chất lượng thấp, còn GAN đột nhiên thay đổi được điều đó.

![Paper "Generative Adversarial Nets" (2014)](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/10-25m52s.jpg)

Ý tưởng do **Ian Goodfellow** đưa ra. Giảng viên kể rằng hồi làm ở Google, ông nghe Goodfellow nói về quá trình nghĩ ra ý tưởng: theo lời giảng viên, khi đó Goodfellow là thực tập sinh ở Google, cài đặt ý tưởng trong một buổi tối và có kết quả tốt ngay hôm sau. (Trang đầu paper trên màn hình ghi các tác giả thuộc Université de Montréal.) Paper **Generative Adversarial Nets** nhanh chóng trở thành một trong những paper phổ biến nhất trong lịch sử thị giác máy tính và neural network, được trích dẫn rất nhiều lần. Về toán thì đơn giản hơn VAE nhiều, dựa nhiều vào **lý thuyết trò chơi**.

![GAN: generator, discriminator, GAN training và GAN inference](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/11-28m32s.jpg)

GAN có hai thành phần, đều là neural network:

- **Generator:** biến một vector nhiễu ngẫu nhiên thành ảnh.
- **Discriminator:** một bộ phân loại, xác định ảnh đầu vào là **thật** (từ tập dữ liệu) hay **giả** (do generator sinh ra).

**GAN training:** hai thành phần "đấu" với nhau. Generator cố sinh ảnh ngày càng tốt, discriminator ngày càng giỏi phân biệt thật giả.

- **Loss của generator:** discriminator càng bị đánh lừa thì loss của generator càng thấp.
- **Loss của discriminator:** bài toán phân loại nên dùng **cross-entropy**; phân loại đúng ảnh giả là giả, ảnh thật là thật thì loss thấp.
- Optimizer cập nhật tham số của cả hai **đồng thời và lặp đi lặp lại**.

Huấn luyện GAN có nhiều khó khăn như **mode collapse** và **vanishing gradients**. Ai quan tâm có thể đọc khoá **GAN** của Google (Machine Learning, Advanced courses), có phần Common Problems nói về các vấn đề này và cách khắc phục. Bài giảng không đi sâu vì GAN không còn được dùng trong các model text-to-image, text-to-video tiên tiến.

**GAN inference:** bỏ discriminator, chỉ giữ generator, lấy mẫu nhiễu từ cùng phân phối chuẩn đã dùng khi huấn luyện, và generator sinh ra ảnh trông như dữ liệu huấn luyện.

![StyleGAN2: Official TensorFlow Implementation](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/12-32m24s.jpg)

GAN có rất nhiều biến thể (trang Wikipedia liệt kê conditional GAN, DCGAN, SAGAN, VAEGAN, TransGAN, FlowGAN, bidirectional GAN, CycleGAN…), phần lớn là cải tiến dần so với paper gốc. Đến **StyleGAN** của NVIDIA (rồi StyleGAN2, StyleGAN3), ảnh khuôn mặt trông thật hơn hẳn so với chữ số viết tay của VAE. Điểm thú vị của StyleGAN là cho phép **chỉnh thuộc tính khuôn mặt** (cười, buồn, đeo kính…), vì phân phối học được rất **mượt**: đi trên nó không có bước nhảy, và một số chiều tương ứng với những thuộc tính nhất định.

---

## 4. Autoregressive modeling

![Autoregressive modeling: training và inference](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/13-35m04s.jpg)

Autoregressive modeling đặt bài toán theo cách khác: **sinh ảnh là bài toán sinh chuỗi**, mỗi phần của ảnh được sinh **lần lượt**. Mỗi ảnh có thể coi là một chuỗi pixel, hoặc một chuỗi patch (ví dụ patch 3×3 pixel).

- **Autoregressive training:** chuyển ảnh thật thành chuỗi (1, 2, 3, …, mỗi số là một pixel), rồi huấn luyện model học **phân phối có điều kiện** và cách các pixel đồng xuất hiện (co-occurrence), giống hệt cách LLM học dự đoán token tiếp theo.
- **Autoregressive inference:** bắt đầu từ một pixel khởi tạo ngẫu nhiên, model sinh từng pixel một, mỗi pixel **có điều kiện trên mọi pixel đã sinh trước đó**, cho đến end token. Sau đó chuyển chuỗi ngược lại thành ảnh.

![PixelCNN (arXiv 1606.05328)](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/14-36m32s.jpg)

Ý tưởng này xuất hiện trong paper **Conditional Image Generation with PixelCNN Decoders** (DeepMind, 2016). Model dùng **CNN** để quét ảnh và học tính cục bộ, dự đoán mỗi pixel từ các pixel lân cận đã sinh. Chưa có Transformer trong paper này.

![Paper "Image Transformer" (Google Brain, 2018)](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/15-37m36s.jpg)

Paper **Image Transformer** (Google Brain, 2018) giữ ý tưởng của PixelCNN nhưng thay CNN bằng **Transformer**. Transformer được thiết kế cho chuỗi (xem lại [tuần 1](01-1-ly-thuyet-nen-tang-llm.md#44-transformer-và-decoder-only-transformer)): self-attention cho phép chú ý đến mọi pixel đã sinh để dự đoán pixel tiếp theo. Giảng viên nhận xét paper không có nhiều điểm mới, chủ yếu là thay backbone.

**Lợi thế lớn của Transformer: dễ thêm điều kiện.** Ta có thể chỉ định loại ảnh muốn sinh (chó, mèo, đĩa…) bằng các **cross-attention layer** để model chú ý đến điều kiện đó trong suốt quá trình sinh. Mở rộng tự nhiên là dùng **mô tả bằng văn bản** làm điều kiện: văn bản được tokenize thành chuỗi số, và khi dự đoán pixel tiếp theo, model cross-attend đến chuỗi đó. Đây chính là **text-to-image**.

![DALL·E: "an armchair in the shape of an avocado"](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/16-40m56s.jpg)

Theo giảng viên, nỗ lực thành công đầu tiên dùng Transformer cho text-to-image là **DALL·E** của OpenAI (công bố ngày 5/1/2021, paper *Zero-Shot Text-to-Image Generation*): Transformer dự đoán lần lượt từng image token, có điều kiện trên văn bản. Ví dụ nổi tiếng là "an armchair in the shape of an avocado".

**Ưu điểm** của autoregressive: dùng được Transformer, nhờ self-attention nên sinh ảnh chất lượng cao, độ phân giải cao và **mạch lạc** (các pixel hợp lý khi nhìn tổng thể), và **linh hoạt** khi thêm điều kiện như văn bản. Tuy vậy, theo hiểu biết của giảng viên, gần như mọi model text-to-image và text-to-video tiên tiến hiện nay **không** dựa trên autoregressive mà dựa trên diffusion.

---

## 5. Diffusion models

![Diffusion models: diffusion training và diffusion inference](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/17-43m20s.jpg)

Diffusion models coi sinh ảnh là một **quá trình lặp**: một neural network khử nhiễu (denoise) ảnh từng bước, biến nhiễu thành một ảnh có nghĩa.

- **Diffusion training:** lấy ảnh gốc trong dữ liệu huấn luyện, **thêm nhiễu** qua nhiều bước cho đến khi được ảnh nhiễu (vẫn còn chút dấu vết của ảnh gốc). Rồi huấn luyện diffusion model dự đoán nhiễu, hoặc dự đoán phiên bản ít nhiễu hơn một chút. Dùng model này lặp đi lặp lại sẽ khử nhiễu dần đến khi được ảnh rõ. Tham số được cập nhật sao cho ảnh tái tạo gần ảnh gốc nhất.
- **Diffusion inference:** bắt đầu từ **nhiễu ngẫu nhiên**, đưa qua diffusion model nhiều lần để khử nhiễu từng bước, cuối cùng được một ảnh mới, chưa từng thấy, nhưng xấp xỉ phân phối dữ liệu huấn luyện.

Diffusion là nền tảng của hầu hết model text-to-image và text-to-video tốt nhất hiện nay, nên phần còn lại của bài tập trung vào cách xây, huấn luyện và dùng diffusion model.

![DDPM (arXiv 2006.11239): mẫu CelebA-HQ 256×256](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/18-45m28s.jpg)

Các paper tham khảo:

- Diffusion được giới thiệu lần đầu năm **2015** trong paper *Deep Unsupervised Learning using Nonequilibrium Thermodynamics* (Stanford, UC Berkeley), rất nặng lý thuyết: forward process, backward process, học phân phối dữ liệu…
- Năm **2020**, paper **Denoising Diffusion Probabilistic Models (DDPM)** của UC Berkeley lần đầu dùng diffusion sinh thành công ảnh độ phân giải cao hơn. Ảnh mẫu 256×256 trên CelebA-HQ trông như thật, gây bất ngờ lớn cho cộng đồng lúc đó.

![DALL·E 2: các mẫu 1024×1024](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/19-47m20s.jpg)

Không lâu sau, OpenAI công bố **DALL·E 2**. Khác DALL·E 1 (autoregressive), DALL·E 2 chuyển sang **diffusion** do thành công của phương pháp này, vẫn có điều kiện trên văn bản. Ví dụ "a teddy bear on a skateboard in Times Square" trông tự nhiên và chất lượng cao. Từ MNIST đến đây chỉ mất vài năm, và ngày nay các model còn sinh ảnh chất lượng cao hơn, nhanh hơn và rẻ hơn nhiều.

---

## 6. So sánh bốn cách tiếp cận và chuyển sang text-to-image

![Summary of generation approaches](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/20-49m44s.jpg)

Bảng tổng kết trên slide (VAE và GAN tô đỏ, autoregressive và diffusion tô xanh):

| Đặc điểm | VAE | GAN | Autoregressive | Diffusion |
|---|---|---|---|---|
| Quality | Low | Moderate | High | Exceptional |
| Speed | Fast | Fast | Slow | Slow |
| Training stability | Stable | Unstable | Stable | Stable |
| Control over generation | Limited | Limited | Flexible | Moderate |
| Facial manipulation | No | Yes | No | No |
| Novelty | Limited | Limited | High | High |
| Resource intensity | Moderate | Moderate | High | High |

Hai dòng quan trọng nhất là **chất lượng** và **tốc độ**. VAE và GAN chất lượng thấp, không còn đáp ứng nhu cầu hiện nay (GAN tốt hơn VAE nhưng vẫn chưa đủ). Autoregressive và diffusion đều rất ấn tượng; nhiều công ty, startup và paper nhận thấy **diffusion cho ảnh đẹp và chất lượng hơn**, dù thỉnh thoảng vẫn có cách tiếp cận lai hoặc dựa trên autoregressive. Về tốc độ thì ngược lại: VAE và GAN nhanh, còn autoregressive và diffusion **chậm**, nên tăng tốc sinh ảnh là một hướng nghiên cứu rất sôi động.

### Image generation và text-to-image generation

![Diffusion model không điều kiện và có điều kiện bằng văn bản](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/21-50m32s.jpg)

Các kỹ thuật trên, sau khi huấn luyện, sinh ảnh **ngẫu nhiên**: bắt đầu từ nhiễu và cho ra một ảnh bất kỳ xấp xỉ dữ liệu huấn luyện, người dùng không kiểm soát được kết quả. Ví dụ trang **This Person Does Not Exist** (từ thời GAN): mỗi lần tải lại trang, GAN sinh một khuôn mặt người không có thật, nhưng ta không chỉ định được giới tính hay thuộc tính như đeo kính.

Vì vậy ngành chuyển sang **text-to-image (T2I)**: vẫn là cùng kỹ thuật (autoregressive hoặc diffusion) nhưng mở rộng thành **sinh có điều kiện**, người dùng cung cấp văn bản làm điều kiện (ví dụ "A dog playing!"). Phần lớn paper và model hiện nay là text-to-image, nên bài giảng cũng tập trung vào T2I.

---

## 7. Bức tranh text-to-image: OpenAI, Google, FLUX và leaderboard

![Dòng DALL·E của OpenAI và dòng Imagen của Google](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/22-53m52s.jpg)

| OpenAI | Độ phân giải | Google | Độ phân giải |
|---|---|---|---|
| DALL·E 1 (2021) | 256×256 px | Imagen 1 (2022) | 64×64 (1024 px sau hai tầng super-resolution) |
| DALL·E 2 (2022) | 256, 512, 1024 px | Imagen 2 (2023–24) | 1024×1024 (có thể upscale lên 2K hoặc 4K) |
| DALL·E 3 (2023) | 1024×1024 (vuông), 1792×1024 (ngang), 1024×1792 (dọc) | Imagen 3 (2025) | 1024×1024 (tỉ lệ 1:1, 3:4, 4:3, 9:16, 16:9) |
| GPT-4o và GPT-image-1 (2025) | | Imagen 4 Ultra (tháng 6/2025) | |

Mỗi lần ra model mới, chất lượng và năng lực đều tốt hơn rõ rệt (độ phân giải cao hơn, nhiều tỉ lệ khung hình hơn).

### OpenAI

![DALL·E 2: "A photorealistic image of an astronaut riding a horse"](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/23-54m32s.jpg)

**DALL·E 2** chủ yếu giống DALL·E 1, khác biệt chính là chuyển từ autoregressive sang diffusion, nhờ đó chất lượng tăng mạnh và sinh được ảnh 512 và 1K. Ví dụ "a photorealistic image of an astronaut riding a horse" bám sát văn bản và chất lượng cao.

![Kiến trúc unCLIP trong paper DALL·E 2](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/24-56m00s.jpg)

Điểm hay của DALL·E 2 là có **paper kỹ thuật** (*Hierarchical Text-Conditional Image Generation with CLIP Latents*). Kiến trúc unCLIP dùng CLIP (đã học ở [tuần 2](02-1-ly-thuyet-finetune-prompt-rag.md#54-index-cho-hình-ảnh)) cùng các thành phần bổ sung như **prior**: phía trên đường chấm là quá trình huấn luyện CLIP, phía dưới là quá trình text-to-image, CLIP text embedding đi qua prior để thành image embedding, rồi decoder diffusion sinh ảnh. Nội dung bài giảng về diffusion chồng lấn nhiều với DALL·E 2, ai muốn biết chi tiết riêng (prior…) có thể đọc paper.

**DALL·E 3** (2023) sinh được 1K và nhiều tỉ lệ khung hình (vuông, ngang, dọc). Trang giới thiệu chỉ có ví dụ, không có chi tiết kỹ thuật; giảng viên tin rằng nó vẫn dựa trên diffusion.

![Ví dụ sinh ảnh của GPT-4o: bảng trắng viết tay](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/25-58m08s.jpg)

Năm 2025 OpenAI ra **GPT-4o image generation** (tháng 3) rồi **GPT-image-1**. Giảng viên nói GPT-image-1 ra vào tháng 6; *theo hiểu biết của người biên soạn, gpt-image-1 được đưa lên API khoảng tháng 4/2025*. Cũng không có chi tiết kỹ thuật, nhưng hai model này rất giỏi **render chữ**, điểm mà các model trước thường kém (sai chính tả, chữ vô nghĩa). Trong ví dụ bảng trắng viết tay, chữ gần như không có lỗi và nội dung bám một chủ đề có nghĩa. Theo giảng viên, GPT-image-1 là model tốt nhất hiện có.

![GPT-ImgEval (arXiv 2504.02782): ba kiến trúc phỏng đoán cho GPT-4o](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/26-59m20s.jpg)

Paper **GPT-ImgEval** đánh giá và "dịch ngược" để phỏng đoán cách GPT-4o sinh ảnh. Hình 1 liệt kê ba kiểu pipeline: (a) AR + diffusion head, (b) native AR, (c) stitching AR + diffusion. Tóm lại, họ cho rằng có thể là **kiến trúc lai**: phần autoregressive giúp model render chữ tốt, còn một decoder diffusion giúp sinh ảnh rất chất lượng. Đây chỉ là phỏng đoán nhưng đáng đọc.

![ChatGPT (o3) sinh ảnh "a taco studying machine learning at sunrise on a mountaintop"](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/27-60m00s.jpg)

Giảng viên thử prompt *"a taco studying machine learning at sunrise on a mountaintop"* trên ChatGPT (dùng GPT-image-1). Kết quả hợp lý, bám prompt, nhưng có thể tốt hơn: chiếc laptop quay sai hướng, lẽ ra chiếc taco phải nhìn vào laptop.

### Google

![Ví dụ sinh bằng Imagen 4 Ultra trên Google for Developers](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/28-61m28s.jpg)

Google bắt đầu với **Imagen 1** (2022, chỉ 64×64), rồi Imagen 2 (1K), Imagen 3 (1K, nhiều tỉ lệ), và mới nhất là **Imagen 4** và **Imagen 4 Ultra**. Imagen 4 ấn tượng không kém model của OpenAI: render chữ rất tốt, bám prompt cao, sinh được nhiều phong cách và lĩnh vực.

![Thông số Imagen 4 trên Vertex AI](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/29-62m08s.jpg)

Tài liệu Vertex AI ghi các độ phân giải: 1:1 1024×1024, 3:4 896×1280, 4:3 1280×896, 9:16 768×1408, 16:9 1408×768. Prompt có thể viết bằng nhiều ngôn ngữ (English, Chinese, Hindi, Japanese, Korean, Portuguese, Spanish). Giới hạn: 20 request API mỗi phút mỗi project, 1 ảnh mỗi request text-to-image, ảnh tải lên tối đa 10 MB, prompt tối đa 480 token.

![Gemini 2.5 Pro sinh ảnh taco](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/30-63m36s.jpg)

Cùng prompt trên **Gemini 2.5 Pro**: model suy nghĩ trước (phần thinking cho thấy nó quyết định gọi tool `image_generation`), đúng như [tool calling](03-1-ly-thuyet-agent.md#6-mức-3-tool-calling) và [reasoning](04-1-ly-thuyet-reasoning-model.md#1-reasoning-model-là-gì) đã học. Giảng viên thấy ảnh này tốt hơn ảnh của ChatGPT: taco nhìn vào cuốn sách machine learning, laptop có sơ đồ, sách xếp chồng hợp lý về vật lý.

### FLUX và các model khác

![FLUX Playground sinh ảnh taco](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/31-65m52s.jpg)

Ngoài OpenAI và Google còn rất nhiều công ty xây model riêng: **FLUX**, **Midjourney**, **Stable Diffusion**… FLUX của **Black Forest Labs** gần đây rất ấn tượng. FLUX Playground cho 200 credit miễn phí khi tạo tài khoản và có bốn chế độ: **Generate**, **Edit** (sửa ảnh tải lên), **Fill** (inpainting) và **Expand** (outpainting). Với cùng prompt, giảng viên thích kết quả của FLUX hơn OpenAI vì chiếc taco nhìn vào thiết bị đang cầm, dù chiếc taco trông kém thật hơn của Google (theo ý kiến cá nhân của giảng viên).

![Từ MNIST năm 2015 đến ảnh taco năm 2025](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/32-66m08s.jpg)

Chỉ trong khoảng 10 năm, ta đi từ chữ số viết tay mờ của VAE (slide ghi 2015) đến những ảnh như chiếc taco.

![Text-to-image leaderboard trên LMArena](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/33-67m20s.jpg)

Giống như LLM ([tuần 1](01-1-ly-thuyet-nen-tang-llm.md#9-đánh-giá-llm)), text-to-image cũng có **leaderboard** trên LMArena:

| Hạng | Model | Score | Tổ chức |
|---|---|---|---|
| 1 | gpt-image-1 | 1135 | OpenAI |
| 2 | imagen-4.0-generate-preview-06-06 | 1115 | Google |
| 3 | flux-1-kontext-max | 1071 | Black Forest Labs |
| 3 | flux-1-kontext-pro | 1067 | Black Forest Labs |
| 3 | seedream-3 | 1065 | ByteDance |
| 6 | imagen-3.0-generate-002 | 1060 | Google |

Các model trong top 10 trên màn hình đều có giấy phép **Proprietary** (đóng). Theo giảng viên, model mở đầu tiên trong danh sách là một bản FLUX, tiếp theo là một model Stable Diffusion mở, nhưng có thể có khoảng cách chất lượng lớn so với model tốt nhất. Giảng viên còn giới thiệu một trang cho dùng thử và so sánh nhiều model ảnh và video như Qwen-Image (Whisper ghi tên trang là "fold.ai", có thể là fal.ai).

---

## 8. Xây text-to-image bước 1: chuẩn bị dữ liệu

![How to build a Text-to-Image model?](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/34-69m36s.jpg)

Giống mọi model machine learning, xây một model text-to-image dựa trên diffusion có **bốn khía cạnh**:

1. **Data preparation:** dùng dữ liệu gì, chuẩn bị thế nào.
2. **Model architecture:** ghép các layer nào thành model.
3. **Diffusion training:** đầu vào, đầu ra, loss là gì, tối ưu cái gì.
4. **Diffusion sampling:** sau khi huấn luyện, sinh ảnh mới thế nào.

![Data preparation: text preparation và image preparation](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/35-72m40s.jpg)

Hệ thống nhận prompt ("A boat on an ocean") và sinh ảnh, nên dữ liệu huấn luyện phải có cùng dạng: **hàng triệu cặp ảnh và caption**. Ảnh thu từ internet thường kèm tiêu đề hoặc caption do người dùng viết, nhưng nhiều cặp bị nhiễu, nên cần chuẩn bị cả phần chữ lẫn phần ảnh.

**Text preparation:**

| Vấn đề | Cách xử lý |
|---|---|
| **Thiếu caption** | Bỏ ảnh đi (không lý tưởng vì mất dữ liệu quý), hoặc tốt hơn là dùng model đã huấn luyện sẵn để **sinh caption chi tiết**: các model captioning chuyên dụng, multimodal LLM như ChatGPT, hoặc model mở như Qwen |
| **Caption kém** (quá ngắn, mơ hồ, sai) | **Enhance captions:** đưa mọi ảnh qua vision language model để sinh lại caption chi tiết, chính xác hơn |
| **Cặp không khớp** | Dùng model như **CLIP** (hai encoder cho text và ảnh) đo mức độ text mô tả đúng ảnh, rồi loại các cặp khớp kém |

**Image preparation:**

- **Lọc ảnh nhỏ:** ảnh quá nhỏ ít tín hiệu để học.
- **Lọc ảnh trùng lặp (deduplication):** embed ảnh bằng model đã huấn luyện sẵn, phân cụm, rồi trong mỗi cụm chỉ giữ một vài ảnh (trường hợp cực đoan là một ảnh mỗi cụm).
- **Lọc ảnh không phù hợp:** bạo lực, khoả thân và các nhóm nội dung không mong muốn khác.
- **Lọc ảnh kém thẩm mỹ** bằng model chấm điểm thẩm mỹ.
- **Điều chỉnh kích thước:** ảnh internet có đủ cỡ, mà model thường cần đầu vào cố định. Pipeline: ảnh gốc → **Resize** về kích thước hoặc tỉ lệ cố định → **Center Crop** thành ảnh vuông → **Normalize Pixels** để huấn luyện ổn định hơn → ảnh đã chuẩn bị.

![Blog LAION: LAION-Aesthetics, LAION-5B, LAION-400M](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/36-78m24s.jpg)

Có nhiều bộ dữ liệu mở đã qua (hoặc chưa qua) các bước trên. Nổi tiếng nhất là của **LAION**: **LAION-400M** (2021, 400 triệu cặp ảnh và text) và **LAION-5B** (2022, 5,85 tỉ cặp). Quy mô rất quan trọng để diffusion model hoạt động tốt và tổng quát hoá. Các công ty lớn như Google còn có dữ liệu nội bộ, dùng được nếu giấy phép cho phép.

![Paper "High-Resolution Image Synthesis with Latent Diffusion Models" (arXiv 2112.10752)](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/37-79m20s.jpg)

Giảng viên giới thiệu paper này là paper của Stability AI về **Stable Diffusion**, mô tả cách huấn luyện diffusion model và lọc dữ liệu. *Trang đầu paper trên màn hình ghi các tác giả thuộc LMU Munich, IWR Heidelberg và Runway ML; Stable Diffusion được xây dựng dựa trên paper này.* Paper khác một chút so với phần text-to-image trong bài vì làm việc trong latent space (sẽ học ở phần text-to-video).

Kết quả cuối cùng của bước này là các cặp prompt và ảnh rất sạch, có thể kết hợp dữ liệu mở (LAION-5B, LAION-400M) với dữ liệu nội bộ.

---

## 9. Bước 2: kiến trúc model — U-Net và DiT

![Model architecture: đầu vào và đầu ra của diffusion model](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/38-81m12s.jpg)

Kiến trúc là cách ghép các layer (đã học ở [tuần 1](01-1-ly-thuyet-nen-tang-llm.md#4-kiến-trúc-mô-hình)) thành model. **Diffusion input-output:** ảnh nhiễu từ bước trước cùng văn bản (đi qua text encoder, ví dụ "A boat on an ocean") vào diffusion model; model dự đoán **nhiễu**; lấy ảnh nhiễu trừ nhiễu dự đoán ta được ảnh rõ hơn (refined image). Hai kiến trúc phổ biến cho sinh ảnh là **U-Net** và **Diffusion Transformer (DiT)**.

### U-Net

![Paper U-Net (2015): kiến trúc hình chữ U](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/39-83m44s.jpg)

U-Net ra đời trong paper *U-Net: Convolutional Networks for Biomedical Image Segmentation* (2015), ban đầu không phải để sinh ảnh mà cho phân đoạn ảnh y sinh. Nhưng kiến trúc có những đặc điểm khiến nó rất hợp với sinh ảnh. Nó gồm các **convolution layer** (trượt kernel qua ảnh), **downsampling** (thu nhỏ feature map) và **upsampling** (phóng to lại). Đi xuống, ảnh nhỏ dần (ví dụ còn 284×284 trong hình của paper) còn số kênh (độ sâu feature) tăng dần; đi lên thì ngược lại.

![U-Net: chuỗi downsampling block rồi upsampling block](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/40-86m00s.jpg)

Trên slide: ảnh 64×64×3 đi qua các **downsampling block (D)**, feature map trung gian lần lượt là 32×32×128 → 16×16×256 → 8×8×512 → 4×4×1024 (rất sâu), rồi qua các **upsampling block (U)** trở lại 8×8×512 → 16×16×256 → 32×32×128, và đầu ra **predicted noise** 64×64×3, **cùng kích thước với đầu vào**. Đó là lý do U-Net hợp với diffusion: đầu vào là ảnh, đầu ra là ảnh cùng kích thước.

- Mỗi **downsampling block** là chuỗi convolution, có thể kèm normalization và activation.
- Mỗi **upsampling block** dùng **transposed convolution** để tăng kích thước, kèm normalization và phi tuyến.

U-Net gốc **không có điều kiện**. Để thêm văn bản, ta mã hoá văn bản bằng **text encoder** (một [text embedding model](02-1-ly-thuyet-finetune-prompt-rag.md#53-indexing) đã huấn luyện sẵn, văn bản nghĩa gần nhau thì vector gần nhau), rồi thêm các layer như **cross-attention** để khi học feature mới, model chú ý đến các token văn bản.

### DiT: Diffusion Transformer

![Paper "Scalable Diffusion Models with Transformers" (arXiv 2212.09748)](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/41-87m36s.jpg)

Paper **DiT** (*Scalable Diffusion Models with Transformers*, Peebles và Xie) chuyển từ model dựa trên convolution sang model **hoàn toàn dựa trên Transformer**. Theo giảng viên, mọi model gần đây đều dựa trên DiT chứ không còn U-Net, vì self-attention giúp ảnh chất lượng hơn nhiều, và Transformer **scale** tốt: càng nhiều dữ liệu, càng nhiều compute thì model càng tốt.

![Kiến trúc DiT và bước Patchify](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/42-91m52s.jpg)

Kiến trúc DiT đơn giản hoá, từ dưới lên:

1. **Noisy image** là đầu vào.
2. **Patchify:** Transformer cần chuỗi token, mà ảnh là pixel 2D, nên phải chuyển thành chuỗi vector. Với ảnh đầu vào 48×48:
   - **Divide:** chia logic thành 3×3 = 9 patch, mỗi patch 16×16 (transcript có chỗ nói nhầm "14 by 14").
   - **Flatten:** duỗi mỗi patch 16×16 thành vector 256 chiều.
   - **Projection:** một linear layer chiếu vector về kích thước mong muốn `c`, vì `c` chính là kích thước đầu vào của Transformer và ảnh hưởng đến các siêu tham số của nó.
   - Kết quả là **chuỗi 9 patch embedding**, mỗi embedding đại diện một vùng ảnh.
3. **Positional Encoding:** gắn thông tin vị trí. Với ảnh 2D có hai lựa chọn: **1D** (đánh số 1, 2, …, 9) hoặc **2D** (mỗi patch có hàng và cột: (1,1), (1,2), (1,3), (2,1)…).
4. **Transformer:** chuỗi các Transformer block biến đổi các patch embedding. **Conditions** (ví dụ text prompt) được đưa vào Transformer qua **cross-attention**.
5. **Unpatchify:** ngược lại với patchify, chuyển chuỗi vector thành **predicted noise** có cùng kích thước ảnh.

---

## 10. Bước 3: diffusion training

![Training: forward process và backward process](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/43-94m00s.jpg)

Dù dùng U-Net hay DiT, đầu vào và đầu ra đều giống nhau: ảnh nhiễu vào, ảnh (hoặc nhiễu) cùng kích thước ra. Huấn luyện bằng diffusion có hai quá trình:

- **Forward process:** từ ảnh sạch `x_0`, thêm nhiễu ngẫu nhiên lặp lại `t` lần để được `x_1`, …, `x_t`. `t` được **lấy mẫu ngẫu nhiên**, lúc thêm ít nhiễu, lúc thêm nhiều.
- **Backward process:** đây là nơi việc học thực sự diễn ra. `x_t` cùng các điều kiện (văn bản) được đưa vào diffusion model để khử nhiễu một chút. Có paper cho model xuất ảnh đã khử nhiễu, có paper cho model xuất **nhiễu cần loại bỏ**; nhiều paper cho thấy **dự đoán nhiễu** giúp huấn luyện tốt hơn.

**Loss** của hầu hết diffusion model là **MSE** giữa nhiễu thật (ground truth) và nhiễu dự đoán, tính trên từng pixel.

![Training loop cho mỗi cặp dữ liệu](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/44-99m20s.jpg)

Slide liệt kê bốn bước cho mỗi cặp huấn luyện:

1. **Noise addition:** lấy mẫu ngẫu nhiên một timestep và dùng nó để thêm nhiễu vào đầu vào. (Slide ghi "input video", nhưng ở phần này đầu vào là ảnh.) Timestep thường nằm trong khoảng 1 đến 1000: 1000 là rất nhiều nhiễu, 1 là một bước nhiễu. Ví dụ `t = 800` qua Forward Process cho ảnh nhiễu ở `t = 800`.
2. **Preparation of conditioning signals:** caption ("A boat in an ocean") qua **text encoder** (ví dụ CLIP) thành chuỗi vector; timestep qua **timestep encoder**. Timestep là điều kiện bắt buộc, vì nó cho model biết ảnh nhiễu đến mức nào để dự đoán nhiễu phù hợp.
3. **Noise prediction:** diffusion model nhận ảnh nhiễu và các điều kiện, đi qua các layer (patchify, Transformer, unpatchify) và dự đoán nhiễu đã thêm.
4. **Loss calculation:** MSE giữa nhiễu thật (đã biết từ bước 1) và nhiễu dự đoán. Optimizer cập nhật tham số để lần sau dự đoán chính xác hơn.

Đây là **một vòng lặp huấn luyện**; lặp trên toàn bộ dữ liệu, model sẽ giỏi dự đoán nhiễu từ ảnh nhiễu, timestep và caption. Ai muốn hiểu lý thuyết xác suất (vì sao nên dự đoán nhiễu thay vì ảnh…) có thể đọc paper DDPM.

---

## 11. Bước 4: diffusion sampling

![Sampling: từ x_999 đến x_0](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/45-102m32s.jpg)

Sau khi huấn luyện, sampling khá đơn giản và là một **quá trình lặp**:

1. **Random Noise Sampler** sinh nhiễu ngẫu nhiên `x_999` (nhiễu hoàn toàn nên timestep là 999).
2. Đưa vào diffusion model cùng **input text prompt** và timestep. Model dự đoán nhiễu, trừ đi để được `x_998` ít nhiễu hơn (đã thấy chút dấu vết hình ảnh).
3. Lặp lại cho đến `x_1`, bước cuối cho ra `x_0` rõ nét, không còn nhiễu.

Vì khi huấn luyện timestep lấy trong khoảng 0 đến 1000, sampling truyền thống cũng mất **1000 bước**, nên rất chậm. Các cải tiến:

- Paper **DDIM** đặt lại bài toán sampling, loại bỏ tính ngẫu nhiên, giảm từ 1000 xuống còn khoảng **50 bước** (theo giảng viên nhớ).
- **Distillation** và **consistency models** giảm tiếp xuống 20 hoặc 10 bước, cực đoan là 2 hoặc 1 bước.
- Trong thực tế, các công ty thường dùng **20 đến 50 bước** để cân bằng chất lượng và tốc độ.

Tóm lại, xây text-to-image dựa trên diffusion: chuẩn bị dữ liệu (kèm dữ liệu mở), dùng U-Net hoặc DiT (model mới đều là DiT), huấn luyện qua forward và backward process, rồi sinh ảnh bằng diffusion sampling.

---

## 12. Đánh giá model text-to-image

![Evaluation: image quality, image diversity, image-text alignment](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/46-105m44s.jpg)

Đánh giá một model T2I theo ba khía cạnh:

- **Image quality:** chất lượng ảnh sinh ra.
- **Image diversity:** model phải sinh được ảnh **đa dạng**. Nếu ảnh mèo nào cũng cùng phong cách, cùng màu, cùng ngoài trời thì không tốt.
- **Image-text alignment:** ảnh phải khớp với prompt; chất lượng và đa dạng tốt mà không đúng yêu cầu thì vô dụng.

### Inception Score (IS)

![Inception Score: năm bước](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/47-108m56s.jpg)

IS đo cả chất lượng và độ đa dạng, gồm năm bước:

1. **Generating images:** dùng model sinh ảnh từ một tập prompt.
2. **Computing class probabilities:** đưa ảnh qua **Inception V3**, một model phân loại đã huấn luyện sẵn (khoảng 1000 lớp), để được phân phối xác suất lớp cho từng ảnh. Phân phối **nhọn** nghĩa là ảnh rõ ràng thuộc một lớp (tốt); phân phối **phẳng** nghĩa là không rõ ảnh là gì.
3. **Calculating the marginal distribution:** có thể hình dung là trung bình các phân phối trên. Nếu ảnh đa dạng, phân phối biên phải **phẳng** (ảnh phủ mọi lớp).
4. **Computing KL divergence** giữa phân phối của từng ảnh và phân phối biên, ra một score cho mỗi ảnh. Ta muốn các score này **cao** (từng ảnh nhọn, phân phối biên phẳng).
5. **Calculating the Inception score:** gộp các score, ví dụ lấy trung bình hoặc cách gộp phức tạp hơn.

### FID

![FID: so sánh thống kê feature của ảnh giả và ảnh thật](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/48-112m08s.jpg)

**FID** cũng đo chất lượng và độ đa dạng, cũng dựa vào Inception V3, nhưng **so với ảnh thật**:

1. **Generating images:** sinh ảnh (fake images).
2. **Extracting features:** đưa cả ảnh giả và ảnh thật qua Inception V3 để lấy vector feature.
3. **Calculating mean and covariance** của feature ảnh giả và của feature ảnh thật, đại diện cho thống kê của mỗi nhóm.
4. **Computing Fréchet distance** giữa hai bộ thống kê, ra **FID score**: cho biết ảnh giả "thật" đến mức nào, thống kê của chúng gần thống kê ảnh thật đến đâu.

*Ghi chú:* trong transcript giảng viên nói vector là xác suất lớp (kích thước khoảng 1000). Slide ghi "Extracting features"; *theo hiểu biết của người biên soạn*, FID dùng feature từ lớp pooling (2048 chiều) của Inception V3 chứ không dùng xác suất lớp.

### Image-text alignment

![Dùng CLIP để đo mức độ khớp giữa ảnh và văn bản](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/49-113m12s.jpg)

Metric phổ biến là **CLIP similarity score**. CLIP có text encoder và image encoder được huấn luyện để chung một không gian embedding (xem [tuần 2](02-1-ly-thuyet-finetune-prompt-rag.md#54-index-cho-hình-ảnh)). Với mỗi prompt, ta lấy ảnh do model sinh ra, ánh xạ cả hai vào không gian embedding và đo khoảng cách: gần thì khớp cao, xa thì ảnh không đúng prompt. Trong hình, ảnh chiếc thuyền nằm gần "A boat on an ocean" và "A boat in lake", xa "A train in city".

---

## 13. Bức tranh text-to-video: Veo, Sora và leaderboard

![Paper "Video Diffusion Models"](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/50-114m16s.jpg)

Ngay sau thành công của diffusion với ảnh, paper **Video Diffusion Models** (theo giảng viên là của Google) mở rộng U-Net cho dữ liệu video. Kết quả lúc đó ấn tượng nhưng ngày nay trông khá đơn giản.

![Các model text-to-video hiện có](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/51-115m20s.jpg)

Tương tự ảnh, các công ty bắt đầu xây và cải tiến dòng text-to-video riêng:

- **Google Veo:** Veo 1, Veo 2, gần đây là **Veo 3**, sinh được cả **âm thanh** cùng video.
- **OpenAI Sora:** công bố tháng 2/2024 với bài viết *Video generation models as world simulators*. Bài không có chi tiết kiến trúc, chỉ nói Sora dựa trên diffusion và dùng một **compressor** để nén pixel vào latent space nhỏ hơn. Cộng đồng có làm dự án **Open-Sora** để tái tạo gần giống Sora.
- Các công ty khác: **Kling**, **Wan**, **Seedance** (ByteDance)…

![Sora sinh video taco từ cùng prompt](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/52-118m56s.jpg)

Sora có trong giao diện ChatGPT: trang Explore để xem nội dung đã sinh, ô mô tả video, và các tuỳ chọn loại (video), tỉ lệ khung hình (dọc, vuông, ngang), độ phân giải (tối đa khoảng 1K), thời lượng (5 đến 20 giây) và số video (1, 2 hoặc 4). Với prompt taco, độ phân giải cao và 10 giây, cả hai video đều "hơi ngớ ngẩn": chiếc taco đột nhiên biến mất, laptop xoay và taco lại xuất hiện. Model rất ấn tượng nhưng chưa hoàn hảo, nhất là với lĩnh vực mà dữ liệu huấn luyện chưa phủ tốt.

![Artificial Analysis Video Arena Leaderboard (Text to Video)](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/53-119m36s.jpg)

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

Sora chỉ đứng thứ 10, không còn thuộc nhóm tiên tiến nhất. Các model video tốt nhất đều đóng; model mở đầu tiên là **Wan** của Alibaba, mới ra mà đã vào top 10.

---

## 14. Text-to-video: latent diffusion và compression network

![Text-to-video input and output](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/54-120m40s.jpg)

Text-to-video rất giống text-to-image: đầu vào là prompt ("A dog playing fetch in a park on a sunny day"), đầu ra là video, tức một **chuỗi frame** (ví dụ 120 frame). T2I sinh một ảnh, còn T2V phải sinh hàng trăm ảnh nên **đắt hơn rất nhiều**. Về bản chất vẫn là bài toán sinh (chuỗi) ảnh, nên phần lớn kiến trúc và chi tiết huấn luyện giữ nguyên như diffusion cho ảnh.

### Latent Diffusion Model (LDM)

![Latent Diffusion Model: làm việc trong latent space](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/55-121m44s.jpg)

Ý tưởng khác biệt chính trong text-to-video là **latent diffusion model**: thay vì làm việc trong **pixel space**, ta làm việc trong một **latent space ít chiều hơn**. Video gốc được nén (compression) thành latent representations, thêm nhiễu, và latent diffusion model dự đoán nhiễu trong latent space. Việc này quan trọng vì video có rất nhiều dư thừa: các pixel lân cận thường giống nhau, hai frame liền nhau cũng rất giống nhau.

### Compression network

![Compression network: visual encoder và visual decoder](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/56-123m52s.jpg)

Compression network là một neural network ánh xạ pixel video vào latent space, gồm hai phần:

- **Visual encoder:** từ pixel space (video gốc) sang latent representation.
- **Visual decoder:** từ latent representation trở lại pixel space (video tái tạo).

Cấu trúc này chính là **VAE** đã học ở [mục 2](#2-vae-variational-autoencoder). VAE không còn dùng để sinh ảnh hay video, nhưng VAE hoặc các biến thể của nó được dùng làm **compression network**.

**Tác động:** với video 1280 × 720, 120 frame, tổng số pixel là 110.592.000. Nén bằng VAE có hệ số downsampling **8 theo cả không gian lẫn thời gian**: 120 frame còn 15, 1280 × 720 còn 160 × 90, tức chỉ còn **216.000** pixel, **hiệu quả hơn khoảng 512 lần** (8 × 8 × 8). Vì vậy ngay cả blog của Sora cũng nhắc đến compression network.

---

## 15. Text-to-video: chuẩn bị dữ liệu

Huấn luyện diffusion model trong latent space cũng có bốn bước: data preparation, model architecture, training và sampling, và chồng lấn nhiều với text-to-image.

![Data preparation cho video](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/57-128m08s.jpg)

Dữ liệu là các cặp **caption và video**. Pipeline: original training videos → **Filtering** → **Standardizing** → **Precomputing latents** → **Storage**.

**Filtering:**

- Lọc video không phù hợp (dùng model đã huấn luyện sẵn để phát hiện vấn đề giấy phép, logo, bạo lực, khoả thân…).
- Loại video chất lượng thấp hoặc quá ngắn.
- Loại video trùng hoặc gần trùng (deduplication).
- Loại video có hại.

**Standardizing** (video có đủ thời lượng, độ phân giải, định dạng):

- **Điều chỉnh độ dài:** cắt video dài thành clip 5 giây (giảng viên nói có thể 5 hoặc 10 giây).
- **Chuẩn hoá frame rate:** encode lại video về một FPS cố định.
- **Điều chỉnh kích thước:** resize và crop về kích thước chuẩn, giống như với ảnh.

**Precompute latents:** dùng VAE đã huấn luyện trên video để chuyển mọi video thành latent representation **ngay trong bước chuẩn bị dữ liệu**, trước khi huấn luyện diffusion model chính, rồi lưu vào storage.

**Caption:** giống ảnh, đảm bảo caption chính xác và chi tiết (nếu không thì dùng vision language model để caption lại), rồi đưa qua text encoder thành chuỗi vector. Dữ liệu huấn luyện cuối cùng là các **video latent** cùng **caption embedding** để làm điều kiện.

---

## 16. Text-to-video: mở rộng DiT cho video

![Model architecture: cùng DiT có thể mở rộng cho video](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/58-131m20s.jpg)

Vài công trình đầu mở rộng U-Net cho video bằng cách chèn thêm các layer liên quan đến video, nhưng vì DiT đã thành kiến trúc chuẩn nên bài giảng tập trung vào DiT. Video là chuỗi ảnh nên là dữ liệu **3D** (thêm chiều thời gian). Cần sửa ba chỗ: patchify, positional encoding và unpatchify.

![Modify patchify: từ patch vuông sang patch khối](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/59-132m24s.jpg)

**Sửa patchify:** với ảnh, Divide chia thành patch 2D, Flatten duỗi mỗi patch, Projection chiếu về kích thước mong muốn. Với video, Divide chia theo **cả không gian lẫn thời gian**, nên mỗi patch là một **khối lập phương** (cube). Khối đó vẫn duỗi được thành vector 1D, và từ đây mọi thứ giống ảnh. Khác biệt duy nhất là **độ dài chuỗi**: ảnh có 9 patch thì chuỗi dài 9, còn video trong ví dụ có 3 × 3 × 2 = **18** patch.

![Modify positional encoding: 2D/1D cho ảnh, 3D/1D cho video](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/60-134m32s.jpg)

**Sửa positional encoding:** ta cần một hàm ánh xạ vị trí thành vector (có thể là hàm cố định hoặc hàm học được). Có nhiều cách thiết kế:

| Dữ liệu | 1D encoding | Encoding nhiều chiều |
|---|---|---|
| Ảnh | Đánh số 1…9, hàm `F(i) → v_i` | 2D: mỗi patch có (hàng, cột) như (1,1), (1,2)…, hàm `F(i, j) → v_{i,j}` |
| Video | Đánh số 1…18, hàm `F(i) → v_i` | 3D: mỗi khối có (hàng, cột, thời gian) như (1,1,1), (1,1,2)…, hàm `F(i, j, k) → v_{i,j,k}` |

**Sửa unpatchify:** unpatchify phải xuất ra video 3D; phần cần sửa chủ yếu là bước **reshape** để predicted noise có cùng hình dạng với đầu vào 3D.

Sau ba thay đổi này, cùng một DiT hỗ trợ được cả đầu vào 2D lẫn 3D. Điều kiện và các phần khác giữ nguyên: Transformer cross-attend đến các conditioning signal.

---

## 17. Text-to-video: training và các thách thức

![Training video diffusion và các thách thức](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/61-137m44s.jpg)

Huấn luyện **rất giống** huấn luyện diffusion cho ảnh: với mỗi cặp dữ liệu, thêm nhiễu vào video, model dự đoán nhiễu, tính loss (MSE) và optimizer cập nhật tham số DiT. Nhưng chiều thời gian làm chuỗi rất dài, kéo theo hai thách thức:

- **Thiếu dữ liệu video-text quy mô lớn:** với ảnh có bộ dữ liệu mở 5 tỉ cặp, với video thì không có thứ tương tự.
- **Chi phí tính toán** khi sinh video, nhất là video độ phân giải cao.

![Lack of large-scale video-text data: huấn luyện trên cả ảnh và video](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/62-138m48s.jpg)

**Giải pháp cho thiếu dữ liệu:** huấn luyện trên **cả ảnh lẫn video**. Làm được vì ảnh có thể coi là video chỉ có một frame.

- **Strategy 1:** gộp cặp ảnh-text và cặp video-text, huấn luyện một Video DiT model trên tất cả.
- **Strategy 2:** **pretrain** trên cặp ảnh-text để được Image DiT model, rồi **fine-tune** trên cặp video-text để được Video DiT model. Cách này có thể hội tụ nhanh hơn: model học thông tin không gian (khái niệm, màu sắc, vật thể) trước, rồi học khía cạnh thời gian (chuyển động, hành động) sau.

![More efficient training: LDM, super-resolution và distributed training](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/63-140m56s.jpg)

**Giải pháp cho chi phí tính toán:**

- **Dùng LDM:** huấn luyện compression network (VAE) và chỉ huấn luyện diffusion model trong latent space.
- **Precompute video representations** trong bước chuẩn bị dữ liệu, không tính latent lúc huấn luyện.
- **Spatial super-resolution model:** model riêng chỉ để tăng độ phân giải không gian.
- **Temporal super-resolution model:** model riêng chỉ để tăng số frame.
- **Distributed training** và các kỹ thuật khác.

Pipeline trên slide:

1. **Latent Diffusion Model (DiT)** sinh video trong latent space (khối 40 × 23 × 8), nhỏ và chưa xem được.
2. **Visual Decoder** của VAE đưa về pixel space: 320 × 180, 60 frame. Đã là video xem được, nhưng độ phân giải thấp và chỉ 60 frame.
3. **Spatial Super-Resolution (4X upsampling)** tăng độ phân giải lên 1280 × 720, giữ nguyên 60 frame.
4. **Temporal Super-Resolution (2X upsampling)** giữ nguyên độ phân giải, tăng lên 120 frame. Ví dụ model sinh 12 FPS thì temporal super-resolution nâng lên 24 FPS, FPS mong muốn.

---

## 18. Text-to-video: generation

![Generation: khử nhiễu trong latent space rồi decode ra pixel](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/64-143m04s.jpg)

Generation gần như không đổi so với text-to-image, chỉ khác là nhiễu ngẫu nhiên giờ là **3D** và nằm trong **latent space** (không gian mà diffusion model được huấn luyện):

1. Lấy mẫu **random latent noise**.
2. Prompt ("a dog walking outside") qua **text encoder** thành điều kiện cho **latent diffusion model**.
3. Model khử nhiễu lặp lại nhiều bước cho đến khi được **denoised latents** (biểu diễn video đã khử nhiễu hoàn toàn trong latent space).
4. **Visual decoder** của VAE giải mã latent sang pixel space thành **generated video**.

Nếu muốn video độ phân giải cao hơn, nối tiếp (cascade) thêm các model spatial và temporal super-resolution.

---

## 19. Thiết kế hệ thống sinh video

![ML System Design cho một hệ thống như Sora](tai-lieu/05-1-ly-thuyet-sinh-anh-video/slides/65-146m16s.jpg)

Model latent diffusion chỉ là **một thành phần nhỏ** trong toàn bộ hệ thống như Sora (hoặc cả hệ thống text-to-image). Các bước khi người dùng nhập prompt:

1. **Prompt Auto-Complete:** khi người dùng gõ, gợi ý cách hoàn thành prompt (có thể là heuristic hoặc machine learning), giống autocomplete của Google. Thành phần này chủ yếu cho tiện.
2. **Prompt Safety Service** (guardrail đầu vào): khi người dùng gửi prompt, dịch vụ này kiểm tra prompt có an toàn không. **3b:** không an toàn (ví dụ yêu cầu video không phù hợp) thì **từ chối**. **3a:** an toàn thì chuyển tiếp.
3. **Prompt Enhancer:** prompt gốc có thể mơ hồ, sai chính tả, sai ngữ pháp, thiếu chi tiết; thành phần này viết lại và bổ sung chi tiết khi cần.
4. **Video Generator:** tương tác với **text encoder (5a)** và **LDM (5b)** đã huấn luyện để lấy mẫu, đầu ra nằm trong latent space.
5. **Visual Decoder** của VAE chuyển đầu ra sang pixel space.
6. **Harm Detector** (guardrail đầu ra): đôi khi model vẫn sinh nội dung không phù hợp. **8b:** không an toàn thì từ chối. **8a:** an toàn thì đi tiếp.
7. **Spatial Super-Resolution (9)** tăng độ phân giải không gian, rồi **Temporal Super-Resolution (10)** tăng FPS, ra **generated video** cuối cùng.

Trong project, học viên sẽ nạp một số model để sinh ảnh, video thật, và xây cơ chế giống ChatGPT: prompt là câu hỏi thông thường thì trả lời, là yêu cầu sinh ảnh thì gọi model ảnh, là yêu cầu sinh video thì chuyển sang model video.

---

## 20. Tóm tắt nhanh

- **Bốn nhóm kỹ thuật sinh ảnh:** VAE (encoder nén ảnh, decoder tái tạo; inference chỉ dùng decoder với vector ngẫu nhiên, ảnh thường mờ), GAN (generator đấu với discriminator; huấn luyện không ổn định, có StyleGAN chỉnh được khuôn mặt), autoregressive (sinh ảnh như sinh chuỗi pixel; PixelCNN, Image Transformer, DALL·E 1), diffusion (khử nhiễu lặp; DDPM, DALL·E 2). Diffusion cho chất lượng tốt nhất nhưng chậm.
- **Text-to-image** là sinh có điều kiện: văn bản qua text encoder, model chú ý đến nó qua cross-attention.
- **Bức tranh T2I:** OpenAI (DALL·E 1/2/3, GPT-4o, GPT-image-1), Google (Imagen 1–4), FLUX của Black Forest Labs, Midjourney, Stable Diffusion. Trên LMArena, gpt-image-1 đứng đầu, sau là Imagen 4 và FLUX Kontext. Phần lớn model tốt nhất là đóng.
- **Xây T2I bốn bước:** (1) dữ liệu: hàng triệu cặp ảnh-caption; caption thiếu hoặc kém thì sinh lại bằng model captioning, loại cặp không khớp bằng CLIP; lọc ảnh nhỏ, trùng, không phù hợp, kém thẩm mỹ; resize, center crop, normalize; dữ liệu mở như LAION-400M, LAION-5B. (2) kiến trúc: U-Net (downsampling rồi upsampling, đầu ra cùng kích thước) hoặc DiT (patchify → positional encoding → Transformer có cross-attention → unpatchify); model mới đều dùng DiT. (3) training: forward process thêm nhiễu với timestep ngẫu nhiên (1–1000), model dự đoán nhiễu với điều kiện là caption và timestep, loss MSE. (4) sampling: từ nhiễu khử dần qua nhiều bước; DDIM, distillation, consistency models giảm số bước; thực tế dùng 20–50 bước.
- **Đánh giá T2I:** Inception Score và FID (cùng dựa trên Inception V3) đo chất lượng và đa dạng; CLIP similarity score đo mức khớp giữa ảnh và văn bản.
- **Text-to-video** = text-to-image cho chuỗi frame, đắt hơn rất nhiều. Ý tưởng chính là **latent diffusion**: VAE nén video (hệ số 8 theo không gian và thời gian, 110.592.000 → 216.000 pixel, hiệu quả hơn khoảng 512 lần), diffusion chạy trong latent space.
- **Dữ liệu video:** lọc, chuẩn hoá (clip 5 giây, FPS cố định, kích thước chuẩn), precompute latent. **Kiến trúc:** DiT với patchify theo khối 3D, positional encoding 1D hoặc 3D, unpatchify xuất 3D.
- **Thách thức huấn luyện video:** thiếu dữ liệu (huấn luyện chung ảnh và video, hoặc pretrain ảnh rồi fine-tune video) và chi phí (LDM, precompute latent, spatial và temporal super-resolution, distributed training).
- **Hệ thống hoàn chỉnh** như Sora: prompt auto-complete → prompt safety service → prompt enhancer → video generator (text encoder + LDM) → visual decoder → harm detector → spatial và temporal super-resolution. Leaderboard video hiện do Seedance 1.0 và Veo 3 dẫn đầu, Sora đứng thứ 10, Wan của Alibaba là model mở tốt nhất.
- **Project 5:** xây multi-modal generation agent nhận diện yêu cầu (trả lời, sinh ảnh hay sinh video) và gọi model tương ứng.

---

[← Bài trước](04-2-project-deep-research.md) · [Mục lục](README.md) · [Bài tiếp →](05-2-project-agent-sinh-anh-video.md)
