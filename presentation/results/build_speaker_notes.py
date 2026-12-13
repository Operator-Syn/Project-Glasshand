#!/usr/bin/env python3
"""Build SPEAKER_NOTES.pdf from TALK_8MIN.md.

One page per slide, A4, large type for reading at a lectern. Regenerate after
any edit to TALK_8MIN.md:

    python3 build_speaker_notes.py

Word counts and timings are recomputed from the `Say:` blocks, so the cover
cannot drift from the script it summarises.
"""
import html as H
import pathlib
import re
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "TALK_8MIN.md"
OUT_HTML = HERE / "_notes_print.html"
OUT_PDF = HERE / "SPEAKER_NOTES.pdf"

WPM_UNHURRIED, WPM_BRISK = 120, 130


def mmss(seconds: float) -> str:
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def parse(text: str):
    parts = re.split(r"\n## Slide (\d+) — ([^·\n]+)·\s*(\d+)\s*s\n", text)
    slides = []
    for i in range(1, len(parts), 4):
        n, title, secs, body = int(parts[i]), parts[i + 1].strip(), int(parts[i + 2]), parts[i + 3]
        body = re.split(r"\n---|\n## ", body)[0]          # stop at the section break
        say = re.search(r"\*\*Say:\*\*\n(.*?)(?=\n\*\*|\Z)", body, re.S)
        raw = say.group(1) if say else ""
        lines = [re.sub(r"^>\s?", "", ln).strip() for ln in raw.strip().splitlines()]
        joined = " ".join(line for line in lines if line)
        spoken = re.sub(r"\s+", " ", joined).strip().strip('"').strip()
        g = re.search(r"\*\*(Do not say|Guard):\*\*\s*(.*?)(?=\n\*\*|\Z)", body, re.S)
        slides.append({
            "n": n, "title": title, "secs": secs, "say": spoken,
            "glabel": g.group(1) if g else "",
            "guard": re.sub(r"\s+", " ", g.group(2)).strip() if g else "",
        })
    qa = []
    for line in text.split("## Questions to expect")[1].splitlines():
        m = re.match(r"^\| (.+?) \| (.+?) \|$", line)
        if m and m.group(1) not in ("Question", "---"):
            qa.append((m.group(1), m.group(2)))
    return slides, qa


def build_html(slides, qa, words: int) -> str:
    esc = H.escape
    rows = "".join(
        f"<tr><td class=n>{s['n']}</td><td>{esc(s['title'])}</td><td class=r>{s['secs']}s</td>"
        f"<td class=w>{len(s['say'].split())}</td>"
        f"<td class=first>{esc(s['say'].split('.')[0])[:76]}</td></tr>"
        for s in slides)

    pages = ""
    for s in slides:
        guard = (f"<p class=guard><b>{esc(s['glabel'])}:</b> {esc(s['guard'])}</p>"
                 if s["guard"] else "")
        pages += (
            f"<section class=page><header><span class=num>{s['n']:02d}</span>"
            f"<span class=t>{esc(s['title'])}</span>"
            f"<span class=sec>{s['secs']} s · {len(s['say'].split())} words</span></header>"
            f"<p class=say>{esc(s['say'])}</p>{guard}</section>")

    qa_rows = "".join(f"<tr><td><b>{esc(q)}</b></td><td>{esc(a)}</td></tr>" for q, a in qa)
    unhurried, brisk = mmss(words / WPM_UNHURRIED * 60), mmss(words / WPM_BRISK * 60)

    return f"""<!doctype html><meta charset=utf-8><title>Speaker notes — Results</title>
<style>
@page {{ size: A4; margin: 15mm 14mm 14mm; }}
*{{box-sizing:border-box}}
body{{font-family:"Inter","Helvetica Neue",Arial,sans-serif;color:#111;margin:0}}
.page{{page-break-after:always}} .page:last-child{{page-break-after:auto}}
header{{display:flex;align-items:baseline;gap:12px;border-bottom:2px solid #111;
        padding-bottom:5px;margin-bottom:12px}}
.num{{font-size:28pt;font-weight:800;line-height:.85}}
.t{{font-size:14pt;font-weight:700;text-transform:uppercase;letter-spacing:.02em;flex:1}}
.sec{{font-size:10pt;color:#555;font-variant-numeric:tabular-nums;white-space:nowrap}}
.say{{font-size:16pt;line-height:1.48;margin:0 0 12px}}
.guard{{font-size:10.5pt;line-height:1.4;color:#333;border-left:3px solid #999;
        padding-left:9px;margin:0}}
h1{{font-size:19pt;margin:0 0 4px}}
h2{{font-size:10.5pt;text-transform:uppercase;letter-spacing:.08em;color:#555;margin:18px 0 5px}}
table{{width:100%;border-collapse:collapse;font-size:9pt}}
td,th{{border-bottom:1px solid #ccc;padding:3px 5px;text-align:left;vertical-align:top}}
td.n,td.r,td.w{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
td.first{{color:#333}} .meta{{font-size:9.5pt;color:#444;margin:0 0 8px}}
</style>
<section class=page>
  <h1>Speaker notes — Results</h1>
  <p class=meta>{len(slides)} slides · {words} spoken words · {unhurried} at {WPM_UNHURRIED} wpm ·
  {brisk} at {WPM_BRISK} wpm<br>
  Read the SAY text aloud. The line beneath it is a guard — not spoken.</p>
  <h2>At a glance</h2>
  <table><tr><th>#</th><th>Slide</th><th></th><th>Words</th><th>Opens with</th></tr>{rows}</table>
</section>
{pages}
<section class=page>
  <h2>If time runs short — cut in this order</h2>
  <ol style="font-size:12pt;line-height:1.5;margin-top:4px">
    <li>Slide 4: say the numbers, drop the fold sentence.</li>
    <li>Slide 3: drop the threshold sentence.</li>
    <li>Slide 2: drop the last two lines.</li>
  </ol>
  <p class=guard><b>Never cut slide 6 or slide 9.</b> Slide 6 carries the first finding. Slide 9
  carries the honesty of the study.</p>
  <h2>Questions to expect</h2>
  <table>{qa_rows}</table>
</section>"""


def main() -> int:
    slides, qa = parse(SRC.read_text())
    words = sum(len(s["say"].split()) for s in slides)
    OUT_HTML.write_text(build_html(slides, qa, words))
    subprocess.run(["google-chrome-stable", "--headless=new", "--disable-gpu",
                    "--no-pdf-header-footer", f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()],
                   check=True, capture_output=True)
    print(f"{len(slides)} slides, {words} words -> {OUT_PDF.name} "
          f"({OUT_PDF.stat().st_size} bytes, {mmss(words/120*60)} @120, {mmss(words/130*60)} @130)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
