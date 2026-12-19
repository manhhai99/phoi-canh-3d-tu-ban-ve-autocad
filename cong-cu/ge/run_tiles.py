import sys,json; sys.path.insert(0,'/tmp/claude-0/s/133469750996/scratchpad/ge'); import mos
O='/tmp/claude-0/s/133469750996/scratchpad/ge/out/'
sets={'base':(-9700,-3600,5000,8000,4.0,2048,'b',80),
      'qv':(-6400,500,-600,5700,0.55,2048,'q',80),
      'qm2':(-4650,-1430,2850,3690,0.55,2048,'t',80),
      'ns':(-8180,-2020,190,3180,0.55,2048,'n',80),
      'all':(-8600,-2100,3000,5700,0.75,2048,'m',80)}
for k in sys.argv[1:]:
    X0,Y0,X1,Y1,res,tp,pre,q=sets[k]
    L=mos.tiles(X0,Y0,X1,Y1,res,tp,O+k,pre,q)
    json.dump(L,open(O+k+'.json','w'))
