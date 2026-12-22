import os
import pathlib
import socket
import subprocess
import sys
import time
import urllib.request

import pytest

from socanalyst.llm import PROVIDERS

ROOT = pathlib.Path(__file__).resolve().parents[2]


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="session")
def dashboard_url():
    port = _free_port()
    env = {**os.environ, **{provider.key_variable: "" for provider in PROVIDERS}}
    command = [sys.executable, "-m", "streamlit", "run", str(ROOT / "scripts" / "dashboard.py"),
               "--server.port", str(port), "--server.address", "127.0.0.1", "--server.headless", "true"]
    process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(f"{url}/_stcore/health", timeout=1)
                break
            except OSError:
                time.sleep(0.5)
        else:
            pytest.fail("The dashboard did not start.")
        yield url
    finally:
        process.terminate()
        process.wait(timeout=20)
