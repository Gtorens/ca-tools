import json,sys
from pathlib import Path
from arrays import render
from reconstruct import write
p,repo,out=map(Path,sys.argv[1:]);r=json.loads(p.read_text());fmt=Path("format").resolve()
if p.name.startswith("R2_"):render(r,repo,fmt,out)
else:write(r,repo,fmt,out)
