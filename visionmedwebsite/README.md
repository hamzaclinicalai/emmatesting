# VisionMed — EMMA® Website

Flask web application for VisionMed's **EMMA®** Procedural Intelligence Platform. The site positions VisionMed as an enterprise procedural infrastructure company: OEM-integrated, device-agnostic, and enterprise-deployable.

## Features

- **Scroll-driven video hero** — scrolling the homepage scrubs through a pipeline film (procedural inputs → EMMA® layer → structured outputs → enterprise integration). The engine lerps scroll progress, coalesces seeks, prefetches the video into a blob so scrubbing never touches the network, and degrades gracefully (reduced motion, missing codecs, or load failures fall back to a static hero while the overlay copy keeps working). MP4 (H.264, keyframe-per-frame for instant seeking) with a VP9/WebM fallback.
- **Field-of-Use structure** — a dedicated `/fields-of-use` page covering the ten separately licensable FOUs, including the robotic-platform licensing rule.
- **OEM partnership page** — `/oem` lays out the commercial case: recurring software revenue, ecosystem differentiation, structured procedural data, device-agnostic deployment, enterprise integration, and reduced documentation burden.
- **How Deployment Works** — inputs → EMMA® layer → outputs architecture visual on the homepage and platform page.
- **Designed boundaries** — explicit "not a diagnostic system" positioning on the homepage, EMMA® page, governance page, and footer.
- **Shared base template** (`templates/base.html`) for navigation, CTA, and footer across all pages.
- Responsive layout, IntersectionObserver reveal animations, Heroku-ready (`Procfile`, `runtime.txt`, `requirements.txt`).

## Pages

| Route | Purpose |
| --- | --- |
| `/` | Scroll-video hero, positioning, deployment architecture, FOU + OEM teasers, boundaries |
| `/emma` | EMMA® platform capabilities, fields of use, integration, multimodality |
| `/platform` | Platform overview and deployment architecture |
| `/fields-of-use` | Ten separately licensable fields of use with licensing rule |
| `/oem` | Why OEMs partner with VisionMed |
| `/safety` | Safety, validation & governance commitments |
| `/news`, `/team`, `/videos` | News, leadership, gated video library |

## Regenerating the hero video

The scroll-scrub film (`static/video/emma-scroll.{mp4,webm}` + poster) is generated programmatically (PIL frames → ffmpeg, keyframe every frame so browsers can seek to any scroll position instantly). To change it, edit and re-run the generator script (renders 420 frames at 1280×720/30fps and encodes both formats).

## Running Locally

Requires Python 3.10+:

```sh
cd visionmedwebsite
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

The app starts on `http://localhost:5000`.

## Deploying to Heroku

```sh
heroku create
git push heroku main
```

Heroku installs the dependencies and uses the `Procfile` to launch the app with Gunicorn; `runtime.txt` pins the Python version.

## License

This project is provided for demonstration purposes. All rights to the VisionMed and EMMA branding remain with their respective owners.
