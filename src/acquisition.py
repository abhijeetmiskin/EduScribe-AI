import os
import yt_dlp
import re

def get_video_id(url):
    """
    Extracts the video ID from a YouTube URL.
    """
    patterns = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([^&\s?]+)',
        r'(?:https?://)?(?:www\.)?youtu\.be/([^&\s?]+)',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([^&\s?]+)',
        r'(?:https?://)?(?:www\.)?youtube\.com/v/([^&\s?]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            video_id = match.group(1)
            if len(video_id) >= 11:
                return video_id[:11]
    return None

def get_video_info(url):
    """
    Extracts metadata for a YouTube video.
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'retries': 5,
        'source_address': '0.0.0.0', # Force IPv4 to avoid IPv6 getaddrinfo DNS resolution issues
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            return {
                'id': info.get('id'),
                'title': info.get('title'),
                'duration': info.get('duration'), # in seconds
                'thumbnail': info.get('thumbnail'),
                'description': info.get('description'),
                'channel': info.get('uploader'),
                'view_count': info.get('view_count'),
                'webpage_url': info.get('webpage_url')
            }
        except Exception as e:
            raise Exception(f"Failed to get video info: {str(e)}")

def download_audio(url, output_dir="downloads", progress_callback=None):
    """
    Downloads audio from a YouTube video and saves it as mp3.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    video_id = get_video_id(url)
    if not video_id:
        raise ValueError("Invalid YouTube URL")
        
    output_template = os.path.join(output_dir, f"{video_id}.%(ext)s")
    final_filepath = os.path.join(output_dir, f"{video_id}.mp3")
    
    # If file already exists, don't download it again
    if os.path.exists(final_filepath):
        return final_filepath, True # (filepath, was_cached)

    def ytdl_hook(d):
        if progress_callback and d.get('status') == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
            downloaded = d.get('downloaded_bytes') or 0
            if total > 0:
                percent = downloaded / total
                progress_callback(percent)

    ydl_opts = {
        'format': 'worstaudio/worst',
        'outtmpl': output_template,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'progress_hooks': [ytdl_hook],
        'quiet': True,
        'no_warnings': True,
        'nocheckcertificate': True,
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'web']
            }
        },
        'retries': 10,
        'fragment_retries': 10,
        'source_address': '0.0.0.0', # Force IPv4 to avoid IPv6 getaddrinfo DNS resolution issues
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            ydl.download([url])
            return final_filepath, False
        except Exception as e:
            raise Exception(f"Failed to download audio: {str(e)}")
