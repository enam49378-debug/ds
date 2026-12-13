"""Reconstruct closed vector boundaries from coverage samples, without scaling a bitmap.
Coordinates remain in the original pixel space; the SVG renderer supplies new edges.
"""
import numpy as np, cv2
from collections import defaultdict

def loops(a,level=.5):
 a=np.pad(np.asarray(a,dtype=float),1)
 edges=defaultdict(list);coords={}
 cases={1:[(3,0)],2:[(0,1)],3:[(3,1)],4:[(1,2)],6:[(0,2)],7:[(3,2)],8:[(2,3)],9:[(2,0)],11:[(2,1)],12:[(1,3)],13:[(1,0)],14:[(0,3)]}
 for y,x in np.argwhere((a[:-1,:-1]>=level)|(a[:-1,1:]>=level)|(a[1:,1:]>=level)|(a[1:,:-1]>=level)):
  vals=[a[y,x],a[y,x+1],a[y+1,x+1],a[y+1,x]];case=sum((v>=level)<<i for i,v in enumerate(vals))
  if case in (0,15):continue
  pairs=cases.get(case)
  if pairs is None:
   high=sum(vals)/4>=level
   pairs=([(3,2),(0,1)] if high else [(3,0),(1,2)]) if case==5 else ([(3,0),(1,2)] if high else [(3,2),(0,1)])
  pts=[(x-.5,y-.5),(x+.5,y-.5),(x+.5,y+.5),(x-.5,y+.5)]
  def point(i):
   j=(i+1)%4;t=(level-vals[i])/(vals[j]-vals[i]);key=[('h',int(x),int(y)),('v',int(x+1),int(y)),('h',int(x),int(y+1)),('v',int(x),int(y))][i];coords[key]=tuple(pts[i][k]+t*(pts[j][k]-pts[i][k]) for k in (0,1));return key
  for e,f in pairs:
   p,q=point(e),point(f)
   if p!=q:edges[p].append(q);edges[q].append(p)
 result=[]
 while edges:
  start=next(iter(edges));p=start;out=[p]
  while True:
   q=edges[p].pop()
   if not edges[p]:del edges[p]
   edges[q].remove(p)
   if not edges[q]:del edges[q]
   if q==start:break
   out.append(q);p=q
  if len(out)>=3:
   values=np.array([coords[v] for v in out],dtype=float);values=values[np.r_[True,np.linalg.norm(np.diff(values,axis=0),axis=1)>1e-8]]
   if len(values)>=3:result.append(values)
 return result

def vector_path(a,level=.5,smooth=.45,eps=.075):
 parts=[]
 def pt(p):return f'{p[0]:.4f},{p[1]:.4f}'
 for curve in loops(a,level):
  curve=cv2.approxPolyDP(curve.astype(np.float32),eps,True).reshape(-1,2).astype(float)
  if len(curve)<3:continue
  n=len(curve);points=[]
  for i,p in enumerate(curve):
   v=curve[(i-1)%n]-p;w=curve[(i+1)%n]-p;lv=np.linalg.norm(v);lw=np.linalg.norm(w)
   angle=np.degrees(np.arccos(np.clip(np.dot(v,w)/max(1e-9,lv*lw),-1,1)))
   radius=min(smooth,lv*.42,lw*.42) if angle>108 else 0
   points.append((p+v*radius/max(lv,1e-9),p,p+w*radius/max(lw,1e-9),radius))
  d=['M'+pt(points[0][0])]
  for i,(p,c,q,r) in enumerate(points):
   if i:d.append('L'+pt(p))
   d.append(('Q'+pt(c)+' '+pt(q)) if r else 'L'+pt(c))
  parts.append(' '.join(d)+' Z')
 return ' '.join(parts)

def coverage_svg(a,level=.48,color='black'):
 p=vector_path(a,level)
 return f'<path fill="{color}" fill-rule="evenodd" d="{p}"/>' if p else ''

def _fit_cubic(points,error=.24):
 points=np.asarray(points,dtype=float)
 def unit(v):return v/max(np.linalg.norm(v),1e-10)
 def recurse(p,t1,t2,depth=0):
  if len(p)==2:
   dist=np.linalg.norm(p[-1]-p[0])/3;return [(p[0],p[0]+t1*dist,p[-1]+t2*dist,p[-1])]
  chord=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=chord/max(chord[-1],1e-9);v=1-u
  b0=v**3;b1=3*u*v*v;b2=3*u*u*v;b3=u**3
  base=(b0+b1)[:,None]*p[0]+(b2+b3)[:,None]*p[-1]
  aa=np.stack([b1[:,None]*t1,b2[:,None]*t2],axis=-1).reshape(-1,2);bb=(p-base).reshape(-1)
  coeff=np.linalg.lstsq(aa,bb,rcond=None)[0];length=chord[-1]
  if min(coeff)<length*1e-5 or max(coeff)>length*2:coeff[:]=np.linalg.norm(p[-1]-p[0])/3
  c1=p[0]+t1*coeff[0];c2=p[-1]+t2*coeff[1]
  fitted=b0[:,None]*p[0]+b1[:,None]*c1+b2[:,None]*c2+b3[:,None]*p[-1]
  delta=np.linalg.norm(fitted-p,axis=1);split=int(np.argmax(delta))
  if delta[split]<=error or depth>18:return [(p[0],c1,c2,p[-1])]
  split=max(1,min(len(p)-2,split));t=unit(p[split-1]-p[split+1])
  return recurse(p[:split+1],t1,t,depth+1)+recurse(p[split:],-t,t2,depth+1)
 return recurse(points,unit(points[min(2,len(points)-1)]-points[0]),unit(points[max(0,len(points)-3)]-points[-1]))

def fitted_path(a,level=.5,error=.24):
 parts=[]
 def pt(p):return f'{p[0]:.4f},{p[1]:.4f}'
 for c in loops(a,level):
  # Find actual corners on a simplified contour, then fit the coverage boundary
  # between them. Straight stems stay straight; curves use cubic Beziers.
  simple=cv2.approxPolyDP(c.astype(np.float32),.22,True).reshape(-1,2).astype(float);corners=[]
  for i,p in enumerate(simple):
   v=simple[i-1]-p;w=simple[(i+1)%len(simple)]-p;lv=np.linalg.norm(v);lw=np.linalg.norm(w)
   angle=np.degrees(np.arccos(np.clip(np.dot(v,w)/max(1e-9,lv*lw),-1,1)))
   if angle<112 and lv>.8 and lw>.8:corners.append(int(np.argmin(np.linalg.norm(c-p,axis=1))))
  if len(corners)<2:
   first=int(np.argmin(c[:,0]));second=int(np.argmax(np.linalg.norm(c-c[first],axis=1)));corners=[first,second]
  corners=sorted(set(corners));d=['M'+pt(c[corners[0]])]
  for k,start in enumerate(corners):
   end=corners[(k+1)%len(corners)];idx=list(range(start,end+1)) if end>start else list(range(start,len(c)))+list(range(end+1));p=c[idx]
   if len(p)<2:continue
   for p0,c1,c2,p3 in _fit_cubic(p,error):d.append('C'+pt(c1)+' '+pt(c2)+' '+pt(p3))
  parts.append(' '.join(d)+' Z')
 return ' '.join(parts)
