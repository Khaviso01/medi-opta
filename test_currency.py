from migrate_currency import convert,migrate
from inventory import defaults,calculate

def test_conversion():
 assert convert({'budget':100000,'items':[{'price':'150','stock':200}],'savings':None})=={'budget':5760.7,'items':[{'price':8.64,'stock':200}],'savings':None}
 assert calculate(defaults())['savings']==2585

def test_migrate_once(tmp_path,monkeypatch):
 from storage import connection
 import json
 monkeypatch.setenv('MEDIOPTIMA_DB_PATH',str(tmp_path/'test.db'));monkeypatch.delenv('MEDIOPTIMA_MYSQL_URL',raising=False)
 with connection() as c:
  c.execute('create table scenarios(id integer primary key, created text, payload text)')
  c.execute('insert into scenarios(created,payload) values (?,?)',('today',json.dumps({'inputs':{'budget':100000}})))
 assert migrate()==1
 assert migrate()==0
 with connection() as c: assert json.loads(list(c.execute('select payload from scenarios'))[0][0])['inputs']['budget']==5760.7
