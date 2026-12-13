// Packs generated PNG artwork into existing native regions. No SVG or shape drawing.
const fs=require('fs'),path=require('path'),sharp=require('C:/Users/jesul/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const R=path.resolve(__dirname,'..'),S=8,rows=JSON.parse(fs.readFileSync(path.join(R,'registros/atlas-inspeccion.json'),'utf8'));
const mapping={...JSON.parse(fs.readFileSync(path.join(R,'registros/pack-raster.json'),'utf8')).textures},records=[];
const byte=n=>Math.round(Math.max(0,Math.min(255,n)));
async function glyph(name,w,h,threshold=48){
 const source=path.join(R,'raster/originales-v2',name+'.png');const {data,info}=await sharp(source).removeAlpha().raw().toBuffer({resolveWithObject:true});let l=info.width,t=info.height,r=0,b=0;
 for(let y=0;y<info.height;y++)for(let x=0;x<info.width;x++)if(data[(y*info.width+x)*3]>threshold){l=Math.min(l,x);t=Math.min(t,y);r=Math.max(r,x+1);b=Math.max(b,y+1);}
 if(l<12||t<12||r>=info.width-12||b>=info.height-12)throw Error('Clipped generated input '+name);
 const sprite=await sharp(source).extract({left:l,top:t,width:r-l,height:b-t}).resize(w,h,{fit:'fill'}).removeAlpha().greyscale().raw().toBuffer();
 return {sprite,w,h,source,crop:[l,t,r,b]};
}
async function original(idx){const row=rows[idx],width=row.size[0]*S,height=row.size[1]*S;return {row,width,height,raw:await sharp(row.path).resize(width,height,{kernel:'cubic'}).ensureAlpha().raw().toBuffer()};}
async function save(name,idx,raw,width,height,meta){
 const file='raster-v2-'+name+'.png',out=path.join(R,'recursos',file);await sharp(raw,{raw:{width,height,channels:4}}).png().toFile(out);
 const hash=path.basename(rows[idx].path).split('_')[2];mapping[hash]=file;records.push({name,hash,file,native:rows[idx].path,size:[width,height],...meta});
}
(async()=>{
 // Pencil is an actual graphite tip, not the previous paper-shaped candidate.
 {const n=await original(68),g=await glyph('lapiz',28*S,28*S,96);const sw=g.w,sh=g.h,exterior=new Uint8Array(sw*sh),q=[];function add(k){if(!exterior[k]&&g.sprite[k]<96){exterior[k]=1;q.push(k);}}
 for(let x=0;x<sw;x++){add(x);add((sh-1)*sw+x);}for(let y=0;y<sh;y++){add(y*sw);add(y*sw+sw-1);}for(let i=0;i<q.length;i++){const k=q[i],x=k%sw,y=Math.floor(k/sw);if(x)add(k-1);if(x<sw-1)add(k+1);if(y)add(k-sw);if(y<sh-1)add(k+sw);}
 for(let k=0;k<n.width*n.height;k++)n.raw[k*4]=n.raw[k*4+1]=n.raw[k*4+2]=255;
 for(let y=0;y<sh;y++)for(let x=0;x<sw;x++){const dx=7*S+x,dy=4*S+y,at=(dy*n.width+dx)*4,k=y*sw+x;if(dx>=n.width||dy>=n.height)continue;const v=exterior[k]?255:byte((g.sprite[k]-12)*255/231);n.raw[at]=n.raw[at+1]=n.raw[at+2]=v;}
 await save('lapiz',68,n.raw,n.width,n.height,{source:g.source,crop:g.crop,method:'Raster pencil in original alpha/UV compatibility mask'});}
 // A real single corner, mapped once; the original layout mirrors it four times.
 let corner;
 {const n=await original(43),g=await glyph('esquina',22*S,22*S,16),a=Buffer.alloc(n.width*n.height),raw=Buffer.alloc(n.width*n.height*4);
 for(let k=0;k<n.width*n.height;k++)raw[k*4]=raw[k*4+1]=raw[k*4+2]=90;
 for(let y=0;y<g.h;y++)for(let x=0;x<g.w;x++){const at=((8*S+y)*n.width+8*S+x),v=g.sprite[y*g.w+x];raw[at*4]=raw[at*4+1]=raw[at*4+2]=v;a[at]=raw[at*4+3]=byte((v-12)*8);}
 corner={a,width:n.width,height:n.height};await save('borde-seleccion',43,raw,n.width,n.height,{source:g.source,crop:g.crop,method:'Generated grayscale L corner with matte extracted from black backing'});}
 {const {a,width,height}=corner,shifted=Buffer.alloc(width*height);for(let y=0;y<height-S;y++)for(let x=0;x<width-S;x++)shifted[(y+S)*width+x+S]=a[y*width+x];const mask=await sharp(shifted,{raw:{width,height,channels:1}}).blur(S*.7).greyscale().raw().toBuffer(),raw=Buffer.alloc(width*height*4);for(let k=0;k<mask.length;k++)raw[k*4+3]=mask[k];await save('sombra-seleccion',44,raw,width,height,{method:'Soft shadow derived from new corner matte, not a screen filter'});}
 // Notification uses an existing quarter-circle alpha resource. Keep its UV origin.
 {const n=await original(10),g=await glyph('circulo',30*S,30*S,96),raw=Buffer.alloc(n.width*n.height*4);for(let y=0;y<15*S;y++)for(let x=0;x<15*S;x++)raw[((y+S)*n.width+x+S)*4+3]=byte((g.sprite[y*g.w+x]-12)*255/231);await save('circulo-aviso',10,raw,n.width,n.height,{source:g.source,crop:g.crop,method:'Upper-left quarter of generated disc; alpha-only native resource'});}
 // RL_03 receive lamp, identified by an isolated texture probe (not the plate circle).
 {const n=await original(19),g=await glyph('aviso',24*S,24*S,96),raw=n.raw;
 for(let y=0;y<12*S;y++)for(let x=0;x<12*S;x++){const at=((y+4*S)*n.width+x+4*S)*4,k=y*g.w+x,v=51+byte((g.sprite[k]-12)*255/231)*204/255;raw[at]=raw[at+1]=raw[at+2]=byte(v);}
 await save('aviso-casa',19,raw,n.width,n.height,{source:g.source,crop:g.crop,method:'RL_03 LA4: generated ring luminance; preserve native alpha/UV and center luminance 51 to retain original pink color'});}
 // Small view/zoom corner. Native luminance is retained independently of its new matte.
 {const n=await original(85),g=await glyph('vista',4.5*S,4.5*S,96),raw=n.raw;
 for(let k=0;k<n.width*n.height;k++)raw[k*4]=raw[k*4+1]=raw[k*4+2]=0;
 for(let y=0;y<g.h;y++)for(let x=0;x<g.w;x++){const at=((y+2.5*S)*n.width+x+2.5*S)*4,v=byte((g.sprite[y*g.w+x]-12)*255/231);raw[at]=raw[at+1]=raw[at+2]=v;}
 await save('control-vista',85,raw,n.width,n.height,{source:g.source,crop:g.crop,method:'One full small square in native quarter-grid region; preserve native alpha and the black right/bottom gap'});}
 // Candidate for the rounded control panel's lower-right edge.
 {const n=await original(64),g=await glyph('panel',104*S,62*S,16),raw=Buffer.alloc(n.width*n.height*4);for(let k=0;k<n.width*n.height;k++)raw[k*4]=raw[k*4+1]=raw[k*4+2]=106;
 for(let y=0;y<31*S;y++)for(let x=0;x<52*S;x++){const v=g.sprite[(y+31*S)*g.w+x+52*S],at=(y*n.width+x)*4;raw[at]=raw[at+1]=raw[at+2]=v;raw[at+3]=byte((v-12)*8);}
 await save('panel-vista',64,raw,n.width,n.height,{source:g.source,crop:g.crop,method:'Lower-right quarter of generated capsule; preserves original logical 52x31 region'});}
 delete mapping['AB33C33A971BB049']; // Keep original shadow; generated shadow remains an unused candidate.
 if(mapping['06C2E55646C15308']||mapping['2F39A19E8F4113A4'])throw Error('Game atlas must stay original');
 fs.writeFileSync(path.join(R,'registros/pack-controles-v2.json'),JSON.stringify({resources:records,textures:mapping},null,2));console.log('Control candidates packed: '+records.length);
})().catch(e=>{console.error(e);process.exitCode=1});
