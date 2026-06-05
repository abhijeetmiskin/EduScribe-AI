import os
import librosa

def get_audio_duration(filepath):
    """
    Get duration of audio file in seconds using librosa.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Audio file not found: {filepath}")
    try:
        return librosa.get_duration(path=filepath)
    except Exception as e:
        raise Exception(f"Failed to get audio duration: {str(e)}")

def validate_audio_file(filepath):
    """
    Validate that the file exists, is not empty, and can be loaded.
    """
    if not os.path.exists(filepath):
        return False, "File does not exist"
    if os.path.getsize(filepath) == 0:
        return False, "File is empty"
    try:
        # Just check if we can read the file header/properties
        duration = get_audio_duration(filepath)
        if duration <= 0:
            return False, "Audio duration is 0 or negative"
        return True, f"Valid audio file ({duration:.2f} seconds)"
    except Exception as e:
        return False, f"Invalid audio file: {str(e)}"
