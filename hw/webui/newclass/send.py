"""The playwright senders (browser_run_code_unsafe): paste the images, send the text, wait for the image, save every
variant as ~/Downloads/cgimg_<N>.png (cg_classes.SEND + mkjob.py's wait and save)."""
from __future__ import annotations

import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

SEND = """async (page) => { const p = page.context().pages().find(x=>x.url().includes('chatgpt.com'));
if (!p) return 'no chatgpt tab';
%(nav)s
const items = %(items)s;
if (items.length) { await p.evaluate(async (items) => { const dt = new DataTransfer();
 for (const it of items) { const bin = atob(it.b64); const u = new Uint8Array(bin.length); for (let i=0;i<bin.length;i++) u[i]=bin.charCodeAt(i); dt.items.add(new File([u], it.name, {type: it.type})); }
 const tb = document.querySelector('#prompt-textarea, [contenteditable=true]'); tb.focus();
 tb.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true})); }, items);
 await p.waitForTimeout(9000); }
await p.evaluate((t)=>{ const e=document.querySelector('#prompt-textarea, [contenteditable=true]'); e.focus(); document.execCommand('selectAll'); document.execCommand('delete'); document.execCommand('insertText', false, t); }, %(text)s);
await p.waitForTimeout(2500);
await p.locator('button[data-testid="send-button"], button[aria-label="Send"]').first().click();
await p.waitForTimeout(4000); await p.evaluate(()=>{document.title='ChatGPT (sent)'}); return 'sent %(name)s'; }"""
NAV = f"await p.goto('{C.PROJECT_URL}', {{waitUntil: 'domcontentloaded'}}); await p.waitForTimeout(6000);"
WAIT = """async (page) => { const p = page.context().pages().find(x=>x.url().includes('chatgpt.com'));
 const cnt = () => p.evaluate(() => [...document.querySelectorAll('main img[alt^="Generated image"]')].filter(i=>i.naturalWidth>300 && i.complete).length);
 const base = await cnt(); await p.waitForTimeout(15000);
 for (let i=0;i<26;i++){ await p.waitForTimeout(10000);
  const busy = await p.evaluate(()=>!!document.querySelector('button[aria-label*="Stop"], button[data-testid="stop-button"]'));
  const n = await cnt();
  const t = await p.evaluate(()=>(document.querySelector('main')||document.body).innerText.slice(-700));
  if (/guardrails|violate|limit reached|usage limit|try again later|reached your|too many requests/i.test(t)) return {n, stop:true, msg:t.slice(-400)};
  if (n>base && !busy) { await p.waitForTimeout(12000); return {n, url:p.url()}; }
  if (!busy && i>5 && n==base) return {n, stop:true, msg:t.slice(-400), url:p.url()}; }
 return {n:'timeout', stop:true, url:p.url()}; }"""


def sender(out, name: str, text: str, files: list[tuple[str, str]], new_chat: bool) -> bool:
    gone = [p for _, p in files if not os.path.exists(p)]
    if gone:
        print(f"  sender {out.name} NOT written: missing {', '.join(gone)}")
        if out.exists():
            out.unlink()      # a sender of an earlier run must not be sent with the wrong images
        return False
    items = [{"name": n, "type": "image/png", "b64": base64.b64encode(open(p, "rb").read()).decode()} for n, p in files]
    send = SEND % dict(nav=NAV if new_chat else "", items=json.dumps(items), text=json.dumps(text), name=name)
    save = (C.HERE.parent / "classes/js/save_imgs.js").read_text().strip()
    out.write_text(f"async (page) => {{ const a = await ({send})(page); if (a === 'no chatgpt tab') return {{a}};\n const b = await ({WAIT})(page);\n"
                   f" if (b.stop) return {{a, b}}; const c = await ({save})(page); return {{a, b, c}}; }}\n")
    print(f"  sender {out}")
    return True
