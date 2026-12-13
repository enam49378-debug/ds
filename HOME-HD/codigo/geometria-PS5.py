import math
def seg(points):return [(*a,*b) for a,b in zip(points,points[1:])]
letters={
 'L':seg([(0,0),(0,10),(6,10)]),
 'R':seg([(0,10),(0,0),(5,0),(6,1),(6,4),(5,5),(0,5)])+[(4,5,6,10)],
 'P':seg([(0,10),(0,0),(5,0),(6,1),(6,4),(5,5),(0,5)]),
 'S':seg([(6,0),(1,0),(0,1),(0,4),(1,5),(5,5),(6,6),(6,9),(5,10),(0,10)]),
 '1':seg([(0,2),(3,0),(3,10)])+[(0,10,6,10)],
 '2':seg([(0,1),(1,0),(5,0),(6,1),(6,4),(0,10),(6,10)]),
 '3':seg([(0,0),(6,0),(6,10),(0,10)])+[(2,5,6,5)],
}
def text_lines(text,scale=1):
 result=[];x=(24-(len(text)*8-2)*scale)/2;y=15-5*scale
 for char in text:
  result.extend((a*scale+x,b*scale+y,c*scale+x,d*scale+y) for a,b,c,d in letters[char]);x+=8*scale
 return result
segments={
 'cruz':[(5,8,19,22),(19,8,5,22)],
 'triangulo':seg([(12,6.5),(22,23),(2,23),(12,6.5)]),
 'cuadrado':seg([(4,7),(20,7),(20,23),(4,23),(4,7)]),
 'Options':[(5,9,19,9),(5,15,19,15),(5,21,19,21)],
 'Create':[(12,6,12,12),(5,9,9,13),(19,9,15,13),(12,15,12,23)],
 'cruceta':seg([(9,6),(15,6),(15,12),(21,12),(21,18),(15,18),(15,24),(9,24),(9,18),(3,18),(3,12),(9,12),(9,6)]),
}
thin={name:text_lines(name,.82 if name in ['LS','RS','L3','R3','PS'] else 1) for name in ['L2','R2','LS','RS','L3','R3','PS']}
thin['L1']=[(6,11,6,20),(6,20,11,20),(15,12,17,11),(17,11,17,20),(15,20,19,20)]
thin['R1']=[(6,20,6,11),(6,11,9.5,11),(9.5,11,12,13),(12,13,12,15),(12,15,9.5,17),(9.5,17,6,17),(10,17,13,20),(16,12,18,11),(18,11,18,20),(16,20,20,20)]
thin['Panel-tactil']=[(5,11,5,12),(9,11,9,12),(13,11,13,12),(17,11,17,12),(7,15,7,16),(11,15,11,16),(15,15,15,16)]
names=['cruz','circulo','triangulo','cuadrado','L1','R1','L2','R2','LS','RS','Options','Create','PS','cruceta','L3','R3','Panel-tactil']
def distance(x,y,a,b,c,d):
 t=max(0,min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)))
 return math.hypot(x-a-t*(c-a),y-b-t*(d-b))
def rounded_distance(x,y,cx,cy,hw,hh,r):
 qx=abs(x-cx)-hw+r;qy=abs(y-cy)-hh+r
 return math.hypot(max(qx,0),max(qy,0))+min(max(qx,qy),0)-r
def ink(name,x,y):
 if name=='circulo':return abs(math.hypot(x-12,y-15)-8.5)<=1.1
 if name in segments:return any(distance(x,y,*line)<=1.1 for line in segments[name])
 border=False
 if name in ['L1','R1','L2','R2']:border=abs(rounded_distance(x,y,12,15.5,10.5,9.5,3))<=0.9
 if name in ['LS','RS','L3','R3','PS']:border=abs(math.hypot(x-12,y-15)-10)<=1.0
 if name=='Panel-tactil':border=abs(rounded_distance(x,y,12,15,10,8,2.5))<=1.0
 return border or any(distance(x,y,*line)<=0.8 for line in thin[name])
def svg(name):
 s='<svg xmlns="http://www.w3.org/2000/svg" width="96" height="120" viewBox="0 0 24 30"><g fill="none" stroke="#343b45" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
 if name=='circulo':s+='<circle cx="12" cy="15" r="8.5"/>'
 if name in ['L1','R1','L2','R2']:s+='<rect x="1.5" y="6" width="21" height="19" rx="3" stroke-width="1.8"/>'
 if name in ['LS','RS','L3','R3','PS']:s+='<circle cx="12" cy="15" r="10" stroke-width="2"/>'
 if name=='Panel-tactil':s+='<rect x="2" y="7" width="20" height="16" rx="2.5" stroke-width="2"/>'
 for line in segments.get(name,[]):s+=f'<path d="M{line[0]} {line[1]}L{line[2]} {line[3]}"/>'
 for line in thin.get(name,[]):s+=f'<path stroke-width="1.6" d="M{line[0]} {line[1]}L{line[2]} {line[3]}"/>'
 return s+'</g></svg>'

def raster(): pass
