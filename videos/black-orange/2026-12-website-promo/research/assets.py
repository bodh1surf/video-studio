import json,re,sys
sys.stdout.reconfigure(encoding='utf8')
P=json.load(open('research/pages.json'));a=set()
for h in P.values():
    if h: a|=set(re.findall(r'(?:src|href|content)="([^"]+\.(?:css|js|png|jpe?g|svg|webp|avif|woff2?|mp4)[^"]*)"',h))
print('\n'.join(sorted(a)))
h=P['/']
for s in re.findall(r'<style.*?</style>',h,re.S): print(s[:5000])
print([x[:900] for x in re.findall(r'<svg.*?</svg>',h,re.S)][:6])
