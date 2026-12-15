"""Exercise CounterCheck in a private, local-only Chromium test profile.

Only the inspected page's fetches and websocket origins are audited. The proxy
and resolver flags add protection in that browser. They do not isolate other
processes, prove OS-level denial or change machine settings.
"""

import argparse
import base64
import json
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import ProxyHandler, build_opener

from websockets.sync.client import connect

from countercheck.config import ROOT
from countercheck.reporting import points, primary, validate
from countercheck.storage import now, read, sha

BODY = "(document.body?.innerText ?? '')"
SLIDERS = "Array.from(document.querySelectorAll('input[type=range]'))"
RUN = "Array.from(document.querySelectorAll('button')).find(b=>b.innerText.trim()==='Run analysis')"


class Page:
    def __init__(self, ws, log, output, allowed):
        self.ws, self.log, self.output, self.allowed = ws, log, output, allowed
        self.serial = 0

    def send(self, method, **params):
        self.serial += 1
        self.ws.send(json.dumps(dict(id=self.serial, method=method, params=params)))
        return self.serial

    def call(self, method, **params):
        current = self.send(method, **params)
        while True:
            message = json.loads(self.ws.recv(timeout=20))
            if "error" in message:
                raise RuntimeError(message["error"])
            if message.get("id") == current:
                return message["result"]
            event = message.get("method")
            detail = message.get("params", {})
            if event == "Fetch.requestPaused":
                url = detail["request"]["url"]
                if url.startswith((self.allowed, "data:", "blob:" + self.allowed)):
                    self.send("Fetch.continueRequest", requestId=detail["requestId"])
                    self.log["allowed_fetches"] += 1
                else:
                    self.log["blocked_origins"].append(urlparse(url).netloc)
                    self.send(
                        "Fetch.failRequest",
                        requestId=detail["requestId"],
                        errorReason="BlockedByClient",
                    )
            if event == "Network.webSocketCreated":
                parsed = urlparse(detail["url"])
                self.log["websocket_origins"].append(parsed.netloc)
                if parsed.netloc != urlparse(self.allowed).netloc:
                    raise RuntimeError("Unexpected websocket origin")

    def js(self, expression):
        response = self.call("Runtime.evaluate", expression=expression, returnByValue=True)
        if "exceptionDetails" in response:
            raise RuntimeError(
                response["exceptionDetails"]
                .get("exception", {})
                .get("description", response["exceptionDetails"]["text"])
            )
        return response["result"].get("value")

    def wait(self, check, timeout=50):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if self.js(check):
                return
            time.sleep(0.15)
        self.capture("timeout")
        raise TimeoutError(f"Did not reach {check}. See timeout screenshot.")

    def text(self, phrase):
        self.wait(f"{BODY}.includes({json.dumps(phrase)})")

    def capture(self, name):
        shot = self.call("Page.captureScreenshot", format="png")
        (self.output / (name + ".png")).write_bytes(base64.b64decode(shot["data"]))
        (self.output / (name + ".txt")).write_text(self.js(BODY))

    def change(self, label, key, code):
        slider = f"{SLIDERS}.find(s=>s.closest('[data-testid=stSlider]').innerText.includes({json.dumps(label)}))"
        self.wait(f"Boolean({slider})")
        old = self.js(f"{slider}.value")
        self.js(f"{slider}.focus()")
        if not self.js(f"document.activeElement==={slider}"):
            raise ValueError(f"Slider did not accept keyboard focus for {label}")
        for event in ("keyDown", "keyUp"):
            self.call(
                "Input.dispatchKeyEvent", type=event, key=key, code=key, windowsVirtualKeyCode=code
            )
        self.wait(f"{slider}.value!=={json.dumps(old)}", 5)
        time.sleep(0.8)
        self.log["controls"][label] = [old, self.js(f"{slider}.value")]


def dashboard(page):
    page.text("Ready to run")
    page.wait(f"Boolean({RUN}) && {SLIDERS}.length>0")
    page.capture("ready")
    page.change("Heavy users before", "ArrowRight", 39)
    page.js(f"{RUN}.click()")
    page.text("DR target − reference")
    page.text("Computed · seed")
    page.capture("fresh")
    text = page.js(BODY)
    for path in (ROOT / "artifacts/dashboard").glob("*/run.json"):
        record = read(path)
        if record["run_id"] in text:
            validate(record)
            break
    else:
        raise ValueError("No matching new run ID")
    expected = [points(record["naive"]["gap"]), points(primary(record)["uplift"])]
    if not all(value in text for value in expected):
        raise ValueError("Dashboard values differ from the run record")
    page.log.update(
        fresh=record["run_id"],
        metrics=expected,
        record=str(path),
        seed=record["provenance"]["seeds"]["master"],
    )
    page.js(f"{RUN}.click()")
    page.text("Cached · seed")
    page.text(record["run_id"])
    page.capture("cached")
    page.log["cached"] = record["run_id"]
    page.js(
        "Array.from(document.querySelectorAll('summary')).find(s=>s.innerText.includes('Logging and reward')).click()"
    )
    page.change("Hidden effect on assignment", "End", 35)
    page.text("Settings changed")
    page.change("Hidden effect on reward", "End", 35)
    page.js(f"{RUN}.click()")
    page.text("No reliable verdict")
    page.text("Injected confounding")
    page.capture("abstained")
    page.log["abstention"] = "Injected confounding"
    page.js(
        "Array.from(document.querySelectorAll('label')).find(e=>e.innerText.trim()==='Real-data evaluation').click()"
    )
    page.text("Open Bandit Dataset")
    for direction in ["random_to_bts", "bts_to_random"]:
        if direction == "bts_to_random":
            page.js("document.querySelector('[data-testid=stSelectbox] input').focus()")
            for key, number in [("ArrowDown", 40), ("End", 35), ("Enter", 13)]:
                for event in ("keyDown", "keyUp"):
                    page.call(
                        "Input.dispatchKeyEvent",
                        type=event,
                        key=key,
                        code=key,
                        windowsVirtualKeyCode=number,
                    )
                time.sleep(0.2)
        path = ROOT / "artifacts/obd" / direction / "run.json"
        if path.exists():
            record = read(path)
            page.text(record["run_id"])
            if record["status"] == "completed":
                page.text("Observed on-policy reference")
            page.log[direction] = [record["run_id"], record["status"]]
        else:
            page.text("No saved result")
            page.log[direction] = "missing"
        page.capture(direction)

    # Stay on BTS → Random. The last saved campaign is women when F01 is present.
    full = ROOT / "artifacts/full-study/women/bts_to_random/run.json"
    if full.exists():
        page.js("document.querySelectorAll('[data-testid=stSelectbox] input')[1].focus()")
        for key, number in [("ArrowDown", 40), ("End", 35), ("Enter", 13)]:
            for event in ("keyDown", "keyUp"):
                page.call(
                    "Input.dispatchKeyEvent",
                    type=event,
                    key=key,
                    code=key,
                    windowsVirtualKeyCode=number,
                )
            time.sleep(0.2)
        record = read(full)
        validate(record)
        page.text(record["run_id"])
        page.text(points(primary(record)["uplift"]))
        page.text("No reliable verdict")
        page.capture("full_release")
        page.log["full_release"] = record["run_id"]
    page.js(
        "Array.from(document.querySelectorAll('label')).find(e=>e.innerText.trim()==='Study results').click()"
    )
    page.text("Can we recover a decision?")
    page.text("49.69")
    page.text("45.51%")
    page.text("Download study results")
    page.capture("study_results")
    page.log["study_results_sha256"] = sha((ROOT / "docs/STUDY_RESULTS.md").read_bytes())


@contextmanager
def browser(log, output):
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise FileNotFoundError("Chrome or Chromium required for the browser check")
    log["version"] = subprocess.check_output([chrome, "--version"], text=True).strip()
    with tempfile.TemporaryDirectory() as temp, socket.socket() as sink:
        # Reserve a local proxy port without listening. Only loopback bypasses it.
        sink.bind(("127.0.0.1", 0))
        args = [
            chrome,
            "--headless",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-quic",
            "--proxy-server=http://127.0.0.1:" + str(sink.getsockname()[1]),
            "--proxy-bypass-list=localhost;127.0.0.1",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1",
            "--remote-debugging-port=0",
            "--user-data-dir=" + temp,
            "--window-size=1440,1100",
            "about:blank",
        ]
        log["browser_args"] = args
        with (output / "chrome.log").open("wb") as errors:
            process = subprocess.Popen(args, stdout=errors, stderr=subprocess.STDOUT)
            try:
                port_file = Path(temp) / "DevToolsActivePort"
                for _ in range(150):
                    if port_file.exists():
                        break
                    if process.poll() is not None:
                        raise RuntimeError("Browser exited before startup")
                    time.sleep(0.1)
                port = int(port_file.read_text().splitlines()[0])
                url = f"http://127.0.0.1:{port}/json/list"
                with build_opener(ProxyHandler({})).open(url, timeout=10) as response:
                    tab = next(
                        t
                        for t in json.load(response)
                        if t["type"] == "page" and t["url"] == "about:blank"
                    )
                with connect(tab["webSocketDebuggerUrl"], proxy=None, max_size=20_000_000) as ws:
                    yield ws
            finally:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                log["browser_stopped"] = process.returncode


def main():
    args = argparse.ArgumentParser(description=__doc__)
    source = args.add_mutually_exclusive_group(required=True)
    source.add_argument("--url")
    source.add_argument("--report", type=Path)
    args.add_argument("--output", type=Path, required=True)
    a = args.parse_args()
    if a.url:
        parsed = urlparse(a.url)
        if (
            parsed.scheme != "http"
            or parsed.hostname not in {"localhost", "127.0.0.1"}
            or parsed.path not in ("", "/")
            or parsed.username
            or parsed.query
            or parsed.fragment
        ):
            args.error("Use only the local CounterCheck URL")
    target = a.url.rstrip("/") + "/" if a.url else a.report.resolve().as_uri()
    a.output.mkdir(parents=True, exist_ok=False)
    log = dict(
        start=now(),
        command=sys.argv,
        platform=platform.platform(),
        target=target,
        lock_sha256=sha((ROOT / "uv.lock").read_bytes()),
        controls={},
        allowed_fetches=0,
        blocked_origins=[],
        websocket_origins=[],
        scope=__doc__,
        status="failed",
    )
    try:
        with browser(log, a.output) as ws:
            page = Page(ws, log, a.output, target)
            page.call("Page.enable")
            page.call("Network.enable")
            page.call("Fetch.enable", patterns=[{"urlPattern": "*"}])
            page.call("Page.navigate", url=target)
            if a.url:
                dashboard(page)
            else:
                record = read(a.report.parent / "run.json")
                validate(record)
                page.text(record["run_id"])
                page.text(points(primary(record)["uplift"]))
                page.wait(
                    "document.images.length>0 && Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)"
                )
                page.capture("standalone")
                log["report_id"] = record["run_id"]
                log["loaded_images"] = page.js("document.images.length")
        if log["blocked_origins"]:
            raise ValueError("Unexpected external fetches were denied")
        log["status"] = "passed"
    except Exception as error:
        log["error"] = str(error)
        raise
    finally:
        log["end"] = now()
        (a.output / "evidence.json").write_text(json.dumps(log, indent=2))
        print(json.dumps(log))


if __name__ == "__main__":
    main()
