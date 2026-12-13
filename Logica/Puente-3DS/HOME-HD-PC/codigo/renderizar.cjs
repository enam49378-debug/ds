const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/jesul/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..');
(async()=>{
 const files=fs.readdirSync(path.join(root,'vectores')).filter(n=>n.endsWith('.svg'));
 for(const n of files) await sharp(path.join(root,'vectores',n),{limitInputPixels:false}).png().toFile(path.join(root,'recursos',n.replace(/\.svg$/,'.png')));
 const rows=[];for(const metaName of ['iconos.json','barra.json']){const metaPath=path.join(root,'registros',metaName);if(fs.existsSync(metaPath))rows.push(...JSON.parse(fs.readFileSync(metaPath,'utf8')).resources);}
 for(const row of rows){
  if(![5,8,9,11].includes(row.pica)) continue;
  const out=path.join(root,'recursos',row.id+'.png');const {data,info}=await sharp(out).ensureAlpha().raw().toBuffer({resolveWithObject:true});
  if([8,11].includes(row.pica)) {
   for(let i=0;i<data.length;i+=4){data[i+3]=Math.round(data[i+3]*data[i]/255);data[i]=data[i+1]=data[i+2]=0;}
  } else {
   const ref=await sharp(row.source).ensureAlpha().raw().toBuffer();const colours=new Map();
   for(let i=0;i<ref.length;i+=4)if(ref[i+3]===0){const key=ref[i]+','+ref[i+1]+','+ref[i+2];colours.set(key,(colours.get(key)||0)+1);}
   const chosen=[...colours.entries()].sort((a,b)=>b[1]-a[1])[0];
   if(chosen){const rgb=chosen[0].split(',').map(Number);for(let i=0;i<data.length;i+=4)if(data[i+3]===0){data[i]=rgb[0];data[i+1]=rgb[1];data[i+2]=rgb[2];}}
  }
  if(row.id.startsWith('barra-nativa-') && row.pica===5){
   const alpha=await sharp(data,{raw:{width:info.width,height:info.height,channels:4}}).extractChannel(3).blur(6).raw().toBuffer();
   for(let j=0;j<alpha.length;j++)data[j*4+3]=alpha[j];
  }
  await sharp(data,{raw:{width:info.width,height:info.height,channels:4}}).png().toFile(out);
 }
 console.log('Renderizados desde SVG: '+files.length);
 const old='F:/Seagate/3ds/HOME-HD/originales/original';
 const names=['launcher_LZ/LncIcon_11','launcher_LZ/LncIconBtnShdwLT_00','launcher_LZ/LncCsr_41','common_LZ/LncApltPictFrd_00','common_LZ/LncApltPictWeb_00','launcher_LZ/PictCapture_05','hud_LZ/HudBatBase_01','common_LZ/LncApltPictNews_00'];
 let cells=[];
 for(let i=0;i<names.length;i++){
  const input=path.join(old,names[i]+'.png');const meta=await sharp(input).metadata();
  const b=await sharp(input).resize(Math.min(meta.width*6,230),Math.min(meta.height*6,500),{fit:'inside',kernel:'nearest'}).png().toBuffer();
  cells.push({input:b,left:10+i*245,top:40});
 }
 await sharp({create:{width:names.length*245,height:570,channels:4,background:'#a7b7c0'}}).composite(cells).png().toFile(path.join(root,'comparaciones','referencias-ui.png'));
})().catch(e=>{console.error(e);process.exitCode=1});
