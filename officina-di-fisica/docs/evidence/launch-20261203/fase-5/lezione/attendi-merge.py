"""Run the browser and paper replay only after the coordinator records the integrated SHA."""
import json
from pathlib import Path
import subprocess
import sys
import time

lesson = Path(__file__).resolve().parent
phase, coordination = lesson.parent, lesson.parent / 'regia'
repo = phase.parent / 'repo'
package, output = repo / 'officina-di-fisica', lesson / 'merge'
marker = coordination / 'sha-merge'
while not marker.is_file():
    time.sleep(20)
sha = marker.read_text().strip()
assert json.loads((coordination / 'canone.json').read_text())['product'] == sha

def git(*args):
    return subprocess.check_output(['git', *args], cwd=repo, text=True).strip()

assert git('rev-parse', 'HEAD') == sha and not git('status', '--porcelain')
head = json.loads((lesson / 'head/lezione.json').read_text())
assert sha != head['sha'] and git('rev-parse', 'HEAD^{tree}') == head['tree']
subprocess.run(['git','merge-base','--is-ancestor',head['sha'],sha], cwd=repo, check=True)
output.mkdir(exist_ok=True)
subprocess.run(['node',str(lesson / 'prova-lezione.mjs'),str(output),str(package)], check=True)
subprocess.run(['node',str(lesson / 'controlli.mjs'),str(package),str(output)], check=True)
subprocess.run([sys.executable,str(lesson / 'carte.py'),str(output)], check=True)
actual = json.loads((output / 'lezione.json').read_text())
assert actual['sha'] == sha and actual['checkoutClean']
print('Riapertura e carta sul merge',sha,flush=True)
