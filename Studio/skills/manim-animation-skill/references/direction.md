# Directing for comprehension

Write one continuous visual explanation. Open on the subject. Remove identity marks, recurring titles, corner logos, episode numbers, progress furniture and artificial chapter cards. Preserve examples, exercises, mistakes being explained and solution pauses. Use the first action to establish a physical object, data relationship or question. Let viewers predict before revealing the answer. Maintain identity through every transform. Reconstruct the exact ending geometry as the next opening. Use a motivated cut only for a genuine change of subject.

## Storyboard

Edit the generated storyboard.json before coding. Each scene has a unique simple Python identifier in id, chapter (title or empty for a continuation), entry, exit, check and ordered cues. Write concrete state descriptions including object IDs, positions, camera, scales and colors. Copy exit to the next entry or prefix a justified cut with cut:. Document the factual or mathematical assertion and its verification in check. Each cue has a zero-based at index, exact whitespace-normalized phrase and action including the object, motion and reveal. Split at meaningful word anchors and cover every word exactly once. Use hold actions for computations and pauses. Group coincident actions into one cue. Save chapter names on the opening and real topic changes.

For each scene write Scenes/<id>.py defining Shot(DirectedScene). Put shared geometry builders, tables, assertions and local assets under Scenes. Keep code independent of absolute paths and external state. The renderer imports the file directly. Use the skill's direction, theme and style modules. Example for the two cues “A point” and “moves right.” at 0 and 2:

```python
from manim import Dot, FadeIn, LEFT, RIGHT
from direction import DirectedScene
from style import annotation
from theme import MINT_HEX

class Shot(DirectedScene):
    def direct(self):
        point = Dot(2 * LEFT, color=MINT_HEX, radius=0.16)
        label = annotation("Position").shift(1.5 * LEFT + [0, 1, 0])
        self.separate(point, label)
        self.cue(0, FadeIn(point), FadeIn(label))
        self.cue(2, point.animate.shift(4 * RIGHT), seconds=0.8)
        self.separate(point, label)
```

Call self.cue once per phrase, in order. Use self.cue(index) for a held view. Each call uses the exact scheduled onset and caps duration to the next cue. Confirm abbreviated animations remain comprehensible. Use self.add for reconstructed entry state, never insert independent waits or play calls outside cue scheduling. Use self.separate for each independent group in every distinct layout. Explicitly test intermediate extrema, moving-camera projections, annotation paths and intentional overlaps. Recheck measured bounds in the rendered frames. The built-in safe-frame test covers settled positions on a fixed camera.

## Visual language

Use graphite #101318 and ink #F2F4F8. Blue signals input, violet intermediate state, mint active operations, amber output, coral error and green a verified result. Give persistent entities stable colors and a second identifier such as line type, number or label. Use theme.PALETTE, FEATURE_COLORS and sample_map with fixed, labeled domains. Keep a 5% safe margin and 32 px between unrelated objects at 1080p.

Use style.heading (EB Garamond), annotation, emphasis and graph_label (Kalam regular or bold), technical_label (Inter) and code_readout (JetBrains Mono). Use equation with MathTex for formal work, STIX Two Text for supporting math. Inspect rendered heights at 1080p. Aim for 52–64 px concept headings, 36–44 px explanations, 32–40 px labels, 72–88 px major equations and 42–48 px secondary math. Split dense layouts before shrinking. Test non-Latin scripts for shaping, glyphs and line breaks with a suitable local companion font.

- For math, build axes from the origin, then labels, then data. Preserve scale. Animate actual coordinates, matrix brackets, row operations and terms with TransformMatchingTex. Assert every number and sign in code.
- For science, distinguish observations from illustrations. Check units, compartments, direction, mechanism and scale. Mark schematic simplifications. Supply references for specialized claims.
- For algorithms, maintain a real state model, animate each operation, and check invariants before and after. For history or geography, verify dates and boundaries and use attributable assets.
- For narrative topics, use changing diagrams or staged scenes to illustrate cause, sequence or comparison. Avoid transcript slides. Favor purposeful Create, Write and ReplacementTransform. Hold still when the audience needs time. Remove completed updaters. Render any optional additional graphics in advance and keep the same timeline.
