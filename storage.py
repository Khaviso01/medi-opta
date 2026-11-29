import os, sqlite3
from pathlib import Path
from contextlib import contextmanager
@contextmanager
def connection():
    url=os.getenv('MEDIOPTIMA_MYSQL_URL')
    if not url:
        path=Path(os.getenv('MEDIOPTIMA_DB_PATH',str(Path(__file__).parent/'scenarios.db')))
        path.parent.mkdir(parents=True,exist_ok=True)
        with sqlite3.connect(path,timeout=15) as c: yield c
        return
    from sqlalchemy import create_engine
    engine=create_engine(url)
    class Adapter:
        def __init__(self,c):self.c=c
        def execute(self,sql,args=()):
            sql=sql.replace('integer primary key','BIGINT PRIMARY KEY AUTO_INCREMENT').replace('payload text','payload LONGTEXT').replace('created text','created VARCHAR(64)').replace('?','%s')
            return self.c.exec_driver_sql(sql,args)
    try:
        with engine.begin() as c: yield Adapter(c)
    finally: engine.dispose()
