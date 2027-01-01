"""Manim building blocks shared by individual, independently renderable scenes."""

from itertools import combinations
from manim import Scene, config
from alignment import require
from style import check_safe, check_independent


class DirectedScene(Scene):
    def setup(self):
        self.cursor = 0
        self.log = []
        self.fps = int(config.frame_rate)
        self.total = self.plan["end"] - self.plan["start"]

    def _hold(self, frames):
        if frames:
            self.wait((frames + 0.00001) / self.fps, frozen_frame=True)
            self.cursor += frames

    def cue(self, word_index, *animations, seconds=0.7):
        index = len(self.log)
        cues = self.plan["cues"]
        event = cues[index]
        require(
            event["at"] == word_index,
            f"Expected {event['phrase']} at word {event['at']}",
        )
        frame = event["frame"]
        limit = cues[index + 1]["frame"] if index + 1 < len(cues) else self.total
        require(self.cursor <= frame < limit, "Cue outside available frame budget")
        self._hold(frame - self.cursor)
        length = 0
        if animations:
            length = min(limit - frame, max(1, round(seconds * self.fps)))
            self.play(*animations, run_time=max(1, length - 0.0001) / self.fps)
            self.cursor += length
        check_safe(
            *(obj for obj in self.mobjects if obj.has_points() or obj.submobjects)
        )
        self.log.append(dict(word=word_index, frame=frame, animation_frames=length))

    def separate(self, *objects):
        check_safe(*objects)
        for a, b in combinations(objects, 2):
            check_independent(a, b)

    def construct(self):
        self.direct()
        require(len(self.log) == len(self.plan["cues"]), "Unconsumed cues")
        self._hold(self.total - self.cursor)
