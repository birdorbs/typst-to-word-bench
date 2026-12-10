#!/bin/bash
# usage: run.sh casedir   (casedir/main.typ exists)
set -e
d=$1; n=$(basename $d)
cat > $d/Quill.yaml <<Y
quill:
  name: $n
  version: 0.1.0
  backend: typst
  description: repro
typst:
  plate_file: main.typ
Y
Q=/home/claude/quillmark/target/release/qmcli
$Q render $d -o $d/out.pdf 2>$d/pdf.log || cat $d/pdf.log
$Q render $d -o $d/out.docx 2>$d/docx.log || true
cat $d/docx.log
rm -rf $d/x && mkdir $d/x && (cd $d/x && unzip -q ../out.docx) && python3 -c "import sys,xml.dom.minidom as m;print(m.parse(sys.argv[1]).toprettyxml()[:])" $d/x/word/document.xml > $d/doc.xml
(cd $d && soffice --headless --convert-to pdf --outdir lo out.docx >/dev/null 2>&1) || true
echo "typst pages: $(pdfinfo $d/out.pdf | grep Pages)  LO pages: $(pdfinfo $d/lo/out.pdf 2>/dev/null| grep Pages)"
