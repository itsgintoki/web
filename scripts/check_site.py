"""Verify generator parity (index & worlds), local links/fragments, JSON-LD, llms.txt, sitemap.xml, and rss.xml."""
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SITE_ORIGIN = "https://anki.site"
HOME_SECTION_HASHES = {"intro", "work", "oss", "elsewhere"}
WORLD_PACK_COUNT = 8


class DocInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.dup_ids: list[str] = []
        self.refs: list[tuple[str, str]] = []
        self.json_ld: list[str] = []
        self.h2_ids: list[str | None] = []
        self._in_ld = False
        self._ld_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        el_id = attr_map.get("id")
        if el_id:
            if el_id in self.ids:
                self.dup_ids.append(el_id)
            self.ids.add(el_id)
        if tag == "h2":
            self.h2_ids.append(el_id)
        for key in ("href", "src"):
            val = attr_map.get(key)
            if val is not None:
                self.refs.append((key, val))
        if tag == "script" and attr_map.get("type") == "application/ld+json":
            self._in_ld = True
            self._ld_chunks = []

    def handle_data(self, data: str) -> None:
        if self._in_ld:
            self._ld_chunks.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_ld:
            self.json_ld.append("".join(self._ld_chunks))
            self._in_ld = False
            self._ld_chunks = []


def resolve_local(ref: str, page: Path) -> tuple[Path, str] | None:
    if not ref or ref.startswith(("http://", "https://", "mailto:", "data:", "javascript:")):
        return None
    base_part, _, frag = ref.partition("#")
    path_only = base_part.split("?", 1)[0]
    if not path_only:
        return page, frag
    if path_only.startswith("/"):
        rel = path_only.lstrip("/")
        target = ROOT / (rel or "index.html")
    else:
        target = (page.parent / path_only).resolve()
    return target, frag


def check_generated_parity(errors: list[str]) -> None:
    scripts_dir = str(Path(__file__).resolve().parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import build_index
    import build_worlds

    idx_path = ROOT / "index.html"
    if not idx_path.exists() or idx_path.read_text(encoding="utf-8") != build_index.render_html():
        errors.append("Drift detected in index.html; run python3 scripts/build_index.py")

    packs, worlds_html = build_worlds.render_worlds_data()
    w_html_path = ROOT / "worlds.html"
    if not w_html_path.exists() or w_html_path.read_text(encoding="utf-8") != worlds_html:
        errors.append("Drift detected in worlds.html; run python3 scripts/build_worlds.py")
    for p_data in packs:
        p = ROOT / "worlds" / f"{p_data['id']}.json"
        txt = json.dumps(p_data, separators=(",", ":"), ensure_ascii=False)
        if not p.exists() or p.read_text(encoding="utf-8") != txt:
            errors.append(f"Drift detected in {p.relative_to(ROOT)}; run python3 scripts/build_worlds.py")


def main() -> None:
    errors: list[str] = []
    check_generated_parity(errors)

    html_files = sorted([
        ROOT / "index.html",
        ROOT / "now.html",
        ROOT / "worlds.html",
        ROOT / "404.html",
        *(ROOT / "work").glob("*.html"),
        *(ROOT / "notes").glob("*.html"),
    ])

    parsed: dict[Path, DocInspector] = {}

    for extra in ("llms.txt", "robots.txt"):
        if not (ROOT / extra).exists():
            errors.append(f"Missing {extra}")

    for page in html_files:
        if not page.exists():
            errors.append(f"Missing HTML page: {page}")
            continue
        inspector = DocInspector()
        inspector.feed(page.read_text(encoding="utf-8"))
        parsed[page.resolve()] = inspector

        if inspector.dup_ids:
            errors.append(f"{page.relative_to(ROOT)}: duplicate id(s): {inspector.dup_ids}")
        if "main" not in inspector.ids:
            errors.append(f"{page.relative_to(ROOT)}: missing id='main' skip target")
        for raw_ld in inspector.json_ld:
            try:
                json.loads(raw_ld)
            except json.JSONDecodeError as exc:
                errors.append(f"{page.relative_to(ROOT)}: invalid JSON-LD ({exc})")

        rel_str = str(page.relative_to(ROOT))
        if rel_str.startswith(("work/", "notes/")) or rel_str == "now.html":
            missing_h2 = [idx for idx, hid in enumerate(inspector.h2_ids) if not hid]
            if missing_h2:
                errors.append(f"{rel_str}: <h2> without id attribute at index {missing_h2}")

    index_resolved = (ROOT / "index.html").resolve()
    for page in html_files:
        inspector = parsed[page.resolve()]
        rel_str = str(page.relative_to(ROOT))
        for kind, ref in inspector.refs:
            resolved = resolve_local(ref, page)
            if resolved is None:
                continue
            target, frag = resolved
            if not target.exists():
                errors.append(f"{rel_str}: broken {kind}={ref!r} -> {target}")
                continue
            if frag and target.suffix == ".html":
                target_doc = parsed.get(target.resolve())
                if target_doc is not None and frag not in target_doc.ids:
                    if target.resolve() == index_resolved and frag in HOME_SECTION_HASHES:
                        continue
                    errors.append(f"{rel_str}: broken fragment {kind}={ref!r} (no #{frag} in {target.name})")

    world_packs = sorted((ROOT / "worlds").glob("*.json"))
    if len(world_packs) != WORLD_PACK_COUNT:
        errors.append(f"Expected {WORLD_PACK_COUNT} world packs, found {len(world_packs)}")
    for wp in world_packs:
        data = json.loads(wp.read_text(encoding="utf-8"))
        for key in ("id", "label", "meta", "gravity", "terrain", "milestones", "cycle", "segments", "bgParallax"):
            if key not in data:
                errors.append(f"{wp.relative_to(ROOT)}: missing key {key!r}")
        for seg_id in data.get("cycle", []):
            if seg_id not in data.get("segments", {}):
                errors.append(f"{wp.relative_to(ROOT)}: cycle references missing segment {seg_id!r}")

    sm_root = ET.fromstring((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sm_locs = {el.text.strip() for el in sm_root.findall("sm:url/sm:loc", ns) if el.text}
    expected_sm = {
        f"{SITE_ORIGIN}/",
        f"{SITE_ORIGIN}/now.html",
        f"{SITE_ORIGIN}/worlds.html",
        *(f"{SITE_ORIGIN}/{p.relative_to(ROOT).as_posix()}" for p in sorted((ROOT / "work").glob("*.html"))),
        *(f"{SITE_ORIGIN}/{p.relative_to(ROOT).as_posix()}" for p in sorted((ROOT / "notes").glob("*.html"))),
    }
    for url in sorted(expected_sm - sm_locs):
        errors.append(f"sitemap.xml: missing {url}")
    for url in sorted(sm_locs):
        if url.startswith(SITE_ORIGIN):
            rel = url[len(SITE_ORIGIN):].lstrip("/") or "index.html"
            if not (ROOT / rel).exists():
                errors.append(f"sitemap.xml: dangling loc {url}")

    rss_root = ET.fromstring((ROOT / "rss.xml").read_text(encoding="utf-8"))
    rss_links = {el.text.strip() for el in rss_root.findall("./channel/item/link") if el.text}
    expected_rss = {f"{SITE_ORIGIN}/{p.relative_to(ROOT).as_posix()}" for p in sorted((ROOT / "notes").glob("*.html")) if p.name != "index.html"}
    for url in sorted(expected_rss - rss_links):
        errors.append(f"rss.xml: missing note {url}")
    for url in sorted(rss_links):
        if url.startswith(SITE_ORIGIN):
            rel = url[len(SITE_ORIGIN):].lstrip("/")
            if not (ROOT / rel).exists():
                errors.append(f"rss.xml: dangling link {url}")

    if errors:
        raise SystemExit("Site check failed:\n- " + "\n- ".join(errors))
    print(f"Site check passed: {len(html_files)} pages, {len(world_packs)} worlds, {len(sm_locs)} sitemap URLs, {len(rss_links)} RSS items.")


if __name__ == "__main__":
    main()
