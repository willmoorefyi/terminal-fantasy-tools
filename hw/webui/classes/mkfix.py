"""mkfix.py "<text>" [file ...]: write .playwright-mcp/cl/fix.js, a message (with pasted images) in the open chat."""
import base64, json, sys
JS = "/Users/wlmmoor/personal/terminal-fantasy/.playwright-mcp/cl/"
new = "--new" in sys.argv
if new: sys.argv.remove("--new")
t = sys.argv[1]
items = [{"name": f.split("/")[-1], "type": "image/png" if f.endswith("png") else "image/jpeg", "b64": base64.b64encode(open(f, "rb").read()).decode()} for f in sys.argv[2:]]
code = """async (page) => { const p = page.context().pages().find(x=>x.url().includes('chatgpt.com'));
%s
const items = %s;
if (items.length) { await p.evaluate(async (items) => { const dt = new DataTransfer();
 for (const it of items) { const bin = atob(it.b64); const u = new Uint8Array(bin.length); for (let i=0;i<bin.length;i++) u[i]=bin.charCodeAt(i); dt.items.add(new File([u], it.name, {type: it.type})); }
 const tb = document.querySelector('#prompt-textarea, [contenteditable=true]'); tb.focus();
 tb.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true})); }, items); await p.waitForTimeout(8000); }
await p.evaluate((t)=>{ const e=document.querySelector('#prompt-textarea, [contenteditable=true]'); e.focus(); document.execCommand('selectAll'); document.execCommand('delete'); document.execCommand('insertText', false, t); }, %s);
await p.waitForTimeout(2500); await p.locator('button[data-testid="send-button"], button[aria-label="Send"]').first().click();
await p.waitForTimeout(4000); await p.evaluate(()=>{document.title='ChatGPT (sent)'}); return 'sent fix'; }""" % ("await p.goto('https://chatgpt.com/g/g-p-6b16321cdbf081919d3c48c15cd14b06/project'); await p.waitForTimeout(6000);" if new else "", json.dumps(items), json.dumps(t))
open(JS + "fix.js", "w").write(code); print("fix.js", len(t.split()), "words,", len(items), "images")
