"""Build the standalone textbook without overwriting the earlier guide."""
from pathlib import Path
import shutil, subprocess, tempfile
root=Path(__file__).resolve().parent
latexmk=shutil.which('latexmk') or '/Library/TeX/texbin/latexmk'
if not Path(latexmk).exists():
    raise SystemExit('Install TeX Live/MacTeX with XeLaTeX and latexmk first.')
with tempfile.TemporaryDirectory(prefix='csc5041-textbook-') as tmp:
    command=[latexmk,'-xelatex','-interaction=nonstopmode','-halt-on-error',f'-outdir={tmp}','main.tex']
    run=subprocess.run(command,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    log=run.stdout
    if Path(tmp,'main.log').exists():
        log+='\n--- TeX diagnostic log ---\n'+Path(tmp,'main.log').read_text(errors='replace')
    (root/'notes').mkdir(exist_ok=True)
    (root/'notes/build.log').write_text(log)
    if run.returncode:
        raise SystemExit('Build failed; see notes/build.log')
    for marker in ['Missing character:', 'Overfull \\hbox', 'Overfull \\vbox', 'There were undefined references']:
        if marker in Path(tmp,'main.log').read_text(errors='replace'):
            raise SystemExit('Layout/reference diagnostic requires review: '+marker)
    out=root/'数据库系统导论_从零学习教材.pdf'
    shutil.copy2(Path(tmp,'main.pdf'),out)
    print(out)
