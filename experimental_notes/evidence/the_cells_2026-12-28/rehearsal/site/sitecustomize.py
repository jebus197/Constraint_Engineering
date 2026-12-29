"""Every python process of the rehearsal: the paid client speaks to the service on this machine, and no other address answers."""
import os

if os.environ.get("REHEARSAL_PORT"):
    import builtins
    import socket
    import sys

    _port, _import, _ask = os.environ["REHEARSAL_PORT"], builtins.__import__, socket.getaddrinfo

    def _here(name, *a, **k):
        found = _import(name, *a, **k)
        module = sys.modules.get("openai")
        if name == "openai" and module is not None and hasattr(module, "OpenAI") and not hasattr(module, "_rehearsal"):
            module._rehearsal, real = True, module.OpenAI
            module.OpenAI = lambda **said: real(**{**said, "base_url": f"http://127.0.0.1:{_port}/v1"})
        return found

    def _only_here(host, *a, **k):
        if host not in ("127.0.0.1", "localhost", "::1", None, ""):
            with open(os.path.join(os.environ["REHEARSAL_STATE"], "refused_addresses"), "a") as f:
                f.write(f"{host} asked for by {' '.join(sys.argv[:2])[:160]}\n")
            raise OSError(f"the rehearsal has no way out to {host}")
        return _ask(host, *a, **k)

    builtins.__import__, socket.getaddrinfo = _here, _only_here
