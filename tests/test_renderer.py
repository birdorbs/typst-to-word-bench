import shutil
import subprocess
import zipfile

import pytest

from bench.tools import LibreOffice

TABLE = (
    '<w:fonts xmlns:w="w" xmlns:r="r">'
    '<w:font w:name="DejaVu Sans"><w:family w:val="swiss"/><w:embedRegular r:id="rIdFont1" w:fontKey="{0}"/></w:font>'
    '<w:font w:name="Liberation Serif"><w:family w:val="roman"/></w:font>'
    "</w:fonts>"
)


def test_embedded_lists_only_families_with_an_embedded_face(tmp_path):
    docx = tmp_path / "a.docx"
    with zipfile.ZipFile(docx, "w") as z:
        z.writestr("word/fontTable.xml", TABLE)
    assert LibreOffice._embedded(docx) == ["DejaVu Sans"]


@pytest.mark.skipif(not shutil.which("fc-list"), reason="needs fontconfig")
def test_hiding_drops_the_installed_faces_of_an_embedded_family(tmp_path):
    def families(conf):
        out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True,
                             env={"FONTCONFIG_FILE": str(conf)}).stdout
        return {f for line in out.splitlines() for f in line.split(",")}

    conf = LibreOffice._hiding(["DejaVu Sans"], None, tmp_path / "fonts.conf")
    base = families("/etc/fonts/fonts.conf")
    if "DejaVu Sans" not in base:
        pytest.skip("DejaVu Sans is not installed")
    hidden = families(conf)
    assert "DejaVu Sans" not in hidden
    assert base - {"DejaVu Sans"} <= hidden
