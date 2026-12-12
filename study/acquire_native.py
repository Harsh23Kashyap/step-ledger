"""Acquire immutable public references privately; no tokens or notebook execution."""
import hashlib,json,subprocess,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCES=[('upstream','https://gitlab.com/fsichetti/hocgv.git','56d8cf8ac14e27cd10a1621692bdfa8be9c4d878'),('indirect','https://github.com/fsichetti/Indirect_Predicates.git','25f5e6d7930f10f404d0720f3cb4939e22beb9a2')]
for folder,url,pin in SOURCES:
 target=ROOT/'sources'/folder
 if not target.exists():subprocess.run(['git','clone',url,str(target)],check=True)
 subprocess.run(['git','-C',str(target),'checkout','--detach',pin],check=True)
 assert subprocess.check_output(['git','-C',str(target),'rev-parse','HEAD'],text=True).strip()==pin
archive=ROOT/'sources/reference-meshes.zip';oid='c2304adb00d11db741e4f539b90231bee2ed88bd669439fe96e7f0dc39141dcb';size=785363741
if not archive.exists():
 body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':size}]}).encode()
 request=urllib.request.Request('https://gitlab.com/fsichetti/hocgv.git/info/lfs/objects/batch',data=body,headers={'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'})
 with urllib.request.urlopen(request,timeout=60) as response:metadata=json.load(response)
 item=metadata['objects'][0];assert 'error' not in item,item.get('error')
 action=item['actions']['download'];request=urllib.request.Request(action['href'],headers=action.get('header',{}))
 with urllib.request.urlopen(request,timeout=120) as response,archive.open('xb') as out:
  while chunk:=response.read(4*1024*1024):out.write(chunk)
digest=hashlib.sha256()
with archive.open('rb') as stream:
 while chunk:=stream.read(4*1024*1024):digest.update(chunk)
assert archive.stat().st_size==size and digest.hexdigest()==oid
(ROOT/'sources/hdf-inventory.json').write_bytes((ROOT/'inputs/source-file-inventory.json').read_bytes())
print('Pinned code/dependency and complete source archive hash verified')
