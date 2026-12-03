// Read newline-delimited session paths on stdin. Emit traceable excerpts, not prompts.
import fs from 'node:fs';
const paths = fs.readFileSync(0,'utf8').trim().split(/\r?\n/).filter(Boolean).sort();
for (const [i,path] of paths.entries()) {
  const id = `S${i+1}`;
  const rows = fs.readFileSync(path,'utf8').split(/\r?\n/);
  const notes=[], finals=[], tests=[];
  for (const [idx,line] of rows.entries()) {
    if (!line.trim()) continue;
    const m=JSON.parse(line).message;
    if (!m || !Array.isArray(m.content)) continue;
    const put=(arr,text)=>arr.push(`L${idx+1}: ${String(text).replace(/\s+/g,' ').slice(0,400)}`);
    for (const c of m.content) {
      if (m.role==='assistant' && c.type==='toolCall') {
        const arg=JSON.stringify(c.arguments||{});
        const hit=arg.match(/(?:RULE:|MISTAKE:|CONTRADICTION:|FIX:).{1,360}/i);
        if(hit) put(notes,hit[0]);
      }
      if(m.role==='assistant' && c.type==='text' && c.text?.trim()) put(finals,c.text);
      if(m.role==='toolResult' && c.type==='text' && /(?:Ran \d+ tests?|FAILED \(|AssertionError:)/.test(c.text||'')) put(tests,c.text);
    }
  }
  console.log(`${id} ${path}\n${[...notes.slice(-1),...tests.slice(-1),...finals.slice(-1)].join('\n') || '(no excerpt; inspect original)'}\n`);
}
