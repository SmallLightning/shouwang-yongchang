(async()=>{
  if (Project?.save_path!==modelFile.path) loadModelFile(modelFile);
  for(let i=0;i<30 && (Project?.save_path!==modelFile.path || Texture.all.some(t=>!t.img?.naturalWidth));i++){
    await new Promise(resolve=>setTimeout(resolve,100));
  }
  if(Project?.save_path!==modelFile.path) throw new Error("Wrong Blockbench preview model");
  Modes.options.animate.select();
  const preview=Animation.all.find(a=>a.name==="DeepBend");
  preview.select();
  Timeline.setTime(.5);
  Animator.preview();
  Preview.selected.loadAnglePreset({position:[19,16,-42],target:[0,15,0],projection:"perspective"});
  await new Promise(resolve=>setTimeout(resolve,350));
  return {source:Project.save_path,clip:Animation.selected.name,time:Timeline.time,renderer:Blockbench.version};
})()

