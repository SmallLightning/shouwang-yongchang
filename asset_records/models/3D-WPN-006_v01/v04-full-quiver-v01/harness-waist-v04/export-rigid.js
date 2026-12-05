(async()=>{
 const options={encoding:"binary",scale:16,embed_textures:true,armature:false,merge_armature:false,animations:true};
 const data=await Codecs.gltf.compile(options);
 const bytes=new Uint8Array(data);
 let text="";
 for(let i=0;i<bytes.length;i+=16384) text+=String.fromCharCode(...bytes.subarray(i,i+16384));
 return {version:Blockbench.version,source:Project.save_path,options,bytes:bytes.length,glb:btoa(text)};
})()