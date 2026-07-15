import re
import requests

def get_video_id(url):
    
    """
    Extracts the YouTube video ID from a URL and validates that the video exists.

    Returns:
        str : Valid video ID
        None: If the URL is invalid or the video is unavailable
    """
        
    match = re.search(r"(?:v=|youtu\.be/)([0-9A-Za-z_-]{11})" , url)
    
    if not match:
        print("Invalid YouTube URL.")
        return None
    
    video_id = match.group(1)
    status = check_video_existence(video_id)
    return video_id if status =="public" else None
        


#test the video id
def check_video_existence(video_id):
    
    """
    Checks whether the YouTube video is accessible.

    Returns:
        "public"  : Video exists and is publicly accessible
        "private" : Video is private or age restricted 
        "deleted" : Video doesn't exist or has been removed
        None       : Network or unknown error
    """
    
    url = f"https://www.youtube.com/watch?v={video_id}"
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            return "public"
        if response.status_code == 401:
            print ("Its a private video")
            return "private"
        if response.status_code == 404:
            print("Video not found or has been removed.")
            return "deleted"
        
        print( f"Unknown Status (HTTP {response.status_code})")
        return None

    except requests.RequestException as e:
        print(f"Network Error: {e}")
        return None
    

# -------------------- How yt-dlp Works --------------------
#
# with yt_dlp.YoutubeDL(...) as ydl:
#   - Creates a YoutubeDL session using a context manager.
#   - The context manager automatically cleans up resources when
#     the block finishes, even if an exception occurs.
#
# Options:
#   quiet=True
#       -> Suppresses yt-dlp's logs and progress messages.
#
#   skip_download=True
#       -> Fetches only the video's metadata without downloading
#          the actual video.
#
# ydl.extract_info(url, download=False):
#   - Sends a request to YouTube and returns a dictionary
#     containing the video's metadata.
#   - download=False ensures only metadata is retrieved.
#
# Common metadata fields:
#   title, uploader, duration, description, upload_date,
#   thumbnails, subtitles, view_count, formats, etc.
#
# info.get("key"):
#   - Safely retrieves a value from the metadata dictionary.
#   - Returns None if the key doesn't exist instead of raising
#     a KeyError, making the code more robust.
# -----------------------------------------------------------


def get_video_details(url):
    with yt_dlp.YoutubeDL({"quiet": True, "skip_download": True}) as ydl:
        info = ydl.extract_info(url, download=False)
    return {
        "title": info.get("title"),
        "channel": info.get("uploader"),
        "duration_seconds": info.get("duration"),
    }

# ---------------- Transcript API ----------------
#
# api = YouTubeTranscriptApi()
#   - Creates an instance of the YouTube Transcript API client.
#   - In newer versions of the library, you must create an object
#     first before calling its methods (older versions allowed
#     direct method calls).
#
# api.fetch(video_id)
#   - Requests the transcript for the specified YouTube video ID.
#   - Returns a Transcript object, not a regular Python list.
#
# transcript.to_raw_data()
#   - Converts the Transcript object into a standard Python list
#     of dictionaries.
#   - This makes the transcript easy to work with, such as:
#       • Looping through each caption
#       • Saving as JSON
#       • Processing with Python code
#
# Each transcript entry contains fields like:
#   text  -> Caption text
#   start -> Start time of the caption (in seconds)
#   duration -> How long the caption is displayed (in seconds)
# ------------------------------------------------

def get_transcript(video_id):
    api = YouTubeTranscriptApi()
    return api.fetch(video_id).to_raw_data()

# ---------------- Save Data ----------------
#
# Combines the video ID, metadata, and transcript into a single dictionary.
# **details unpacks all key-value pairs from the metadata dictionary.
#
# Creates a JSON file named <video_id>.json and saves the combined data.
# The 'with' statement ensures the file is automatically closed after
# writing, even if an error occurs.
#
# json.dump() writes the dictionary to the file, and indent=2 formats
# the JSON with proper indentation, making it easy to read.
# -------------------------------------------

def save_data(video_id, details, transcript):
    data = {"video_id": video_id, **details, "transcript": transcript}
    filename = f"{video_id}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Saved to {filename}")

