import os
import shutil
import subprocess
import zipfile

import pytest

from bench.tools import LibreOffice

TABLE = (
    '<w:fonts xmlns:w="w" xmlns:r="r">'
    '<w:font w:name="DejaVu Sans"><w:family w:val="swiss"/><w:embedRegular r:id="rIdFont1" w:fontKey="{0}"/></w:font>'
    '<w:font w:name="No Such Face"><w:family w:val="roman"/><w:embedBold r:id="rIdFont2" w:fontKey="{1}"/></w:font>'
    '<w:font w:name="Liberation Serif"><w:family w:val="roman"/></w:font>'
    "</w:fonts>"
)


def installed(family):
    out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
    return family in {f.strip() for line in out.splitlines() for f in line.split(",")}


@pytest.mark.skipif(not shutil.which("fc-list") or not installed("DejaVu Sans"), reason="needs DejaVu Sans")
def test_print_copy_embeds_only_families_nothing_installs(tmp_path):
    docx = tmp_path / "a.docx"
    with zipfile.ZipFile(docx, "w") as z:
        z.writestr("word/fontTable.xml", TABLE)
        z.writestr("word/document.xml", "<w:document/>")
    copy = LibreOffice._without_installed_embeds(docx, dict(os.environ), tmp_path / "copy.docx")
    assert copy != docx
    with zipfile.ZipFile(copy) as z:
        table = z.read("word/fontTable.xml").decode()
        assert z.read("word/document.xml") == b"<w:document/>"
    assert LibreOffice.EMBEDDED.findall(table.encode()) == [b"No Such Face"]
    assert '<w:font w:name="DejaVu Sans"><w:family w:val="swiss"/></w:font>' in table


def test_a_file_that_embeds_nothing_prints_as_is(tmp_path):
    docx = tmp_path / "a.docx"
    with zipfile.ZipFile(docx, "w") as z:
        z.writestr("word/fontTable.xml", '<w:fonts><w:font w:name="X"><w:family w:val="roman"/></w:font></w:fonts>')
    assert LibreOffice._without_installed_embeds(docx, dict(os.environ), tmp_path / "copy.docx") == docx
