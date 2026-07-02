# Content Engine

**Record once. Distribute everywhere. Automatically.**

An automated pipeline that turns a single short video into clips, captions, music-mixed posts across every major platform, and a full pack of written and audience-adapted assets. The only manual habit is hitting record.

This repository is a **reference architecture** and the glue that connects the pieces. It is not a hosted product and it ships with no credentials. Bring your own API keys.

---

## What it does

You record a 1 to 10 minute video. The engine does the rest:

- Pulls the best moments as vertical, subtitled clips and scores them for virality
- Mixes in a mood-matched royalty-free music bed, ducked under your voice
- Hosts the media and posts it to TikTok, Instagram, YouTube, Facebook, and LinkedIn
- Stages everything for your approval before anything goes live
- Multiplies the same recording into written assets: blog post, social threads, captions, quote cards, email, lead-magnet and ebook outlines
- Adapts the core idea for different audiences (for example a child, a teen, a parent, a leader)

---

## Quickstart

You need Python 3.10+, ffmpeg on the PATH, and your own API keys.

```bash
# 1. Clone and enter
git clone https://github.com/levelsofself/content-engine
cd content-engine

# 2. Configure (copy the template, never commit the real file)
cp .env.example .env
#    edit .env and fill in VIZARD_API_KEY, POSTPEER_API_KEY, LLM_API_KEY
#    set PLATFORMS_JSON to your connected accounts

# 3. Seed a small mood-tagged royalty-free music folder
mkdir -p music
#    drop a few tracks in, named by mood, e.g. music/calm-01.mp3

# 4. Dry run against a cloud video URL (nothing posts by default)
python content_engine.py --video "https://drive.example.com/your-raw-video"

# 5. When the staged output looks right, publish
python content_engine.py --video "https://drive.example.com/your-raw-video" --live
```

Step 4 stages everything for review. Step 5 is the only command that can post in public. Read the STAGE vs live section below before you use `--live`.

---

## Architecture

The engine is a thin orchestrator around three external services and a local music library. Every box is swappable behind its own wrapper.

```
                         .env  (your keys, never committed)
                           |
                           v
   +---------------------------------------------------------------+
   |                    content_engine.py                          |
   |                    (orchestrator + STAGE gate)                |
   +---------------------------------------------------------------+
        |                 |                 |                |
        v                 v                 v                v
   +----------+     +-----------+     +-----------+    +-----------+
   | Vizard   |     | ffmpeg +  |     | LLM       |    | PostPeer  |
   | clipping |     | music dir |     | text pack |    | hosting + |
   | + score  |     | mixing    |     | + adapt   |    | posting   |
   +----------+     +-----------+     +-----------+    +-----------+
        |                 |                 |                |
        +--------+--------+--------+--------+----------------+
                          v
                 STAGE  (review folder)
                          |
                 you approve  --->  --live  --->  public
```

---

## The workflow

```
   You record (1-10 min)
          |
          v
   Cloud folder (e.g. Drive / Dropbox)
          |
          v
   [1] Auto-clip            -> best moments, vertical, subtitles, virality score
          |
          v
   [2] Auto-music           -> royalty-free bed, mood-matched, ducked under voice
          |
          v
   [3] Host + caption       -> upload media, generate per-platform captions
          |
          v
   [4] STAGE for approval   -> human-in-the-loop gate (nothing auto-publishes)
          |
          v
   [5] Distribute           -> TikTok / Instagram / YouTube / Facebook / LinkedIn
          |
          +--> [6] Multiply (text): blog, threads, captions, quote cards, email, ebook outline
          |
          +--> [7] Adapt (audience): same idea re-expressed per audience and reading level
```

The design is built in **lanes** so you can adopt one at a time:

- **Lane 1 (video):** clip -> music -> post
- **Lane 2 (text):** transcript -> written asset pack
- **Lane 3 (audience):** core idea -> audience-specific versions and formats

---

## Environment variables

These match `.env.example` exactly. Copy that file to `.env` and fill in your own values. Never commit `.env`.

| Variable | Required | Default | What it is |
|---|---|---|---|
| `VIZARD_API_KEY` | yes | (empty) | Your Vizard key. Clips and transcribes a cloud video URL, returns scored vertical clips. |
| `POSTPEER_API_KEY` | yes | (empty) | Your PostPeer key. Hosts media and posts to every connected platform in one call. |
| `LLM_API_KEY` | yes | (empty) | Key for whatever LLM you use to generate the written pack and audience adaptations. |
| `MUSIC_DIR` | no | `./music` | Path to your mood-tagged royalty-free music folder. ffmpeg pulls the bed from here. |
| `PLATFORMS_JSON` | yes | `[]` | JSON list of your connected accounts, for example `[{"platform":"tiktok","accountId":"..."}]`. |

> No secrets, account IDs, or personal data live in this repository. The values above ship empty. Configure your own.

---

## STAGE vs live

The engine has two modes and it defaults to the safe one.

- **STAGE (default).** Every run clips, mixes, captions, and generates the full asset pack, then writes it to a review folder and stops. Nothing is hosted publicly and nothing is posted. This is where you read the captions, watch the clips, and decide. If you run the engine with no publish flag, you are in STAGE.
- **Live (`--live`).** Only when you pass the publish flag does the engine host the media and push posts to your connected platforms. This is the one command that can put something in public or in front of money.

The rule the whole design is built around: **a human approves anything that goes public or earns money.** STAGE is not a debug mode you turn off later. It is the normal way to run. `--live` is the deliberate, occasional step you take after you have looked.

---

## Multi-brand / tenant note

If you run more than one brand from the same engine (for example a nonprofit and a for-profit, or several clients), keep them fully separated:

- Give each brand its own `.env` and its own `PLATFORMS_JSON`. Never share one account list across brands.
- Tag every staged asset to exactly one brand. An asset belongs to one funnel, never two.
- Keep a separate music folder per brand if licensing or mood differs.
- Never cross the funnel. A clip made for brand A never gets posted from brand B, and the two audiences never get merged.

The simplest safe pattern is one working directory per tenant, each with its own `.env`, run as its own process.

---

## Principles

- **Stage before publish.** A human approves anything that goes public or earns money. Nothing auto-publishes.
- **Royalty-free music, always attributed.** The music credit ships in the post description.
- **Keep separate brands separate.** See the tenant note above. Tag every asset to exactly one brand and never cross the funnel.
- **One required habit: record.** Everything downstream is automated.

---

## Tech stack

| Job | Tool | Notes |
|---|---|---|
| Clipping + transcription | Vizard API | accepts a cloud video URL, returns scored vertical clips + transcript |
| Music mixing | ffmpeg | royalty-free library, low-volume bed + sidechain ducking |
| Hosting + multi-platform posting | PostPeer | one call posts to all connected platforms; presigned upload for media hosting |
| Orchestration | small Python service (or n8n) | ties the steps together; stages output for review |
| Text + asset generation | any LLM | generates the written pack and audience adaptations |
| Runtime | Linux VPS + pm2 | long-running, low footprint |

Every component is swappable. The clipper, the poster, and the LLM are all behind thin wrappers.

---

## What this repo is, and is not

- **Is:** a documented pattern, the orchestration glue, and sanitized reference scripts.
- **Is not:** a turnkey hosted service, and it contains no API keys, tokens, endpoints, or account identifiers.

See `docs/WALKTHROUGH.md` for the one-page Realness Starter walkthrough, and `examples/sample-plan.json` for a scored clip plan.

---

## License

MIT (suggested - adjust to your preference).

---

Built by **Levels of Self** - https://levelsofself.com
