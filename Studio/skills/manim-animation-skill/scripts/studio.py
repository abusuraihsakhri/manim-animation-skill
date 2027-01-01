"""Run from any directory. All project state lives under PROJECT."""

import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from alignment import align, inputs, read, require, save, sha, validate
from media import assemble, inspect_video, run, sheets

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "assets/fonts"
GATES = [
    "Environment and fonts",
    "Script integrity",
    "Voiceover and transcript",
    "Word alignment",
    "Factual and numerical checks",
    "Storyboard coverage",
    "Visual relevance",
    "Typography",
    "Colour and identity",
    "Bounds and collisions",
    "Phrase synchronization",
    "Reading time",
    "Continuity and transitions",
    "Pilot inspection",
    "Every final scene",
    "Phone readability",
    "Audio continuity and listening",
    "Frames and A/V duration",
    "Assembled playback",
    "Delivery and rebuild",
]
TRACKS = ["Video.mp4", "Subtitles.srt", "Chapters.txt"]


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def preflight():
    import manimpango

    manifest = read(FONTS / "manifest.json")
    families = {
        "ebgaramond": "EB Garamond",
        "kalam": "Kalam",
        "inter": "Inter",
        "jetbrainsmono": "JetBrains Mono",
        "stixtwotext": "STIX Two Text",
    }
    available = set(manimpango.list_fonts())
    registered = []
    for name, record in manifest.items():
        path = FONTS / name
        require(sha(path) == record["original_sha256"], f"Changed font {name}")
        family = families[record["google_fonts_path"].split("/")[1]]
        if family not in available:
            require(
                manimpango.register_font(str(path)), f"Font registration failed {name}"
            )
            registered.append(name)
    missing = {
        "Kalam",
        "EB Garamond",
        "STIX Two Text",
        "Inter",
        "JetBrains Mono",
    } - set(manimpango.list_fonts())
    require(not missing, f"Missing font families {missing}")
    return dict(
        python=sys.version.split()[0],
        fonts=sha(FONTS / "manifest.json"),
        registered=registered,
        packages={
            name: importlib.metadata.version(name)
            for name in ("manim", "manimpango", "numpy", "av", "Pillow")
        },
        tools={
            name: run(name, "-version").splitlines()[0]
            for name in ("ffmpeg", "ffprobe")
        },
        tex=bool(shutil.which("latex") and shutil.which("dvisvgm")),
        helpers={f.name: sha(f) for f in HERE.glob("*.py")},
    )


def timeline(board, alignment, fps):
    rows = alignment["words"]
    total = math.ceil(alignment["samples"] * fps / 16000)
    plans = []
    seen = set()
    previous = 0
    for index, scene in enumerate(board):
        name = scene["id"]
        require(
            re.fullmatch("[A-Za-z][A-Za-z0-9_]{0,47}", name)
            and name.lower() not in seen,
            "Unsafe or repeated scene id",
        )
        seen.add(name.lower())
        require(
            all(scene[k].strip() for k in ("entry", "exit", "check")) and scene["cues"],
            "Fill scene states, check and cues",
        )
        require(index or scene["chapter"].strip(), "Opening chapter missing")
        if index:
            require(
                scene["entry"] == plans[-1]["exit"]
                or scene["entry"].startswith("cut:"),
                "Handoff mismatch. Explain an intentional cut with cut:",
            )
        first = scene["cues"][0]["at"]
        start = round(rows[first]["start"] * fps) if index else 0
        if index:
            plans[-1]["end"] = start
        cues = []
        for cue in scene["cues"]:
            i = cue["at"]
            require(
                i == previous and cue["action"].strip(),
                f"Missing action or skipped word at {previous}",
            )
            previous = i + len(cue["phrase"].split())
            require(
                previous > i
                and cue["phrase"] == " ".join(w["word"] for w in rows[i:previous]),
                f"Incorrect phrase at {i}",
            )
            frame = round(rows[i]["start"] * fps) - start
            require(
                frame >= 0 and (not cues or frame > cues[-1]["frame"]),
                "Coincident cues. Merge actions",
            )
            cues.append(dict(cue, frame=frame))
        plans.append(dict(scene, cues=cues, start=start, end=total, fps=fps))
    require(previous == len(rows), "Storyboard ends before narration")
    for plan in plans:
        require(
            plan["cues"][-1]["frame"] < plan["end"] - plan["start"], "Empty final cue"
        )
    return plans


def render_scene(root, plan, key):
    from manim import tempconfig
    from theme import BG_HEX

    cache = root / "Cache"
    cache.mkdir(exist_ok=True)
    dest = cache / key
    if dest.exists():
        receipt = read(dest / "check.json")
        require(
            receipt["sha256"] == sha(dest / "clip.mp4"),
            "Cached clip changed. Quarantine its cache directory",
        )
        print("Reusing", plan["id"], key[:10])
        return dest / "clip.mp4"
    fps = plan["fps"]
    name = plan["id"]
    source = root / "Scenes" / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, source)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(source.parent))
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        folder = Path(tmp)
        with tempconfig(
            dict(
                renderer="cairo",
                media_dir=str(folder / "media"),
                output_file="scene",
                pixel_width=1920 if fps == 30 else 854,
                pixel_height=1080 if fps == 30 else 480,
                frame_rate=fps,
                background_color=BG_HEX,
                disable_caching=True,
                write_to_movie=True,
                format="mp4",
                preview=False,
                progress_bar="none",
                verbosity="ERROR",
            )
        ):
            scene = module.Shot()
            scene.plan = plan
            scene.render()
            clip = folder / "clip.mp4"
            shutil.copyfile(scene.renderer.file_writer.movie_file_path, clip)
        receipt = inspect_video(clip, plan["end"] - plan["start"], fps)
        sheets(clip, plan, folder)
        save(
            folder / "check.json",
            dict(receipt, plan=plan, log=scene.log, sha256=sha(clip)),
        )
        stage = folder / "complete"
        stage.mkdir()
        for file in folder.iterdir():
            if file.is_file():
                file.replace(stage / file.name)
        stage.replace(dest)
    print("Rendered", name, key[:10], receipt)
    return dest / "clip.mp4"


def project_state(root):
    voice, words, source = inputs(root)
    alignment = read(root / "Alignment/words.json")
    validate(alignment, words, source)
    board = read(root / "storyboard.json")
    plans = timeline(board, alignment, 30)
    env = preflight()
    scenes = root / "Scenes"
    scenes.mkdir(exist_ok=True)
    names = {p["id"] + ".py" for p in plans}
    shared = {
        str(f.relative_to(scenes)): sha(f)
        for f in scenes.rglob("*")
        if f.is_file()
        and "__pycache__" not in f.parts
        and f.relative_to(scenes).as_posix() not in names
    }
    sources = {
        name: sha(scenes / name) if (scenes / name).is_file() else None
        for name in names
    }
    bed = root / "Input/music.wav"
    context = dict(
        environment=env,
        source=source,
        alignment=sha(root / "Alignment/words.json"),
        shared=shared,
    )

    def key(plan):
        return fingerprint([context, plan, sources[plan["id"] + ".py"]])

    draft = timeline(board, alignment, 15)
    manifest = dict(
        context,
        scenes=sources,
        plans=plans,
        bed=sha(bed) if bed.exists() else None,
        pilot=[key(p) for p in draft],
        native=[key(p) for p in plans],
    )
    build = fingerprint(manifest)
    qa = root / "QC" / build
    save(qa / "manifest.json", manifest)
    return voice, alignment, bed if bed.exists() else None, plans, draft, manifest, qa


def record(root, qa, manifest):
    checks = qa / "reviews.json"
    reviews = read(checks) if checks.exists() else {}
    for kind in ("pilot", "native"):
        for key in manifest[kind]:
            folder = root / "Cache" / key
            if (folder / "check.json").exists():
                require(
                    sha(folder / "clip.mp4") == read(folder / "check.json")["sha256"],
                    "Changed cached video",
                )
            else:
                require(
                    not any(
                        int(i) >= (8 if kind == "pilot" else 15)
                        and item["status"] == "PASS"
                        for i, item in reviews.items()
                    ),
                    "Missing reviewed render",
                )
    if (qa / "assembly.json").exists():
        for name, digest in read(qa / "assembly.json")["files"].items():
            require(
                sha(qa / "Preview" / name) == digest,
                "Preview changed. Restore the reviewed files or rebuild",
            )
    return reviews


def report(qa, reviews):
    lines = ["# Quality review", "", f"Build \u0060{qa.name}\u0060", ""]
    for i, title in enumerate(GATES, 1):
        review = reviews.get(str(i), {})
        lines.append(
            f"{i}. **{title}** · {review.get('status', 'PENDING')}  \n   {review.get('evidence', '')}"
        )
    (qa / "Quality Report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument(
        "command",
        choices=[
            "doctor",
            "align",
            "plan",
            "pilot",
            "render",
            "assemble",
            "review",
            "release",
            "status",
        ],
    )
    parser.add_argument("--import-words", type=Path)
    parser.add_argument("--cuts", type=Path)
    parser.add_argument(
        "--review", type=Path, help="JSON array of gate, status and evidence objects"
    )
    args = parser.parse_args()
    root = args.project.resolve()
    cmd = args.command
    if cmd == "doctor":
        print(json.dumps(preflight(), indent=2))
        return
    if cmd == "align":
        align(root, args.import_words, args.cuts)
        return
    voice, alignment, bed, plans, draft, manifest, qa = project_state(root)
    print("QC/" + qa.name)
    reviews = record(root, qa, manifest)

    def passed(first, last):
        missing = [
            i
            for i in range(first, last + 1)
            if reviews.get(str(i), {}).get("status") != "PASS"
        ]
        require(not missing, f"Required review gates {missing}")

    def clips(kind):
        paths = [root / "Cache" / k / "clip.mp4" for k in manifest[kind]]
        require(
            all((p.parent / "check.json").exists() for p in paths),
            f"Complete {kind} renders first",
        )
        return paths

    if cmd in ("pilot", "render"):
        require(all(manifest["scenes"].values()), "Write each Scenes/<id>.py first")
        if cmd == "render":
            passed(1, 14)
        else:
            passed(1, 7)
        kind = "pilot" if cmd == "pilot" else "native"
        for plan, key in zip(draft if cmd == "pilot" else plans, manifest[kind]):
            render_scene(root, plan, key)
    elif cmd == "assemble":
        passed(1, 14)
        paths = clips("native")
        require(
            len({read(p.parent / "check.json")["profile"] for p in paths}) == 1,
            "Mixed codec profiles",
        )
        out = qa / "Preview"
        if not (qa / "assembly.json").exists():
            out.mkdir(exist_ok=True)
            result = assemble(out, paths, voice, bed, plans, alignment["words"])
            save(
                qa / "assembly.json",
                dict(result, files={n: sha(out / n) for n in TRACKS}),
            )
        print(read(qa / "assembly.json"))
    elif cmd == "review":
        require(args.review, "Supply --review evidence.json")
        events = read(args.review)
        for event in events:
            i = event["gate"]
            require(
                event.get("build") == qa.name, "Review must identify the current build"
            )
            require(
                type(i) is int
                and 1 <= i <= 20
                and event["status"] in ("PASS", "FAIL")
                and event["evidence"].strip(),
                "Supply gate 1-20, PASS or FAIL and concrete evidence",
            )
            if event["status"] == "PASS":
                if i >= 8:
                    passed(1, 7)
                    clips("pilot")
                if i >= 15:
                    passed(1, 14)
                    clips("native")
                if i >= 17:
                    require((qa / "assembly.json").exists(), "Assemble a preview first")
                if i == 20:
                    passed(1, 19)
            else:
                reviews = {k: v for k, v in reviews.items() if int(k) < i}
            reviews[str(i)] = event
        history = qa / "review-history.json"
        prior = read(history) if history.exists() else []
        save(history, prior + events)
        save(qa / "reviews.json", reviews)
    report(qa, reviews)
    print(
        "Pending or failed:",
        [i for i in range(1, 21) if reviews.get(str(i), {}).get("status") != "PASS"],
    )
    if cmd == "release":
        passed(1, 20)
        clips("native")
        require((qa / "assembly.json").is_file(), "Missing preview checks")
        dest = root / "Final" / qa.name
        require(not dest.exists(), "Existing release preserved")
        dest.parent.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            stage = Path(tmp) / "delivery"
            stage.mkdir()
            for name in TRACKS:
                shutil.copyfile(qa / "Preview" / name, stage / name)
                require(
                    sha(stage / name) == read(qa / "assembly.json")["files"][name],
                    "Delivery copy mismatch",
                )
            for name in [
                "Quality Report.md",
                "manifest.json",
                "assembly.json",
                "reviews.json",
            ]:
                shutil.copyfile(qa / name, stage / name)
            stage.replace(dest)
        print(dest)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.stderr or str(exc))
