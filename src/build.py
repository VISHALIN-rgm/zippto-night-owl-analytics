import sqlite3,csv,json,sys,math,gzip,statistics as st
from pathlib import Path
root=Path(sys.argv[1])
db=sqlite3.connect(':memory:')
def q(s):return db.execute(s).fetchall()
def export(name,s):
 c=db.execute(s)
 with (gzip.open(name,'wt',newline='') if name.endswith('gz') else open(name,'w',newline='')) as f:
  w=csv.writer(f);w.writerow([x[0] for x in c.description]);w.writerows(c)
for t in ['orders','customers','experiment_assignment','stores','cost_rider_by_hour']:
 with open(root/(t+'.csv')) as f:
  r=csv.reader(f); h=next(r)
  q(f"create table {t} ({','.join(h)})")
  db.executemany(f"insert into {t} values ({','.join('?' for _ in h)})",r)
cost=json.loads((root/'cost_sheet.json').read_text())
assert list(cost.values())[:3]==[.22,7,2300]
db.executescript("""
create table u as select * from orders where rowid in (select min(rowid) from orders group by order_id);
create table clean as
with refunds as (select substr(order_id,1,length(order_id)-2) id,-sum(gmv) refund from u where status='REFUNDED' and is_test='False' group by 1),
local as (select o.*,datetime(created_at,case when created_at like '%Z' then '+330 minutes' else '+0 minutes' end) ts from u o where status='DELIVERED' and is_test='False')
select order_id,customer_id,store_id,s.city,date(ts) dt,cast(strftime('%H',ts) as int) hr,
gmv*1 g,discount*1 d,delivery_fee*1 fee,coalesce(refund,0) refund, delivered_minutes*1<=promised_minutes*1 timely
from local join stores s using(store_id) left join refunds on id=order_id;
create table slots as with recursive dates(dt) as (values('2026-09-28') union all select date(dt,'+1 day') from dates where dt<'2026-11-22')
select s.city,s.store_id,dates.dt,count(order_id) n from stores s cross join dates left join clean c on c.dt=dates.dt and c.store_id=s.store_id and hr<4 where night_enabled='True' group by 1,2,3;
create table f as
with base as (select c.*,experiment_group arm,1+cast((julianday(c.dt)-julianday('2026-09-28'))/7 as int) wk,
case when hr<4 then 'Night' else 'Day' end band,.22*(g-d)+fee rev,rider_cost_per_order*1 rider,case when hr<4 then 2300.0/n else 0 end fixed
from clean c join experiment_assignment using(customer_id) join cost_rider_by_hour on hr=cast(hour as int) left join slots using(store_id,dt) where c.dt>='2026-09-28')
select *,rev-rider-7-fixed cm from base;
create table users as select customer_id,experiment_group arm,count(order_id) n,coalesce(sum(g),0) sales,coalesce(sum(cm),0) margin,coalesce(sum(cm+fixed),0) variable from experiment_assignment left join (select * from f where hr<4) using(customer_id) group by 1;
""")
queries=[
"select count(*) from clean",
"select city, round(sum(g-refund),2) from f group by city order by 2 desc",
"select 100.0*avg(hr<4) from f",
"select band,avg(g) from f group by band",
"select band,100*avg(timely) from f group by band",
"select band,(sum(cm)-case when band='Night' then (select 2300*count(*) from slots where n=0) else 0 end)/count(*) from f group by band",
"select city,(sum(cm)-2300*(select count(*) from slots s where n=0 and s.city=f.city))/count(*) m from f where hr<4 group by city order by m limit 1",
"select 100*avg(n>=2) from users where n>0",
"select band,100*sum(refund)/sum(g) from f group by band",
"select count(*)-(select count(*) from u) from orders",
"select count(*) from orders where created_at like '%Z'",
"with a as (select avg(case when arm='free_delivery' then n end) t,avg(case when arm='control' then n end) c from users) select t,c,100*(t/c-1) from a"]
for i,s in enumerate(queries):print(i+1,q(s))
for s in ["select count(*),count(distinct order_id),sum(city!=s.city) from (select order_id,store_id,city as rawcity from u) join stores s using(store_id)".replace("sum(city","sum(rawcity"),"select status,is_test,count(*) from u group by 1,2","select count(*),sum(n=0),sum(n) from slots","select band,count(*),sum(cm),sum(fixed),avg(d),avg(fee),avg(rev),avg(rider) from f group by 1","select city,count(*),avg(cm),sum(cm) from f where hr<4 group by 1","select arm,count(*),sum(n>0),sum(n>=2) from users group by arm","select wk,count(*) from f where hr<4 group by 1","select count(*),sum(refund>0),min(dt),max(dt) from clean","select count(*) from clean where dt>='2026-09-28'"]:print(q(s))

print(q("select count(*),sum(o.city!=s.city) from orders o join stores s using(store_id)"))
print(q("select count(*) from (select order_id from orders group by order_id having count(distinct datetime(created_at,case when created_at like '%Z' then '+330 minutes' else '+0 minutes' end))>1)"))
print(q("select arm,avg(fee),avg(fee=0) from f where hr<4 group by arm"))
print(q("select arm,city,count(*) from users join customers using(customer_id) group by 1,2"))
export('data/economics.csv','select city,band,hr,count(*) orders,sum(g) GMV,sum(d) discount,sum(fee) fees,sum(rev) revenue,sum(rider) rider,7*count(*) packaging,sum(fixed) store,sum(cm) margin,avg(cm) per_order from f group by 1,2,3')
export('data/dashboard.csv.gz','select dense_rank() over(order by customer_id) buyer,city,band,hr,wk,arm,g,refund,timely,cm,rev,rider,fixed from f')
labels=['Delivered orders after cleaning (16 weeks)','Net GMV by city, ranked','Night share of deliveries','Average order value','On-time deliveries','Contribution per delivery','Lowest night contribution per delivery','Repeat rate among night buyers','Refunds as share of GMV','Duplicate rows removed','Raw UTC timestamps','Night orders per assigned user and lift']
def display(i,rows):
 if i==11:
  t,c,lift=rows[0]
  return f'Free {t:.4f} | Paid {c:.4f} | Lift {lift:.2f}%'
 def fmt(v):
  if i in (0,9,10):return f'{v:,}'
  if i in (2,4,7,8):return f'{v:.2f}%'
  return f'INR {v:,.2f}'
 return ' | '.join(' '.join([*r[:-1],fmt(r[-1])]) for r in rows)
with open('reports/answers.csv','w',newline='') as file:
 w=csv.writer(file);w.writerow(['Q','Question','Result','SQLite','Answer'])
 for i,s in enumerate(queries):
  rows=q(s)
  w.writerow([i+1,labels[i],display(i,rows),s,str(rows)])
pre=dict(q("select customer_id,count(*) from clean where dt<'2026-09-28' group by 1"))
weekly={(k,w):n for k,w,n in q("select customer_id,wk,count(*) from f where hr<4 group by 1,2")}
def metrics(arm):
 rows=q(f"select customer_id,n,sales,margin,variable from users where arm='{arm}'")
 aov=sum(r[2] for r in rows)/sum(r[1] for r in rows)
 avg=st.mean(r[1] for r in rows)
 return list(zip(*[[pre.get(k,0),100*(n>0),n,aov+(g-aov*n)/avg,m,v,*[weekly.get((k,j),0) for j in range(1,9)],sum(weekly.get((k,j),0)*(1 if j<=4 else -1) for j in range(1,9))] for k,n,g,m,v in rows]))
tests=[]
results=[]
for label,a,b in zip(['Pre orders','Conversion %','Orders/user','AOV','CM/user','Variable/user']+['Week '+str(j) for j in range(1,9)]+['Early - late'],metrics('control'),metrics('free_delivery')):
 diff=st.mean(b)-st.mean(a);se=math.sqrt(st.variance(a)/len(a)+st.variance(b)/len(b))
 results.append([label,st.mean(a),st.mean(b),diff,diff-1.96*se,diff+1.96*se,math.erfc(abs(diff/se)/math.sqrt(2))])
 tests.append(f'{label:14} {st.mean(a):8.3f} {st.mean(b):8.3f} {diff:8.3f}  [{diff-1.96*se:7.3f}, {diff+1.96*se:7.3f}] {math.erfc(abs(diff/se)/math.sqrt(2)):.4f}')
with open('data/experiment.csv','w',newline='') as file:
 w=csv.writer(file);w.writerow(['Metric','Control','Free','Change','Low','High','p']);w.writerows(results)
export('data/cohorts.csv','select n>0 night,count(*) assigned,avg(coalesce(day,0)) daytime from users left join (select customer_id,count(*) day from f where hr>=4 group by 1) using(customer_id) group by 1')
print(*tests,sep='\n')
print(q("select n>0,avg(coalesce(day,0)) from users left join (select customer_id,count(*) day from f where hr>=4 group by 1) using(customer_id) group by 1"))
exec(Path(__file__).with_name('report.py').read_text(encoding='utf8'))
