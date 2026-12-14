# Benchmark plan

Use this fixed prompt set for every Lesson 7 configuration. Keep the webcam scene and action order the same. Record browser-side time from the end of each question to the first audible response; server CSV timing alone is not end-to-end TTFAB. Fill in ground-truth details for your actual desk before recording.

## Lesson 7: same ten questions

Set up a desk with a mug, pens, a notebook, a book with readable cover text, and a phone. Keep item positions and lighting stable. After question 8, move one pen from beside the notebook to beside the mug before asking question 9.

1. What objects are on the desk?
2. What color is the mug?
3. How many pens are visible?
4. Is the notebook open or closed?
5. Read the largest word on the book cover.
6. Which object is to the left of the mug?
7. Is the phone screen on or off?
8. What is the pen beside now?
9. What changed since my previous question?
10. Where did I place the pen?

| Run | Configuration | TTFAB p50 (ms) | TTFAB p95 (ms) | Correct / 10 | Notes |
| --- | --- | ---: | ---: | ---: | --- |
| Baseline | Short-answer prompt, `gpt-4.1-mini`, 3 keyframes, 448 px | | | | |
| Keyframe trial | 1 keyframe, 448 px | | | | |
| Image-size trial | 1 keyframe, 336 px | | | | |

The short-answer prompt and `gpt-4.1-mini` were already configured before these trials. Their speed benefit cannot be measured without comparable pre-change runs. To reproduce the original vision baseline, set `VISION_MAX_KEYFRAMES=3` and `VISION_IMAGE_SIZE=448` in `server/.env`, restart, run the ten recordings, and then change only one setting for each later run.

## Lesson 8: 50 spoken prompts

Record these prompts once and replay the same audio files for each configuration. Some prompts require the desk objects above; note their colors, text, counts, and positions. Insert a short pause midway through prompts 14, 29, and 44 to exercise VAD without changing the words.

1. What objects are on the desk?
2. What color is the mug?
3. How many pens are visible?
4. Is the notebook open or closed?
5. Read the largest word on the book cover.
6. Which object is to the left of the mug?
7. Is the phone screen on or off?
8. What is the pen beside now?
9. What changed since my previous question?
10. Where did I place the pen?
11. What color is the marker cap?
12. How many sticky notes are visible?
13. Read the text on the sticky note.
14. What is the bottle label?
15. Are the scissors open or closed?
16. Which visible object is longest?
17. How many books are on the desk?
18. Which object is closest to the webcam?
19. What is underneath the book?
20. How many coins can you see?
21. What color is the plant pot?
22. Are the headphones on the desk or on a stand?
23. What time does the clock show?
24. How many cards are visible?
25. What is behind the mug?
26. What color is the ruler?
27. Which item is to the right of the phone?
28. Is the book thicker than the notebook?
29. What is on top of the notebook?
30. What changed after I closed the notebook?
31. Repeat the sticky-note text.
32. How many marker caps can you see?
33. What shape is the mug handle?
34. Which item has the largest printed text?
35. Is the phone inside or outside the notebook?
36. Read the label on the bottle.
37. Which object did I move?
38. Where were the glasses before I moved them?
39. Where are the glasses now?
40. How many containers are on the desk?
41. Is the desk lamp on?
42. What am I holding in my hand?
43. What is the main color of the book cover?
44. Which object is between the mug and the book?
45. Is the pen parallel or diagonal to the notebook edge?
46. How many visible screens are on?
47. What is the smallest object you can identify?
48. Did I move the phone or the pen?
49. Where is the mug on the desk?
50. Summarize the visible desk in one sentence.

## Visual accuracy sheet

Use the first 25 visual prompts above as the webcam set. Mark each response correct or incorrect against ground truth written before the test. Repeat the same desk layout and action sequence. Compare the 3-keyframe baseline with the 1-keyframe configuration; the current code clamps the keyframe minimum to one, so a zero-keyframe run is not supported.

| Prompt IDs | Result | Ground-truth notes |
| --- | --- | --- |
| 1–5 | ___ / 5 correct | |
| 6–10 | ___ / 5 correct | |
| 11–15 | ___ / 5 correct | |
| 16–20 | ___ / 5 correct | |
| 21–25 | ___ / 5 correct | |
| Total | ___ / 25 = ___% | |

## Interruption and latency log

Before each configuration, archive or delete the previous `latency.csv`, `first_audio_chunk.csv`, `bargein.csv`, and `vision_metrics.csv`. Run `uv run stats.py` from `server` after the session. Log ten interruptions and keep browser-side TTFAB results separately.

| Run | Voice turns | Client TTFAB p50 / p95 (ms) | Server first-chunk p50 / p95 (ms) | Correct visual answers / 25 | Barge-in stop p50 / p95 (ms) |
| --- | ---: | --- | --- | --- | --- |
| Baseline | 0 / 50 | | | | |
| Keyframe trial | 0 / 50 | | | | |
| Image-size trial | 0 / 50 | | | | |
