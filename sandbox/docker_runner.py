import subprocess
import time
from pathlib import Path


def run_tests(repo_path, timeout=120):
    repo_path = str(Path(repo_path).resolve()).replace("\\", "/")
    command = [
        "docker", "run", "--rm",
        "-v", f"{repo_path}:/code",
        "-w", "/code",
        "python:3.12-slim",
        "sh", "-c",
        "pip install pytest -q && python -m pytest -q test_practice_add.py",
    ]
    start = time.time()
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, "Tests took too long and were stopped.", timeout
    duration = time.time() - start
    output = (result.stdout + result.stderr).strip()
    return result.returncode == 0, output, duration