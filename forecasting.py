from statistics import mean
from math import ceil
import csv
from pathlib import Path
from pydantic import BaseModel, Field
ROOT=Path(__file__).parent
class ForecastInput(BaseModel):
    history:list[int]=Field(min_length=8,max_length=120)
    horizon:int=Field(1,ge=1,le=12)
def forecast(values,horizon=1):
    if len(values)<8 or any(v<0 for v in values): raise ValueError('Provide at least eight nonnegative observations')
    methods={'last observation':lambda x:x[-1], 'moving average (3)':lambda x:mean(x[-3:]), 'moving average (6)':lambda x:mean(x[-6:])}
    errors={k:[abs(fn(values[:i])-values[i]) for i in range(6,len(values))] for k,fn in methods.items()}
    scores={k:mean(v) for k,v in errors.items()}; best=min(scores,key=scores.get)
    series=list(values); predictions=[]
    for _ in range(horizon):
        p=max(0,methods[best](series)); predictions.append(round(p,2)); series.append(p)
    return dict(method=best,mae=round(scores[best],2),validation_points=len(values)-6,model_mae={k:round(v,2) for k,v in scores.items()},predictions=predictions,planning_demand=ceil(predictions[0]),warning='Rolling one-step validation used for model selection; not an independent test. Multi-step accuracy is unverified.')
def regional(system_id,metric):
    allowed={'icu_occupancy_pct','avg_length_of_stay_days','elective_wait_weeks'}
    if metric not in allowed: raise ValueError('Unsupported metric')
    def read(n):
        with open(ROOT/'data'/f'{n}.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
    dates={r['date_id']:r['year_quarter'] for r in read('date')}
    rows=sorted((r for r in read('fact_health_performance') if r['system_id']==str(system_id) and r[metric]),key=lambda r:int(r['date_id']))
    result=forecast([float(r[metric]) for r in rows]); result.pop('planning_demand'); result.update(periods=[dates[r['date_id']] for r in rows],history=[float(r[metric]) for r in rows],metric=metric,scope='Regional benchmark only; not facility admissions.'); return result
