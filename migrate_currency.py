"""Run once against a backed-up legacy ZAR database, with application stopped."""
import argparse,json
from decimal import Decimal,ROUND_HALF_UP
from storage import connection
RATE=Decimal('0.057607')
KEYS={'budget','price','transfer_price','baseline','cost','savings','remaining','transfer_cost','purchase_cost','previous_cost'}
def convert(obj):
    if isinstance(obj,list): return [convert(v) for v in obj]
    if isinstance(obj,dict):
        return {k: float((Decimal(str(v))*RATE).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)) if k in KEYS and v is not None else convert(v) for k,v in obj.items()}
    return obj
def migrate():
    with connection() as c:
        c.execute('create table if not exists currency_migration(id integer primary key, payload text)')
        if list(c.execute('select id from currency_migration where id=1')): return 0
        count=0
        for table in ('scenarios','inventory_plans','optimisation_reviews'):
            c.execute(f'create table if not exists {table}(id integer primary key, '+('created text, ' if table=='scenarios' else '')+'payload text)')
            for row in list(c.execute(f'select id,payload from {table}')):
                c.execute(f'update {table} set payload=? where id=?',(json.dumps(convert(json.loads(row[1]))),row[0]));count+=1
        c.execute('insert into currency_migration(id,payload) values (?,?)',(1,'ZAR to USD 0.057607'))
        return count
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--confirm-legacy-zar',action='store_true');a=p.parse_args()
    if not a.confirm_legacy_zar:p.error('Confirm all existing monetary records are legacy ZAR and database is backed up.')
    print(f'Migrated {migrate()} records (zero if already migrated).')
