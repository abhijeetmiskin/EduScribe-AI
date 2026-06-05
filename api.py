from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import json
from src.acquisition import get_video_info, download_audio
from src.audio import validate_audio_file
from src.transcriber import transcribe_audio
from src.chunker import chunk_transcript
from src.summarizer import (
    generate_chunk_summary,
    generate_final_summary,
    extract_key_points_and_concepts,
    generate_flashcards,
    generate_learning_materials
)
from src.timestamps import generate_timeline
import time

app = FastAPI()

class VideoRequest(BaseModel):
    url: str

# Ensure static folder exists
if not os.path.exists("static"):
    os.makedirs("static")

@app.get("/", response_class=HTMLResponse)
def read_root():
    html_path = os.path.join("static", "login.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>static/login.html not found</h1>"

@app.get("/app", response_class=HTMLResponse)
def read_app():
    html_path = os.path.join("static", "index.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>static/index.html not found</h1>"

# --- Auth Endpoints ---

class GoogleCredential(BaseModel):
    credential: str

@app.get("/auth/google-client-id")
def get_google_client_id():
    """Return the Google OAuth Client ID from config.json."""
    CONFIG_FILE = "config.json"
    client_id = ""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            config = json.load(f)
            client_id = config.get("google_client_id", "")
    return {"client_id": client_id}

@app.post("/auth/verify-google")
def verify_google_token(data: GoogleCredential):
    """Verify Google JWT token by checking with Google's tokeninfo endpoint."""
    try:
        import requests
        resp = requests.get(
            f"https://oauth2.googleapis.com/tokeninfo?id_token={data.credential}",
            timeout=10
        )
        if resp.status_code == 200:
            user_info = resp.json()
            return {
                "success": True,
                "user": {
                    "name": user_info.get("name", ""),
                    "email": user_info.get("email", ""),
                    "picture": user_info.get("picture", ""),
                    "google_id": user_info.get("sub", ""),
                }
            }
        else:
            return {"success": False, "error": "Invalid token"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/process")
def process_video(req: VideoRequest):
    try:
        url = req.url
        # Load API keys
        CONFIG_FILE = "config.json"
        groq_key = ""
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r") as f:
                config = json.load(f)
                groq_key = config.get("groq_api_key", "")
                
        # 1. Video Info
        video_info = get_video_info(url)
        
        # 2. Audio Extraction
        audio_path, was_cached = download_audio(url, output_dir="downloads")
        is_valid, msg = validate_audio_file(audio_path)
        if not is_valid:
            return {"success": False, "error": f"Audio file error: {msg}"}
            
        # 3. Speech-to-Text
        if groq_key:
            transcript_data = transcribe_audio(
                audio_path,
                engine="🚀 Groq Whisper API (Instant - Cloud)",
                api_key=groq_key
            )
        else:
            transcript_data = transcribe_audio(
                audio_path,
                model_size="base",
                engine="Local Whisper (Offline)"
            )
            
        # 4. Text Chunking
        chunks = chunk_transcript(transcript_data["segments"], word_limit=1200)
        
        # 5. Summarization & Timeline Fallback Hierarchy (Groq -> Local Ollama)
        provider_priority = []
        if groq_key:
            provider_priority.append({
                "provider": "🌐 Groq API (Cloud)",
                "model": "llama-3.3-70b-versatile",
                "key": groq_key
            })
        provider_priority.append({
            "provider": "💻 Local Ollama (Offline)",
            "model": "qwen3.5:latest",
            "key": ""
        })
        
        timeline = []
        materials = None
        
        for prov in provider_priority:
            safe_prov_name = prov["provider"].replace("🌐", "").replace("💻", "").strip()
            print(f"Attempting timeline and summary generation using: {safe_prov_name} ({prov['model']})...")
            try:
                # Generate timeline
                timeline = generate_timeline(
                    chunks,
                    provider=prov["provider"],
                    api_key=prov["key"],
                    model=prov["model"]
                )
                
                # Sleep to prevent rapid rate limit triggers
                time.sleep(1.0)
                
                # Generate learning materials (Summary, Glossary, Flashcards)
                materials = generate_learning_materials(
                    transcript_data["text"],
                    provider=prov["provider"],
                    api_key=prov["key"],
                    model=prov["model"]
                )
                
                # Detect LLM errors in response
                summary_text = materials.get("summary", "")
                if "Error:" in summary_text or "Quota exceeded" in summary_text or "429" in summary_text:
                    raise Exception(f"LLM Provider error caught: {summary_text[:100]}")
                    
                # If successful, break and use this provider
                print(f"Successfully generated all AI outputs using {safe_prov_name}!")
                break
            except Exception as e:
                print(f"AI Provider {safe_prov_name} failed: {e}. Trying next fallback...")
                timeline = []
                materials = None
                continue
                
        if not materials:
            return {"success": False, "error": "All AI summarization providers failed."}
            
        return {
            "success": True,
            "video_info": video_info,
            "timeline": timeline,
            "summary": materials["summary"],
            "concepts": materials["concepts"],
            "flashcards": materials["flashcards"],
            "transcript": transcript_data
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

# --- Quiz Generation Endpoint ---

class QuizRequest(BaseModel):
    transcript: str

@app.post("/generate-quiz")
def generate_quiz(req: QuizRequest):
    try:
        CONFIG_FILE = "config.json"
        groq_key = ""
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r") as f:
                config = json.load(f)
                groq_key = config.get("groq_api_key", "")

        from src.summarizer import query_llm

        # Build provider priority
        provider_priority = []
        if groq_key:
            provider_priority.append({
                "provider": "🌐 Groq API (Cloud)",
                "model": "llama-3.3-70b-versatile",
                "key": groq_key
            })
        provider_priority.append({
            "provider": "💻 Local Ollama (Offline)",
            "model": "qwen3.5:latest",
            "key": ""
        })

        prompt = (
            "Based on the following lecture transcript, generate exactly 7 multiple-choice quiz questions. "
            "Each question must have exactly 4 options (A, B, C, D) with only one correct answer. "
            "Output ONLY valid JSON, no other text. Use this exact format:\n"
            '[\n'
            '  {"question": "What is ...?", "options": ["Option A", "Option B", "Option C", "Option D"], "correct": 0},\n'
            '  {"question": "Which ...?", "options": ["Option A", "Option B", "Option C", "Option D"], "correct": 2}\n'
            ']\n'
            "The 'correct' field is the zero-based index (0-3) of the correct option.\n"
            "Make questions test understanding, not just recall. All text must be in English.\n\n"
            f"Transcript:\n{req.transcript[:6000]}"
        )

        system_prompt = (
            "You are a quiz generator. Output ONLY valid JSON array. "
            "No markdown, no explanation, no code fences. Just the raw JSON array."
        )

        response = None
        for prov in provider_priority:
            try:
                response = query_llm(prompt, prov["provider"], prov["key"], prov["model"], system_prompt)
                if response and not response.startswith("Error"):
                    break
            except Exception:
                continue

        if not response or response.startswith("Error"):
            return {"success": False, "error": "All AI providers failed to generate quiz."}

        # Parse JSON from response — handle markdown code fences
        clean = response.strip()
        if clean.startswith("```"):
            clean = clean.split("\n", 1)[-1]  # remove first line
            if clean.endswith("```"):
                clean = clean[:-3]
            clean = clean.strip()

        questions = json.loads(clean)

        # Validate structure
        valid_questions = []
        for q in questions:
            if (isinstance(q, dict) and "question" in q and "options" in q
                    and "correct" in q and isinstance(q["options"], list)
                    and len(q["options"]) == 4 and isinstance(q["correct"], int)
                    and 0 <= q["correct"] <= 3):
                valid_questions.append(q)

        if not valid_questions:
            return {"success": False, "error": "Could not parse valid quiz questions from AI response."}

        return {"success": True, "questions": valid_questions[:7]}

    except json.JSONDecodeError as e:
        return {"success": False, "error": f"Failed to parse quiz JSON: {str(e)}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# --- Email & Password Authentication Endpoints ---

import hashlib

USERS_FILE = "users.json"

class UserCredentials(BaseModel):
    email: str
    password: str

@app.post("/auth/signup")
def signup_user(creds: UserCredentials):
    try:
        email = creds.email.strip().lower()
        password = creds.password
        if not email or not password:
            return {"success": False, "error": "Email and password are required"}
        
        users = {}
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r") as f:
                users = json.load(f)
                
        if email in users:
            return {"success": False, "error": "User with this email already exists"}
            
        # Hash password safely using SHA-256
        pw_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        users[email] = {
            "password_hash": pw_hash,
            "name": email.split("@")[0]
        }
        
        with open(USERS_FILE, "w") as f:
            json.dump(users, f, indent=4)
            
        return {"success": True, "name": users[email]["name"]}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/auth/login")
def login_user(creds: UserCredentials):
    try:
        email = creds.email.strip().lower()
        password = creds.password
        if not os.path.exists(USERS_FILE):
            return {"success": False, "error": "Invalid email or password"}
            
        with open(USERS_FILE, "r") as f:
            users = json.load(f)
            
        if email not in users:
            return {"success": False, "error": "Invalid email or password"}
            
        pw_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        if users[email]["password_hash"] != pw_hash:
            return {"success": False, "error": "Invalid email or password"}
            
        return {"success": True, "name": users[email]["name"]}
    except Exception as e:
        return {"success": False, "error": str(e)}

# --- Lecture Doubts Chatbot Endpoint ---

class DoubtRequest(BaseModel):
    question: str
    transcript: str
    history: list = []  # format: [{"role": "user"/"assistant", "content": "..."}]

@app.post("/ask-doubt")
def ask_doubt(req: DoubtRequest):
    try:
        # Load API keys
        CONFIG_FILE = "config.json"
        groq_key = ""
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r") as f:
                config = json.load(f)
                groq_key = config.get("groq_api_key", "")
                
        # Build provider priority
        provider_priority = []
        if groq_key:
            provider_priority.append({
                "provider": "🌐 Groq API (Cloud)",
                "model": "llama-3.3-70b-versatile",
                "key": groq_key
            })
        provider_priority.append({
            "provider": "💻 Local Ollama (Offline)",
            "model": "qwen3.5:latest",
            "key": ""
        })
        
        from src.summarizer import query_llm
        
        # Diagnostics logging
        print("--- Chatbot Doubts API ---")
        print("Question:", req.question)
        print("History Length:", len(req.history))

        # Build prompt history
        history_context = ""
        for h in req.history[-6:]:  # Keep last 6 exchanges for context
            role = "Student" if h.get("role") == "user" else "Assistant"
            history_context += f"{role}: {h.get('content')}\n"
            
        system_prompt = (
            "You are a helpful academic teaching assistant. Your goal is to help students understand the video lecture by answering their questions. "
            "CRITICAL: Answer the student's question directly, specifically, and concisely. Do not output a generic summary of the lecture or irrelevant context. "
            "Focus ONLY on answering the specific question asked. Base your answers on the transcript of the lecture. "
            "If the answer is not in the transcript, use your general knowledge to provide a helpful academic explanation, "
            "but clarify that it is general context not explicitly mentioned in the lecture. Keep answers concise."
        )
        
        prompt = (
            f"Student Question to Answer: {req.question}\n\n"
            f"--- REFERENCE LECTURE TRANSCRIPT ---\n{req.transcript[:8000]}\n\n"
            f"--- CONVERSATION HISTORY ---\n{history_context}\n"
            f"Student Question: {req.question}\n"
            f"Answer the Student's question directly and concisely:"
        )
        
        response = None
        for prov in provider_priority:
            try:
                response = query_llm(prompt, prov["provider"], prov["key"], prov["model"], system_prompt)
                if response and not response.startswith("Error"):
                    break
            except Exception:
                continue
                
        if not response or response.startswith("Error"):
            return {"success": False, "error": response or "All AI providers failed to respond."}
            
        return {"success": True, "answer": response}
    except Exception as e:
        return {"success": False, "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
