"""Align a spoken English transcript locally or import reviewed word intervals."""

import difflib
import hashlib
import json
import re
import subprocess

import numpy as np


def sha(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        return digest.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".partial")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tokens(text):
    return re.findall(r"\S+", text)


def spell(word):
    return re.sub("[^A-Z']", "", word.upper().replace("’", "'"))


def inputs(root):
    folder = root / "Input"
    audio = [
        f
        for f in folder.glob("voiceover.*")
        if f.suffix.lower() in (".wav", ".mp3", ".flac", ".m4a")
    ]
    require(len(audio) == 1, "Supply one Input/voiceover.wav, mp3, m4a or flac")
    script = folder / "script.txt"
    words = tokens(script.read_text(encoding="utf-8-sig"))
    require(words, "Empty script")
    return audio[0], words, {"audio": sha(audio[0]), "script": sha(script)}


def align_chunk(model, labels, samples, words, offset):
    import torch
    import torchaudio.functional as af

    require(
        len(samples) <= 16000 * 90,
        "Split at natural pauses into intervals under 90 s or import alignment",
    )
    spoken = [spell(w) for w in words]
    require(
        all(spoken)
        and not re.search(r"[^a-zA-Z'’.,!?;:\s“”\"()…–—-]", " ".join(words)),
        "Use explicit imported intervals for numbers, symbols or unsupported languages",
    )
    transcript = "|".join(spoken)
    targets = torch.tensor([[labels.index(c) for c in transcript]], dtype=torch.int32)
    with torch.inference_mode():
        emission = model(torch.from_numpy(samples)[None])[0].log_softmax(-1)
        path, scores = af.forced_align(emission, targets)
        spans = af.merge_tokens(path[0], scores[0].exp())
        decoded = torch.unique_consecutive(emission[0].argmax(-1)).tolist()
    require([s.token for s in spans] == targets[0].tolist(), "Incomplete CTC path")
    scale = len(samples) / 16000 / emission.size(1)
    rows = []
    pos = 0
    for word, normalized in zip(words, spoken):
        chars = spans[pos : pos + len(normalized)]
        rows.append(
            dict(
                word=word,
                start=offset + chars[0].start * scale,
                end=offset + chars[-1].end * scale,
                score=round(sum(c.score for c in chars) / len(chars), 4),
            )
        )
        pos += len(normalized) + 1
    heard = "".join(labels[i] for i in decoded if i).replace("|", " ").split()
    changes = [
        {
            "script": spoken[i:j],
            "decoded": heard[a:b],
            "at": rows[min(i, len(rows) - 1)]["start"],
        }
        for op, i, j, a, b in difflib.SequenceMatcher(
            None, spoken, heard, autojunk=False
        ).get_opcodes()
        if op != "equal"
    ]
    return rows, changes


def validate(data, words, source):
    require(
        data["source"] == source,
        "Changed script or recording. Align again in a fresh project",
    )
    require(
        [r["word"] for r in data["words"]] == words,
        "Missing, reordered or changed transcript tokens",
    )
    last = 0
    for row in data["words"]:
        require(
            last <= row["start"] < row["end"] <= data["samples"] / 16000 + 1e-6,
            f"Invalid interval {row}",
        )
        last = row["end"]


def align(root, imported=None, chunks=None):
    audio, words, source = inputs(root)
    folder = root / "Alignment"
    folder.mkdir(exist_ok=True)
    target = folder / "words.json"
    require(
        not target.exists(),
        "Existing alignment. Preserve previous work by starting a new project",
    )
    pcm = folder / "speech.f32"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-y",
            "-i",
            str(audio),
            "-map",
            "0:a:0",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-f",
            "f32le",
            str(pcm),
        ],
        check=True,
    )
    samples = np.memmap(pcm, dtype="<f4", mode="c")
    result = dict(source=source, samples=len(samples), words=[], differences=[])
    if imported:
        result.update(
            words=read(imported),
            method="external word intervals",
            import_sha256=sha(imported),
        )
    else:
        import torch
        from torchaudio.pipelines import WAV2VEC2_ASR_BASE_960H as bundle

        torch.set_num_threads(min(6, torch.get_num_threads()))
        cuts = read(chunks) if chunks else []
        bounds = [[0, 0], *cuts, [len(words), len(samples)]]
        require(
            all(
                0 < j - i and 0 < b - a <= 90 * 16000
                for (i, a), (j, b) in zip(bounds, bounds[1:])
            ),
            "Provide --cuts with increasing [next_word_index, sample_at_16kHz] pairs under 90 seconds apart",
        )
        model = bundle.get_model().eval()
        result.update(method="WAV2VEC2_ASR_BASE_960H CTC", bounds=bounds)
        for (i, a), (j, b) in zip(bounds, bounds[1:]):
            rows, diff = align_chunk(
                model, bundle.get_labels(), samples[a:b], words[i:j], a / 16000
            )
            result["words"].extend(rows)
            result["differences"].extend(diff)
    del samples
    pcm.unlink()
    validate(result, words, source)
    save(target, result)
    cues = []
    start = 0
    for i, word in enumerate(words):
        if (
            i - start >= 8
            or word.endswith((".", "!", "?", ",", ";", ":"))
            or i == len(words) - 1
        ):
            cues.append(
                {"at": start, "phrase": " ".join(words[start : i + 1]), "action": ""}
            )
            start = i + 1
    board = root / "storyboard.json"
    if not board.exists():
        save(
            board,
            [
                dict(
                    id="Opening",
                    chapter="",
                    entry="clear",
                    exit="",
                    check="",
                    cues=cues,
                )
            ],
        )
    print(
        len(words),
        "words,",
        round(result["samples"] / 16000, 3),
        "seconds,",
        len(result["differences"]),
        "decoder discrepancies to inspect",
    )
