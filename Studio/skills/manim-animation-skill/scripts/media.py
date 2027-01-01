"""Native frame checks, subtitle generation, inspection sheets and single-pass audio mix."""

from fractions import Fraction
import json
import math
import subprocess
import textwrap

import av
import numpy as np
from PIL import Image, ImageDraw
from alignment import require


def run(*args):
    return subprocess.run(
        list(map(str, args)), check=True, capture_output=True, text=True
    ).stdout


def inspect_video(path, frames, fps, audio=False):
    streams = json.loads(
        run(
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-show_streams",
            "-of",
            "json",
            path,
        )
    )["streams"]
    require(len(streams) == 1 + int(audio), "Unexpected stream count")
    video = next(s for s in streams if s["codec_type"] == "video")
    size = (1920, 1080) if fps == 30 else (854, 480)
    require(
        (video["width"], video["height"]) == size
        and video["pix_fmt"] == "yuv420p"
        and video["codec_name"] == "h264",
        "Expected H.264 yuv420p at native size",
    )
    require(
        int(video["nb_read_frames"]) == frames
        and Fraction(video["avg_frame_rate"]) == fps
        and Fraction(video["r_frame_rate"]) == fps
        and abs(float(video["start_time"])) < 0.001
        and abs(float(video["duration"]) - frames / fps) < 0.001,
        f"Frame mismatch for {path.name}, expected {frames} at {fps} fps, got {video['nb_read_frames']}",
    )
    result = dict(frames=frames, fps=fps, size=size, profile=video["profile"])
    if audio:
        track = next(s for s in streams if s["codec_type"] == "audio")
        require(
            track["codec_name"] == "aac"
            and abs(float(track["start_time"])) < 0.002
            and abs(float(track["duration"]) - frames / fps) < 0.05,
            "Audio duration or start offset failed",
        )
        peak = 0
        with av.open(str(path)) as container:
            for frame in container.decode(audio=0):
                peak = max(peak, float(np.max(np.abs(frame.to_ndarray()))))
        require(0.0001 < peak < 1, f"Check silent or clipping audio. Peak {peak}")
        result.update(
            audio_seconds=float(track["duration"]),
            peak_dbfs=round(20 * math.log10(peak), 3),
        )
    return result


def sheets(video, plan, folder):
    count = plan["end"] - plan["start"]
    marks = {0, count - 1}
    for cue in plan["cues"]:
        marks.update((cue["frame"], min(count - 1, cue["frame"] + plan["fps"] // 2)))
    sheet = None
    with av.open(str(video)) as container:
        slot = 0
        for i, frame in enumerate(container.decode(video=0)):
            if i not in marks:
                continue
            if slot % 12 == 0:
                sheet = Image.new("RGB", (1440, 1160), "#101318")
            x, y = 480 * (slot % 3), 290 * ((slot % 12) // 3)
            sheet.paste(
                frame.to_image().resize((480, 270), Image.Resampling.LANCZOS), (x, y)
            )
            ImageDraw.Draw(sheet).text(
                (x + 8, y + 270), f"{plan['id']}   frame {i}", fill="white"
            )
            slot += 1
            if slot % 12 == 0 or slot == len(marks):
                sheet.save(folder / f"sheet-{(slot - 1) // 12 + 1}.png")
    require(slot == len(marks), "Missing QA captures")


def timecode(seconds):
    minutes, remainder = divmod(round(seconds * 1000), 60000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{remainder // 1000:02},{remainder % 1000:03}"


def write_text_tracks(out, plans, rows):
    chapters = []
    captions = []
    for scene in plans:
        if scene["chapter"]:
            chapters.append(timecode(scene["start"] / 30)[:8] + " " + scene["chapter"])
    require(chapters and plans[0]["chapter"], "Give the opening a chapter name")
    (out / "Chapters.txt").write_text("\n".join(chapters) + "\n", encoding="utf-8")
    start = 0
    for i, row in enumerate(rows):
        phrase = " ".join(r["word"] for r in rows[start : i + 1])
        end = row["end"]
        if i + 1 < len(rows):
            following = rows[i + 1]
            if (
                not phrase.endswith((".", "!", "?"))
                and following["end"] - rows[start]["start"] < 5
                and following["start"] - end < 0.65
                and len(phrase) + len(following["word"]) < 72
            ):
                continue
            end = min(end + 0.25, following["start"])
        interval = f"{timecode(rows[start]['start'])} --> {timecode(end)}"
        captions.append(
            f"{len(captions) + 1}\n{interval}\n{textwrap.fill(phrase, width=40, break_long_words=False, break_on_hyphens=False)}\n"
        )
        start = i + 1
    (out / "Subtitles.srt").write_text("\n".join(captions), encoding="utf-8")


def assemble(out, clips, audio, bed, plans, rows):
    # Controlled relative cache filenames, one continuous recording, zero intro offset.
    listing = out / "clips.ffconcat"
    listing.write_text(
        "ffconcat version 1.0\n"
        + "".join(
            f"file '../../../Cache/{clip.parent.name}/clip.mp4'\nduration {(p['end'] - p['start']) / 30:.9f}\n"
            for clip, p in zip(clips, plans)
        ),
        encoding="utf-8",
    )
    duration = plans[-1]["end"] / 30
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        listing,
        "-i",
        audio,
    ]
    chain = "[1:a:0]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS"
    if bed:
        args.extend(["-stream_loop", "-1", "-i", bed])
        chain += (
            ",asplit[speech][key];[2:a:0]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,"
            f"volume=0.14,atrim=duration={duration},afade=t=out:st={max(0, duration - 1.5)}:d=1.5[m];"
            "[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=450[duck];"
            "[speech][duck]amix=inputs=2:duration=first:normalize=0"
        )
    chain += f",alimiter=limit=0.89:level=false:latency=true,apad,atrim=duration={duration}[mix]"
    run(
        *args,
        "-filter_complex",
        chain,
        "-map",
        "0:v:0",
        "-map",
        "[mix]",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-map_metadata",
        "-1",
        "-movflags",
        "+faststart",
        out / "Video.mp4",
    )
    write_text_tracks(out, plans, rows)
    return inspect_video(out / "Video.mp4", plans[-1]["end"], 30, True)
