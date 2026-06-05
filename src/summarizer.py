import requests
import json
import re

OLLAMA_BASE_URL = "http://localhost:11434"

def get_local_ollama_models():
    """
    Fetches the list of models installed in local Ollama.
    """
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        if response.status_code == 200:
            data = response.json()
            models = [m["name"] for m in data.get("models", [])]
            return models
    except Exception:
        pass
    return ["qwen3.5:latest", "qwen3.5:9b", "llama3", "mistral"]

# --- CLOUD API HANDLERS ---

def query_gemini(prompt, api_key, model="gemini-2.5-flash"):
    """
    Direct HTTP request to the Google Gemini API.
    """
    if not api_key:
        return "Error: Gemini API Key is required."
        
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.3
        }
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        if response.status_code == 200:
            result = response.json()
            return result['candidates'][0]['content']['parts'][0]['text'].strip()
        else:
            return f"Error: Gemini API returned status code {response.status_code} - {response.text}"
    except Exception as e:
        return f"Error occurred during Gemini query: {str(e)}"

def query_openai(prompt, api_key, model="gpt-4o-mini"):
    """
    Direct HTTP request to OpenAI API.
    """
    if not api_key:
        return "Error: OpenAI API Key is required."
        
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content'].strip()
        else:
            return f"Error: OpenAI API returned status code {response.status_code} - {response.text}"
    except Exception as e:
        return f"Error occurred during OpenAI query: {str(e)}"

def query_groq(prompt, api_key, model="llama3-8b-8192"):
    """
    Direct HTTP request to Groq API.
    """
    if not api_key:
        return "Error: Groq API Key is required."
        
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content'].strip()
        else:
            return f"Error: Groq API returned status code {response.status_code} - {response.text}"
    except Exception as e:
        return f"Error occurred during Groq query: {str(e)}"

def query_ollama(prompt, model="qwen3.5:latest", system_prompt=None):
    """
    Queries local Ollama using /api/chat.
    """
    url = f"{OLLAMA_BASE_URL}/api/chat"
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {"temperature": 0.3}
    }
    
    try:
        response = requests.post(url, json=payload, timeout=300)
        if response.status_code == 200:
            result = response.json()
            return result.get("message", {}).get("content", "").strip()
        else:
            return f"Error: Ollama returned status code {response.status_code} - {response.text}"
    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to local Ollama. Please check if Ollama is running (`ollama serve`)."
    except requests.exceptions.Timeout:
        return "Error: Local Ollama timed out. The request took longer than 5 minutes."
    except Exception as e:
        return f"Error occurred during Ollama query: {str(e)}"

# --- UNIFIED INTERFACE ENTRYPOINT ---

def query_llm(prompt, provider, api_key=None, model=None, system_prompt=None):
    """
    Unified entrypoint that routes requests based on provider.
    """
    # Merge system prompt with message for APIs if not supported natively
    full_prompt = prompt
    if system_prompt:
        full_prompt = f"System Instruction: {system_prompt}\n\nUser Message: {prompt}"
        
    if provider == "🌐 Gemini API (Cloud)":
        return query_gemini(full_prompt, api_key, model or "gemini-2.5-flash")
    elif provider == "🌐 OpenAI API (Cloud)":
        # OpenAI supports system instruction naturally if we pass it, but simple merge is robust
        return query_openai(full_prompt, api_key, model or "gpt-4o-mini")
    elif provider == "🌐 Groq API (Cloud)":
        return query_groq(full_prompt, api_key, model or "llama3-8b-8192")
    else: # Local Ollama
        return query_ollama(prompt, model or "qwen3.5:latest", system_prompt)

# --- PIPELINE ACTIONS ---

def generate_chunk_summary(chunk_text, provider, api_key=None, model=None):
    """
    Summarizes a single transcript chunk.
    """
    system_prompt = (
        "You are an expert academic assistant. Summarize the following lecture excerpt. "
        "Extract the main ideas, definitions, and key details. Be concise."
    )
    prompt = f"Summarize the following lecture transcript chunk:\n\n{chunk_text}"
    return query_llm(prompt, provider, api_key, model, system_prompt)

def generate_final_summary(summaries_list, provider, api_key=None, model=None):
    """
    Combines individual chunk summaries into a single comprehensive lecture summary.
    """
    combined_summaries = "\n\n".join([f"--- Section Summary ---\n{s}" for s in summaries_list])
    
    system_prompt = (
        "You are an expert academic writer. Create a comprehensive, well-structured lecture summary "
        "based on the section summaries provided. Organize the output with clear headings, subheadings, "
        "and bullet points. Use standard Markdown formatting."
    )
    
    prompt = (
        f"Below are section summaries from a long lecture. Combine them into a single, cohesive, "
        f"and structured lecture summary that contains:\n"
        f"1. Executive Summary: A high-level overview (1-2 paragraphs).\n"
        f"2. Core Concepts: Descriptions and definitions of key topics discussed.\n"
        f"3. Detailed Insights: Deep dive into the main takeaways.\n"
        f"4. Key Takeaways: Bullet points of the most critical learnings.\n\n"
        f"Section summaries:\n{combined_summaries}"
    )
    
    return query_llm(prompt, provider, api_key, model, system_prompt)

def extract_key_points_and_concepts(full_text, provider, api_key=None, model=None):
    """
    Extracts glossary, definitions, and takeaways.
    """
    system_prompt = (
        "You are an AI learning assistant. Analyze the lecture summary and extract the key terms, "
        "concepts, definitions, and main takeaway points. Format the output beautifully using Markdown."
    )
    
    prompt = (
        f"From the following lecture content, extract:\n"
        f"1. Key Concepts & Definitions: A glossary of technical terms or frameworks mentioned and their meanings.\n"
        f"2. Important Bullet Points: Core findings or lessons.\n"
        f"3. Practical Applications / Examples: Any examples given.\n\n"
        f"Lecture text:\n{full_text}"
    )
    
    return query_llm(prompt, provider, api_key, model, system_prompt)

def generate_flashcards(transcript_text, provider, api_key=None, model=None):
    """
    Generates Q&A study cards.
    """
    system_prompt = "You are an educational assistant. Generate study flashcards based on the lecture. All output must be in English."
    prompt = (
        f"Generate 5 to 7 high-quality study flashcards from this lecture content. "
        f"Each flashcard must have a 'Question' and an 'Answer'. Format them in Markdown like:\n"
        f"**Card 1**\n"
        f"- **Question**: [Clear question]\n"
        f"- **Answer**: [Detailed answer]\n\n"
        f"Lecture content:\n{transcript_text}"
    )
    return query_llm(prompt, provider, api_key, model, system_prompt)

def generate_learning_materials(full_transcript_text, provider, api_key=None, model=None):
    """
    Generates summary, key concepts, and study flashcards in a single LLM request to save API quota.
    Translates Hinglish/Hindi content to clear English.
    """
    system_prompt = (
        "You are an expert academic learning assistant. Your task is to analyze the lecture transcript "
        "and generate: (1) A comprehensive lecture summary, (2) A glossary of key concepts and definitions, "
        "and (3) A set of 5-7 revision flashcards.\n"
        "CRITICAL: Write all sections in clear, high-quality, academic English. Even if the lecture transcript "
        "contains Hindi, Hinglish, or mixed languages, translate everything to English. Do not leak Hindi words in your summaries."
    )
    
    prompt = (
        "Based on the following lecture transcript, generate the following three sections. "
        "Use '=== SECTION DIVIDER ===' as a delimiter between the sections.\n\n"
        "=== SECTION DIVIDER ===\n"
        "Generate a comprehensive, well-structured lecture summary. Organize the output with clear headings, "
        "subheadings, and bullet points. Use standard Markdown formatting.\n\n"
        "=== SECTION DIVIDER ===\n"
        "Generate a Key Concepts & Glossary section. Extract technical terms or frameworks mentioned and "
        "provide clear English definitions and examples. Use standard Markdown formatting.\n\n"
        "=== SECTION DIVIDER ===\n"
        "Generate 5 to 7 high-quality study flashcards. Format them exactly like this:\n"
        "**Card 1**\n"
        "- **Question**: [Clear question in English]\n"
        "- **Answer**: [Detailed answer in English]\n\n"
        f"Transcript:\n{full_transcript_text}"
    )
    
    response = query_llm(prompt, provider, api_key, model, system_prompt)
    
    # Parse the sections
    parts = re.split(r'(?i)(?:^|\n)(?:#*\s*)?===\s*SECTION\s*DIVIDER\s*===', response)
    
    summary = ""
    concepts = ""
    flashcards = ""
    
    cleaned_parts = [p.strip() for p in parts if p.strip()]
    
    # If the response template matched, we expect 3 or 4 parts (part 0 might be an intro)
    if len(cleaned_parts) == 3:
        summary = cleaned_parts[0]
        concepts = cleaned_parts[1]
        flashcards = cleaned_parts[2]
    elif len(cleaned_parts) >= 4:
        # Check if first part is a brief intro rather than the summary
        first_len = len(cleaned_parts[0])
        if first_len < 200 or "here is" in cleaned_parts[0].lower() or "transcript" in cleaned_parts[0].lower():
            summary = cleaned_parts[1]
            concepts = cleaned_parts[2]
            flashcards = cleaned_parts[3]
        else:
            summary = cleaned_parts[0]
            concepts = cleaned_parts[1]
            flashcards = cleaned_parts[2]
            
    # Fallback to manual parsing if splits did not yield enough sections
    if not summary or not concepts or not flashcards or len(cleaned_parts) < 3:
        print("Warning: LLM did not return all 3 sections separated by dividers. Running manual parse...")
        
        # 1. Look for the start of the Flashcards section
        idx_cards = -1
        card_keywords = ["flashcards", "cards", "flashcard 1", "card 1", "card 1:", "card 1 -"]
        for kw in card_keywords:
            # Match only at the start of a line to avoid matching in sentences
            pattern = r'(?im)^(?:\s*#+\s*|\s*\*\*?\s*)' + re.escape(kw) + r'\b'
            matches = list(re.finditer(pattern, response))
            if matches:
                # Must be located after at least 25% of the response
                for m in matches:
                    if m.start() > len(response) * 0.25:
                        idx_cards = m.start()
                        break
                if idx_cards != -1:
                    break
                    
        # 2. Look for the start of the Glossary/Key Concepts section
        idx_concepts = -1
        concept_keywords = ["key concepts", "glossary", "definitions", "concepts & definitions", "concepts and definitions"]
        for kw in concept_keywords:
            pattern = r'(?im)^(?:\s*#+\s*|\s*\*\*?\s*)' + re.escape(kw) + r'\b'
            matches = list(re.finditer(pattern, response))
            if matches:
                # Must be located after 10% of the response, and before flashcards (if found)
                for m in matches:
                    if m.start() > len(response) * 0.1 and (idx_cards == -1 or m.start() < idx_cards):
                        idx_concepts = m.start()
                        break
                if idx_concepts != -1:
                    break
                    
        if idx_concepts != -1 and idx_cards != -1:
            summary = response[:idx_concepts].strip()
            concepts = response[idx_concepts:idx_cards].strip()
            flashcards = response[idx_cards:].strip()
        elif idx_cards != -1:
            summary = response[:idx_cards].strip()
            concepts = "Key Concepts & Glossary section parsing failed."
            flashcards = response[idx_cards:].strip()
        elif idx_concepts != -1:
            summary = response[:idx_concepts].strip()
            concepts = response[idx_concepts:].strip()
            flashcards = "Flashcards not extracted."
        else:
            summary = response
            concepts = "Concepts not extracted."
            flashcards = "Flashcards not extracted."
            
    return {
        "summary": summary,
        "concepts": concepts,
        "flashcards": flashcards
    }
