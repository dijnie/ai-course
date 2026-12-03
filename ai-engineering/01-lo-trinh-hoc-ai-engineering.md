# Bài 1: Lộ trình và cách học AI Engineering hiệu quả

[Mục lục](README.md) · [Bài tiếp →](02-nen-tang-llm-tu-du-lieu-den-chatbot.md)

Trước khi đi vào LLM, RAG hay agent, các bạn nên nắm được bức tranh tổng thể: một AI engineer cần biết những gì, các chủ đề trong khoá nối với nhau ra sao, mỗi tuần học theo nhịp nào, và nên học thế nào để thật sự tự xây được hệ thống AI chứ không chỉ biết gọi API. Bài này là tấm bản đồ đó. Đọc kỹ một lần, rồi quay lại mỗi khi các bạn thấy mình bị lạc giữa các tuần.

## Mục lục

- [Mục tiêu](#mục-tiêu)
- [Ba nguyên tắc học của khoá](#ba-nguyên-tắc-học-của-khoá)
- [Bức tranh AI engineering: các chủ đề nối với nhau thế nào](#bức-tranh-ai-engineering-các-chủ-đề-nối-với-nhau-thế-nào)
- [Cấu trúc khoá học và nhịp học mỗi tuần](#cấu-trúc-khoá-học-và-nhịp-học-mỗi-tuần)
- [Công cụ và tech stack](#công-cụ-và-tech-stack)
- [Phạm vi kỹ thuật: khoá học có gì và không có gì](#phạm-vi-kỹ-thuật-khoá-học-có-gì-và-không-có-gì)
- [Dùng AI khi học thế nào cho đúng](#dùng-ai-khi-học-thế-nào-cho-đúng)
- [Capstone: project thật của các bạn](#capstone-project-thật-của-các-bạn)
- [Mẹo học tốt](#mẹo-học-tốt)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Tóm tắt](#tóm-tắt)

## Mục tiêu

Sau bài này, các bạn sẽ:

- Hiểu ba nguyên tắc học của khoá (Learn by Doing, Learn the Right Depth, Learn in a Community) và vì sao chúng quan trọng với người muốn trở thành AI builder.
- Thấy được bức tranh các chủ đề một AI engineer cần biết: LLM, reasoning, RAG, agent, multi-modal, và thứ tự học chúng.
- Biết nhịp học mỗi tuần: guided learning, project template, buổi deep dive.
- Nắm được các công cụ và model sẽ dùng (GPT-2, Llama, Ollama, Hugging Face, LangChain, MCP, Google Colab).
- Biết cách dùng AI khi học sao cho vẫn học được, và cách tiếp cận capstone ngay từ tuần đầu.

## Ba nguyên tắc học của khoá

![Our Approach to AI Engineering: ba nguyên tắc Learn by Doing, Learn the Right Depth, Learn in a Community](tai-lieu/01-lo-trinh-hoc-ai-engineering/slides/03-05m04s.jpg)

Rất nhiều người muốn vào ngành AI: người từ lĩnh vực khác, software engineer muốn chuyển hướng, hay AI engineer muốn nâng kỹ năng. Điểm chung của họ là đã học nhiều tài liệu nhưng vẫn thấy thiếu một thứ: khả năng tự xây một hệ thống AI. Khoá học được thiết kế quanh ba nguyên tắc để lấp đúng khoảng trống đó.

### Learn by Doing

```mermaid
flowchart LR
    P["<b>Passive learning</b><br/>Watch tutorials<br/>Read papers"]
    Q["<b>Active learning</b><br/>Implement<br/>Fix errors and try"]
    R(["Doing is where real understanding happens."])
    P --> Q
    Q -.- R
```

- **Passive learning** (xem tutorial, đọc paper) vẫn cần, nhưng chỉ học theo cách này thì các bạn thường vẫn không tự tin để xây hệ thống AI, vì không biết hệ thống được xây thế nào trong thực tế.
- **Active learning** đến sau passive learning: tự xây một thứ gì đó. Trong lúc xây, các bạn hiểu ra hệ thống có những thành phần nào, xây từng phần ra sao và ghép chúng lại thế nào. Quá trình này gồm nhiều lần cài đặt, gặp lỗi và sửa lỗi, và chính các lần sửa lỗi đó dạy các bạn nhiều nhất.

*"Doing is where real understanding happens."* Vì vậy mỗi tuần của khoá đều xoay quanh việc dựng prototype của một tính năng AI phổ biến, ví dụ chatbot RAG, agent hỏi web kiểu Perplexity, hay deep research.

### Learn the Right Depth

![Learn the Right Depth: nằm giữa math-heavy và shallow](tai-lieu/01-lo-trinh-hoc-ai-engineering/slides/05-09m20s.jpg)

Phần lớn tài liệu AI rơi vào một trong hai thái cực:

| Math-heavy | Shallow |
|---|---|
| Chi tiết không cần thiết | Thiếu chi tiết quan trọng |
| Quá nhiều lý thuyết | Quá nông |
| Không phải lúc nào cũng thực tế | Không đủ để tự xây được gì |

- Nội dung nặng toán là tài liệu tốt cho người làm nghiên cứu hay theo con đường học thuật, nhưng không hẳn giúp được việc xây một công cụ AI. Một khoá lý thuyết dài vài chục giờ có thể rất hay, nhưng phần lớn nội dung không được dùng trong thực tế, thậm chí không khả thi để triển khai ở quy mô lớn.
- Nội dung quá nông thì biến các bạn thành **AI user** chứ không phải **AI builder**: biết gọi API để lấy câu trả lời từ LLM, nhưng không biết bên trong LLM hoạt động thế nào, nên không biết cách chọn, ghép hay tuỳ biến các thành phần, ví dụ khi cần dựng một chatbot cho một use case cụ thể.

Khoá học đi theo hướng ngược lại: bắt đầu từ một bộ nội dung đầy đủ những gì một AI engineer cần biết, rồi bỏ đi những chi tiết không trực tiếp giúp các bạn xây được gì hoặc không dùng trong thực tế. Mục tiêu là cân bằng giữa học và làm (*balance between learning and doing*). Ở những chỗ đáng đào sâu hơn, tài liệu luôn có link đến paper kỹ thuật hoặc tài nguyên ngoài để các bạn tự đọc thêm.

### Learn in a Community

![Learn in a Community: học một mình và học cùng bạn bè](tai-lieu/01-lo-trinh-hoc-ai-engineering/slides/06-11m36s.jpg)

Theo mình, đây là nguyên tắc quan trọng nhất.

- **Học một mình** thì chậm, dễ nản và dễ bị kẹt. Chatbot AI giúp gỡ kẹt khá tốt, nhưng vẫn có nhiều lúc các bạn cần feedback từ người thật, ví dụ khi brainstorm ý tưởng hay cần người góp ý cho thiết kế một hệ thống.
- **Học cùng bạn bè:** cộng tác trong project, cho và nhận feedback mang tính xây dựng, và xây dựng các mối quan hệ kéo dài sau khoá học.

## Bức tranh AI engineering: các chủ đề nối với nhau thế nào

```mermaid
flowchart TB
    subgraph MM["Multi-Modal"]
        mm["Router · Image Generation · Diffusion models<br/>LDM · Video Generation · Auto-regressive models"]
        subgraph AG["Agents"]
            ag["Workflows · Multi-agent systems · Tools<br/>ReAct · Reflexion · Function calling"]
            subgraph RG["RAGs"]
                rg["Prompt engineering · Retrieval · ANN<br/>Adapters · LoRA · RAFT"]
                subgraph RS["Reasoning LLMs"]
                    rs["CoT Prompting · ToT · Self-consistency<br/>STaR · Search against a verifier"]
                    subgraph LLM["LLM"]
                        llm["Tokenization · FineWeb · SFT<br/>RLHF · Reward Models · Post-training"]
                    end
                end
            end
        end
    end
```

*Sơ đồ 6-Week Journey gồm các vòng lồng nhau, tóm tắt những gì một AI engineer cần biết. Khoá học bao phủ gần hết các vòng này.*

Đọc sơ đồ từ trong ra ngoài, mỗi vòng xây trên vòng bên trong:

| Vòng | Từ khoá trên sơ đồ |
|---|---|
| LLM | Tokenization, FineWeb, SFT, RLHF, Reward Models, Post-training |
| Reasoning LLMs | CoT Prompting, ToT, Self-consistency, STaR, Search against a verifier |
| RAGs | Prompt engineering, Retrieval, ANN, Adapters, LoRA, RAFT |
| Agents | Workflows, Multi-agent systems, Tools, ReAct, Reflexion, Function calling |
| Multi-Modal | Router, Image Generation, Diffusion models, LDM, Video Generation, Auto-regressive models |

- **LLM** là lõi: các bạn cần hiểu tokenization, dữ liệu huấn luyện, và các bước post-training (SFT, RLHF) trước khi làm bất cứ thứ gì phía trên.
- **RAG** và **Agent** là cách đưa LLM vào sản phẩm: RAG cho LLM truy cập dữ liệu ngoài, agent cho LLM gọi tool và tự lặp nhiều bước.
- **Reasoning LLM** là các kỹ thuật giúp model "nghĩ" lâu hơn trước khi trả lời.
- **Multi-modal** mở rộng sang sinh ảnh và video.

AI ở đây là "tập cha" chứa cả vòng đời của hệ thống: dữ liệu (data engineering, làm sạch, data pipeline), training, tối ưu, deployment, inference và evaluation. Khoá học tập trung vào phần **hệ thống**: có những thành phần nào, xây từng phần ra sao và ghép chúng lại thành một hệ thống hoàn chỉnh.

Code trong project chỉ là một cách hiện thực của khái niệm. Ví dụ, các bạn học vòng lặp agent (ReAct) trong phần lý thuyết, rồi xem project dùng LangChain để dựng lại vòng lặp đó. Khi đã hiểu cả khái niệm lẫn một cách hiện thực, các bạn có thể tự prototype những ý tưởng khác.

## Cấu trúc khoá học và nhịp học mỗi tuần

Khoá gồm 5 tuần học, mỗi tuần một chủ đề và một project, cuối khoá là ngày demo capstone:

| Tuần | Chủ đề | Project | Bài học tương ứng |
|---|---|---|---|
| 1 | LLM Foundations | Project 1: Build an LLM Playground | [Nền tảng LLM](02-nen-tang-llm-tu-du-lieu-den-chatbot.md), [Project 1](03-tu-dung-llm-playground-voi-gpt2.md) |
| 2 | RAGs | Project 2: Build a Customer Support Chatbot | [Fine-tuning, prompt, RAG](04-fine-tuning-prompt-engineering-va-rag.md), [Project 2](05-xay-dung-chatbot-cham-soc-khach-hang-rag.md) |
| 3 | Agents | Project 3: Build an "Ask-the-Web" Agent | [Agent](06-ai-agent-workflow-tool-calling-va-mcp.md), [Project 3](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md) |
| 4 | Thinking and Reasoning LLMs | Project 4: Build "Deep Research" Capability | [Reasoning model](08-reasoning-model-va-inference-time-scaling.md), [Project 4](09-xay-dung-he-thong-deep-research.md) |
| 5 | Image and Video Generation | Project 5: A Multi-modal Generation Agent | [Sinh ảnh và video](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md), [Project 5](11-xay-dung-agent-da-phuong-thuc-sinh-anh-video.md) |
| Cuối khoá | Capstone | Project của riêng các bạn | [Học từ các dự án capstone](12-phan-tich-10-du-an-ai-thuc-te.md) |

```mermaid
flowchart LR
    W["<b>Week 5: What you will learn</b><br/>Image and Video Generation"] --> X["<b>What you will build</b><br/>A Multi-modal Generation Agent"]
```

### Ba thành phần của mỗi tuần

1. **Guided learning (bài giảng lý thuyết):** đây là nơi duy nhất giới thiệu khái niệm mới. Mỗi bài kèm learning objectives, canvas (bản vẽ minh hoạ) và toàn bộ link được nhắc tới.
2. **Project template:** phát hành đầu tuần, các bạn có cả tuần để làm. Project là một notebook gồm nhiều cell; mỗi cell giải thích mục tiêu và các bước, kèm code. Một số chỗ để trống (`your code here`) cho các bạn tự cài đặt, thường là phần kiến thức cốt lõi, ví dụ xem các layer hay đếm số tham số của model trong Project 1. Những phần phụ như UI đã được cài sẵn.
3. **Deep dive (đầu tuần sau):** đi qua project từng cell, giải thích từng dòng, viết những phần để trống và chạy thử. Buổi này chỉ nói về code: thư viện, tool và chi tiết của chúng, không dạy khái niệm mới.

![Trang Project 1: overview, learning objectives, thời gian ước lượng và hướng dẫn chạy notebook](tai-lieu/01-lo-trinh-hoc-ai-engineering/slides/08-18m48s.jpg)

*Mỗi project có overview, learning objectives, thời gian ước lượng và hướng dẫn. Project 1 nhắm tới tokenization, cơ bản về GPT-2 và Transformer, nạp LLM huấn luyện sẵn bằng Hugging Face, các chiến lược decoding, và so sánh model completion với model instruction-tuned, trong khoảng 90 phút.*

### Thứ tự học nên theo

1. Đọc lướt project của tuần đó trước, để biết có những phần nào và cần đạt được gì.
2. Học phần guided learning với các câu hỏi đó trong đầu.
3. Quay lại làm project khi thấy đã đủ tự tin với chủ đề. Học lý thuyết và làm project song song cũng hoàn toàn được.
4. Xem deep dive để đối chiếu cách làm của các bạn với lời giải, và hiểu những chỗ còn kẹt.

Các bạn nên dành khoảng **4–6 giờ mỗi tuần** cho guided learning, project và deep dive. Project không cần nộp và không chấm điểm: chúng tồn tại để các bạn thực hành và củng cố kiến thức.

## Công cụ và tech stack

| Thành phần | Dùng gì | Ghi chú |
|---|---|---|
| Môi trường chạy | Google Colab hoặc local (Jupyter, VS Code) | Mở notebook trên GitHub và bấm badge để chạy trên Colab, không cần cài đặt; hoặc clone repo về chạy local |
| Model để học nội bộ LLM | GPT-2 | Project 1 dùng GPT-2 để xem các layer |
| Model cho các project sau | Các biến thể Llama và một vài model nhẹ khác | Phần lớn khoảng 2 tỷ tham số, có thể đổi sang model dưới 1 tỷ tham số |
| Chạy model local | Ollama | Một thư viện chính của khoá |
| Nạp model huấn luyện sẵn | Hugging Face | |
| Tokenizer | tiktoken | Được giới thiệu nhanh trong guided learning |
| Framework agent | LangChain | Dùng trong một project |
| Kết nối tool cho agent | MCP | Nói chi tiết trong guided learning |
| Giao tiếp giữa các agent | A2A | Chỉ có trong lý thuyết, không có trong project vì dựng hệ multi-agent với A2A khá phức tạp |

Một vài nguyên tắc về stack:

- **Dùng những gì có sẵn.** Project được thiết kế để dùng tool, thư viện và model open-source có sẵn, nhờ đó các bạn đi nhanh từ ý tưởng đến prototype. Đây cũng là kỹ năng prototyping các bạn sẽ mang theo sau khoá.
- **Không phụ thuộc nhà cung cấp.** Project chạy theo cách nhẹ nhất có thể, không ràng buộc hạ tầng. Các bạn có thể đổi sang model khác (miễn đủ nhẹ để nạp được), hoặc dùng API và dịch vụ cloud khác (ví dụ AWS) nếu muốn.
- **Nền tảng Python, PyTorch:** guided learning có link cho người chưa quen. Khoảng 99% những gì các bạn cần biết đã có trong guided learning; phần còn lại chỉ là thỉnh thoảng tra cách gọi một hàm.

## Phạm vi kỹ thuật: khoá học có gì và không có gì

| Chủ đề | Trong khoá học | Ghi chú |
|---|---|---|
| Nội bộ của LLM, training, fine-tuning | Có, trong guided learning | Thực hành chỉ dùng model open-source có sẵn, vì chi phí hạ tầng |
| Inference và tối ưu inference | Có | Nhất là sinh ảnh và video: không tối ưu inference thì không dùng được trong thực tế |
| RAG, agent, MCP | Có, cả lý thuyết lẫn project | Một project dùng LangChain |
| A2A | Chỉ trong guided learning | |
| Evaluation (LLM, RAG) | Có một phần | |
| Scaling | Có trong guided learning | |
| Deployment, hạ tầng, observability | Không | |
| Training, inference quy mô lớn (Kubernetes, Ray) | Không | |
| Bảo mật cho hệ thống AI | Không | |
| UI đẹp | Không | Project có sẵn khung UI tối thiểu |

Vì sao deployment không phải trọng tâm? Vì nó gần như không phụ thuộc vào AI: cách deploy phần mềm thông thường phần lớn áp dụng được cho hệ thống AI. Thứ đặc thù của AI engineering là hiểu các thành phần và cách ghép chúng, nên khoá học dành thời gian cho phần đó. Inference thì khác: nó là một phần của mọi hệ thống AI, dù là LLM, reasoning model hay diffusion model, nên được dạy cả trong tài liệu lẫn trong các buổi deep dive.

## Dùng AI khi học thế nào cho đúng

![Course Policies: tôn trọng nhau, được dùng AI, hỏi ở kênh chung](tai-lieu/01-lo-trinh-hoc-ai-engineering/slides/13-23m28s.jpg)

Các bạn được dùng AI, nhưng cách dùng quyết định các bạn có học được hay không:

- **Với project hằng tuần:** không nên để chatbot AI viết hộ những phần để trống. Chatbot rất có thể làm đúng, nhưng các phần đó được thiết kế để các bạn học cách cài đặt kiến thức cốt lõi. Không có chấm điểm, và deep dive sẽ đi qua toàn bộ lời giải, nên để AI điền hộ rồi copy thì các bạn không được gì cả.
- **Dùng AI để hiểu:** hỏi AI giải thích một cách cài đặt, hoặc tìm cách làm khác, là hoàn toàn nên và còn rất có ích.
- **Với capstone và ý tưởng riêng:** dùng AI (Cursor, v.v.) thoải mái ở mọi bước, từ brainstorm đến cài đặt.

Cách mình tự học: **tự cài đặt trước, rồi dùng AI để kiểm tra xem cài đặt có đúng không, có cách nào tốt hơn hay cách nào khác không.**

## Capstone: project thật của các bạn

Project hằng tuần không tốn nhiều thời gian; capstone mới là project thật.

- **Bắt đầu từ tuần 1.** Tuần cuối không phải "tuần làm capstone" mà là ngày demo. Hãy nghĩ ý tưởng ngay từ đầu, rồi xây dần từng phần khi học qua các tuần.
- **Linh hoạt về sản phẩm.** Capstone có thể là một prototype hoàn chỉnh, một phần prototype, một slide, hay dừng ở giai đoạn ý tưởng. Mục đích là nhận feedback từ cộng đồng rồi tiếp tục phát triển sau khoá học.
- **Nghĩ lớn.** Capstone không nhất thiết liên quan đến nội dung khoá học; nó có thể là thứ các bạn luôn muốn xây. Hãy coi khoá học là bệ phóng cho ý tưởng đó.
- **Ước lượng chi phí và tính khả thi sớm.** Trước khi chọn hướng, hãy kiểm tra phần nào chạy được trên máy cá nhân (ví dụ model 1–2 tỷ tham số) và phần nào cần GPU hay API trả phí, để không đi sai hướng giữa chừng.

Xem các dự án capstone mẫu trong [Học từ các dự án capstone](12-phan-tich-10-du-an-ai-thuc-te.md).

## Mẹo học tốt

### Thành công trong ngắn hạn

![Succeed in the Short Term: năm thói quen](tai-lieu/01-lo-trinh-hoc-ai-engineering/slides/14-25m04s.jpg)

- **Ask Questions:** cứ hỏi, kể cả câu đơn giản, để gỡ kẹt ngay khi gặp vấn đề. Hỏi ở kênh chung thay vì nhắn riêng: người khác có thể có cùng câu hỏi.
- **Engage:** trả lời câu hỏi và góp ý cho bạn học.
- **Step-by-Step:** khoá học được thiết kế tuần tự, tuần sau xây trên tuần trước. Hoàn thành từng bước rồi mới sang bước tiếp. Sau năm, sáu tuần các bạn sẽ biết các tính năng AI phổ biến được xây như thế nào.
- **Use Resources:** tận dụng tài liệu, link đọc thêm và cộng đồng.
- **Collaborate:** cộng tác trong project hay capstone.

### Xây dựng cho dài hạn

![Build for the Long Term: kết nối, kiên trì, nghĩ lớn](tai-lieu/01-lo-trinh-hoc-ai-engineering/slides/15-26m32s.jpg)

- **Build Connections:** các mối quan hệ với bạn học kéo dài sau khoá, và có thể dẫn tới ý tưởng hay sản phẩm chung.
- **Persistence:** hành trình học nào cũng có lúc thất bại và bị kẹt. Tiến bộ đến từ sự kiên trì chứ không phải sự hoàn hảo: lặp lại, thực hành, học từ lỗi và đặt câu hỏi.
- **Think Big:** coi những gì học được là nền cho ý tưởng lớn hơn.

### Các bạn sẽ có gì cuối khoá

![By the End of This Cohort: bốn kết quả](tai-lieu/01-lo-trinh-hoc-ai-engineering/slides/16-27m52s.jpg)

- **Projects:** 5 prototype AI cộng với capstone, để giới thiệu hoặc phát triển tiếp.
- **Prototyping Skills:** đi nhanh từ ý tưởng đến prototype bằng tool, thư viện và model open-source có sẵn.
- **Confidence:** người chỉ học thụ động thường không tự tin nói về cách một hệ thống AI thật được xây. Tự đi vào bên trong và tự xây cho các bạn sự tự tin đó.
- **Community:** mạng lưới bạn học, mentor và cộng sự.

## Câu hỏi thường gặp

**Có cần code giỏi không?**
Không. Trọng tâm của các project là hiểu workflow, các thành phần và cách nối chúng lại. Hầu hết project dùng tool và thư viện có sẵn, nên các bạn không cần biết các thành phần được cài đặt chi tiết ra sao, trừ khi muốn tự làm phần cấp thấp.

**Khoá học dành cho ai?**
Hai nhóm chính: (1) người ở lĩnh vực khác (ví dụ PM) muốn chuyển sang AI, vì guided learning bắt đầu từ cơ bản; (2) software engineer muốn chuyển sang AI, vì sau phần chủ đề, khoá đi vào system design của các ứng dụng phổ biến. Khoá không nhắm tới nhà nghiên cứu muốn viết paper hay tối ưu ở mức tiên phong.

**Có học fine-tuning không?**
Có trong lý thuyết: tài liệu nói kỹ về training và fine-tuning. Phần thực hành chỉ dùng model open-source có sẵn vì chi phí hạ tầng.

**Máy cá nhân có đủ chạy model local không?**
Phần lớn model trong project rất nhẹ (khoảng 2 tỷ tham số) và có thể đổi sang model dưới 1 tỷ tham số, nên máy cá nhân thông thường thường chạy được. Nếu gặp vấn đề về bộ nhớ hay tốc độ, chuyển sang Google Colab, nơi các bạn cũng có GPU khi cần.

**Muốn đi sâu hơn về lý thuyết thì sao?**
Khoá học cố giữ độ sâu vừa đủ, nhưng ở mỗi chỗ đáng học thêm đều có link tới paper kỹ thuật hoặc tài nguyên ngoài.

**Học xong có xây được hệ thống LLM hay agent ở mức production không?**
Khoá học cho các bạn phần lõi: thiết kế hệ thống, các thành phần, evaluation và những tối ưu cần thiết cho inference. Các phần vận hành như deployment, scalability, observability nằm ngoài phạm vi; các bạn sẽ cần học thêm, nhưng phần lớn kiến thức deploy phần mềm thông thường áp dụng được.

**Một hệ thống kiểu Perplexity trên dữ liệu nội bộ bị chậm thì xử lý ở đâu?**
LLM của nhà cung cấp (OpenAI, AWS Bedrock) có thể mất 10–20 giây mỗi lần gọi, và pipeline có nhiều bước, nên front end dễ hỏng nếu giữ kết nối quá lâu. Phần lớn các vấn đề này, kể cả đánh giá LLM và RAG, có trong guided learning. Những tối ưu rất cụ thể, như cân bằng chi phí và latency cho từng thành phần RAG, phụ thuộc vào hệ thống của các bạn và nên đem ra thảo luận với cộng đồng.

**AI dùng trong doanh nghiệp thế nào?**
Tuần customer support chatbot (RAG) rất sát với use case doanh nghiệp. Ngoài ra, doanh nghiệp có thể đưa bộ tool nội bộ cho LLM qua MCP để dùng trong agent.

**Đẩy project đã làm lên GitHub cá nhân được không?**
Được.

## Tóm tắt

- **Ba nguyên tắc:** Learn by Doing (hiểu thật sự đến từ việc tự xây, gặp lỗi và sửa lỗi), Learn the Right Depth (giữa math-heavy và shallow, đủ sâu để là AI builder chứ không chỉ AI user), Learn in a Community.
- **Bức tranh:** LLM là lõi, rồi tới Reasoning, RAG, Agent và Multi-modal. Trọng tâm là hệ thống: các thành phần và cách ghép chúng.
- **Nhịp tuần:** guided learning dạy khái niệm, project template để tự làm, deep dive tuần sau giải từng cell. Dành 4–6 giờ mỗi tuần.
- **Stack:** GPT-2 để học nội bộ LLM, sau đó Llama và các model nhẹ khoảng 2 tỷ tham số, chạy bằng Ollama hoặc Hugging Face trên máy cá nhân hay Google Colab; LangChain và MCP cho agent; A2A chỉ có trong lý thuyết.
- **Ngoài phạm vi:** deployment, hạ tầng, observability, bảo mật, UI.
- **Dùng AI:** tự cài đặt trước, dùng AI để kiểm tra và tìm cách khác; dùng thoải mái cho capstone.
- **Capstone:** bắt đầu từ tuần 1, xây dần qua các tuần, sản phẩm linh hoạt từ ý tưởng đến prototype.

---

[Mục lục](README.md) · [Bài tiếp →](02-nen-tang-llm-tu-du-lieu-den-chatbot.md)
