import re
import yt_dlp
import traceback


from urllib.parse import urlparse, parse_qs


from youtube_transcript_api import (
    YouTubeTranscriptApi,
)


from youtube_transcript_api._errors import (
    NoTranscriptFound,
    TranscriptsDisabled,
)


# =====================================================
# URL VALIDATION
# =====================================================


SUPPORTED_DOMAINS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
}


VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


def _validation_result(
    is_valid,
    video_id=None,
    video_type=None,
    reason=None,
    error_code=None,
):
    return {
        "is_valid": is_valid,
        "video_id": video_id,
        "video_type": video_type,
        "reason": reason,
        "error_code": error_code,
    }


def _validate_video_id(video_id: str, video_type: str):

    if not video_id:
        return _validation_result(
            False,
            reason="Video ID missing",
            error_code="INVALID_VIDEO_ID",
        )

    if not VIDEO_ID_PATTERN.match(video_id):
        return _validation_result(
            False,
            reason="Invalid Video ID format",
            error_code="INVALID_VIDEO_ID",
        )

    return _validation_result(
        True,
        video_id=video_id,
        video_type=video_type,
    )


def validate_youtube_url(url: str):

    if not url:
        return _validation_result(
            False,
            reason="URL is empty",
            error_code="EMPTY_URL",
        )

    try:
        parsed = urlparse(url.strip())
    except Exception:
        return _validation_result(
            False,
            reason="Unable to parse URL",
            error_code="PARSE_ERROR",
        )

    if parsed.scheme not in ("http", "https"):
        return _validation_result(
            False,
            reason="Invalid URL scheme",
            error_code="INVALID_SCHEME",
        )

    domain = parsed.netloc.lower()

    if domain not in SUPPORTED_DOMAINS:
        return _validation_result(
            False,
            reason="Unsupported domain",
            error_code="INVALID_DOMAIN",
        )

    # youtu.be/<id>

    if domain == "youtu.be":

        video_id = parsed.path.strip("/")

        return _validate_video_id(video_id, "video")

    # youtube.com/watch?v=<id>

    if parsed.path == "/watch":

        query = parse_qs(parsed.query)

        video_id = query.get("v", [None])[0]

        return _validate_video_id(video_id, "video")

    # youtube.com/shorts/<id>

    if parsed.path.startswith("/shorts/"):

        parts = parsed.path.split("/")

        video_id = parts[2] if len(parts) > 2 else None

        return _validate_video_id(video_id, "short")

    # youtube.com/embed/<id>

    if parsed.path.startswith("/embed/"):

        parts = parsed.path.split("/")

        video_id = parts[2] if len(parts) > 2 else None

        return _validate_video_id(video_id, "video")

    return _validation_result(
        False,
        reason="Unsupported YouTube URL",
        error_code="INVALID_URL",
    )


# =====================================================
# METADATA
# =====================================================


def _metadata_result(
    success,
    video_id,
    title=None,
    duration_seconds=None,
    channel=None,
    thumbnail=None,
    error_code=None,
    reason=None,
):
    return {
        "success": success,
        "video_id": video_id,
        "title": title,
        "duration_seconds": duration_seconds,
        "channel": channel,
        "thumbnail": thumbnail,
        "error_code": error_code,
        "reason": reason,
    }


def fetch_video_metadata(video_id: str):

    url = f"https://www.youtube.com/watch?v={video_id}"

    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "no_warnings": True,
    }

    try:

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:

            info = ydl.extract_info(url, download=False)

        return _metadata_result(
            success=True,
            video_id=video_id,
            title=info.get("title"),
            duration_seconds=info.get("duration"),
            channel=info.get("uploader"),
            thumbnail=info.get("thumbnail"),
        )

    except yt_dlp.utils.DownloadError as ex:

        return _metadata_result(
            False,
            video_id,
            error_code="VIDEO_UNAVAILABLE",
            reason=str(ex),
        )

    except Exception as ex:

        return _metadata_result(
            False,
            video_id,
            error_code="UNKNOWN_ERROR",
            reason=str(ex),
        )


# =====================================================
# TRANSCRIPT
# =====================================================


# def _transcript_result(
#     success,
#     video_id,
#     transcript=None,
#     language=None,
#     statistics=None,
#     error_code=None,
#     reason=None,
# ):
#     return {
#         "success": success,
#         "video_id": video_id,
#         "language": language,
#         "statistics": statistics,
#         "transcript": transcript,
#         "error_code": error_code,
#         "reason": reason,
#     }
def _transcript_result(
    success,
    video_id,
    transcript=None,
    language=None,
    error_code=None,
    reason=None,
):
    return {
        "success": success,
        "video_id": video_id,
        "language": language,
        "transcript": transcript,
        "error_code": error_code,
        "reason": reason,
    }


# def fetch_transcript(video_id: str):


#     try:


#         api = YouTubeTranscriptApi()


#         fetched_transcript = api.fetch(
#             video_id,
#             languages=["en"],
#         )


#         full_transcript = "\n\n".join(
#          snippet.text.strip()
#           for snippet in fetched_transcript
#         )


#         if not full_transcript.strip():


#           return _transcript_result(
#              False,


#              video_id,


#              error_code="EMPTY_TRANSCRIPT",


#              reason="Transcript is empty.",
#        )


#         return _transcript_result(


#             success=True,


#             video_id=video_id,


#             language=fetched_transcript.language,


#             transcript=full_transcript,


#             statistics={
#                 "segments": len(fetched_transcript),
#                 "characters": len(full_transcript),
#                 "is_generated": fetched_transcript.is_generated,
#                 "language_code": fetched_transcript.language_code,
#             }


#         )


#     except NoTranscriptFound:


#         return _transcript_result(
#             False,
#             video_id,
#             error_code="NO_TRANSCRIPT",
#             reason="English transcript not available.",
#         )


#     except TranscriptsDisabled:


#         return _transcript_result(
#             False,
#             video_id,
#             error_code="TRANSCRIPTS_DISABLED",
#             reason="Transcript disabled.",
#         )


#     # except Exception as ex:


#     #     return _transcript_result(
#     #         False,
#     #         video_id,
#     #         error_code="UNKNOWN_ERROR",
#     #         reason=str(ex),
#     #     )
#     except Exception as ex:


#     traceback.print_exc()


#     return _transcript_result(
#         False,
#         video_id,
#         error_code="UNKNOWN_ERROR",
#         reason=str(ex),
#     )


def fetch_transcript(video_id: str):

    try:
        api = YouTubeTranscriptApi()

        fetched = api.fetch(
            video_id,
            languages=["en"],
        )

        transcript = "\n\n".join(
            snippet.text.replace("\n", " ").strip()
            for snippet in fetched
        )

        return _transcript_result(
            success=True,
            video_id=video_id,
            language=fetched.language,
            transcript=transcript,
        )

    except NoTranscriptFound:
        return _transcript_result(
            False,
            video_id,
            error_code="NO_TRANSCRIPT",
            reason="English transcript not found.",
        )

    except TranscriptsDisabled:
        return _transcript_result(
            False,
            video_id,
            error_code="TRANSCRIPTS_DISABLED",
            reason="Transcript disabled.",
        )

    except Exception as ex:
        return _transcript_result(
            False,
            video_id,
            error_code="UNKNOWN_ERROR",
            reason=str(ex),
        )


# =====================================================
# PIPELINE
# =====================================================


def process_youtube_url(url: str):

    validation = validate_youtube_url(url)

    if not validation["is_valid"]:

        return {


            "stage_failed": "validation",


            "video_id": validation["video_id"],


            "validation": validation,


            "metadata": None,


            "transcript": None,


        }

    metadata = fetch_video_metadata(validation["video_id"])

    if not metadata["success"]:

        return {


            "stage_failed": "metadata",


            "validation": validation,


            "metadata": metadata,


            "transcript": None,


        }

    transcript = fetch_transcript(validation["video_id"])

    if not transcript["success"]:

        return {


            "stage_failed": "transcript",


            "validation": validation,


            "metadata": metadata,


            "transcript": transcript,


        }

    return {


        "stage_failed": None,


        "validation": validation,


        "metadata": metadata,


        "transcript": transcript,


    }


# =====================================================
# TEST
# =====================================================
if __name__ == "__main__":

    test_urls = [


        # "https://youtube.com/shorts/48BnYG54694?si=5Dcmw_0aVOtKmEQx",
        # "https://youtu.be/O8_isifBeKk?si=KMI7X4_xIimRU-uw",
        "https://youtube.com/shorts/FAx8Zt0xGQ4?si=IDCEeoK7nHtzT6Xi",
        "https://youtu.be/0-_js3fzvys?si=LfSP8OFkMbJAyBFc",
        #  "https://youtube.com/shorts/7XoPJY-VM-A?si=Z5NVkuGqpSqUs2QG",
        #  "https://vimeo.com/12345",


    ]

    for url in test_urls:

        result = process_youtube_url(url)

        print("\n" + "=" * 80)
        print("URL:", url)
        print("Stage Failed:", result["stage_failed"])

        print("\nValidation")
        print(result["validation"])

        print("\nMetadata")
        print(result["metadata"])

        print("\nTranscript")

        if result["transcript"]:

            # print(
            #     "Segments:",
            #     result["transcript"]["statistics"]["segments"]
            #     if result["transcript"]["statistics"]
            #     else 0,
            # )

            # print(
            #     "Characters:",
            #     result["transcript"]["statistics"]["characters"]
            #     if result["transcript"]["statistics"]
            #     else 0,
            # )

            print("\nTranscript")

            if result["transcript"]["success"]:

                print("Language:", result["transcript"]["language"])

                print("\n")

                print(result["transcript"]["transcript"])

            else:

                print("Transcript Error:")

                print(result["transcript"]["reason"])
