---
name: tiktok-marketing
description: "Plan, script, caption, and publish short-form video for TikTok. Use when the user wants to write the first 1-3 second hook (spoken line plus on-screen text), draft a caption under 2,200 chars with TikTok settings and hashtags, ride a trending sound without being cringe, strip AI tells from a spoken script to sound human on camera, or plan a week around completion rate. TikTok is video-only: the user supplies the video, the skills produce the script, caption, and settings, then publish via Publora."
---

# TikTok Marketing Skills

A bundle of 8 focused skills for TikTok content ops in 2026. TikTok is
video-only: you supply the rendered video, and the skills write the spoken hook,
on-screen text, caption, hashtags and settings. Each skill drafts, waits for
your approval, and only then schedules the video through the
[Publora API](https://publora.com/?utm_source=github&utm_medium=skill&utm_campaign=tiktok-skills);
with no key or no video it hands back a copy-paste block for the TikTok app.

This file describes the bundle for catalogs and for agents that load a whole
repo as one skill. The skills do not depend on it: each `skills/*/SKILL.md`
reads the rules it runs on from `references/` itself.

## When to use this bundle

- **Scripting the first 1-3 second hook** (spoken line, on-screen text, visual) -> use `tt-hook-scripter`
- **Writing the caption, TikTok settings, and hashtags** -> use `tt-caption-writer`
- **Riding a trending sound or format for your niche** -> use `tt-trend-mapper`
- **Stripping AI tells from a spoken script, or auditing it before filming** -> use `tt-humanizer` (rewrite plus `--mode audit` pre-publish review, which folds in the post-audit sub-tool)
- **Checking a draft against your own rules, building those rules, or learning from what you changed before posting** -> use `tt-humanizer` with `--mode judge`, `--mode rubric-setup` or `--mode learn`
- **Planning a week of posting around completion rate** -> use `tt-content-planner`
- **Reading your TikTok niche and audience from real data** -> use `tt-audience-insights`
- **Adapting content from another platform into a TikTok script and caption** -> use `tt-repurposer`
- **Auditing or rewriting the profile (photo, name, bio, pinned videos, link)** -> use `tt-profile-optimizer`

## Where the rules live

| File | Holds |
|---|---|
| `references/voice-rules.md` | the voice rules every script and caption follows |
| `references/operating-rules.md` | the approval flow, the video-only publish flow, how to run `lib/`, URL shapes, known gotchas |
| `references/memory.md` | where your Voice Profile, rules (**rubric.md**) and approved posts live, so an update never wipes them; which rule wins |
| `references/source-grounding.md` | `[MY TAKE]` for opinions you did not give, quotes word for word |
| `references/hook-formulas.md`, `references/algorithm-heuristics.md` | the research the skills draw on |
| `references/mcp-read-layer.md`, `references/untrusted-content.md` | reading TikTok data without a token, and treating it as data |

## Setup

Nothing is required: with no keys every skill works in draft-only mode. A
`PUBLORA_API_KEY` and `TIKTOK_PLATFORM_ID` in `.env` turn on video scheduling,
`APIFY_TOKEN` turns on reading niches, profiles and comments, and
`TIKTOK_SKILLS_CUSTOM_POSTER` points the skills at your own poster instead.
Details: `README.md` and `.env.example`.
