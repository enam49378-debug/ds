const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/jesul/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root='F:/Seagate/3ds/HOME-HD/etapa2';
(async()=>{
 const rows=JSON.parse(fs.readFileSync(root+'/recursos.json','utf8')).resources;
 let next=0,done=0;
 async function worker(){while(next<rows.length){const row=rows[next++];const out=root+'/paquete/'+row.id+'.png';await sharp(root+'/vectores/'+row.id+'.svg',{limitInputPixels:false}).png().toFile(out);const info=await sharp(out).metadata();if(info.width!==row.size[0]*4||info.height!==row.size[1]*4)throw Error(row.id);if(++done%100===0)console.log('Rendered',done,'/',rows.length)}}
 await Promise.all(Array.from({length:4},worker));console.log('Rendered',done);
})().catch(e=>{console.error(e);process.exitCode=1});
