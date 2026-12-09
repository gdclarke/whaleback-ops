# Chairlift rider counter: photo smoke test (2026-12-09)

**Result:** With a seat zone plus a minimum-size rule, an off-the-shelf person detector counted riders correctly on all 18 photos (24 of 24 riders, 0 of 3 empty chairs miscounted). Counting the whole frame instead over-counts by 133 to 208%, because it picks up the lift operator and the skiers in the background.

## What was tested
- 18 photos (3 sets x 6 cases: two adults, one adult, adult + child, two children, one child, empty chair). Truth comes from the filenames (`truth.csv`).
- Each photo was also run in 6 harder versions: dark, motion blur, heavy JPEG (quality 15), shrunk to 25%, fake snowfall, and shrunk + dark + blurred together. That gives 126 tests per model.
- Models: YOLO11n (smallest) and YOLO11s (one size up), pretrained COCO "person" class, confidence 0.35.
- Counting rule: a person counts as a rider if at least half of their box is inside the seat zone (the cyan box in `annotated/`), and the box is at least 15% of the frame height. The count is capped at 2 (double chair).

## Results (chairs counted right, out of 18)

| Condition | YOLO11n | YOLO11s | Whole frame, no zone (11n / 11s riders, truth 24) |
|---|---|---|---|
| Original | 18 | 18 | 56 / 74 |
| Dark | 18 | 18 | 51 / 73 |
| Motion blur | 16 | 18 | 40 / 43 |
| JPEG q15 | 18 | 18 | 49 / 67 |
| Shrunk to 25% | 18 | 18 | 45 / 61 |
| Snow | 18 | 18 | 53 / 64 |
| Shrunk + dark + blur | 17 | 18 | 41 / 42 |

- YOLO11n missed 3 chairs, all children under heavy motion blur (it under-counted). The blur used is harsher than a properly set camera should produce.
- On the originals, every rider was found with confidence 0.78 or higher.
- Before the 15% size rule was added, YOLO11s got only 13 of 18 originals right: it found tiny skiers on the slope visible through the empty side of the chair. The size rule fixed that.

## Caveats
- The seat zone and size rule were set by looking at these same photos, so these scores are optimistic. They need checking on footage from the real camera.
- All photos are the same scene, angle and day, and look staged or AI-generated. A head-on view at eye level is the easiest case. The shack camera will likely be higher and off to one side, so riders can block each other.
- 18 images is too few to measure 5% accuracy (one miss = 5.6%).
- Not tested: chair tracking, the trigger line, choosing the best frame per chair, real night lighting or IR, real snow, speed on the Pi.

## Next steps
1. Mount the Amcrest at its planned spot and grab even a few minutes of footage. Redraw the seat zone for that view and run this script on frames from it.
2. Choose YOLO11s over 11n if the Pi AI HAT+ runs it fast enough. It was more robust to blur here.
3. Then do the 2-hour recording + volunteer hand count from the execution plan.

## Re-running
`pip install ultralytics opencv-python-headless`, then
`python scripts/run_test.py images <out_dir> yolo11s.pt` (run from `counter-test/`; the photos in `images/` are synthetic)
Outputs: `results.csv` (one row per image x condition) and `annotated/` (green = counted, red = ignored; originals plus every miss).
