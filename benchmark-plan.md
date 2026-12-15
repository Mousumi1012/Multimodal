# Benchmark plan

Use this fixed prompt set for every Lesson 7 configuration. Keep the webcam scene and action order the same. Record browser-side time from the end of each question to the first audible response; server CSV timing alone is not end-to-end TTFAB. Fill in ground-truth details for your actual desk before recording.

## Lesson 7: same twelve questions

Set up a desk with a mug, pens, a notebook, a book with readable cover text, and a phone. Keep item positions and lighting stable. After question 8, move one pen from beside the notebook to beside the mug before asking question 9.

Thermos
1. What is this object?
2. What color is it?
3. What material does it appear to be made of?
4. Is it tall or short?
5. Is the container see-through or opaque?
6. Can you see its lid?
Open notebook
7. What is this object?
8. Is it open or closed?
9. Are the pages lined or plain?
10. What color are the pages?
11. Do you see any handwriting on the pages?
12. What color is the notebook’s cover or page edge?

| Run | Configuration | TTFAB p50 (ms) | TTFAB p95 (ms) | Correct / 10 | Notes |
| --- | --- | ---: | ---: | ---: | --- |
| Baseline | Deepgram/Gemini/Cartesia, 3 keyframes, 448 px | | | | |
| Keyframe trial | 1 keyframe, 448 px | | | | |
| Image-size trial | 1 keyframe, 336 px | | | | |

Use Deepgram/Gemini/Cartesia for every row and keep the Gemini model unchanged. To reproduce the vision baseline, set `VISION_MAX_KEYFRAMES=3` and `VISION_IMAGE_SIZE=448` in `server/.env`, restart the bot, and run the ten prompts. Then change only keyframes for the next run, and only image size for the final run. Archive the preliminary local-model CSVs before the cloud run; do not combine local and cloud measurements.

## Lesson 8: 50 spoken prompts

Record these prompts once and replay the same audio files for each configuration. Some prompts require the desk objects above; note their colors, text, counts, and positions. Insert a short pause midway through prompts 14, 29, and 44 to exercise VAD without changing the words.

Thermos
1. What is this object?
2. What color is it?
3. What material does it appear to be made of?
4. Is it tall or short?
5. Is the container see-through or opaque?
6. Can you see its lid?
Open notebook
7. What is this object?
8. Is it open or closed?
9. Are the pages lined or plain?
10. What color are the pages?
11. Do you see any handwriting on the pages?
12. What color is the notebook’s cover or page edge?
Floral notepad
13. What words can you read on the cover?
14. What colors are on the cover?
15. What pattern is printed on it?
16. Does it have a spiral binding?
17. Is it a notepad or a large book?
18. What is this notepad meant for, based on its title?
Dark rectangular device
19. What kind of object does this look like?
20. What shape is it?
21. Is its screen lit or dark?
22. What color is the screen?
23. Is the device larger or smaller than the notepad?
24. Can you see any text on its screen?
Show all four standing markers together
25. What are these objects?
26. How many markers can you see?
27. What color is the leftmost marker?
28. What color is the rightmost marker?
29. Which marker is red?
30. Name the marker colors from left to right.
Clear pouch and its contents
31. What is this clear item?
32. What can you see inside it?
33. What color is the sharpener?
34. What shape is the sharpener?
35. Is the pouch transparent or opaque?
36. What is the long pink or red item beside the pouch?
Hair clips and cable
37. What are these clips used for?
38. How many clips can you see?
39. What color is the green clip?
40. What color is the other clip?
41. What is this cable or plug used for?
42. What color is the cable?
Memory questions—ask after showing all the items
43. Which object did I show first?
44. Which item had “TO DO LIST” written on it?
45. Which objects did I show after the dark rectangular device?
46. Which object was transparent?
47. How many markers did I show?
48. What color was the sharpener?
49. Did I show the clips before or after the markers?
50. Summarize the objects I showed, in the order I showed them.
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
