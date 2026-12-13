#!/usr/bin/env python3
"""Build VLOG_NOTES.pdf from VLOG_SCRIPT.md.

One page per take, A4, sized to read at arm's length beside a camera. Spoken
lines are large; camera directions and the take-note are small. Word counts and
running time are recomputed from the SAY blocks on every build, so the cover
cannot drift from the script.

    python3 build_vlog_notes.py
"""
import html as H
import pathlib
import re
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "VLOG_SCRIPT.md"
OUT_HTML = HERE / "_vlog_print.html"
OUT_PDF = HERE / "VLOG_NOTES.pdf"

WPM_SLOW, WPM_FAST = 135, 145


def mmss(seconds: float) -> str:
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def parse_recording_notes(text: str):
    """Pull the bullet list under '## Recording notes' so the cover quotes the
    script instead of a second copy that goes stale on the next renumber."""
    if "## Recording notes" not in text:
        return []
    block = text.split("## Recording notes", 1)[1]
    notes = []
    for m in re.finditer(r"^- \*\*(.+?):\*\*\s*(.+?)(?=\n- \*\*|\Z)", block, re.S | re.M):
        notes.append((m.group(1).strip(), re.sub(r"\s+", " ", m.group(2)).strip()))
    return notes


def parse(text: str):
    parts = re.split(r"\n## (\d+) · ([^\n]+?) — (\d+)s\n", text)
    takes = []
    for i in range(1, len(parts), 4):
        n, title, secs, body = int(parts[i]), parts[i + 1].strip(), int(parts[i + 2]), parts[i + 3]
        body = re.split(r"\n---|\n## ", body)[0]
        say = re.search(r"\*\*SAY:\*\*\n(.*?)(?=\n\*\*|\n\*|\Z)", body, re.S)
        raw = say.group(1) if say else ""
        lines = [re.sub(r"^>\s?", "", ln).strip() for ln in raw.strip().splitlines()]
        joined = " ".join(line for line in lines if line)
        spoken = re.sub(r"\s+", " ", joined).strip().strip('"').strip()
        direction = " ".join(
            f"{m.group(1)} {m.group(2)}".strip()
            for m in re.finditer(r"\*\*(ON CAMERA\.|CUT TO:)\*\*\s*([^\n]*)", body))
        direction = re.sub(r"\s+", " ", direction).strip()
        note = re.search(r"\n\*([^*].*?)\*\s*(?=\n|\Z)", body, re.S)
        takes.append({
            "n": n, "title": title, "secs": secs, "say": spoken,
            "direction": direction,
            "note": re.sub(r"\s+", " ", note.group(1)).strip() if note else "",
        })
    return takes


def build(slides, words: int, notes) -> str:
    esc = H.escape
    rows = "".join(
        f"<tr><td class=n>{s['n']:02d}</td><td>{esc(s['title'])}</td><td class=r>{s['secs']}s</td>"
        f"<td class=w>{len(s['say'].split())}</td>"
        f"<td class=first>{esc(s['say'].split('.')[0])[:70]}</td></tr>" for s in slides)

    pages = ""
    for s in slides:
        d = f"<p class=dir>{esc(s['direction'])}</p>" if s["direction"] else ""
        n = f"<p class=note>{esc(s['note'])}</p>" if s["note"] else ""
        pages += (f"<section class=page><header><span class=num>{s['n']:02d}</span>"
                  f"<span class=t>{esc(s['title'])}</span>"
                  f"<span class=sec>{s['secs']}s · {len(s['say'].split())} words</span></header>"
                  f"{d}<p class=say>{esc(s['say'])}</p>{n}</section>")
    return f"""<!doctype html><meta charset=utf-8><title>Vlog notes — results</title>
<style>
@page {{ size: A4; margin: 15mm 14mm 14mm; }}
*{{box-sizing:border-box}}
body{{font-family:"Inter","Helvetica Neue",Arial,sans-serif;color:#111;margin:0}}
.page{{page-break-after:always}} .page:last-child{{page-break-after:auto}}
header{{display:flex;align-items:baseline;gap:12px;border-bottom:2px solid #111;
        padding-bottom:5px;margin-bottom:10px}}
.num{{font-size:26pt;font-weight:800;line-height:.85}}
.t{{font-size:13.5pt;font-weight:700;text-transform:uppercase;letter-spacing:.02em;flex:1}}
.sec{{font-size:10pt;color:#555;font-variant-numeric:tabular-nums;white-space:nowrap}}
.dir{{font-size:9.5pt;letter-spacing:.06em;text-transform:uppercase;color:#666;margin:0 0 8px}}
.say{{font-size:17pt;line-height:1.5;margin:0 0 12px}}
.note{{font-size:10.5pt;line-height:1.4;color:#444;border-left:3px solid #999;
        padding-left:9px;margin:0;font-style:italic}}
h1{{font-size:19pt;margin:0 0 4px}}
h2{{font-size:10.5pt;text-transform:uppercase;letter-spacing:.08em;color:#555;margin:18px 0 5px}}
table{{width:100%;border-collapse:collapse;font-size:9pt}}
td.lab{{color:#555;font-weight:600;white-space:nowrap;width:12%}}
td,th{{border-bottom:1px solid #ccc;padding:3px 5px;text-align:left;vertical-align:top}}
td.n,td.r,td.w{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
td.first{{color:#333}} .meta{{font-size:9.5pt;color:#444;margin:0 0 8px}}
</style>
<section class=page>
  <h1>Vlog notes — results</h1>
  <p class=meta>{len(slides)} takes · {words} spoken words ·
  {mmss(words/WPM_SLOW*60)} at {WPM_SLOW} wpm ·
  {mmss(words/WPM_FAST*60)} at {WPM_FAST} wpm<br>
  Large text is what you say to the lens. Small text above it is the camera direction,
  below it a note to yourself. Neither is spoken.</p>
  <h2>Take list</h2>
  <table><tr><th>#</th><th>Take</th><th></th><th>Words</th><th>Opens with</th></tr>{rows}</table>
  <h2>Recording notes</h2>
  <table>{"".join(chr(10).join([f"<tr><td class=lab>{esc(k)}</td>",
                                f"<td>{esc(v)}</td></tr>"]) for k, v in notes)}</table>
</section>
{pages}"""


def main() -> int:
    text = SRC.read_text()
    slides = parse(text)
    notes = parse_recording_notes(text)
    words = sum(len(s["say"].split()) for s in slides)
    OUT_HTML.write_text(build(slides, words, notes))
    subprocess.run(["google-chrome-stable", "--headless=new", "--disable-gpu",
                    "--no-pdf-header-footer", f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()],
                   check=True, capture_output=True)
    print(f"{len(slides)} takes, {words} words -> {OUT_PDF.name} "
          f"({OUT_PDF.stat().st_size} bytes, {mmss(words/135*60)} @135, {mmss(words/145*60)} @145)")
    missing = [s["n"] for s in slides if not s["say"]]
    if missing:
        print("WARNING takes with no parsed SAY block:", missing)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
