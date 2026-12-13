const fs=require('fs'),path=require('path'),sharp=require('C:/Users/jesul/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const R=path.resolve(__dirname,'..'),P=path.resolve(R,'..'),S=8,rows=JSON.parse(fs.readFileSync(path.join(R,'registros/atlas-inspeccion.json'))),base=JSON.parse(fs.readFileSync(path.join(P,'HOME/datos/mods/0004003000008F02/textures/pack.json'))),mapping={...base.textures},records=[];
const clamp=v=>Math.round(Math.max(0,Math.min(255,v)));
async function sprite(name,w,h){const src=path.join(R,'raster/originales-v4',name+'.png'),{data,info}=await sharp(src).removeAlpha().raw().toBuffer({resolveWithObject:true});let l=info.width,t=info.height,r=0,b=0;for(let y=0;y<info.height;y++)for(let x=0;x<info.width;x++)if(Math.max(...data.subarray((y*info.width+x)*3,(y*info.width+x)*3+3))>60){l=Math.min(l,x);t=Math.min(t,y);r=Math.max(r,x+1);b=Math.max(b,y+1)}if(l<20||t<20||r>info.width-20||b>info.height-20)throw Error('Clipped input');return sharp(src).extract({left:l,top:t,width:r-l,height:b-t}).resize(w*S,h*S,{fit:'fill'}).removeAlpha().greyscale().raw().toBuffer()}
async function save(idx,name,raw){const row=rows[idx],w=row.size[0]*S,h=row.size[1]*S,file='raster-v4-'+name+'.png',hash=path.basename(row.path).split('_')[2];await sharp(raw,{raw:{width:w,height:h,channels:4}}).png().toFile(path.join(R,'recursos',file));mapping[hash]=file;records.push({name,hash,file,native:row.path,size:[w,h]})}
(async()=>{
// LA4 footprint: dark sole with a thin white outline, as in native HUD.
{const i=30,w=16*S,h=32*S,g=await sprite('pisada',7,16),mask=Buffer.alloc(w*h),raw=Buffer.alloc(w*h*4);for(let y=0;y<16*S;y++)for(let x=0;x<7*S;x++)mask[((8*S+y)*w+8*S+x)]=clamp((g[y*7*S+x]-12)*255/231);for(let y=0;y<h;y++)for(let x=0;x<w;x++){let a=0;for(let dy=-S;dy<=S;dy++)for(let dx=-S;dx<=S;dx++){if(dx*dx+dy*dy>S*S)continue;const xx=x+dx,yy=y+dy;if(xx>=0&&xx<w&&yy>=0&&yy<h)a=Math.max(a,mask[yy*w+xx]);}const k=y*w+x,lum=a?255*mask[k]/a:0;raw[k*4]=raw[k*4+1]=raw[k*4+2]=clamp(lum);raw[k*4+3]=a}await save(i,'pisadas',raw)}
// Coin is a left half; HOME mirrors it about x=16.
{const i=21,w=16*S,h=32*S,g=await sprite('moneda',20,20),raw=Buffer.alloc(w*h*4);for(let y=0;y<20*S;y++)for(let x=0;x<10*S;x++){const v=g[y*20*S+x],k=((6*S+y)*w+6*S+x)*4;raw[k]=raw[k+1]=raw[k+2]=clamp((v-85)*255/160);raw[k+3]=clamp(v*6)}await save(i,'monedas',raw)}
// Arrow texture is the upper half only; the layout mirrors its lower half.
{const i=34,w=16*S,h=8*S,g=await sprite('flecha',14,14),raw=Buffer.alloc(w*h*4);for(let y=0;y<7*S;y++)for(let x=0;x<14*S;x++){const k=((S+y)*w+S+x)*4;raw[k]=raw[k+1]=raw[k+2]=255;raw[k+3]=clamp((g[y*14*S+x]-12)*255/231)}await save(i,'flechas',raw)}
// Native circle matte occupies an upper-left quarter of a 62x78 ellipse.
{const i=54,w=32*S,h=64*S,g=await sprite('circulo',62,78),raw=Buffer.alloc(w*h*4);for(let y=0;y<39*S;y++)for(let x=0;x<31*S;x++){const k=((25*S+y)*w+S+x)*4,v=g[y*62*S+x];raw[k+3]=clamp(v*10)}await save(i,'circulo-lateral',raw)}
// Separate native L8 colour layer: smooth authored shading, still theme-tinted.
{const i=25,w=16*S,h=32*S,g=await sprite('circulo',32,32),raw=Buffer.alloc(w*h*4);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const k=(y*w+x)*4,v=g[y*32*S+x];raw[k]=raw[k+1]=raw[k+2]=clamp(v);raw[k+3]=255}await save(i,'brillo-lateral',raw)}
if(mapping['06C2E55646C15308']||mapping['2F39A19E8F4113A4'])throw Error('Game atlas changed');
fs.writeFileSync(path.join(R,'registros/pack-hud-v4.json'),JSON.stringify({name:'HOME raster HUD y laterales v4',options:base.options,textures:mapping,resources:records,base:base.name},null,2));console.log(JSON.stringify(records));
})().catch(e=>{console.error(e);process.exitCode=1});

