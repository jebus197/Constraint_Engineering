# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d87841fc2f5134428b793f8fdd1f857dd2d173f8a8e42602c18d52e31211c0bb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# (cc2, A(a)) A copy of the fork's probe with 1 mode more, `split`: the stream is cut after its first
# part and the whole-message fallback holds a LONGER text, so the 2 can be told apart.
# What does the installed Claude program (2.1.346) print on STDOUT, and with which exit code, when the
# API answers with an error? NO MODEL IS ASKED: the program is pointed at a fake API on 127.0.0.1 that
# this script serves, with --bare (no keychain, API-key auth only), a dummy key, a throw-away HOME, and
# every other connection sent to a dead proxy. Each answer is then put through the REAL checks of the
# runner's 2 routes (stalled_mid_stream, verdict_is_substantive) and the shim's exit-code rule.
# usage: python3 -B <this file> [mode ...]
import http.server, json, os, pathlib, re, socketserver, subprocess, sys, tempfile, threading, time
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from experiment_11_orchestrator import stalled_mid_stream, verdict_is_substantive   # the real ones

MODE = {"now": "ok"}
SEEN = []

def sse(events):
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()

def stream(text, stop="end_turn"):
    return [
        {"type": "message_start", "message": {"id": "msg_fake", "type": "message", "role": "assistant",
         "model": "claude-opus-4-8", "content": [], "stop_reason": None, "stop_sequence": None,
         "usage": {"input_tokens": 10, "output_tokens": 1}}},
        {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": text}},
        {"type": "content_block_stop", "index": 0},
        {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None},
         "usage": {"output_tokens": 5}},
        {"type": "message_stop"}]

ERR = {
    "e400_long": (400, "invalid_request_error", "prompt is too long: 250000 tokens > 200000 maximum", {}),
    "e401": (401, "authentication_error", "invalid x-api-key", {}),
    "e429": (429, "rate_limit_error", "Number of request tokens has exceeded your per-minute rate limit", {"retry-after": "0"}),
    "e429_session": (429, "rate_limit_error", "Rate limited", {
        "anthropic-ratelimit-unified-status": "rejected",
        "anthropic-ratelimit-unified-reset": str(int(time.time()) + 3 * 3600),
        "anthropic-ratelimit-unified-representative-claim": "five_hour", "retry-after": "0"}),
    "e529": (529, "overloaded_error", "Overloaded", {}),
    "e500": (500, "api_error", "Internal server error", {}),
    "e400_credit": (400, "invalid_request_error", "Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits.", {}),
}

class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a):
        pass
    def do_GET(self):
        SEEN.append(("GET", self.path))
        self.send_response(404); self.send_header("content-length", "0"); self.end_headers()
    def do_POST(self):
        n = int(self.headers.get("content-length") or 0)
        body = self.rfile.read(n) if n else b""
        mode = MODE["now"]
        try:
            _st = json.loads(body or b"{}").get("stream")
        except ValueError:
            _st = None
        SEEN.append(("POST", self.path, "stream" if _st else "whole"))
        if "count_tokens" in self.path:
            out = b'{"input_tokens": 10}'
            self.send_response(200); self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(out))); self.end_headers(); self.wfile.write(out); return
        if mode in ERR:
            code, kind, msg, hdr = ERR[mode]
            out = json.dumps({"type": "error", "error": {"type": kind, "message": msg}}).encode()
            self.send_response(code); self.send_header("content-type", "application/json")
            for k, v in hdr.items():
                self.send_header(k, v)
            self.send_header("request-id", "req_fake"); self.send_header("content-length", str(len(out)))
            self.end_headers(); self.wfile.write(out); return
        try:
            stream_wanted = json.loads(body or b"{}").get("stream")
        except ValueError:
            stream_wanted = True
        text = {"ok": "NO FINDINGS: the target was read from its first line to its last.",
                "refusal": "", "max_tokens": "FINDING_ID: F1 partial", "break": "I read the first half and",
                "break_both": "I read the first half and",
                "break_long": "FINDING_ID: F1\nSEVERITY: 0.9\nDESCRIPTION: " + "the loop reads past the end " * 40,
                "midstream_error": "FINDING_ID: F1\nSEVERITY: 0.9\nDESCRIPTION: the loop reads past",
                "empty": "", "split": "PART ONE, the first half of the review, "}.get(mode, "x")
        if mode == "split" and not stream_wanted:
            text = "PART ONE, the first half of the review, PART TWO, the second half."
        stop = {"refusal": "refusal", "max_tokens": "max_tokens"}.get(mode, "end_turn")
        if mode in ("break_both", "break_long", "midstream_error") and not stream_wanted:
            self.close_connection = True                 # the fallback dies too: no response at all
            try:
                self.connection.shutdown(2)
            except OSError:
                pass
            return
        if not stream_wanted:
            out = json.dumps({"id": "msg_fake", "type": "message", "role": "assistant", "model": "claude-opus-4-8",
                              "content": [{"type": "text", "text": text}], "stop_reason": stop,
                              "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 5}}).encode()
            self.send_response(200); self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(out))); self.end_headers(); self.wfile.write(out); return
        ev = stream(text, stop)
        self.send_response(200); self.send_header("content-type", "text/event-stream")
        self.send_header("connection", "close"); self.end_headers()
        if mode == "midstream_error":
            err = {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}
            self.wfile.write(sse(ev[:3]) + sse([err])); self.wfile.flush(); self.close_connection = True
            return
        if mode == "empty":
            ev = [e for e in ev if not e["type"].startswith("content_block")]
        if mode in ("break", "break_both", "break_long", "split"):
            self.wfile.write(sse(ev[:3])); self.wfile.flush()
            self.close_connection = True
            try:
                self.connection.shutdown(2)
            except OSError:
                pass
            return
        self.wfile.write(sse(ev)); self.wfile.flush(); self.close_connection = True

class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True

srv = S(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]
home = tempfile.mkdtemp(prefix="cc2_qa_home_")
env = {k: v for k, v in os.environ.items()
       if not re.match(r"^(CLAUDE|ANTHROPIC|MCP_|OPENAI|GEMINI|GOOGLE|DEEPSEEK|OPENROUTER)", k)
       and not re.search(r"(KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL)", k, re.I)}
env.update(HOME=home, ANTHROPIC_API_KEY="sk-ant-api03-" + "0" * 40, ANTHROPIC_BASE_URL=f"http://127.0.0.1:{port}",
           CLAUDE_CODE_MAX_RETRIES="0", DISABLE_TELEMETRY="1", DISABLE_AUTOUPDATER="1",
           CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_ERROR_REPORTING="1",
           HTTPS_PROXY="http://127.0.0.1:9", HTTP_PROXY="http://127.0.0.1:9", ALL_PROXY="http://127.0.0.1:9",
           https_proxy="http://127.0.0.1:9", http_proxy="http://127.0.0.1:9", NO_PROXY="127.0.0.1,localhost",
           no_proxy="127.0.0.1,localhost")
modes = sys.argv[1:] or ["ok", "e400_long", "e401", "e429", "e429_session", "e529", "e500", "e400_credit",
                         "refusal", "max_tokens", "break"]
for mode in modes:
    MODE["now"] = mode
    SEEN.clear()
    t0 = time.monotonic()
    try:
        r = subprocess.run(["claude", "-p", "Say hi.", "--bare", "--model", "claude-opus-4-8",
                            "--output-format", "text", "--no-session-persistence", "--setting-sources", "",
                            "--allowedTools", "Bash", "Read", "Grep", "Glob"],
                           capture_output=True, text=True, timeout=90, cwd=home, stdin=subprocess.DEVNULL, env=env)
        rc, out, err = r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()
    except subprocess.TimeoutExpired as e:
        rc, out, err = "TIMEOUT", str(e.stdout or "")[:200], str(e.stderr or "")[:200]
    shim_refuses = rc != 0 and not stalled_mid_stream(out)          # the shim's rule as dispatched now
    print(json.dumps({"mode": mode, "exit": rc, "s": round(time.monotonic() - t0, 1), "stdout": out[:300],
                      "stderr": err[:200], "stall": bool(stalled_mid_stream(out)),
                      "substance_check": verdict_is_substantive(out),
                      "taken_on_a_route_without_the_substance_test": not shim_refuses and not stalled_mid_stream(out) and bool(out),
                      "requests": SEEN[:6]}, ensure_ascii=False))
srv.shutdown()
