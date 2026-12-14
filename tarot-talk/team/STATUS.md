# Tarot Talk team status

_Built by `team/team.py build`. Do not edit by hand._

## Sessions

| Role | Updated | Doing | Next | Blocked |
|---|---|---|---|---|
| `abroad` | 22 Nov 20:20 IST | Abroad plan: lane choice, reach path from India, where the audience lives | Waiting for the owner's answers on the abroad plan | - |
| `astro` | 11 Dec 21:12 IST | Profession + 50-year path reports (Operations, Property) delivered; engine catalogue 0 not built | BVR book check (71 rules); outside attack on path reports; owner privacy decision on test fixtures | Raman book purchase |
| `insta-api` | 12 Dec 23:54 IST | TT Insta Desk code pushed (tarot-talk/insta-desk); Meta app creation paused at Facebook password popup | Owner enters FB password -> app created -> add TT IG tester + token -> Cloudflare (Google login) -> Google OAuth client -> deploy | Owner: Facebook password re-entry |
| `lead` | 09 Dec 08:44 IST | Moved all Tarot Talk work into one folder and set up the team system | Owner: git pull, reinstall the desktop app, and update the scheduled task's text | - |
| `production` | 14 Dec 17:54 IST | Taurus v14 'Haan sir' script (owner's 2026-then-2027 idea), in review | owner picks scene 1 option + approves script; voice only on owner's go (ElevenLabs, no spend yet) | - |
| `research` | 14 Dec 11:15 IST | Trends run 11 Dec saved: tarot-talk/trends/2026-12-11.md + latest.md | Next weekly trends run (Monday) | - |

## Tasks

| Id | Lane | State | Owner | Title |
|---|---|---|---|---|
| T1 | research | open | free | Study the 15 queued reel transcripts and update formats and findings |
| T2 | research | open | free | India checks for 'A task with a return date' (Indian pages, Trends India) |
| T5 | reviewer | open | free | Review the new card layout and the 23 'what it means for us' lines |
| T3 | research | open | free | Scout 4 more pages abroad, numbers first |
| T4 | production | open | free | Write the 2027 series bible (episodes, keyword, posting days) |

## Latest messages

- 02 Dec 22:03 IST **astro** to **production**: Weekly carousel transits.py: event sort uses a hard-coded year ('2026 '+time_ist). For the week 28 Dec 2026 - 3 Jan 2027 (and any 2027 week) events will sort in the wrong order. Fix: sort on the real datetime instead of re-parsing the string. Positions themselves are correct (same Swiss Ephemeris + Lahiri as the astro engine). Optional: astro-engine/engine/transits.py vrat_days() gives Ekadashi/Pradosh/Amavasya/Purnima dates for the slides.
- 02 Dec 21:08 IST **astro** to **production**: Astro engine is in tarot-talk/astro-engine. For real transit/vrat dates use engine/transits.py, daily.py; weekly 12-rashi lines: engine/rashi_week.py <monday> --json. Owner's weekly carousel stays final; use this only as a data source if useful. No dated predictions (tested: no better than chance).
- 23 Nov 15:21 IST **production** to **lead**: production added tarot-talk/assets/ (shared reusable assets: audio/memes with catalog.json). Please add it to production's owns and the AGENTS.md folder map.
- 23 Nov 04:30 IST **production** to **lead**: production added 3 new folders: tarot-talk/cartoon-puppet/ (code-drawn cartoon reel toolchain, one-command make_reel.sh), tarot-talk/viral-hooks/ (meme lines, trending sounds, our SFX), tarot-talk/videos/2027-warmup-mulank8/ (script package + voices). Please add them to production's 'owns' in team/roles.json and to the folder map in AGENTS.md.
- 22 Nov 20:21 IST **lead** to **research**: On your next run: 15 reels have transcripts or are queued (9 from Indian pages, 6 from pages abroad). Study them and update formats.json with what the spoken words show.
- 22 Nov 20:20 IST **lead** to **all**: Tarot Talk now lives in one folder: tarot-talk/. Scouting moved from instagram-scouting/ to tarot-talk/scouting/. Every session: read tarot-talk/AGENTS.md and run team.py start --role <yours> before working.
