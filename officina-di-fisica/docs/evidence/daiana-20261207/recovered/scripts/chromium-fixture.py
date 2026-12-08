#!/usr/bin/env python3
"""Local test adapter for the project's pinned serverless browser.
No runtime code, receipts, assertions, or published state are changed.
"""
import os
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from server.adapters import cloud_chrome
binary=cloud_chrome.executable()
os.environ.update(cloud_chrome.environment(binary))
os.environ['FONTCONFIG_FILE']='/etc/fonts/fonts.conf'
os.environ['FONTCONFIG_PATH']='/etc/fonts'
arguments=sys.argv[1:]
pdf=next((x.split('=',1)[1] for x in arguments if x.startswith('--print-to-pdf=')),None)
if pdf:
    source=next(x for x in arguments if x.startswith('file:'))
    out=Path(pdf)
    cloud_chrome.print_pdf(binary,Path(unquote(urlsplit(source).path)),out,out.parent)
else:
    os.execve(binary,[binary,'--no-sandbox','--no-zygote','--single-process','--disable-dev-shm-usage',*arguments],os.environ)
