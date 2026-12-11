import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

API_KEY = os.getenv("YOUTUBE_API_KEY")
if not API_KEY:
    sys.exit("Missing YOUTUBE_API_KEY. Add it as a GitHub Actions repository secret.")

QUERIES = [
    "viral comedy shorts", "viral funny moments shorts", "viral sports shorts",
    "viral gaming shorts", "AI technology shorts", "interesting facts shorts",
    "mystery facts shorts", "cute animals shorts", "motivation shorts",
    "educational shorts", "food shorts", "life hacks shorts",
    "trending dance shorts", "viral science shorts"
]

BASE = "https://www.googleapis.com/youtube/v3/"
published_after = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat(timespec="seconds").replace("+00:00", "Z")

def api_get(endpoint, params):
    params = dict(params)
    params["key"] = API_KEY
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "FreeViralRadar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

found = {}
for query in QUERIES:
    try:
        result = api_get("search", {
            "part": "snippet", "type": "video", "videoDuration": "short",
            "order": "viewCount", "maxResults": 10, "q": query,
            "publishedAfter": published_after, "regionCode": "IN"
        })
        for item in result.get("items", []):
            video_id = item.get("id", {}).get("videoId")
            if video_id:
                found[video_id] = item.get("snippet", {})
    except Exception as exc:
        print(f"Search failed for {query!r}: {exc}")

rows = []
ids = list(found)
for start in range(0, len(ids), 50):
    try:
        details = api_get("videos", {
            "part": "snippet,statistics,contentDetails",
            "id": ",".join(ids[start:start+50])
        })
        for video in details.get("items", []):
            vid = video["id"]
            sn = video.get("snippet", {})
            st = video.get("statistics", {})
            rows.append({
                "title": sn.get("title", ""),
                "channel": sn.get("channelTitle", ""),
                "published_at": sn.get("publishedAt", ""),
                "views": int(st.get("viewCount", 0)),
                "likes": int(st.get("likeCount", 0)) if "likeCount" in st else "",
                "url": f"https://www.youtube.com/watch?v={vid}",
                "video_id": vid
            })
    except Exception as exc:
        print(f"Could not fetch video statistics: {exc}")

rows.sort(key=lambda x: x["views"], reverse=True)
checked = datetime.now(timezone.utc).astimezone().isoformat(timespec="minutes")

with open("latest-results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["title", "channel", "published_at", "views", "likes", "url", "video_id"])
    writer.writeheader()
    writer.writerows(rows)

with open("latest-report.md", "w", encoding="utf-8") as f:
    f.write("# Free Viral Radar report\n\n")
    f.write(f"- Checked: {checked}\n- Region: India\n- Window: last 7 days\n- Videos found: {len(rows)}\n\n")
    f.write("> Discovery report only. Search results are not an exhaustive platform-wide ranking. Views do not grant reuse rights.\n\n")
    f.write("| Rank | Views | Video | Channel | Published |\n|---:|---:|---|---|---|\n")
    for rank, row in enumerate(rows[:50], 1):
        title = row["title"].replace("|", "\\|").replace("\n", " ")
        channel = row["channel"].replace("|", "\\|")
        f.write(f'| {rank} | {row["views"]:,} | [{title}]({row["url"]}) | {channel} | {row["published_at"][:10]} |\n')
    if not rows:
        f.write("\nNo results were returned. Check the API key, API enablement, and quota.\n")
print(f"Created report with {len(rows)} videos.")
