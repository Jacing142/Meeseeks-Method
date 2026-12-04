"""Model boundary. Backends receive text messages, and return text and measurements."""

import http.client
import json
import re
from time import perf_counter

from .task import ROOT, read_object


class ExecutionError(Exception):
    """The backend did not return an agent message."""


class Ollama:
    mode = "ollama"

    def __init__(self, model, port, digest=None):
        if not model or "cloud" in model.lower():
            raise ValueError("choose an installed local Ollama model tag, excluding cloud tags")
        self.port = port
        tags = self.request("GET", "/api/tags").get("models", [])
        if not isinstance(tags, list):
            raise ExecutionError("local Ollama returned a malformed model list")
        for entry in tags:
            if not isinstance(entry, dict):
                continue
            if model in (entry.get("name"), entry.get("model")):
                sha = entry.get("digest")
                size = entry.get("size")
                if (not isinstance(sha, str) or not re.fullmatch(r"[a-f0-9]{64}", sha)
                        or type(size) is not int or size <= 0 or entry.get("remote_host")):
                    raise ExecutionError("the selected tag has no verifiable local model")
                if digest is not None and digest != sha:
                    raise ExecutionError("model digest changed. Initialise a new experiment to compare")
                self.identifier = {"tag": model, "digest": sha}
                break
        else:
            raise ExecutionError("model tag is absent from the local Ollama model list")

    def request(self, method, path, body=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=180)
        try:
            payload = None if body is None else json.dumps(body).encode("utf-8")
            connection.request(method, path, payload, {"Content-Type": "application/json"})
            response = connection.getresponse()
            if response.status != 200:
                raise ExecutionError(f"local Ollama HTTP {response.status}")
            data = response.read(262_145)
            if len(data) > 262_144:
                raise ExecutionError("local Ollama response exceeded byte limit")
            return read_object(data)
        except (OSError, http.client.HTTPException, ValueError) as exc:
            raise ExecutionError(f"local Ollama request failed ({type(exc).__name__})") from exc
        finally:
            connection.close()

    def complete(self, messages):
        started = perf_counter()
        result = self.request("POST", "/api/chat", {
            "model": self.identifier["tag"],
            "messages": messages,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0, "num_predict": 512, "num_ctx": 4096},
        })
        message = result.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, str) or result.get("done") is not True:
            raise ExecutionError("local Ollama stopped without a complete assistant message")
        return content, {
            "input_tokens": result.get("prompt_eval_count"),
            "output_tokens": result.get("eval_count"),
            "elapsed_ms": round((perf_counter() - started) * 1000, 3),
            "model_fingerprint": self.identifier,
            "finish_reason": result.get("done_reason"),
        }


class Scripted:
    """A deterministic transcript fixture used to exercise the plumbing."""

    mode = "fixture"
    identifier = {"tag": "scripted-replies", "digest": None}

    def __init__(self, case_id):
        scripted = ROOT / "fixtures" / "scripted.json"
        self.responses = json.loads(scripted.read_text(encoding="utf-8"))[case_id]

    def complete(self, messages):
        started = perf_counter()
        rules = json.loads(messages[0]["content"].split("\nProcedures:\n", 1)[1])
        if len(messages) == 2:
            if self.responses.get("transport_crash"):
                raise ExecutionError("scripted transport interruption")
            answer = self.responses["answer"]
            for rule, text, replacement in self.responses.get("alternates", []):
                if rules.get(rule) == text:
                    answer = replacement
        else:
            answer = self.responses.get("reflection", {"type": "ABSTAIN", "reason": "Fixture no-op."})
        output = answer if isinstance(answer, str) else json.dumps(answer)
        return output, {
            "input_tokens": None,
            "output_tokens": None,
            "elapsed_ms": round((perf_counter() - started) * 1000, 3),
            "model_fingerprint": self.identifier,
            "finish_reason": "scripted",
        }


def backend(config, case):
    if config["mode"] == "fixture":
        return Scripted(case["id"])
    return Ollama(config["model"], config["port"], config["digest"])
