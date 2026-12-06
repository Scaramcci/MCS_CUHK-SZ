"""Verifier-only workaround for teacher ephemeral consecutive-port race.
Only port selection changes. Teacher assertions, worker logic and tested code remain intact.
"""
import socket
_next=28000

def contiguous_port():
    global _next
    for _ in range(100):
        base=_next
        _next+=16
        if _next>=31000:_next=28000
        held=[]
        try:
            for offset in range(8):
                sock=socket.socket()
                held.append(sock)
                sock.bind(('0.0.0.0',base+offset))
            return base
        except OSError:
            pass
        finally:
            for sock in held:sock.close()
    raise RuntimeError('No free contiguous eight-port block')

def pytest_collection_modifyitems(items):
    for item in items:
        if item.module.__name__=='test_correctness':
            item.module._find_free_port=contiguous_port
