from library import *
import argparse, urllib.request, subprocess
def call(n,**kw):
 q=dict(jsonrpc='2.0',id=1,method='tools/call',params=dict(name=n,arguments=kw));r=json.loads(urllib.request.urlopen(urllib.request.Request(os.environ.get('YONGCHANG_BLOCKBENCH_MCP_URL', 'http://127.0.0.1:3939/mcp'),data=json.dumps(q).encode(),headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}),timeout=60).read())['result'];need=r.get('isError');assert not need,r;return r['content'][0]
def out(k):
 q=P/'assembled'/k;call('open_file',path=str(q/'model.bbmodel'));assert not json.loads(call('validate_model')['text'])['errors']
 call('export_model',codec='gltf',path=str(q/'parts.gltf'),overwrite=True)
 subprocess.run([sys.executable,P/'tools/pack_glb.py',q/'parts.gltf',q/'character.glb'],check=True)
def previews(k):
 q=P/'assembled'/k;call('open_file',path=str(q/'model.bbmodel'));d=P/'previews/blockbench';d.mkdir(parents=True,exist_ok=True)
 for a in ['rest','Idle','Walk','RaiseHand','BendKnee','TurnHead','CrossArms','DeepBend']:
  kw={} if a=='rest' else dict(animation=a,time=.5)
  r=call('capture_preview',views=['north','west','south','iso_ne'] if a=='rest' else ['north','iso_ne'],width=220,height=270,background='#eee9df',**kw);(d/(k+'-'+a+'.png')).write_bytes(base64.b64decode(r['data']))
if __name__=='__main__':
 parser = argparse.ArgumentParser(description='Export an assembled model through local Blockbench MCP.')
 parser.add_argument('name')
 parser.add_argument('--previews', action='store_true')
 args = parser.parse_args()
 out(args.name)
 if args.previews: previews(args.name)
