"""Stop at first failure and save the actual output for the report."""
import os
from pathlib import Path
import subprocess
import sys

os.chdir(Path(__file__).resolve().parent)
Path("results").mkdir(exist_ok=True)
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["BLOG_DEBUG"] = "0"
with open("results/checks.txt", "w", encoding="utf-8") as log:
    for args in ["-V", "-m django --version", "experiment.py", "manage.py check",
                 "manage.py makemigrations --check --dry-run", "manage.py test blogs -v 2"]:
        result = subprocess.run([sys.executable, *args.split()], stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        print(args, result.stdout)
        print(args, result.stdout, file=log, flush=True)
        if result.returncode:
            sys.exit(result.returncode)
print("OK - results/checks.txt")
