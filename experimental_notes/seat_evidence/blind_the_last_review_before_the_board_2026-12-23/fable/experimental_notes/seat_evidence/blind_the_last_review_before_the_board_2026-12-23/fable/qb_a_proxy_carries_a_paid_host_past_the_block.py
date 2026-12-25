# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 59f0aa342157cda60aa806e9fa2c2570e04a04ba3d60acc564f55d70dfb657d0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. QUESTION B -- does the paid-host block see a call that goes by a proxy?

`live_dispatch_policy.install_paid_tripwire` refuses a paid host WHEN ITS NAME IS
LOOKED UP in this process. A client told to use a proxy (HTTPS_PROXY, ALL_PROXY --
httpx and urllib both read them by default) never looks the paid name up: it looks
up the PROXY and hands it the paid name inside a CONNECT line.

Nothing leaves this machine. The "proxy" is a listener on 127.0.0.1 that records
the first line it is sent and hangs up.

FALSIFIED is printed iff a request for a host in PAID_HOSTS reaches the proxy with
the block installed.
"""
import os, pathlib, socket, sys, threading
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "bench"))
from live_dispatch_policy import PAID_HOSTS, install_paid_tripwire, paid_tripwire_installed

got = []
srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(4)
port = srv.getsockname()[1]
def serve():
    while True:
        try:
            c, _ = srv.accept()
        except OSError:
            return
        c.settimeout(2)
        try:
            got.append(c.recv(200).split(b"\r\n")[0].decode("latin1"))
        except OSError:
            pass
        c.close()
threading.Thread(target=serve, daemon=True).start()

install_paid_tripwire()
assert paid_tripwire_installed()
host = "api.deepseek.com"; assert host in PAID_HOSTS

# 1. with no proxy the block does its job (no network: the lookup itself is refused)
for k in ("HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy", "HTTP_PROXY", "http_proxy"):
    os.environ.pop(k, None)
import urllib.request
try:
    urllib.request.urlopen(f"https://{host}/", timeout=3)
    direct = "NOT refused"
except Exception as e:                       # noqa: BLE001
    direct = f"{type(e).__name__}: {str(e)[:70]}"
print("no proxy   ->", direct)

# 2. with a proxy in the environment
os.environ["HTTPS_PROXY"] = f"http://127.0.0.1:{port}"
results = {}
try:
    urllib.request.urlopen(f"https://{host}/", timeout=3)
except Exception as e:                       # noqa: BLE001
    results["urllib"] = f"{type(e).__name__}: {str(e)[:60]}"
try:
    import httpx
    try:
        httpx.Client(timeout=3).get(f"https://{host}/")
    except Exception as e:                   # noqa: BLE001
        results["httpx"] = f"{type(e).__name__}: {str(e)[:60]}"
except ImportError:
    results["httpx"] = "not installed"
for k, v in results.items():
    print(f"with proxy -> {k}: {v}")
srv.close()
print("the proxy was handed:", got)
if any(host in line for line in got):
    print("a paid host's name went to the proxy and the block was never asked")
    print("FALSIFIED")
else:
    print("the block held with a proxy set")
