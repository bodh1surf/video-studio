import re,json,urllib.request,urllib.parse
from collections import deque
B='https://www.blackorange.ltd'
def get(u):
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(r,timeout=30) as f: return f.geturl(),f.read().decode('utf8','replace')
seeds=['/','/contact/','/services/','/how-i-work/','/about/','/insights/']
for s in ['/robots.txt','/sitemap.xml','/sitemap-index.xml','/sitemap_index.xml','/wp-sitemap.xml','/sitemap-0.xml']:
    try:
        _,t=get(B+s); print('##',s,t[:400].replace('\n',' '))
        seeds+=[urllib.parse.urlparse(x).path for x in re.findall(r'<loc>(.*?)</loc>',t) if not x.endswith('.xml')]
    except Exception as e: print('##',s,e)
seen={};q=deque(dict.fromkeys(seeds))
while q and len(seen)<80:
    p=q.popleft()
    if p in seen: continue
    try: fin,h=get(B+p)
    except Exception as e: seen[p]=None; print(p,e); continue
    seen[p]=h
    for l in re.findall(r'href="([^"#?]+)',h):
        u=urllib.parse.urlparse(urllib.parse.urljoin(B+p,l))
        if 'blackorange.ltd' in u.netloc and not re.search(r'\.(css|js|png|jpe?g|svg|webp|avif|ico|xml|woff2?|pdf|webmanifest|txt|json)$',u.path) and u.path not in seen and not re.search('/(wp-json|feed|cdn-cgi)',u.path): q.append(u.path)
json.dump(seen,open('research/pages.json','w'))
for p,h in seen.items():
    if h: print(p,len(h),re.search(r'<title>(.*?)</title>',h,re.S).group(1) if '<title>' in h else '')
