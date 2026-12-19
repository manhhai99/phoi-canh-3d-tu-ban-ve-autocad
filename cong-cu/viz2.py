import pickle,ezdxf
from PIL import Image,ImageDraw
doc=ezdxf.readfile('in/ktcq.dxf'); msp=doc.modelspace()
x0,x1,y0,y1=409900,412500,2335950,2337850; S=2.6
B=Image.new('RGB',(1000,int((y1-y0)/S)),'white'); db=ImageDraw.Draw(B)
col={'V_Ranh gioi QH':'red','00-CT-congtrinh':'blue','QH_DAT_Cayxanhchuyendung':'green','HTKT_GT_Longduong':'black','QH-Nhamay':'magenta','muongdat':'cyan'}
for e in msp.query('LWPOLYLINE LINE'):
    c=col.get(e.dxf.layer,'#bbbbbb')
    if e.dxftype()=='LINE': p=[(e.dxf.start.x,e.dxf.start.y),(e.dxf.end.x,e.dxf.end.y)]
    else:
        p=[(q[0],q[1]) for q in e.get_points('xy')]
        if e.closed: p.append(p[0])
    db.line([((x-x0)/S,(y1-y)/S) for x,y in p],fill=c,width=1)
B.save('pdf/dxf2.png')
