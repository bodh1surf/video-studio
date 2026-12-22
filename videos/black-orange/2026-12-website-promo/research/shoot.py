from playwright.sync_api import sync_playwright
B='https://www.blackorange.ltd'
P={'home':'/','contact':'/contact/','services':'/services/','how':'/how-i-work/','about':'/about/','insights':'/insights/','choose':'/services/choose-the-right-system/','quick':'/services/quick-wins/','replace':'/services/system-replacement/','privacy':'/privacy/'}
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    for tag,vw,vh,s in [('d',1440,810,2),('m',390,844,2)]:
        c=b.new_context(viewport={'width':vw,'height':vh},device_scale_factor=s); pg=c.new_page()
        for n,u in P.items():
            pg.goto(B+u,wait_until='networkidle')
            H=pg.evaluate('document.documentElement.scrollHeight')
            for y in range(0,H,500): pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(120)
            pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(300)
            pg.screenshot(path=f'research/shots/{tag}-{n}.png',full_page=True); print(tag,n,H)
    b.close()
