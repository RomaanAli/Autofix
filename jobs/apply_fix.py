from pathlib import Path
from jobs.groq_client import ask_groq


def clean_code(answer):
    text = answer.strip()
    if "<think>" in text and "</think>" in text:
        text = text.split("</think>", 1)[1].strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    return text.strip()


def apply_fix(file_path, task_text):
    file_path = Path(file_path)
    old_code = file_path.read_text()
    prompt = (
        "You are fixing one Python file.\n"
        f"Task: {task_text}\n\n"
        "Here is the current file:\n"
        f"{old_code}\n\n"
        "Return ONLY the full new file. No explanation. No markdown fences."
    )
    answer = ask_groq(prompt)
    new_code = clean_code(answer)
    file_path.write_text(new_code)
    return new_code