"""
YouTube URL validation only. No network calls here — just checking that
the URL is shaped correctly and pulling out a video ID.

Uses urlparse/parse_qs instead of a single regex, so it correctly handles
every common YouTube URL shape rather than just watch?v= and youtu.be/:
    - youtube.com/watch?v=VIDEO_ID
    - youtu.be/VIDEO_ID
    - youtube.com/shorts/VIDEO_ID
    - youtube.com/embed/VIDEO_ID
"""

import re
from urllib.parse import urlparse, parse_qs

from .result import make_result

SUPPORTED_DOMAINS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
}

# A real YouTube video ID is always exactly 11 characters: letters, digits, _ or -
VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


def _validate_id(video_id, video_type):
    """Shared final check once we've pulled a candidate ID out of any URL shape."""
    if not video_id or not VIDEO_ID_PATTERN.match(video_id):
        return make_result(False, error_code="INVALID_VIDEO_ID", reason="Video ID missing or malformed.")
    return make_result(True, data={"video_id": video_id, "video_type": video_type})


def validate_youtube_url(url):
    if not url:
        return make_result(False, error_code="EMPTY_URL", reason="URL is empty.")

    try:
        parsed = urlparse(url.strip())
    except Exception:
        return make_result(False, error_code="PARSE_ERROR", reason="Could not parse this as a URL.")

    if parsed.scheme not in ("http", "https"):
        return make_result(False, error_code="INVALID_SCHEME", reason="URL must start with http:// or https://.")

    domain = parsed.netloc.lower()
    if domain not in SUPPORTED_DOMAINS:
        return make_result(False, error_code="INVALID_DOMAIN", reason=f"'{domain}' is not a supported YouTube domain.")

    # youtu.be/VIDEO_ID
    if domain == "youtu.be":
        video_id = parsed.path.strip("/")
        return _validate_id(video_id, "video")

    # youtube.com/watch?v=VIDEO_ID
    if parsed.path == "/watch":
        video_id = parse_qs(parsed.query).get("v", [None])[0]
        return _validate_id(video_id, "video")

    # youtube.com/shorts/VIDEO_ID
    if parsed.path.startswith("/shorts/"):
        parts = parsed.path.split("/")
        video_id = parts[2] if len(parts) > 2 else None
        return _validate_id(video_id, "short")

    # youtube.com/embed/VIDEO_ID
    if parsed.path.startswith("/embed/"):
        parts = parsed.path.split("/")
        video_id = parts[2] if len(parts) > 2 else None
        return _validate_id(video_id, "video")

    return make_result(False, error_code="UNSUPPORTED_URL", reason="This YouTube URL format isn't supported yet.")