"""The playwright senders (browser_run_code_unsafe): paste the images, send the text, wait for the image, save every
variant as ~/Downloads/cgimg_<N>.png (cg_classes.SEND + mkjob.py's wait and save). With `--via gemini` (prompt.py,
fix.py) the same senders are written for the Gemini web UI as js/<name>.gem.js beside the ChatGPT ones; they save
~/Downloads/gmimg_<k>.png and return {stop: true, msg} on a quota or limit message."""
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


# ---------------------------------------------------------------- Gemini (--via gemini): the same four sender kinds
# One tab only: the tab whose url holds gemini.google.com; a sender that opens a new chat may take the first page and
# goto there when no Gemini tab is open (a follow-up sender needs the chat's tab). Never bringToFront, never a new tab.
# UNTESTED against the live page (hw/webui/gemini has only grab.sh; the selectors are those of the user's notes of the
# Gemini web UI: the prompt box [data-test-id="prompt-input"] / rich-textarea [contenteditable=true], images pasted by
# a synthesised ClipboardEvent, the full-size download through "More options" > Download, which lands as
# ~/Downloads/Gemini_Generated_Image*.jpeg with no download event).
GEM_URL = "https://gemini.google.com/app"
GEM_TAB = "const ps = page.context().pages(); let p = ps.find(x=>x.url().includes('gemini.google.com'));"
GEM_BOX = """'[data-test-id="prompt-input"] [contenteditable=true], rich-textarea [contenteditable=true], [contenteditable=true]'"""
GEM_SEND = """async (page) => { %(tab)s
if (!p) { if (!%(new)s) return 'no gemini tab'; p = ps[0]; if (!p) return 'no gemini tab'; }
%(nav)s
const items = %(items)s;
if (items.length) { await p.evaluate(async ([items, sel]) => { const dt = new DataTransfer();
 for (const it of items) { const bin = atob(it.b64); const u = new Uint8Array(bin.length); for (let i=0;i<bin.length;i++) u[i]=bin.charCodeAt(i); dt.items.add(new File([u], it.name, {type: it.type})); }
 const tb = document.querySelector(sel); tb.focus();
 tb.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true})); }, [items, %(box)s]);
 await p.waitForTimeout(12000); }
await p.evaluate(([t, sel])=>{ const e=document.querySelector(sel); e.focus(); document.execCommand('selectAll'); document.execCommand('delete'); document.execCommand('insertText', false, t); }, [%(text)s, %(box)s]);
await p.waitForTimeout(2500);
const send = p.locator('button[aria-label="Send message"], button[aria-label*="Send"], button.send-button').first();
if (!(await send.count())) return 'no send button';
await send.click();
await p.waitForTimeout(4000); return 'sent %(name)s'; }"""
GEM_NAV = f"await p.goto('{GEM_URL}', {{waitUntil: 'domcontentloaded'}}); await p.waitForTimeout(7000);"
GEM_IMGS = "[...document.querySelectorAll('generated-image img, single-image img, model-response img')].filter(i=>i.naturalWidth>300 && i.complete)"
GEM_WAIT = """async (page) => { %(tab)s
 const cnt = () => p.evaluate(() => %(imgs)s.length);
 const base = %(base)s; await p.waitForTimeout(15000);
 for (let i=0;i<40;i++){ await p.waitForTimeout(10000);
  const busy = await p.evaluate(()=>!!document.querySelector('button[aria-label*="Stop"], button.stop'));
  const n = await cnt();
  const t = await p.evaluate(()=>{ const r=[...document.querySelectorAll('model-response')].pop(); return ((r||document.querySelector('main')||document.body).innerText||'').slice(-700); });
  if (/limit|quota|can.t (generate|create) (more|any more|images)|try again (later|tomorrow)|reached your|too many requests|upgrade to|unable to generate|can.t help with|against (our|my) (policy|guidelines)/i.test(t) && n==base) return {n, stop:true, msg:t.slice(-400)};
  if (n>base && !busy) { await p.waitForTimeout(8000); return {n, base, url:p.url()}; }
  if (!busy && i>8 && n==base) return {n, stop:true, msg:t.slice(-400), url:p.url()}; }
 return {n:'timeout', stop:true, url:p.url()}; }"""
# every new image is saved as ~/Downloads/gmimg_<k>.png (k from 1 within this sender) from the page's own copy; when
# the page's copy cannot be fetched, the full-size download is asked for through the menu instead and lands under
# Gemini's own name (move it: hw/webui/gemini/grab.sh ~/Downloads/gmimg_<k>.png)
GEM_SAVE = """async (page, base) => { %(tab)s
 const srcs = await p.evaluate((base) => %(imgs)s.slice(base).map(i=>i.src), base); const out = [];
 for (let k = 0; k < srcs.length; k++) {
  const ok = await p.evaluate(async ([u, n]) => { try { const r = await fetch(u); if (!r.ok) return false; const b = await r.blob(); if (b.size < 20000) return false;
    const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = n; document.body.appendChild(a); a.click(); a.remove(); return true; } catch (e) { return String(e); } }, [srcs[k], 'gmimg_' + (k + 1) + '.png']);
  if (ok === true) { out.push('gmimg_' + (k + 1) + '.png'); await p.waitForTimeout(1500); continue; }
  let via = 'menu: ' + ok;
  for (let tries = 0; tries < 3; tries++) {
   const more = p.locator('button[aria-label="More options"]').last();
   if (await more.count()) { await more.click(); await p.waitForTimeout(1200);
    const row = p.locator('[role="menuitem"], button').filter({hasText: /Download/i}).first();
    if (await row.count()) { await row.click(); await p.waitForTimeout(6000); via = 'Gemini_Generated_Image* (menu download; move it to gmimg_' + (k + 1) + '.png with hw/webui/gemini/grab.sh)'; break; }
    await p.keyboard.press('Escape'); await p.waitForTimeout(800); } }
  out.push(via); }
 return {saved: out}; }"""


def gem_sender(out, name: str, text: str, files: list[tuple[str, str]], new_chat: bool) -> bool:
    gone = [p for _, p in files if not os.path.exists(p)]
    if gone:
        print(f"  sender {out.name} NOT written: missing {', '.join(gone)}")
        if out.exists():
            out.unlink()
        return False
    items = [{"name": n, "type": "image/png", "b64": base64.b64encode(open(p, "rb").read()).decode()} for n, p in files]
    send = GEM_SEND % dict(tab=GEM_TAB, new="true" if new_chat else "false", nav=GEM_NAV if new_chat else "", items=json.dumps(items), box=GEM_BOX, text=json.dumps(text), name=name)
    count = f"async (page) => {{ {GEM_TAB} if (!p) return 0; return p.evaluate(() => {GEM_IMGS}.length); }}"
    wait = GEM_WAIT % dict(tab=GEM_TAB, imgs=GEM_IMGS, base="base0")
    save = GEM_SAVE % dict(tab=GEM_TAB, imgs=GEM_IMGS)
    out.write_text(f"async (page) => {{ const base0 = {'0' if new_chat else f'await ({count})(page)'};\n const a = await ({send})(page); if (!String(a).startsWith('sent')) return {{a, stop: true, msg: a}};\n"
                   f" const b = await ({wait})(page);\n if (b.stop) return {{a, b, stop: true, msg: b.msg}}; const c = await ({save})(page, base0); return {{a, b, c}}; }}\n")
    print(f"  sender {out}")
    return True


def kept(pk, name: str) -> None:
    """No drawing sender of this route: its follow-ups cannot be sent, so they are removed (the other route's stay)."""
    gem = VIA == "gemini"
    if not (pk / "js" / f"{name}_draw{'.gem' if gem else ''}.js").exists():
        for f in (pk / "js").glob(f"{name}_*.js"):
            if f.name.endswith(".gem.js") == gem:
                f.unlink()


VIA = "chatgpt"          # prompt.py / fix.py --via gemini set this: every sender is then written as <name>.gem.js


def sender(out, name: str, text: str, files: list[tuple[str, str]], new_chat: bool) -> bool:
    if VIA == "gemini":
        return gem_sender(out.with_name(out.stem + ".gem.js"), name, text, files, new_chat)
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
