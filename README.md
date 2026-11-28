# Ankit Sinha — portfolio

Static portfolio at [anki.site](https://anki.site/).

## Structure

```text
index.html                              generated home: 4 sections, infinite Delhi skyline, seasonal audio
worlds.html                             lazy-loaded infinite-horizon playground (Delhi, Himalayas, Coast, NYC, Moon)
worlds/*.json                           procedural SVG world packs & biome physics (lazy-fetched on demand)
scripts/build_index.py                  procedural Delhi SVG skyline + home HTML generator (supports --check)
scripts/build_worlds.py                 procedural world-pack & worlds.html generator (supports --check)
scripts/check_site.py                   CI verifier: generator parity, links, anchors, JSON-LD, worlds, RSS, sitemap
scripts/update_activity.py              GitHub activity snapshot generator (run by GitHub Actions)
activity.json                           GitHub contribution snapshot fetched on Section 03 (Open source)
work/
├── keel.html                           case study / design study
├── llm-gateway.html                    case study
├── gatekeep.html                       case study
├── idleforge.html                      case study
└── case-study.css                      shared case-study & note typography/diagrams/print styles
notes/
├── reconcile-before-llm.html           engineering note 01 (Keel)
├── micro-usd-reservations.html         engineering note 02 (LLM Gateway)
├── verify-before-consume.html          engineering note 03 (GateKeep)
└── cursor-outbox-leaderboards.html     engineering note 04 (IdleForge)
assets/
├── base.css                            design tokens, theme/season palettes, skip link, toggles
├── theme.js                            shared theme toggle & interactive diagram bindings
└── sound.js                            procedural Web Audio seasonal & biome soundscapes
rss.xml / sitemap.xml                   syndication feed & search sitemap
resume.pdf / og-card.png                resume PDF & social share card
404.html                                custom Not Found page with sound/theme toggles
```

## Local preview

Serve the repository root over HTTP so `activity.json` and `worlds/*.json` can be fetched:

```sh
python3 -m http.server 8000
# open http://localhost:8000/
```

## Regenerating & verifying

```sh
python3 scripts/build_index.py
python3 scripts/build_worlds.py
python3 scripts/check_site.py
```

## Activity snapshot & deployment

- `.github/workflows/update-activity.yml` runs `scripts/update_activity.py` daily (and on manual dispatch) and commits `activity.json` if it changed.
- `.github/workflows/verify.yml` runs `scripts/check_site.py` on pushes and pull requests to `main`.
- GitHub Pages serves the `main` branch from `/` via `CNAME`. Root-absolute paths (`/assets/...`) are used only in `404.html` because missing URLs can appear at any depth.
