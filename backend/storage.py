"""한 브라우저 세션의 댓글, 설정, 상태를 SQLite로 관리한다."""
import os, sqlite3, json
from contextlib import contextmanager
from datetime import datetime,timezone,timedelta
from pathlib import Path

def now():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')

class Store:
    def __init__(self,path=None):
        self.path=Path(path or os.getenv('MOA_DB','runtime/moa.sqlite3'))
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as c:
            c.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS settings(sid TEXT PRIMARY KEY, prefs TEXT, updated TEXT);
            CREATE TABLE IF NOT EXISTS comments(
                sid TEXT, comment_id TEXT, post_id TEXT, author TEXT, content TEXT,
                status TEXT, engine TEXT, tone TEXT, received TEXT, updated TEXT,
                answer TEXT DEFAULT '', tool TEXT DEFAULT '', evidence TEXT DEFAULT '',
                error TEXT DEFAULT '', intent TEXT DEFAULT '', PRIMARY KEY(sid,comment_id));
            """)
            cutoff=(datetime.now(timezone.utc)-timedelta(minutes=10)).isoformat()
            c.execute("UPDATE comments SET status='failed',error='서버 재시작 후 재시도가 필요합니다.' WHERE status IN ('pending','processing') AND updated<?",(cutoff,))
            self.purge(c)
    @contextmanager
    def connect(self):
        c=sqlite3.connect(self.path,timeout=8)
        c.row_factory=sqlite3.Row
        try:
            with c:yield c
        finally:c.close()
    def purge(self,c):
        cutoff=(datetime.now(timezone.utc)-timedelta(hours=24)).isoformat()
        c.execute('DELETE FROM comments WHERE updated < ?',(cutoff,))
        c.execute('DELETE FROM settings WHERE updated < ?',(cutoff,))
    def settings(self,sid,changes=None):
        with self.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            found=c.execute('SELECT prefs FROM settings WHERE sid=?',(sid,)).fetchone()
            prefs=json.loads(found[0]) if found else dict(enabled=True,tone='친절하게')
            if changes:
                prefs.update(changes)
                c.execute('REPLACE INTO settings VALUES(?,?,?)',(sid,json.dumps(prefs),now()))
            return prefs
    def put(self,sid,row):
        prefs=self.settings(sid)
        status='pending' if prefs['enabled'] else 'paused'
        t=now()
        with self.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            self.purge(c)
            c.execute("""INSERT OR IGNORE INTO comments
              (sid,comment_id,post_id,author,content,status,engine,tone,received,updated)
              VALUES(?,?,?,?,?,?,?,?,?,?)""",
              (sid,row.comment_id,row.post_id,row.author,row.content,status,row.engine,prefs['tone'],t,t))
            created=c.execute('SELECT changes()').fetchone()[0]
        return bool(created),self.get(sid,row.comment_id)
    def get(self,sid,cid=None):
        with self.connect() as c:
            if cid is not None:
                r=c.execute("SELECT * FROM comments WHERE sid=? AND comment_id=?",(sid,cid)).fetchone()
                return self.clean(r) if r else None
            return [self.clean(r) for r in c.execute("SELECT * FROM comments WHERE sid=? ORDER BY received DESC,rowid DESC LIMIT 100",(sid,))]
    @staticmethod
    def clean(row):
        return {k:row[k] for k in row.keys() if k!='sid'}
    def state(self,sid,cid,old,new,**fields):
        assert set(fields).issubset({'answer','tool','evidence','error','intent'})
        args={'status':new,'updated':now(),**fields}
        clause=','.join(k+'=?' for k in args)
        with self.connect() as c:
            return c.execute('UPDATE comments SET '+clause+' WHERE sid=? AND comment_id=? AND status=?',
                      (*args.values(),sid,cid,old)).rowcount==1
