#!/bin/bash
# cmp.sh casedir [page] -> casedir/cmp.png (typst left, LO right)
d=$1; p=${2:-1}
pdftoppm -r 50 -png -f $p -l $p -singlefile $d/out.pdf $d/t
pdftoppm -r 50 -png -f $p -l $p -singlefile $d/lo/out.pdf $d/l
python3 -c "
from PIL import Image,ImageDraw
a=Image.open('$d/t.png');b=Image.open('$d/l.png');w=a.width+b.width+6;h=max(a.height,b.height)
c=Image.new('RGB',(w,h),'red');c.paste(a,(0,0));c.paste(b,(a.width+6,0));c.save('$d/cmp.png')"
