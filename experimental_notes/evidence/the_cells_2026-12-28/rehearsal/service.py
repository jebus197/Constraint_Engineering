"""A service on this machine that speaks as OpenRouter does, for the 4 paid reviewers of the rehearsal.
usage: service.py PORT_FILE ; every request it answers and the price it named stands in STATE/service.jsonl."""
import json
import socketserver
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brain  # noqa: E402

SEATS = {"openai/gpt-5.5": "chatgpt", "openai/gpt-5.3-codex": "codex", "google/gemini-3.1-pro-preview": "gemini",
         "deepseek/deepseek-v4-pro": "deepseek", "deepseek-v4-pro": "deepseek_direct"}
LOCK, DONE = threading.Lock(), set()


def once(*what):
    """True the first time this is asked."""
    with LOCK:
        new = what not in DONE
        DONE.add(what)
        return new


def piece(ended=None, cost=None, **delta):
    found = {"id": "g", "object": "chat.completion.chunk", "created": 1, "model": "m",
             "choices": [{"index": 0, "delta": delta, "finish_reason": ended}]}
    if cost is not None:
        found.update(choices=[], usage={"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150, "cost": cost,
                                        "completion_tokens_details": {"reasoning_tokens": 40}})
    return found


class Service(BaseHTTPRequestHandler):
    def do_POST(self):
        asked = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        seat = SEATS.get(asked["model"], asked["model"])
        messages = asked["messages"]
        system = "".join(m["content"] for m in messages if m["role"] == "system")
        question = next(m["content"] for m in messages if m["role"] == "user")
        with LOCK:
            kind, leg, rnd, words = brain.answer(seat, question, system)
        last, cost, how = messages[-1], round(0.01 + len(question) / 1e6, 6), "stop"
        note = {"seat": seat, "kind": kind, "leg": leg, "round": rnd, "requests": len(messages), "tools": bool(asked.get("tools")),
                "room": asked.get("max_tokens"), "level": (asked.get("reasoning") or {}).get("effort"),
                "stream": asked.get("stream"), "system_chars": len(system)}
        if (leg, seat, rnd) == ("53", "codex", 3):                      # no credit left for it in this round
            return self.refuse(402, "This request requires more credits, or fewer max_tokens.", note)
        if (leg, seat, rnd) == ("53", "gemini", 1) and once("dies", leg):
            return self.pieces([piece(content=words[:300])], {**note, "how": "the stream dies without a word"})
        if (leg, seat, rnd) == ("53", "chatgpt", 2) and once("filter", leg):
            return self.refuse(403, "Request was blocked", note, {"error_type": "refusal"})
        if (leg, seat, rnd) == ("53", "deepseek", 0) and last["role"] == "tool" and once("cut", leg):
            words, how = words[:700], "length"
        if kind == "review" and rnd == 0 and asked.get("tools") and last["role"] == "user" and once("tool", leg, seat):
            call = {"index": 0, "id": "call_1", "type": "function",
                    "function": {"name": "execute_python", "arguments": json.dumps({"code": "print(4.70e6 * 2.20e-6)"})}}
            return self.pieces([piece(tool_calls=[call]), piece("tool_calls"), piece(cost=cost)],
                               {**note, "how": "wants a tool", "cost": cost})
        half = len(words) // 2
        self.pieces([piece(content=words[:half]), piece(content=words[half:]), piece(how), piece(cost=cost)],
                    {**note, "how": how, "cost": cost})

    def note(self, what):
        with LOCK, (brain.STATE / "service.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"at": time.time(), **what}) + "\n")

    def refuse(self, code, words, note, metadata=None):
        self.note({**note, "how": code})
        body = json.dumps({"error": {"code": code, "message": words, "metadata": metadata or {}}}).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def pieces(self, says, note):
        self.note(note)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.wfile.write(b": OPENROUTER PROCESSING\n\n")
        self.wfile.flush()
        time.sleep(0.5)
        for p in says:
            self.wfile.write(f"data: {json.dumps(p)}\n\n".encode())
        if not note["how"].startswith("the stream dies"):
            self.wfile.write(b"data: [DONE]\n\n")

    def log_message(self, *a):
        pass


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = allow_reuse_address = True


server = Server(("127.0.0.1", 0), Service)
Path(sys.argv[1]).write_text(str(server.server_address[1]))
server.serve_forever()
