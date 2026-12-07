"""Render the C5 overlay with the app's pinned Chromium and pagination."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from xml.sax.saxutils import escape
from server import printing, store
from server.adapters import cloud_chrome
from pilot import overlay, LESSON, LAB
from test_stamp import revision, main as verify_delivery

def main(dest):
    with TemporaryDirectory(prefix="cric-c5-native-") as directory:
        root=Path(directory)
        with patch.object(store,"DATA",root):
            store.initialize()
            with store.connect() as db:
                rows=store.published(db)
        doc, stamp=printing.document, printing.fingerprint
        binary=cloud_chrome.executable()
        font_root=Path(binary).parent/"fonts"/"fonts"
        # The Lambda font config assumes /tmp/fonts; that directory is absent in this cloud.
        # Use the same shipped fonts and Linux fallback via a private, scoped font config.
        config=root/"fonts.conf"
        config.write_text(f"<fontconfig><dir>{escape(str(font_root))}</dir>"
                          f"<dir>/usr/share/fonts/truetype/dejavu</dir>"
                          f"<cachedir>{escape(str(root/'font-cache'))}</cachedir></fontconfig>")
        env=cloud_chrome.environment(binary)|{"FONTCONFIG_PATH":str(root),"FONTCONFIG_FILE":str(config)}
        with patch.object(cloud_chrome,"environment",return_value=env), \
             patch.object(printing,"hosted",SimpleNamespace(enabled=lambda:True)), \
             patch.object(printing,"document",side_effect=lambda *a,**k:overlay(doc(*a,**k))), \
             patch.object(printing,"fingerprint",side_effect=lambda r,c,b:revision(stamp(r,c,b),c,b)):
            new_stamp=printing.generate(rows,"C5","dispensa",dest)
        pdf=dest/"C5-dispensa.pdf"
        def inspect(*args):
            return subprocess.check_output(args, text=True)
        urls=inspect("pdfinfo","-url",str(pdf))
        data=inspect("pdftotext","-layout",str(pdf),"-")
        assert LESSON in urls and LAB in urls and "Quaderni CRIC" in data
        assert "21" in {line.split()[0] for line in urls.splitlines() if LESSON in line}
        assert "Tagged:          yes" in inspect("pdfinfo",str(pdf))
        assert (dest/"C5-dispensa.stamp").read_text()==new_stamp
        assert "s9" in printing.destination_pages(pdf)
    verify_delivery(pdf)

if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
