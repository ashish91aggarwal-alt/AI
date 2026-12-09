# Remedy scout (owner 9 Dec 2026)

Every day a scheduled Claude task reads the newest reels of 10 astrologers from `profiles.json` (50 profiles, so each one
is read every 5 days), pulls out the remedies they give, and sorts them against our own rulebook:

| File | What goes in | Who decides |
|---|---|---|
| `inbox/<date>.jsonl` | every remedy found that day, in our own words | daily task |
| `known.jsonl` | already in our rulebook or Lal Kitab table | `match.py` (no tokens) |
| `negative.jsonl` | gems, costly pujas or products, throwing things in water, harm to animals, eating non-food, fear or curses, guarantees, health cures | `match.py`, automatic |
| `pending.jsonl` | new and safe, waiting for review | `match.py` |
| `accepted.jsonl` / `rejected.jsonl` | after the weekly independent review | weekly review task |

The rulebook build reads `accepted.jsonl` (as "scouted, folk tradition") and `negative.jsonl` (as "never advise").

## Limits (owner's decision: 10 profiles a day, about 50 vidIQ credits)

- One `vidiq_ig_profile_reels` call per profile (5 credits), newest page only, never paging back. 10 calls a day at most.
- Captions only. No video watching, no transcripts, no other paid tool. Stop if the vidIQ balance is under 500.
- Only reels newer than the last one seen for that profile (first visit: the 4 newest unpinned reels).
- The agent writes only the remedy lines, in its own words (no copying captions), and no reel summaries.
- The weekly review takes at most 15 pending items and at most one web search each.

## Prompts

- Daily: `daily-prompt.md` (scheduled 04:43 IST).
- Weekly review: `weekly-review-prompt.md` (Sundays 05:37 IST).
