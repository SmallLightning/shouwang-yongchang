(async()=>{
const d=JSON.parse(modelFile.content.replace(/^\uFEFF/,"")); if(Project?.save_path!==modelFile.path)loadModelFile(modelFile);
await new Promise(r=>setTimeout(r,750));if(Project.save_path!==modelFile.path)throw Error("wrong source");
Modes.options.animate.select();const action=Animation.all.find(a=>a.name==="Idle");action.select();Timeline.setTime(.28);Animator.preview();unselectAll();
const v=Preview.selected;const vec= (x)=>x.toArray();const result={source:Project.save_path,version:Blockbench.version,clip:Animation.selected?.name,t:Timeline.time,elements:Cube.all.length,texture:Texture.all.map(t=>[t.width,t.height,t.img?.naturalWidth]),shots:{}};
for (const [name,eye,aim] of [['FRONT',[0,21.4,-18],[0,19.5,0]],['THREEQ',[10,22,-16],[0,19.5,0]],['REAR',[0,21.5,18],[0,19.5,0]],['SIDE',[-16,21.4,-5],[0,19.5,0]],['HIGH',[8,30,-15],[0,19.5,0]]]){
v.loadAnglePreset({position:eye,target:aim,projection:"perspective"});await new Promise(r=>setTimeout(r,200));
v.renderer.setPixelRatio(1);v.renderer.setSize(1335,993,false);v.camera.aspect=1335/993;v.camera.updateProjectionMatrix();v.render();const c=v.renderer.domElement;const png=c.toDataURL("image/png");
result.shots[name]={eye:vec(v.camera.position),target:vec(v.controls.target),projection:v.camera.projectionMatrix.elements,viewport:[c.width,c.height],png};}
return result})()
