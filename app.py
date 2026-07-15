"""
NNC Q Health Questionnaire Analyzer — Local Launcher
=====================================================

Run with:

    python app.py

This single script starts both the FastAPI backend (port 7865) and the
Vite frontend dev server (port 3453), then opens the browser.

It is the local-development replacement for the Docker + PowerShell
launcher (Launch-NNC-Q.ps1). No Docker, Nginx, or Ollama required —
PDF text extraction is handled by pdfplumber.

Press Ctrl+C to stop both servers.
"""

import os
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"

BACKEND_PORT = 7865
FRONTEND_PORT = 3453
FRONTEND_URL = f"http://localhost:{FRONTEND_PORT}"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _stream(proc: subprocess.Popen, prefix: str, colour: str):
    """Continuously print a subprocess's output with a coloured prefix."""
    reset = "\033[0m"
    assert proc.stdout is not None
    for line in iter(proc.stdout.readline, ""):
        sys.stdout.write(f"{colour}[{prefix}]{reset} {line}")
        sys.stdout.flush()


def _start_backend() -> subprocess.Popen:
    """Start the FastAPI backend with uvicorn."""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(BACKEND_DIR)
    env.setdefault("BACKEND_PORT", str(BACKEND_PORT))
    env.setdefault("FRONTEND_ORIGIN", FRONTEND_URL)

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app",
         "--host", "0.0.0.0", "--port", str(BACKEND_PORT)],
        cwd=str(BACKEND_DIR),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    threading.Thread(
        target=_stream, args=(proc, "backend", "\033[36m"), daemon=True
    ).start()
    return proc


def _start_frontend() -> subprocess.Popen:
    """Start the Vite frontend dev server."""
    # Use npx so we don't require a global vite install.
    cmd = ["npx", "vite", "--port", str(FRONTEND_PORT), "--host"]
    proc = subprocess.Popen(
        cmd,
        cwd=str(FRONTEND_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        shell=True,  # needed on Windows for npx resolution
    )
    threading.Thread(
        target=_stream, args=(proc, "frontend", "\033[35m"), daemon=True
    ).start()
    return proc


def _wait_for(url: str, timeout: int = 60) -> bool:
    """Wait until a URL responds with HTTP 200."""
    import urllib.request
    import urllib.error

    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return True
        except (urllib.error.URLError, ConnectionError, OSError):
            pass
        time.sleep(1)
    return False


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 56)
    print("  NNC Q Health Questionnaire Analyzer")
    print("=" * 56)
    print()

    # --- Pre-flight checks -------------------------------------------------
    if not (BACKEND_DIR / "main.py").exists():
        print(f"ERROR: backend/main.py not found in {BACKEND_DIR}")
        sys.exit(1)

    if not (FRONTEND_DIR / "package.json").exists():
        print(f"ERROR: frontend/package.json not found in {FRONTEND_DIR}")
        sys.exit(1)

    # Ensure backend dependencies are importable
    try:
        sys.path.insert(0, str(BACKEND_DIR))
        import main  # noqa: F401  (validates imports)
    except Exception as exc:  # pragma: no cover - diagnostic only
        print(f"ERROR: backend dependencies missing or import failed: {exc}")
        print("       Install them with:  pip install -r backend/requirements.txt")
        sys.exit(1)

    # --- Start backend -----------------------------------------------------
    print(f"[1/2] Starting backend on port {BACKEND_PORT} ...")
    backend_proc = _start_backend()

    # --- Start frontend ----------------------------------------------------
    print(f"[2/2] Starting frontend on port {FRONTEND_PORT} ...")
    frontend_proc = _start_frontend()

    # --- Wait & open browser ----------------------------------------------
    print()
    print("Waiting for servers to be ready ...")
    backend_ok = _wait_for(f"http://localhost:{BACKEND_PORT}/health", timeout=60)
    frontend_ok = _wait_for(FRONTEND_URL, timeout=60)

    if backend_ok and frontend_ok:
        print(f"\n✅ Ready! Opening {FRONTEND_URL} in your browser ...")
        webbrowser.open(FRONTEND_URL)
    else:
        if not backend_ok:
            print(f"\n⚠️  Backend did not become ready on port {BACKEND_PORT}.")
        if not frontend_ok:
            print(f"\n⚠️  Frontend did not become ready on port {FRONTEND_PORT}.")
        print(f"   Open {FRONTEND_URL} manually once both servers are up.")

    print()
    print("=" * 56)
    print(f"  NNC Q is running at {FRONTEND_URL}")
    print("  Press Ctrl+C to stop both servers.")
    print("=" * 56)
    print()

    # --- Keep running until Ctrl+C ---------------------------------------
    try:
        while True:
            time.sleep(1)
            if backend_proc.poll() is not None:
                print("Backend exited. Stopping frontend ...")
                break
            if frontend_proc.poll() is not None:
                print("Frontend exited. Stopping backend ...")
                break
    except KeyboardInterrupt:
        print("\nShutting down ...")
    finally:
        for proc in (frontend_proc, backend_proc):
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
        print("Stopped. Bye!")


if __name__ == "__main__":
    main()
