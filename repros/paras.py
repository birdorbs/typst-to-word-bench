import sys,zipfile,re
from xml.dom import minidom
x=zipfile.ZipFile(sys.argv[1]).read('word/document.xml').decode()
d=minidom.parseString(x)
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
for p in d.getElementsByTagNameNS(W,'p'):
    sty=[s.getAttributeNS(W,'val') for s in p.getElementsByTagNameNS(W,'pStyle')]
    txt=''
    for n in p.getElementsByTagNameNS(W,'*'):
        if n.localName=='t': txt+=n.firstChild.data if n.firstChild else ''
        elif n.localName=='tab': txt+='\\t'
        elif n.localName=='br': txt+='\\n'
    extra=[]
    for tag in ['smallCaps','drawing','pBdr','ind','u','framePr','shd']:
        els=p.getElementsByTagNameNS(W,tag) if tag!='drawing' else p.getElementsByTagNameNS(W,'drawing')
        if els: extra.append(tag+('='+' '.join(f'{a.name}={a.value}' for a in els[0].attributes.values()) if tag in('ind','u') else ''))
    print(sty, repr(txt[:90]), extra)
