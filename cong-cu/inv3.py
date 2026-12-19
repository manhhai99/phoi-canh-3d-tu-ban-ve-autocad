import pickle
from shapely.geometry import Point
from shapely.ops import unary_union
D1,D2=pickle.load(open('in/sdd.pkl','rb'))
def show(D,ks):
    for k in ks:
        for g in D['H'].get(k,[]):
            for p in getattr(g,'geoms',[g]):
                r=p.minimum_rotated_rectangle; 
                print(' ',k,round(p.area),[round(c) for c in p.bounds],'labels:',[lb['Name'] for lb in D['LB'] if p.buffer(2).contains(Point(lb['xy']))])
print('GD1');show(D1,['H-HTKT','H-bai xe','CXCC','HT_DAT_Ditich_tongiao','q-O do thi ht','DAT_DD_Ohientrang','V_QHPK_QHDD_ CX Chuyen dung'])
print('GD2');show(D2,['QHDH_DAT_HTKT_Hatangkhac','V_QHPK_QHDD_ An ninh','QHCT Bai Xe','@-Nghia trang HTr','cxtt','NHA','Duong cong vu','HT_DAT_Ditich_tongiao','QHDH_DAT_HTXH_Truonghoc','CS_ghichungoaikhung_khuso2'])
