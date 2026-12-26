import os, pathlib, subprocess, sys, socket, time
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
qa=root/'qa';qa.mkdir(exist_ok=True)
sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
server=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(.35)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
  for name,w,h in [('desktop',1440,1000),('mobile',390,844)]:
   ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,reduced_motion='reduce',is_mobile=name=='mobile',has_touch=name=='mobile')
   page=ctx.new_page()
   errors=[]
   outside=[]
   page.on('pageerror',lambda e: errors.append(str(e)))
   page.on('request',lambda r: outside.append(r.url) if not r.url.startswith(f'http://127.0.0.1:{port}/') else None)
   page.goto(f'http://127.0.0.1:{port}/',wait_until='networkidle')
   assert page.locator('#best-score').inner_text()=='75%'
   assert '40' in page.locator('#overlap').inner_text()
   assert page.locator('#paired-rows').inner_text().startswith('Setup A')
   page.screenshot(path=str(qa/f'{name}-available.png'),full_page=True)
   page.get_by_role('button',name='Same questions').click()
   assert 'Setup B' in page.locator('.pair-row').first.inner_text() and '65%' in page.locator('.pair-row').first.inner_text()
   assert 'Ranking reverses' in page.locator('#lens-note').inner_text()
   page.screenshot(path=str(qa/f'{name}-shared.png'),full_page=True)
   page.locator('#toggle-map').click()
   assert page.locator('.map-cell.shared').count()==40
   page.get_by_role('button',name='Q41 · Setup A:',exact=False).click()
   assert 'Q41' in page.locator('#map-detail').inner_text()
   page.screenshot(path=str(qa/f'{name}-coverage.png'),full_page=True)
   page.locator('#toggle-map').click()
   page.get_by_role('button',name='+1 hr',exact=True).click()
   assert 'distinct' in page.locator('#trend-subtitle').inner_text()
   assert page.get_by_role('button',name='+1 hr',exact=True).get_attribute('aria-pressed')=='true'
   page.get_by_role('button',name='Latency',exact=True).last.click()
   assert 'median latency' in page.locator('#trade-title').inner_text()
   page.get_by_role('button',name='Same-day SEC filings').click()
   page.get_by_role('checkbox',name='Compare Setup B').uncheck()
   page.get_by_role('checkbox',name='Compare Setup D').check()
   assert 'No identical questions' in page.locator('#paired-rows').inner_text()
   assert '0 / 60' in page.locator('#cohort-count').inner_text()
   page.reload(wait_until='networkidle')
   assert 'No identical questions' in page.locator('#paired-rows').inner_text()
   page.get_by_role('button',name='Historical research').click()
   page.get_by_role('button',name='Single source').click()
   assert '80' in page.locator('#universe').inner_text()
   page.get_by_role('button',name='Multi source').click()
   assert '40' in page.locator('#universe').inner_text()
   page.get_by_role('searchbox',name='Find a setup').fill('Setup C')
   assert page.locator('#leader-rows tr').count()==1
   assert 'Setup C' in page.locator('#leader-rows').inner_text()
   page.get_by_role('searchbox',name='Find a setup').fill('')
   if name=='desktop':
    page.get_by_role('button',name='Setup',exact=False).first.click()
    assert page.locator('#leader-rows tr').first.inner_text().startswith('A')
    page.get_by_role('button',name='Setup',exact=False).first.click()
    assert page.locator('#leader-rows tr').first.inner_text().startswith('D')
   else:
    page.locator('#mobile-sort').select_option('name')
    assert page.locator('#leader-rows tr').first.inner_text().startswith('A')
   page.get_by_role('button',name='Closing prices').click()
   page.get_by_role('button',name='Reset pair').click()
   assert page.get_by_role('checkbox',name='Compare Setup A').is_checked()
   assert page.get_by_role('checkbox',name='Compare Setup B').is_checked()
   assert page.get_by_role('button',name='Available scores').get_attribute('aria-pressed')=='true'
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'overflow {page.evaluate("document.documentElement.scrollWidth")} {w}'
   assert not errors,errors
   assert not outside,outside
   print(f'{name.upper()} PASS: rank reversal, question map, delay, latency, SEC no-overlap, reload, historical slices, search, sort, reset, no errors, no external requests, no overflow')
   ctx.close()
  browser.close()
finally:
 server.terminate();server.wait(timeout=5)
