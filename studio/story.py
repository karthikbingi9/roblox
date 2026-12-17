"""Constrained local model output and a finite offline sample collection."""
import json,re,urllib.request,random
from difflib import SequenceMatcher
from pathlib import Path
from .scene import places

def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))

def write(path,obj):
    path=Path(path)
    tmp=path.with_suffix('.part')
    tmp.write_text(json.dumps(obj,indent=2),encoding='utf8')
    tmp.replace(path)

def check(story,history=()):
    if not isinstance(story,dict) or not {'cast','place','lines','title'}<=story.keys():
        raise ValueError('missing script fields')
    if not isinstance(story['cast'],list) or not all(isinstance(x,str) for x in story['cast']):
        raise ValueError('cast must be a list of names')
    if not isinstance(story['title'],str) or not isinstance(story['place'],str):
        raise ValueError('title and place must be strings')
    cast=read('config/cast.json')
    if story['place'] not in places or len(story['cast'])!=2 or len(set(story['cast']))!=2 or not all(k in cast for k in story['cast']):
        raise ValueError('unknown location or cast')
    lines=story['lines']
    if not isinstance(lines,list) or not 10<=len(lines)<=16 or not 1<=len(story['title'])<=80:
        raise ValueError('need a title and 10 to 16 alternating lines')
    for line in [story['title'],*lines]:
        if not isinstance(line,str) or line!=" ".join(line.split()) or not re.fullmatch(r"[A-Za-z0-9 ,.!?'-]{1,105}",line) or not 1<=len(line.split())<=17 or max(map(len,line.split()))>17:
            raise ValueError('use short English lines without markup')
    if len(lines[0].split())>5 or len(set(lines))!=len(lines) or not 65<=len(' '.join(lines).split())<=125:
        raise ValueError('need a brief hook and 65-125 words without repeated lines')
    for old in history:
        if old['title'].lower()==story['title'].lower() or similarity(old['lines'][-1],lines[-1])>.8 or similarity(' '.join(old['lines']),' '.join(lines))>.68:
            raise ValueError('repeated story or punchline')
    return [cast[k] for k in story['cast']]

def similarity(a,b):
    return SequenceMatcher(None,a.lower().split(),b.lower().split(),autojunk=False).ratio()

def plan(cfg,history,idea=None):
    if not cfg['model']:
        for s in read('examples/stories.json'):
            if idea and not (('principal' in idea.lower() and s['place']=='school') or s['title'].lower()==idea.lower()):
                continue
            try: check(s,history)
            except ValueError: continue
            return s
        raise ValueError('For new ideas configure a local Ollama model or supply --script FILE')
    recent=[(s['title'],s['lines'][-1],s['cast'],s['place']) for s in history[-12:]]
    prompt=Path('config/prompt.txt').read_text()+json.dumps(dict(idea=idea,avoid=recent,places=places,
        actors={k:v[0] for k,v in read('config/cast.json').items()},
        feedback=read('output/feedback.json') if Path('output/feedback.json').exists() else {}))
    schema={'type':'object','required':['title','place','cast','lines'],
            'properties':{'title':{'type':'string','maxLength':80},
                          'place':{'enum':places},
                          'cast':{'type':'array','minItems':2,'maxItems':2,
                                  'items':{'enum':list(read('config/cast.json'))}},
                          'lines':{'type':'array','minItems':10,'maxItems':16,
                                   'items':{'type':'string','maxLength':105}}}}
    options=[]
    for _ in range(cfg['candidates']):
        body=json.dumps(dict(model=cfg['model'],prompt=prompt,stream=False,format=schema,
            options={'temperature':.87,'seed':random.randrange(10000000),'num_predict':650})).encode()
        try:
            with urllib.request.urlopen('http://127.0.0.1:11434/api/generate',body,timeout=150) as r:
                raw=r.read(262145)
                if len(raw)>262144:
                    raise ValueError('model response too large')
                response=json.loads(raw)['response']
            s=json.loads(response)
            check(s,history)
        except OSError as exc:
            if options:
                break
            if cfg.get('offlineFallback') is True and not idea:
                return plan(dict(cfg,model=None),history)
            raise RuntimeError('check local Ollama service and model tag') from exc
        except (ValueError,KeyError,TypeError) as e:
            prompt+='\nCorrect this validation error: '+str(e)[:180]
            continue
        rank=10-abs(len(' '.join(s['lines']).split())-88)/10-len(s['lines'][0].split())
        rank+=min(3,sum('?' in x for x in s['lines']))-sum(c in str(recent[-2:]) for c in s['cast'])
        options.append((rank,s))
    if not options: raise ValueError('model returned no valid script')
    return max(options,key=lambda pair:pair[0])[1]
