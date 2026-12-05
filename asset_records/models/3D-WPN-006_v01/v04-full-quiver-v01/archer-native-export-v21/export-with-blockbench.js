(async()=>{
  const input=JSON.parse(modelFile.content.replace(/^\uFEFF/,""));
  const supplied=input.textures.length;
  if (Project?.save_path!==modelFile.path) loadModelFile(modelFile);
  for(let attempt=0;attempt<38;attempt++){
    if (Project?.save_path===modelFile.path && Texture.all.length===supplied && Texture.all.every(t=>t.img?.naturalWidth)) break;
    await new Promise(resolve=>setTimeout(resolve,100));
  }
  if (Project?.save_path!==modelFile.path) throw new Error("Opened source path differs from the requested endpoint");
  for (const t of Texture.all) t.getMaterial?.();
  const atlas=Texture.all.map(t=>({name:t.name,width:t.width,height:t.height,naturalWidth:t.img?.naturalWidth}));
  if(atlas.length!==supplied || atlas.some(t=>t.naturalWidth!==t.width || !t.naturalWidth)) {
    throw new Error("The project textures were not decoded at their declared widths");
  }
  await new Promise(resolve=>setTimeout(resolve,500));
  const options={encoding:"binary",scale:16,embed_textures:true,armature:false,merge_armature:false,animations:true};
  const data=new Uint8Array(await Codecs.gltf.compile(options));
  let raw="";
  for(let i=0;i<data.length;i+=16384) raw+=String.fromCharCode(...data.subarray(i,i+16384));
  return {version:Blockbench.version,source:Project.save_path,format:Format.id,
    cubes:Cube.all.length,meshes:Mesh.all.length,groups:Group.all.length,
    animation:Animation.all.map(a=>({name:a.name,length:a.length})),
    atlas,options,bytes:data.length,glb:btoa(raw)};
})()

