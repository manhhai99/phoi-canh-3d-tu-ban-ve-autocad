import sys,ezdxf
from ezdxf import recover
doc,aud=recover.readfile(sys.argv[1])
print("errors",len(aud.errors),"fixes",len(aud.fixes))
doc.saveas(sys.argv[2])
