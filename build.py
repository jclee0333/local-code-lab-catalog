import json,hashlib,re
from pathlib import Path
from datetime import date
root=Path(__file__).parent/'catalog'
models=[];seen=set()
for p in sorted(root.glob('*/*.json')):
 m=json.loads(p.read_text(encoding='utf-8'))
 assert m['engine']==p.parent.name and m['engine'] in ('ollama','lightning','basalt') and m['id']==p.stem
 date.fromisoformat(m['releaseDate'])
 assert m['variants']
 for v in m['variants']:
  k=(m['engine'],v['id'])
  assert k not in seen and 0<v['ram']<=4096 and 0<v['vram']<=1024 and 0<len(v['name'])<=120
  seen.add(k)
  if k[0]=='ollama':assert re.fullmatch(r'[a-z0-9][a-z0-9_-]*(?:[.][a-z0-9_-]+)*:[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}',k[1])
  else:
   assert v['files'] and all(re.fullmatch('[0-9a-f]{64}',x['sha256']) for x in v['files'])
 models.append(m)
version=hashlib.sha256(json.dumps(models,sort_keys=True).encode()).hexdigest()[:12]
(root/'index.json').write_text(json.dumps(dict(schemaVersion=1,version=version,models=models),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(len(models),len(seen),version)
