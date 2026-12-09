# Value inbox

Links Ashish shares from Instagram on his iPhone land here automatically, then a daily run sorts them.

- `links.jsonl`  one line per shared link (`state`: new → done / skipped). Written by the workflow only.
- `log.jsonl`    one line per processed link: type, where it was routed, what changed.
- `reports/`     new-niche research reports (also published as Docs for Ashish).
- `TRIAGE.md`    the rules the daily run follows.

Capture: iPhone Shortcut "Send to Repo" → GitHub `repository_dispatch` (`inbox-link`) → `.github/workflows/value-inbox.yml`.
The GitHub token lives only inside the Shortcut on the phone, never in this repo (the repo is public).
