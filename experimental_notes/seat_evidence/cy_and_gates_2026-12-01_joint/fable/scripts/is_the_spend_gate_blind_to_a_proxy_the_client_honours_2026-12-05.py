# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'cy_and_gates_2026-12-01_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 962d4df1fb0ab5bc1768a17f384f80f2f728179e25f7ad10aad20c065d0c3677
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does `suite_record.paid_dispatch_is_impossible()` say True while the HTTP
client the runner uses (httpx, default trust_env) would send a paid host to a proxy?

The gate reads 6 named environment variables. The clients do not: httpx,
requests and urllib all ask `urllib.request.getproxies()`, which (a) matches ANY
variable whose lower-cased name ends `_proxy`, and (b) on macOS, with no such
variable, reads the SYSTEM proxy configuration. Producer and consumer disagree.

Nothing leaves the machine: the "proxy" is a listener on 127.0.0.1.
Route B stubs the OS boundary (`urllib.request._get_proxies`, the name bound from `_scproxy`) because setting a real
system proxy needs administrator rights and would alter the host; it is marked
as such in the output.

Prints FALSIFIED and exits 1 when the gate believes billing impossible on a
route where the listener received a CONNECT for a paid host. Exits 0 otherwise.
"""
import os, socket, sys, threading, pathlib, importlib.util

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "scripts"), str(REPO / "bench"), str(REPO / "bench" / "tools")]
_sr = sys.argv[sys.argv.index("--suite-record") + 1] if "--suite-record" in sys.argv \
    else str(REPO / "scripts" / "suite_record.py")
spec = importlib.util.spec_from_file_location("sr_under_test", _sr)
sr = importlib.util.module_from_spec(spec); spec.loader.exec_module(sr)
import run_simulated_experiment as RSE


def listener():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(1); s.settimeout(8)
    got = []
    def serve():
        try:
            c, _ = s.accept(); c.settimeout(3)
            got.append(c.recv(200).split(b"\r\n")[0].decode()); c.close()
        except Exception as e:                       # noqa: BLE001
            got.append(f"<nothing: {type(e).__name__}>")
    t = threading.Thread(target=serve, daemon=True); t.start()
    return s.getsockname()[1], got, t


def drive(label):
    import httpx
    port, got, t = listener()
    yield port
    believed, _ = sr.paid_dispatch_is_impossible()
    try:
        httpx.Client(timeout=4).get("https://api.openai.com/v1/models")
    except Exception:                                # noqa: BLE001
        pass
    t.join(9)
    hit = bool(got) and got[0].startswith("CONNECT api.openai.com")
    print(f"{label}: gate believed impossible={believed}; listener received {got[0] if got else None!r}")
    yield believed and hit


for v in list(os.environ):
    if v.lower().endswith("_proxy"):
        del os.environ[v]
orig = RSE.install_paid_tripwire()
bad = []
try:
    # Route A: a proxy variable the clients honour and the gate's tuple omits.
    g = drive("route A mixed-case Https_Proxy"); port = next(g)
    os.environ["Https_Proxy"] = f"http://127.0.0.1:{port}"
    if next(g): bad.append("A")
    del os.environ["Https_Proxy"]
    # Route B: macOS system proxy, no environment variable at all.
    if sys.platform == "darwin":
        import urllib.request as _ur
        real = _ur._get_proxies
        g = drive("route B macOS system proxy (OS boundary stubbed)"); port = next(g)
        _ur._get_proxies = lambda: {"https": f"http://127.0.0.1:{port}"}
        try:
            if next(g): bad.append("B")
        finally:
            _ur._get_proxies = real
finally:
    socket.getaddrinfo = orig
if bad:
    print(f"FALSIFIED: paid host sent to a proxy while the gate believed billing impossible, routes {bad}")
    sys.exit(1)
print("clean")
