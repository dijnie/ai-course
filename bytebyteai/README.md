# Mục lục khoá học AI Engineering

Học lần lượt từ Bài 1 đến Bài 12. Các bài khái niệm nền tảng và bài thực hành dựng ứng dụng được xen kẽ theo đúng trình tự kiến thức.

Mọi bài học (file `.md`) nằm chung trong thư mục này. Đầu và cuối mỗi bài đều có thanh điều hướng **Bài trước / Mục lục / Bài tiếp**.

Tài liệu đi kèm từng bài nằm trong `tai-lieu/<tên-bài>/`:

- `slides/` chứa ảnh minh hoạ và màn hình thực hành đi kèm bài học.
- `transcript.txt` / `transcript.json` là bản ghi lời giảng gốc (tiếng Anh) để tra cứu khi cần.
- `project/` (bài 03, 05, 07) chứa tài nguyên gốc của project do giảng viên phát hành: notebook đề bài, notebook lời giải chính thức (`*_solution.ipynb`, có ở Project 1 và 2), file `environment.yml`, dữ liệu và code mẫu.

Nguồn của `project/`: bản sao repo project của khoá tại [prasadt1/ai-eng-projects-bytebyteai-cohort](https://github.com/prasadt1/ai-eng-projects-bytebyteai-cohort), lấy ở commit `76df46f` (commit cuối của giảng viên). Lời giải riêng mà chủ repo thêm sau đó không được đưa vào. Repo này mới có Project 1–3; Project 4 (bài 09) và Project 5 (bài 11) chưa có.

| Bài | Chủ đề | Nội dung chính |
|---|---|---|
| 01 | [Lộ trình và cách học AI Engineering hiệu quả](01-lo-trinh-hoc-ai-engineering.md) | Bản đồ kiến thức AI Engineer, liên kết giữa các chủ đề, tech stack và cách học |
| 02 | [Nền tảng LLM — từ dữ liệu Internet đến chatbot](02-nen-tang-llm-tu-du-lieu-den-chatbot.md) | Thu thập dữ liệu, Tokenization, Transformer, pre-training, SFT, RLHF và đánh giá LLM |
| 03 | [Tự dựng LLM Playground — từ tokenizer đến GPT-2](03-tu-dung-llm-playground-voi-gpt2.md) | Tự cài đặt tokenizer, linear layer, khám phá bên trong GPT-2, logits/top-k và sinh văn bản |
| 04 | [Tùy biến LLM với Fine-tuning, Prompt Engineering và RAG](04-fine-tuning-prompt-engineering-va-rag.md) | LoRA/PEFT, few-shot, Chain-of-Thought, document parsing, chunking, indexing và retrieval |
| 05 | [Tự xây chatbot chăm sóc khách hàng bằng RAG](05-xay-dung-chatbot-cham-soc-khach-hang-rag.md) | Xây dựng ứng dụng RAG hoàn chỉnh với FAISS, LangChain, Ollama (Gemma 3) và Streamlit |
| 06 | [Hiểu và xây dựng AI Agent — từ workflow, tool calling, MCP đến multi-agent](06-ai-agent-workflow-tool-calling-va-mcp.md) | Các mẫu workflow, function/tool calling, giao thức MCP, ReAct, multi-step agent và A2A |
| 07 | [Xây dựng Agent tìm kiếm và hỏi đáp trên web](07-xay-dung-agent-tim-kiem-va-hoi-dap-web.md) | Tự viết vòng lặp tool calling, tích hợp MCP, LangChain/LangGraph và web search kiểu Perplexity |
| 08 | [Reasoning Model — Inference-time Scaling, huấn luyện suy luận và Deep Research](08-reasoning-model-va-inference-time-scaling.md) | CoT, Self-consistency, Tree of Thoughts, STaR, ORM/PRM và kiến trúc Deep Research |
| 09 | [Xây dựng hệ thống Deep Research — từ Chain-of-Thought đến agent biết suy luận](09-xay-dung-he-thong-deep-research.md) | Cài đặt CoT, Self-consistency, Sequential Revision, Tree of Thoughts và DeepSeek-R1 + web search |
| 10 | [Sinh ảnh và video bằng AI — từ VAE, GAN, Diffusion đến Text-to-Image và Text-to-Video](10-mo-hinh-sinh-anh-va-video-diffusion-dit.md) | Bốn họ mô hình sinh ảnh, huấn luyện & sampling Diffusion, kiến trúc U-Net/DiT và sinh video |
| 11 | [Xây dựng agent đa phương thức sinh ảnh và video](11-xay-dung-agent-da-phuong-thuc-sinh-anh-video.md) | Stable Diffusion XL, Text-to-Video, LLM Router tự chọn công cụ và giao diện Gradio |
| 12 | [Phân tích 10 dự án AI thực tế — bài toán, kiến trúc và bài học kinh nghiệm](12-phan-tich-10-du-an-ai-thuc-te.md) | Phân tích thiết kế hệ thống, lựa chọn tech stack, cách gỡ vướng mắc và kết quả từ 10 dự án thực tế |
