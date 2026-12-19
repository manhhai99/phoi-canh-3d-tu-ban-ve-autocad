import ezdxf,sys,collections
doc=ezdxf.readfile(sys.argv[1]); msp=doc.modelspace()
for e in msp.query('INSERT'):
    if e.dxf.layer in ('L-Kyhieu','l kihieu dv'):
        at=[(a.dxf.tag,a.dxf.text) for a in e.attribs]
        blk=doc.blocks[e.dxf.name]
        txt=[t.dxf.text for t in blk.query('TEXT MTEXT')][:6]
        print(e.dxf.layer,e.dxf.name,round(e.dxf.insert.x),round(e.dxf.insert.y),round(e.dxf.xscale,2),at,txt)
print('--hatch')
for h in msp.query('HATCH'):
    print(h.dxf.layer,h.dxf.pattern_name,h.dxf.color,h.dxf.get('true_color'),len(h.paths))
