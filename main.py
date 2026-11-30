from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pathlib import Path
import csv, math, sqlite3, json, os, secrets, base64
from fastapi import Request
from fastapi.responses import Response
from datetime import datetime, timezone
from storage import connection
ROOT=Path(__file__).parent
app=FastAPI(title='MediOptima')
DB=ROOT/'scenarios.db'
@app.middleware('http')
async def release_guard(request: Request, call_next):
    password=os.getenv('MEDIOPTIMA_DEMO_PASSWORD','')
    if password and request.url.path != '/healthz':
        expected='Basic '+base64.b64encode(('demo:'+password).encode()).decode()
        if not secrets.compare_digest(request.headers.get('authorization','').encode(),expected.encode()):
            return Response(status_code=401,headers={'WWW-Authenticate':'Basic realm="MediOptima demo"','Cache-Control':'no-store'})
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Referrer-Policy']='no-referrer'
    if request.url.path.startswith('/api/') or password: response.headers['Cache-Control']='no-store'
    return response
@app.get('/healthz',include_in_schema=False)
def health():
    return {'status':'ok','release':'1.0.0'}
@app.get('/api/release')
def release():
    return {'version':'1.0.0','mode':'fictional demonstration','clinical_use':False}
@app.get('/api/optimisation/reviews')
def reviews():
    with connection() as c:
        c.execute('create table if not exists optimisation_reviews(id integer primary key, payload text)')
        return [dict(id=r[0],**json.loads(r[1])) for r in c.execute('select * from optimisation_reviews order by id desc')]

class Scenario(BaseModel):
    demand:int=Field(200,ge=0,le=10000)
    beds:int=Field(40,ge=1,le=10000)
    days:int=Field(30,ge=1,le=365)
    los:float=Field(6,gt=0,le=365)
    improved_los:float=Field(5,gt=0,le=365)
    occupancy:float=Field(.85,gt=0,le=1)
    stock:int=Field(200,ge=0)
    incoming:int=Field(0,ge=0)
    safety:int=Field(100,ge=0)
    rate:float=Field(2,ge=0)
    budget:float=Field(5760.70,ge=0)
    redistribute:bool=True
    transfer_days:int=Field(1,ge=0)
    supplier_days:int=Field(2,ge=0)
    proposed:int=Field(300,ge=0)

def analyse(s):
    capacity=math.floor(s.beds*s.days*s.occupancy/s.los)
    improved=math.floor(s.beds*s.days*s.occupancy/s.improved_los)
    consumption=math.ceil(s.demand*s.rate)
    need=max(0,consumption+s.safety-s.stock-s.incoming)
    # Conservative timing: incoming stock is assumed available at start; donor surplus is fixed for 30 days only.
    daily=consumption/s.days
    donor=max(0,1200-math.ceil(600*s.days/30)-100)
    transfer=min(need,donor,math.floor(s.budget/.29)) if s.redistribute and s.transfer_days<s.days else 0
    purchase=min(need-transfer,math.floor(max(0,s.budget-transfer*.29)/8.64)) if s.supplier_days<s.days else 0
    unmet=need-transfer-purchase
    # Evaluate daily stock trajectory, receipts at start of arrival day.
    balance=s.stock+s.incoming; early=0
    for day in range(s.days):
        if day==s.transfer_days: balance+=transfer
        if day==s.supplier_days: balance+=purchase
        balance-=daily
        if balance<0: early+=-balance; balance=0
    baseline=round(need*8.64,2)
    cost=round(transfer*.29+purchase*8.64,2)
    return dict(capacity=capacity,improved=improved,gap=max(0,s.demand-capacity),improved_gap=max(0,s.demand-improved),beds_required=math.ceil(s.demand*s.los/(s.days*s.occupancy)),consumption=consumption,need=need,donor=donor,transfer=transfer,purchase=purchase,unmet=unmet,early_unmet=round(early,2),baseline=baseline,cost=cost,savings=round(baseline-cost,2) if unmet==0 and early<1e-6 else None,proposed_excess=max(0,s.proposed-purchase),transfer_cost=round(transfer*.29,2),purchase_cost=round(purchase*8.64,2))
@app.post('/api/decision-engine/analyse')
def run(s:Scenario): return analyse(s)
@app.post('/api/scenarios')
def save(s:Scenario):
    with connection() as c:
        c.execute('create table if not exists scenarios(id integer primary key, created text, payload text)')
        cur=c.execute('insert into scenarios(created,payload) values (?,?)',(datetime.now(timezone.utc).isoformat(),json.dumps({'inputs':s.model_dump(),'results':analyse(s)})))
        return {'id':cur.lastrowid}
@app.get('/api/scenarios')
def saved():
    with connection() as c:
        c.execute('create table if not exists scenarios(id integer primary key, created text, payload text)')
        return [dict(id=r[0],created=r[1],**json.loads(r[2])) for r in c.execute('select * from scenarios order by id desc')]
@app.delete('/api/scenarios/{plan_id}')
def delete_scenario(plan_id: int):
    with connection() as c:
        c.execute('create table if not exists scenarios(id integer primary key, created text, payload text)')
        deleted=c.execute('delete from scenarios where id=?',(plan_id,))
        if deleted.rowcount == 0:
            raise HTTPException(404,'Saved plan not found')
    return {'id':plan_id,'deleted':True}

def read(name):
    with open(ROOT/'data'/f'{name}.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
@app.get('/api/benchmark')
def benchmark():
    dates={r['date_id']:r for r in read('date')}; countries={r['country_id']:r['country_name'] for r in read('country')}; systems={r['system_id']:r['system_name'] for r in read('health_system')}; rows=read('fact_health_performance'); latest=max(dates,key=lambda k:dates[k]['quarter_start_date']); result=[]
    for r in rows:
        if r['date_id']==latest:
            result.append(dict(system=systems[r['system_id']],country=countries[r['country_id']],icu=float(r['icu_occupancy_pct']),wait=float(r['elective_wait_weeks']),los=float(r['avg_length_of_stay_days']),spend=float(r['health_spend_per_capita_usd'])))
    return dict(period=dates[latest]['year_quarter'],rows=sorted(result,key=lambda r:-r['icu']),counts={n:len(read(n)) for n in ['country','date','health_system','workforce','fact_health_performance']})
from inventory import Plan, defaults, calculate
@app.get('/api/inventory/defaults')
def inventory_defaults(): return defaults()
@app.post('/api/inventory/plan')
def inventory_plan(plan:Plan):
    try: return calculate(plan)
    except ValueError as e: raise HTTPException(422,str(e))
@app.post('/api/inventory/save')
def inventory_save(plan:Plan):
    result=inventory_plan(plan)
    with connection() as c:
        c.execute('create table if not exists inventory_plans(id integer primary key, payload text)')
        cur=c.execute('insert into inventory_plans(payload) values (?)',(json.dumps({'inputs':plan.model_dump(mode='json'),'results':result}),))
        return {'id':cur.lastrowid}
@app.get('/api/inventory/saved')
def inventory_saved():
    with connection() as c:
        c.execute('create table if not exists inventory_plans(id integer primary key, payload text)')
        return [dict(id=r[0],**json.loads(r[1])) for r in c.execute('select * from inventory_plans order by id desc')]
@app.get('/inventory')
def inventory_page():
    from fastapi.responses import FileResponse
    return FileResponse(ROOT/'static'/'inventory.html')
from forecasting import ForecastInput, forecast, regional
@app.post('/api/forecast/demand')
def demand_forecast(data:ForecastInput):
    try:return forecast(data.history,data.horizon)
    except ValueError as e:raise HTTPException(422,str(e))
@app.get('/api/forecast/regional/{system_id}')
def regional_forecast(system_id:int,metric:str='icu_occupancy_pct'):
    try:return regional(system_id,metric)
    except ValueError as e:raise HTTPException(422,str(e))
@app.get('/forecast')
def forecast_page():
    from fastapi.responses import FileResponse
    return FileResponse(ROOT/'static'/'forecast.html')
from optimisation import optimise
@app.post('/api/optimisation')
def optimisation(plan:Plan):
    try:return optimise(plan)
    except ValueError as e:raise HTTPException(422,str(e))
@app.post('/api/optimisation/review')
def review(plan:Plan):
    result=optimisation(plan)
    with connection() as c:
        c.execute('create table if not exists optimisation_reviews(id integer primary key, payload text)')
        cur=c.execute('insert into optimisation_reviews(payload) values (?)',(json.dumps({'inputs':plan.model_dump(mode='json'),'results':result,'status':'pending review'}),))
        return {'id':cur.lastrowid,'status':'pending review'}
@app.get('/optimisation')
def optimisation_page():
    from fastapi.responses import FileResponse
    return FileResponse(ROOT/'static'/'optimisation.html')
@app.get('/reviews')
def review_page():
    from fastapi.responses import FileResponse
    return FileResponse(ROOT/'static'/'reviews.html')
@app.get('/workspace.js',include_in_schema=False)
def workspace_script():
    from fastapi.responses import FileResponse
    return FileResponse(ROOT/'static'/'workspace.js',media_type='application/javascript')
@app.get('/workspace.css',include_in_schema=False)
def workspace_css():
    import re
    from fastapi.responses import FileResponse, Response
    index = ROOT/'static-v2'/'index.html'
    if index.exists():
        match = re.search(r'href="(/assets/[^"\s]+\.css)"', index.read_text(encoding='utf-8'))
        if match:
            return FileResponse(ROOT/'static-v2'/match.group(1).lstrip('/'),media_type='text/css')
    return Response((ROOT/'frontend'/'src'/'style.css').read_text(encoding='utf-8').replace("@import 'tailwindcss';",''),media_type='text/css')

@app.get('/workspace-extra.css',include_in_schema=False)
def workspace_extra_css():
    from fastapi.responses import FileResponse
    return FileResponse(ROOT/'static'/'workspace-extra.css',media_type='text/css')

app.mount('/',StaticFiles(directory=(ROOT/'static-v2' if (ROOT/'static-v2'/'index.html').exists() else ROOT/'static'),html=True),name='static')
