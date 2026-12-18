async (page) => { const p = page.context().pages().find(x=>x.url().includes('chatgpt.com'));
 const base = await p.evaluate(()=>document.querySelectorAll('main img[alt^="Generated image"]').length);
 for (let i=0;i<11;i++){ await p.waitForTimeout(10000);
  const busy = await p.evaluate(()=>!!document.querySelector('button[aria-label*="Stop"], button[data-testid="stop-button"]'));
  const n = await p.evaluate(() => [...document.querySelectorAll('main img[alt^="Generated image"]')].filter(i=>i.naturalWidth>300 && i.complete).length);
  const t = await p.evaluate(()=>document.body.innerText.slice(-600));
  if (/guardrails|violate|limit reached|usage limit|try again later/i.test(t)) return {n, msg:t.slice(-300)};
  if (n>=1 && !busy) { await p.waitForTimeout(15000); return {n, url:p.url()}; } }
 return {n:'timeout', url:p.url()}; }
