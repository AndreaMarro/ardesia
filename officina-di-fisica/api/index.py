"""Vercel entry point for the same authorized routes used by the desktop launcher."""
import ipaddress
import os
from pathlib import Path
import tempfile
from server.adapters.cloud_chrome import VERSION as CHROMIUM_VERSION

temporary = Path(tempfile.gettempdir())
# The pinned serverless browser extracts its fallback fonts outside /tmp/fonts.
os.environ.update(
    ASTRA_HOSTED="1",
    ASTRA_HTTPS="1",
    ASTRA_DATA=str(temporary / "officina"),
    FONTCONFIG_FILE=str(Path(__file__).resolve().parents[1] / "multidiscipline" / "fonts.conf"),
    XDG_DATA_HOME=str(temporary / f"officina-chromium-{CHROMIUM_VERSION}" / "fonts"),
)
from multidiscipline.web import Handler


class handler(Handler):
    def client_ip(self):
        # Vercel sets this header at ingress independently of a caller's X-Forwarded-For.
        forwarded = self.headers.get("X-Vercel-Forwarded-For", "").split(",")[0].strip()
        try:
            return str(ipaddress.ip_address(forwarded))
        except ValueError:
            return super().client_ip()
