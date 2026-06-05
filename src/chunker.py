def chunk_transcript(segments, word_limit=1000):
    """
    Groups Whisper segments into chunks based on word limit.
    Preserves segment boundaries and captures start/end timestamps for each chunk.
    
    Args:
        segments (list): List of dicts with 'start', 'end', and 'text' keys.
        word_limit (int): Targeted maximum words per chunk.
        
    Returns:
        list of dicts containing 'start_time', 'end_time', and 'text'.
    """
    if not segments:
        return []
        
    chunks = []
    current_segments = []
    current_word_count = 0
    
    for segment in segments:
        text = segment.get("text", "")
        word_count = len(text.split())
        
        # If adding this segment goes over the limit, save current chunk (if not empty)
        if current_word_count + word_count > word_limit and current_segments:
            start_time = current_segments[0]["start"]
            end_time = current_segments[-1]["end"]
            chunk_text = " ".join([s["text"] for s in current_segments])
            
            chunks.append({
                "start_time": start_time,
                "end_time": end_time,
                "text": chunk_text
            })
            
            current_segments = []
            current_word_count = 0
            
        current_segments.append(segment)
        current_word_count += word_count
        
    # Flush remaining segments
    if current_segments:
        start_time = current_segments[0]["start"]
        end_time = current_segments[-1]["end"]
        chunk_text = " ".join([s["text"] for s in current_segments])
        
        chunks.append({
            "start_time": start_time,
            "end_time": end_time,
            "text": chunk_text
        })
        
    return chunks

def format_time(seconds):
    """
    Helper function to format seconds into HH:MM:SS or MM:SS.
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"
