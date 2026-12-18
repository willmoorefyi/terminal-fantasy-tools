async (page) => {
  const p = page.context().pages().find(x=>x.url().includes('chatgpt.com'));
  const shows = p.locator('button[aria-label^="Show generated image"]');
  const k = await shows.count(); const seen = [];
  for (let i = 0; i < Math.max(k,1); i++) {
    if (k) { await shows.nth(i).click(); await p.waitForTimeout(3000); }
    const srcs = await p.evaluate(()=>[...new Set([...document.querySelectorAll('main img[alt^="Generated image"]')].filter(i=>i.naturalWidth>300).map(i=>i.src))]);
    for (const s of srcs) {
      if (seen.includes(s)) continue; seen.push(s);
      await p.evaluate(async ([u, n])=>{ const r = await fetch(u); const b = await r.blob(); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = n; document.body.appendChild(a); a.click(); a.remove(); }, [s, 'cgimg_' + seen.length + '.png']);
      await p.waitForTimeout(1500);
    }
  }
  return {variants: k, saved: seen.length};
}
