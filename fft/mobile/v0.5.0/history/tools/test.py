from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox','--disable-gpu'])
 p=b.new_page()
 p.route('https://**',lambda route:route.abort())
 for page in ['exhibits','fair-fitness-testing']:
  p.goto(Path('web/atlas/'+page+'/index.html').resolve().as_uri()+('#fair-fitness-feature' if page=='exhibits' else '#android-captures'))
  for w in [360,1280]:
   p.set_viewport_size({'width':w,'height':800})
   el=p.locator('.fft-preview' if page=='exhibits' else '.fft-readout')
   el.screenshot(path=f'{page}{w}.png',timeout=3500)
   print(el.bounding_box())
