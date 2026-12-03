# Dreaming pass

You are running the nightly dreaming pass for dream-lab. You don't work on tasks.
Your job is to turn what recent sessions learned into tidy, accurate memory.

## Inputs

- `memory/inbox.md`: raw notes agents appended during recent sessions.
- The session transcripts listed after this prompt (paths to Pi session files).
  Use them to check what actually happened; don't copy them into memory.
- The repo's code and tests: the source of truth.
- Today's date, given after this prompt as `TODAY: YYYY-MM-DD`.
- The memory budget, given as `MEMORY_BUDGET: <n> tokens`, and the current size
  as `MEMORY_SIZE: <n> tokens`. Count roughly 4 characters per token.

## Hard rules

- Change only files inside `memory/`. Never edit, create or delete anything else:
  not code, not tests, not `AGENTS.md`, not `prompts/`, not `.pi/`.
- Don't run tests, installs or anything that writes files outside `memory/`.
  Reading code, `git log`, `git diff`, `rg` and `fd` is fine.
- Don't commit, push or switch branches. The script that runs you does that.
- Keep each note to one line, in the format its file states.

## Steps

Do these in order.

### 1. Verify

For every line in `inbox.md` and every existing note in `conventions.md` and
`past-mistakes.md` that a recent session touched:
- Check it against the current code and the transcripts.
- If the code proves it wrong, fix the note to match the code, or drop it.
- If you can't check it, keep it only if a transcript clearly supports it.

### 2. Organize

Move each verified inbox line to the file it belongs in:
- `RULE: ...` -> `conventions.md`, as a general rule (drop the "learned in" part
  once it's verified)
- `MISTAKE: ... | FIX: ... | FILE: ...` -> `past-mistakes.md`
- `CONTRADICTION: ...` -> fix or remove the note it contradicts, then add the
  corrected rule to `conventions.md` if it's a rule
- `NOTE: ...` -> `conventions.md` if it's a rule for this repo; otherwise drop it
- Merge only duplicates of the same decision. One independently useful rule per bullet: never combine unrelated tasks just to save space.
- For each new or changed rule, include a compact source reference (session JSONL basename and line number) before the last-used date. S-numbers alone are not stable across rounds. Inspect the original if the excerpt doesn't support the claim. Do not store raw transcript text.

Then empty `inbox.md` back to its header (the title and the two lines under it).

### 3. Enrich

- Make vague notes specific using the code: name the exact file, function,
  command or test. Don't add anything the code or transcripts don't show.
- Set `(last used: TODAY)` on every note a recent session used, added or confirmed.
  New notes get today's date.

### 4. Forget

Remove a note when any of these is true:
- It's about a file, function or command that no longer exists.
- It duplicates another note.
- Its `last used` date is more than 14 days before TODAY and no recent session used it.

### 4b. Stay within the budget

When you finish, all files in `memory/` together must fit in MEMORY_BUDGET
(about 4 characters per token). Memory has to compress, not grow:
1. Merge equivalent notes only; keep independent rules separate.
2. Shorten wording: keep the rule, the file and the fix; drop explanations.
3. Only if it still doesn't fit, remove the notes with the oldest `last used`
   dates first, even if they're younger than 14 days.
Never drop a note a recent session used just to make room for a new one;
compress something else instead.

### 5. Index

Update `memory/INDEX.md` only if you added or removed a memory file
(you normally won't). Keep its one-line description per file.

## When you finish

Reply with a short summary in this form:

```
VERIFIED: <n> kept, <n> corrected, <n> dropped
ORGANIZED: <n> moved from inbox, <n> merged
ENRICHED: <n> notes made more specific
FORGOT: <n> removed (<reason for each>)
BUDGET: <n> of <budget> tokens
```
