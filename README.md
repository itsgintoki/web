# Ankit Sinha — portfolio

Static portfolio at [anki.site](https://anki.site/).

## Structure

```text
index.html                              generated home: 4 sections, infinite Delhi skyline, seasonal audio
now.html                                active focus, primary stack & availability snapshot
worlds.html                             lazy-loaded 8-biome infinite playground with terrain slopes, milestones & sky scrubber
worlds/*.json                           procedural SVG world packs & biome physics (lazy-fetched on demand)
scripts/build_index.py                  procedural Delhi SVG skyline + home HTML generator (supports --check)
scripts/build_worlds.py                 procedural world-pack & worlds.html generator (supports --check)
scripts/check_site.py                   CI verifier: generator parity, links, anchors, JSON-LD, 8 worlds, RSS, sitemap
scripts/update_activity.py              GitHub activity snapshot generator (run by GitHub Actions)
activity.json                           GitHub contribution snapshot fetched on Section 03 (Open source)
work/
├── keel.html                           case study / interactive state simulator
├── llm-gateway.html                    case study / interactive state simulator
├── gatekeep.html                       case study / interactive state simulator
├── idleforge.html                      case study / interactive state simulator
└── case-study.css                      shared case-study & note typography/diagrams/simulator/print styles
notes/
├── reconcile-before-llm.html           engineering note 01 (Keel)
├── micro-usd-reservations.html         engineering note 02 (LLM Gateway)
├── verify-before-consume.html          engineering note 03 (GateKeep)
└── cursor-outbox-leaderboards.html     engineering note 04 (IdleForge)
assets/
├── base.css                            design tokens, theme/season palettes, skip link, toggles
├── theme.js                            shared theme toggle, diagram inspector & scenario simulator
├── sound.js                            procedural Web Audio seasonal, 8-biome & tactile hop/land soundscapes
└── cmd.js                              global Cmd+K / '/' quick-jump command palette
rss.xml / sitemap.xml                   syndication feed & search sitemap
```

## Checks & regeneration

```bash
python3 scripts/build_index.py
python3 scripts/build_worlds.py
python3 scripts/check_site.py
```
