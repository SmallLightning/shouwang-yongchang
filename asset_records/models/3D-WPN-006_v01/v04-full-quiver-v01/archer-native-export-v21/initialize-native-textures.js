(async()=>{
 const d=JSON.parse(modelFile.content.replace(/^\uFEFF/,""));
 if(Project?.save_path!==modelFile.path) loadModelFile(modelFile);
 await new Promise(r=>setTimeout(r,1000));
 return {source:Project?.save_path,formats:Format?.id,expected:d.textures.length,
  textures:Texture.all.map(t=>{
    const canvas=t.getMaterial?.()?.map?.image;
    return {name:t.name,width:t.width,h:t.height,actual:t.img?.naturalWidth,
      error:t.error,raw:t.source?.slice(0,28),dom:t.img?.src?.slice(0,28),
      mat:canvas?[canvas.width,canvas.height,canvas.constructor.name]:null}
  }),inspected:Cube.all.length};
})()
