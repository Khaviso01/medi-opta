from pydantic import BaseModel, Field
from decimal import Decimal
from math import ceil, floor
class Item(BaseModel):
    name:str=Field(min_length=1,max_length=100)
    stock:int=Field(ge=0)
    excluded:int=Field(0,ge=0)
    incoming:int=Field(0,ge=0)
    safety:int=Field(ge=0)
    rate:float=Field(ge=0,le=10000)
    donor:int=Field(ge=0)
    donor_daily:float=Field(ge=0)
    donor_safety:int=Field(ge=0)
    price:Decimal=Field(gt=0,decimal_places=2)
    transfer_price:Decimal=Field(ge=0,decimal_places=2)
    proposed:int=Field(ge=0)
    transfer_days:int=Field(1,ge=0)
    supplier_days:int=Field(2,ge=0)
class Plan(BaseModel):
    demand:int=Field(200,ge=0,le=10000)
    beds:int=Field(40,ge=1,le=10000)
    days:int=Field(30,ge=1,le=365)
    los:float=Field(6,gt=0)
    improved_los:float=Field(5,gt=0)
    occupancy:float=Field(.85,gt=0,le=1)
    budget:Decimal=Field(Decimal("5760.70"),ge=0,decimal_places=2)
    redistribute:bool=True
    items:list[Item]=Field(min_length=1,max_length=100)
def defaults():
    return Plan(items=[Item(name=n,stock=s,excluded=e,safety=ss,rate=r,donor=d,donor_daily=dr,donor_safety=ds,price=Decimal(str(p)),transfer_price=Decimal(str(t)),proposed=q) for n,s,e,ss,r,d,dr,ds,p,t,q in [('Sterile dressing kits',200,0,100,2,1200,20,100,8.64,.29,300),('Examination glove pairs',900,100,200,4,2000,30,300,.46,.06,400),('IV administration sets',150,0,50,.5,300,5,50,2.02,.17,100)]])
def calculate(plan):
    remaining=plan.budget; rows=[]
    for i in plan.items:
        if i.excluded>i.stock: raise ValueError('Excluded stock exceeds total stock')
        usable=i.stock-i.excluded; demand=ceil(plan.demand*i.rate); need=max(0,demand+i.safety-usable-i.incoming)
        surplus=max(0,i.donor-ceil(i.donor_daily*plan.days)-i.donor_safety)
        # Only prefer transfers if no slower than purchasing and cheaper. Both receipts must arrive within horizon.
        t=min(need,surplus,int(remaining//i.transfer_price) if i.transfer_price else need) if plan.redistribute and i.transfer_price<i.price and i.transfer_days<plan.days and (i.transfer_days<=i.supplier_days or i.supplier_days>=plan.days) else 0
        tc=t*i.transfer_price; remaining-=tc
        p=min(need-t,int(remaining//i.price)) if i.supplier_days<plan.days else 0
        pc=p*i.price; remaining-=pc
        balance=usable+i.incoming; early=0
        for day in range(plan.days):
            if day==i.transfer_days: balance+=t
            if day==i.supplier_days: balance+=p
            daily=((day+1)*demand)//plan.days-(day*demand)//plan.days
            balance-=daily
            if balance<0: early-=balance; balance=0
        unmet=need-t-p; baseline=need*i.price
        rows.append(dict(name=i.name,usable=usable,consumption=demand,need=need,surplus=surplus,transfer=t,purchase=p,unmet=unmet,early_unmet=early,ending_stock=balance,proposed_excess=max(0,i.proposed-p) if not unmet and not early else None,baseline=float(baseline),cost=float(tc+pc),savings=float(baseline-tc-pc) if not unmet and not early else None))
    capacity=floor(plan.beds*plan.days*plan.occupancy/plan.los); improved=floor(plan.beds*plan.days*plan.occupancy/plan.improved_los)
    return dict(capacity=capacity,improved=improved,gap=max(0,plan.demand-capacity),improved_gap=max(0,plan.demand-improved),items=rows,cost=sum(r['cost'] for r in rows),savings=sum(r['savings'] for r in rows) if all(r['savings'] is not None for r in rows) else None,remaining=float(remaining))
