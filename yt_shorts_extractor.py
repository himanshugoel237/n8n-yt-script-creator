import sys
import re
import json

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    print(json.dumps({"error": "Required library 'youtube-transcript-api' is not installed."}))
    sys.exit(1)

def extract_video_id(url):
    pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11}).*'
    match = re.search(pattern, url)
    if match:
        return match.group(1)
    if len(url) == 11 and re.match(r'^[0-9A-Za-z_-]{11}$', url):
        return url
    return None

def extract_transcript(url_or_id):
    video_id = extract_video_id(url_or_id)
    if not video_id:
        return None

    try:
        transcript_list = YouTubeTranscriptApi().list(video_id)
        try:
            target_transcript = transcript_list.find_transcript(['en'])
        except:
            target_transcript = list(transcript_list)[0]
            
        transcript_obj = target_transcript.fetch()
        raw_text = " ".join([snippet.text for snippet in transcript_obj.snippets])
        text_formatted = re.sub(r'\s+', ' ', raw_text).strip()
        return text_formatted
    except Exception as e:
        return f"[Error: {str(e)}]"

if __name__ == "__main__":
    if len(sys.argv) < 4:
        # Standard mode
        url = sys.argv[1]
        print(json.dumps({"success": True, "transcript": extract_transcript(url)}))
        sys.exit(0)
        
    # Batch mode for n8n execution nodes
    # Usage: python yt_shorts_extractor.py "url1,url2" "transcript_key" "count_key"
    urls = sys.argv[1].split(',')
    transcript_key = sys.argv[2]
    count_key = sys.argv[3]
    
    transcripts = []
    valid_urls = 0
    for u in urls:
        u = u.strip()
        if not u: continue
        valid_urls += 1
        
        res = extract_transcript(u)
        if res:
            transcripts.append(res)
        else:
            transcripts.append(f"[Error extracting: {u}]")
            
    # Output perfectly formatted JSON so n8n Execute Command JSON parser grasps it entirely
    print(json.dumps({
        transcript_key: "\n---\n".join(transcripts),
        count_key: valid_urls
    }))
