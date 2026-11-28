# Ankit Sinha — portfolio

Static portfolio at [anki.site](https://anki.site/).

## Structure

```text
index.html                     generated home: 4 sections, infinite Delhi skyline, seasonal audio
scripts/build_index.py         procedural SVG skyline + home HTML generator (14 landmarks, 4 groves)
scripts/update_activity.py     GitHub activity snapshot generator (run by GitHub Actions)
activity.json                  GitHub contribution snapshot fetched on Section 03 (Open source)
work/
├── keel.html                  case study / design study
├── llm-gateway.html           case study
├── gatekeep.html              case study
├── idleforge.html             case study
└── case-study.css             shared case-study & note typography/diagrams/print styles
notes/
├── reconcile-before-llm.html  engineering note 01
└── micro-usd-reservations.html engineering note 02
assets/
├── base.css                   design tokens, theme/season palettes, toggles
├── theme.js                   shared theme toggle & interactive diagram bindings
└── sound.js                   procedural Web Audio seasonal soundscapes & horizon acoustic cues
rss.xml / sitemap.xml          syndication feed & search sitemap
resume.pdf / og-card.png       resume PDF & social share card
404.html                       custom Not Found page with sound/theme toggles
```

## Local preview

Serve the repository root over HTTP so `activity.json` can be fetched:

```sh
python3 -m http.server 8000
# open http://localhost:8000/
```

## Regenerating `index.html`

Edit `scripts/build_index.py` (landmarks, CSS, interactive horizon scripts, or home copy), then rebuild:

```sh
python3 scripts/build_index.py
```

## Activity snapshot & deployment

- `.github/workflows/update-activity.yml` runs `scripts/update_activity.py` daily (and on manual dispatch) and commits `activity.json` if it changed.
- GitHub Pages serves the `main` branch from `/` via `CNAME`. Root-absolute paths (`/assets/...`) are used only in `404.html` because missing URLs can appear at any depth.
