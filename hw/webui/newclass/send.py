"""The playwright senders (browser_run_code_unsafe): paste the images, send the text, wait for the image, save every
variant as ~/Downloads/cgimg_<N>.png (cg_classes.SEND + mkjob.py's wait and save). With `--via gemini` (prompt.py,
fix.py) the same senders are written for the Gemini web UI as js/<name>.gem.js beside the ChatGPT ones; they save
~/Downloads/Gemini_Generated_Image*.jpeg (the page's own download name; converted and filed by hand or by hw/webui/gemini/grab.sh) and return {stop: true, msg} on a quota or limit message.
A sheet is two requests, its drawing and its bare copy, plus a staff's pole copy and a long-gun copy on sheets A, W and D
where copies.kept_groups keeps them (the ruling of 2026-12-21; prompt.py --copies writes every group's).
What to accept or reject in the image a sender brings back: ACCEPTANCE.md, beside this script."""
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
# Run live on 2026-12-21 (the page of that date): the prompt box [contenteditable=true], images pasted by a synthesised
# ClipboardEvent, the answer section[data-test-id="model-response"] (data-turn-status="settled" when done), its picture
# [data-testid="image-media-container"] img (an lh3.google.com preview the page cannot fetch: CORS), so every new picture
# is downloaded full size (2048 px JPEG) through its "More options" > Download row, which lands as
# ~/Downloads/Gemini_Generated_Image*.jpeg with no download event.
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
GEM_IMGS = "[...document.querySelectorAll('[data-testid=image-media-container] img, generated-image img, single-image img, model-response img')].filter(i=>i.naturalWidth>300 && i.complete)"
GEM_RESP = "[...document.querySelectorAll('[data-test-id=model-response], model-response')].pop()"
GEM_WAIT = """async (page) => { %(tab)s
 const cnt = () => p.evaluate(() => %(imgs)s.length);
 const base = %(base)s; await p.waitForTimeout(15000);
 for (let i=0;i<40;i++){ await p.waitForTimeout(10000);
  const busy = await p.evaluate(()=>{ const r=%(resp)s; const st=r && r.getAttribute('data-turn-status'); return !!document.querySelector('button[aria-label*="Stop"], button.stop') || (!!st && st!=='settled'); });
  const n = await cnt();
  const t = await p.evaluate(()=>{ const r=%(resp)s; return ((r||document.querySelector('main')||document.body).innerText||'').slice(-700); });
  if (/limit|quota|can.t (generate|create) (more|any more|images)|try again (later|tomorrow)|reached your|too many requests|upgrade to|unable to generate|can.t help with|against (our|my) (policy|guidelines)/i.test(t) && n==base) return {n, stop:true, msg:t.slice(-400)};
  if (n>base && !busy) { await p.waitForTimeout(8000); return {n, base, url:p.url()}; }
  if (!busy && i>8 && n==base) return {n, stop:true, msg:t.slice(-400), url:p.url()}; }
 return {n:'timeout', stop:true, url:p.url()}; }"""
# every new image is downloaded through its menu and lands under Gemini's own name, a JPEG (file it:
# hw/webui/gemini/grab.sh <dest>, then convert to PNG)
GEM_SAVE = """async (page, base) => { %(tab)s
 const n = await p.evaluate(() => %(imgs)s.length); const out = [];
 for (let k = base; k < n; k++) {
  let via = 'not downloaded';
  for (let tries = 0; tries < 3; tries++) {
   await p.keyboard.press('Escape'); await p.waitForTimeout(800);
   const more = p.locator('button[aria-label="More options"]');
   const m = (await more.count()) === n ? more.nth(k) : more.last();
   if (!(await m.count())) break;
   await m.scrollIntoViewIfNeeded(); await m.click(); await p.waitForTimeout(1500);
   const row = p.locator('[role="menuitem"]').filter({hasText: /Download/i}).first();
   try { await row.waitFor({timeout: 6000}); } catch (e) { continue; }
   await row.click({force: true, timeout: 8000}).catch(() => null); await p.waitForTimeout(10000);
   via = 'Gemini_Generated_Image* (menu download ' + (k - base + 1) + '; file it with hw/webui/gemini/grab.sh)'; break; }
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
    wait = GEM_WAIT % dict(tab=GEM_TAB, imgs=GEM_IMGS, base="base0", resp=GEM_RESP)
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


def attach_form(flags: set[str]) -> bool:
    """Whether the copy senders take the attach form (a new chat with the accepted drawing pasted). On Gemini it is the
    default: a follow-up in the drawing's own chat fails there ("unavailable in this turn", RA-I-307), so --same-chat
    asks for the follow-up form (REFUSALS.md: a class whose drawn figure is refused as an attachment). On ChatGPT the
    follow-up form is the default and --attach asks for the attach form."""
    if "--attach" in flags and "--same-chat" in flags:
        raise SystemExit("--attach and --same-chat are two forms of the same senders: give one")
    return "--attach" in flags or (VIA == "gemini" and "--same-chat" not in flags)


WAITS: list[str] = []    # the copy senders of this run that wait for their drawing (copy_sender); the callers report them


def copy_sender(out, name: str, text: str, pick: list[tuple[str, str]], attach: bool, done: bool = True) -> bool:
    """A copy's sender. The attach form is written only for an accepted drawing (`done`: out/<name>.png is filed and
    this run does not write the drawing again). Before the drawing is filed, or when the drawing's prompt and sender
    are being rewritten (--force over a filed drawing: the file in out/ is then the OLD drawing and must not be the
    one attached), the sender waits: it is not written, an older one is removed, and that is not a failure of the run."""
    if attach and not (done and all(os.path.exists(p) for _, p in pick)):
        stale = out.with_name(out.stem + ".gem.js") if VIA == "gemini" else out
        if stale.exists():
            stale.unlink()
        old = [n for n, p in pick if os.path.exists(p)]
        why = (f"the drawing is being written again, and the {', '.join(old)} in out/ is the old drawing" if old else f"it attaches {', '.join(n for n, _ in pick)}")
        print(f"  sender {stale.name} waits: {why}; file the accepted drawing in out/, then run this command again")
        WAITS.append(stale.name)
        return True
    return sender(out, name, text, pick, attach)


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
