"""Execute portable SELECT examples in isolated SQLite; no PostgreSQL claim."""
import sqlite3,json
from pathlib import Path
c=sqlite3.connect(':memory:')
c.executescript("""
CREATE TABLE Student(sid text primary key,name text,major text);
CREATE TABLE Course(cid text primary key,title text,dept text,credits integer);
CREATE TABLE Enrolled(sid text,cid text,term text,grade text);
INSERT INTO Student VALUES('S1','林悦','CS'),('S2','陈宇','Math'),('S3','王宁','CS');
INSERT INTO Course VALUES('C1','数据库','CS',4),('C2','数学分析','Math',3),('C3','程序设计','CS',4);
INSERT INTO Enrolled VALUES('S1','C1','2026F','A'),('S1','C2','2026F','B'),('S2','C1','2026F',NULL);
""")
checks=[]
def check(name,sql,want):
 got=c.execute(sql).fetchall();assert got==want,(name,got,want);checks.append(dict(name=name,result=got))
check('selection',"SELECT name FROM Student WHERE major='CS' ORDER BY sid",[('林悦',),('王宁',)])
check('NULL comparison',"SELECT sid,cid FROM Enrolled WHERE grade<>'A'",[('S1','C2')])
check('IS NULL',"SELECT sid,cid FROM Enrolled WHERE grade IS NULL",[('S2','C1')])
check('aggregate counts','SELECT count(*),count(grade) FROM Enrolled',[(3,2)])
check('left join zero count','SELECT s.sid,count(e.cid) FROM Student s LEFT JOIN Enrolled e ON e.sid=s.sid GROUP BY s.sid ORDER BY s.sid',[('S1',2),('S2',1),('S3',0)])
check('having',"SELECT cid,count(*) FROM Enrolled WHERE term='2026F' GROUP BY cid HAVING count(*)>=2",[('C1',2)])
check('scalar average','SELECT cid FROM Course WHERE credits>(SELECT avg(credits) FROM Course) ORDER BY cid',[('C1',),('C3',)])
check('NOT IN null','SELECT 5 NOT IN (1,NULL)',[(None,)])
allq="SELECT s.sid FROM Student s WHERE NOT EXISTS(SELECT 1 FROM Course c WHERE c.dept='CS' AND NOT EXISTS(SELECT 1 FROM Enrolled e WHERE e.sid=s.sid AND e.cid=c.cid)) ORDER BY s.sid"
check('every course missing',allq,[])
c.execute("INSERT INTO Enrolled VALUES('S1','C3','2026F','A')")
check('every course fulfilled',allq,[('S1',)])
c.execute("UPDATE Course SET dept='Other'")
check('empty requirements',allq,[('S1',),('S2',),('S3',)])
result={'engine':'SQLite '+sqlite3.sqlite_version,'checks':checks,'limitation':'Portable SELECT semantics only. PL/pgSQL, PostgreSQL DDL, views WITH CHECK OPTION and triggers not executed.'}
p=Path(__file__).resolve().parents[1]/'notes/sql-checks.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2));print(f'{len(checks)} portable SQL checks passed')
