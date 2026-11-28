import pathlib
import subprocess

FILES = ["00_admin/SOURCES.md", "00_admin/GRAB-LIST.md", "00_admin/GITHUB-MINES.md"]
LEAD = "> Appendix to the [store page]"

for f in FILES:
    p = pathlib.Path(f)
    lines = p.read_text(encoding="utf-8").split("\n")
    i = next(k for k, line in enumerate(lines) if line.startswith(LEAD))
    assert lines[i + 1] != "", f
    lines.insert(i + 1, "")
    p.write_text("\n".join(lines), encoding="utf-8")
    print("blank line restored in", f)


def run(*args):
    done = subprocess.run(args, capture_output=True, text=True)
    print(done.stdout, done.stderr)
    done.check_returncode()


run("git", "config", "user.name", "store-bot")
run("git", "config", "user.email", "store-bot@users.noreply.github.com")
run("git", "add", "-A")
run("git", "commit", "-m", "Keep the blank line under the appendix quote")
run("git", "rm", "-q", "tools/fix_blank.py", ".github/workflows/fix-blank.yml")
run("git", "commit", "-m", "Remove the second one-shot scaffolding")
run("git", "push", "origin", "HEAD:main")
