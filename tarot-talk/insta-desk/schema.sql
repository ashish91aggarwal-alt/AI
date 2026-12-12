CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT);

CREATE TABLE IF NOT EXISTS rules (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  media_id TEXT NOT NULL DEFAULT '*',      -- '*' = all posts
  media_label TEXT,
  keywords TEXT NOT NULL DEFAULT '',       -- comma separated; empty = any comment
  replies TEXT NOT NULL,                   -- one reply variant per line, {name} = commenter
  dm_text TEXT,                            -- optional private reply (needs messages permission)
  active INTEGER NOT NULL DEFAULT 1,
  priority INTEGER NOT NULL DEFAULT 0,
  created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS handled (
  comment_id TEXT PRIMARY KEY,
  media_id TEXT,
  rule_id INTEGER,
  username TEXT,
  comment_text TEXT,
  reply_text TEXT,
  reply_id TEXT,
  dm_status TEXT,
  status TEXT,                              -- replied | skipped | error
  at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS handled_at ON handled(at);

CREATE TABLE IF NOT EXISTS runlog (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  at INTEGER NOT NULL,
  msg TEXT
);
