// Image generation provides all artwork. This file only packs PNGs into the
// existing native texture dimensions/channels/UV regions; it draws no geometry.
const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/jesul/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const R=path.resolve(__dirname,'..'),out=path.join(R,'raster','texturas');
const rows=JSON.parse(fs.readFileSync(path.join(R,'registros','atlas-inspeccion.json'),'utf8'));
const items=[['ajustes',42,3,4,27,22,false],['amigos',50,18,6,28,26,true],['notificaciones',51,18,5,28,27,true],['internet',55,18,4,28,29,true],['notas',68,7,4,28,28,false],['miiverse',53,16,3,32,30,true]];
const S=8;
(async()=>{
 const resources=[],textures={};
 for(const [name,idx,x,y,w,h,half] of items){
  const source=path.join(R,'raster','originales',name+'.png');
  const input=await sharp(source).removeAlpha().raw().toBuffer({resolveWithObject:true});
  let l=input.info.width,t=input.info.height,r=0,b=0;
  for(let yy=0;yy<input.info.height;yy++)for(let xx=0;xx<input.info.width;xx++){
   const at=(yy*input.info.width+xx)*3;
   if(input.data[at]>96){l=Math.min(l,xx);r=Math.max(r,xx+1);t=Math.min(t,yy);b=Math.max(b,yy+1);}
  }
  if(l<32||t<32||r>input.info.width-32||b>input.info.height-32)throw Error('Generated picture clipped: '+name);
  const sprite=await sharp(source).extract({left:l,top:t,width:r-l,height:b-t}).resize(w*S,h*S,{fit:'fill'}).removeAlpha().greyscale().raw().toBuffer();
  const sw=w*S,sh=h*S,exterior=new Uint8Array(sw*sh),queue=new Int32Array(sw*sh);let start=0,end=0;
  function add(k){if(!exterior[k]&&sprite[k]<96){exterior[k]=1;queue[end++]=k;}}
  for(let xx=0;xx<sw;xx++){add(xx);add((sh-1)*sw+xx);}for(let yy=0;yy<sh;yy++){add(yy*sw);add(yy*sw+sw-1);}
  while(start<end){const k=queue[start++],xx=k%sw,yy=Math.floor(k/sw);if(xx)add(k-1);if(xx<sw-1)add(k+1);if(yy)add(k-sw);if(yy<sh-1)add(k+sw);}
  const native=rows[idx];const width=native.size[0]*S,height=native.size[1]*S;
  const alpha=await sharp(native.path).extractChannel(3).resize(width,height,{kernel:'cubic'}).raw().toBuffer();
  const data=Buffer.alloc(width*height*4);
  for(let k=0;k<width*height;k++){data[k*4]=data[k*4+1]=data[k*4+2]=255;data[k*4+3]=name==='ajustes'?0:alpha[k];}
  for(let yy=0;yy<sh;yy++)for(let xx=0;xx<sw;xx++){
   const dx=x*S+xx,dy=y*S+yy;if(dx>=width||dy>=height)continue;
   const k=yy*sw+xx,at=(dy*width+dx)*4;const lum=Math.round(Math.max(0,Math.min(255,(sprite[k]-12)*255/231)));
   if(name==='ajustes'){data[at]=data[at+1]=data[at+2]=0;data[at+3]=lum;}
   else data[at]=data[at+1]=data[at+2]=exterior[k]?255:lum;
  }
  const file='raster-'+name+'.png';await sharp(data,{raw:{width,height,channels:4}}).png().toFile(path.join(out,file));
  fs.copyFileSync(path.join(out,file),path.join(R,'recursos',file));
  const hash=path.basename(native.path).split('_')[2];textures[hash]=file;
  resources.push({name,source,output:path.join(out,file),hash,native:native.path,size:[width,height],content_crop:[l,t,r,b],native_uv:[x,y,w,h],mirrored_half:half,method:name==='ajustes'?'Generated raster luminance to A4 alpha; RGB zero':'Generated raster luminance; original alpha/UV compatibility mask retained, exterior RGB white'});
 }
 fs.writeFileSync(path.join(R,'raster','manifest.json'),JSON.stringify({artwork:'Built-in image_gen; no SVG drawings',scale:S,resources,textures},null,2));
 const font=JSON.parse(fs.readFileSync(path.join(R,'registros','fuentes.json'),'utf8'));
 const ui=JSON.parse(fs.readFileSync(path.join(R,'registros','iconos.json'),'utf8')),aliases=JSON.parse(fs.readFileSync(path.join(R,'registros','aliases.json'),'utf8'));
 const symbols=/CloseIcon_00|PictHome|LncApltPictHome_00|PictBtnL_02|PictBtnR_02|PictBtnY|LncBack/;
 const compatibility={};for(const row of ui.resources)if(row.variant==='PS5'&&symbols.test(row.id))compatibility[row.hash]=row.id+'.png';
 for(const row of aliases.resources)if(row.source.startsWith('ui-PS5-')&&symbols.test(row.source))compatibility[row.hash]=row.id;

 fs.writeFileSync(path.join(R,'registros','pack-raster.json'),JSON.stringify({resources,textures:{...font.textures,...compatibility,...textures}},null,2));
 console.log('Raster textures ready: '+resources.length+'; catalog atlases excluded.');
})().catch(e=>{console.error(e);process.exitCode=1;});
