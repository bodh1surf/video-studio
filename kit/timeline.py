"""The film's times, read from timeline.json so sound can never drift from picture.
tl=Timeline(); tl.at('hook.drop') -> seconds; tl.at('hook') -> when that scene starts; tl.end('hook'); tl.duration; tl.bpm"""
import json
class Timeline:
    def __init__(s,path='timeline.json'):
        d=json.load(open(path,encoding='utf8')); s.bpm=d.get('bpm',120); s.scenes=[]; t=0
        s.beat=60/s.bpm; u=s.beat if d.get('unit')=='beats' else 1
        for x in d['scenes']: s.scenes.append(dict(id=x['id'],start=t,seconds=x['length']*u,hits={k:v*u for k,v in x.get('hits',{}).items()})); t+=x['length']*u
        s.duration=t; s.by={x['id']:x for x in s.scenes}
    def at(s,name): i,_,h=name.partition('.'); x=s.by[i]; return x['start']+(x['hits'][h] if h else 0)
    def end(s,i): return s.by[i]['start']+s.by[i]['seconds']
    def hits(s): return {f"{x['id']}.{h}":x['start']+t for x in s.scenes for h,t in x['hits'].items()}
