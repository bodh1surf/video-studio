import sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8')
B='https://www.blackorange.ltd'
P={'home':'/','contact':'/contact/','services':'/services/','how':'/how-i-work/','about':'/about/','quick':'/services/quick-wins/'}
n=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=3); pg=c.new_page()
    pg.goto(B+P[n],wait_until='networkidle')
    H=pg.evaluate('document.documentElement.scrollHeight')
    for y in range(0,H,600): pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(60)
    pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(200)
    pg.screenshot(path=f'assets/m-{n}.png',full_page=True)
    if n=='home':
        print(pg.evaluate("[...document.querySelectorAll('h1,.positioning,.button,h2,.profile-card,main img,.ba-panel')].map(e=>{const r=e.getBoundingClientRect();return [e.tagName,(e.innerText||'').slice(0,20),r.x|0,r.y|0,r.width|0,r.height|0].join('|')}).join('\\n')"))
        print(pg.evaluate("(()=>{const g=document.createElement('canvas').getContext('webgl2');const e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e.UNMASKED_RENDERER_WEBGL)})()"))
    b.close()
