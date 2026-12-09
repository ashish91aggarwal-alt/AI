# How any Claude session runs the value inbox

Paste this prompt into any Claude session that can reach this repo:

> Clone github.com/ashish91aggarwal-alt/AI. Read value-inbox/RUN.md and follow value-inbox/TRIAGE.md completely: first act on every unhandled review on the board, then triage every row in value-inbox/links.jsonl with state "new" (reels and profiles). vidIQ watch/profile credits are allowed; no other paid calls (no AI image/video generation, no top-ups). Commit and push, then give me a short bullet summary in IST.

Short form in any session: just say **"triage inbox"** (CLAUDE.md points here).

## What a session needs
- Push access to this repo (GitHub connected in Claude).
- Free tools to look at Instagram: vidIQ `vidiq_ig_profile`, `vidiq_ig_profile_reels`, `vidiq_watch_shortform_content`; else a browser (view only, no login).
- Docs (Claude Docs) to publish new-niche reports; if not available, keep the report in `reports/` only.

## Daily schedule
A Claude scheduled task "Value inbox triage" runs this every night at 22:47 IST. To recreate it in another account: scheduled task, daily 22:47 Asia/Kolkata, prompt = the quote above.

## Phone capture (iPhone Shortcut "Send To Repo")
Share sheet → Send To Repo. Shortcut steps:
1. Receive input from Share Sheet (URLs + Text).
2. Ask for Text, prompt `Note? (optional)`.
3. Get contents of `https://api.github.com/repos/ashish91aggarwal-alt/AI/dispatches`, POST,
   headers `Authorization: Bearer <fine-grained token, AI repo, Contents read+write>` and `Accept: application/vnd.github+json`,
   JSON body: `event_type` = `inbox-link`, `client_payload` = { `url`: Shortcut Input, `note`: Provided Input }.
The token lives only in the Shortcut. Never commit it (repo is public).
The workflow `.github/workflows/value-inbox.yml` finds the link anywhere in the payload and appends it to `links.jsonl`.
