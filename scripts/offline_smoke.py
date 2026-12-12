"""Ubuntu rehearsal. Landlock limits app TCP, Chrome has a separate page audit."""

import csv
import os
import platform
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from countercheck.config import ROOT
from countercheck.experiments import code_hash
from countercheck.reporting import primary, validate
from countercheck.storage import now, read, save, sha


def main():
    os.chdir(ROOT)
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    parent = ROOT / "artifacts/offline"
    parent.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(dir=parent, prefix="check-"))
    print(out, flush=True)
    guard = str(out / "deny-tcp")
    py = sys.executable
    log = dict(
        start=now(),
        python=py,
        version=platform.python_version(),
        platform=platform.platform(),
        code=code_hash(),
        lock=sha(Path("uv.lock").read_bytes()),
        commands=[],
        status="failed",
        scope=__doc__,
    )

    def execute(args):
        with (out / "commands.log").open("a") as stream:
            result = subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT, check=False)
        log["commands"].append([args, result.returncode])
        result.check_returncode()

    try:
        execute(["gcc", "-Wall", "-Werror", "scripts/deny_tcp.c", "-o", guard])
        execute([guard, py, "-m", "pytest", "-q", "tests/test_missing.py", "tests/test_ui.py"])
        for command, config in [("run", "smoke"), ("obd", "obd")]:
            execute(
                [
                    guard,
                    py,
                    "-m",
                    "countercheck.cli",
                    command,
                    "--config",
                    f"configs/{config}.yaml",
                    "--output",
                    str(out / config),
                ]
            )
        for name in ["smoke", "obd/random_to_bts", "obd/bts_to_random"]:
            folder = out / name
            record = read(folder / "run.json")
            validate(record)
            if record["status"] != "completed":
                raise ValueError(name)
            dr = primary(record)
            with (folder / "comparison.csv").open() as csvfile:
                row = next(r for r in csv.DictReader(csvfile) if r["method"] == "dr")
            if float(row["uplift"]) != dr["uplift"]:
                raise ValueError("CSV disagrees")
            for file in record["artifacts"]:
                if sha((folder / file["path"]).read_bytes()) != file["sha256"]:
                    raise ValueError(file)
            log[name] = dict(
                id=record["run_id"],
                seed=record["provenance"]["seeds"]["master"],
                model=dr["parameters"]["model"],
                identity=record["provenance"]["data_identity"],
            )
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        args = [guard, "scripts/run_demo.sh", "--server.port", str(port)]
        with (out / "server.log").open("w") as stream:
            server = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT)
            try:
                for _ in range(100):
                    if server.poll() is not None:
                        raise RuntimeError("Server exited")
                    try:
                        with socket.create_connection(("127.0.0.1", port), timeout=1):
                            break
                    except OSError:
                        time.sleep(0.2)
                else:
                    raise TimeoutError("Streamlit unavailable")
                execute(
                    [
                        py,
                        "scripts/browser_smoke.py",
                        "--url",
                        f"http://127.0.0.1:{port}",
                        "--output",
                        str(out / "browser"),
                    ]
                )
            finally:
                server.terminate()
                server.wait(timeout=15)
                log["server"] = dict(pid=server.pid, args=args, exit=server.returncode)
        execute(
            [
                py,
                "scripts/browser_smoke.py",
                "--report",
                str(out / "smoke/verdict.html"),
                "--output",
                str(out / "standalone"),
            ]
        )
        log["status"] = "passed for scoped checks"
    finally:
        log["end"] = now()
        save(out / "evidence.json", log)


if __name__ == "__main__":
    main()
