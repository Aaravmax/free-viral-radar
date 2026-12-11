# Free Viral Radar (YouTube)

A zero-cost starter project that searches public YouTube videos/Shorts in several categories twice daily using the YouTube Data API v3.

## What it does
- Runs at approximately 8:00 AM and 8:00 PM India time (GitHub Actions schedule; runs can be delayed).
- Searches a set of broad viral-content categories.
- Collects public video title, channel, URL, publish date, view count and like count when available.
- Produces a Markdown report and CSV file as downloadable workflow artifacts.

## What it does not do
- It does not comprehensively scan Instagram or TikTok.
- YouTube search results are not a guaranteed ranking of every Short on the platform.
- A high view count does not grant permission to reuse footage, audio, or images.
- It does not automatically upload or repost videos.

## Setup
1. Create a GitHub repository and upload these files.
2. In Google Cloud Console, create a project, enable **YouTube Data API v3**, and create an API key.
3. In your GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Set the name to `YOUTUBE_API_KEY` and the value to your API key.
5. Open **Actions → Free Viral Radar → Run workflow** to test it.

The report and CSV appear under the completed workflow run's **Artifacts** section.

## Schedule
The workflow uses `30 2,14 * * *` UTC, which corresponds to 8:00 AM and 8:00 PM India Standard Time. GitHub-hosted scheduled jobs are best-effort and may start late.

## API quota
YouTube API usage is subject to Google's free daily quota. Avoid repeatedly running the workflow unnecessarily. Keep the API key private; never commit it into source code.
