# Motion pass on captured footage

Start from a finished cut; keep it for comparison. Mark the time a fact becomes visible, the rectangle containing the evidence, and the time to release focus. Let the pointer reach its target before drawing attention to the result. A price difference can benefit from a stepped equation; a simple click usually needs no overlay. Use footage or measured values as the source. Keep the editorial layer distinct from app controls, and leave narration, captions and confirmation states unobscured.

The [starter composition](../assets/motion/index.jsx) and [cue sheet](../assets/motion/cues.json) implement animated focus brackets and an editorial strip. The included cues are for the Linen example: replace them for other material. Coordinates are in a 1920×1080 design space; start/end are seconds. Each part of the strip has its own horizontal position. The strip was placed over an empty area; set railOffsetY or redesign its layout for different footage. End a cue before a scroll or layout change. For other treatments, consult the installed remotion-best-practices companion.

For a 1080p, 30 fps cut, copy these two files into an empty working directory, place the original in public/walkthrough.mp4, and set frames in cues.json to the source frame count. Adapt the composition dimensions and frame rate for other formats rather than changing the playback speed. Run:

```sh
npm init -y
npm install --save-exact remotion@4.0.543 @remotion/cli@4.0.543 react@19.2.0 react-dom@19.2.0
npx remotion render index.jsx DemoMotion motion-silent.mp4 --props=cues.json --crf=16
ffmpeg -n -i motion-silent.mp4 -i public/walkthrough.mp4 -map 0:v:0 -map '1:a:0?' -c copy -movflags +faststart demo-motion.mp4
```

Inspect the start, middle and end of each cue and the gap between cues, including at half size. Check that the highlighted control is still underneath the brackets, each line fits, and no caption or cursor is covered. Verify duration, frame count and the audio stream against the original. For a cut with external subtitles, deliver the existing subtitle file alongside it if timings have not changed.

## Choose the treatment by what the viewer needs to see

- For a voiceover that explains a number or relationship over several beats, use the sibling `motion-broll` skill. Work from the timed voiceover; place an editorial panel in verified empty space. Keep the real interaction and its result visible.
- For a walkthrough where evidence changes, try a Shotcraft reference: [before/after wipe](shotcraft/before-after-slider-scrub.md) for two captures of the same record and viewport; [timeline travel](shotcraft/timeline-travel.md) for a real sequence of states; [focus and annotate](shotcraft/scanline-annotate-focus.md) when one changed field would be easy to miss. Use them as directions for a Remotion shot. No extra renderer is needed. [Source and license](shotcraft/SOURCE.md).
- For an explicitly illustrative promo about a workflow, use `explainer-engaging` to follow one object through its stages. Label illustrated stages; return to captured footage for the outcome.
- For an explicitly requested sound pass, use `sound-effects`. Start with existing clicks and narration; add a cue only if it conveys information. Keep a voice-only export. Verify source licenses for any audio used.
