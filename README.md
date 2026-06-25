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

## Principles

- **Stage before publish.** A human approves anything that goes public or earns money. Nothing auto-publishes.
- **Royalty-free music, always attributed.** The music credit ships in the post description.
- **Keep separate brands separate.** If you run more than one brand (for example a nonprofit and a for-profit), tag every asset to exactly one and never cross the funnel.
- **One required habit: record.** Everything downstream is automated.

---

## Setup (high level)

1. Clone the repo and copy `.env.example` to `.env`.
2. Add your own keys:
   ```
   VIZARD_API_KEY=your_key
   POSTPEER_API_KEY=your_key
   LLM_API_KEY=your_key
   ```
3. Connect your social accounts in your posting provider and add the account IDs to your config.
4. Seed a small mood-tagged royalty-free music folder.
5. Run the engine against a cloud video URL. It stages the output for your review by default; add a publish flag to post.

> No secrets, account IDs, or personal data live in this repository. Configure your own.

---

## What this repo is, and is not

- **Is:** a documented pattern, the orchestration glue, and sanitized reference scripts.
- **Is not:** a turnkey hosted service, and it contains no API keys, tokens, endpoints, or account identifiers.

---

## License

MIT (suggested — adjust to your preference).

---

Built by **Levels of Self** — https://levelsofself.com
