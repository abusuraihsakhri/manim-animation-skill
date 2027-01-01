# manim-animation skill

Give your AI coding agent a script and a matching voice recording. It uses [Manim](https://www.manim.community/) to draw and animate your lesson in time with your voice, then checks the video and creates subtitles and chapter timestamps.

**[Download the starter ZIP](https://github.com/abusuraihsakhri/manim-animation-skill/releases/latest/download/manim-animation-skill-portable.zip)** · [All downloads](https://github.com/abusuraihsakhri/manim-animation-skill/releases/latest)

![Three tangent lines appear on a parabola, showing negative, zero and positive slopes.](examples/previews/slopes.gif)

## Make your first video

Use a coding agent that can open local files and run commands, such as Codex or Claude Code. For your first try, record 20–30 seconds of English narration.

1. **Unzip the starter ZIP.** Open the extracted folder in your coding agent. You can skip the plugin installation below.
2. **Add your two files.** Put `script.txt` and `voiceover.wav` next to this README. An MP3 named `voiceover.mp3` works too. Write the words as you say them, including numbers.
3. **Paste this prompt into your agent.**

```text
Read manim-animation-skill/SKILL.md. Set up the tools for me and use
my script and voiceover to make an animated lesson in a new folder.
Show me the preview, run the quality checks and tell me where to
find the video, subtitles and chapters.
```

The first setup needs an internet connection for the software and a speech model of about 360 MB. Your agent may ask permission to install tools. If it cannot see or hear the preview, it will tell you which checks need your review.

**Where is my video?** Open the preview link your agent gives you. Once the checks pass, look in the project's `Final` folder for `Video.mp4`, `Subtitles.srt`, `Chapters.txt` and `Quality Report.md`.

## Try a short maths lesson

For a first test, copy this paragraph into `script.txt` and record yourself reading it.

> Imagine a scatter of points on a graph. Draw a straight line through the middle of the cloud. Now move each point to its nearest spot on the line. The distance each point travels tells us how much we lose when we represent that point using just the line.

![A scatter of points moves onto a line, with coral segments marking the distance each point travels.](examples/previews/projection.gif)

Both animations are excerpts from my mathematics course. Your agent will time its own animation to your recording.

<details>
<summary>Optional plugin installation for Codex or Claude Code</summary>

Choose one package and extract it, keeping hidden folders. Open a terminal in the folder containing the extracted README.

**[Codex plugin](https://github.com/abusuraihsakhri/manim-animation-skill/releases/latest/download/manim-animation-skill-codex.zip)**

```sh
codex plugin marketplace add .
codex plugin add manim-animation-skill@animation-tools
```

Start a new Codex session, select **manim-animation skill** and ask it to animate your script and recording.

**[Claude Code plugin](https://github.com/abusuraihsakhri/manim-animation-skill/releases/latest/download/manim-animation-skill-claude.zip)**

```sh
claude --plugin-dir .
```

In that session, type `/manim-animation-skill:manim-animation-skill` followed by your request and the paths to your two files.

</details>

<details>
<summary>Setup details, other languages and quality checks</summary>

The agent uses Python 3.10 or 3.11, Manim, FFmpeg and FFprobe. Formal equations also need LaTeX and dvisvgm. The built-in aligner handles spoken English. Longer recordings need timed sections, and other languages need a compatible aligner. The agent can import word timings from another tool.

See the [production guide](https://github.com/abusuraihsakhri/manim-animation-skill/blob/main/Studio/skills/manim-animation-skill/references/production.md) and [20 quality checks](https://github.com/abusuraihsakhri/manim-animation-skill/blob/main/Studio/skills/manim-animation-skill/references/quality.md). To rebuild all three ZIPs from the repository, run `python package.py`.

</details>

## Optional companion book

Want to create your own scenes or customize the ones your agent writes? My book, *A Practical Guide to Making Mathematical Animations with Manim*, walks you through the process. The skill and both plugins are free.

[Buy the Kindle edition on Amazon India](https://www.amazon.in/Practical-Guide-Making-Mathematical-Animations-ebook/dp/B0HVC4TZKZ?psc=1)

## License

The code and agent instructions use the [MIT License](LICENSE). The bundled fonts retain their SIL Open Font License notices. The course excerpts are included for demonstration and are outside the code license.
