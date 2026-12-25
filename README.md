# bidmyrank-youtube-automation

Automates uploading a daily ~20s YouTube Short promoting https://bidmyrank.com (twice per day) via GitHub Actions.

## How it works
- Generates a 20s 1080x1920 MP4 (title + tagline + CTA) using `ffmpeg` and a small Python script.
- Uploads to YouTube as a **Short** using the YouTube Data API v3 (OAuth refresh token).
- Runs on a schedule (2x daily) and can be triggered manually.

## Setup (one-time)
1. Create a Google Cloud project, enable **YouTube Data API v3**, and create OAuth credentials (Desktop app).
2. Obtain a **refresh token** for the channel (scope: `https://www.googleapis.com/auth/youtube.upload`).
3. In the GitHub repo, add Actions secrets:
   - `YT_CLIENT_ID`
   - `YT_CLIENT_SECRET`
   - `YT_REFRESH_TOKEN`
   - `OPENCODE_API_KEY` (optional; stored for future automation use) — **do not commit keys**.

## Local run (optional)
```powershell
python -m pip install -r requirements.txt
$env:YT_CLIENT_ID="..."; $env:YT_CLIENT_SECRET="..."; $env:YT_REFRESH_TOKEN="..."
python src/make_video.py --out out/promo.mp4
python src/upload_youtube.py --file out/promo.mp4 --title "BidMyRank — Get your product ranked" --description "List your product on https://bidmyrank.com" --tags "bidmyrank,startups,saas,launch,leaderboard"
```

## Notes
- Rotate any keys that were shared in chat.
- Scheduling uses UTC in GitHub Actions; adjust cron as needed.
