# Mục lục khoá học AI Engineering

Học theo thứ tự từ trên xuống. Mỗi tuần có 2 bài:

- **Bài lý thuyết** (`NN-1-ly-thuyet-...`) giải thích khái niệm.
- **Bài project** (`NN-2-project-...`) code từng bước một ứng dụng dùng kiến thức của tuần đó.

Nên đọc lý thuyết trước rồi mới làm project.

Mọi bài học (file `.md`) nằm chung trong thư mục này. Đầu và cuối mỗi bài có link **Bài trước / Mục lục / Bài tiếp** để chuyển bài.

Tài liệu đi kèm từng bài nằm trong `tai-lieu/<tên bài>/`:

- `slides/` chứa ảnh slide và màn hình code cắt từ video, tên file ghi mốc thời gian trong video.
- `transcript.txt` / `transcript.json` là bản ghi lời giảng gốc (tiếng Anh) để tra cứu khi cần.

| Bước | Bài | Nội dung chính |
|---|---|---|
| 0 | [Cách học khoá này hiệu quả](00-gioi-thieu-khoa-hoc.md) | Nguyên tắc học, các chủ đề nối với nhau thế nào, tech stack, mẹo học |
| **Tuần 1** | | |
| 1.1 | [Lý thuyết: nền tảng LLM](01-1-ly-thuyet-nen-tang-llm.md) | Tokenization, Transformer, pre-training, SFT, RLHF, đánh giá LLM |
| 1.2 | [Project: LLM Playground](01-2-project-llm-playground.md) | Tokenization, từ linear layer đến GPT-2, logits và top-k, sinh văn bản với Hugging Face |
| **Tuần 2** | | |
| 2.1 | [Lý thuyết: fine-tuning, prompt engineering, RAG](02-1-ly-thuyet-finetune-prompt-rag.md) | LoRA/PEFT, few-shot, chain-of-thought, indexing, retrieval |
| 2.2 | [Project: chatbot hỗ trợ khách hàng bằng RAG](02-2-project-chatbot-rag.md) | FAISS, LangChain, Ollama, Gemma 3, Streamlit |
| **Tuần 3** | | |
| 3.1 | [Lý thuyết: agent](03-1-ly-thuyet-agent.md) | Workflow, tool calling, MCP, multi-step agent, multi-agent, A2A |
| 3.2 | [Project: agent hỏi đáp trên web](03-2-project-agent-hoi-web.md) | Tool calling, ReAct, LangGraph, web search kiểu Perplexity |
| **Tuần 4** | | |
| 4.1 | [Lý thuyết: reasoning model](04-1-ly-thuyet-reasoning-model.md) | Inference-time scaling, self-consistency, Tree of Thoughts, STaR, ORM/PRM |
| 4.2 | [Project: hệ thống deep research](04-2-project-deep-research.md) | Thực hành CoT, self-consistency, Tree of Thoughts, agent deep research với DeepSeek-R1 |
| **Tuần 5** | | |
| 5.1 | [Lý thuyết: sinh ảnh và video](05-1-ly-thuyet-sinh-anh-video.md) | VAE, GAN, diffusion, U-Net/DiT, text-to-image, text-to-video |
| 5.2 | [Project: agent sinh ảnh và video](05-2-project-agent-sinh-anh-video.md) | Stable Diffusion XL, text-to-video, agent chọn model phù hợp, giao diện Gradio |
| **Cuối khoá** | | |
| 6 | [Học từ 10 dự án capstone](06-demo-capstone.md) | Bài toán, kiến trúc, tech stack và bài học từ 10 dự án thực tế |
