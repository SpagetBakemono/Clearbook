"""
Clearbook's Mac launcher (the entry point of the double-clickable app).

Double-click: start Clearbook on this computer (bound to 127.0.0.1, so
nothing outside this Mac can reach it) and open it in the default browser.
Double-click again while it's running: just open the browser again.
Quit from the app's own Quit button.
"""
import json
import os
import sys
import threading
import urllib.request
import webbrowser

PORTS = range(8736, 8746)  # first free one wins; the browser follows


def running_port() -> int | None:
    """The port an already-running Clearbook answers on, if any."""
    for port in PORTS:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=0.4) as r:
                if json.loads(r.read()).get("app") == "clearbook":
                    return port
        except Exception:
            continue
    return None


def free_port() -> int:
    import socket

    for port in PORTS:
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError("No free port for Clearbook (8736-8745 are all in use).")


def main() -> None:
    port = running_port()
    if port:
        webbrowser.open(f"http://127.0.0.1:{port}/")
        return

    from app.local import data_dir, prepare_environment

    prepare_environment()
    if getattr(sys, "frozen", False):
        # A double-clicked app has no terminal: keep a log next to the data.
        log = open(data_dir() / "clearbook.log", "a", buffering=1)
        sys.stdout = sys.stderr = log

    import uvicorn

    from app.main import app

    port = free_port()
    threading.Timer(1.0, lambda: webbrowser.open(f"http://127.0.0.1:{port}/")).start()
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    main()
