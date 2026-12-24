import json,glob,os
r=lambda d:{os.path.basename(p)[:-5]:json.load(open(p)) for p in sorted(glob.glob(d+'/*.json'))}
j=lambda o:json.dumps(o,separators=(',',':'))
T=r('ref/t');tab=[];ix={}
def pool(o):   # identical long outlines are stored once
    if isinstance(o,str) and len(o)>60:
        if o not in ix: ix[o]=len(tab);tab.append(o)
        return '@%d'%ix[o]
    if isinstance(o,list): return [pool(v) for v in o]
    if isinstance(o,dict): return {k:pool(v) for k,v in o.items()}
    return o
T=pool(T)
open('assets/tracks.js','w').write('(()=>{const s='+j(tab)+',u=o=>typeof o==="string"&&o[0]==="@"?s[+o.slice(1)]:Array.isArray(o)?o.map(u):o&&typeof o==="object"?Object.fromEntries(Object.entries(o).map(([k,v])=>[k,u(v)])):o;window.TRACKS=u('+j(T)+')})();\n')
open('assets/bots.js','w').write('window.BOTS='+j(r('ref/b'))+';\n')
print({p:os.path.getsize('assets/'+p)//1024 for p in('tracks.js','bots.js')})
