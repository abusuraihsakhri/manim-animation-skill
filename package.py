"""Rebuild distributable archives from the portable source tree."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "Packages"
SKILL = ROOT / "Studio/skills/manim-animation-skill"
NAME = "manim-animation-skill"
CATALOG = "animation-tools"
PLUGIN = {
    "name": NAME,
    "version": "1.0.0",
    "license": "MIT",
    "author": {"name": "manim-animation skill contributors"},
    "description": "Create a narrated Manim explainer from a script and voiceover, with review gates and reproducible delivery.",
}
POLICY = {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}


def package(host):
    folder = DIST / f"{NAME}-{host}.zip"
    prefix = {"codex": f"plugins/{NAME}/", "claude": "", "portable": ""}[host]
    with ZipFile(folder.with_suffix(".part"), "w", compression=ZIP_DEFLATED) as archive:

        def write_json(name, data):
            archive.writestr(name, json.dumps(data, indent=2) + "\n")

        if host == "codex":
            write_json(
                ".agents/plugins/marketplace.json",
                dict(
                    name=CATALOG,
                    plugins=[
                        dict(
                            name=NAME,
                            source=dict(source="local", path=f"./plugins/{NAME}"),
                            policy=POLICY,
                            category="Productivity",
                        )
                    ],
                ),
            )
            write_json(
                prefix + ".codex-plugin/plugin.json",
                dict(
                    PLUGIN,
                    skills="./skills/",
                    interface={
                        "displayName": "manim-animation skill",
                        "shortDescription": "Direct and check narrated Manim videos",
                        "longDescription": PLUGIN["description"],
                        "category": "Productivity",
                        "defaultPrompt": [
                            "Turn my script and voiceover into a checked animated lesson."
                        ],
                    },
                ),
            )
        if host == "claude":
            write_json(".claude-plugin/plugin.json", PLUGIN)
        for path in sorted(SKILL.rglob("*")):
            if path.is_file() and path.suffix in {
                ".md",
                ".py",
                ".yaml",
                ".json",
                ".ttf",
                ".txt",
            }:
                relative = path.relative_to(
                    SKILL.parent if host == "portable" else SKILL.parents[1]
                )
                archive.write(path, prefix + relative.as_posix())
        archive.write(ROOT / "README.md", "README.md")
        for preview in sorted((ROOT / "examples/previews").glob("*.gif")):
            archive.write(preview, preview.relative_to(ROOT).as_posix())
        if host == "codex":
            archive.write(ROOT / "LICENSE", "LICENSE")
        archive.write(SKILL / "LICENSE", prefix + "LICENSE")
        archive.write(
            SKILL / "LICENSE",
            prefix
            + (
                "manim-animation-skill/"
                if host == "portable"
                else "skills/manim-animation-skill/"
            )
            + "LICENSE",
        )
    folder.with_suffix(".part").replace(folder)
    with ZipFile(folder) as archive:
        if archive.testzip() or len(set(archive.namelist())) != len(archive.namelist()):
            raise RuntimeError(folder)
        for entry in archive.namelist():
            if entry.endswith((".ttf", ".gif")):
                continue
            content = archive.read(entry).decode("utf-8").lower()
            if re.search(r"\b[a-z]:[\\/]|/(?:home|users)/[^/\s]+/", content):
                raise ValueError(f"Local path in {entry}")
    return hashlib.sha256(folder.read_bytes()).hexdigest() + "  " + folder.name


if __name__ == "__main__":
    DIST.mkdir(exist_ok=True)
    checks = [package(host) for host in ("codex", "claude", "portable")]
    (DIST / "SHA256SUMS.txt").write_text("\n".join(checks) + "\n", encoding="utf-8")
    print("\n".join(checks))
