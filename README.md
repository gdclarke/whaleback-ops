# whaleback-ops

Camera-based counting for Whaleback Mountain: riders per lift, cars in and out at the entrance road, and lodge occupancy. Counts feed daily and seasonal reports for the GM, board and grant writers (staffing, food service, capital asks). Budget is under $1,000 and the system is volunteer-maintained.

The first pilot is a rider counter for the double chairlift: an Amcrest IP camera at the bottom lift shack, running offline, writing a daily CSV of chairs and riders with timestamps, and keeping one evidence frame per chair (at most five).

## What's here

| Path | What it is |
|---|---|
| `docs/product-brief.md` | Product brief for the whole counter project |
| `docs/chairlift-counter-prd-v0.1.md` | PRD for the chairlift rider counter, v0.1 |
| `docs/chairlift-counter-execution-plan.md` | Build plan, starting with the few-frame counting experiment |
| `counter-test/` | Photo smoke test (2026-12-09): YOLO11n/11s plus a seat zone counted 18 of 18 staged chair photos. See its README for results, caveats and how to re-run. The 18 test photos (`counter-test/images/`) are synthetic. |

The docs are Markdown exports of the Claude Docs where they are edited. If they change there, re-export and commit.

## Privacy

Don't commit real camera footage or real photos of identifiable people. Keep them local (see `.gitignore`); commit code, configs, counts and summaries. The synthetic test photos are the exception.
