"""Capture genuine local-browser screenshots from the current implementation."""
import os, pathlib, subprocess, sys, socket, time
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1];qa=root/'qa'
s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
server=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(.3)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
  for name,w,h in [('desktop',1440,1000),('mobile',390,844)]:
   ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,reduced_motion='no-preference',is_mobile=name=='mobile',has_touch=name=='mobile')
   page=ctx.new_page();page.goto(f'http://127.0.0.1:{port}/',wait_until='networkidle')
   def screenshot(label): page.wait_for_timeout(350);page.screenshot(path=str(qa/f'{name}-{label}-viewport.png'))
   def scroll(selector):
    page.locator(selector).evaluate('(el)=>window.scrollTo({top:el.getBoundingClientRect().top+window.scrollY-80,behavior:"instant"})')
   screenshot('overview')
   scroll('#leader-title');screenshot('leaderboard')
   scroll('#compare-title');screenshot('compare-before')
   page.get_by_role('button',name='Same questions').click();scroll('#compare-title');screenshot('compare-after')
   page.locator('#toggle-map').click();page.get_by_role('button',name='Q41 · Setup A:',exact=False).click();scroll('#toggle-map');screenshot('coverage')
   page.locator('#toggle-map').click()
   page.get_by_role('button',name='+1 hr',exact=True).click();scroll('#signals');screenshot('trend')
   page.get_by_role('button',name='Latency',exact=True).last.click();scroll('#signals');screenshot('latency')
   page.get_by_role('button',name='Same-day SEC filings').click();page.get_by_role('checkbox',name='Compare Setup B').uncheck();page.get_by_role('checkbox',name='Compare Setup D').check();scroll('#compare-title');screenshot('no-overlap')
   page.get_by_role('button',name='Historical research').click();page.get_by_role('button',name='Multi source').click();page.evaluate('window.scrollTo(0,0)');screenshot('historical')
   print(name,'9 viewport screenshots')
   ctx.close()
  browser.close()
finally:
 server.terminate();server.wait()
