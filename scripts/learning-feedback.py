"""Summarize *visible* unittest output for the next attempt. Never reads hidden tests."""
import re
import sys
from pathlib import Path


def summarize(log, previous='', *, visible, edited, timed, hidden):
    # Keep the full log outside the workspace; constrain repeated memory entries.
    def compact(value, limit=200):
        value = ' '.join(value.split())
        return value if len(value) <= limit else value[:limit - 1] + '…'

    def failures(text):
        return {m.group(2): m.group(3) for m in re.finditer(
            r'^(FAIL|ERROR): ([^\n]+)\n-{5,}\n(.*?)(?=\n[=-]{5,}\n|\Z)', text, re.M | re.S)}

    notes = []
    failed, old = failures(log), failures(previous)
    for name, trace in list(failed.items())[:4]:
        frames = re.findall(r'^\s*File "([^"\n]+)", line (\d+), in ([^\n]+)\n(?:    ([^\n]*)\n)?', trace, re.M)
        locations = []
        for file, line, fn, code in frames:
            file = file.replace('\\', '/')
            if '/unittest/' in file or file.startswith('<'): continue
            file = file.rsplit('/tasks/', 1)[-1] if '/tasks/' in file else file.rsplit('/', 1)[-1]
            locations.append(f'{file}:{line} {compact(code or fn, 130)}')
        error = next((s for s in reversed(trace.splitlines()) if re.match(r'^[\w.]+(?:Error|Exception|Failure)(?::|$)', s)), '')
        evidence = compact(error or trace.strip().split('\n')[-1])
        notes.append(f'{"Still failing" if name in old else "Failed"}: {compact(name)}. Where: {" → ".join(locations[-2:]) or "see visible traceback"}. Observed: {evidence}.')
    for name in old:
        # Absence of a failure alone is NOT proof of a fix (e.g. timeout on discovery).
        if re.search(r'^' + re.escape(name) + r' \.\.\. ok\s*$', log, re.M):
            notes.append(f'Now passing: {compact(name)}.')
    if edited == 'yes': notes.append('Restore the original test before changing the implementation; an edited test cannot qualify.')
    if timed == 'yes': notes.append('The agent session timed out. Inspect the last unfinished step before assuming a code defect.')
    if visible != 'yes' and not failed:
        notes.append('No complete failing-test traceback was captured. Run the visible suite verbosely to distinguish setup errors from code failures.')
    passed, total = map(int, hidden.split())
    if passed < total:
        notes.append(f'{total-passed} hidden check(s) failed. Their inputs and cause are unknown. Compare requirements and remembered rules; derive a boundary example without modifying the supplied tests.')
    if failed:
        name = next(iter(failed)).split(' ', 1)[0]
        notes.append(f'Next: reproduce {name}, trace the observed value back to its implementation, make one targeted change, then rerun the entire visible suite.')
    return '\n'.join(notes)


if __name__ == '__main__':
    now, before, visible, edited, timed, hidden = sys.argv[1:]
    read = lambda path: Path(path).read_text(encoding='utf-8', errors='replace')
    print(summarize(read(now), read(before) if before else '', visible=visible, edited=edited, timed=timed, hidden=hidden))
