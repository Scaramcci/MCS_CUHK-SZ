"""Run the original client programs serially against the extracted local server.

Copy this runner outside Assignment-5 on the EC2 instance. It never belongs in
submission. Usage: python3 run_ec2.py Assignment-5 evidence-directory
"""
from pathlib import Path
import hashlib
import json
import platform
import socket
import subprocess
import sys
import time

source = Path(sys.argv[1]).resolve()
evidence = Path(sys.argv[2]).resolve()
evidence.mkdir(parents=True, exist_ok=False)
record = {'executor': '/root', 'platform': platform.platform(), 'python': sys.version,
          'source_sha256': {}, 'commands': []}
for path in sorted(source.rglob('*')):
    if path.is_file() and path.suffix in {'.c', '.h', '.py'} or path.name == 'Makefile':
        record['source_sha256'][str(path.relative_to(source))] = hashlib.sha256(path.read_bytes()).hexdigest()

def run(command, cwd, name, timeout=120):
    result = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=timeout, text=True)
    (evidence / name).write_text(result.stdout)
    record['commands'].append({'command': command, 'cwd': str(cwd),
                               'exit_code': result.returncode, 'output': name})
    (evidence / 'run.json').write_text(json.dumps(record, indent=2) + '\n')
    if result.returncode:
        raise RuntimeError(f'{name}: exit {result.returncode}')
    return result.stdout

run(['sh', '-c', 'cat /etc/os-release; uname -m; cat /sys/devices/virtual/dmi/id/product_name; gcc --version; make --version; /usr/bin/python3 --version'], source, 'environment.txt')
run(['make', 'clean'], source / 'server_app', 'clean.txt')
run(['make'], source / 'server_app', 'build.txt')
# Fail before spawning if another server already owns the grading port.
with socket.socket() as probe:
    probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    probe.bind(('127.0.0.1', 5001))
with (evidence / 'server.txt').open('w') as output:
    server = subprocess.Popen(['./server', '5001'], cwd=source / 'server_app',
                              stdout=output, stderr=subprocess.STDOUT)
    try:
        for _ in range(100):
            if server.poll() is not None:
                raise RuntimeError('Server exited before readiness')
            try:
                with socket.create_connection(('127.0.0.1', 5001), timeout=0.2):
                    break
            except OSError:
                time.sleep(0.05)
        else:
            raise RuntimeError('Server did not listen')
        for script in ['main.py', 'test.py', 'benchmark.py']:
            text = run(['/usr/bin/python3', 'client_app/' + script, '127.0.0.1', '5001'],
                       source, script + '.txt')
            if '❌' in text or 'Traceback' in text:
                raise RuntimeError(f'Test failure text in {script}')
        record['status'] = 'completed; inspect returned values and environment separately'
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()
        record['server_exit'] = server.returncode
        (evidence / 'run.json').write_text(json.dumps(record, indent=2) + '\n')
print(evidence)
