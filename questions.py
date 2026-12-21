import math,re

def answer(prompt,data,exp):
 q=prompt.lower()
 has=lambda s:bool(re.search(s,q))
 cities=[c for c in data.city.unique() if c.lower() in q]
 if len(cities)>1 or has(r'week \d|yesterday|today|hour|\bday\b.*night|night.*\bday\b'):
  return 'Try one city and one period across all eight launch weeks. Use Overview for detailed filters.'
 period='Day' if has(r'\bday(time)?\b') else 'Night'
 x=data[data.band==period]
 if cities:x=x[x.city==cities[0]]
 scope=f"{cities[0] if cities else 'Network'} · {period} · {len(x):,} orders"
 if has('free delivery|waiver|experiment'):
  return f"Full experiment · Keep the fee. Orders rose {100*exp.Change[2]/exp.Control[2]:.2f}% but variable contribution fell ₹{-exp.Change[5]:.2f} per assigned user."
 if has('forecast|predict'):
  return f"Network · Four weeks at the recent night average imply {data[data.hr<4].groupby('wk').size().tail(4).mean()*4:,.0f} orders."
 if has('rider'):
  m=re.search(r'(\d+(?:\.\d+)?)\s*%',q)
  if not m or not has('decreas|reduc|fall|drop|increas|rise|cut') or float(m[1])>100:return 'Specify a rider cost increase or decrease between 0% and 100%.'
  delta=x.rider.mean()*float(m[1])/100*(-1 if has('increas|rise') else 1)
  result=f'At fixed volume, contribution changes by ₹{delta:+.2f} to ₹{x.cm.mean()+delta:.2f} per order.'
 elif has('break.even|breakeven'):
  v=(x.cm+x.fixed).mean()
  result=f'{math.ceil(x.fixed.sum()/v):,} orders cover ₹{x.fixed.sum():,.0f} in store costs at ₹{v:.2f} variable contribution per order.'
 elif has('which city|worst city|biggest loss'):
  rates=x.groupby('city').cm
  y=rates.mean() if has('per order|per night order') else rates.sum()
  result=f"Lowest {'per-order' if has('per order|per night order') else 'total'} contribution is {y.idxmin()} at ₹{y.min():,.2f}."
 elif has('repeat'):result=f'{100*x.buyer.value_counts().ge(2).mean():.2f}% of buyers placed multiple orders.'
 elif has('refund'):result=f'{100*x.refund.sum()/x.g.sum():.2f}% of GMV refunded.'
 elif has('on.time'):result=f'{100*x.timely.mean():.2f}% delivered on time.'
 elif has('aov|average order'):result=f'Average basket ₹{x.g.mean():,.2f}.'
 elif has('gmv'):result=f'Gross ₹{x.g.sum():,.2f}, net ₹{(x.g-x.refund).sum():,.2f}.'
 elif has('margin|profit|loss|contribution'):result=f'Contribution ₹{x.cm.sum():,.2f} or ₹{x.cm.mean():.2f} per order.'
 elif has('how many orders|order count|total orders'):result='Delivered orders only.'
 else:return 'I can calculate AOV, margin, GMV, repeat, on-time, refunds, order count, break-even and rider cost changes. Try “Night margin in Mumbai”.'
 return scope+' · '+result
