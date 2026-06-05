import streamlit as st
import os
import json
from src.acquisition import get_video_info, download_audio, get_video_id
from src.audio import validate_audio_file
from src.transcriber import transcribe_audio
from src.chunker import chunk_transcript, format_time
from src.summarizer import (
    generate_chunk_summary,
    generate_final_summary,
    extract_key_points_and_concepts,
    generate_flashcards
)
from src.timestamps import generate_timeline

# Set Page Config
st.set_page_config(
    page_title="EduScribe AI - YouTube Lecture Summarizer",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Clean Premium Styling (Dark Mode with Indigo-Violet Gradients & Glassmorphism)
CUSTOM_CSS = """
<style>
    /* Global styling with safe system fonts */
    html, body, [data-testid="stAppViewContainer"] {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        background: radial-gradient(circle at top right, #0F172A 0%, #020617 100%);
        color: #F8FAFC;
    }
    
    h1, h2, h3, h4, h5, h6 {
        background: linear-gradient(135deg, #A5B4FC 0%, #6366F1 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .glass-card {
        background: rgba(30, 41, 59, 0.4);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    .metric-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.6) 0%, rgba(15, 23, 42, 0.6) 100%);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
    
    .timeline-item {
        border-left: 3px solid #6366F1;
        padding-left: 20px;
        margin-left: 10px;
        padding-bottom: 20px;
        position: relative;
    }
    
    .timeline-badge {
        background: #4F46E5;
        color: white;
        font-weight: bold;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.85rem;
        display: inline-block;
        margin-bottom: 8px;
    }
    
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #4F46E5 0%, #3730A3 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 12px 30px;
        font-size: 1.1rem;
        transition: background 0.3s ease;
        width: 100%;
    }
    
    div.stButton > button:first-child:hover {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%);
        box-shadow: 0 0 12px rgba(99, 102, 241, 0.4);
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Initialization of Session State variables
if "video_start_time" not in st.session_state:
    st.session_state.video_start_time = 0
if "results" not in st.session_state:
    st.session_state.results = None
if "processing" not in st.session_state:
    st.session_state.processing = False
if "current_url" not in st.session_state:
    st.session_state.current_url = ""

# Local Config Persistence Helpers
CONFIG_FILE = "config.json"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

config = load_config()

# Read pre-configured API keys
groq_key = config.get("groq_api_key", "")

# Callback for Timeline Clicks to seek video
def set_video_start_time(seconds):
    st.session_state.video_start_time = int(seconds)

# --- HEADER SECTION ---
st.markdown(
    """
    <div style="text-align: center; padding: 30px 0 10px 0;">
        <h1 style="font-size: 3.5rem; margin-bottom: 5px; letter-spacing: -1px;">🧠 EduScribe AI</h1>
        <p style="color: #94A3B8; font-size: 1.25rem;">Paste a YouTube lecture link to instantly extract structured learning insights.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# --- INPUT SECTION (CENTERED CARD) ---
if not st.session_state.results and not st.session_state.processing:
    st.markdown('<div style="max-width: 700px; margin: 40px auto;">', unsafe_allow_html=True)
    with st.container():
        st.markdown('<div class="glass-card" style="padding: 40px;">', unsafe_allow_html=True)
        
        youtube_url = st.text_input(
            "YouTube Video Link:",
            placeholder="https://www.youtube.com/watch?v=...",
            label_visibility="collapsed"
        )
        
        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
        run_btn = st.button("✨ Generate Insights")
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
else:
    run_btn = False
    youtube_url = st.session_state.current_url

# --- PIPELINE RUNNER ---
if run_btn and youtube_url:
    st.session_state.processing = True
    st.session_state.current_url = youtube_url
    st.session_state.video_start_time = 0
    st.session_state.results = None
    st.rerun()

if st.session_state.processing:
    progress_card = st.empty()
    
    with progress_card.container():
        st.markdown(
            """
            <div style="max-width: 800px; margin: 40px auto;" class="glass-card">
                <h3 style="text-align: center; margin-bottom: 20px;">⚡ Analyzing Lecture Content</h3>
                <div style="color: #94A3B8; font-size: 0.95rem; line-height: 1.8;">
            """, 
            unsafe_allow_html=True
        )
        
        status_box = st.empty()
        
        st.markdown(
            """
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        try:
            # Step 1: Video Acquisition
            status_box.info("📥 Step 1: Downloading video metadata...")
            video_info = get_video_info(youtube_url)
            
            # Step 2: Audio Extraction
            status_box.info("📥 Step 2: Extracting audio stream...")
            audio_path, was_cached = download_audio(youtube_url, output_dir="downloads")
            
            # Validate
            is_valid, msg = validate_audio_file(audio_path)
            if not is_valid:
                raise Exception(f"Audio file error: {msg}")
                
            # Step 3: Transcription (Automatically uses Groq Cloud if key exists)
            if groq_key:
                status_box.info("🎙️ Step 3: Transcribing audio via Groq Whisper Cloud API (Instant)...")
                transcript_data = transcribe_audio(
                    audio_path,
                    engine="🚀 Groq Whisper API (Instant - Cloud)",
                    api_key=groq_key
                )
            else:
                status_box.info("🎙️ Step 3: Transcribing audio via local model (takes a few minutes)...")
                transcript_data = transcribe_audio(
                    audio_path,
                    model_size="base",
                    engine="Local Whisper (Offline)"
                )
                
            # Step 4: Chunking
            status_box.info("⚙️ Step 4: Segmenting transcript...")
            chunks = chunk_transcript(transcript_data["segments"], word_limit=1200)
            
            # Step 5: Timeline & Summaries (Automatically uses Groq API if key exists)
            llm_provider = "🌐 Groq API (Cloud)" if groq_key else "💻 Local Ollama (Offline)"
            llm_model = "llama-3.3-70b-versatile" if groq_key else "qwen3.5:latest"
            
            status_box.info("📅 Step 5: Generating chronological chapters...")
            timeline = generate_timeline(
                chunks,
                provider=llm_provider,
                api_key=groq_key,
                model=llm_model
            )
            
            status_box.info("🤖 Step 6: Compiling final summary and revision notes...")
            # Summarize chunks
            chunk_summaries = []
            for chunk in chunks:
                chunk_summary = generate_chunk_summary(
                    chunk["text"],
                    provider=llm_provider,
                    api_key=groq_key,
                    model=llm_model
                )
                chunk_summaries.append(chunk_summary)
                
            # Final summary
            final_summary = generate_final_summary(
                chunk_summaries,
                provider=llm_provider,
                api_key=groq_key,
                model=llm_model
            )
            
            # Glossary and Flashcards
            concepts_data = extract_key_points_and_concepts(
                final_summary,
                provider=llm_provider,
                api_key=groq_key,
                model=llm_model
            )
            flashcards_data = generate_flashcards(
                final_summary,
                provider=llm_provider,
                api_key=groq_key,
                model=llm_model
            )
            
            st.session_state.results = {
                "video_info": video_info,
                "transcript": transcript_data,
                "chunks": chunks,
                "timeline": timeline,
                "summary": final_summary,
                "concepts": concepts_data,
                "flashcards": flashcards_data
            }
            
            st.session_state.processing = False
            progress_card.empty()
            st.rerun()
            
        except Exception as e:
            st.session_state.processing = False
            progress_card.empty()
            st.error(f"❌ Analysis failed: {str(e)}")
            st.exception(e)

# --- RESULTS DASHBOARD ---
if st.session_state.results:
    res = st.session_state.results
    info = res["video_info"]
    
    # Back button to process a new video
    if st.button("⬅️ Summarize Another Video", use_container_width=False):
        st.session_state.results = None
        st.session_state.current_url = ""
        st.rerun()
        
    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
    
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        st.markdown(
            f"""
            <div style="margin-bottom: 15px;">
                <h2 style="margin: 0; font-size: 1.8rem; line-height: 1.3;">{info['title']}</h2>
                <p style="color: #6366F1; font-weight: 600; margin-top: 5px;">🎥 {info['channel']}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.video(info["webpage_url"], start_time=st.session_state.video_start_time)
        
    with col_right:
        st.markdown("### 📊 Lecture Details")
        st.markdown(
            f"""
            <div class="glass-card">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; text-align: center;">
                    <div class="metric-card">
                        <div style="font-size: 0.85rem; color: #94A3B8;">Duration</div>
                        <div style="font-size: 1.25rem; font-weight: bold; color: #A5B4FC;">{format_time(info['duration'])}</div>
                    </div>
                    <div class="metric-card">
                        <div style="font-size: 0.85rem; color: #94A3B8;">Word Count</div>
                        <div style="font-size: 1.25rem; font-weight: bold; color: #A5B4FC;">{len(res['transcript']['text'].split())}</div>
                    </div>
                    <div class="metric-card">
                        <div style="font-size: 0.85rem; color: #94A3B8;">Chapters</div>
                        <div style="font-size: 1.25rem; font-weight: bold; color: #A5B4FC;">{len(res['timeline'])}</div>
                    </div>
                    <div class="metric-card">
                        <div style="font-size: 0.85rem; color: #94A3B8;">Language</div>
                        <div style="font-size: 1.25rem; font-weight: bold; color: #A5B4FC;">{res['transcript']['language'].upper() or 'EN'}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Tabs
    tab_summary, tab_timeline, tab_transcript, tab_study, tab_export = st.tabs([
        "📝 AI Summary", 
        "🕒 Thematic Chapters", 
        "📖 Complete Transcript", 
        "🧠 Concept Guide & Flashcards", 
        "📥 Export Hub"
    ])
    
    # 1. SUMMARY TAB
    with tab_summary:
        st.markdown(
            """
            <div class="glass-card">
                <h3>📝 Comprehensive Summary</h3>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown(res["summary"])
        
    # 2. TIMELINE TAB
    with tab_timeline:
        st.markdown(
            """
            <div class="glass-card">
                <h3>🕒 Chronological Lecture Highlights</h3>
                <p style="color: #94A3B8;">Click a timestamp to seek the video player to that chapter.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        for item in res["timeline"]:
            col_time, col_content = st.columns([1, 6])
            
            with col_time:
                if st.button(f"⏱️ {item['formatted_start']}", key=f"btn_{item['start_time']}"):
                    set_video_start_time(item["start_time"])
                    st.rerun()
            
            with col_content:
                st.markdown(
                    f"""
                    <div class="timeline-item">
                        <div class="timeline-badge">{item['formatted_start']} - {item['formatted_end']}</div>
                        <h4 style="margin: 0 0 8px 0; color: #FFFFFF; font-size: 1.15rem;">{item['title']}</h4>
                        <p style="color: #94A3B8; font-size: 0.95rem; line-height: 1.5; margin: 0;">{item['summary']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
    # 3. TRANSCRIPT TAB
    with tab_transcript:
        st.markdown(
            """
            <div class="glass-card">
                <h3>📖 Searchable Transcript</h3>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        search_query = st.text_input("🔍 Search transcript text:", placeholder="Type keywords...")
        
        transcript_container = st.container()
        with transcript_container:
            st.markdown('<div style="max-height: 450px; overflow-y: auto; padding-right: 15px;">', unsafe_allow_html=True)
            for seg in res["transcript"]["segments"]:
                text = seg["text"]
                start = seg["start"]
                formatted_start = format_time(start)
                
                if search_query and search_query.lower() not in text.lower():
                    continue
                    
                col_t, col_txt = st.columns([1, 10])
                with col_t:
                    if st.button(formatted_start, key=f"trans_btn_{start}"):
                        set_video_start_time(start)
                        st.rerun()
                with col_txt:
                    st.markdown(f"<p style='color: #E2E8F0; margin: 5px 0;'>{text}</p>", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
    # 4. REVISION STUDY GUIDE TAB
    with tab_study:
        col_concepts, col_cards = st.columns(2)
        
        with col_concepts:
            st.markdown(
                """
                <div class="glass-card">
                    <h3>💡 Key Concepts & Glossary</h3>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.markdown(res["concepts"])
            
        with col_cards:
            st.markdown(
                """
                <div class="glass-card">
                    <h3>🃏 Flashcard Study Guide</h3>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            cards = res["flashcards"].split("**Card ")
            parsed_cards = []
            
            for c in cards:
                if not c.strip():
                    continue
                try:
                    lines = c.strip().split("\n")
                    card_num = lines[0].split("**")[0].strip() or "Card"
                    q_line = [l for l in lines if "Question" in l]
                    a_line = [l for l in lines if "Answer" in l]
                    
                    q_text = q_line[0].split("Question:")[1].strip() if q_line else ""
                    a_text = a_line[0].split("Answer:")[1].strip() if a_line else ""
                    
                    if q_text:
                        parsed_cards.append((f"Card {card_num}", q_text, a_text))
                except Exception:
                    pass
            
            if parsed_cards:
                for idx, (card_title, q, a) in enumerate(parsed_cards):
                    with st.expander(f"❓ {card_title}: {q[:60]}...", expanded=False):
                        st.markdown(f"**Question:**\n{q}")
                        st.divider()
                        st.markdown(f"**Answer:**\n{a}")
            else:
                st.markdown(res["flashcards"])
                
    # 5. EXPORT HUB TAB
    with tab_export:
        st.markdown(
            """
            <div class="glass-card">
                <h3>📥 Export Lecture Insights</h3>
                <p style="color: #94A3B8;">Download study materials to use offline or print.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        markdown_export = f"""# Lecture Study Guide: {info['title']}
**Video URL:** {info['webpage_url']}
**Channel:** {info['channel']}
**Duration:** {format_time(info['duration'])}

---

## 1. Executive Summary & Full Summary
{res['summary']}

---

## 2. Chronological Chapters & Timeline
"""
        for item in res["timeline"]:
            markdown_export += f"- **[{item['formatted_start']}] {item['title']}**\n  {item['summary']}\n\n"
            
        markdown_export += f"""
---

## 3. Key Concepts & Definitions
{res['concepts']}

---

## 4. Revision Flashcards
{res['flashcards']}
"""
        
        st.download_button(
            label="📄 Download Study Guide (Markdown)",
            data=markdown_export,
            file_name=f"{info['id']}_study_guide.md",
            mime="text/markdown",
            use_container_width=True
        )
        
        st.download_button(
            label="📝 Download Raw Transcript",
            data=res["transcript"]["text"],
            file_name=f"{info['id']}_transcript.txt",
            mime="text/plain",
            use_container_width=True
        )
        
        st.subheader("👀 Export Preview")
        st.text_area("Markdown Preview", markdown_export, height=300)
