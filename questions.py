import math,re

def answer(prompt,data,exp):
 q=prompt.lower().replace('free-delivery','free delivery').replace('break-even','break even')
 q=re.sub(r'\b(bangalore|blr)\b','bengaluru',q).replace('bombay','mumbai').replace('gurgaon','gurugram')
 has=lambda s:bool(re.search(s,q))
 cities=[c for c in data.city.unique() if c.lower() in q]
 if len(cities)>1 or has(r'week \d|yesterday|today|hour [0-9]|\bday\b.*night|night.*\bday\b'):
  return 'Try one city and one period across all eight launch weeks. Use Overview for detailed filters.'
 period='Day' if has(r'\bday(time)?\b') else 'Night'
 if has('all periods|all hours|both periods|overall|all orders'):period='All periods'
 x=data if period=='All periods' else data[data.band==period]
 if cities:x=x[x.city==cities[0]]
 scope=f"{cities[0] if cities else 'Network'} · {period} · {len(x):,} orders"
 if has('forecast|predict|free delivery|waiver|experiment') and (cities or period!='Night'):
  return 'Forecast and experiment results cover network-wide night orders only.'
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
  if not x.fixed.sum():return scope+' · No overnight store expense is allocated to this selection.'
  v=(x.cm+x.fixed).mean()
  result=f'{math.ceil(x.fixed.sum()/v):,} orders cover ₹{x.fixed.sum():,.0f} in store costs at ₹{v:.2f} variable contribution per order.'
 elif has('which city|worst city|best city|biggest loss|rank cities|top city'):
  if cities:return 'Remove the city name to compare all four cities.'
  groups=x.groupby('city')
  unit='₹'
  suffix=''
  if has('net gmv'):y,label=groups.g.sum()-groups.refund.sum(),'net GMV'
  elif has('gmv'):y,label=groups.g.sum(),'gross GMV'
  elif has('aov|average order'):y,label=groups.g.mean(),'average basket'
  elif has('on.time|refund|repeat'):
   unit,suffix='','%'
   if has('on.time'):y,label=100*groups.timely.mean(),'on-time rate'
   elif has('refund'):y,label=100*groups.refund.sum()/groups.g.sum(),'refund rate'
   else:y,label=100*x.groupby(['city','buyer']).size().ge(2).groupby(level=0).mean(),'repeat rate'
  elif has('per (night |day )?order'):y,label=groups.cm.mean(),'contribution per order'
  elif has('loss|lose|profit|contribution|margin|money'):y,label=groups.cm.sum(),'total contribution'
  elif has('orders|volume'):y,label,unit=groups.size(),'orders',''
  else:return 'Specify a city metric such as net GMV, orders or contribution per order.'
  low=has('lowest|least|fewest|smallest|worst|negative|lose|loss')
  if label=='refund rate' and has('worst'):low=False
  if has('least loss|smallest loss|loses the least'):low=False
  ranking=y.sort_values(ascending=low)
  result=label.capitalize()+(' (ascending)' if low else ' (descending)')+' · '+', '.join(f'{k} {unit}{v:,.2f}{suffix}' if unit or suffix else f'{k} {v:,}' for k,v in ranking.items())
 elif has('repeat'):result=f'{100*x.buyer.value_counts().ge(2).mean():.2f}% of buyers placed multiple orders.'
 elif has('refund'):result=f'{100*x.refund.sum()/x.g.sum():.2f}% of GMV refunded.'
 elif has('on.time'):result=f'{100*x.timely.mean():.2f}% delivered on time.'
 elif has('aov|average order'):result=f'Average basket ₹{x.g.mean():,.2f}.'
 elif has('gmv'):result=f'Gross ₹{x.g.sum():,.2f}, net ₹{(x.g-x.refund).sum():,.2f}.'
 elif has('margin|profit|loss|contribution'):result=f'Contribution ₹{x.cm.sum():,.2f} or ₹{x.cm.mean():.2f} per order.'
 elif has('how many orders|order count|total orders'):result='Delivered orders only.'
 else:return 'I can calculate AOV, margin, GMV, repeat, on-time, refunds, order count, break-even and rider cost changes. Try “Night margin in Mumbai”.'
 return scope+' · '+result
