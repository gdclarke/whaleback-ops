# Whaleback Counter: Product Brief

Dec 8, 2026 · @Graham Clarke

## Summary and goals

Whaleback Counter is a low-cost camera system that automatically counts lift riders, cars and lodge visitors, so the mountain can plan with real numbers instead of estimates. Whaleback Mountain is a non-profit ski area in Enfield, NH. Today it has no reliable count of how many people ride each lift, how full the parking lots get, or how busy the lodge is through the day.

The system has three goals:

1. **Lift ridership:** count riders on each lift, with a timestamp on every ride, to show usage across the day.
2. **Parking:** count cars entering and leaving on the single entrance road, to show how many cars are on site through the day.
3. **Lodge occupancy:** count people in and out of the lodge's three doors, to show how many people are inside through the day.

The data supports day-to-day operations (staffing, food service) and longer-term planning (maintenance, expansion, grant and capital requests).

## Users and decisions

Three groups use the data, each for different decisions. Daily and seasonal reports meet every need; no live dashboard is required.

| User | Decisions the data supports | Report they need |
| --- | --- | --- |
| General manager | Daily staffing of lifts and lodge; food service prep and hours | Daily report: riders per lift by hour, cars on site, lodge occupancy by hour |
| Board | Maintenance priorities; expansion and capital spending | Seasonal report: totals, busiest days and hours, trends by lift |
| Grant writers | Capital asks and grant applications | Seasonal report: total visits, riders and peak demand, in plain figures they can cite |

## Scope

Version 1 counts riders on the chairlift and cars on the entrance road; lodge occupancy, the other lifts and runs per rider come later.

| Capability | Version 1 (pilot, this season) | Later |
| --- | --- | --- |
| Chairlift riders, timestamped per ride | Yes |  |
| Cars in and out at the entrance road | Yes |  |
| Other lifts, in priority order: mega-tow, pony lift, magic carpet, T-bar |  | Yes |
| Lodge occupancy: in minus out across 3 doors (2 ground floor, 1 second floor) |  | Yes |
| Runs per rider per day |  | Nice to have |
| Combining counts with other data (weather, pass sales, revenue) |  | Yes, outside this system |

Out of scope: identifying individual people or license plates, live dashboards, and replacing pass scanning at the chairlift.

## Requirements

The system must count automatically, with no staff action, and produce daily and seasonal reports of counts only.

**Counting**

1. Count each chairlift rider at loading, with a timestamp for each ride (or each chair).
2. Count cars entering and leaving on the entrance road, with a timestamp for each, and derive cars on site at any time as in minus out.
3. Count automatically from lift opening to close, with no staff scanning or tallying.
4. Keep counting accuracy within 5% of a manual count for the same period.
5. Reset running totals each day, so cars or people missed on the way out do not carry over.

**Reporting**

1. Daily report: total riders per lift, riders per 15-minute or hourly interval, cars on site by hour, and the daily peak with its time.
2. Seasonal report: totals by day and week, busiest days and hours, and averages for weekdays, weekends and holidays.
3. Reports contain counts only, exported as CSV and a simple readable summary, so they can later be joined with other data.

**Operations**

1. Run on the existing power and Wi-Fi at each site.
2. Keep working through a Wi-Fi outage, storing counts locally and sending them when the connection returns.
3. Alert a volunteer when a camera or counter stops reporting.
4. Video retention is a setting: count-only (no video kept), or keep footage for a set number of days.

## Constraints

The whole system must cost under $1,000 and be simple enough for volunteers to install and keep running.

| Constraint | What it means for the design |
| --- | --- |
| Budget under $1,000 | Off-the-shelf cameras and small single-board computers running open-source counting software; no paid subscriptions |
| Volunteer maintenance | Plain setup notes, few moving parts, remote health checks, parts that are cheap and easy to replace |
| No cameras today | All cameras are new; mounts and placement are part of the pilot |
| Power and Wi-Fi at every site | No solar or cellular needed; equipment must still handle outages |
| Outdoor winter conditions | Weatherproof cameras that cope with snow, cold, fog, glare and low light at opening and close |
| Privacy | No hard rules apply, but the system counts and does not identify anyone; video is kept only as long as the retention setting allows |

## Pilot plan

This season's pilot uses one or two cameras, one at the chairlift loading area and one on the entrance road, to prove the counts can hit 5% accuracy before the system grows.

1. **Site survey:** pick camera mounts at the chairlift loading area and the entrance road, and confirm power, Wi-Fi signal and a clear view in snow and low light.
2. **Install:** mount both cameras and their counting computers, and set video retention.
3. **Calibrate:** set the counting lines and tune detection on the first operating days.
4. **Validate:** on at least 5 operating days, including a weekend and a holiday, have a volunteer hand-count set periods and compare with the system. Use chairlift pass scans as a further check where available.
5. **Report:** produce daily reports through the rest of the season and a seasonal report at close.
6. **Decide:** review results with the GM and board, and decide whether to add the lodge doors and other lifts next season.

## Success metrics

The pilot succeeds if both counts stay within 5% of manual counts and the GM uses the daily report to make real decisions.

| Metric | Target |
| --- | --- |
| Chairlift rider count vs manual count | Within 5% on every validation day |
| Entrance road car count vs manual count | Within 5% on every validation day |
| System uptime during operating hours | 95% or more of operating days with complete data |
| Staff time spent counting | Zero |
| Total hardware and setup cost | Under $1,000 |
| Report use | GM uses the daily report for at least one staffing or food service decision; board receives a seasonal report |

## Risks and open questions

The biggest risk is accuracy in winter conditions; the pilot is designed to find that out cheaply.

**Risks**

| Risk | Mitigation |
| --- | --- |
| Snow, fog, glare and low light reduce accuracy | Weatherproof cameras with night mode, careful placement, validation on bad-weather days |
| Riders bunched on a chair, or a chair loading two or more people, are miscounted | Mount the chairlift camera to view each chair as it loads, from the side or above |
| Volunteers lose interest or move on | Simple documentation, remote health alerts, at least two trained volunteers |
| Wi-Fi drops at the lift or the road | Store counts on the device and send them when the connection returns |
| Budget overrun when expanding to 3 lodge doors and 4 more lifts | Price the full rollout from pilot hardware costs before committing |

**Open questions**

- [ ] Who will be the lead volunteer for install and upkeep?
- [ ] Does the $1,000 budget cover the pilot only, or the full rollout to all lifts and the lodge?
- [ ] What default video retention should the pilot use: none, or a few days for checking counts?
- [ ] Is the proposed 95% uptime target right?
- [ ] Runs per rider requires recognising the same rider across rides. Is a pass-scan link preferable to any visual re-identification?
- [ ] Who receives the daily report, and in what form (email, shared folder, spreadsheet)?
