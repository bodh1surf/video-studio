"""Gathers public facts, screens, colours and fonts for a brand. Used by: studio.py research VIDEO "NAME or LINK" [--pick N] [--country gb]"""
import json,re,sys,io,time,urllib.request,urllib.parse,collections
from pathlib import Path
UA={'User-Agent':'Mozilla/5.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
def itunes(term,cc,n=6):
    for k,t in enumerate([term,term,norm(term),term.lower()]):      # the store sometimes answers with nothing: ask again
        r=json.loads(get('https://itunes.apple.com/search?'+urllib.parse.urlencode(dict(term=t,entity='software',country=cc,limit=n))))['results']
        if r: return r
        time.sleep(1.5*(k+1))
    return []
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
def host(u): return urllib.parse.urlparse(u).netloc.removeprefix('www.')
def pick_app(term,cc,pick,strict):
    R=itunes(term,cc)
    if pick: return R[pick-1]
    good=[a for a in R if norm(re.split(r'\s*[-:–|]\s',a['trackName'])[0])==norm(term)]
    if len(good)==1: return good[0]
    if strict: return None
    print('Which one? Run again with --pick N:' if R else 'No app found.')
    for i,a in enumerate(R): print(f"  {i+1}. {a['trackName']} | {a['sellerName']} | {a.get('sellerUrl','no website')} | {a.get('userRatingCount',0):,} ratings")
    sys.exit(1)
JS='''()=>{const C={},F={},add=(o,k,n)=>{if(k)o[k]=(o[k]||0)+n};
for(const e of document.querySelectorAll('body *')){const r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;const s=getComputedStyle(e),a=Math.min(r.width*r.height,4e5);
 if(!/rgba\\(.*, 0\\)|transparent/.test(s.backgroundColor))add(C,s.backgroundColor,a);if(e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType==3&&n.data.trim())){add(C,s.color,a*.15);add(F,s.fontFamily.split(',')[0].replace(/"/g,'')+' '+s.fontWeight,e.textContent.length)}}
const top=(o,n)=>Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,n);
return{colours:top(C,10),fonts:top(F,6),images:[...document.images].filter(i=>i.naturalWidth>500).map(i=>[i.currentSrc,i.naturalWidth,i.naturalHeight,i.alt]).slice(0,40),
 logos:[...document.querySelectorAll('header svg,nav svg,a[href="/"] svg')].slice(0,3).map(s=>s.outerHTML).filter(s=>s.length<60000),links:[...document.querySelectorAll('a[href]')].map(a=>a.href.split('#')[0]),text:document.body.innerText}}'''
def run(out,query,pick=None,cc='gb',pages=9):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    out=Path(out); [ (out/d).mkdir(parents=True,exist_ok=True) for d in('store','screens','pages') ]
    link=re.match(r'https?://|[\w-]+(\.[\w-]+)+(/|$)',query); site=(query if '://' in query else 'https://'+query) if link else None
    m=re.search(r'apps\.apple\.com/.*?/id(\d+)',query)
    app=json.loads(get(f'https://itunes.apple.com/lookup?id={m[1]}&country={cc}'))['results'][0] if m else pick_app(host(site).split('.')[0] if link else query,cc,pick,bool(link))
    if link and app and not m and host(app.get('sellerUrl',''))!=host(site): app=None      # same name, different company
    S=[f'# Research: {query}\n','Everything below is raw material from public pages. Check each fact at its source before using it.\n']
    if app:
        if not site or m: site=app.get('sellerUrl')
        json.dump(app,open(out/'store/app-store.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
        for i,u in enumerate([app['artworkUrl512'].replace('512x512bb','1024x1024bb')]+app['screenshotUrls']):
            u=re.sub(r'/\d+x\d+bb\.(jpg|png)$','/1290x2796bb.png',u) if i else u
            try: Image.open(io.BytesIO(get(u))).convert('RGB').save(out/'store'/('icon.png' if not i else f'{i:02d}.png'))
            except Exception as e: print('store image skipped:',e)
        S+=[f"## App Store\n- Name: {app['trackName']}\n- Company: {app['sellerName']}\n- Rating: {app.get('averageUserRating',0):.1f} from {app.get('userRatingCount',0):,} ratings ({cc})\n- Source: {app['trackViewUrl'].split('?')[0]}\n- Images: store/ ({len(app['screenshotUrls'])} screenshots, often adverts with slogans, not plain screens)\n\n{app['description'][:2500]}\n"]
    if not site: S+=['## Website\nNone listed in the store. Search for the official one, then run again with its link.\n']
    else:
        with sync_playwright() as p:
            b=p.chromium.launch(channel='chrome'); pg=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=3,is_mobile=True,has_touch=True).new_page()
            seen,todo,C,F,IM=set(),[site],collections.Counter(),collections.Counter(),{}
            words=r'about|feature|how|product|service|pricing|price|press|brand|media|impact|mission|contact|work|shop'
            while todo and len(seen)<pages:
                todo.sort(key=lambda u:(u!=site,not re.search(words,u),len(u))); u=todo.pop(0); seen.add(u)
                try: pg.goto(u,wait_until='domcontentloaded',timeout=20000); pg.wait_for_timeout(2200)
                except Exception as e: S.append(f'- Could not open {u}: {str(e)[:80]}'); continue
                if re.search(r'security verification|verify you are (a )?human|not a bot|just a moment|access denied|enable javascript and cookies',(pg.title()+pg.evaluate('document.body?document.body.innerText.slice(0,600):""')).lower()): S.append(f'- BLOCKED {u}: showed a bot check, so nothing was taken from it. Use another official page.'); continue
                site_host=host(pg.url) if len(seen)==1 else site_host
                for t in() if len(seen)>1 else('Reject all','Reject All','Decline all','Decline','Necessary only','Only necessary','Use necessary cookies only','Refuse'):
                    try: pg.get_by_role('button',name=t,exact=True).first.click(timeout=250); pg.wait_for_timeout(400); break
                    except Exception: pass
                n=f'{len(seen):02d}-'+(re.sub(r'[^a-z0-9]+','-',urllib.parse.urlparse(u).path.lower()).strip('-')[:40] or 'home')
                h=pg.evaluate('document.documentElement.scrollHeight'); d=pg.evaluate(JS)
                for y in range(0,min(h,12000),700): pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(70)
                d['images']=pg.evaluate(JS)['images']; pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(250)
                pg.screenshot(path=out/'screens'/f'{n}.png',full_page=True,clip=dict(x=0,y=0,width=390,height=min(h,4200)))
                (out/'pages'/f'{n}.txt').write_text(f"SOURCE {pg.url}\n\n{d['text']}",encoding='utf8')
                for k,v in d['colours']: C[k]+=v
                for k,v in d['fonts']: F[k]+=v
                for i in d['images']: IM[i[0]]=i[1:]+[pg.url]
                if len(seen)==1:
                    for i,s in enumerate(d['logos']): (out/f'logo-{i+1}.svg').write_text(s if 'xmlns=' in s[:300] else s.replace('<svg','<svg xmlns="http://www.w3.org/2000/svg"',1),encoding='utf8')
                for l in d['links']:
                    if host(l)==site_host and l not in seen and l not in todo and not re.search(r'\.(pdf|zip|jpe?g|png|webp)$|/(privacy|terms|legal|cookie|login|signin|cart|account)',l.lower()): todo.append(l)
                S.append(f"- {pg.title()[:80]}: {pg.url} -> pages/{n}.txt, screens/{n}.png")
            b.close()
        S+=['\n## Colours seen (largest areas first)\n'+'\n'.join(f'- {k}' for k,_ in C.most_common(10)),'\n## Fonts seen (check the licence before using any font file)\n'+'\n'.join(f'- {k}' for k,_ in F.most_common(6)),'\n## Large images on the site\n'+'\n'.join(f'- {u} ({w}x{h}) {a} | on {s}' for u,(w,h,a,s) in list(IM.items())[:40])]
    (out/'summary.md').write_text('\n'.join(S)+'\n',encoding='utf8')
    T=sorted((out/'store').glob('*.png'))+sorted((out/'screens').glob('*.png')); W=230
    sh=Image.new('RGB',(W*8,410*-(-len(T)//8)),(60,60,60))
    for i,f in enumerate(T):
        im=Image.open(f).convert('RGB'); im=im.crop((0,0,im.width,min(im.height,int(im.width*1.75)))); im.thumbnail((W-6,404)); sh.paste(im,(i%8*W,i//8*410))
    sh.save(out/'overview.png'); print(f'Saved {len(T)} pictures, summary.md and overview.png')
