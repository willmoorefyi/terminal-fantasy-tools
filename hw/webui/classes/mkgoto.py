import sys
src,url,out=sys.argv[1:4]
s=open(src).read()
pre="async (page) => { const P0 = page.context().pages().find(x=>x.url().includes('chatgpt.com')); await P0.goto('%s'); await P0.waitForTimeout(6000);"%url
open(out,'w').write(s.replace("async (page) => {",pre,1))
