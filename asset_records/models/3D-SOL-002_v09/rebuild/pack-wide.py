"""Pack a BB 5.2.2 native GLB with the project's R1 tool."""
from pathlib import Path
import sys,struct,base64,json,hashlib,subprocess
repo,work=map(Path,sys.argv[1:]);assert work.resolve().drive.upper()=='D:'
native=work/'native/character.glb';raw=native.read_bytes()
ln=struct.unpack_from('<I',raw,12)[0];m=json.loads(raw[20:20+ln]);blob=raw[28+ln:]
meta=json.loads((work/'native/EXPORT.json').read_bytes())
sha=lambda s:hashlib.sha256(s).hexdigest()
assert meta['version']=='5.2.2' and meta['source_sha256']==sha((work/'assembly/model.bbmodel').read_bytes()) and sha(raw)==meta['glb_sha256']
src=m['images'][0];v=m['bufferViews'][src['bufferView']];offset=v.get('byteOffset',0)
m['images'][0]={'uri':'data:image/png;base64,'+base64.b64encode(blob[offset:offset+v['byteLength']]).decode()}
m['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(blob[:m['buffers'][0]['byteLength']]).decode()
cache=work/'native/decoded.gltf';cache.write_text(json.dumps(m),encoding='utf8')
subprocess.run([sys.executable,str(repo/'asset_records/standards/ASSET-BASE-001-R1/tools/pack_glb.py'),str(cache),str(work/'assembly/character.glb')],check=True)

