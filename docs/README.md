# Mục lục khoá học AI Engineering

Học theo thứ tự từ trên xuống. Mỗi tuần có 2 bài:

- **Bài lý thuyết** (`NN-1-ly-thuyet-...`) giải thích khái niệm.
- **Bài project** (`NN-2-project-...`) code từng bước một ứng dụng dùng kiến thức của tuần đó.

Nên đọc lý thuyết trước rồi mới làm project.

Mỗi thư mục gồm:

- `bai-hoc.md` là bài hướng dẫn tiếng Việt. Mở file này để học.
- `slides/` chứa ảnh slide và màn hình code cắt từ video, tên file ghi mốc thời gian trong video.
- `transcript.txt` là lời giảng tiếng Anh do máy tự phiên âm nên có chỗ sai. `transcript.json` là bản có mốc thời gian.

| Bước | Bài | Nội dung chính |
|---|---|---|
| 0 | [Giới thiệu khoá học](00-gioi-thieu-khoa-hoc/bai-hoc.md) | Cách khoá học vận hành, lịch học, mẹo học tốt |
| **Tuần 1** | | |
| 1.1 | [Lý thuyết: nền tảng LLM](01-1-ly-thuyet-nen-tang-llm/bai-hoc.md) | Tokenization, Transformer, pre-training, SFT, RLHF, đánh giá LLM |
| 1.2 | [Project: LLM Playground](01-2-project-llm-playground/bai-hoc.md) | Tokenization, từ linear layer đến GPT-2, logits và top-k, sinh văn bản với Hugging Face |
| **Tuần 2** | | |
| 2.1 | [Lý thuyết: fine-tuning, prompt engineering, RAG](02-1-ly-thuyet-finetune-prompt-rag/bai-hoc.md) | LoRA/PEFT, few-shot, chain-of-thought, indexing, retrieval |
| 2.2 | [Project: chatbot hỗ trợ khách hàng bằng RAG](02-2-project-chatbot-rag/bai-hoc.md) | FAISS, LangChain, Ollama, Gemma 3, Streamlit |
| **Tuần 3** | | |
| 3.1 | [Lý thuyết: agent](03-1-ly-thuyet-agent/bai-hoc.md) | Workflow, tool calling, MCP, multi-step agent, multi-agent, A2A |
| 3.2 | [Project: agent hỏi đáp trên web](03-2-project-agent-hoi-web/bai-hoc.md) | Tool calling, ReAct, LangGraph, web search kiểu Perplexity |
| **Tuần 4** | | |
| 4.1 | [Lý thuyết: reasoning model](04-1-ly-thuyet-reasoning-model/bai-hoc.md) | Inference-time scaling, self-consistency, Tree of Thoughts, STaR, ORM/PRM |
| 4.2 | [Project: hệ thống deep research](04-2-project-deep-research/bai-hoc.md) | Thực hành CoT, self-consistency, Tree of Thoughts, agent deep research với DeepSeek-R1 |
| **Tuần 5** | | |
| 5.1 | [Lý thuyết: sinh ảnh và video](05-1-ly-thuyet-sinh-anh-video/bai-hoc.md) | VAE, GAN, diffusion, U-Net/DiT, text-to-image, text-to-video |
| 5.2 | [Project: agent sinh ảnh và video](05-2-project-agent-sinh-anh-video/bai-hoc.md) | Stable Diffusion XL, text-to-video, agent chọn model phù hợp, giao diện Gradio |
| **Cuối khoá** | | |
| 6 | [Demo capstone](06-demo-capstone/bai-hoc.md) | 10 dự án cuối khoá của học viên, để lấy ý tưởng |
