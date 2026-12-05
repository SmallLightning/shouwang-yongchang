(async()=>{
const d=JSON.parse(modelFile.content.replace(/^\uFEFF/,"")); if(Project?.save_path!==modelFile.path)loadModelFile(modelFile);
await new Promise(r=>setTimeout(r,750));if(Project.save_path!==modelFile.path)throw Error("wrong source");
Modes.options.animate.select();const action=Animation.all.find(a=>a.name===(modelFile.path.includes("prev.bbmodel")?"CrossArms":"CrossArmsDressedDraft"));action.select();Timeline.setTime(.5);Animator.preview();unselectAll();
const v=Preview.selected;const vec= (x)=>x.toArray();const result={source:Project.save_path,version:Blockbench.version,clip:Animation.selected?.name,t:Timeline.time,elements:Cube.all.length,texture:Texture.all.map(t=>[t.width,t.height,t.img?.naturalWidth]),shots:{}};
for (const T of [.0833333,.25,.5]) for (const [name,eye,aim] of [['FRONT',[0,21.6,-41],[0,20.0,0]],['THREEQ',[19,26,-34],[0,20.0,0]],['REAR',[0,21,41],[0,20.0,0]],['SIDE',[-42,21,-2],[0,20.0,0]]]){
Timeline.setTime(T);Animator.preview();v.loadAnglePreset({position:eye,target:aim,projection:"perspective"});await new Promise(r=>setTimeout(r,200));
v.render();const c=v.renderer.domElement;const png=c.toDataURL("image/png");
result.shots[name+'_'+Math.round(T*1000)]={time:Timeline.time,eye:vec(v.camera.position),target:vec(v.controls.target),projection:v.camera.projectionMatrix.elements,viewport:[c.width,c.height],png};}
return result})()
