(()=>{
 const groups=Group.all.filter(x=>["Chest","HandL","V03 cross-body hemp","Five-arrow quiver","C4 bow"].includes(x.name));
 const cubes=Cube.all.filter(x=>x.parent.name==="V03 cross-body hemp"||x.name==="cross linen collar"||x.name==="short linen collar");
 const meshes=Mesh.all;
 Canvas.scene.updateMatrixWorld(true);
 const positions=Object.fromEntries([...cubes,...meshes].map(o=>{
   const m=o.mesh;
   m.updateWorldMatrix(true,false);
   const g=m.geometry,a=g.attributes.position, u=g.attributes.uv, b=m.matrixWorld.elements;
   const p=Array.from({length:a.count},(_,i)=>{
      const [x,y,z]=[a.getX(i),a.getY(i),a.getZ(i)];
      return [b[0]*x+b[4]*y+b[8]*z+b[12],b[1]*x+b[5]*y+b[9]*z+b[13],b[2]*x+b[6]*y+b[10]*z+b[14]];
   });
   return [o.name,{positions:p,uv:Array.from(u.array),index:Array.from(g.index?.array??[]),
           materialGroups:g.groups,parent:o.parent.name,grandParent:o.parent.parent?.name,
           textures:[...new Set(Object.values(o.faces).map(f=>f.getTexture()?.name))]}];
 }));
 return {project:Project.save_path,version:Blockbench.version,positions,groups:groups.map(g=>[g.name,g.parent?.name]),
         textures:Texture.all.map(t=>[t.name,t.img?.naturalWidth,t.img?.naturalHeight]),
         animations:Animation.all.map(a=>[a.name,a.length])};
})()