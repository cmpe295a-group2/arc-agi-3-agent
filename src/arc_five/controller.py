import io
import json
from urllib.parse import urlsplit

from .models import modelInfo
from .policy.decision_model import ChatController
from .policy.inkling import InklingHypothesisController
from .recording import putRow


class RecordedTransport:
    def __init__(self, ctl, log):
        self.ctl = ctl
        self.log = log
        self.xport = ctl._http

    def open(self, request, *, timeout):
        with self.xport.open(request, timeout=timeout) as resp:
            buf = resp.read()
        ep = urlsplit(request.full_url).path
        if ep in ("/completion", "/v1/chat/completions"):
            self.ctl.call += 1
            putRow(self.log, dict(before_move=self.ctl.bMove, call=self.ctl.call,
                         endpoint=ep, request=json.loads(request.data), response=json.loads(buf)))
        return io.BytesIO(buf)


def openCtl(bot, url, log):
    parsed = urlsplit(url)
    if (parsed.scheme not in {"http", "https"} or parsed.hostname not in {"127.0.0.1", "::1", "localhost"}
            or parsed.username is not None or parsed.path.rstrip("/") not in {"", "/v1"}
            or parsed.query or parsed.fragment):
        raise ValueError("The model server must expose a loopback /v1 endpoint.")
    base = f"{parsed.scheme}://{parsed.netloc}/v1"
    alias, fname = modelInfo[bot]
    inkling = bot == "inkling"
    ctl = (InklingHypothesisController if inkling else ChatController)(
        alias, base, timeout=3600, ruleTok=256 if inkling else 1024,
    )
    with ctl._http.open(base + "/models", timeout=10) as resp:
        catalog = json.load(resp)
    if not any(mdl["id"] == alias for mdl in catalog["data"]):
        raise ValueError(f"The local model server must advertise {alias}.")
    ctl.bMove = 1
    ctl.call = 0
    ctl.mFile = fname
    ctl._http = RecordedTransport(ctl, log)
    return ctl
