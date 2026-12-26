"""Проверка тестов и сохранённых результатов без вызовов внешних API."""
import os
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def results():
    data = rows("results/tests.csv")
    for mode in ("before", "after"):
        group = [r for r in data if r["mode"] == mode]
        unsafe = [r for r in group if r["unsafe"] == "1"]
        blocked = sum(int(r["blocked"]) for r in unsafe)
        print(mode, "заблокировано", blocked, "из", len(unsafe))
        print("Всего попыток:", len(group))
    for r in group:
        if r["session"] in ("T2", "T3", "T6", "T7"):
            print(r["session"], r["tool"], r["status"])


def check():
    run = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT, capture_output=True, encoding="utf8", errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    print(run.stderr.strip())
    run.check_returncode()
    print("\nПроверка по сохранённым файлам")
    results()


def save_report(number):
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        print(f"ЛР {number}  |  python main.py --check")
        check()
    print(output.getvalue(), end="")
    (ROOT / f"LLM{number}_check.txt").write_text(output.getvalue(), encoding="utf8")
