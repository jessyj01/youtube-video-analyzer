import video_ingest

if __name__ == "__main__":
    url = input("Paste a YouTube URL: ")
 
    video_id = get_video_id(url)

    details = get_video_details(url)
    transcript = get_transcript(video_id)
    save_data(video_id, details, transcript)

    print("Title:", details["title"])
    print("Channel:", details["channel"])
    print("Duration (sec):", details["duration_seconds"])
    print("Transcript segments:", len(transcript))
