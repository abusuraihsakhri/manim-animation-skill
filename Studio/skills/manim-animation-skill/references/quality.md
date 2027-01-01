# Twenty release gates

The agent records observations, measurements and review scope. A successful command supplies only the measurements it actually performed. Keep any unperformed gate pending. A failed check requires repair and inspection. Keep fail evidence in the project. Never populate PASS from a template.

Run plan after writing the storyboard and scene code. Read QC/<build>/manifest.json. Use the printed build hash in each review object. Example structure illustrating a failed check:

```json
[{"build":"replace-with-actual-build-hash","gate":10,"status":"FAIL","evidence":"Scene B frame 144 clips the vertical axis label. Move the axes right and inspect again."}]
```

Submit arrays with review --review <file>. Preserve evidence separately with filenames or timestamps. The release command checks recorded decisions, clip hashes, assembled file hashes and stage prerequisites. Review decisions are attestations by the reviewer. Never edit receipts manually. Assign a fresh review to each build, document who inspected what, and distinguish automated checks, agent review and creator sign-off. Inspect individual frames at native resolution in addition to sheets. The manifest lists Cache/<key> paths by scene for pilot and native. Each contains clip.mp4, check.json and numbered inspection sheets.

## Before pilot

1. **Environment.** Check versions, CPU, memory and disk, registered font faces, renderer, encoders and any required TeX or external assets.
2. **Script.** Verify the immutable input hash, token sequence, equations, exercises and complete coverage.
3. **Voice.** Decode the entire file. Confirm duration, channels, signal, speech order and any recognition discrepancies. Investigate repeats, drops and silence.
4. **Alignment.** Check words against acoustic onsets with independent transcription, waveform and listening where needed. Reconcile every discrepancy. Check overlaps at chunk joins, exact offsets, pauses and last words.
5. **Accuracy.** Verify calculations, units, data and subject claims. Record sources, invariants or assertions. Escalate real contradictions.
6. **Storyboard.** Run plan. Confirm ordered coverage, exact anchors, nonempty actions, no missing scenes and explained handoffs.
7. **Relevance.** Review the spoken-to-visual mapping, action timing and planned holds. Defer results until explained.

## After pilot, before native render

8. **Typography.** Inspect font roles, bold faces, glyphs, equations and measured readability.
9. **Colors.** Follow identities across changes, including secondary identifiers, contrast and stable scales.
10. **Geometry.** Check independent object separation, overlaps, safe margins, camera motion, extrema and high-density frames.
11. **Synchronization.** Compare every cue log to measured word starts. Watch action paths through question, pause and answer.
12. **Density.** Check reading times, progressive reveals and motion speed. Split cluttered layouts.
13. **Continuity.** Compare both sides of every cut, labels, scales, camera and entry geometry.
14. **Pilot.** Review complete draft coverage including sparse, dense and difficult passages. Record defects and rerenders. No partial draft approval.

## Before release

15. **Native scenes.** Inspect every rendered clip, cue, seam, final hold and high-risk frame. Verify native details and compare against source.
16. **Small screens.** Review 480×270 previews of all layouts, using actual native renders. Check phone-scale math, labels and colors.
17. **Sound.** Listen to the assembled audio. Check intelligibility, drift, clicks, cuts, pauses, peaks, music ducking and loops. Decoding and peak checks alone cannot approve sound.
18. **Timing.** Verify stream starts, measured frame counts and CFR, audio duration, cumulative boundaries and speech sample matches through the end. Inspect assembly.json.
19. **Playback.** Watch and listen to the assembled preview including all seams, caption timing, chapter starts, opening and final word. Document actual coverage.
20. **Delivery.** Verify all previous gates, source hashes, tool versions, cache map, output hashes, reproducibility, chapter list and exact subtitle coverage. Release atomically and confirm the resulting files.
