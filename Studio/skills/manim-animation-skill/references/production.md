# Local production

Use Python 3.10 or 3.11 in an isolated environment with FFmpeg and FFprobe on PATH. Install the included requirements from the skill root with `python -m pip install -r requirements.txt`. Use a compatible CPU build of torch and torchaudio for local English CTC. The first run downloads the 360 MB English model to the Torch cache. Existing word intervals skip that download. Install LaTeX with standalone and dvisvgm for MathTex. Verify tool versions, disk headroom, fonts and pilot runtime on the target machine. The renderer uses installed families and registers missing families from the package for this process. Check the actual font faces during the pilot. After changing installed font versions, use a fresh project to avoid stale cached text. See assets/fonts for font sources, original hashes and SIL notices.

Use a short writable project path, especially on Windows. Copy the text verbatim to Input/script.txt (UTF-8) and audio to Input/voiceover.wav, .flac, .mp3 or .m4a. With two files the default is voice alone. When the creator also supplies a cleared music bed and requests music, copy it to Input/music.wav. The mixer loops once across the full timeline, ducks the bed at gain 0.14 with a 6:1 sidechain, 40 ms attack and 450 ms release, and fades the tail. Inspect intelligibility, gain, loop seams and peaks. Keep the original narration at time zero and its native speaking rate.

Run these commands from the skill folder or substitute the absolute path of scripts/studio.py. PROJECT is the project path, quoted when needed.

```text
python -B scripts/studio.py PROJECT doctor
python -B scripts/studio.py PROJECT align
python -B scripts/studio.py PROJECT plan
python -B scripts/studio.py PROJECT review --review path/to/first-seven.json
python -B scripts/studio.py PROJECT pilot
python -B scripts/studio.py PROJECT review --review path/to/pilot-review.json
python -B scripts/studio.py PROJECT render
python -B scripts/studio.py PROJECT assemble
python -B scripts/studio.py PROJECT review --review path/to/final-review.json
python -B scripts/studio.py PROJECT status
python -B scripts/studio.py PROJECT release
```

## Alignment

Read Alignment/words.json. Index words by whitespace, starting at zero. The local model expects spoken English in words. It aligns the script even if speech is missing, so verify decoder differences, low scores, omissions, extra sentences and timing against sound and waveform. Scores flag inspection priority only. Single phonemes and stops may have short CTC intervals. Use actual speech boundaries for cue onsets. Record corrections, reasons and previous intervals separately. Keep the original hashes.

For longer recordings, identify real silence boundaries, reconcile each with the transcript, and run align with `--cuts cuts.json`. Supply an array of pairs such as `[[152,1024000],[310,2048000]]`. Each pair gives the next zero-based word index and absolute sample offset in the mono 16 kHz analysis stream. Omit the initial and final bounds. Keep each span at most 90 seconds. For large recordings allow 230 MB per hour for temporary analysis audio. Work chapter by chapter if appropriate and keep a single absolute sample clock. Never estimate final timings from text length.

For other languages, digits, formulas or existing alignment, use a suitable local forced aligner. Reconcile spoken expansions to the original tokens and pass `align --import-words aligned.json`, an ordered JSON array of objects such as `{"word":"Three","start":0.24,"end":0.63}` in absolute seconds. Preserve punctuation, split times only with acoustic evidence and review every mismatch. For unspaced scripts prepare a documented tokenized working transcript and preserve the original display text for captions. Verify script coverage and glyphs for every language. Stop the affected section if a genuine script/voice discrepancy needs the creator's decision.

## Rebuilds

The project contains the storyboard, Scenes, Alignment, Cache and QC. Each QC generation has a manifest with native and pilot cache keys in scene order. A new input pair needs a fresh project. For visual repairs edit the affected source and repeat plan. A new build needs fresh review records. Reference prior evidence only after comparing unchanged inputs and outputs. One coordinator runs project commands sequentially. If authorized to split work among agents, give each a disjoint scene file, locked handoff, cue range and shared style. Centralize shared helper edits, rendering, checks and release. Monitor resource use before expanding concurrency.

Run status to resume. Keep cache directories intact. Quarantine corrupted or incomplete cache entries before regenerating. Only run trusted scene code. Each successful release lands under Final/<build> with the checked MP4, SRT, chapter list, QC report, manifest and review data. Keep the project and skill alongside it to reproduce the video.
