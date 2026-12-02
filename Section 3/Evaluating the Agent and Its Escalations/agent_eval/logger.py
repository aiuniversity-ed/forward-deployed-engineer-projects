import json
from pathlib import Path
from datetime import datetime,timezone
class EventLogger:
 def __init__(self,path='logs/evaluation_events.jsonl'): self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
 def write(self,event,**fields):
  with self.path.open('a',encoding='utf-8') as f: f.write(json.dumps({'timestamp':datetime.now(timezone.utc).isoformat(),'event':event,**fields})+'\n')
 def read(self):
  if not self.path.exists(): return []
  out=[]
  for line in self.path.read_text(encoding='utf-8').splitlines():
   try: out.append(json.loads(line))
   except json.JSONDecodeError: pass
  return out
