# 🤖 AI PDF Q&A Assistant

> A professional, dark-themed AI-powered document intelligence platform built with **Streamlit** and **Anthropic Claude**.  
> Upload PDFs, ask questions in plain English, and get accurate AI-generated answers — all from an elegant SaaS-style dashboard.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **PDF Upload** | Upload one or multiple PDF files at once |
| 🔍 **Text Extraction** | Automatic text extraction via `pdfplumber` or `PyPDF2` |
| 🧩 **Smart Chunking** | Overlapping text chunks for accurate context retrieval |
| 💬 **AI Chat Q&A** | Conversational Q&A powered by Claude (`claude-sonnet-4`) |
| 📊 **Analytics Dashboard** | Word frequency charts, keyword clouds, document statistics |
| 🧠 **AI Summary** | One-click intelligent document summary |
| 📥 **Export** | Download full chat history as a `.txt` file |
| 🎨 **Dark UI** | Glassmorphism cards, gradient accents, smooth hover effects |
| 🔒 **Private** | All processing is session-local — nothing is stored |

---

## 🖼️ App Preview

```
┌─────────────────────────────────────────────────────────┐
│  🤖  AI PDF Assistant          [Sidebar Navigation]     │
│  ─────────────────────────────────────────────────────  │
│  📄 Upload & Process  │  💬 Q&A Chat  │  📊 Analytics   │
│  ─────────────────────────────────────────────────────  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │ 12 Pages │ │ 4,321 Wds│ │ 54 Chunks│ │ 18 min   │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘   │
│                                                         │
│  🧑 What is supervised learning?                        │
│  🤖 Supervised learning is a machine learning approach… │
└─────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **UI Framework** | [Streamlit](https://streamlit.io) |
| **AI Engine** | [Anthropic Claude](https://anthropic.com) (`claude-sonnet-4`) |
| **PDF Parsing** | [pdfplumber](https://github.com/jsvine/pdfplumber) · [PyPDF2](https://pypdf2.readthedocs.io) |
| **Charts** | [Plotly](https://plotly.com/python/) |
| **Language** | Python 3.10+ |

---

## 📁 Project Structure

```
ai_pdf_qa/
│
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md               # This file
│
└── .env  (optional)        # Store ANTHROPIC_API_KEY here
```

---

## 🚀 Quick Start

### 1. Clone / Download the Project

```bash
git clone https://github.com/your-username/ai-pdf-qa-assistant.git
cd ai-pdf-qa-assistant
```

### 2. Create a Virtual Environment (recommended)

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Your Anthropic API Key

**Option A — Enter in the app sidebar (easiest)**  
Just paste your key into the sidebar input when the app launches.

**Option B — Environment variable**

```bash
export ANTHROPIC_API_KEY="sk-ant-..."   # macOS/Linux
set ANTHROPIC_API_KEY=sk-ant-...        # Windows CMD
```

**Option C — `.env` file**

```
# .env
ANTHROPIC_API_KEY=sk-ant-...
```

Then add this near the top of `app.py`:
```python
from dotenv import load_dotenv
load_dotenv()
```

> 🔑 Get your API key at [console.anthropic.com](https://console.anthropic.com)

### 5. Run the App

```bash
streamlit run app.py
```

The app opens automatically at `http://localhost:8501`.

---

## 📖 Usage Guide

### Step 1 — Upload & Process
1. Go to **📄 Upload & Process** in the sidebar.
2. Drop one or more PDF files into the upload zone.
3. Click **⚡ Process Documents**.
4. View KPI cards (pages, words, chunks, reading time) and the AI-generated summary.

### Step 2 — Ask Questions
1. Switch to **💬 Q&A Chat**.
2. Click a suggestion button or type your own question.
3. Click **🚀 Ask AI** and get an answer grounded in your document.
4. Continue the conversation — full history is shown above.
5. **Export** your conversation with one click.

### Step 3 — Explore Analytics
1. Go to **📊 Analytics**.
2. View the keyword frequency bar chart, radar profile, and donut chart.
3. Browse the top keyword chips and the full document info table.

---

## ⚙️ Configuration Options

Inside `app.py` you can tweak:

| Variable | Location | Purpose |
|----------|----------|---------|
| `chunk_size` | `chunk_text()` | Words per chunk (default `800`) |
| `overlap` | `chunk_text()` | Overlap between chunks (default `100`) |
| `top_k` | `find_relevant_chunks()` | Chunks sent to AI (default `5`) |
| `max_tokens` | `ask_claude()` | Max answer length (default `1024`) |
| `model` | `ask_claude()` | Claude model string |

---

## 🔧 Troubleshooting

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError: pdfplumber` | `pip install pdfplumber` |
| `ModuleNotFoundError: anthropic` | `pip install anthropic` |
| `ModuleNotFoundError: plotly` | `pip install plotly` |
| API key error | Verify key at [console.anthropic.com](https://console.anthropic.com) |
| Scanned PDF returns no text | Use OCR pre-processing (e.g. `pytesseract`) before uploading |
| App won't start | Ensure Python ≥ 3.10 and Streamlit ≥ 1.35 |

---

## 🗺️ Architecture Flow

```
User Uploads PDF
      │
      ▼
PDF Text Extraction  (pdfplumber / PyPDF2)
      │
      ▼
Text Chunking + Overlap  (chunk_text)
      │
      ▼
Keyword-Overlap Retrieval  (find_relevant_chunks)
      │
      ▼
Context Assembly  (top-K chunks → prompt)
      │
      ▼
Claude AI Answer  (claude-sonnet-4 via Anthropic API)
      │
      ▼
Chat UI Render  (Streamlit + custom CSS)
```

---

## 🔮 Roadmap / Optional Enhancements

- [ ] **FAISS / ChromaDB** vector search for semantic retrieval
- [ ] **sentence-transformers** embeddings
- [ ] **Multi-PDF comparison** mode
- [ ] **OCR support** for scanned PDFs (pytesseract)
- [ ] **Voice input** via browser microphone API
- [ ] **PDF highlighting** — show answer location in document
- [ ] **AI-generated notes** export (Markdown / DOCX)
- [ ] **Multi-language** document support
- [ ] **Docker** containerisation

---

## 🤝 Contributing

Pull requests and issues are welcome!

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Commit your changes: `git commit -m "feat: add my feature"`
4. Push and open a Pull Request

---

## 📜 License

MIT License — free to use, modify, and distribute.

---

## 🙏 Acknowledgements

- [Streamlit](https://streamlit.io) — rapid Python web apps  
- [Anthropic](https://anthropic.com) — Claude AI API  
- [pdfplumber](https://github.com/jsvine/pdfplumber) — PDF text extraction  
- [Plotly](https://plotly.com) — interactive visualisations  

---

<p align="center">
  Built with ❤️ using Python · Streamlit · Claude AI
</p>
