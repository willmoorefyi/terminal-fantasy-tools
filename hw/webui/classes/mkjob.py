"""mkjob.py <sender.js>: write .playwright-mcp/cl/job.js = the sender, then wait for the image (up to 4 min), then save
every variant to ~/Downloads/cgimg_<N>.png. One playwright call per render."""
import sys
JS = "/Users/wlmmoor/personal/terminal-fantasy/.playwright-mcp/cl/"
send = open(sys.argv[1] if "/" in sys.argv[1] else JS + sys.argv[1]).read().strip()
save = open(JS + "save_imgs.js").read().strip()
wait = """async (page) => { const p = page.context().pages().find(x=>x.url().includes('chatgpt.com'));
 const cnt = () => p.evaluate(() => [...document.querySelectorAll('main img[alt^="Generated image"]')].filter(i=>i.naturalWidth>300 && i.complete).length);
 const base = await cnt(); await p.waitForTimeout(15000);
 for (let i=0;i<26;i++){ await p.waitForTimeout(10000);
  const busy = await p.evaluate(()=>!!document.querySelector('button[aria-label*="Stop"], button[data-testid="stop-button"]'));
  const n = await p.evaluate(() => [...document.querySelectorAll('main img[alt^="Generated image"]')].filter(i=>i.naturalWidth>300 && i.complete).length);
  const t = await p.evaluate(()=>(document.querySelector('main')||document.body).innerText.slice(-700));
  if (/guardrails|violate|limit reached|usage limit|try again later|reached your|too many requests/i.test(t)) return {n, stop:true, msg:t.slice(-400)};
  if (n>base && !busy) { await p.waitForTimeout(12000); return {n, url:p.url()}; }
  if (!busy && i>5 && n==base) return {n, stop:true, msg:t.slice(-400), url:p.url()}; }
 return {n:'timeout', stop:true, url:p.url()}; }"""
open(JS + "job.js", "w").write(f"""async (page) => {{ const a = await ({send})(page); const b = await ({wait})(page);
 if (b.stop) return {{a, b}}; const c = await ({save})(page); return {{a, b, c}}; }}""")
print("job.js")
