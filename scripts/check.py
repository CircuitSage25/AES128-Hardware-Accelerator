"""Check the measured run against the published result and exercise the checker."""
from pathlib import Path
import re
import subprocess as sp
from tempfile import TemporaryDirectory

readme = Path('README.md').read_text()
for link in re.findall(r'\]\(([^)]+)\)', readme):
    if not link.startswith(('https://', '#')):
        assert Path(link).is_file(), link
for image in ('simulation.png', 'gtkwave.png'):
    assert (Path('results') / image).read_bytes().startswith(b'\x89PNG')
assert Path('build/trace.vcd').stat().st_size > 300
assert Path('build/summary.txt').read_bytes() == Path('results/summary.txt').read_bytes()

# Feed the same simulator one deliberately wrong expected bit. Use an isolated
# working directory so an interrupted negative test cannot damage the good run.
with TemporaryDirectory() as directory:
    work = Path(directory)
    (work / 'build').mkdir()
    rows = Path('build/vectors.txt').read_text().splitlines()
    fields = rows[3].split()
    fields[-1] = format(int(fields[-1], 16) ^ 1, 'x')
    rows[3] = ' '.join(fields)
    (work / 'build/vectors.txt').write_text('\n'.join(rows) + '\n')
    bad = sp.run(['vvp', Path('build/rtl').resolve()], cwd=work,
                 stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=10)
    assert bad.returncode and 'Mismatch cycle=4' in bad.stdout, bad.stdout
print('PASS incorrect expected bit rejected at cycle 4')
print('PASS local links, trace and published summary')
