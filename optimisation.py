from decimal import Decimal
from math import ceil, floor
import heapq
from inventory import Plan, calculate

def optimise(plan: Plan):
    """Exact minimum-cost allocation for maximum units covered, with equal unit weights.
    Each eligible supply tranche has a constant unit cost; cheapest-first is optimal
    for this bounded integer allocation. Timing is evaluated separately.
    """
    rows=[]; offers=[]; remaining=Decimal(str(plan.budget))
    for j,i in enumerate(plan.items):
        if i.excluded>i.stock: raise ValueError('Excluded stock exceeds total stock')
        need=max(0,ceil(plan.demand*i.rate)+i.safety-i.stock+i.excluded-i.incoming)
        surplus=max(0,i.donor-ceil(i.donor_daily*plan.days)-i.donor_safety)
        rows.append(dict(name=i.name,need=need,transfer=0,purchase=0))
        if plan.redistribute and i.transfer_days<plan.days and surplus:
            heapq.heappush(offers,(Decimal(str(i.transfer_price)),j,'transfer',surplus))
        if i.supplier_days<plan.days:
            heapq.heappush(offers,(Decimal(str(i.price)),j,'purchase',need))
    while offers:
        price,j,kind,limit=heapq.heappop(offers); r=rows[j]
        gap=r['need']-r['transfer']-r['purchase']
        q=min(gap,limit,int(remaining//price) if price else gap)
        r[kind]+=q; remaining-=q*price
    for i,r in zip(plan.items,rows):
        r['unmet']=r['need']-r['transfer']-r['purchase']; balance=i.stock-i.excluded+i.incoming; early=0; demand=ceil(plan.demand*i.rate)
        for day in range(plan.days):
            if day==i.transfer_days: balance+=r['transfer']
            if day==i.supplier_days: balance+=r['purchase']
            balance-=((day+1)*demand)//plan.days-(day*demand)//plan.days
            if balance<0: early-=balance; balance=0
        r['early_unmet']=early; r['ending_stock']=balance
        r['reason']=f"Cover {r['need']} additional units using {r['transfer']} transfer and {r['purchase']} purchase units. Timing and safety require review." 
    baseline=calculate(plan); cost=Decimal(str(plan.budget))-remaining
    return dict(items=rows,cost=float(cost),remaining=float(remaining),unmet=sum(r['unmet'] for r in rows),early_unmet=sum(r['early_unmet'] for r in rows),previous_cost=baseline['cost'],previous_unmet=sum(r['unmet'] for r in baseline['items']),capacity=baseline['capacity'],scenario_capacity=baseline['improved'],demand=plan.demand,review_required=True,objective='Maximise units covered, then minimise cost; equal unit weights, timing checked separately.')
