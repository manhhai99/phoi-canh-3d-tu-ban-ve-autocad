# DXF(GĐ2, VN2000 107°) -> PDF draw coords -> background image pixels
import pickle
b=pickle.load(open('in/best5.pkl','rb'))
s=b['best'][1]; dy,dx=b['best'][3]; cx,cy,X0,Y0=b['cx'],b['cy'],b['X0'],b['Y0']
IW,IH=17112,27931
def dxf2draw(x,y): return ((y-cy)/s+X0+dx, (x-cx)/s+Y0+dy)
def draw2img(u,v): return ((u-9.0)/2053.4286*IW, (v-9.0)/3351.72*IH)
def dxf2img(x,y): return draw2img(*dxf2draw(x,y))
