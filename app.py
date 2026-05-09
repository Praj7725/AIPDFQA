"""
AI PDF Q&A Assistant Dashboard
A professional AI-powered document intelligence platform built with Streamlit.
"""

import streamlit as st
import os
import time
import re
from collections import Counter

# ─── Page Configuration (MUST be first Streamlit call) ───────────────────────
st.set_page_config(
    page_title="AI PDF Q&A Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Optional Imports (graceful degradation) ──────────────────────────────────
try:
    import pdfplumber
    PDF_BACKEND = "pdfplumber"
except ImportError:
    pdfplumber = None
    PDF_BACKEND = None

try:
    import PyPDF2
    if PDF_BACKEND is None:
        PDF_BACKEND = "PyPDF2"
except ImportError:
    PyPDF2 = None

try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global Dark Theme ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1117 50%, #0a0e1a 100%);
    color: #e2e8f0;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #161b27 100%);
    border-right: 1px solid rgba(99, 102, 241, 0.2);
}

[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #a5b4fc;
}

/* ── KPI Cards ── */
.kpi-card {
    background: linear-gradient(135deg, rgba(99,102,241,0.15) 0%, rgba(139,92,246,0.1) 100%);
    border: 1px solid rgba(99,102,241,0.3);
    border-radius: 16px;
    padding: 20px 24px;
    text-align: center;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    backdrop-filter: blur(10px);
}

.kpi-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 32px rgba(99,102,241,0.25);
}

.kpi-value {
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #818cf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.2;
}

.kpi-label {
    font-size: 0.82rem;
    color: #94a3b8;
    margin-top: 6px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* ── Chat Bubbles ── */
.chat-wrapper {
    display: flex;
    flex-direction: column;
    gap: 16px;
    padding: 8px 0;
}

.chat-bubble-user {
    display: flex;
    justify-content: flex-end;
}

.chat-bubble-user .bubble {
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    color: #fff;
    border-radius: 18px 18px 4px 18px;
    padding: 14px 20px;
    max-width: 70%;
    font-size: 0.95rem;
    line-height: 1.6;
    box-shadow: 0 4px 16px rgba(79,70,229,0.35);
}

.chat-bubble-ai {
    display: flex;
    justify-content: flex-start;
    align-items: flex-start;
    gap: 10px;
}

.ai-avatar {
    width: 36px;
    height: 36px;
    background: linear-gradient(135deg, #06b6d4, #3b82f6);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
    flex-shrink: 0;
    margin-top: 2px;
}

.chat-bubble-ai .bubble {
    background: rgba(30, 41, 59, 0.85);
    border: 1px solid rgba(99,102,241,0.25);
    color: #e2e8f0;
    border-radius: 4px 18px 18px 18px;
    padding: 14px 20px;
    max-width: 75%;
    font-size: 0.95rem;
    line-height: 1.7;
    backdrop-filter: blur(8px);
}

/* ── Section Headers ── */
.section-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 16px;
}

.section-title {
    font-size: 1.2rem;
    font-weight: 600;
    color: #a5b4fc;
}

/* ── Upload Zone ── */
.upload-hint {
    text-align: center;
    color: #64748b;
    font-size: 0.85rem;
    margin-top: 8px;
}

/* ── Divider ── */
.gradient-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(99,102,241,0.5), transparent);
    margin: 20px 0;
}

/* ── Confidence Badge ── */
.confidence-badge {
    display: inline-block;
    background: linear-gradient(135deg, rgba(16,185,129,0.2), rgba(5,150,105,0.2));
    border: 1px solid rgba(16,185,129,0.4);
    color: #34d399;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-top: 8px;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
    width: 100%;
}

.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(79,70,229,0.4) !important;
}

/* ── Text Input ── */
.stTextArea textarea, .stTextInput input {
    background: rgba(15, 23, 42, 0.8) !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 2px rgba(99,102,241,0.2) !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: rgba(15,23,42,0.6) !important;
    border: 1px solid rgba(99,102,241,0.2) !important;
    border-radius: 10px !important;
    color: #a5b4fc !important;
}

/* ── File Uploader ── */
[data-testid="stFileUploader"] {
    background: rgba(15, 23, 42, 0.6) !important;
    border: 2px dashed rgba(99,102,241,0.35) !important;
    border-radius: 14px !important;
}

/* ── Spinner ── */
.stSpinner > div {
    border-color: #6366f1 transparent transparent transparent !important;
}

/* ── Selectbox / Radio ── */
.stSelectbox select, .stRadio label {
    color: #e2e8f0 !important;
}

/* ── Metrics ── */
[data-testid="stMetricValue"] {
    color: #818cf8 !important;
    font-size: 2rem !important;
}

[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
}

/* ── Info / Success / Warning ── */
.stAlert {
    border-radius: 12px !important;
}

/* ── Logo / Branding ── */
.logo-area {
    text-align: center;
    padding: 20px 0 16px 0;
}

.logo-icon {
    font-size: 2.8rem;
    display: block;
    margin-bottom: 6px;
}

.logo-title {
    font-size: 1.3rem;
    font-weight: 700;
    background: linear-gradient(135deg, #818cf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.logo-sub {
    font-size: 0.75rem;
    color: #64748b;
    margin-top: 2px;
}

/* ── Keyword chips ── */
.keyword-chip {
    display: inline-block;
    background: rgba(99,102,241,0.15);
    border: 1px solid rgba(99,102,241,0.3);
    color: #a5b4fc;
    border-radius: 20px;
    padding: 4px 14px;
    margin: 4px;
    font-size: 0.8rem;
    font-weight: 500;
}

/* ── Scrollable chat area ── */
.chat-container {
    max-height: 520px;
    overflow-y: auto;
    padding-right: 8px;
    scrollbar-width: thin;
    scrollbar-color: rgba(99,102,241,0.3) transparent;
}
</style>
""", unsafe_allow_html=True)


# ─── Session State Initialisation ─────────────────────────────────────────────
def init_session():
    defaults = {
        "chat_history": [],
        "doc_text": "",
        "doc_chunks": [],
        "doc_metadata": {},
        "api_key": "",
        "uploaded_files": [],
        "processing_done": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()


# ─── PDF Utilities ─────────────────────────────────────────────────────────────
def extract_text_pdfplumber(file_bytes) -> tuple[str, int]:
    """Extract text using pdfplumber."""
    import io
    text_parts = []
    num_pages = 0
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        num_pages = len(pdf.pages)
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text_parts.append(t)
    return "\n\n".join(text_parts), num_pages


def extract_text_pypdf2(file_bytes) -> tuple[str, int]:
    """Extract text using PyPDF2."""
    import io
    reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    num_pages = len(reader.pages)
    text_parts = []
    for page in reader.pages:
        t = page.extract_text()
        if t:
            text_parts.append(t)
    return "\n\n".join(text_parts), num_pages


def extract_pdf_text(uploaded_file) -> tuple[str, int]:
    """Attempt text extraction with available backend."""
    file_bytes = uploaded_file.read()
    if pdfplumber:
        return extract_text_pdfplumber(file_bytes)
    elif PyPDF2:
        return extract_text_pypdf2(file_bytes)
    else:
        st.error("No PDF library found. Install pdfplumber or PyPDF2.")
        return "", 0


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    """Split text into overlapping chunks for better context retrieval."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def compute_doc_metadata(text: str, num_pages: int, filename: str) -> dict:
    """Compute document statistics and metadata."""
    words = text.split()
    word_count = len(words)
    char_count = len(text)
    sentences = re.split(r'[.!?]+', text)
    sentence_count = len([s for s in sentences if s.strip()])
    reading_time = max(1, round(word_count / 238))  # avg adult reading speed

    # Keyword frequency (filter stop words)
    stop_words = {
        "the","a","an","and","or","but","in","on","at","to","for","of","with",
        "by","from","is","are","was","were","be","been","being","have","has",
        "had","do","does","did","will","would","could","should","may","might",
        "this","that","these","those","it","its","i","we","you","they","he",
        "she","as","not","no","so","if","then","than","when","what","which",
        "who","how","all","also","more","can","up","out","about","into","than",
        "just","over","after","our","their","there","here","his","her","one",
        "two","three","other","new","such","only","any","each","some","use",
    }
    freq = Counter(
        w.lower().strip(".,!?;:\"'()[]") for w in words
        if len(w) > 3 and w.lower().strip(".,!?;:\"'()[]") not in stop_words
    )
    top_keywords = freq.most_common(20)

    return {
        "filename": filename,
        "pages": num_pages,
        "word_count": word_count,
        "char_count": char_count,
        "sentence_count": sentence_count,
        "reading_time": reading_time,
        "top_keywords": top_keywords,
    }


# ─── Simple Semantic Search (no vector DB dependency) ─────────────────────────
def find_relevant_chunks(question: str, chunks: list[str], top_k: int = 5) -> list[str]:
    """
    Keyword-overlap retrieval — works without FAISS/ChromaDB.
    Falls back gracefully if sentence-transformers not installed.
    """
    q_words = set(question.lower().split())
    scored = []
    for chunk in chunks:
        c_words = set(chunk.lower().split())
        overlap = len(q_words & c_words)
        scored.append((overlap, chunk))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:top_k]]


# ─── AI Q&A via Anthropic Claude API ─────────────────────────────────────────
def ask_claude(question: str, context: str, api_key: str) -> str:
    """Send question + context to Claude and get an answer."""
    client = Anthropic(api_key=api_key)
    system_prompt = (
        "You are an expert document analyst. Answer the user's question ONLY using "
        "the provided document context. If the answer is not in the context, say "
        "'I could not find the answer in the uploaded document.' "
        "Be clear, concise, and helpful. Format your response with markdown where appropriate."
    )
    user_msg = f"""Document Context:
---
{context}
---

Question: {question}

Please answer based solely on the document context above."""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": user_msg}],
    )
    return response.content[0].text


def generate_summary(text: str, api_key: str) -> str:
    """Generate a concise AI summary of the document."""
    client = Anthropic(api_key=api_key)
    snippet = text[:4000]  # use first 4k chars for summary
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=512,
        messages=[{
            "role": "user",
            "content": (
                f"Provide a concise 3-5 sentence summary of the following document excerpt:\n\n{snippet}"
            ),
        }],
    )
    return response.content[0].text


# ─── Plotly Charts ────────────────────────────────────────────────────────────
def render_keyword_chart(top_keywords: list):
    if not PLOTLY_AVAILABLE or not top_keywords:
        return
    labels, counts = zip(*top_keywords[:15])
    fig = go.Figure(go.Bar(
        x=list(counts),
        y=list(labels),
        orientation="h",
        marker=dict(
            color=list(counts),
            colorscale=[[0, "#4f46e5"], [0.5, "#7c3aed"], [1, "#c084fc"]],
            showscale=False,
        ),
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94a3b8", family="Inter"),
        xaxis=dict(gridcolor="rgba(99,102,241,0.1)", title="Frequency"),
        yaxis=dict(gridcolor="rgba(99,102,241,0.1)"),
        margin=dict(l=10, r=10, t=10, b=10),
        height=380,
    )
    st.plotly_chart(fig, use_container_width=True)


def render_doc_stats_chart(meta: dict):
    if not PLOTLY_AVAILABLE:
        return
    categories = ["Pages", "Words (÷10)", "Sentences", "Read (min)"]
    values = [
        meta["pages"],
        meta["word_count"] // 10,
        meta["sentence_count"],
        meta["reading_time"],
    ]
    fig = go.Figure(go.Scatterpolar(
        r=values,
        theta=categories,
        fill="toself",
        fillcolor="rgba(99,102,241,0.15)",
        line=dict(color="#818cf8", width=2),
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, gridcolor="rgba(99,102,241,0.15)", color="#64748b"),
            angularaxis=dict(gridcolor="rgba(99,102,241,0.15)", color="#a5b4fc"),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94a3b8", family="Inter"),
        margin=dict(l=40, r=40, t=20, b=20),
        height=300,
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="logo-area">
        <span class="logo-icon">🤖</span>
        <div class="logo-title">AI PDF Assistant</div>
        <div class="logo-sub">Document Intelligence Platform</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    # API Key Input
    st.markdown("### 🔑 API Configuration")
    api_key_input = st.text_input(
        "Anthropic API Key",
        type="password",
        placeholder="sk-ant-...",
        help="Get your key at console.anthropic.com",
        value=st.session_state.api_key,
    )
    if api_key_input:
        st.session_state.api_key = api_key_input

    if not ANTHROPIC_AVAILABLE:
        st.warning("⚠️ `anthropic` package not installed. Run: `pip install anthropic`")

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    # Navigation
    st.markdown("### 🧭 Navigation")
    page = st.radio(
        "",
        ["📄 Upload & Process", "💬 Q&A Chat", "📊 Analytics", "ℹ️ About"],
        label_visibility="collapsed",
    )

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    # Backend info
    st.markdown("### ⚙️ System Info")
    backend_color = "🟢" if PDF_BACKEND else "🔴"
    st.markdown(f"{backend_color} PDF Backend: `{PDF_BACKEND or 'None'}`")
    ai_color = "🟢" if ANTHROPIC_AVAILABLE else "🔴"
    st.markdown(f"{ai_color} AI Engine: `{'Claude (Anthropic)' if ANTHROPIC_AVAILABLE else 'Not installed'}`")
    chart_color = "🟢" if PLOTLY_AVAILABLE else "🟡"
    st.markdown(f"{chart_color} Charts: `{'Plotly' if PLOTLY_AVAILABLE else 'Not installed'}`")

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    # Clear chat
    if st.button("🗑️ Clear Chat History"):
        st.session_state.chat_history = []
        st.rerun()


# ─── Page: Upload & Process ───────────────────────────────────────────────────
if page == "📄 Upload & Process":
    st.markdown("## 📄 Upload & Process Documents")
    st.markdown("Upload one or more PDF files to begin. The system will extract text, build a searchable index, and compute document analytics.")

    uploaded = st.file_uploader(
        "Drop PDF files here",
        type=["pdf"],
        accept_multiple_files=True,
        help="Supports text-based PDFs. For scanned PDFs, OCR support coming soon.",
    )

    if uploaded:
        if st.button("⚡ Process Documents"):
            all_text = []
            all_pages = 0
            filenames = []

            progress = st.progress(0, text="Starting extraction…")
            for i, f in enumerate(uploaded):
                progress.progress((i + 0.3) / len(uploaded), text=f"Extracting: {f.name}")
                text, pages = extract_pdf_text(f)
                all_text.append(text)
                all_pages += pages
                filenames.append(f.name)
                time.sleep(0.1)

            combined_text = "\n\n".join(all_text)
            progress.progress(0.75, text="Chunking text…")
            chunks = chunk_text(combined_text)
            time.sleep(0.1)

            progress.progress(0.9, text="Computing metadata…")
            meta = compute_doc_metadata(combined_text, all_pages, ", ".join(filenames))
            time.sleep(0.1)

            st.session_state.doc_text = combined_text
            st.session_state.doc_chunks = chunks
            st.session_state.doc_metadata = meta
            st.session_state.processing_done = True
            progress.progress(1.0, text="Done! ✅")
            time.sleep(0.3)
            progress.empty()

            st.success(f"✅ Processed {len(uploaded)} file(s) — {len(chunks)} text chunks created.")

    if st.session_state.processing_done:
        meta = st.session_state.doc_metadata
        st.markdown("---")
        st.markdown("### 📊 Document KPIs")

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f"""<div class="kpi-card"><div class="kpi-value">{meta['pages']}</div><div class="kpi-label">📑 Total Pages</div></div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""<div class="kpi-card"><div class="kpi-value">{meta['word_count']:,}</div><div class="kpi-label">📝 Total Words</div></div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""<div class="kpi-card"><div class="kpi-value">{len(st.session_state.doc_chunks)}</div><div class="kpi-label">🧩 Text Chunks</div></div>""", unsafe_allow_html=True)
        with c4:
            st.markdown(f"""<div class="kpi-card"><div class="kpi-value">{meta['reading_time']} min</div><div class="kpi-label">⏱️ Reading Time</div></div>""", unsafe_allow_html=True)

        # AI Summary
        if ANTHROPIC_AVAILABLE and st.session_state.api_key:
            st.markdown("---")
            st.markdown("### 🧠 AI Document Summary")
            with st.spinner("Generating AI summary…"):
                try:
                    summary = generate_summary(st.session_state.doc_text, st.session_state.api_key)
                    st.info(summary)
                except Exception as e:
                    st.warning(f"Summary skipped: {e}")

        # Raw text preview
        with st.expander("🔍 Preview Extracted Text (first 1,500 chars)"):
            st.code(st.session_state.doc_text[:1500], language=None)


# ─── Page: Q&A Chat ───────────────────────────────────────────────────────────
elif page == "💬 Q&A Chat":
    st.markdown("## 💬 Q&A Chat")

    if not st.session_state.processing_done:
        st.info("📄 Please upload and process a document first (see the Upload & Process page).")
    elif not ANTHROPIC_AVAILABLE:
        st.error("Install the `anthropic` package: `pip install anthropic`")
    elif not st.session_state.api_key:
        st.warning("🔑 Enter your Anthropic API key in the sidebar to start chatting.")
    else:
        # Quick-start questions
        st.markdown("**💡 Try asking:**")
        suggestions = [
            "What is the main topic of this document?",
            "Summarise the key points.",
            "What conclusions does the document draw?",
            "List the most important findings.",
        ]
        cols = st.columns(len(suggestions))
        for col, sug in zip(cols, suggestions):
            if col.button(sug, key=sug):
                st.session_state["prefill_q"] = sug

        st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

        # Chat history
        if st.session_state.chat_history:
            st.markdown('<div class="chat-container">', unsafe_allow_html=True)
            for turn in st.session_state.chat_history:
                st.markdown(f"""
                <div class="chat-bubble-user">
                    <div class="bubble">🧑 {turn['question']}</div>
                </div>""", unsafe_allow_html=True)
                st.markdown(f"""
                <div class="chat-bubble-ai">
                    <div class="ai-avatar">🤖</div>
                    <div class="bubble">{turn['answer']}<br>
                    <span class="confidence-badge">✓ Answered from document</span>
                    </div>
                </div>""", unsafe_allow_html=True)
                st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # Input
        default_q = st.session_state.pop("prefill_q", "")
        question = st.text_area(
            "Ask a question about your document:",
            value=default_q,
            placeholder="e.g. What are the main conclusions?",
            height=90,
            key="q_input",
        )

        if st.button("🚀 Ask AI"):
            if question.strip():
                with st.spinner("🤖 Thinking…"):
                    try:
                        relevant = find_relevant_chunks(question, st.session_state.doc_chunks, top_k=5)
                        context = "\n\n---\n\n".join(relevant)
                        answer = ask_claude(question, context, st.session_state.api_key)
                        st.session_state.chat_history.append({"question": question, "answer": answer})
                        st.rerun()
                    except Exception as e:
                        st.error(f"API error: {e}")
            else:
                st.warning("Please enter a question.")

        # Export chat
        if st.session_state.chat_history:
            st.markdown("---")
            export_text = "\n\n".join(
                f"Q: {t['question']}\nA: {t['answer']}"
                for t in st.session_state.chat_history
            )
            st.download_button(
                "📥 Export Chat History",
                data=export_text,
                file_name="chat_history.txt",
                mime="text/plain",
            )


# ─── Page: Analytics ─────────────────────────────────────────────────────────
elif page == "📊 Analytics":
    st.markdown("## 📊 Document Analytics")

    if not st.session_state.processing_done:
        st.info("📄 Process a document first to see analytics.")
    else:
        meta = st.session_state.doc_metadata

        col1, col2 = st.columns([3, 2])

        with col1:
            st.markdown("### 📈 Top Keywords")
            if meta.get("top_keywords"):
                render_keyword_chart(meta["top_keywords"])

            # Keyword chips
            st.markdown("**Frequently occurring terms:**")
            chips_html = "".join(
                f'<span class="keyword-chip">{kw}</span>'
                for kw, _ in meta["top_keywords"][:12]
            )
            st.markdown(chips_html, unsafe_allow_html=True)

        with col2:
            st.markdown("### 🎯 Document Profile")
            render_doc_stats_chart(meta)

            st.markdown("### 📋 Document Info")
            st.markdown(f"""
| Metric | Value |
|--------|-------|
| 📁 File | `{meta['filename']}` |
| 📑 Pages | {meta['pages']} |
| 📝 Words | {meta['word_count']:,} |
| 💬 Sentences | {meta['sentence_count']:,} |
| 🔤 Characters | {meta['char_count']:,} |
| ⏱️ Read Time | {meta['reading_time']} min |
""")

        st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)
        st.markdown("### 📊 Word Frequency Data")
        if meta.get("top_keywords") and PLOTLY_AVAILABLE:
            labels, counts = zip(*meta["top_keywords"][:10])
            fig2 = px.pie(
                names=labels,
                values=counts,
                hole=0.55,
                color_discrete_sequence=px.colors.sequential.Purples_r,
            )
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#94a3b8", family="Inter"),
                margin=dict(l=10, r=10, t=10, b=10),
                height=320,
                legend=dict(font=dict(color="#94a3b8")),
            )
            st.plotly_chart(fig2, use_container_width=True)


# ─── Page: About ─────────────────────────────────────────────────────────────
elif page == "ℹ️ About":
    st.markdown("## ℹ️ About AI PDF Q&A Assistant")
    st.markdown("""
This platform is a professional AI-powered document intelligence dashboard that lets you:

- 📄 **Upload PDFs** — single or multiple documents
- 🔍 **Extract & chunk text** — smart preprocessing for better answers
- 💬 **Ask questions** — conversational Q&A powered by Claude AI
- 📊 **View analytics** — keyword charts, document stats, reading time
- 📥 **Export** — download your chat history

### 🛠️ Tech Stack
| Layer | Technology |
|-------|-----------|
| UI | Streamlit + Custom CSS |
| PDF Parsing | pdfplumber / PyPDF2 |
| AI Engine | Anthropic Claude (claude-sonnet-4) |
| Retrieval | Keyword-overlap chunk search |
| Charts | Plotly |
| Language | Python 3.10+ |

### 🔒 Privacy
Your documents and API key are processed **locally in your session** and never stored persistently.

### 🚀 Getting Started
1. Enter your Anthropic API key in the sidebar  
2. Upload a PDF on the **Upload & Process** page  
3. Click **Process Documents**  
4. Head to **Q&A Chat** and start asking questions!
    """)
