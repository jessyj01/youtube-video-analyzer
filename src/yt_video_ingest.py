"""
Everything that happens AFTER a YouTube URL has been validated:
fetch metadata, fetch transcript, save to disk — plus a pipeline
function that chains validation + all three steps together.
"""

import json
from pathlib import Path

import yt_dlp
from yt_dlp.utils import DownloadError
from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled

from .result import make_result
from .yt_validation import validate_youtube_url


def get_video_details(url):
    """
    yt-dlp's own DownloadError already tells us if a video is private,
    deleted, or region-blocked — no separate existence check needed.
    """
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(url, download=False)

        return make_result(True, data={
            "title": info.get("title"),
            "channel": info.get("uploader"),
            "duration_seconds": info.get("duration"),
        })

    except DownloadError as e:
        return make_result(False, error_code="VIDEO_UNAVAILABLE", reason=str(e))


def get_transcript(video_id):
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id).to_raw_data()
        return make_result(True, data={"transcript": transcript})

    except NoTranscriptFound:
        return make_result(False, error_code="NO_TRANSCRIPT", reason="No English transcript available.")
    except TranscriptsDisabled:
        return make_result(False, error_code="TRANSCRIPTS_DISABLED", reason="Captions are disabled for this video.")


def save_data(video_id, details, transcript):
    data = {"video_id": video_id, **details, "transcript": transcript}

    data_folder = Path("data")
    data_folder.mkdir(exist_ok=True)
    json_path = data_folder / f"{video_id}.json"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    return str(json_path)


# ---------------------------------------------------------------------------
# Pipeline: validate -> metadata -> transcript -> save
# Stops at the first failure and reports exactly which stage failed.
# ---------------------------------------------------------------------------
def process_youtube_url(url):
    validation = validate_youtube_url(url)
    if not validation["success"]:
        return {"stage_failed": "validation", "error": validation}

    video_id = validation["data"]["video_id"]

    metadata = get_video_details(url)
    if not metadata["success"]:
        return {"stage_failed": "metadata", "error": metadata}

    transcript_result = get_transcript(video_id)
    if not transcript_result["success"]:
        return {"stage_failed": "transcript", "error": transcript_result}

    details = metadata["data"]
    transcript = transcript_result["data"]["transcript"]
    json_path = save_data(video_id, details, transcript)

    return {
        "stage_failed": None,
        "video_id": video_id,
        "details": details,
        "transcript": transcript,
        "json_path": json_path,
    }