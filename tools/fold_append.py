import pathlib
import subprocess

FILES = ["00_admin/SOURCES.md", "00_admin/GRAB-LIST.md", "00_admin/GITHUB-MINES.md"]
MARK = "Not sure which list you want?"
TAIL = " Not sure which list you want? That link is the way back."

for f in FILES:
    p = pathlib.Path(f)
    lines = p.read_text(encoding="utf-8").split("\n")
    i = next(k for k, line in enumerate(lines) if line.startswith(MARK))
    assert lines[i - 1] == "" and lines[i + 1] == "", f
    del lines[i]
    del lines[i]
    del lines[i - 1]
    lines[i - 2] += TAIL
    text = "\n".join(lines)
    assert text.count(MARK) == 1, f
    p.write_text(text, encoding="utf-8")
    print("folded", f)


def run(*args):
    done = subprocess.run(args, capture_output=True, text=True)
    print(done.stdout, done.stderr)
    done.check_returncode()


run("git", "config", "user.name", "store-bot")
run("git", "config", "user.email", "store-bot@users.noreply.github.com")
run("git", "add", "-A")
run("git", "commit", "-m", "Fold the back link into the appendix quote")
run("git", "rm", "-q", "tools/fold_append.py", ".github/workflows/fold-append.yml")
run("git", "commit", "-m", "Remove the one-shot fold scaffolding")
run("git", "push", "origin", "HEAD:main")
