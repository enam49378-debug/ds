const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/jesul/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..');
(async()=>{
 const rows=JSON.parse(fs.readFileSync(path.join(root,'recursos-HD.json'),'utf8'));
 const out=path.join(root,'paquete','0004003000008F02');fs.mkdirSync(out,{recursive:true});
 for(const row of rows){
  const src=path.join(root,'vectores',row.id+'.svg');const dst=path.join(out,row.id+'.png');
  await sharp(src,{limitInputPixels:false}).png().toFile(dst);
  const info=await sharp(dst).metadata();
  if(info.width!==row.size[0]*4 || info.height!==row.size[1]*4)throw Error('Unexpected dimensions: '+row.id);
 }
 console.log('Rendered '+rows.length+' SVG originals to 4x RGBA replacement PNGs');
})().catch(e=>{console.error(e);process.exitCode=1});
