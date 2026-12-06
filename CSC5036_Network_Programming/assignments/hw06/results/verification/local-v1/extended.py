"""Independent TCP correctness checks; synthetic inputs are not benchmark data."""
import sys, time, socket, multiprocessing as mp, traceback, json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src/Assignment-6'))
from network.comm import Comm
from collective.broadcast import tree_broadcast
from collective.scatter import scatter
from collective.gather import gather
from collective.reduce import tree_reduce
from collective.allreduce import tree_allreduce,ring_allreduce

def worker(rank,size,port,n,q):
    comm=None
    try:
        comm=Comm(rank,size,['127.0.0.1']*size,port)
        # Synthetic deterministic exact binary fractions, negative and positive.
        arr=(np.arange(n,dtype=np.float64)%31-15)/8 + rank/4
        before=arr.copy()
        expected=size*(np.arange(n,dtype=np.float64)%31-15)/8+size*(size-1)/8
        for rep in range(3):
            root=(rep+size-1)%size
            data=bytes((i*37+rep)%256 for i in range(min(n,100003)))
            assert tree_broadcast(comm,data if rank==root else None,root)==data
            full=b''.join(bytes([r])*17 for r in range(size))
            assert scatter(comm,full if rank==root else None,root)==bytes([rank])*17
            joined=gather(comm,bytes([rank])*17,root)
            assert joined==(full if rank==root else None)
            out=tree_reduce(comm,arr,root)
            if rank==root: np.testing.assert_array_equal(out,expected)
            else: assert out is None
            np.testing.assert_array_equal(arr,before)
            for fn in (tree_allreduce,ring_allreduce):
                result=fn(comm,arr)
                assert result.dtype==np.float64 and result.shape==arr.shape
                np.testing.assert_array_equal(result,expected)
                np.testing.assert_array_equal(arr,before)
                assert not np.shares_memory(result,arr)
            assert tree_broadcast(comm,b'' if rank==root else None,root)==b''
            assert scatter(comm,b'' if rank==root else None,root)==b''
            assert gather(comm,b'',root)==(b'' if rank==root else None)
            comm.barrier()
        q.put((rank,'PASS'))
    except Exception:
        q.put((rank,traceback.format_exc()))
    finally:
        if comm:comm.close()

def case(size,n):
    # Reserve a contiguous range then release immediately before processes start.
    sockets=[]
    for base in range(24000,28000,17):
        try:
            for i in range(size):
                s=socket.socket();s.bind(('127.0.0.1',base+i));sockets.append(s)
            break
        except OSError:
            for s in sockets:s.close()
            sockets=[]
    else: raise RuntimeError('no contiguous port range')
    for s in sockets:s.close()
    ctx=mp.get_context('spawn');q=ctx.Queue()
    procs=[ctx.Process(target=worker,args=(r,size,base,n,q)) for r in range(size)]
    for p in procs:p.start()
    deadline=time.monotonic()+60
    for p in procs:p.join(max(0,deadline-time.monotonic()))
    hung=[i for i,p in enumerate(procs) if p.is_alive()]
    for p in procs:
        if p.is_alive():p.terminate();p.join()
    output=[]
    while not q.empty():output.append(q.get())
    assert not hung,(size,n,'hung',hung)
    assert len(output)==size,(size,n,'missing results',output)
    assert all(msg=='PASS' for _,msg in output),output
    assert all(p.exitcode==0 for p in procs),[p.exitcode for p in procs]
    print(json.dumps({'size':size,'elements':n,'repetitions':3,'result':'PASS'}),flush=True)

if __name__=='__main__':
    for size,n in [(1,0),(1,31),(3,0),(3,93),(5,155),(7,217),(8,0),(8,524288)]:case(size,n)
