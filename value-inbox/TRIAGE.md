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

## Board + trials (added 2026-12-09)
Board: https://claude.ai/artifact/TDWb4SqQgSuP4gbjUiU88e (db collections `entries`, `reviews`; write with the ArtifactData tool).
A. Start of every run, even with no new links: read `reviews`. For each decision not yet handled (no `handled` flag in the matching `entries` doc):
   - `accepted` → append the template (prompt + worked example) to `value-inbox/playbook/<project>.md`; set the learned entry's `Status: adopted`.
   - `edit` → redraft the trial using Ashish's note, update the entry's `trial`, delete the review doc so it shows "waiting" again.
   - `rejected` → set `Status: rejected` in the learned entry.
   Mark the entry `handled: <decision>`. If nothing new and no new links, stop quietly.
B. For each new link, also write an `entries` doc (id = reel shortcode): url, thumb (upload the frame with Artifact asset upload, use the `/_blob/` url), added (IST), kind, tabs (content|template|editing|tool|competitor|niche|other), projects, title, summary (with views if known), how, prompt (a fill-in prompt a work session can use).
C. Trial: if it fits a project, add `trial` {project, plan, example}. The example is a real worked reel for that project: beats with seconds, on-screen text, audio, caption, cost; no invented dates or numbers. Add `For:` and `Status:` lines to the learned entry.
D. The notification lists each trial: "Review on board: <title> for <project>".
