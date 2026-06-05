import json
from src.chunker import format_time
from src.summarizer import query_llm

def generate_chapter_heading(chunk_text, start_time, end_time, provider, api_key=None, model=None):
    """
    Asks the LLM to generate a concise, single-sentence chapter title (max 8-10 words) for a chunk.
    """
    system_prompt = (
        "You are an editor. Read the lecture segment and return a single short title "
        "or chapter heading (max 8 words) describing the main topic discussed in English. "
        "Do not include quotes, preamble, intro, or timestamps. Return ONLY the title in English."
    )
    
    prompt = f"Lecture segment transcript:\n{chunk_text}\n\nChapter Title:"
    
    title = query_llm(prompt, provider, api_key, model, system_prompt)
    
    # Strip quotes and standard prefixes if LLM adds them
    title = title.strip().strip('"').strip("'")
    if ":" in title and title.split(":")[0].strip().lower() in ["chapter", "title", "heading", "summary"]:
        title = ":".join(title.split(":")[1:]).strip()
        
    return title

def generate_timeline(chunks, provider, api_key=None, model=None, progress_callback=None):
    """
    Generates the entire timeline in a single LLM request to avoid rate limits (429) and translate Hinglish.
    """
    sections_input = []
    for i, chunk in enumerate(chunks):
        sections_input.append({
            "index": i + 1,
            "start_time": chunk["start_time"],
            "end_time": chunk["end_time"],
            "formatted_start": format_time(chunk["start_time"]),
            "text": chunk["text"]
        })
        
    prompt = (
        "You are an expert academic editor. Below is a list of sequential lecture transcript segments "
        "(which may contain a mix of English and Hindi/Hinglish).\n"
        "For each segment, generate:\n"
        "1. A concise, professional chapter title in English (max 8 words).\n"
        "2. A brief summary of the segment in English (1-2 sentences). Translate any Hindi/Hinglish content into clear English.\n\n"
        "Your response MUST be a valid JSON array of objects matching this schema exactly:\n"
        "[\n"
        "  {\n"
        "    \"index\": 1,\n"
        "    \"title\": \"Chapter Title in English\",\n"
        "    \"summary\": \"Chapter Summary in English\"\n"
        "  }\n"
        "]\n"
        "Do not include any markdown formatting (like ```json), introduction, or explanation. Return ONLY the raw JSON string.\n\n"
        f"Segments:\n{json.dumps(sections_input, ensure_ascii=False)}"
    )
    
    try:
        response = query_llm(prompt, provider, api_key, model)
        cleaned_response = response.strip()
        
        # Remove markdown code blocks if any
        if cleaned_response.startswith("```"):
            lines = cleaned_response.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            cleaned_response = "\n".join(lines).strip()
            
        results = json.loads(cleaned_response)
        timeline = []
        
        for i, chunk in enumerate(chunks):
            item_data = None
            if isinstance(results, list):
                for item in results:
                    if item.get("index") == i + 1:
                        item_data = item
                        break
                if not item_data and i < len(results):
                    item_data = results[i]
                    
            title = item_data.get("title", f"Lecture Section {i+1}") if item_data else f"Lecture Section {i+1}"
            summary = item_data.get("summary", chunk["text"][:250]) if item_data else chunk["text"][:250]
            
            # Clean up the output title and summary
            title = title.strip().strip('"').strip("'")
            summary = summary.strip().strip('"').strip("'")
            
            timeline.append({
                "start_time": chunk["start_time"],
                "end_time": chunk["end_time"],
                "formatted_start": format_time(chunk["start_time"]),
                "formatted_end": format_time(chunk["end_time"]),
                "title": title,
                "summary": summary
            })
        return timeline
        
    except Exception as e:
        print(f"Failed to generate timeline in unified call: {e}. Falling back to default sections.")
        timeline = []
        for i, chunk in enumerate(chunks):
            timeline.append({
                "start_time": chunk["start_time"],
                "end_time": chunk["end_time"],
                "formatted_start": format_time(chunk["start_time"]),
                "formatted_end": format_time(chunk["end_time"]),
                "title": f"Lecture Section {i+1}",
                "summary": chunk["text"][:250] + "..." if len(chunk["text"]) > 250 else chunk["text"]
            })
        return timeline
