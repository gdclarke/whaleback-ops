# Chairlift Counter Execution Plan

Dec 9, 2026 · @Graham Clarke

## Summary

The chairlift counter is built in eight steps, and the first one is an experiment that proves we can count riders on each chair while keeping only one stored frame per chair (five at most). It turns the [product brief](https://claude.ai/artifact/ESohDXSD8gtF5WCGJWJywk) and the [chairlift PRD v0.1](https://claude.ai/artifact/FfZTSYH2pue5ate5CZhrrF) into an order of work, with a gate at the end of each step.

The key idea: the counter still *looks at* every video frame live, but it only *keeps* the one frame where each chair crosses a trigger line. Counting uses many frames; evidence uses one. That replaces the PRD's 1-minute video clips (5 to 10 GB a day) with a few hundred MB of photos a day, and makes spot-checks faster, because a volunteer checks a photo per chair instead of scrubbing video.

| Step | What it proves or delivers | Gate to move on |
| --- | --- | --- |
| 1. Few-frame counting experiment | One frame per chair is enough to count riders and to check the count | Pass criteria in Step 1 met on recorded footage |
| 2. Update the PRD | Evidence frames replace clips in the spec | Graham signs off the changes below |
| 3. Build the counter on the Pi | The Step 1 pipeline running on a Raspberry Pi 5 + AI HAT+, with CSVs, frames, schedule and status page | A full recorded day processed in real time on the Pi |
| 4. Install at the lift shack | Permanent camera mount, cable, Pi in the shack | Counter starts on schedule by itself for 2 days |
| 5. Calibrate | Tuned trigger line and thresholds on live days | 3 to 5 operating days with no missed or double chairs in a frame audit |
| 6. Validate | 3 hand-count sessions: busy weekend, night skiing, snowy day | Rider totals within 5% in every session |
| 7. Run the season | Weekly downloads, GM uses hourly CSV | 95% of operating days complete |
| 8. Entrance road and wrap-up | Second camera on the entrance road, season totals for the board and grant writers | Decide on v0.2 |

## Step 1: Few-frame counting experiment

Step 1 passes if, on 2 hours of real lift footage, the pipeline logs every chair once, counts riders within 5% of a chair-by-chair truth count, and a person can confirm each count from the single saved frame alone. It runs on a laptop with the Amcrest camera on a temporary mount; no Pi is needed yet.

### How the pipeline works

_(Diagram in the online doc: per-chair pipeline, 1 frame kept, up to 5 when unsure.)_

Counting uses every frame of a chair's pass; storage keeps the one at the trigger line, and more only when the vote is split.

1. **Watch every frame live, keep almost none.** The camera's RTSP stream is read at about 10 frames per second. Frames are held in memory for a few seconds and then dropped.
2. **Track each chair.** A detector finds chairs and people in each frame, and a tracker gives each chair an ID as it moves through the load area. Off-the-shelf models know "person" but not "chairlift chair", so we train a small chair detector from a few hundred labelled frames of the Step 1 footage.
3. **Count riders across the whole pass.** For each tracked chair, count the people whose boxes sit on its seat in every frame of its pass, and take the most common count (0, 1 or 2). Voting across 20 or more frames is what lets us store only one.
4. **Fire at the trigger line.** When a chair's track crosses a line drawn just past the load point, log one CSV row (time, chair number, riders, confidence) and save the frame closest to the line as a JPEG, cropped to the load area.
5. **Save extra frames only when unsure.** If the vote is split (for example 12 frames say 2 riders and 9 say 1), mark the chair low-confidence and save up to 4 more frames from its pass, the ones that best show each seat. Every chair gets 1 frame; hard chairs get at most 5.
6. **Handle lift stops and rollbacks.** A chair is logged once per track, so a chair that stops or rolls back over the line is not counted twice.

### Running the experiment

1. **Temporary mount (half a day).** Put the Amcrest at the intended spot on the bottom lift shack, powered by a PoE injector, cabled to a laptop in the shack.
2. **Record truth footage (one 2-hour session, busy weekend morning).** Record full video once, only for this test. At the same time, a volunteer hand-tallies each chair (0, 1 or 2) on a sheet with times to the minute.
3. **Build the truth count.** Go through the recording chair by chair and settle the true rider count for each. Where the video and the hand tally disagree, the video wins after a second look. This is the yardstick for everything below.
4. **Label and train.** Label chairs in a few hundred frames from the first 30 minutes and train the chair detector. Test only on the remaining 90 minutes, so the result is honest.
5. **Run the pipeline offline** on the 90-minute test footage, producing the per-chair CSV and the evidence frames.
6. **Blind frame audit.** A second volunteer counts riders on every chair *using only the saved frames*, without the video. This tests whether one frame is enough evidence on its own.
7. **Compare and sweep.** Compare pipeline counts and frame-audit counts with the truth, chair by chair. Repeat the run keeping 1, 3 and 5 frames per chair to see whether more frames improve anything.
8. **Delete the full video** once the comparison is written up, keeping only the evidence frames and a short sample for training.

### Pass criteria

| Measure | Target |
| --- | --- |
| Chairs logged exactly once (no misses, no doubles) | 99% or more of chairs |
| Rider total, pipeline vs truth | Within 5% (aim for 2%, to leave room for snow and night) |
| Riders per chair, pipeline vs truth | Correct on 95% or more of chairs |
| Frame audit, person counting from saved frames vs truth | Agrees on 98% or more of chairs |
| Frames stored per chair | 1 on most chairs, 5 at most |
| Low-confidence chairs | Under 10% of chairs |

### If it fails

- **Chairs miscounted but frames clear:** the counting logic needs work, not the storage plan. Tune and rerun on the same footage.
- **Frame audit fails (riders hidden in the one frame):** move the trigger line or the camera so both seats are visible at the line, or keep 2 to 3 frames per chair (approach and at the line).
- **Chairs missed or doubled:** check the frame rate and the trigger line position; this has to be fixed before Step 3.

Night skiing and snow are tested again in Step 6. A short extra recording under the lights during Step 1 is worth doing if a volunteer is free.

## Steps 2 to 8

Once Step 1 passes, the rest follows the PRD's milestones, with evidence frames in place of clips.

1. **Step 2, update the PRD.** Apply the changes in the next section and confirm the frame budget (1 per chair, up to 5 when unsure) and frame retention.
2. **Step 3, build the counter on the Pi.** Port the Step 1 pipeline to a Raspberry Pi 5 with the AI HAT+. Add the CSV writer (per-chair and hourly), frame storage with nightly retention cleanup, the operating schedule, the offline clock, and the status page. Test at home by feeding the Pi the Step 1 recording at real speed. Gate: the Pi keeps up with 10 frames per second for a full day's footage and gives the same counts as the laptop.
3. **Step 4, install at the lift shack.** Permanent mount and hood, outdoor cable, Pi on a warm dry shelf, optional UPS. Gate: it starts and stops on schedule by itself for 2 operating days, and restarts after a pulled plug.
4. **Step 5, calibrate.** Run 3 to 5 operating days. Each evening, skim the day's frames (one per chair) for misses, doubles and wrong counts, and tune the trigger line and thresholds. Gate: a 1-hour frame audit with no missed or doubled chairs.
5. **Step 6, validate.** The PRD's 3 hand-count sessions: busy weekend morning, night skiing under lights, snowy or flat-light day. Compare rider totals; use the evidence frames to settle disagreements chair by chair. Gate: within 5% in every session.
6. **Step 7, run the season.** Weekly volunteer visit to download CSVs and glance at frames. The GM uses the hourly CSV for staffing and food.
7. **Step 8, entrance road and wrap-up.** Reuse the same trigger-line and one-frame pattern for cars on the entrance road (one frame per car, no plate reading), then build season totals for the board and grant writers and decide on v0.2.

## PRD changes from the frame decision

Keeping one frame per chair changes six parts of the PRD; the counting rules, schedule, accuracy target and budget stay the same.

| PRD section | Today | Change to |
| --- | --- | --- |
| Scope, in scope | Short video clips kept for spot-checking | One evidence frame per chair at the trigger line, up to 5 for low-confidence chairs |
| Video clips (whole section) | 1-minute clips at 1080p, 10 fps, 5 to 10 GB a day | Rename to Evidence frames: JPEG cropped to the load area, named by date and chair number. Estimate about 0.5 GB a day (about 4,000 chairs at about 100 KB, plus extras), to confirm in Step 1 |
| Data output, per-chair CSV | `clip_file` column | `frame_file` column, plus `frames_saved` (1 to 5) |
| Status page and maintenance | Age of oldest clip; glance at a clip | Age of oldest frame; browse today's frames by hour, low-confidence chairs first |
| Accuracy and validation, fallback check | Count riders from saved clips | Count riders from evidence frames, chair by chair; Step 1 adds a one-time 2-hour full recording as the truth count, deleted after |
| Milestones | Starts with Bench test | Starts with the Step 1 experiment; Bench test becomes Step 3 |

Retention can stay a setting with a 14-day default. At about 0.5 GB a day, a full season of frames would also fit on the 256 GB SSD, so a longer default is possible if Graham wants it. Evidence frames still show riders, so the privacy line (on site only, counts in reports) is unchanged.

## Open questions and risks

The biggest risk to the one-frame plan is a camera angle where one rider hides the other at the trigger line; Step 1 is built to find that out first.

- [ ] Can the bottom lift shack mount see both seats of a chair at the load point without one rider blocking the other? If not, plan on 2 to 3 frames per chair.
- [ ] When can the camera go up temporarily, and is the GM or lift supervisor happy with a short full-video recording for Step 1?
- [ ] Who are the two volunteers for Step 1: one hand-tallying at the lift, one doing the blind frame audit?
- [ ] Who on the project will label a few hundred frames and train the chair detector?
- [ ] Roughly how many seconds apart are chairs at the load point? This sets the frame rate needed for tracking (10 fps assumed).
- [ ] What frame retention default do we want now that storage is small: 14 days, or the full season?

* Small children sitting low, or hidden behind an adult, are the most likely miscount; the frame audit will show how often it happens.
