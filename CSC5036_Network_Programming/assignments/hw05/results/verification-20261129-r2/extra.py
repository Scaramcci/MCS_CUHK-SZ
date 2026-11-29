from pathlib import Path
import sys,socket,struct,json,subprocess,time,threading
out=Path(__file__).resolve().parent
root=out/'Assignment-5'
sys.path.insert(0,str(root/'rpc_lib/python'))
from rpc_client_stub import RPCClient
from rpc_exceptions import *
def expect(cls,fn):
 try:fn()
 except cls:return
 raise AssertionError('Expected '+cls.__name__)
def rec(s,n):
 b=b''
 while len(b)<n:
  t=s.recv(n-len(b));assert t;b+=t
 return b
def raw(s,value,fragment=False):
 payload=value if isinstance(value,bytes) else json.dumps(value).encode()
 frame=struct.pack('!I',len(payload))+payload
 if fragment:
  for byte in frame:s.sendall(bytes([byte]))
 else:s.sendall(frame)
 return json.loads(rec(s,struct.unpack('!I',rec(s,4))[0]))
with (out/'extra-server.txt').open('w') as log:
 p=subprocess.Popen([str(root/'server_app/server'),'5001'],stdout=log,stderr=log)
 try:
  time.sleep(.2)
  with RPCClient('127.0.0.1',5001) as c:
   for v in [None,True,False,{},[],{'text':'你好 😀','nested':[1,False,None]},'x'*1000000]:assert c.call('echo',v)==v
   expect(ExecutionError,lambda:c.call('echo','a\x00b'))
   assert c.call('echo',r'a\u0000b')==r'a\u0000b'
   assert c.call('sum_array',[])==0
   assert c.call('get_greetings',[])==[]
   assert c.call('divide',-7,2)==-3
   assert c.call('add',-2147483648,0)==-2147483648
   assert c.call('is_positive',1e-300) is True
   for name,args in [('add',(2147483647,1)),('add',(True,1)),('add',(1.1,1)),('divide',(-2147483648,-1)),('sum_array',([2147483647,1],)),('get_greetings',(['ok',3],)),('process_person',({'name':'x','age':2,'is_student':1},)),('echo',()),('no_return',(1,))]:expect(ExecutionError,lambda:c.call(name,*args))
   expect(MarshalingError,lambda:c.call('echo',set()))
   expect(MarshalingError,lambda:c.call('echo',float('nan')))
   assert c.call('add',1,2)==3
  with socket.create_connection(('127.0.0.1',5001)) as s:
   for v in [b'',b'{',b'{} trailing',b'null',{},[],{'function':'add','args':{}},{'function':3,'args':[]}]:assert raw(s,v)['status']=='error'
   assert raw(s,{'function':'add','args':[20,22]},True)['result']==42
   assert raw(s,{'function':'missing','args':[]})['message']=='Function not found'
  # A truncated frame must not prevent a new connection from working.
  with socket.create_connection(('127.0.0.1',5001)) as s:s.sendall(struct.pack('!I',100)+b'{')
  with RPCClient('127.0.0.1',5001) as c:assert c.call('add',1,2)==3
  print('PASS wrappers, 1 MB echo, UTF-8, invalid requests, fragmented frames, EOF recovery')
 finally:p.terminate();p.wait()
# Fake peer exercises response validation separately from the C server.
for response in [b'null',b'[]',b'{}',b'{"status":"success"}',b'{"status":"error","message":1}',b'{"status":"unknown"}',b'bad',b'\xff']:
 a,b=socket.socketpair();c=RPCClient('',0);c.sock=a;c._is_connected=True
 frame=struct.pack('!I',len(response))+response
 def peer():
  rec(b,struct.unpack('!I',rec(b,4))[0])
  for byte in frame:b.sendall(bytes([byte]))
  b.close()
 t=threading.Thread(target=peer);t.start();expect(ProtocolError,lambda:c.call('x'));c.disconnect();t.join()
a,b=socket.socketpair();b.close();c=RPCClient('',0);c.sock=a;c._is_connected=True
expect(ConnectionError,lambda:c.call('x'));assert c.sock is None and not c._is_connected
print('PASS malformed-response ProtocolError and closed-peer ConnectionError')
