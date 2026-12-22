r"""Build the book (A4, paged). Run from lecture-notes/.

  python build.py           # latexmk -> build/main.pdf, copied to build/book.pdf (what sync-pdfs.ps1 copies)
  python build.py public    # PUBLIC A4 book (nothing personal): build/public/ -> build/book-a4.pdf

Check afterwards:  grep -E "\.tex:[0-9]+:|undefined|Overfull" build/main.log
The title page shows the version: number of commits + short hash, and the build date
(build/version.tex; a "+" marks uncommitted changes).
(The continuous-scroll build, scroll.py, was dropped on 2026-12-22.)
"""
import datetime, os, shutil, subprocess, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))


def git(*args):
    try:
        return subprocess.run(['git', *args], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ''


n, sha, dirty = git('rev-list', '--count', 'HEAD'), git('rev-parse', '--short', 'HEAD'), git('status', '--porcelain', '--untracked-files=no', '--', '.')
version = f"{n or '?'}{'+' if dirty else ''}" + (f" ({sha})" if sha else '')
os.makedirs('build', exist_ok=True)
with open('build/version.tex', 'w', encoding='utf-8') as f:
    f.write('\\def\\notesversion{%s}\\def\\notesdate{%s}\n' % (version, datetime.date.today().strftime('%d %B %Y').lstrip('0')))


def public():
    # own output folder: the \include d chapters write their .aux next to the output, the study build must not see them
    for d in ('', 'chapters', 'appendices'):
        os.makedirs(os.path.join('build', 'public', d), exist_ok=True)
    code = subprocess.call(['latexmk', '-pdf', '-outdir=build/public', '-interaction=nonstopmode', '-file-line-error', 'main-a4.tex'])
    if code == 0:
        shutil.copyfile('build/public/main-a4.pdf', 'build/book-a4.pdf')
        print('-> build/book-a4.pdf')
    return code


if sys.argv[1:] == ['public']:
    sys.exit(public())
code = subprocess.call(['latexmk', '-pdf', '-outdir=build', '-interaction=nonstopmode', '-file-line-error', 'main.tex'])
if code == 0:
    try:
        shutil.copyfile('build/main.pdf', 'build/book.pdf')
    except OSError as e:
        print(f'Could not update build/book.pdf: {e}')
sys.exit(code)
