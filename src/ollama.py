"""Structured predictions from a running local Ollama server."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .validation import validator_for


class Ollama:
    def __init__(self, model, url="http://127.0.0.1:11434/api/chat"):
        self.url = url
        self.settings = {"provider": "ollama", "model": model, "temperature": 0,
                         "seed": 42, "num_ctx": 32768, "num_predict": 1024}

    def generate(self, payload):
        context = {k: payload[k] for k in ("instance_id", "title", "claim", "blocks", "draft") if k in payload}
        options = {k: self.settings[k] for k in ("temperature", "seed", "num_ctx", "num_predict")}
        body = {"model": self.settings["model"], "stream": False, "options": options,
                "format": validator_for("prediction").schema,
                "messages": [{"role": "system", "content": payload["instructions"]},
                             {"role": "user", "content": json.dumps(context, ensure_ascii=False)}]}
        request = Request(self.url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=600) as response:
                reply = json.load(response)
        except HTTPError as exc:
            detail = exc.read(1024).decode("utf-8", errors="replace")
            raise ValueError(f"Ollama returned HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise ValueError(f"Ollama unavailable at {self.url}: {exc.reason}") from exc
        message = reply.get("message", {}) if isinstance(reply, dict) else {}
        if not isinstance(message, dict) or not isinstance(message.get("content"), str):
            raise ValueError("Ollama response has no message.content")
        if not reply.get("done") or reply.get("done_reason") == "length":
            raise ValueError("Ollama returned an incomplete generation")
        metadata = {k: reply[k] for k in ("model", "created_at", "done_reason", "prompt_eval_count",
                                           "eval_count", "total_duration") if k in reply}
        return {"prediction": json.loads(message["content"]), "generation": metadata}
