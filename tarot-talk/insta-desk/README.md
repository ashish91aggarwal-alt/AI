# TT Insta Desk (role: insta-api)

Sakshi's own "SuperProfile-style" desk for Tarot Talk By Sakshi Instagram.

- **Login:** Google sign-in, only emails in `ALLOWED_EMAILS`.
- **Auto Replies tab:** per-post (or all recent posts) rules: trigger words + 3+ reply versions (`{name}` = commenter) + optional private DM.
- **Activity tab:** every reply sent, with IST time; system log.
- **Analytics tab:** followers, views, reach, interactions, follower city/age/gender, per-post insights.
- **Engine:** Cloudflare Worker (free plan) checks comments every 2 min (polling — no App Review needed for our own account), max 12 replies per run, 1.5 s gap, never the same text twice in a row, auto-pauses on any rate-limit/block error. Only answers comments made after the rule was created.
- **Token:** long-lived Instagram token kept in Worker secrets/D1, auto-refreshed every 20 days.

## Rules followed
See project doc `claude/instagram-comment-autoreply-GUIDE.md` (Meta limits, spam rules, no follow-gating).

## Secrets — never in this repo (repo is public)
`IG_TOKEN_BOOTSTRAP`, `SESSION_SECRET`, `ADMIN_KEY` live in Cloudflare Worker secrets.
Owner copy: on Ashish's computer (not in git).

## Deploy
```
npm i && npx wrangler d1 execute tt-insta-desk --remote --file schema.sql && npx wrangler deploy
```
