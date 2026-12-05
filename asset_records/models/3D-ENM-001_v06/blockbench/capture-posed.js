(async()=>{
if(Project?.save_path!==modelFile.path)loadModelFile(modelFile);
await new Promise(r=>setTimeout(r,720));
if(Project.save_path!==modelFile.path)throw Error("wrong source");
Modes.options.animate.select();
const idle=Animation.all.find(a=>a.name==="Idle"); idle.select(); Timeline.setTime(.28); Animator.preview(); unselectAll();
const v=Preview.selected;
const result={source:Project.save_path,version:Blockbench.version,clip:Animation.selected?.name,t:Timeline.time,
elements:Cube.all.length,aperture:[],shots:{}};
const angles=[
['FRONT',[0,19,-23],[0,18,0]],['THREEQ',[15,23,-19],[0,18,0]],['SIDE',[-20,21,-5],[0,18,0]],
['REAR',[9,24,22],[0,18,0]],['APERTURE',[7.8,9.5,-7.0],[4.95,16.45,-.15]]];
for (const [name,eye,aim] of angles) {
 v.loadAnglePreset({position:eye,target:aim,projection:"perspective"});
 await new Promise(r=>setTimeout(r,200));
 if(name==="APERTURE"){
   const ring=Cube.all.filter(c=>/^cuff (front|rear|outer|inner) turnback R$/.test(c.name));
   const visible=ring.length?ring:Cube.all.filter(c=>c.name==="wide folded front R");
   if(visible.length!==4&&visible.length!==1)throw Error("aperture selection");
   result.aperture=visible.map(c=>c.name);
   for(const element of Cube.all){
       if(!element.mesh)throw Error("missing preview mesh");
       element.mesh.visible=visible.includes(element);
   }
 }
 v.renderer.setPixelRatio(1);v.renderer.setSize(1335,993,false);
 v.camera.aspect=1335/993;v.camera.updateProjectionMatrix();v.render();
 const canvas=v.renderer.domElement;
 result.shots[name]={eye:v.camera.position.toArray(),target:v.controls.target.toArray(),
 projection:v.camera.projectionMatrix.elements,viewport:[canvas.width,canvas.height],png:canvas.toDataURL("image/png")};
}
return result;
})()
