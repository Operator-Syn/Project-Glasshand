#!/usr/bin/env python3
"""Build slides.html — the recording copy of the results deck.

Takes the published deck (index.html + tokens.css + deck.css), inlines
everything, embeds the two font families as base64 so the file renders offline,
injects the vlog script as hidden per-slide speaker notes, and adds the
recording shell: camera bay, presenter panel in a separate window, in-page
recording, touch bar and chrome toggle.

    python3 build_slides.py

Deviation from the skill's fixed 1600x900 stage, deliberate: this deck is
already viewport-responsive (svh/vw/clamp throughout, verified at 390-1920),
so wrapping it in a scaled stage would scale vw units against the window rather
than the stage and break the framing. The shell adds the camera bay, notes and
recording without touching the deck's layout engine.
"""
# ruff: noqa: E501  (CSS/JS payloads are written verbatim; wrapping changes output)
import base64
import pathlib
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
INDEX = HERE / "index.html"
TOKENS = HERE.parent / "tokens.css"
DECK_CSS = HERE / "deck.css"
SCRIPT_SRC = HERE / "VLOG_SCRIPT.md"
OUT = HERE / "slides.html"
FONT_DIR = HERE / "assets" / "fonts"

FONT_URL = ("https://fonts.googleapis.com/css2?"
            "family=Saira+Condensed:wght@400;600;700"
            "&family=JetBrains+Mono:wght@400;500&display=swap")
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/158.0 Safari/537.36")

# Only the Latin subset is needed; the deck speaks English.
LATIN = "U+0000-00FF"


def fetch(url: str, binary: bool = False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if binary else data.decode("utf-8")


def build_fonts() -> str:
    """@font-face rules with base64 woff2, cached under assets/fonts/."""
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    css = fetch(FONT_URL)
    blocks = re.findall(r"/\*\s*(\w[\w-]*)\s*\*/\s*@font-face\s*\{(.*?)\}", css, re.S)
    out = []
    for _subset, body in blocks:
        if LATIN not in body:
            continue
        m_family = re.search(r"font-family:\s*'([^']+)'", body)
        m_weight = re.search(r"font-weight:\s*(\d+)", body)
        m_url = re.search(r"url\((https://[^)]+\.woff2)\)", body)
        if not (m_family and m_weight and m_url):
            continue
        family, weight, url = m_family.group(1), m_weight.group(1), m_url.group(1)
        cache = FONT_DIR / f"{family.replace(' ', '')}-{weight}.woff2"
        if not cache.exists():
            cache.write_bytes(fetch(url, binary=True))
        b64 = base64.b64encode(cache.read_bytes()).decode("ascii")
        out.append(
            f"@font-face{{font-family:'{family}';font-style:normal;"
            f"font-weight:{weight};font-display:swap;"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    if not out:
        raise SystemExit("no latin font faces found")
    return "\n".join(out)


def parse_script():
    """One entry per take: number, title, seconds, spoken text, running start."""
    text = SCRIPT_SRC.read_text()
    parts = re.split(r"\n## (\d+) · ([^\n]+?) — (\d+)s\n", text)
    takes, elapsed = [], 0
    for i in range(1, len(parts), 4):
        n, title, secs, body = int(parts[i]), parts[i + 1].strip(), int(parts[i + 2]), parts[i + 3]
        say = re.search(r"\*\*SAY:\*\*\n(.*?)(?=\n\*\*|\Z)", body, re.S)
        raw = say.group(1) if say else ""
        lines = [re.sub(r"^>\s?", "", ln).strip() for ln in raw.strip().splitlines()]
        spoken = re.sub(r"\s+", " ", " ".join(ln for ln in lines if ln)).strip().strip('"').strip()
        takes.append({"n": n, "title": title, "secs": secs, "say": spoken, "start": elapsed})
        elapsed += secs
    return takes


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def mmss(s: int) -> str:
    return f"{s // 60}:{s % 60:02d}"


def inject_notes(html: str, takes) -> str:
    """Append a hidden <aside class="notes"> to each slide, in take order."""
    sections = list(re.finditer(r"<section\b[^>]*>.*?</section>", html, re.S))
    if len(sections) != len(takes):
        raise SystemExit(f"{len(sections)} sections but {len(takes)} takes")
    for sec, take in zip(reversed(sections), reversed(takes), strict=True):
        aside = (
            f'\n      <aside class="notes" data-take="{take["n"]}">\n'
            f'        <span class="ntag">TAKE {take["n"]:02d} · '
            f'{mmss(take["start"])}–{mmss(take["start"] + take["secs"])} · {take["title"]}</span>\n'
            f'        <blockquote><p>{esc(take["say"])}</p></blockquote>\n'
            "      </aside>"
        )
        html = html[:sec.end() - len("</section>")] + aside + html[sec.end() - len("</section>"):]
    return html


SHELL_CSS = """
/* ---------- recording shell (added on top of the deck, layout untouched) --- */
.notes{display:none}
#cam{
  position:fixed;right:clamp(14px,2.2vw,34px);bottom:clamp(70px,7vh,52px);
  width:clamp(150px,15vw,300px);aspect-ratio:4/3;z-index:60;
  background:linear-gradient(160deg,#0b1a10,#050806);
  border:1px solid var(--line-2);box-shadow:0 0 0 1px #000, 0 18px 44px rgba(0,0,0,.55);
  display:grid;place-items:center;overflow:hidden;cursor:pointer;
}
#cam video{width:100%;height:100%;object-fit:cover;transform:scaleX(-1);display:none}
#cam.on video{display:block}
#cam.on .cam-hint{display:none}
.cam-hint{font-family:var(--mono);font-size:clamp(9px,.62vw,12px);letter-spacing:.14em;
  text-transform:uppercase;color:var(--muted);text-align:center;line-height:1.7}
.cam-hint b{display:block;font-size:clamp(15px,1.1vw,22px);color:var(--phosphor);margin-bottom:6px}
.cam-ring{position:absolute;width:44%;aspect-ratio:1;border:1px solid var(--line-2);border-radius:50%}
#cam-error{position:fixed;right:clamp(14px,2.2vw,34px);bottom:clamp(70px,7vh,52px);
  max-width:300px;z-index:61;font-family:var(--mono);font-size:12px;color:var(--alert);
  background:#120704;border:1px solid var(--alert);padding:8px 10px;display:none}
#touchbar{display:none}
body.chrome-off #cam{bottom:clamp(10px,1.6vh,16px)}
body.chrome-off .controls,body.chrome-off .progress,body.chrome-off .foot,
body.chrome-off .crt-ghost,body.chrome-off .eyebrow{visibility:hidden}
body.recording,body.recording *{cursor:none!important}
body.recording .hint,body.recording .controls,body.recording .foot{visibility:hidden}

@media (max-width:1200px){
  #cam{display:none}
  #cam.on{display:grid;right:12px;bottom:calc(56px + env(safe-area-inset-bottom));
    width:min(38vw,190px);}
  #touchbar{
    display:flex;position:fixed;left:0;right:0;bottom:0;z-index:70;height:calc(44px + env(safe-area-inset-bottom));
    padding-bottom:env(safe-area-inset-bottom);background:#04070acc;backdrop-filter:blur(6px);
    border-top:1px solid var(--line);}
  #touchbar button{flex:1;background:none;border:0;color:var(--body);font-family:var(--mono);
    font-size:11px;letter-spacing:.16em;text-transform:uppercase;min-height:44px}
  #touchbar button:active{color:var(--phosphor)}
}
"""

SHELL_JS = r"""
/* ---------- recording shell ------------------------------------------------ */
(() => {
  const slides = [...document.querySelectorAll('.slide')];
  const cam    = document.getElementById('cam');
  const video  = cam.querySelector('video');
  const errBox = document.getElementById('cam-error');
  let camStream = null, camOn = false;
  let pipWin = null, panelDoc = null;
  let recorder = null, chunks = [], recStream = null, micStream = null;
  let recTimer = null, recStart = 0, lastURL = null;
  let shownIndex = -1;

  const nextBtn = document.getElementById('next');
  const prevBtn = document.getElementById('prev');
  const go = (d) => (d > 0 ? nextBtn : prevBtn).click();
  const index = () => slides.findIndex(s => s.classList.contains('active'));
  const takeOf = (el) => el.querySelector('.notes');

  function camError(msg) {
    errBox.textContent = msg;
    errBox.style.display = 'block';
    setTimeout(() => { errBox.style.display = 'none'; }, 6000);
  }

  async function toggleCam() {
    if (camOn) {
      camStream && camStream.getTracks().forEach(t => t.stop());
      camStream = null; video.srcObject = null; cam.classList.remove('on'); camOn = false;
      return;
    }
    try {
      camStream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 1280 }, height: { ideal: 720 }, facingMode: 'user' }, audio: false
      });
      video.srcObject = camStream; cam.classList.add('on'); camOn = true;
    } catch (e) {
      camError('camera: ' + (e && e.name ? e.name : e));
    }
  }
  cam.addEventListener('click', toggleCam);

  /* ---- presenter panel: a separate window, never in the captured tab ---- */
  const PANEL_CSS = `
    :root{color-scheme:dark}
    body{margin:0;background:#070b08;color:#c7d5c9;font:14px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace}
    header{display:flex;gap:8px;align-items:center;padding:10px 12px;border-bottom:1px solid #1f3a29;
      position:sticky;top:0;background:#070b08}
    #tag{flex:1;color:#8aff5a;font-weight:700;letter-spacing:.06em;font-size:12px;text-transform:uppercase}
    #count{color:#7f9a86;font-size:12px}
    #note{padding:14px 16px;font-size:16px;line-height:1.6;white-space:pre-wrap}
    .bar{display:flex;gap:6px;padding:10px 12px;border-top:1px solid #1f3a29;position:sticky;bottom:0;background:#070b08}
    .bar button{flex:1;min-height:38px;background:#0d1a12;color:#c7d5c9;border:1px solid #2f5a3d;
      font:inherit;font-size:12px;letter-spacing:.08em;text-transform:uppercase;cursor:pointer}
    .bar button.rec{color:#ff5a4d;border-color:#ff5a4d}
    .bar button.on{background:#1a0a06}
    #status{padding:0 12px 10px;font-size:12px;color:#ffb000;min-height:16px}
    #hint{padding:0 12px 12px;font-size:11px;color:#7f9a86}
    #dl{display:none;padding:0 12px 12px}
    #dl a{color:#35e7ff}
  `;

  function panelHTML(i) {
    const notes = takeOf(slides[i]);
    const tag = notes ? notes.querySelector('.ntag').textContent : '';
    const body = notes ? notes.querySelector('blockquote').textContent.trim() : 'No note for this slide.';
    return `<!doctype html><meta charset="utf-8"><style>${PANEL_CSS}</style>
      <header><span id="tag">${tag}</span><span id="count">${i + 1} / ${slides.length}</span></header>
      <div id="note">${body}</div>
      <div id="status"></div>
      <div class="bar">
        <button id="nt-prev">prev</button>
        <button id="nt-rec" class="${recorder ? 'rec on' : 'rec'}">${recorder ? 'stop' : 'record'}</button>
        <button id="nt-next">next</button>
      </div>
      <div id="hint">Record: press record, choose <b>This tab</b>, allow the microphone. R stops and downloads.</div>
      <div id="dl"><a id="dl-link" download>download recording</a></div>`;
  }

  function wirePanel() {
    const doc = panelDoc;
    if (!doc) return;
    doc.getElementById('nt-prev').addEventListener('click', () => go(-1));
    doc.getElementById('nt-next').addEventListener('click', () => go(1));
    doc.getElementById('nt-rec').addEventListener('click', () => toggleRecord());
    const link = doc.getElementById('dl-link');
    if (lastURL) {
      link.href = lastURL;
      link.textContent = 'download recording (' + lastURL.split('.').pop() + ')';
      doc.getElementById('dl').style.display = 'block';
    }
  }

  async function openPanel() {
    if (pipWin) return true;
    try {
      if ('documentPictureInPicture' in window) {
        pipWin = await documentPictureInPicture.requestWindow({ width: 560, height: 580 });
      } else {
        pipWin = window.open('', 'results-presenter',
          'popup=yes,width=570,height=620,resizable=yes');
      }
      if (!pipWin) return false;
      panelDoc = pipWin.document;
      renderPanel();
      pipWin.addEventListener('pagehide', () => { pipWin = null; panelDoc = null; });
      return true;
    } catch (e) { return false; }
  }

  function renderPanel() {
    if (!panelDoc) return;
    const i = Math.max(0, index());
    panelDoc.open(); panelDoc.write(panelHTML(i)); panelDoc.close();
    wirePanel();
    if (recorder) {
      const s = panelDoc.getElementById('status');
      if (s) s.textContent = 'REC ' + (recStart ? '· ' + clock() : '');
    }
  }

  function closePanel() {
    if (pipWin) { try { pipWin.close(); } catch (e) {} }
    pipWin = null; panelDoc = null;
  }

  /* ---- recording -------------------------------------------------------- */
  const clock = () => {
    const s = Math.floor((Date.now() - recStart) / 1000);
    return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  };

  function pickMime(hasAudio) {
    const withA = ['video/mp4;codecs=avc1,opus', 'video/mp4;codecs=avc1.42E01E,opus', 'video/mp4'];
    const noA   = ['video/mp4;codecs=avc1', 'video/mp4;codecs=avc1.42E01E', 'video/mp4'];
    const webm  = ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm'];
    for (const m of (hasAudio ? withA : noA).concat(webm)) {
      if (MediaRecorder.isTypeSupported(m)) return m;
    }
    return '';
  }

  async function getDisplay() {
    const opts = {
      video: { displaySurface: 'browser', cursor: 'never', frameRate: { ideal: 30 },
               width: { ideal: 1920 }, height: { ideal: 1080 } },
      audio: false, preferCurrentTab: true,
      selfBrowserSurface: 'include', surfaceSwitching: 'exclude'
    };
    try {
      return await navigator.mediaDevices.getDisplayMedia(opts);
    } catch (e) {
      if (e && (e.name === 'TypeError' || e.name === 'OverconstrainedError')) {
        const clone = JSON.parse(JSON.stringify(opts));
        delete clone.video.cursor;
        return await navigator.mediaDevices.getDisplayMedia(clone);
      }
      throw e;
    }
  }

  async function startRecording() {
    try {
      const display = await getDisplay();
      try {
        micStream = await navigator.mediaDevices.getUserMedia({
          video: false,
          audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true }
        });
      } catch (e) { micStream = null; }

      recStream = new MediaStream([
        ...display.getVideoTracks(),
        ...(micStream ? micStream.getAudioTracks() : [])
      ]);
      const mime = pickMime(!!micStream);
      const opts = { videoBitsPerSecond: 6000000 };
      if (micStream) opts.audioBitsPerSecond = 128000;
      if (mime) opts.mimeType = mime;
      recorder = new MediaRecorder(recStream, opts);
      chunks = [];
      recorder.ondataavailable = (e) => { if (e.data && e.data.size) chunks.push(e.data); };
      recorder.onstop = () => {
        const type = recorder.mimeType || 'video/webm';
        const ext = type.includes('mp4') ? 'mp4' : 'webm';
        const blob = new Blob(chunks, { type });
        lastURL = URL.createObjectURL(blob);
        const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
        const a = document.createElement('a');
        a.href = lastURL; a.download = 'results-talk-' + stamp + '.' + ext;
        document.body.appendChild(a); a.click(); a.remove();
        cleanupRecording();
        renderPanel();
      };
      recorder.start(1000);
      recStart = Date.now();
      document.body.classList.add('recording');
      recTimer = setInterval(() => {
        if (panelDoc) {
          const s = panelDoc.getElementById('status');
          if (s) s.textContent = 'REC · ' + clock();
        }
      }, 500);
      display.getVideoTracks()[0].addEventListener('ended', stopRecording);
      renderPanel();
    } catch (e) {
      camError('recording: ' + (e && e.name ? e.name : e));
      cleanupRecording();
    }
  }

  function stopRecording() {
    if (recorder && recorder.state !== 'inactive') recorder.stop();
  }

  function cleanupRecording() {
    clearInterval(recTimer); recTimer = null;
    document.body.classList.remove('recording');
    if (recStream) recStream.getTracks().forEach(t => t.stop());
    if (micStream) micStream.getTracks().forEach(t => t.stop());
    recStream = null; micStream = null; recorder = null; recStart = 0;
  }

  async function toggleRecord() {
    if (recorder) { stopRecording(); return; }
    if (!pipWin) { const ok = await openPanel(); if (!ok) return; }
    await startRecording();
  }

  /* ---- keys: deck owns navigation, the shell owns the rest -------------- */
  document.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const t = e.target;
    if (t && t.closest && t.closest('button, a, input, textarea, select, [contenteditable="true"]')) return;
    const k = e.key;
    if (k === 'c' || k === 'C') { e.preventDefault(); toggleCam(); }
    if (k === 'n' || k === 'N') { e.preventDefault(); pipWin ? closePanel() : openPanel(); }
    if (k === 'r' || k === 'R') {
      e.preventDefault();
      // open the panel and start in the same gesture so activation is not lost
      const startNow = () => toggleRecord();
      if (!pipWin) { openPanel().then(startNow); } else { startNow(); }
    }
    if (k === 'h' || k === 'H') { e.preventDefault(); document.body.classList.toggle('chrome-off'); }
    if (k === 'f' || k === 'F') {
      e.preventDefault();
      if (!document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {});
      else document.exitFullscreen().catch(() => {});
    }
  });

  /* ---- follow slide changes to refresh the panel ------------------------ */
  setInterval(() => {
    const i = index();
    if (i !== shownIndex) {
      shownIndex = i;
      if (panelDoc) renderPanel();
    }
  }, 220);

  /* ---- touch bar -------------------------------------------------------- */
  const bar = document.getElementById('touchbar');
  if (bar) {
    bar.querySelector('[data-t="prev"]').addEventListener('click', () => go(-1));
    bar.querySelector('[data-t="next"]').addEventListener('click', () => go(1));
    bar.querySelector('[data-t="cam"]').addEventListener('click', toggleCam);
  }

  /* The deck already reads location.hash at startup and owns navigation; a
     second jump here fires show() twice, marks the target slide is-leaving and
     animates it out, which renders blank. Do not navigate from the shell. */
})();
"""

TOUCHBAR = """
<nav id="touchbar" aria-label="Touch controls">
  <button type="button" data-t="prev" aria-label="Previous slide">prev</button>
  <button type="button" data-t="cam" aria-label="Camera">cam</button>
  <button type="button" data-t="next" aria-label="Next slide">next</button>
</nav>
"""

CAMBAY = """
<div id="cam" role="button" tabindex="0" aria-label="Camera preview, press C to toggle">
  <span class="cam-ring" aria-hidden="true"></span>
  <span class="cam-hint"><b>press C</b>camera on</span>
  <video autoplay playsinline muted></video>
</div>
<div id="cam-error" role="alert"></div>
"""


def main() -> int:
    html = INDEX.read_text()
    takes = parse_script()

    fonts = build_fonts()
    style = (TOKENS.read_text() + "\n" + fonts + "\n" + DECK_CSS.read_text()
             + SHELL_CSS)

    # swap the external stylesheets + font links for one inline block
    html = re.sub(r'<link rel="stylesheet" href="\.\./tokens\.css">\s*', "", html)
    html = re.sub(r'<link rel="preconnect"[^>]*>\s*', "", html)
    html = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*>\s*', "", html)
    html = html.replace('<link rel="stylesheet" href="deck.css">',
                        "<style>\n" + style + "\n</style>")
    # the favicon is the only other external request; drop it
    html = re.sub(r'<link rel="icon"[^>]*>\s*', "", html)

    html = inject_notes(html, takes)
    html = html.replace("</body>", CAMBAY + TOUCHBAR + "\n<script>\n" + SHELL_JS + "\n</script>\n</body>")

    leftovers = re.findall(r'(?:https?://[^"\')\s]+|href="\.\./[^"]+")', html)
    leftovers = [u for u in leftovers if "fonts.gstatic" not in u and "w3.org" not in u]
    if leftovers:
        print("EXTERNAL REFERENCES LEFT:", leftovers[:5])

    OUT.write_text(html)
    print(f"{OUT.name}: {OUT.stat().st_size} bytes | takes {len(takes)} | "
          f"notes {html.count('class=\"notes\"')} | fonts {fonts.count('@font-face')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
