"""Local orchestration; never included in the school submission.

Uses a local SSH key and optional ProxyCommand, without copying the key remotely.
Inventory and operational logs live in an ignored local directory.
"""
import argparse
import concurrent.futures
import datetime
import hashlib
import io
import json
from pathlib import Path
import shlex
import subprocess
import tarfile
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'src/Assignment-6'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['connect', 'netcheck', 'probe', 'install', 'upload', 'pingpong', 'benchmark', 'fetch'])
    ap.add_argument('--inventory', type=Path, required=True)
    ap.add_argument('--key', type=Path, required=True)
    ap.add_argument('--proxy')
    ap.add_argument('--bind')
    ap.add_argument('--size', type=int, choices=[4, 8])
    args = ap.parse_args()
    hosts = json.loads(args.inventory.read_text())
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    evidence = args.inventory.parent / (stamp + '-' + args.action + (str(args.size) if args.size else ''))
    evidence.mkdir()
    remote_dir = 'hw06-20261206'

    def ssh(rank, command, data=None, timeout=900):
        host = hosts[rank]['public']
        cmd = ['ssh', '-F', '/dev/null', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15',
               '-o', 'ControlPath=/tmp/hw06-dec6-%h', '-o', 'ControlMaster=auto', '-o', 'ControlPersist=600', '-o', 'ServerAliveInterval=15', '-o', 'ServerAliveCountMax=4',
               '-o', 'IdentitiesOnly=yes', '-o', 'StrictHostKeyChecking=accept-new',
               '-o', 'UserKnownHostsFile=/tmp/hw06-new-known-hosts', '-i', str(args.key.resolve())]
        if args.bind:
            cmd += ['-b', args.bind]
        if args.proxy:
            cmd += ['-o', 'ProxyCommand=' + args.proxy]
        if args.action == 'connect':
            cmd += ['-N', '-f', 'ubuntu@' + host]
        else:
            cmd += ['ubuntu@' + host, command]
        start = datetime.datetime.now(datetime.timezone.utc).isoformat()
        try:
            r = subprocess.run(cmd, input=data, capture_output=True, timeout=timeout)
            out, err, code = r.stdout, r.stderr, r.returncode
        except subprocess.TimeoutExpired as exc:
            out, err, code = exc.stdout or b'', exc.stderr or b'', 124
        (evidence / f'rank{rank}.stdout').write_bytes(out)
        (evidence / f'rank{rank}.stderr').write_bytes(err)
        (evidence / f'rank{rank}.json').write_text(json.dumps(
            {'rank': rank, 'command': command, 'start_utc': start, 'exit_code': code,
             'input_sha256': hashlib.sha256(data).hexdigest() if data else None}, indent=2))
        print(f'rank {rank}: exit {code}', flush=True)
        return rank, code, out

    if args.action == 'connect':
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            results = list(ex.map(lambda i: ssh(i, 'SSH control connection', timeout=25), range(8)))
    elif args.action == 'probe':
        script = '''import json,platform,socket,urllib.request,subprocess
base='http://169.254.169.254/latest/'
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
token=opener.open(urllib.request.Request(base+'api/token',method='PUT',headers={'X-aws-ec2-metadata-token-ttl-seconds':'60'}),timeout=3).read().decode()
def get(path):
 return opener.open(urllib.request.Request(base+'meta-data/'+path,headers={'X-aws-ec2-metadata-token':token}),timeout=3).read().decode()
print(json.dumps({'instance_id':get('instance-id'),'type':get('instance-type'),'az':get('placement/availability-zone'),'private':get('local-ipv4'),'python':platform.python_version(),'platform':platform.platform(),'os':dict(platform.freedesktop_os_release()),'memory':subprocess.check_output(['free','-m'],text=True)}))
'''
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            results = list(ex.map(lambda i: ssh(i, 'python3 -', script.encode(), 35), range(8)))
        for rank, code, out in results:
            if code == 0:
                hosts[rank].update(json.loads(out))
        args.inventory.write_text(json.dumps(hosts, indent=2))
    elif args.action == 'netcheck':
        private = [h['private'] for h in hosts]
        def check_peer(rank):
            script = """import socket,threading,time,json
rank=RANK
hosts=HOSTS
server=socket.socket();server.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);server.bind(('0.0.0.0',20000+rank));server.listen(16);server.settimeout(.5)
stop=threading.Event()
def serve():
 while not stop.is_set():
  try:
   c,_=server.accept();c.settimeout(2)
   with c:c.sendall(c.recv(16))
  except socket.timeout:pass
thread=threading.Thread(target=serve);thread.start();time.sleep(10)
results={}
for i,h in enumerate(hosts):
 if i==rank:continue
 try:
  with socket.create_connection((h,20000+i),timeout=2) as c:
   c.sendall(b'hw06');results[i]=c.recv(4)==b'hw06'
 except OSError as e:results[i]=type(e).__name__
print(json.dumps(results),flush=True);time.sleep(20);stop.set();thread.join();server.close()
raise SystemExit(0 if all(v is True for v in results.values()) else 1)
""".replace('RANK', str(rank)).replace('HOSTS', repr(private))
            return ssh(rank, 'python3 -', script.encode(), 70)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            results = list(ex.map(check_peer, range(8)))
    elif args.action == 'install':
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            results = list(ex.map(lambda i: ssh(i, 'sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-numpy python3-pytest && python3 -c "import numpy; print(numpy.__version__)"', timeout=300), range(8)))
    elif args.action == 'upload':
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode='w:gz') as tf:
            for folder in ['collective', 'network', 'benchmark', 'tests', 'config']:
                for p in sorted((WORK / folder).rglob('*.py')):
                    tf.add(p, arcname=str(p.relative_to(WORK)))
            tf.add(WORK / 'requirements.txt', arcname='requirements.txt')
        data = buffer.getvalue()
        (evidence / 'upload-sha256.txt').write_text(hashlib.sha256(data).hexdigest())
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            results = list(ex.map(lambda i: ssh(i, f'mkdir -p {remote_dir} && tar -xzf - -C {remote_dir} && cd {remote_dir} && sha256sum collective/*.py network/*.py benchmark/*.py tests/*.py', data, timeout=90), range(8)))
    elif args.action == 'pingpong':
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
            server = ex.submit(ssh, 0, f'cd {remote_dir} && timeout 180s python3 -u benchmark/ping_pong.py server 0.0.0.0 20000', None, 200)
            time.sleep(3)
            client = ssh(1, f'cd {remote_dir} && mkdir -p raw_data && python3 benchmark/ping_pong.py client {hosts[0]["private"]} 20000 > raw_data/pingpong_{stamp}.csv && cat raw_data/pingpong_{stamp}.csv', timeout=170)
            results = [client, server.result()]
        # timeout 124 is expected for the idle server after successful client exit.
    elif args.action == 'benchmark':
        assert args.size
        ordered = ','.join(h['private'] for h in hosts[:args.size])
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.size) as ex:
            results = list(ex.map(lambda i: ssh(i, f'cd {remote_dir} && OPENBLAS_NUM_THREADS=1 python3 -u benchmark/run_benchmark.py --rank {i} --size {args.size} --hosts {ordered}', timeout=1200), range(args.size)))
    else:
        results = []
        for rank in [0, 1]:
            result = ssh(rank, f'cd {remote_dir} && tar -czf - raw_data', timeout=120)
            results.append(result)
            if result[1] == 0:
                with tarfile.open(fileobj=io.BytesIO(result[2]),mode='r:gz') as tf:
                    tf.extractall(WORK, filter='data')
    (evidence / 'summary.json').write_text(json.dumps({'action':args.action,'exit_codes':{str(r):c for r,c,_ in results}},indent=2))
    print(evidence, flush=True)
    if any(code != 0 and not (args.action == 'pingpong' and rank == 0 and code == 124) for rank,code,_ in results):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
