async (page) => { const f = async (page) => {
  for (let t = 0; t < 3; t++) {
    await page.keyboard.press('Escape');
    await page.waitForTimeout(1500);
    const more = page.getByRole('button', { name: 'More options', exact: true });
    const n = await more.count();
    if (!n) return 'no image yet';
    await more.last().scrollIntoViewIfNeeded();
    await more.last().click();
    const item = page.getByRole('menuitem', { name: /Download/ });
    try { await item.waitFor({ timeout: 8000 }); } catch (e) { continue; }
    await page.waitForTimeout(1200);
    await item.click({ force: true, timeout: 8000 }).catch(() => null);
    await page.waitForTimeout(10000);
    return 'clicked download on image ' + n + ' (try ' + (t + 1) + ')';
  }
  return 'download menu never opened';
}; const a = await f(page); await page.waitForTimeout(6000); const b = await f(page); return a+' / '+b; }