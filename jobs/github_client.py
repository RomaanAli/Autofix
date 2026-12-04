import subprocess
from pathlib import Path


def clone_repo(repo_url, token, dest_path):
    dest_path = Path(dest_path)
    if dest_path.exists():
        return str(dest_path)
    authed_url = repo_url.replace("https://", f"https://{token}@")
    result = subprocess.run(
        ["git", "clone", authed_url, str(dest_path)],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError("Clone failed. Check the repo name and your internet.")
    subprocess.run(
        ["git", "-C", str(dest_path), "remote", "set-url", "origin", repo_url],
        check=True, capture_output=True, text=True,
    )
    return str(dest_path)


def list_python_files(folder):
    folder = Path(folder)
    found = []
    for path in folder.rglob("*.py"):
        if ".git" in path.parts or "__pycache__" in path.parts or "venv" in path.parts:
            continue
        found.append(str(path.relative_to(folder)))
    return sorted(found)