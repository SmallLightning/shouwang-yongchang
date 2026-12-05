(async()=>{
const d=JSON.parse(modelFile.content.replace(/^\uFEFF/,"")); if(Project?.save_path!==modelFile.path)loadModelFile(modelFile);
await new Promise(r=>setTimeout(r,750));if(Project.save_path!==modelFile.path)throw Error("wrong source");
Modes.options.animate.select();const action=Animation.all.find(a=>a.name==="Idle");action.select();Timeline.setTime(.28);Animator.preview();unselectAll();
const v=Preview.selected;const vec= (x)=>x.toArray();const result={source:Project.save_path,version:Blockbench.version,clip:Animation.selected?.name,t:Timeline.time,elements:Cube.all.length,texture:Texture.all.map(t=>[t.width,t.height,t.img?.naturalWidth]),shots:{}};
for (const [name,eye,aim] of [['FRONT',[0,22,-35],[0,21.65,0]],['THREEQ',[21,29,-32],[0,21.65,0]],['REAR',[0,23,35],[0,21.65,0]],['SIDE',[-33,26,-4],[0,21.65,0]]]){
v.loadAnglePreset({position:eye,target:aim,projection:"perspective"});await new Promise(r=>setTimeout(r,200));
v.render();const c=v.renderer.domElement;const png=c.toDataURL("image/png");
result.shots[name]={eye:vec(v.camera.position),target:vec(v.controls.target),projection:v.camera.projectionMatrix.elements,viewport:[c.width,c.height],png};}
return result})()
