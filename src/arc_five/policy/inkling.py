"""Run an Inkling evidence note and a structured prediction inside one output budget."""

import json
from urllib.request import Request

from .decision_model import ChatController, isLocal


class InklingHypothesisController(ChatController):
    def _req(self, body):
        suffix = "/v1/chat/completions"
        if not self.url.endswith(suffix) or not isLocal(self.url):
            raise ValueError("Inkling hypotheses require a local llama-server /v1 endpoint")
        base = self.url.removesuffix(suffix)

        def send(pth, body):
            req = Request(
                base + pth, data=json.dumps(body, allow_nan=False).encode(), headers=self.headers
            )
            with self._http.open(req, timeout=self.timeout) as r:
                return json.load(r)

        def reply(msgs, left, **opts):
            tmpl = send(
                "/apply-template",
                {
                    "messages": msgs,
                    "chat_template_kwargs": body.get("chat_template_kwargs", {}),
                },
            )
            tag, buf = "<|message_model|>", "<|content_text|>"
            pref = tmpl["prompt"].removesuffix(tag + "<|content_thinking|>")
            if not pref.endswith(tag + buf):
                pref = pref.removesuffix(tag) + tag + buf
            resp = send(
                "/completion",
                {
                    "prompt": pref,
                    "n_predict": left,
                    "temperature": body["temperature"],
                    "stream": False,
                    "cache_prompt": True,
                    **opts,
                },
            )
            if resp["model"] != self.model or resp.get("truncated"):
                raise ValueError("The model identity or context changed during a hypothesis")
            if not 0 <= resp["tokens_predicted"] <= left:
                raise ValueError("Server exceeded its output allowance")
            return resp

        lim = body["max_tokens"]

        reserved = min(lim, min(128, max(48, lim // 4)))
        noteTok = noteInTok = 0
        noteEnd = None
        msgs = list(body["messages"])
        if lim > reserved:
            query = msgs[-1]["content"]
            msgs[-1] = {
                "role": "user",
                "content": query
                + (
                    "\nBefore the final JSON, write an evidence note. Choose a candidate feature, "
                    "check its two values against both outcomes and consider whether the proposed "
                    "relationship could still apply on a new board. Use the space you need. "
                    "Finish the note when this comparison is complete. The JSON comes in the next turn."
                ),
            }
            note = reply(
                msgs,
                lim - reserved,
                stop=["<|end_message|>", "<|content_model_end_sampling|>"],
            )
            noteTok = note["tokens_predicted"]
            noteInTok = note["tokens_evaluated"]
            noteEnd = note["stop_type"]
            if note["content"]:
                msgs.append({"role": "assistant", "content": note["content"]})
            msgs.append(
                {
                    "role": "user",
                    "content": "Give your final JSON prediction for the original pair now.",
                }
            )
        spec = body["response_format"]["json_schema"]["schema"]
        final = reply(msgs, lim - noteTok, json_schema=spec, stop=["}"])

        ans = final["content"] + (final["stopping_word"] if final["stop_type"] == "word" else "")
        return {
            "model": final["model"],
            "choices": [
                {
                    "finish_reason": "length" if final["stop_type"] == "limit" else "stop",
                    "message": {"content": ans},
                }
            ],
            "usage": {
                "prompt_tokens": noteInTok + final["tokens_evaluated"],
                "completion_tokens": noteTok + final["tokens_predicted"],
                "completion_tokens_details": {
                    "note": noteTok,
                    "answer": final["tokens_predicted"],
                    "note_finish": noteEnd,
                },
            },
        }
