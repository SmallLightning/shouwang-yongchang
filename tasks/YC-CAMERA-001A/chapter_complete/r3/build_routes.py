"""Use surveyed YC-012A polyline vertices, including both travel directions."""
import heapq,re,json,math
from collections import defaultdict
from pathlib import Path
r=Path(__file__).resolve().parent
s=(r.parents[2]/'YC-012A'/'paths.lua').read_text()
graph=defaultdict(dict)
for seq in re.findall(r'=\{((?:\{[-.\d]+,[-.\d]+\},?)+)\}',s):
 pts=[tuple(map(float,p)) for p in re.findall(r'\{([-.\d]+),([-.\d]+)\}',seq)]
 for a,b in zip(pts,pts[1:]):
  graph[a][b]=graph[b][a]=math.dist(a,b)
stops={'grain_cart':(96.19194,79.45014),'bridge_watch':(77.24727,70.05123),'riverside_council':(91.05191,52.13456),'night_watch':(95.45765,48.75683),'assembly':(99.86339,44.79167)}
stops.update(grain_receiving=(97.3668,90.7582), watch_relay=(84.14959,61.0929))
def lua(t):return '{'+','.join(str(v) for v in t)+'}'
out=['return {']
for id,p in stops.items():
 assert p in graph
 best={p:0};to={};queue=[(0,p)]
 while queue:
  d,v=heapq.heappop(queue)
  if d!=best[v]:continue
  for n,w in graph[v].items():
   if d+w<best.get(n,float('inf')):best[n]=d+w;to[n]=v;heapq.heappush(queue,(d+w,n))
 # Only one pointer per vertex; dynamic steering uses the selected chain.
 out.append(id+'={point='+lua(p)+',vertices={')
 keys=list(sorted(best));index={v:i+1 for i,v in enumerate(keys)}
 for v in keys:out.append(lua([*v,round(best[v],4),index[to[v]] if v in to else 0])+',')
 out.append('}},')
(r/'RendezvousRoutes.lua').write_text('\n'.join(out+['}']),encoding='ascii')
print(len(graph),'graph vertices')