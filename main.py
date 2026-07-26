from src.yt_video_ingest import process_youtube_url

if __name__ == "__main__":
    url = input("Paste a YouTube URL: ")

    result = process_youtube_url(url)

    if result["stage_failed"]:
        err = result["error"]
        print(f"\n[Failed at: {result['stage_failed']}] ({err['error_code']}) {err['reason']}")
        exit()

    print("\n" + "=" * 50)
    print("        AI VIDEO ASSISTANT")
    print("=" * 50)
    print("✓ Video processed successfully\n")
    print(f"Title      : {result['details']['title']}")
    print(f"Channel    : {result['details']['channel']}")
    print(f"Duration   : {result['details']['duration_seconds']}")
    print(f"Transcript : {len(result['transcript'])} segments")
    print(f"Saved File : {result['json_path']}")
    print("=" * 50)
    print("Phase 1 Completed Successfully")
    print("=" * 50)