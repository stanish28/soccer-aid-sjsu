"""Edit the LaunchKit demo video from one raw screen recording. Needs only Python 3.9+ and ffmpeg.

    python demo/edit.py --raw "C:/Users/me/LaunchKit demo/take.mkv" --cuts demo/cuts.json \
        --voiceover "C:/Users/me/LaunchKit demo/voiceover" --out "C:/Users/me/LaunchKit demo/LaunchKit-demo.mp4"

The cuts file lists the parts of the raw take to keep, in order, in seconds of the raw take:

    [{"start": 0, "end": 15, "scene": 1}, {"start": 15, "end": 35, "scene": 2, "caption": "optional text"}, ...]

Everything between two kept parts is cut. Where a cut is longer than --min-skip seconds, the next part
opens with the caption "skipped ahead N seconds", N being the length of the cut. Scene 6 (the payment)
carries "Stripe test mode, no real money" for its whole length, and the video opens with a note that it
was recorded on a development copy (--no-dev-note leaves it out).

Voiceover clips are found by scene number: 01-intro.mp3, 02-problem.mp3, ..., 13-close.mp3. Any file
whose name starts with the two-digit scene number and ends in .mp3, .wav or .m4a counts. Each clip starts
where its scene starts; a scene without a clip stays silent. The raw take's own sound is not used.

Captions are burned in with ffmpeg's subtitles filter (libass), so no font file path is needed. Every
path goes to ffmpeg as its own argument, never through a shell, so spaces in paths work on Windows and
macOS alike.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

WIDTH, HEIGHT, FPS = 1920, 1080, 30
MIN_LEN, MAX_LEN = 180.0, 300.0  # the event's limit: 3 to 5 minutes
DEV_NOTE = ("Recorded on a development copy of LaunchKit (same code as the submitted @launchkit agents, "
            "which were offline at recording time).")
# Shown on two lines with a manual break, over one box drawn behind both lines, so the box is even.
DEV_NOTE_LINES = ("Recorded on a development copy of LaunchKit",
                  "(same code as the submitted @launchkit agents, which were offline at recording time).")
NOTE_BOX = (160, 880, 1600, 130)  # x, y, width, height of the box at 1920x1080
DEV_NOTE_SECONDS = 6.0
PAYMENT_SCENE = 6
PAYMENT_NOTE = "Stripe test mode, no real money"
SKIP_SECONDS = 3.0  # how long a "skipped ahead" caption stays up
AUDIO_EXT = (".mp3", ".wav", ".m4a")


@dataclass
class Segment:
    start: float
    end: float
    scene: int
    caption: str = ""
    out_start: float = 0.0  # where it lands in the finished video
    skipped: float = 0.0  # seconds cut just before it

    @property
    def length(self) -> float:
        return self.end - self.start


@dataclass
class Plan:
    segments: list[Segment]
    captions: list[tuple[float, float, str, str]] = field(default_factory=list)  # (from, to, text, style)
    scene_starts: dict[int, float] = field(default_factory=dict)
    clips: list[tuple[int, Path, float]] = field(default_factory=list)  # (scene, file, starts at)
    total: float = 0.0
    warnings: list[str] = field(default_factory=list)


def load_cuts(path: Path, raw_length: float | None = None, fit: bool = False) -> list[Segment]:
    items = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(items, list) or not items:
        raise SystemExit(f"{path}: expected a non-empty list of {{start, end, scene}}")
    if fit and raw_length:
        # Testing only: scale every time so the whole cuts file fits the raw take.
        try:
            last = max(float(item["end"]) for item in items)
        except (KeyError, TypeError, ValueError) as exc:
            raise SystemExit(f"{path}: every entry needs a numeric end ({exc})")
        if last > raw_length:
            k = raw_length / last
            items = [{**item, "start": float(item["start"]) * k, "end": float(item["end"]) * k} for item in items]
            print(f"--fit-to-raw: scaled every cut time by {k:.3f} so the cuts end at {fmt(raw_length)}.")
    segments, last_end = [], 0.0
    for i, item in enumerate(items, 1):
        try:
            seg = Segment(float(item["start"]), float(item["end"]), int(item["scene"]),
                          str(item.get("caption") or "").strip())
        except (KeyError, TypeError, ValueError) as exc:
            raise SystemExit(f"{path}, entry {i}: needs numeric start, end and scene ({exc})")
        if seg.end <= seg.start:
            raise SystemExit(f"{path}, entry {i}: end ({seg.end}) must be after start ({seg.start})")
        if seg.start < last_end:
            raise SystemExit(f"{path}, entry {i}: starts at {seg.start}, before the previous entry ends ({last_end})")
        if raw_length is not None and seg.end > raw_length + 0.05:
            raise SystemExit(f"{path}, entry {i}: ends at {seg.end}s but the raw take is only {raw_length:.1f}s long "
                             "(the cuts file needs a raw take at least as long as its last end; for a test with "
                             "a shorter take, add --fit-to-raw)")
        if not 1 <= seg.scene <= 99:
            raise SystemExit(f"{path}, entry {i}: scene must be 1 to 99")
        segments.append(seg)
        last_end = seg.end
    return segments


def find_clips(folder: Path | None) -> dict[int, Path]:
    clips: dict[int, Path] = {}
    if not folder:
        return clips
    if not folder.is_dir():
        raise SystemExit(f"Voiceover folder not found: {folder}")
    for f in sorted(folder.iterdir()):
        m = re.match(r"(\d{2})[-_ ]", f.name)
        if m and f.suffix.lower() in AUDIO_EXT:
            clips.setdefault(int(m.group(1)), f)
    return clips


def plan(segments: list[Segment], clips: dict[int, Path], clip_length, min_skip: float, dev_note: bool) -> Plan:
    p = Plan(segments)
    t, prev_end = 0.0, None
    for seg in segments:
        seg.out_start = t
        if prev_end is not None:
            seg.skipped = seg.start - prev_end
        p.scene_starts.setdefault(seg.scene, t)
        t += seg.length
        prev_end = seg.end
    p.total = t

    if dev_note:
        p.captions.append((0.0, min(DEV_NOTE_SECONDS, p.total), DEV_NOTE, "Note"))
    for seg in segments:
        a, b = seg.out_start, seg.out_start + seg.length
        if seg.skipped >= min_skip:
            n = round(seg.skipped)
            p.captions.append((a, min(a + SKIP_SECONDS, b), f"skipped ahead {n} second{'s' if n != 1 else ''}", "Skip"))
        if seg.caption:
            p.captions.append((a, b, seg.caption, "Caption"))
        if seg.scene == PAYMENT_SCENE:
            p.captions.append((a, b, PAYMENT_NOTE, "Payment"))
    # Merge back-to-back payment captions so it reads as one, not a flicker at each cut.
    merged: list = []
    for c in sorted(p.captions, key=lambda c: (c[3], c[0])):
        if merged and merged[-1][3] == c[3] == "Payment" and abs(merged[-1][1] - c[0]) < 0.05:
            merged[-1] = (merged[-1][0], c[1], c[2], c[3])
        else:
            merged.append(c)
    p.captions = sorted(merged)

    scenes = sorted(p.scene_starts)
    for scene, clip in sorted(clips.items()):
        if scene not in p.scene_starts:
            p.warnings.append(f"{clip.name}: scene {scene} isn't in the cuts file, so this clip is left out")
            continue
        start = p.scene_starts[scene]
        p.clips.append((scene, clip, start))
        later = [p.scene_starts[s] for s in scenes if s > scene]
        room = (later[0] if later else p.total) - start
        length = clip_length(clip)
        if length and length > room + 0.25:
            p.warnings.append(f"{clip.name} is {length:.1f}s but scene {scene} lasts {room:.1f}s: "
                              "it runs over the next scene (keep more of the take, or shorten the line)")
    for scene in scenes:
        if scene not in clips:
            p.warnings.append(f"scene {scene} has no voiceover clip and stays silent")
    if not MIN_LEN <= p.total <= MAX_LEN:
        p.warnings.append(f"the video is {fmt(p.total)} long, outside the 3:00 to 5:00 the event allows")
    return p


def fmt(seconds: float) -> str:
    return f"{int(seconds // 60)}:{seconds % 60:04.1f}"


def ass_time(seconds: float) -> str:
    cs = max(0, round(seconds * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def ass_text(text: str) -> str:
    return text.replace("\\", "/").replace("{", "(").replace("}", ")").replace("\n", r"\N")


def write_ass(p: Plan, path: Path) -> None:
    # BorderStyle 3 = opaque box behind the text. Colours are &HAABBGGRR.
    box = "&H99000000"
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {WIDTH}", f"PlayResY: {HEIGHT}", "WrapStyle: 0",
        "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
        "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        # Note: plain text (BorderStyle 1, no outline); its box is drawn separately with the NoteBox style.
        "Style: Note,Arial,38,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1",
        f"Style: NoteBox,Arial,20,{box},{box},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        f"Style: Caption,Arial,40,&H00FFFFFF,&H00FFFFFF,{box},{box},0,0,0,0,100,100,0,0,3,14,0,2,220,220,70,1",
        f"Style: Skip,Arial,34,&H00FFFFFF,&H00FFFFFF,{box},{box},0,1,0,0,100,100,0,0,3,12,0,9,60,60,50,1",
        f"Style: Payment,Arial,36,&H00FFFFFF,&H00FFFFFF,{box},{box},1,0,0,0,100,100,0,0,3,12,0,8,60,60,50,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for a, b, text, style in p.captions:
        start, end = ass_time(a), ass_time(b)
        if style == "Note":
            # One rectangle (an ASS vector drawing) behind both lines, then the text on top, centred in it.
            x, y, w, h = NOTE_BOX
            lines.append(f"Dialogue: 0,{start},{end},NoteBox,,0,0,0,,"
                         f"{{\\an7\\pos({x},{y})\\p1}}m 0 0 l {w} 0 {w} {h} 0 {h}{{\\p0}}")
            body = r"\N".join(ass_text(line) for line in DEV_NOTE_LINES) if text == DEV_NOTE else ass_text(text)
            lines.append(f"Dialogue: 1,{start},{end},Note,,0,0,0,,{{\\an5\\pos({x + w // 2},{y + h // 2})}}{body}")
            continue
        lines.append(f"Dialogue: 0,{start},{end},{style},,0,0,0,,{ass_text(text)}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def tool(name: str, given: str | None) -> str:
    found = given or os.environ.get(name.upper()) or shutil.which(name)
    if not found:
        raise SystemExit(f"{name} not found. Install it (Windows: winget install Gyan.FFmpeg; macOS: brew install "
                         f"ffmpeg) or pass --{name} PATH.")
    return found


def media_length(ffprobe: str, path: Path) -> float | None:
    out = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=noprint_wrappers=1:nokey=1", str(path)], capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        return None


def build_command(ffmpeg: str, raw: Path, p: Plan, out: Path, ass_name: str, crf: int) -> list[str]:
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "warning", "-stats", "-y", "-i", str(raw)]
    for _, clip, _ in p.clips:
        cmd += ["-i", str(clip)]
    fc = []
    for i, seg in enumerate(p.segments):
        fc.append(f"[0:v]trim=start={seg.start:.3f}:end={seg.end:.3f},setpts=PTS-STARTPTS,"
                  f"fps={FPS},format=yuv420p[v{i}]")
    fc.append("".join(f"[v{i}]" for i in range(len(p.segments)))
              + f"concat=n={len(p.segments)}:v=1:a=0[cat]")
    fc.append(f"[cat]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,"
              f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,"
              f"subtitles=filename={ass_name}[vout]")
    # A silent bed sets the audio length to the video's; each clip is delayed to its scene start.
    fc.append(f"anullsrc=channel_layout=stereo:sample_rate=48000,atrim=0:{p.total:.3f}[bed]")
    labels = ["[bed]"]
    for k, (_, _, start) in enumerate(p.clips, 1):
        ms = round(start * 1000)
        fc.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms}[a{k}]")
        labels.append(f"[a{k}]")
    fc.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:dropout_transition=0:normalize=0[aout]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{p.total:.3f}", str(out)]
    return cmd


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cut, caption and voice the LaunchKit demo take into one 1080p MP4.")
    ap.add_argument("--raw", required=True, type=Path, help="raw screen recording (any size, e.g. .mkv or .mov)")
    ap.add_argument("--cuts", required=True, type=Path, help="cuts file, see demo/cuts.example.json")
    ap.add_argument("--voiceover", type=Path, help="folder with 01-intro.mp3 ... 13-close.mp3")
    ap.add_argument("--out", required=True, type=Path, help="output .mp4")
    ap.add_argument("--min-skip", type=float, default=2.0, help="cuts shorter than this get no caption (default 2)")
    ap.add_argument("--no-dev-note", action="store_true", help="leave out the opening development-copy note")
    ap.add_argument("--crf", type=int, default=20, help="x264 quality, lower is better (default 20)")
    ap.add_argument("--ffmpeg", help="path to ffmpeg (default: FFMPEG env var, then PATH)")
    ap.add_argument("--ffprobe", help="path to ffprobe (default: FFPROBE env var, then PATH)")
    ap.add_argument("--fit-to-raw", action="store_true",
                    help="testing only: scale the cuts file's times to fit a shorter raw take "
                         "(e.g. try cuts.example.json, which needs 6:03, on a 2-minute clip)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan and the ffmpeg command, render nothing")
    args = ap.parse_args(argv)

    ffmpeg, ffprobe = tool("ffmpeg", args.ffmpeg), tool("ffprobe", args.ffprobe)
    raw, out = args.raw.resolve(), args.out.resolve()
    if not raw.is_file():
        raise SystemExit(f"Raw take not found: {raw}")
    raw_len = media_length(ffprobe, raw)
    segments = load_cuts(args.cuts, raw_len, args.fit_to_raw)
    clips = find_clips(args.voiceover.resolve() if args.voiceover else None)
    p = plan(segments, clips, lambda f: media_length(ffprobe, f), args.min_skip, not args.no_dev_note)

    print(f"Raw take: {raw.name}, {fmt(raw_len) if raw_len else '?'} long. Finished video: {fmt(p.total)}.")
    for scene in sorted(p.scene_starts):
        clip = next((c.name for s, c, _ in p.clips if s == scene), "(silent)")
        print(f"  scene {scene:>2} at {fmt(p.scene_starts[scene])}  {clip}")
    for a, b, text, style in p.captions:
        print(f"  caption {fmt(a)}-{fmt(b)} [{style}] {text}")
    for w in p.warnings:
        print(f"WARNING: {w}", file=sys.stderr)

    with tempfile.TemporaryDirectory(prefix="launchkit-edit-") as tmp:
        # ffmpeg runs inside the temp folder and names the subtitles file without a path, which avoids
        # the filter-escaping trouble of Windows drive letters and spaces.
        ass = Path(tmp) / "captions.ass"
        write_ass(p, ass)
        cmd = build_command(ffmpeg, raw, p, out, ass.name, args.crf)
        if args.dry_run:
            print(subprocess.list2cmdline(cmd))
            return 0
        out.parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(cmd, cwd=tmp)
        if result.returncode:
            print("ffmpeg failed; the command was:\n" + subprocess.list2cmdline(cmd), file=sys.stderr)
            return result.returncode

    final = media_length(ffprobe, out)
    print(f"Wrote {out} ({fmt(final) if final else '?'}).")
    if final and not MIN_LEN <= final <= MAX_LEN:
        print(f"WARNING: {fmt(final)} is outside 3:00 to 5:00", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
