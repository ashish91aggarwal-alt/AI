# Value inbox triage (daily run)

1. `git pull --rebase`. Read `links.jsonl`; take rows with `state: new` (max 15 per run; rest wait).
2. Open each link (built-in tools: vidIQ `vidiq_ig_profile` / `vidiq_ig_profile_reels` / `vidiq_watch_shortform_content`, Apify only if free credit covers it). Reel → watch it, read caption, transcript, on-screen text. Profile → read bio, top reels, numbers. View only; never log in, like or follow.
3. Give it ONE main type (plus secondary if clear):
   - `editing` — editing technique, transitions, SFX, colour grade, background replacement, lighting, captions, screen templates
   - `same-niche-post` / `same-niche-profile` — niche we already work in (tarot/astrology, kids rhymes/stories, ambient, AI influencer, 3D cartoon, Hindi romance, finance/news channels)
   - `new-niche` — a niche none of our projects covers
   - `tool` — a new AI tool/model/app
   - `other-value` — anything else useful (growth tactic, monetisation, hook formula)
   - `low-value` — nothing new; log and skip
4. Route:
   - `editing` → write a dated entry in `value-inbox/learned/editing.md` (what, how to do it with our tools, example link). If it clearly beats a rule in an existing skill (video-making, script-to-video, tt-selfie-studio-reel, living-picture-ambient…), draft the skill change as a proposal in `value-inbox/proposals/` — no skill is changed without independent review and Ashish's ok.
   - `same-niche-*` → add a request to that project's scouting queue (Tarot Talk: `tarot-talk/scouting/input/requests.json`, `by: "inbox"`, `scoutProfile: true`), then run the scouting skill on it: hooks, visual hooks, SFX, scripts, screen templates, what is working (with view numbers vs page median).
   - `new-niche` → full A–Z report in `reports/<slug>.md`: what the niche is, audience and countries, monetisation and realistic money (with sources), competition and top accounts with numbers, content formats that work, our production-ability with our current pipeline/tools and cost per video, 3 example video concepts, risks, go/no-go verdict. Publish it as a Doc for Ashish.
   - `tool` → `learned/tools.md`: what it does, price, open-weight or not, where it fits our pipeline.
   - `other-value` → `learned/other.md`.
5. Mark row `state: done` (or `skipped`) and append to `log.jsonl`: url, type, routed-to, one-line result.
6. Commit `[inbox] triage N links` and push.
7. Send Ashish ONE short bullet summary (IST times): per link — type, one line of value, where it went; plus links to any new report.

Rules: research before claiming; numbers with sources; no paid calls; no skill/framework change without independent review; anything unsure → `other-value` with a note.

## Skillset, board and trials (updated 2026-12-10)
All learnings go to the repo-root `skillset/` (README explains statuses). One file per technique in `skillset/editing/`; hooks → `hooks.md`; SFX → `sfx.md`; footage sources → `sources.md`; content formats → `formats.md`; tools → `tools.md`. Each entry starts with `Status: candidate|trial|approved · For: <projects> · Source: <url> (date)`. Rebuild `skillset/INDEX.md` after changes. This replaces step 4's `learned/*.md` for editing/tool/other.
Board: https://claude.ai/artifact/TDWb4SqQgSuP4gbjUiU88e (db `entries`, `reviews`; ArtifactData tool).
A. (Replaced 2026-12-10 by value-inbox/PREVIEW.md: no accept/reject; every trial is built as a preview.) Old review handling, kept only for history: read `reviews`. For each one whose entry has no matching `handled`:
   - `accepted` → set the skillset entry `Status: approved`, add the worked example under it.
   - `edit` → redraft the trial from Ashish's note, update the entry's `trial`, delete the review doc.
   - `rejected` → `Status: rejected` (keep file, so it isn't re-learned).
   Set `handled` on the entry. No reviews and no new links → stop quietly.
B. Per new link write an `entries` doc (id = shortcode): url, thumb (frame from vidiq_watch_shortform_content, uploaded as an asset), demo (optional mp4 asset: a code-made 6–10 s mock of the technique so the tile proves it), added (IST), kind, tabs (content|template|editing|tool|competitor|niche|other), projects, title, why (one line: why it works / proof, views if known), summary, how, prompt (READY to paste, filled for the best-fit project; no <placeholders> except facts to look up), skill (skillset path).
C. Trial when Ashish's note asks for a project, or the fit is clear: `trial` {project, plan, example}. Example = a real worked reel: beats with seconds, on-screen text, audio, caption, cost; no invented dates or numbers.
C2. Mirror every open trial (plan + worked example) into `skillset/trials.md`; remove it when handled, so project sessions see trials without the board.
E. After triage, build previews per value-inbox/PREVIEW.md.
D. Notification lists each trial: "Review on board: <title> for <project>".

## Profiles (added 2026-12-10)
A shared link that is a profile (instagram.com/<handle>/), or a note asking to scout a page:
1. Read it with `vidiq_ig_profile` + `vidiq_ig_profile_reels` (bio, followers, last ~30 reels with views; page median).
2. Decide whose competitor it is (tarot-talk, ambient, …). Not our niche → `new-niche` report instead.
3. Tarot Talk: add a request to `tarot-talk/scouting/input/requests.json` (`kind: "profile"`, `by: "inbox"`, `scoutProfile: true`, `state: "new"`) and run the scouting skill (`tarot-talk/scouting/SKILL.md`). Its page-specific data (numbers, posting pattern, top reels vs median) stays in `tarot-talk/scouting/output/`; that is competitor intel, not a skill.
4. Split the findings: anything reusable by any project (a hook, edit, format, SFX use, CTA) goes to `skillset/` as `candidate` with the profile as Source; a clear fit for us becomes a trial.
5. Board: one tile in the Competitors tab (kind `Competitor`, tabs `["competitor"]`, projects = whose competitor), thumb = their top reel's frame; `why` = their top reel's views vs page median; summary = what works for them; prompt = a ready prompt to use their best format for us.

## Schedules tab (added 2026-12-10)
Every run: call list_triggers and rewrite the board's `schedules` collection (one doc per scheduled task: order, name, project, when (IST), next (IST), last (IST · ok/failed + reason), status ok|failed|new, does). Flag any failed last run in the notification.
