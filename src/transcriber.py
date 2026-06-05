import os
import requests
import subprocess

def list_available_whisper_models():
    """
    Returns list of standard Whisper models.
    """
    return ["tiny", "base", "small", "medium", "large"]

def compress_audio(input_path, target_bitrate="32k"):
    """
    Compresses an audio file to a lower bitrate and mono format using ffmpeg.
    This reduces file sizes by up to 80% to fit cloud API limits.
    """
    output_path = input_path.replace(".mp3", "_compressed.mp3")
    
    # If already compressed, return it
    if os.path.exists(output_path):
        return output_path
        
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-b:a", target_bitrate,
        "-ac", "1", # Convert to mono
        output_path
    ]
    try:
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return output_path
    except Exception as e:
        print(f"COMPRESSION ERROR: Failed to compress audio {input_path}. Error: {e}")
        import traceback
        traceback.print_exc()
        # If compression fails, return the original path
        return input_path

# --- CLOUD TRANSCRIPTION ENDPOINTS ---

def transcribe_groq_api(filepath, api_key):
    """
    Transcribes audio using Groq's high-speed Whisper cloud API and translates it to English.
    """
    if not api_key:
        raise ValueError("Groq API Key is required for Cloud transcription.")
        
    url = "https://api.groq.com/openai/v1/audio/translations"
    headers = {"Authorization": f"Bearer {api_key}"}
    
    try:
        with open(filepath, "rb") as f:
            files = {"file": (os.path.basename(filepath), f, "audio/mp3")}
            data = {
                "model": "whisper-large-v3",
                "response_format": "verbose_json"
            }
            response = requests.post(url, headers=headers, files=files, data=data, timeout=90)
            
        if response.status_code == 200:
            result = response.json()
            formatted_segments = []
            for seg in result.get("segments", []):
                formatted_segments.append({
                    "start": seg.get("start"),
                    "end": seg.get("end"),
                    "text": seg.get("text", "").strip()
                })
            return {
                "text": result.get("text", ""),
                "segments": formatted_segments,
                "language": result.get("language", "en")
            }
        else:
            raise Exception(f"Groq API error ({response.status_code}): {response.text}")
    except Exception as e:
        raise Exception(f"Failed to transcribe via Groq API: {str(e)}")

def transcribe_openai_api(filepath, api_key):
    """
    Transcribes audio using OpenAI's Whisper cloud API and translates it to English.
    """
    if not api_key:
        raise ValueError("OpenAI API Key is required for Cloud transcription.")
        
    url = "https://api.openai.com/v1/audio/translations"
    headers = {"Authorization": f"Bearer {api_key}"}
    
    try:
        with open(filepath, "rb") as f:
            files = {"file": (os.path.basename(filepath), f, "audio/mp3")}
            data = {
                "model": "whisper-1",
                "response_format": "verbose_json"
            }
            response = requests.post(url, headers=headers, files=files, data=data, timeout=90)
            
        if response.status_code == 200:
            result = response.json()
            formatted_segments = []
            for seg in result.get("segments", []):
                formatted_segments.append({
                    "start": seg.get("start"),
                    "end": seg.get("end"),
                    "text": seg.get("text", "").strip()
                })
            return {
                "text": result.get("text", ""),
                "segments": formatted_segments,
                "language": result.get("language", "en")
            }
        else:
            raise Exception(f"OpenAI API error ({response.status_code}): {response.text}")
    except Exception as e:
        raise Exception(f"Failed to transcribe via OpenAI API: {str(e)}")

# --- LOCAL TRANSCRIPTION (LAZY LOADING) ---

def transcribe_local(filepath, model_size="base", progress_callback=None):
    """
    Runs local transcription on CPU/GPU.
    Attempts to use faster-whisper, falls back to standard OpenAI whisper on error.
    """
    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    # Try using faster-whisper
    try:
        if progress_callback:
            progress_callback(f"Loading local faster-whisper '{model_size}' model on '{device}'...")
        
        from faster_whisper import WhisperModel
        
        # Use float16 on GPU for maximum speed, int8 on CPU
        compute_type = "float16" if device == "cuda" else "int8"
        
        model = WhisperModel(model_size, device=device, compute_type=compute_type)
        
        if progress_callback:
            progress_callback("Transcribing audio (running GPU-accelerated faster-whisper)...")
            
        segments, info = model.transcribe(filepath, task="translate", beam_size=5)
        
        formatted_segments = []
        text_pieces = []
        for seg in list(segments):
            formatted_segments.append({
                "start": seg.start,
                "end": seg.end,
                "text": seg.text.strip()
            })
            text_pieces.append(seg.text)
            
        return {
            "text": "".join(text_pieces),
            "segments": formatted_segments,
            "language": info.language
        }
    except Exception as e:
        if progress_callback:
            progress_callback(f"faster-whisper failed: {str(e)}. Falling back to standard Whisper...")
            
    # Fallback to standard OpenAI Whisper
    import whisper
    if progress_callback:
        progress_callback(f"Loading standard Whisper '{model_size}' model on '{device}'...")
        
    model = whisper.load_model(model_size, device=device)
    
    if progress_callback:
        progress_callback("Transcribing audio (running standard Whisper)...")
        
    result = model.transcribe(filepath, task="translate", verbose=False)
    
    formatted_segments = []
    for seg in result.get("segments", []):
        formatted_segments.append({
            "start": seg.get("start"),
            "end": seg.get("end"),
            "text": seg.get("text", "").strip()
        })
        
    return {
        "text": result.get("text", ""),
        "segments": formatted_segments,
        "language": result.get("language", "")
    }

# --- UNIFIED ENTRYPOINT ---

def transcribe_audio(filepath, model_size="base", engine="Local Whisper (Offline)", api_key=None, progress_callback=None):
    """
    Main transcription router with self-healing file size limits.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Audio file not found: {filepath}")
        
    file_size_mb = os.path.getsize(filepath) / (1024 * 1024)
    
    # Auto-compress for Groq/OpenAI if file exceeds 18MB
    if ("Groq" in engine or "OpenAI" in engine) and file_size_mb > 18.0:
        msg = f"Audio file is {file_size_mb:.2f}MB (exceeds 18MB API limit). Compressing using ffmpeg..."
        if progress_callback:
            progress_callback(msg)
        print(msg)
            
        compressed_path = compress_audio(filepath)
        compressed_size_mb = os.path.getsize(compressed_path) / (1024 * 1024)
        
        if os.path.exists(compressed_path) and compressed_path != filepath and compressed_size_mb <= 24.0:
            filepath = compressed_path
            msg = f"Compression complete. New file size: {compressed_size_mb:.2f}MB."
            if progress_callback:
                progress_callback(msg)
            print(msg)
        else:
            # If still too large, fall back to local faster-whisper!
            msg = f"File size {compressed_size_mb:.2f}MB still too large or compression failed. Falling back to Local Whisper..."
            if progress_callback:
                progress_callback(msg)
            print(msg)
            engine = "Local Whisper (Offline)"
            
    if engine == "🚀 Groq Whisper API (Instant - Cloud)":
        msg = "Uploading to Groq Cloud Whisper API (Incredibly Fast)..."
        if progress_callback:
            progress_callback(msg)
        print(msg)
        try:
            return transcribe_groq_api(filepath, api_key)
        except Exception as e:
            msg = f"Groq transcription failed: {e}. Falling back to Local Whisper..."
            print(msg)
            if progress_callback:
                progress_callback(msg)
            return transcribe_local(filepath, model_size, progress_callback)
        
    elif engine == "🚀 OpenAI Whisper API (Cloud)":
        msg = "Uploading to OpenAI Cloud Whisper API..."
        if progress_callback:
            progress_callback(msg)
        print(msg)
        try:
            return transcribe_openai_api(filepath, api_key)
        except Exception as e:
            msg = f"OpenAI transcription failed: {e}. Falling back to Local Whisper..."
            print(msg)
            if progress_callback:
                progress_callback(msg)
            return transcribe_local(filepath, model_size, progress_callback)
        
    else: # Local Whisper
        return transcribe_local(filepath, model_size, progress_callback)
