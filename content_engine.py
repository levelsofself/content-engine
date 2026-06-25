#!/usr/bin/env python3
"""
content_engine.py - reference implementation (sanitized).

Record a short video -> auto-clip -> auto-music -> host + post everywhere.
This is a reference skeleton. Bring your own API keys via environment variables.
No credentials, account IDs, or personal data are included.
"""
import os, sys, json, time, subprocess

VIZARD_API_KEY   = os.environ["VIZARD_API_KEY"]
POSTPEER_API_KEY = os.environ["POSTPEER_API_KEY"]
MUSIC_DIR        = os.environ.get("MUSIC_DIR", "./music")   # mood-tagged royalty-free tracks

VIZARD_BASE   = "https://elb-api.vizard.ai/hvizard-server-front/open-api/v1"
POSTPEER_BASE = "https://api.postpeer.dev/v1"


def _curl(method, url, headers, data=None):
    cmd = ["curl", "-s", "-X", method, url]
    for k, v in headers.items():
        cmd += ["-H", f"{k}: {v}"]
    if data is not None:
        cmd += ["--data", json.dumps(data)]
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def clip(video_url):
    """Send a cloud video URL to the clipper; return clips with scores + transcript."""
    r = _curl("POST", f"{VIZARD_BASE}/project/create",
              {"VIZARDAI_API_KEY": VIZARD_API_KEY, "Content-Type": "application/json"},
              {"lang": "auto", "preferLength": [0], "videoUrl": video_url,
               "videoType": 3, "ratioOfClip": 1, "subtitleSwitch": 1, "headlineSwitch": 1})
    pid = json.loads(r)["projectId"]
    while True:
        q = json.loads(_curl("GET", f"{VIZARD_BASE}/project/query/{pid}",
                             {"VIZARDAI_API_KEY": VIZARD_API_KEY}))
        if q.get("code") == 2000:
            return q["videos"]
        time.sleep(30)


def pick_music(topics):
    """Map clip topics to a mood, return a track path from your library."""
    text = " ".join(topics).lower()
    if any(w in text for w in ["calm", "meditation", "rest"]):
        mood = "calm"
    elif any(w in text for w in ["energy", "movement", "fitness"]):
        mood = "uplifting"
    else:
        mood = "light"
    return os.path.join(MUSIC_DIR, f"{mood}.mp3")  # expects uplifting.mp3 / calm.mp3 / light.mp3


def add_music(in_mp4, music_mp3, out_mp4):
    """Mix a low-volume, ducked music bed under the voice with ffmpeg."""
    subprocess.run([
        "ffmpeg", "-y", "-i", in_mp4, "-i", music_mp3,
        "-filter_complex",
        "[1:a]volume=0.25[m];[0:a][m]sidechaincompress=threshold=0.03:ratio=8[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-shortest", out_mp4
    ], capture_output=True)


def upload(path):
    """Presigned upload -> returns a public URL for the media."""
    meta = json.loads(_curl("POST", f"{POSTPEER_BASE}/media/upload",
        {"x-access-key": POSTPEER_API_KEY, "Content-Type": "application/json"},
        {"filename": os.path.basename(path), "mimeType": "video/mp4"}))["data"]
    subprocess.run(["curl", "-s", "-X", "PUT", meta["uploadUrl"],
                    "--data-binary", f"@{path}", "-H", "Content-Type: video/mp4"])
    return meta["publicUrl"]


def post(caption, media_url, platforms, publish=False):
    """Stage by default; publish=True actually posts to all platforms."""
    body = {"content": caption, "mediaItems": [{"type": "video", "url": media_url}],
            "platforms": platforms, "publishNow": True}
    if not publish:
        json.dump(body, open("staged-post.json", "w"), indent=2)
        print("STAGED -> staged-post.json (review, then publish with --publish)")
        return
    print(_curl("POST", f"{POSTPEER_BASE}/posts",
                {"x-access-key": POSTPEER_API_KEY, "Content-Type": "application/json"}, body))


def run(video_url, publish=False, music=True):
    clips = sorted(clip(video_url), key=lambda c: float(c["viralScore"]), reverse=True)
    best = clips[0]
    subprocess.run(["curl", "-sL", "-o", "clip.mp4", best["videoUrl"]])  # download
    out = "clip.mp4"
    if music:
        topics = json.loads(best.get("relatedTopic", "[]"))
        add_music("clip.mp4", pick_music(topics), "clip_music.mp4")
        out = "clip_music.mp4"
    url = upload(out)
    caption = best["title"] + "\n\n#YourBrand"
    platforms = json.loads(os.environ.get("PLATFORMS_JSON", "[]"))  # your connected accounts
    post(caption, url, platforms, publish=publish)


if __name__ == "__main__":
    run(sys.argv[1], publish="--publish" in sys.argv, music="--no-music" not in sys.argv)
