import pandas as p,ast,math
from pathlib import Path
import sys
def read(t):return p.read_csv(Path(sys.argv[1])/(t+'.csv'))
answers = p.read_csv('reports/answers.csv')
if answers.Q.tolist() != list(range(1, 13)):
    raise ValueError('Expected exactly 12 answers in order, Q1 through Q12')
for field in ['Question', 'Result', 'SQLite', 'Answer']:
    if answers[field].fillna('').astype(str).str.strip().eq('').any():
        raise ValueError(f'Missing content in {field}')
o=read('orders')
u=o.drop_duplicates('order_id',keep='last')
s=read('stores')
z=o.created_at.str.endswith('Z')
v=u[~u.is_test]
x=v[v.status=='DELIVERED'].drop(columns='city').merge(s)
t=p.to_datetime(x.created_at.str.rstrip('Z'),format='mixed')+p.to_timedelta(x.created_at.str.endswith('Z').astype(int)*330,unit='m')
x['hr']=t.dt.hour
f=x[t>='2026-09-28'].merge(read('cost_rider_by_hour'),left_on='hr',right_on='hour')
r=v[v.status=='REFUNDED'].set_index('order_id').gmv
f['refund']=-(f.order_id+'-R').map(r).fillna(0)
f['var']=.22*(f.gmv-f.discount)+f.delivery_fee-7-f.rider_cost_per_order
n=f[f.hr<4];d=f[f.hr>=4]
a=read('experiment_assignment')
a['n']=a.customer_id.map(n.customer_id.value_counts()).fillna(0)
c,b=a.groupby('experiment_group').n.mean()
city=(f.gmv-f.refund).groupby(f.city).sum().sort_values(ascending=False)
m=(n.groupby('city')['var'].sum()-s.groupby('city').night_enabled.sum()*56*2300)/n.city.value_counts()
out=[[(len(x),)],list(city.items()),[(100*len(n)/len(f),)],*[[ (k,fn(y)) for k,y in [('Day',d),('Night',n)]] for fn in [lambda y:y.gmv.mean(),lambda y:100*(y.delivered_minutes<=y.promised_minutes).mean(),lambda y:(y['var'].sum()-(2060800 if y is n else 0))/len(y)]],[(m.idxmin(),m.min())],[(100*(a.n>=2).sum()/(a.n>0).sum(),)],[(k,100*y.refund.sum()/y.gmv.sum()) for k,y in [('Day',d),('Night',n)]],[(len(o)-len(u),)],[(z.sum(),)],[(b,c,100*(b/c-1))]]
for i, (actual, expected) in enumerate(zip(out, answers.Answer, strict=True), 1):
    reference = ast.literal_eval(expected)
    for row, ref in zip(actual, reference, strict=True):
        for value, target in zip(row, ref, strict=True):
            matches = value == target if isinstance(target, str) else abs(value - target) < .00001
            if not matches:
                raise ValueError(f'Q{i} mismatch. Computed {value}, expected {target}')
    print(i, 'PASS')
print(n.groupby('city')['var'].sum()-515200)
