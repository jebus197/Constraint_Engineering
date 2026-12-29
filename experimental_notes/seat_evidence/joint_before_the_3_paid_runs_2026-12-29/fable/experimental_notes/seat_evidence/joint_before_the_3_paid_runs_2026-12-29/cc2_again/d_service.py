# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ff5140c3b9f45eedfaba8a5dd97fab64e2379f23e996a4fd5fb4fc7d7a7f995d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e569ed6fb2c8fe19ac37f432aca5d23770816bc27eee5ff2cd2b86b11d078698
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D: a service on 127.0.0.1 that fails as real ones do, and the paid call of the repository against it.
Nothing leaves this machine; the key is a made-up word. Each case: what came back, and how many requests it took."""
import http.server, json, os, sys, threading, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4]))
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
os.environ["OPENROUTER_API_KEY"] = "made-up-KEY-for-127001"
import openai
from bench import experiment_11_orchestrator as orch

SCRIPT, SEEN = [], []

def piece(text=None, end=None, calls=None, usage=None):
    d = {"role": "assistant"}
    if text is not None: d["content"] = text
    if calls: d["tool_calls"] = calls
    out = {"id": "x", "object": "chat.completion.chunk", "created": 1, "model": "m",
           "choices": [{"index": 0, "delta": d, "finish_reason": end}]}
    if usage: out["usage"] = {"prompt_tokens": 5, "completion_tokens": 7, "total_tokens": 12}
    return out

def call(name="execute_python", args='{"code": "print(1)"}', i=0, cid="c1"):
    return [{"index": i, "id": cid, "type": "function", "function": {"name": name, "arguments": args}}]

class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        SEEN.append(body)
        what = SCRIPT[min(len(SEEN) - 1, len(SCRIPT) - 1)]
        if isinstance(what, tuple):                     # an error status
            said = json.dumps(what[1]).encode()
            self.send_response(what[0]); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(said))); self.end_headers(); self.wfile.write(said); return
        self.send_response(200); self.send_header("Content-Type", "text/event-stream")
        self.send_header("Transfer-Encoding", "chunked"); self.end_headers()
        def out(raw):
            self.wfile.write(f"{len(raw):x}\r\n".encode() + raw + b"\r\n"); self.wfile.flush()
        for p in what:
            if p == "CUT":                              # the connection dies
                self.connection.shutdown(socket.SHUT_RDWR); self.close_connection = True; return
            if p == "END": break                        # the stream ends and no word says why
            out(b"data: " + json.dumps(p).encode() + b"\n\n" if isinstance(p, dict) else p)
        else:
            out(b"data: [DONE]\n\n")
        out(b"")
        self.close_connection = True

import socket
socket.getfqdn = lambda *a: "localhost"                  # asks a name server otherwise, and waits for it
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
real = openai.OpenAI
openai.OpenAI = lambda **k: real(**{**k, "base_url": f"http://127.0.0.1:{srv.server_port}/v1", "max_retries": 0})
orch.time.sleep = lambda s: None                         # the waits between 2 tries
orch._log = lambda s: print("      log:", s[:170])

LONG = "FINDING_ID: F001\nSEVERITY: 0.7\nDESCRIPTION: ZZ-01 is wrong, 3 times 4.5 is 13.5. " + "word " * 40
ran = []
def executor(name, args):
    ran.append((name, args)); return "1\n"

def play(title, script, tools=True, **more):
    SCRIPT[:] = script; SEEN.clear(); ran.clear()
    print(f"\n== {title}")
    try:
        got = orch.call_openrouter("m", "sys", "question", max_tokens=100, timeout=30,
                                   tools=[orch.EXECUTE_PYTHON_TOOL] if tools else None,
                                   tool_executor=executor if tools else None, **more)
        print(f"   ANSWER {len(got)} chars: {got[:60]!r} ... {got[-70:]!r}")
    except Exception as e:
        print(f"   RAISED {type(e).__name__} [{getattr(e, 'condition', '')}]: {str(e)[:200]}")
    print(f"   requests {len(SEEN)}, commands carried out {len(ran)} {[a for _, a in ran][:3]}")

if __name__ == "__main__":
    want = sys.argv[1:]
    good = [piece(LONG), piece("", "stop", usage=True)]
    tool = [piece(None, None, call()), piece(None, "tool_calls", usage=True)]
    cases = {
     "whole": ("a whole answer", [good]),
     "cut_then_good": ("cut in the middle, then whole", [[piece(LONG[:80]), "CUT"], good]),
     "end_without_word": ("ends with no word on why, then whole", [[piece(LONG[:80]), "END"], good]),
     "tools_then_cut": ("2 tool turns, then cut, then whole", [tool, tool, [piece(LONG[:80]), "CUT"], good]),
     "length_then_good": ("too long, then whole", [[piece(LONG[:80]), piece("", "length")], good]),
     "length_twice": ("too long twice", [[piece(LONG[:80]), piece("", "length")]]),
     "length_in_a_call": ("the length ends in the middle of a tool call",
                          [[piece(None, None, call(args='{"code": "print(')), piece(None, "length")], good]),
     "budget_then_good": ("6 tool turns, then the last answer is whole", [tool] * 6 + [good]),
     "budget_then_cut": ("6 tool turns, the last answer is cut once, then whole", [tool] * 6 + [[piece(LONG[:80]), "CUT"], good]),
     "budget_then_429": ("6 tool turns, a 429 at the last answer, then whole",
                         [tool] * 6 + [(429, {"error": {"message": "rate limit"}}), good]),
     "budget_then_silence": ("6 tool turns, empty at the last answer, then whole", [tool] * 6 + [[piece("", "stop")], good]),
     "error_in_stream": ("an error comes inside the stream, then whole",
                         [[piece(LONG[:80]), {"error": {"message": "upstream 502", "code": 502}}], good]),
     "empty_then_cut": ("empty, then the 2nd is cut, then whole", [[piece("", "stop")], [piece(LONG[:80]), "CUT"], good]),
     "filter_400": ("a 400 with content_policy_violation, twice",
                    [(400, {"error": {"message": "x", "code": "content_policy_violation"}})]),
     "filter_end": ("finish_reason content_filter behind half an answer, then whole",
                    [[piece(LONG[:80]), piece("", "content_filter")], good]),
     "key_said_back": ("a 401 that says the key back", [(401, {"error": {"message": "Incorrect API key provided: made-up-KEY-for-127001"}})]),
     "not_enough_credit": ("402 no credit", [(402, {"error": {"message": "Insufficient credits"}})]),
    }
    for key, (title, script) in cases.items():
        if not want or key in want:
            play(f"{key}: {title}", script)
