# EduScribe AI 🧠
### Intelligent YouTube Lecture Summarizer & Revision Platform

EduScribe AI is a premium, full-stack educational tool designed to transform long, multilingual YouTube lectures into structured, interactive study guides. By combining high-speed audio acquisition, AI-driven transcription, chunked text analysis, and multi-model LLM fallbacks, EduScribe AI extracts high-quality summaries, chronological timelines, glossaries, flashcards, and quizzes.

It features both a **Streamlit Desktop Dashboard** and a **FastAPI-powered Web Portal** with modern, dark-mode glassmorphism styling, integrated Google/Email authentication, and a real-time conversational doubt assistant.

---

## 🗺️ System Architecture Overview

```mermaid
graph TD
    A[YouTube URL Input] --> B[Metadata & Audio Downloader - yt-dlp]
    B --> C[Audio Validator - librosa]
    C --> D[Auto-Compression Engine - ffmpeg]
    D --> E[Speech-to-Text transcription router]
    
    subgraph STT Engines
        E -->|Groq Key exists| F[🚀 Groq Whisper API]
        E -->|OpenAI Key exists| G[🚀 OpenAI Whisper API]
        E -->|Fallback / Offline| H[💻 Local faster-whisper/Whisper]
    end
    
    F & G & H --> I[Transcript Chunking & Segmenting]
    I --> J[Unified LLM Routing Interface]
    
    subgraph LLM Providers Fallback
        J -->|Priority 1| L[🌐 Groq Cloud API - llama-3.3-70b]
        J -->|Priority 2 / Offline| M[💻 Local Ollama - qwen3.5:latest]
    end
    
    L & M --> N[Generation Pipeline]
    
    N --> O[Chronological Chapter Timeline]
    N --> P[Executive & Detailed Summaries]
    N --> Q[Glossary of Key Concepts]
    N --> R[Markdown Study Guides & Flashcards]
    N --> S[Interactive Multiple-Choice Quizzes]
    N --> T[Teaching Assistant Doubt Chatbot]
```

---

## ✨ Features & Capabilities

### 1. Unified Speech-to-Text Router with Auto-Compression
*   **Self-Healing File Limits**: If the extracted audio exceeds the 25MB cloud API limit, the system invokes `ffmpeg` to compress the audio to mono 32k format, reducing file sizes by up to 80%.
*   **Fallback Routing**: High-speed cloud transcription (Groq Whisper in <10 seconds) seamlessly falls back to OpenAI Whisper, or local CPU/GPU acceleration (`faster-whisper`/standard `whisper` models) if internet connection is down or keys are missing.
*   **Hinglish & Multilingual Translation**: Automatically translates lectures delivered in mixed Hindi/English (Hinglish) or other languages into clear, academic English.

### 2. Multi-Model LLM Hierarchy
*   Leverages a self-healing provider priority: **Groq Llama-3.3 API** $\rightarrow$ **Offline Local Ollama** (running models like `qwen3.5:latest`).
*   A single-request bundle generation pulls summary, concept glossary, and study flashcards at once to conserve API keys and prevent rate limit (429) triggers.

### 3. Interactive Web Dashboard (`static/index.html`)
*   **Three-Column Spatial Workspace**: Maximized 1600px grid width consisting of a collapsible side navigation menu, the active revision panel (Markdown summary, flashcards, search, quiz, chat), and a sticky video player widget.
*   **Chronological Interactive Chapters**: Provides a clickable visual timeline. Clicking any chapter timestamp instantly updates the video playback location in the iframe.
*   **Searchable Transcript**: Full transcript matched with timestamps that sync to the video player.
*   **Interactive Study Flashcards**: Flippable CSS 3D flashcard components for active recall.
*   **Multiple-Choice Quiz Generator**: Generates 7 custom MCQs on the fly with animated score results and progress tracking.
*   **Academic Chatbot ("Ask Doubts")**: Embedded TA chatbot with conversational memory tracking the last 6 exchanges, providing concise context-based answers rather than generic document summaries.
*   **Export Center**: Download generated study guides as high-quality print PDFs (via `html2pdf.js`), Markdown files, or raw transcripts.
*   **Local Library History**: Automatically caches up to 20 past lecture summaries in `localStorage`, letting users reload them instantly without re-processing.

### 4. Desktop Streamlit Dashboard (`app.py`)
*   Provides a clean, standalone desktop application sharing the same processing pipeline.
*   Includes lecture duration, word count, chapter counts, and language metadata alongside full study guides, expanders for revision cards, and Markdown code preview for offline reading.

### 5. Resilient Double-Storage Authentication Guard (`static/login.html`)
*   **Dual Authentication Flow**: Features both Google Identity Services OAuth login and SHA-256 encrypted Email/Password signup/login backed by a local user credential database (`users.json`).
*   **Auto-Healing Session Sync**: Resolves refresh logout bugs in sandboxed environments by constantly syncing credentials between `localStorage` and client-side cookies. If either is wiped on browser reload, it self-heals from the other.

---

## 🛠️ Accomplishments & Development Milestones

During the development cycle, the following optimizations and bug fixes were completed:
1.  **Layout Expansion & Width Redesign**: Widened workspace from 1280px to a 1600px viewport, reducing interface crowding. Structured spatial columns: `240px Sidebar Menu | 1fr Active Workspace | 400px Sticky Video Player`.
2.  **Summary Truncation Debugging**: Fixed a parsing bug where occurrences of keywords (like "concepts") in the middle of sentences caused the manual layout parser to split prematurely and truncate summaries to a single line. Replaced with case-insensitive regex parsing (`re.split`) anchored to the start of lines (`^` in multiline regex) to bypass body paragraphs.
3.  **Academic Doubt Chatbot Integration**: Developed `/ask-doubt` endpoint, typing indicator animations, quick suggestion chips, and context history limit checks (retaining the 6 most recent exchanges for memory efficiency).
4.  **Refresh Redirect Fix**: Implemented the double-storage synchronizer between Cookies and `localStorage` to prevent automatic redirects back to the login screen upon reload.
5.  **Analytics Cleanup**: Stripped broken layout counters and cleanly positioned them off-screen, resolving Javascript console errors.

---

## 📂 Project Structure

*   `api.py` — Core FastAPI application serving auth, quiz, chatbot, and pipeline endpoints.
*   `app.py` — Standalone Streamlit application for desktop layout processing.
*   `config.json` — Configuration file housing Google Client ID and Groq API keys.
*   `users.json` — Secure user signup ledger storing SHA-256 hashed credentials.
*   `requirements.txt` — Python dependencies mapping.
*   `src/` — Pipeline core modules:
    *   [acquisition.py](file:///c:/GEN%20AI%20PROJECT/src/acquisition.py) — YouTube video info scraping and audio downloading (`yt_dlp`).
    *   [audio.py](file:///c:/GEN%20AI%20PROJECT/src/audio.py) — Audio validation and duration calculating (`librosa`).
    *   [transcriber.py](file:///c:/GEN%20AI%20PROJECT/src/transcriber.py) — Auto-compression (`ffmpeg`) and STT routing (Groq/OpenAI Cloud/Local Whisper).
    *   [chunker.py](file:///c:/GEN%20AI%20PROJECT/src/chunker.py) — Whisper segment grouping based on word limits.
    *   [summarizer.py](file:///c:/GEN%20AI%20PROJECT/src/summarizer.py) — Unified LLM queries, template sections, manual parser fallback.
    *   [timestamps.py](file:///c:/GEN%20AI%20PROJECT/src/timestamps.py) — Chapter title and timeline descriptions generation.
*   `static/` — Frontend web portal assets:
    *   [login.html](file:///c:/GEN%20AI%20PROJECT/static/login.html) — Sign-in dashboard with Google login and Email validation.
    *   [index.html](file:///c:/GEN%20AI%20PROJECT/static/index.html) — Core student revision workspace dashboard.
    *   [spline-viewer.js](file:///c:/GEN%20AI%20PROJECT/static/spline-viewer.js) — Local asset for 3D design loading.
*   `scratch/` — Developer utility scripts for diff checks, PPT generation, server tests, and log reads.

---

## 🚀 Setup & Execution Guide

### 1. Prerequisites
Make sure you have Python 3.10+ and `ffmpeg` installed on your system path.
If running locally and offline, install [Ollama](https://ollama.com) and pull the Qwen model:
```bash
ollama run qwen3.5:latest
```

### 2. Install Dependencies
Install all required libraries via pip:
```bash
pip install -r requirements.txt
```
*(Dependencies include: `FastAPI`, `Streamlit`, `yt-dlp`, `librosa`, `openai-whisper`, `torch`, `faster-whisper`, `requests`, `python-pptx`)*

### 3. Configure API Credentials
Create or edit `config.json` in the root project directory:
```json
{
    "groq_api_key": "YOUR_GROQ_API_KEY",
    "google_client_id": "YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com"
}
```

### 4. Run the Web Application (FastAPI + HTML)
Start the FastAPI server:
```bash
uvicorn api.py:app --reload --host 127.0.0.1 --port 8000
```
Open your browser and navigate to: `http://127.0.0.1:8000/`

### 5. Run the Streamlit Dashboard (Standalone)
Start the Streamlit desktop layout:
```bash
streamlit run app.py
```
Open your browser and navigate to the local Streamlit port displayed in your terminal.
