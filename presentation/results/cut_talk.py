#!/usr/bin/env python3
"""Cut the raw results-talk recording into the published edit.

Cuts are (start, end) in seconds of the SOURCE file. Kept ranges run from the
last word before a seam to the first word after it, so no cut lands mid-word.
Timings come from silencedetect (speech 7.08 -> 388.16) and whisper.cpp word
timestamps for the three self-corrections.

    python3 cut_talk.py <source.mp4> <output.mp4>
"""
from __future__ import annotations

import subprocess
import sys

# Kept ranges. Gaps between them are dead air or a corrected false start.
RANGES = [
    (6.88, 95.30),     # cold open through take 3, ends 0.42s into the pause
    (97.55, 112.15),   # ends after "the same depth"
    (115.58, 165.00),  # resumes on "depth four"; drops "and every time, not every time,"
    (166.75, 209.86),  # ends after "When I add"
    (212.24, 231.45),  # "the target type to the score" through "The model";
                       # drops "I mean the target to the score"
    (234.20, 276.40),  # resumes on "never sees it at prediction time"; drops the first attempt
    (278.20, 388.30),  # "So what does the request itself buy you" through the last word
]

FADE = 0.01  # 10 ms: a splice guard only. 30 ms ate phonemes at these boundaries.


def main() -> int:
    src, dst = sys.argv[1], sys.argv[2]
    parts = []
    for i, (a, b) in enumerate(RANGES):
        dur = b - a
        parts.append(
            f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}];"
            f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d={FADE},"
            f"afade=t=out:st={dur - FADE:.3f}:d={FADE}[a{i}]"
        )
    joined = "".join(f"[v{i}][a{i}]" for i in range(len(RANGES)))
    graph = ";".join(parts) + f";{joined}concat=n={len(RANGES)}:v=1:a=1[vout][aout]"

    cmd = [
        "ffmpeg", "-v", "warning", "-y", "-i", src,
        "-filter_complex", graph,
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-crf", "23", "-preset", "slow",
        "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-movflags", "+faststart",
        dst,
    ]
    subprocess.run(cmd, check=True)
    total = sum(b - a for a, b in RANGES)
    print(f"cut {total:.1f}s from {len(RANGES)} ranges -> {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
