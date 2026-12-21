# ASCII Motion — mobile web service

The web app wraps the existing ASCII GIF Studio converter with a responsive Ukrainian interface.

## Run locally

Requirements: Docker.

From the repository root:

```bash
docker build -t ascii-motion -f tools/ascii-motion/Dockerfile .
docker run --rm -p 8000:8000 -e PORT=8000 ascii-motion
```

Open http://localhost:8000.

## Deploy on Render

1. Sign in to Render and choose **New → Blueprint**.
2. Connect this GitHub repository and select branch `ascii-motion-tool`.
3. Render reads the root `render.yaml` and creates the Docker web service.
4. When deployment is live, open the Render-provided HTTPS URL on Android.

The service is configured for Render's free web-service tier. Free instances may sleep when idle and take time to wake. They have limited CPU and memory, so this is intended for short, modest-sized clips rather than long/high-resolution video.

## Limits and privacy

- Upload limit: 30 MB.
- Maximum source duration: 10 seconds.
- Maximum source dimensions: 1280×1280.
- Supported inputs: GIF, MP4, MOV, WEBM, MKV, AVI.
- Output: animated GIF.
- Each client IP is limited to 5 conversions per hour.
- Uploaded and generated files are kept in a temporary directory and removed after the response finishes; the app does not keep a user media library.

For a public deployment, add rate limiting and abuse protection before sharing the URL widely. A free shared instance is not suitable for untrusted high-volume traffic.
