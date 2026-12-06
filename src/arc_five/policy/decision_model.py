import json
import logging
from http.client import HTTPException
from time import monotonic, perf_counter
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

retrySec = 30.0
logger = logging.getLogger(__name__)


def isLocal(url):
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and parsed.hostname in {"127.0.0.1", "::1", "localhost"}


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class ChatController:
    def __init__(self, mdl, apiUrl, *, timeout, ruleTok):
        if not isLocal(apiUrl):
            raise ValueError("The measurement adviser requires a loopback endpoint")
        if ruleTok <= 0:
            raise ValueError("A hypothesis requires a positive output token limit")
        self.model = mdl
        self.url = f"{apiUrl.rstrip('/')}/chat/completions"
        self.timeout = timeout
        self.headers = {"Content-Type": "application/json"}
        self.ruleTok = ruleTok
        self.lastUse = None
        self._http = build_opener(ProxyHandler({}), _NoRedirect())
        self._retryAt = 0.0

    def _req(self, body):
        request = Request(
            self.url,
            data=json.dumps(body, separators=(",", ":"), allow_nan=False).encode(),
            headers=self.headers,
        )
        with self._http.open(request, timeout=self.timeout) as resp:
            return json.load(resp)

    def _hold(self, reason):
        self._retryAt = monotonic() + retrySec
        logger.warning("Chat controller request failed (%s). Retrying in %g seconds.", reason, retrySec)

    def sel(self, st, opts):
        task = (
            "Select the controller for the next block of actions in an unfamiliar grid game. "
            "The objective is to complete levels. The map is the current visible board. "
            "Use prior clears, resets and the effects of previous blocks as evidence. "
            "A new view alone does not establish progress."
        )
        options = "\n".join(f"{label}. {desc}" for label, desc in opts.items())
        ask = (
            task + "\n" + json.dumps(st, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
            + f'\nAvailable controllers\n{options}\nReturn a JSON object with a single "choice" '
            + "field containing the selected option letter."
        )
        spec = {
            "type": "object",
            "properties": {"choice": {"type": "string", "enum": list(opts)}},
            "required": ["choice"],
            "additionalProperties": False,
        }
        ans, evt = self._askJson(ask, spec, "controller_choice", 32)
        if ans is None:
            return None, evt
        label = ans.get("choice")
        if ans.keys() == {"choice"} and isinstance(label, str) and label in opts:
            return label, "chat_suggested"
        return None, "chat_invalid_reply"

    def mkHyp(self, ev):
        from .hypotheses import hypPrompt

        lims = {field: [min(vals), max(vals) - 1] for field, vals in ev["before"].items()}
        ask, spec = hypPrompt({**ev, "allowed_integer_cut_inclusive": lims})
        ask += (
            "\nUse a cut inside the inclusive range for your chosen feature. "
            "Assign low to the effect observed at the smaller value."
        )
        return self._askJson(ask, spec, "conditional_effect", self.ruleTok)

    def _askJson(self, ask, spec, name, maxTok):
        self.lastUse = None
        if monotonic() < self._retryAt:
            return None, "chat_cooldown"
        try:
            began = perf_counter()
            resp = self._req(
                {
                    "model": self.model,
                    "messages": [{"role": "user", "content": ask}],
                    "response_format": {
                        "type": "json_schema",
                        "json_schema": {"name": name, "strict": True, "schema": spec},
                    },
                    "max_tokens": maxTok,
                    "temperature": 0,
                    "stream": False,
                    "chat_template_kwargs": {"reasoning_effort": "medium"},
                }
            )
            if resp["model"] != self.model:
                return None, "chat_wrong_model"
            choice = resp["choices"][0]
            message = choice["message"]
            tokUse = resp.get("usage") or {}
            info = tokUse.get("completion_tokens_details") or {}
            self.lastUse = {
                "limit": maxTok, "output": tokUse.get("completion_tokens"),
                "prompt": tokUse.get("prompt_tokens"), "finish": choice.get("finish_reason"),
                "reasoning_tokens": info.get("reasoning_tokens"),
                "reasoning_chars": len(message.get("reasoning_content") or message.get("reasoning") or ""),
                "seconds": round(perf_counter() - began, 3),
            }
            if "note" in info:
                self.lastUse.update({k: info[k] for k in ("note", "answer", "note_finish")})
            ans = json.loads(message["content"])
            if choice["finish_reason"] == "stop" and isinstance(ans, dict):
                return ans, "chat_suggested"
        except HTTPError as error:
            error.close()
            self._hold(f"HTTP {error.code}")
            return None, "chat_request_error"
        except (OSError, HTTPException) as error:
            self._hold(type(error).__name__)
            return None, "chat_request_error"
        except (KeyError, IndexError, TypeError, ValueError, AttributeError):
            pass
        return None, "chat_invalid_reply"
