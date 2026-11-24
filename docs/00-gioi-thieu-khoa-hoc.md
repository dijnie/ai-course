# Buổi khai giảng: cách khoá học vận hành, nguyên tắc và mẹo học tốt

[Mục lục](README.md) · [Bài tiếp →](01-1-ly-thuyet-nen-tang-llm.md)

- **Nguồn:** video `Capstone Project Demo and Presentation.mp4` (1 giờ 36 phút). **Tên file trên Drive không khớp nội dung.** Đây không phải buổi demo capstone mà là buổi khai giảng (welcome session) của khoá "Become an AI Engineer". Trang portal chiếu trong buổi ghi bài đầu tiên là "Introduction and Logistics, Sat 10/4", nên buổi này nhiều khả năng diễn ra thứ Bảy 4/10. Giảng viên Ali Aminian trình bày về logistics, ba nguyên tắc thiết kế khoá học, course portal và mẹo học tốt, rồi dành khoảng một giờ để trả lời câu hỏi. Buổi demo capstone thật được ghi lại trong [Capstone Project Demo Day](06-demo-capstone.md).
- **Bản ghi bị cắt:** agenda có bốn phần, nhưng phần "Course Logistics" (mỗi tuần sẽ có gì, cách nhận hỗ trợ), phần "6-Week Journey" và gần hết phần demo course portal không có trong video. Ở khoảng phút 18:16, lời nói nhảy từ giữa một câu trả lời sang đoạn cuối của phần demo portal. Bài này chỉ ghi lại những gì có trong video, và bổ sung lịch học từ màn hình portal.
- **Slide:** 20 ảnh trong thư mục `slides/`, tên file có dạng `số thứ tự - mốc thời gian trong video`. Slide mở đầu "Welcome to the AI Engineering Cohort" không được đưa vào vì nền của nó là ảnh ghép khuôn mặt học viên. Ảnh 09 đã được che phần avatar tài khoản ở góc trên bên phải.
- **Transcript:** phiên âm tự động bằng Whisper, nằm trong `tai-lieu/00-gioi-thieu-khoa-hoc/transcript.txt` và `tai-lieu/00-gioi-thieu-khoa-hoc/transcript.json` (có mốc thời gian). Một số từ bị nghe sai và đã được sửa: "Bite Bite Go" là ByteByteGo, "Mathebi" là math-heavy, "perpetuity/Plexity" là Perplexity, "Langrave" là LangGraph, "eight, eight to eight" và "A to B" là A2A, "Olama" là Ollama, "TIC tokenizer/tick token" là tiktoken, "Batterock" là (AWS) Bedrock, "Google call app/Google Cloud" là Google Colab (theo ngữ cảnh), "caption project" là capstone project, "key triple" là link GitHub (màn hình ghi "Open the notebook on GitHub"). Vài chỗ không chắc chắn được ghi chú ngay trong bài.

## Mục lục

1. [Mở đầu và giới thiệu giảng viên](#1-mở-đầu-và-giới-thiệu-giảng-viên) (00:00)
2. [Agenda của buổi học](#2-agenda-của-buổi-học) (03:28)
3. [Ba nguyên tắc thiết kế khoá học](#3-ba-nguyên-tắc-thiết-kế-khoá-học) (04:31)
4. [Hỏi đáp sau phần nguyên tắc](#4-hỏi-đáp-sau-phần-nguyên-tắc) (12:15)
5. [Course portal và lịch học](#5-course-portal-và-lịch-học) (18:16)
6. [Mẹo để học tốt](#6-mẹo-để-học-tốt) (21:10)
7. [Hỏi đáp mở rộng](#7-hỏi-đáp-mở-rộng) (30:20)
8. [Khoá học có gì và không có gì](#8-khoá-học-có-gì-và-không-có-gì)
9. [Những điểm cần nhớ](#9-những-điểm-cần-nhớ)
10. [Tóm tắt nhanh](#10-tóm-tắt-nhanh)

---

## 1. Mở đầu và giới thiệu giảng viên

Giảng viên chào mừng học viên. Anh đã cố đọc hết các bài tự giới thiệu trong kênh intro và nhận ra mọi người đến từ rất nhiều nền tảng khác nhau, nên đây là cơ hội tốt để học từ nhau và xây dựng các mối quan hệ lâu dài. Mục đích của buổi này là nói về logistics, cách khoá học vận hành, những gì nên kỳ vọng, mẹo học tốt trong ngắn hạn và dài hạn, đồng thời demo course portal. Câu hỏi có thể đăng trong chat, và giảng viên sẽ trả lời sau mỗi phần.

![Who Are We: giảng viên Ali Aminian và hai cuốn sách bán chạy](tai-lieu/00-gioi-thieu-khoa-hoc/slides/01-02m48s.jpg)

**Giảng viên Ali Aminian** kể về sự nghiệp của mình:

- Từng có một startup và startup này đã được mua lại (Whisper ghi tên là "Confo", bài này chưa kiểm chứng được tên đúng).
- Làm ở Google, trong team **Google Maps**, dùng machine learning để xây các tính năng cải thiện chất lượng bản đồ.
- Sau đó sang **Adobe** và làm ở đó khoảng sáu, bảy năm: mấy năm đầu xây hệ thống search và recommendation, vài năm gần đây là core tech lead trong team **Firefly**, nơi đưa generative AI (text-to-image, text-to-video, chỉnh sửa ảnh và video) vào sản phẩm của Adobe.
- Đồng tác giả hai cuốn sách: **Machine Learning System Design Interview** (cùng Alex của ByteByteGo) và **Generative AI System Design Interview** (cùng một đồng tác giả hiện làm ở OpenAI). Slide cho thấy cả hai cuốn nằm trong danh sách Amazon Best Sellers mục Computer Neural Networks.
- Dạy trong chương trình mở rộng của Stanford theo hình thức project deep dive và hỏi đáp, giống format của khoá này, ở hai môn: CS224 (machine learning with graphs) và CS221 (AI principles). (Theo hiểu biết của người viết, môn về graph của Stanford có mã CS224W.)

Khoá học được tạo cùng ByteByteGo và Alex, với mong muốn thu hẹp khoảng cách trong việc học AI và làm cho AI dễ tiếp cận hơn.

---

## 2. Agenda của buổi học

![Agenda: bốn phần của buổi khai giảng](tai-lieu/00-gioi-thieu-khoa-hoc/slides/02-04m08s.jpg)

Bốn phần theo kế hoạch:

1. **Our Approach to AI Engineering:** vì sao tạo khoá học này, các giá trị và nguyên tắc khi thiết kế.
2. **Course Logistics:** những gì diễn ra trong tuần, cách nhận hỗ trợ.
3. **6-Week Journey:** lướt qua các chủ đề và project của sáu tuần, kèm demo course portal.
4. **Tips for Success:** thành công ngắn hạn và dài hạn, cam kết thời gian và chính sách khoá học.

Như đã nói ở phần đầu, phần 2, phần 3 và gần hết phần demo portal không có trong bản ghi.

---

## 3. Ba nguyên tắc thiết kế khoá học

![Our Approach to AI Engineering: ba nguyên tắc](tai-lieu/00-gioi-thieu-khoa-hoc/slides/03-05m04s.jpg)

Nhiều năm qua giảng viên nhận được nhiều tin nhắn của những người muốn vào ngành AI: người từ lĩnh vực khác, software engineer muốn chuyển sang AI, hoặc AI engineer muốn nâng kỹ năng. Từ đó nhóm thấy có một khoảng trống mà các khoá học bên ngoài chưa lấp được, và đặt ra ba nguyên tắc: **Learn by Doing**, **Learn the Right Depth**, **Learn in a Community**.

### 3.1. Learn by Doing

![Learn by Doing: từ passive learning sang active learning](tai-lieu/00-gioi-thieu-khoa-hoc/slides/04-06m32s.jpg)

- **Passive learning** (xem tutorial, đọc paper) vẫn cần, nhưng nhiều người học theo cách này kể rằng họ vẫn không tự tin để xây hệ thống AI, vì không biết hệ thống được xây thế nào trong thực tế.
- **Active learning** đến sau passive learning: tự xây một thứ gì đó. Trong quá trình xây, ta hiểu ra các thành phần là gì, xây từng phần ra sao và ghép chúng lại thế nào. Quá trình này có nhiều lần cài đặt, gặp lỗi và sửa lỗi.
- Slide kết luận: "Doing is where real understanding happens." Vì vậy khoá học tập trung vào việc dựng prototype của những tính năng phổ biến, ví dụ deep research hay tính năng kiểu Perplexity.

### 3.2. Learn the Right Depth

![Learn the Right Depth: nằm giữa math-heavy và shallow](tai-lieu/00-gioi-thieu-khoa-hoc/slides/05-09m20s.jpg)

Phần lớn tài liệu bên ngoài rơi vào một trong hai thái cực:

| Math-heavy | Shallow |
|---|---|
| Quá nhiều chi tiết, quá nhiều lý thuyết | Thiếu chi tiết quan trọng |
| Không phải lúc nào cũng thực tế | Quá nông |
| Hợp với người làm nghiên cứu, học thuật | Không đủ để tự xây được gì |

- Giảng viên kể đã học một khoá rất hay trên YouTube của một trường danh tiếng, dài khoảng 40 giờ. Anh học được nhiều, nhưng phần lớn nội dung không được dùng trong thực tế, thậm chí không khả thi để triển khai ở quy mô lớn.
- Nội dung quá nông thì biến người học thành **AI user** chứ không phải **AI builder**: biết gọi API để lấy câu trả lời từ LLM, nhưng không biết bên trong LLM hoạt động thế nào, nên không biết cách chọn, ghép hay tuỳ biến các thành phần, ví dụ dựng một chatbot cho một use case cụ thể.
- Cách nhóm làm: bắt đầu bằng một bộ nội dung rất đầy đủ, gồm mọi thứ quan trọng mà một AI engineer cần biết, rồi bỏ đi những chi tiết không trực tiếp giúp xây được gì hoặc không dùng trong thực tế. Mục tiêu là "balance between learning and doing", để người học không tốn thời gian vào những thứ không quan trọng.

### 3.3. Learn in a Community

![Learn in a Community: học một mình và học cùng bạn bè](tai-lieu/00-gioi-thieu-khoa-hoc/slides/06-11m36s.jpg)

Giảng viên cho rằng đây có lẽ là nguyên tắc quan trọng nhất.

- **Học một mình** thì chậm, dễ nản và dễ bị kẹt. Ngày nay có thể dùng chatbot AI để gỡ khi bị kẹt, nhưng vẫn có nhiều lúc cần feedback từ người thật, ví dụ khi brainstorm ý tưởng startup hay cần góp ý cho một hệ thống.
- **Học cùng bạn bè:** cộng tác trong project, cho và nhận feedback mang tính xây dựng, và xây dựng các mối quan hệ lâu dài. Cộng đồng của khoá lúc này đã hơn 400 người.

---

## 4. Hỏi đáp sau phần nguyên tắc

![Slide Course Logistics hiện trên màn hình trong lúc hỏi đáp](tai-lieu/00-gioi-thieu-khoa-hoc/slides/07-12m48s.jpg)

Slide "Course Logistics" (hai mục "What to Expect Each Week" và "How You'll Get Support") hiện trên màn hình, nhưng trong đoạn ghi giảng viên chỉ trả lời câu hỏi, chưa trình bày slide này.

- **Tài liệu, link Git, video ghi hình nằm ở đâu?** Tất cả nằm trên course platform. Mọi buổi live đều được ghi hình và đăng lên đó.
- **Muốn đi sâu hơn về lý thuyết thì sao?** Khoá học cố giữ cân bằng và không chia sẻ chi tiết thừa, nhưng ở những chỗ đáng học thêm đều có link đến tài nguyên ngoài hoặc paper kỹ thuật. Tài liệu tuần 1 đã được phát hành và đã có nhiều link như vậy.
- **Cho và nhận feedback bằng cách nào?** Qua các kênh chat. Kênh general discussion dùng cho mọi thứ: đặt câu hỏi, brainstorm, chia sẻ tài nguyên hữu ích. Ngoài ra có **office hours** để nhận feedback từ giảng viên và người khác.
- **Có cần báo trước câu hỏi cho office hours không?** Không bắt buộc, có thể hỏi trực tiếp. Nhưng nếu câu hỏi cần chuẩn bị hoặc tìm hiểu thêm thì nên đăng trước. Câu hỏi ngoài phạm vi khoá học thì giảng viên sẽ cố trả lời, và nếu không có chuyên môn thì sẽ tìm hiểu rồi trả lời sau.
- **Có học về inference và deployment không?** **Inference** thì có, cả trong tài liệu lẫn trong các buổi project deep dive, vì đây là một phần của hệ thống AI, dù là sinh ảnh, sinh video, diffusion model, LLM hay reasoning model. **Tối ưu inference** cũng được nói đến khi cần, ví dụ với sinh ảnh và video: nếu không tối ưu lúc inference thì không dùng được trong thực tế. **Deployment** thì không phải trọng tâm, vì nó gần như không phụ thuộc vào AI: cách deploy phần mềm thông thường phần lớn cũng áp dụng được cho AI. Trọng tâm của khoá học là **hệ thống**: có những thành phần nào, xây từng phần ra sao và ghép chúng lại thành một hệ thống hoàn chỉnh.

---

## 5. Course portal và lịch học

Bản ghi chỉ còn đoạn cuối của phần demo portal. Những gì còn nghe và thấy được:

![Trang Project 1 trên portal và danh sách bài học theo tuần](tai-lieu/00-gioi-thieu-khoa-hoc/slides/08-18m48s.jpg)

- Mỗi video guided learning có kèm thông tin, learning objectives, **canvas** (bản vẽ dùng trong video) và toàn bộ link được nhắc đến trong video, đặt sẵn cho tiện.
- Trang **Project 1: Build an LLM Playground** (bài 3/17) có overview, learning objectives, ước lượng thời gian và hướng dẫn. Learning objectives trên màn hình gồm: tokenization, cơ bản về GPT-2 và Transformer, nạp LLM đã huấn luyện sẵn bằng Hugging Face, các chiến lược decoding, và so sánh model completion với model instruction-tuned. Thời gian ước lượng khoảng 90 phút. Có thể mở notebook trên GitHub rồi bấm badge để chạy trên Google Colab (không cần cài đặt), hoặc clone repo về chạy local bằng Jupyter hay VS Code.

Cột "Lessons" bên phải cho thấy cấu trúc khoá học. Bảng dưới đây ghép lịch đó với các bài học đã có trong kho này (tên bài cắt ngắn trên màn hình được ghi theo phần đọc được):

| Tuần | Chủ đề | Bài trên portal | Bài học trong kho |
|---|---|---|---|
| 1 | LLM Foundations | Introduction and Logistics (Sat 10/4), Guided Learning: LLM Foundations, Project 1: Build an LLM Playground | Bài này, [Week 1: LLM Foundations](01-1-ly-thuyet-nen-tang-llm.md) |
| 2 | RAGs | Deep Dive: Project 1, Guided Learning: Retrieval Augmented…, Project 2: Build a Customer Support Ch… | [Project 1 deep dive](01-2-project-llm-playground.md), [Customer Support Chatbot](02-1-ly-thuyet-finetune-prompt-rag.md) |
| 3 | Agents | Deep-Dive: Project 2, Guided Learning: Agents, Project 3: Build an "Ask-the-Web" Agent | [Project 2 deep dive](02-2-project-chatbot-rag.md), [Agentic systems](03-1-ly-thuyet-agent.md) |
| 4 | Thinking and Reasoning LLMs | Deep-Dive: Project 3, Guided Learning: Thinking and Reasoning…, Project 4: Build "Deep Research" Capa… | [Project 3 deep dive](03-2-project-agent-hoi-web.md), [Reasoning models](04-1-ly-thuyet-reasoning-model.md) |
| 5 | Image and Video Generation | Deep-Dive: Project 4, Guided Learning: Image and Video Gen… | [Project 4 deep dive](04-2-project-deep-research.md), [Image and video generation](05-1-ly-thuyet-sinh-anh-video.md), [Project 5 deep dive](05-2-project-agent-sinh-anh-video.md) |
| Cuối khoá | Capstone demo | (không hiện trong khung hình) | [Capstone Project Demo Day](06-demo-capstone.md) |

![Hộp thoại Need Help trên trang Start here (đã che avatar tài khoản)](tai-lieu/00-gioi-thieu-khoa-hoc/slides/09-19m20s.jpg)

- Trang **Start here** có onboarding checklist (cách mọi thứ được sắp xếp, thêm sự kiện vào lịch, tự giới thiệu), community guidelines và mục **Need Help?**. Vấn đề về platform thì email cho đội hỗ trợ (địa chỉ ghi trên màn hình), phản hồi trong vòng 24 giờ. Câu hỏi về nội dung thì hỏi giảng viên hoặc cộng đồng: giảng viên trả lời trong office hours hoặc trong vòng 24–48 giờ.
- Thanh bên có các kênh cộng đồng: announcements, intros, members, general discussion, Week 1 Q/A, và link tải app Android và iOS.

![Your Course Platform: community.bytebyteai.com](tai-lieu/00-gioi-thieu-khoa-hoc/slides/10-20m40s.jpg)

**Có hướng dẫn cài đặt từng bước cho người chưa quen code không?** Có. Mỗi project có hướng dẫn rõ ràng, một số chạy trên Google Colab nên không cần cài gì. Project là một notebook gồm nhiều cell, mỗi cell giải thích mục tiêu và các bước, kèm code. Một số phần để trống ("your code here") cho học viên tự làm. Trong buổi deep dive, giảng viên sẽ đi qua từng cell, viết phần còn thiếu và giải thích.

**Học xong có xây được LLM hay agent ở mức production (scalability, observability) không?** Khoá học không tập trung vào deployment và observability, nhưng một phần tài liệu nói về cơ chế đánh giá (evaluation), và khoá học có nói đến những tối ưu cần thiết cho deployment.

---

## 6. Mẹo để học tốt

![Tips for Success: bốn mục](tai-lieu/00-gioi-thieu-khoa-hoc/slides/11-21m20s.jpg)

### 6.1. Cam kết

![Commitments: thời gian, tham gia, sản phẩm](tai-lieu/00-gioi-thieu-khoa-hoc/slides/12-22m08s.jpg)

- **Thời gian: 4–6 giờ mỗi tuần.** Gồm xem video guided learning đã ghi sẵn, làm project template, và dự buổi live hoặc xem lại bản ghi.
- **Tham gia:** không bắt buộc dự buổi nào. Mọi buổi live đều được ghi hình.
- **Sản phẩm:** project không cần nộp. Project chỉ để thực hành và củng cố kiến thức. Buổi deep dive vẫn diễn ra dù học viên chưa làm project. **Capstone cũng không bắt buộc.**

### 6.2. Chính sách

![Course Policies: tôn trọng nhau, được dùng AI, hỏi ở kênh chung](tai-lieu/00-gioi-thieu-khoa-hoc/slides/13-23m28s.jpg)

- **Tôn trọng nhau:** mọi người đến từ những nền tảng và mức độ quen thuộc với AI khác nhau, nên hãy giúp đỡ nhau và tạo cảm giác an toàn để ai cũng dám hỏi, kể cả câu hỏi đơn giản.
- **Được dùng AI:** dùng thoải mái cho capstone. Với project hằng tuần thì vẫn được dùng, nhưng giảng viên **không khuyến khích** để AI viết hộ những phần học viên được giao: chatbot AI rất có thể làm đúng, nhưng các phần đó được thiết kế để học viên học cách cài đặt. (Xem thêm câu hỏi ở mục 7.4.)
- **Hỏi ở kênh chat chung:** người khác có thể có cùng câu hỏi, nên hỏi công khai giúp cả cộng đồng học được.

### 6.3. Thành công trong ngắn hạn

![Succeed in the Short Term: năm thói quen](tai-lieu/00-gioi-thieu-khoa-hoc/slides/14-25m04s.jpg)

- **Ask Questions:** cứ hỏi, kể cả câu đơn giản, để gỡ kẹt ngay khi gặp vấn đề.
- **Engage:** trả lời câu hỏi và góp ý cho bạn học.
- **Step-by-Step:** khoá học được thiết kế tuần tự, tuần sau xây trên tuần trước. Đừng nản, hãy hoàn thành từng bước rồi mới chuyển sang bước tiếp. Sau năm, sáu tuần, học viên sẽ biết các tính năng AI phổ biến được xây như thế nào.
- **Use Resources:** tận dụng cộng đồng: đặt câu hỏi, kết nối, xin feedback.
- **Collaborate:** cộng tác trong project, bài tập hay capstone. Có những lần cộng tác có thể thay đổi cuộc đời.

### 6.4. Xây dựng cho dài hạn

![Build for the Long Term: kết nối, kiên trì, nghĩ lớn](tai-lieu/00-gioi-thieu-khoa-hoc/slides/15-26m32s.jpg)

- **Build Connections:** các mối quan hệ với bạn học sẽ kéo dài sau khoá học, và có thể dẫn đến ý tưởng, startup hay dịch vụ.
- **Persistence:** hành trình học nào cũng có thất bại và lúc bị kẹt. Tiến bộ đến từ sự kiên trì chứ không phải sự hoàn hảo: cứ lặp lại, thực hành, học từ thất bại và đặt câu hỏi.
- **Think Big:** coi hành trình này là bệ phóng cho những ý tưởng lớn hơn. Capstone không nhất thiết liên quan đến khoá học, có thể là thứ học viên luôn muốn xây.

### 6.5. Kết quả cuối khoá

![By the End of This Cohort: bốn kết quả](tai-lieu/00-gioi-thieu-khoa-hoc/slides/16-27m52s.jpg)

- **Projects:** 5 prototype AI cộng với capstone, để giới thiệu hoặc phát triển tiếp.
- **Prototyping Skills:** project được thiết kế để dùng những gì có sẵn (tool, thư viện, model open-source), nhờ đó đi nhanh từ ý tưởng đến prototype.
- **Confidence:** người chỉ học thụ động thường không tự tin nói về cách hệ thống AI thật được xây. Đi vào bên trong và tự xây giúp có sự tự tin đó.
- **Community:** mạng lưới bạn học, mentor và cộng sự sau khoá học.

### 6.6. Cùng xây dựng và FAQ

![Let's build together: hỗ trợ nhau, gửi feedback, chia sẻ hành trình](tai-lieu/00-gioi-thieu-khoa-hoc/slides/17-28m56s.jpg)

Giảng viên kêu gọi ba điều: hỗ trợ nhau và chia sẻ tài nguyên tốt; **gửi feedback**, vì đây là lần đầu tổ chức khoá học nên chắc chắn còn nhiều chỗ cần cải thiện; và chia sẻ hành trình học với bạn bè hay trên mạng xã hội.

![FAQs: ba câu hỏi thường gặp](tai-lieu/00-gioi-thieu-khoa-hoc/slides/18-30m24s.jpg)

- **Có cần code giỏi không?** Không. Trọng tâm của các project là hiểu workflow, các thành phần và cách nối chúng lại. Hầu hết project dùng tool và thư viện có sẵn, nên không cần biết các thành phần được cài đặt chi tiết ra sao, trừ khi học viên muốn tự làm phần cấp thấp.
- **Bị chậm tiến độ thì sao?** Xem bản ghi và đặt câu hỏi.
- **Nhận hỗ trợ ở đâu?** Office hours và các kênh chat trên course platform.

---

## 7. Hỏi đáp mở rộng

![Slide Week 5 đứng yên trên màn hình trong phần lớn thời gian hỏi đáp](tai-lieu/00-gioi-thieu-khoa-hoc/slides/19-35m12s.jpg)

Từ khoảng phút 31 đến phút 74, màn hình đứng yên ở slide **Week 5**: học Image and Video Generation, xây A Multi-modal Generation Agent. Trong đoạn ghi, giảng viên không trình bày slide này. Có lẽ slide thuộc phần 6-Week Journey đã bị cắt khỏi bản ghi. Các câu hỏi dưới đây được gom theo chủ đề, không theo thứ tự thời gian.

### 7.1. Project hằng tuần và buổi deep dive

- **Nhịp mỗi tuần (31:00, 49:30):** đầu tuần phát hành project template, học viên có cả tuần để làm và hỏi. Đầu tuần sau là buổi deep dive: giảng viên đi qua project từng bước, giải thích từng dòng, viết những phần học viên được giao rồi chạy thử. Ví dụ: buổi live thứ Bảy tuần sau là deep dive Project 1 (phát hành hôm nay), thứ Tư có office hours. Tổng cộng có 5 project và 5 buổi deep dive.
- **Buổi live thứ Bảy có dạy khái niệm mới không? (90:00)** Không. Khái niệm mới nằm trong video guided learning. Buổi live chỉ nói về code: thư viện, tool và chi tiết của chúng.
- **Học video và làm project song song được không? (63:30)** Được. Giảng viên gợi ý đọc project trước để biết có những phần nào và cần đạt được gì, rồi xem video, và quay lại project khi thấy đã đủ tự tin với một chủ đề.
- **Muốn xem trước kết quả cuối của project (61:00):** project không chú trọng UI. Bước cuối thường là khung code của một UI tối thiểu, ví dụ một ô nhập prompt và chỗ hiện output như chatbot. Chưa rõ kết quả mong đợi thì cứ hỏi.
- **Cần chuẩn bị nền tảng gì? (65:00, 86:00):** video guided learning đã giới thiệu nhanh các tool như tiktoken và có link nếu muốn tìm hiểu thêm. Các link về Python, PyTorch dành cho người chưa có nền tảng. Khoảng 99% những gì cần biết đã có trong guided learning, phần còn lại chỉ là tra cứu thỉnh thoảng, ví dụ cách gọi một hàm.
- **Đẩy project đã làm lên GitHub cá nhân được không? (48:00)** Được.
- **Gợi ý thêm câu hỏi trắc nghiệm mỗi tuần để học chủ động hơn (67:00):** giảng viên ghi nhận.
- **Gợi ý thêm ghi chú về chi phí và tính khả thi cho mỗi project (82:00):** học viên muốn biết những phần nào khoá học không đi vào, các phần giữ chỗ là gì, và nếu làm thật thì tốn kém hay khả thi đến đâu (ví dụ model 2 tỷ hay 1 tỷ tham số thì chạy được trên máy cá nhân không), để không chọn hướng capstone sai. Giảng viên đánh giá đây là gợi ý hay và sẽ bổ sung phần "chi phí so với yêu cầu".

### 7.2. Model, thư viện và phần cứng

- **Có học fine-tuning không? (32:40)** Tài liệu nói kỹ về training và fine-tuning. Phần thực hành chỉ dùng model open-source có sẵn, vì chi phí hạ tầng.
- **Dùng model nào? (33:00)** Các project đầu dùng model đơn giản để học, ví dụ Project 1 dùng **GPT-2** để xem các layer. Sau đó chuyển sang các biến thể **Llama** và một vài model nhẹ khác. Có thể đổi sang model khác miễn là đủ nhẹ để nạp được. Một thư viện chính là **Ollama**.
- **LangGraph và A2A? (33:56, 42:30)** Có một project dùng **LangChain**. **A2A** được nói trong guided learning nhưng không có trong project, vì dựng hệ thống nhiều agent với A2A khá phức tạp. Giảng viên cân nhắc thêm nội dung A2A vào project sau này. **MCP** được nói chi tiết trong guided learning. Câu hỏi về "planner services" thì giảng viên hẹn trả lời sau.
- **Cấu hình máy để chạy model local? (56:30)** Project dùng cả Google Colab lẫn môi trường local, hướng dẫn ghi rõ trong từng project. Phần lớn model rất nhẹ (khoảng 2 tỷ tham số), có thể đổi sang model dưới 1 tỷ tham số. Một học viên hỏi máy của họ có đủ không (Whisper ghi "a GBM", có lẽ là "8 GB"). Giảng viên trả lời máy của anh cũng vậy và đã chạy được mọi thứ, còn nếu gặp vấn đề thì thử Google Colab.
- **GPU hoặc credit cho capstone? (44:00)** Khoá học không cấp credit của nhà cung cấp nào. Học viên được tự do dùng bất kỳ API nào, nhiều nơi có gói miễn phí, hoặc dùng Google Colab nếu cần GPU. Một học viên gợi ý đăng ký AWS Academy để mỗi người được khoảng 50 USD credit AWS, và giảng viên hứa sẽ tìm hiểu.
- **Dùng dịch vụ AWS được không? (64:30)** Được. Project được thiết kế không phụ thuộc hạ tầng hay nhà cung cấp, chạy theo cách nhẹ nhất có thể.

### 7.3. Deployment, bảo mật và tài nguyên ngoài phạm vi khoá học

- **Bảo mật cho agent và LLM (37:50, 55:00):** giảng viên hứa sẽ chia sẻ tài nguyên, kể cả hỏi ý kiến bạn bè làm bảo mật ở các công ty công nghệ lớn, vì bảo mật rất quan trọng với ứng dụng doanh nghiệp.
- **Training và inference ở quy mô lớn (Kubernetes, Ray), fine-tuning, deployment (39:18, 50:30):** không nằm trong khoá học. Giảng viên sẽ chia sẻ tài nguyên và mời những người có kinh nghiệm cùng chia sẻ. Các chủ đề về scaling có trong guided learning, nhưng deployment thực tế thì không.
- **Latency và đánh giá model trong một hệ thống giống Perplexity trên dữ liệu nội bộ (69:39):** LLM của nhà cung cấp (OpenAI, AWS Bedrock) mất 10–20 giây và pipeline có nhiều bước, nên front end dễ hỏng vì không thể giữ kết nối lâu. Giảng viên nói khoảng 50–60% những vấn đề này có trong video, kể cả đánh giá LLM và RAG. Những trường hợp rất cụ thể (ví dụ tối ưu cả chi phí lẫn latency cho từng thành phần RAG) thì nên đăng câu hỏi lên kênh chat.
- **Nguồn tin AI đáng tin cậy (58:30):** giảng viên sẽ chia sẻ danh sách blog và nơi đăng technical report mà anh dùng cá nhân.
- **AI trong data engineering và analytics (59:30):** giảng viên xem AI là "tập cha" chứa mọi thứ: xây LLM có bước dữ liệu (data engineering, làm sạch, data pipeline), rồi training, tối ưu, deployment, inference và evaluation. Điều này đã được nói trong guided learning tuần 1.
- **Khi nào không nên dùng AI, AI trong doanh nghiệp (87:00):** ví dụ tuần customer support chatbot (RAG) rất sát với use case doanh nghiệp. Doanh nghiệp cũng có thể đưa bộ tool nội bộ cho LLM qua MCP để dùng trong agent.

### 7.4. Dùng AI khi làm project

Một học viên hỏi lại về việc "không khuyến khích dùng AI" cho project hằng tuần (51:40). Giảng viên giải thích:

- Project template đã cài sẵn một phần (ví dụ UI). Phần để trống liên quan đến kiến thức cốt lõi, ví dụ xem các layer hay đếm số tham số trong Project 1.
- Project không có cơ chế nộp hay chấm điểm, và buổi deep dive sẽ đi qua toàn bộ những phần đó. Nếu để AI điền hộ rồi copy thì không học được gì.
- Dùng AI để hiểu cách cài đặt hay tìm cách làm khác thì hoàn toàn được và còn có ích. Với ý tưởng riêng hay capstone thì cứ dùng AI (Cursor, v.v.) ở bất kỳ bước nào: brainstorm, cài đặt...
- Cách giảng viên tự học: **tự cài đặt trước, rồi dùng AI để kiểm tra xem cài đặt có đúng không, có cách nào tốt hơn hay cách nào khác không.**

### 7.5. Capstone

- **Bắt đầu khi nào? (48:00, 92:15)** Từ hôm nay. Tuần cuối không phải "tuần làm capstone" mà là ngày **demo capstone**. Giảng viên khuyên nghĩ ý tưởng từ tuần 1, rồi xây dần từng phần khi học qua các tuần. Project hằng tuần không tốn nhiều thời gian, còn capstone mới là project thật.
- **Yêu cầu và sản phẩm cần nộp? (94:00)** Rất linh hoạt, không có yêu cầu cứng. Có thể chỉ là một slide, một prototype hoàn chỉnh, một phần prototype, hoặc dừng ở giai đoạn ý tưởng. Nhiều người đi làm toàn thời gian nên không bắt buộc phải xây xong trong sáu tuần. Mục đích là dùng cộng đồng để nhận feedback, rồi có thể tiếp tục phát triển sau khoá học. Giảng viên sẽ chia sẻ vài ví dụ.
- **Gần 400 người thì demo thế nào? (80:30)** Nhóm sẽ đăng thông báo để mọi người đăng ký tên project, từ đó ước lượng số lượng và lên kế hoạch: có thể kéo dài buổi hoặc thêm buổi, để ai cũng được trình bày, hoặc ít nhất có bản ghi cho mọi người xem. (Thực tế buổi demo ngày 9/11 kéo dài quá giờ và có hẹn thêm một buổi nữa, xem [Capstone Project Demo Day](06-demo-capstone.md).)

### 7.6. Đối tượng học viên và bức tranh AI engineering

![6-Week Journey: bức tranh AI engineering theo các vòng đồng tâm](tai-lieu/00-gioi-thieu-khoa-hoc/slides/20-74m48s.jpg)

Khi được hỏi người làm software muốn chuyển sang AI engineering cần chuẩn bị gì (74:44), giảng viên chiếu sơ đồ **6-Week Journey** và nói sơ đồ này tóm tắt những gì một AI engineer cần biết, và khoá học cố gắng bao phủ gần hết. Các vòng trên sơ đồ, từ trong ra ngoài:

| Vòng | Từ khoá trên sơ đồ |
|---|---|
| LLM | Tokenization, FineWeb, SFT, RLHF, Reward Models, Post-training |
| Reasoning LLMs | CoT Prompting, ToT, Self-consistency, STaR, Search against a verifier |
| RAGs | Prompt engineering, Retrieval, ANN, Adapters, LoRA, RAFT |
| Agents | Workflows, Multi-agent systems, Tools, ReAct, Reflexion, Function calling |
| Multi-Modal | Router, Image Generation, Diffusion models, LDM, Video Generation, Auto-regressive models |

- Code trong project chỉ là ví dụ. Chẳng hạn học agent (các vòng lặp agent, ReAct) rồi xem project dùng LangChain để dựng lại vòng lặp đó. Khi đã biết dựng agent bằng LangChain thì có thể tự prototype những ý tưởng khác.
- **Đối tượng (77:17):** (1) người ở lĩnh vực khác, ví dụ PM, muốn chuyển sang AI, vì video guided learning bắt đầu từ cơ bản; (2) software engineer muốn chuyển sang AI, vì sau khi học các chủ đề thì khoá học đi vào system design của các ứng dụng phổ biến. **Không phải đối tượng:** nhà nghiên cứu AI muốn viết paper, phát minh cái mới hoặc tối ưu ở mức tiên phong.
- **Chuẩn bị phỏng vấn (85:00):** hai cuốn sách của giảng viên có ích cho phỏng vấn: cuốn Machine Learning System Design cho vị trí thiên về search hay recommendation, cuốn Generative AI System Design cho vị trí GenAI. Giảng viên sẽ chia sẻ thêm tài nguyên ML coding. Khoá học không kèm sách hay membership khác.

### 7.7. Những câu hỏi khác

- **Nội dung cập nhật sau này có xem được không? (35:00, 36:40):** có. Lĩnh vực này thay đổi nhanh, nên tài liệu sẽ được cập nhật khi cần, và học viên vẫn có quyền truy cập sau khi khoá học kết thúc. Còn có khoá nâng cao tiếp theo hay không thì giảng viên nói còn quá sớm để trả lời.
- **Chứng chỉ (37:18):** sẽ cấp chứng nhận hoàn thành (proof of completion), có thể dùng cho LinkedIn.
- **Office hours cho cả 400 người (40:30, 91:00):** học viên gợi ý thêm một buổi office hours theo giờ Anh, và yêu cầu đăng câu hỏi trước. Giảng viên sẽ họp nội bộ, đặt thứ tự ưu tiên (câu hỏi đăng trước được ưu tiên, sau đó mới đến chat và giơ tay), có thể kéo dài quá một giờ hoặc thêm buổi.
- **Ghi chú và tóm tắt (68:30, 79:47):** giảng viên sẽ tìm lại tên một công cụ AI tự tạo ghi chú từ các cuộc họp, và cố gắng chia sẻ bản tóm tắt buổi học (học viên gợi ý dùng tính năng AI của Zoom).
- **Câu hỏi về quyền truy cập notebook sau khi cấp quyền GitHub:** đăng lên platform sau buổi học để được xử lý. Lớp quá đông nên câu hỏi sẽ được trả lời trên course platform.

Buổi học kết thúc quá giờ một chút (96:05). Giảng viên thừa nhận đầu buổi hơi lộn xộn với câu hỏi trong chat, và hứa sẽ có cơ chế ưu tiên để mọi câu hỏi đều được trả lời.

---

## 8. Khoá học có gì và không có gì

| Chủ đề | Trong khoá học | Ghi chú |
|---|---|---|
| Nội bộ của LLM, training, fine-tuning | Có, trong guided learning | Thực hành chỉ dùng model open-source có sẵn |
| Inference và tối ưu inference | Có | Nhất là sinh ảnh và video |
| RAG, agent, MCP | Có, cả lý thuyết lẫn project | Một project dùng LangChain |
| A2A | Chỉ trong guided learning | Cân nhắc thêm vào project sau |
| Evaluation (LLM, RAG) | Có một phần | |
| Scaling | Có trong guided learning | |
| Deployment, hạ tầng, observability | Không | Giảng viên sẽ chia sẻ tài nguyên |
| Bảo mật cho hệ thống AI | Không | Giảng viên sẽ chia sẻ tài nguyên |
| UI đẹp | Không | Project có sẵn khung UI tối thiểu |
| GPU, credit cloud | Không cấp | Dùng Google Colab hoặc gói miễn phí |
| Nộp bài, chấm điểm | Không | Project và capstone đều không bắt buộc |
| Chứng chỉ | Có | Chứng nhận hoàn thành |

---

## 9. Những điểm cần nhớ

- **Học bằng cách làm:** xem và đọc là chưa đủ. Hiểu thật sự đến từ việc tự xây, gặp lỗi và sửa lỗi.
- **Độ sâu vừa đủ:** khoá học nhắm vào điểm giữa math-heavy và shallow, đủ sâu để trở thành AI builder chứ không chỉ là AI user, và bỏ những chi tiết không dùng trong thực tế.
- **Trọng tâm là hệ thống:** biết có những thành phần nào và ghép chúng ra sao, không phải deployment hay hạ tầng.
- **Học cùng cộng đồng:** hỏi công khai, trả lời người khác, cộng tác. Đây là giá trị giảng viên đánh giá cao nhất.
- **Dùng AI thông minh:** tự làm trước, dùng AI để kiểm tra và tìm cách khác. Với capstone thì dùng AI thoải mái.
- **Capstone là một hành trình:** bắt đầu từ tuần 1, xây dần, ngày cuối chỉ là ngày demo. Sản phẩm có thể chỉ là ý tưởng hay một slide.

---

## 10. Tóm tắt nhanh

- **Buổi học:** buổi khai giảng khoá "Become an AI Engineer" (nhiều khả năng ngày thứ Bảy 4/10), không phải demo capstone như tên file. Bản ghi bị cắt mất phần Course Logistics, 6-Week Journey và gần hết phần demo portal.
- **Giảng viên:** Ali Aminian, từng làm ở Google Maps và Adobe Firefly, đồng tác giả hai cuốn sách về ML và GenAI system design, dạy trong chương trình mở rộng của Stanford. Khoá học làm cùng ByteByteGo.
- **Ba nguyên tắc:** Learn by Doing, Learn the Right Depth, Learn in a Community.
- **Cấu trúc:** 5 tuần học (LLM Foundations, RAGs, Agents, Thinking and Reasoning LLMs, Image and Video Generation), mỗi tuần có guided learning, một project template và buổi deep dive vào tuần sau. Cuối khoá là ngày demo capstone.
- **Cam kết:** 4–6 giờ mỗi tuần. Không bắt buộc tham gia live, nộp project hay làm capstone. Mọi buổi đều được ghi hình.
- **Chính sách:** tôn trọng nhau, được dùng AI (nhưng không nên để AI làm hộ project hằng tuần), hỏi ở kênh chat chung.
- **Kỹ thuật:** bắt đầu với GPT-2, sau đó là Llama và các model nhẹ khoảng 2 tỷ tham số, chạy bằng Ollama trên máy cá nhân hoặc Google Colab. Có LangChain, MCP. A2A chỉ có trong lý thuyết.
- **Ngoài phạm vi:** deployment, hạ tầng, observability, bảo mật. Giảng viên hứa chia sẻ tài nguyên.
- **Kết quả cuối khoá:** 5 prototype cộng capstone, kỹ năng prototyping, sự tự tin, và một cộng đồng hơn 400 người.

---

[Mục lục](README.md) · [Bài tiếp →](01-1-ly-thuyet-nen-tang-llm.md)
