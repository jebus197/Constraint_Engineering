# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cd284a6f0ad2444aec3a2922b795c5729674ad255380e01c31e5e683a1339c70
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# The Claude program pointed at a CLOSED local port: what a dead network looks like. No model asked.
import json, os, pathlib, re, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from experiment_11_orchestrator import stalled_mid_stream, verdict_is_substantive
home = tempfile.mkdtemp(prefix="cc2_qa_home_")
env = {k: v for k, v in os.environ.items()
       if not re.match(r"^(CLAUDE|ANTHROPIC|MCP_)", k) and not re.search(r"(KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL)", k, re.I)}
env.update(HOME=home, ANTHROPIC_API_KEY="sk-ant-api03-" + "0" * 40, ANTHROPIC_BASE_URL="http://127.0.0.1:9",
           CLAUDE_CODE_MAX_RETRIES="0", DISABLE_TELEMETRY="1", DISABLE_AUTOUPDATER="1",
           CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", HTTPS_PROXY="http://127.0.0.1:9", HTTP_PROXY="http://127.0.0.1:9",
           NO_PROXY="127.0.0.1,localhost")
r = subprocess.run(["claude", "-p", "Say hi.", "--bare", "--model", "claude-opus-4-8", "--output-format", "text",
                    "--no-session-persistence", "--setting-sources", ""], capture_output=True, text=True,
                   timeout=120, cwd=home, stdin=subprocess.DEVNULL, env=env)
out = (r.stdout or "").strip()
print(json.dumps({"exit": r.returncode, "stdout": out[:300], "stderr": (r.stderr or "")[:200],
                  "stall_marker": stalled_mid_stream(out), "substance": verdict_is_substantive(out)}, ensure_ascii=False))
