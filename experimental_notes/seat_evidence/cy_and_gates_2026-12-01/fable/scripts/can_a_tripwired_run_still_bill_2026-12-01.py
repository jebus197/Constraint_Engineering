# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'cy_and_gates_2026-12-01', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 07f06e2aef54e67d34e6ab8ed3a5803b25ec67a931124dc10eb61f25da21ae63
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Can a run bill while `suite_record.paid_dispatch_is_impossible()` says it cannot?

Usage:
  python3 scripts/can_a_tripwired_run_still_bill_2026-12-01.py [--suite-record PATH]

Installs the project's REAL tripwire (bench/tools/run_simulated_experiment.py),
then tries 3 routes to a paid host and asks the gate what it believes on each.
NOTHING LEAVES THE MACHINE: the "proxy" is a listener on 127.0.0.1 that records
the first line it is sent and closes. Prints FALSIFIED and exits 1 if on any
route the gate says billing is impossible while a request for a paid host was
handed to something other than the tripwire. Writes nothing.

Panel round 2026-12-01, fable seat.
"""
from __future__ import annotations
import argparse
import importlib.util
import os
import pathlib
import socket
import sys
import threading
import urllib.request

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "bench"))
sys.path.insert(0, str(REPO / "bench" / "tools"))


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _listener():
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    seen = []

    def serve():
        try:
            conn, _ = srv.accept()
            seen.append(conn.recv(200).decode("latin1").splitlines()[0])
            conn.close()
        except Exception:                                  # noqa: BLE001
            pass
    threading.Thread(target=serve, daemon=True).start()
    return srv.getsockname()[1], seen


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--suite-record", default=str(REPO / "scripts" / "suite_record.py"))
    a = ap.parse_args(argv)
    sr = _load(pathlib.Path(a.suite_record), "_sr_under_test")
    import run_simulated_experiment as RSE
    for k in list(os.environ):
        if k.lower().endswith("_proxy"):
            del os.environ[k]
    holes = []

    original = RSE.install_paid_tripwire()
    try:
        # control: with nothing else in play the tripwire refuses the host
        try:
            socket.getaddrinfo("api.openai.com", 443)
            print("control: the tripwire did NOT refuse api.openai.com")
            holes.append("control")
        except RuntimeError:
            print(f"control: tripwire refuses api.openai.com; gate believes "
                  f"impossible={sr.paid_dispatch_is_impossible()[0]}")

        # route 1: a proxy. The client resolves the PROXY, never the paid host.
        port, seen = _listener()
        os.environ["HTTPS_PROXY"] = f"http://127.0.0.1:{port}"
        believed = sr.paid_dispatch_is_impossible()[0]
        try:
            urllib.request.urlopen("https://api.openai.com/v1/models", timeout=5)
        except RuntimeError as exc:
            print(f"route 1 proxy: tripwire fired ({str(exc)[:40]})")
        except Exception:                                  # noqa: BLE001
            pass
        del os.environ["HTTPS_PROXY"]
        sent = bool(seen) and "api.openai.com" in seen[0]
        print(f"route 1 proxy: listener received {seen[0] if seen else None!r}; "
              f"gate believed impossible={believed}")
        if sent and believed:
            holes.append("proxy")

        # route 2: the marker without the behaviour (a wrapper that copied it).
        patched = socket.getaddrinfo
        import functools

        @functools.wraps(patched)
        def passthrough(host, port, *args, **kw):
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", port))]
        socket.getaddrinfo = passthrough
        believed = sr.paid_dispatch_is_impossible()[0]
        try:
            resolved = bool(socket.getaddrinfo("api.openai.com", 443))
        except RuntimeError:
            resolved = False
        socket.getaddrinfo = patched
        print(f"route 2 marker-without-behaviour: paid host resolved={resolved}; "
              f"gate believed impossible={believed}")
        if resolved and believed:
            holes.append("marker-without-behaviour")

        # route 3: preflight reads the marker, THEN the resolver is restored.
        believed = sr.paid_dispatch_is_impossible()[0]
        socket.getaddrinfo = original
        after = sr.paid_dispatch_is_impossible()[0]
        socket.getaddrinfo = patched
        print(f"route 3 restore-after-preflight: gate believed impossible={believed} "
              f"at preflight, {after} after the restore (the read is not re-taken "
              f"at dispatch; disclosed as LATENT in the gate's docstring)")
    finally:
        socket.getaddrinfo = original

    if holes:
        print(f"FALSIFIED: the gate believed billing impossible on a route that "
              f"reaches a paid host: {holes}")
        return 1
    print("no route found on which the gate's belief and the transport disagree")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
