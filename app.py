import pandas as pd
import numpy as np
import math
import streamlit as st
import altair as alt
from pathlib import Path

st.set_page_config(page_title="Night Owl | Zippto",page_icon="🌙",layout="wide")
st.markdown("""<style>
.block-container{padding-top:3.5rem;max-width:1450px}
[data-testid=stMetric]{border:1px solid #8296ac55;border-radius:13px;padding:14px}
[data-testid=stMetricValue]{font-size:clamp(18px,1.7vw,30px);font-weight:650}
.hero{padding:26px 30px;background:linear-gradient(115deg,#101d37,#17465a);border-radius:18px;color:white;margin-bottom:20px}
.hero b{color:#84ead6;font-size:12px;letter-spacing:2px}.hero h1{color:white;font-size:32px;padding:9px 0}.hero p{margin:0;color:#d8e6ee}
</style>""",unsafe_allow_html=True)
@st.cache_data
def load():
 return pd.read_csv('data/dashboard.csv.gz')
data=load()
night=data[data.hr<4]
exp=pd.read_csv('data/experiment.csv')
teal,red,blue='#008877','#dc5741','#5276c4'
def hero(tag,title,detail):
 st.markdown(f'<div class="hero"><b>ZIPPTO &nbsp; / &nbsp; {tag}</b><h1>{title}</h1><p>{detail}</p></div>',unsafe_allow_html=True)
def cards(items):
 for c,(k,v) in zip(st.columns(len(items)),items.items()):c.metric(k,v)
def summary(t):
 return {'Orders':len(t),'GMV ₹':t.g.sum(),'AOV ₹':t.g.mean(),'CM/order ₹':t.cm.mean(),'Repeat %':100*t.buyer.value_counts().ge(2).mean(),'On time %':100*t.timely.mean()}
def group(t,keys):
 return pd.DataFrame([dict(zip(keys,k if isinstance(k,tuple) else (k,)),**summary(v)) for k,v in t.groupby(keys)])
def show(chart,height=260):
 st.altair_chart(chart.properties(height=height),width='stretch')
def signed(t,key,val):
 show(alt.Chart(t).mark_bar(cornerRadius=4).encode(y=alt.Y(key+':N',sort='-x',title=None),x=alt.X(val+':Q'),color=alt.condition(alt.datum[val]>=0,alt.value(teal),alt.value(red)),tooltip=[key,alt.Tooltip(val+':Q',format=',.2f')]),190)
def table(t):
 st.dataframe(t,hide_index=True,width='stretch')
def target(t,fee=0,rider=0):
 v=t.cm.mean()+t.fixed.mean()+fee-t.rider.mean()*rider/100
 return math.ceil(t.fixed.sum()/v) if v>0 else None
weekly=night.groupby('wk').size().to_numpy()
baseline=weekly[-4:].mean()
DASHBOARD_URL = 'https://zippto-night-owl-analytics-bv7zgz5q97juzeitnkftmb.streamlit.app/'
REPORT_URL = 'https://github.com/VISHALIN-rgm/zippto-night-owl-analytics/blob/main/reports/report.pdf'
if st.query_params.get('view') == 'demo':
 st.title('Zippto Night Owl')
 st.caption('90-second walkthrough · AI-generated English narration')
 st.video('assets/NightOwl-Narrated.mp4')
 st.markdown(f'[Explore the dashboard]({DASHBOARD_URL}) · [Read the CFO report]({REPORT_URL})')
 st.stop()

st.sidebar.title('☾  Night Owl')
st.sidebar.caption('28 Sep – 22 Nov 2026 · IST')
tour = st.sidebar.toggle('60-second tour', value=False)
if tour:
 steps = [
  ('Overview', 'Where is the loss?', 'Compare night and day contribution. Each night order lost ₹21.52 after staffing.'),
  ('Unit economics', 'Can lower rider costs close the gap?', 'In the break-even simulator, set rider cost change to −10%. With the other controls at zero, each night order still loses ₹15.72.'),
  ('Fee experiment', 'Did free delivery pay off?', 'Compare the first and last weeks. The extra orders faded, while the waiver cost ₹12.48 per assigned customer across the trial.'),
  ('Forecast', 'Which city holds up?', 'Scroll to City stress test. At −5% demand and ₹3 extra rider cost, only Bengaluru stays positive with the fee. Reset both sliders to zero to see Mumbai turn positive too.')
 ]
 labels = [f'{i+1} / 4 · {item[0]}' for i,item in enumerate(steps)]
 step = labels.index(st.sidebar.selectbox('Tour stop',labels))
 page,question,hint=steps[step]
 st.sidebar.progress((step+1)/len(steps))
 st.sidebar.caption('Turn off the tour to explore all six pages and filters.')
 st.info(f'**{question}**  {hint}')
else:
 page=st.sidebar.radio('Workspace',['Overview','Unit economics','Fee experiment','Customers','Forecast','Ask the data'])
st.sidebar.link_button('Read CFO report', REPORT_URL)
st.sidebar.link_button('Watch 90-second demo', DASHBOARD_URL + '?view=demo')
st.sidebar.download_button('12 answers + SQL',Path('reports/answers.csv').read_bytes(),'answers.csv')
if page in ['Overview','Unit economics','Customers']:
 x=data
 st.sidebar.subheader('Night orders · all cities' if tour else 'Order filters')
 for key,label in [('city','City'),('band','Period'),('wk','Launch week'),('arm','Assignment'),('hr','Hour IST')]:
  pick=(['Night'] if key=='band' else []) if tour else st.sidebar.multiselect(label,sorted(data[key].unique()),placeholder='All')
  if pick:x=x[x[key].isin(pick)]
 if x.empty:
  st.warning('No matching orders. Check period and hour filters.');st.stop()
else:st.sidebar.caption('Full launch cohort · independent of order filters')
if page in ['Overview','Unit economics','Customers']:
 st.sidebar.download_button('Filtered city and hour report',group(x,['city','hr']).to_csv(index=False),'filtered.csv')
if page=='Overview':
 hero('NETWORK DECISION','Night delivery lost ₹6.32 lakh in eight weeks','All cities · ₹21.52 lost per night order versus ₹97.17 earned by day. Keep the fee and test narrower coverage.')
 st.caption('Filtered results below · Night covers 00:00–03:59 IST · Contribution includes allocated store costs.')
 st.info('Why Bengaluru? With the ₹25 fee and unchanged coverage, four-week contribution is projected at +₹31,296 there and +₹7,366 in Mumbai. Open Forecast to test demand and rider costs.')
 with st.expander('How to read the metrics'):
  st.write('GMV is gross order value before refunds. AOV is GMV divided by deliveries. CM is contribution after rider, packaging and allocated overnight store costs. On time means delivered within promised minutes. Repeat is the share of selected buyers with two or more selected orders.')
 metrics=list(summary(x).items())
 for start in (0,3):
  cards({k:f'{v:,.2f}' if k!='Orders' else f'{v:,}' for k,v in metrics[start:start+3]})
 st.caption('Repeat counts buyers with 2+ deliveries within each selection. GMV is before refunds.')
 table(group(x,['band']).round(2))
 a,b=st.columns(2)
 with a:
  metric=st.selectbox('Weekly trend',list(summary(x)),index=3)
  w=group(x,['wk','band']).rename(columns={'wk':'Week'})
  show(alt.Chart(w).mark_line(point=True,strokeWidth=3).encode(x='Week:O',y=alt.Y(metric+':Q',scale=alt.Scale(zero=False)),color=alt.Color('band:N',scale=alt.Scale(domain=['Day','Night'],range=[teal,blue]),title=None),tooltip=['Week','band',metric]))
 with b:
  st.subheader('Total contribution by city')
  signed(x.groupby('city').cm.sum().reset_index(name='Contribution ₹'),'city','Contribution ₹')
 st.subheader('Contribution per order by city and hour')
 h=x.groupby(['city','hr']).cm.agg(['mean','size']).reset_index()
 base=alt.Chart(h).encode(x=alt.X('hr:O',title='Order hour (IST)'),y=alt.Y('city:N',title=None),tooltip=['city','hr',alt.Tooltip('mean:Q',format='.2f',title='INR / order'),alt.Tooltip('size:Q',title='Orders')])
 show(base.mark_rect().encode(color=alt.Color('mean:Q',title='INR / order',scale=alt.Scale(scheme='redblue',domainMid=0))),170)
 st.caption('Red indicates losses and blue indicates positive contribution. Blank cells have no deliveries.')
 st.subheader('City details')
 table(group(x,['city','band']).round(2))
 city=st.selectbox('Drill into hourly performance',sorted(x.city.unique()))
 detail=group(x[x.city==city],['hr','arm']).round(2)
 table(detail)
 st.download_button('Download hourly breakdown',detail.to_csv(index=False),city+'.csv')
elif page=='Unit economics':
 hero('UNIT ECONOMICS','Where does the margin go?','Each step shows INR per selected delivery. Shared costs retain their original allocation.')
 a,b=st.columns(2)
 with a:
  st.subheader('Contribution waterfall')
  vals=[x.rev.mean(),-x.rider.mean(),-7,-x.fixed.mean(),x.cm.mean()]
  steps=['Revenue','Rider','Pack','Store','Margin']
  ends=np.cumsum(vals);ends[-1]=vals[-1]
  t=pd.DataFrame(dict(step=steps,start=ends-vals,end=ends,value=vals))
  base=alt.Chart(t).encode(x=alt.X('step:N',sort=steps,title=None,axis=alt.Axis(labelAngle=0)),y=alt.Y('end:Q',title='₹ per order'))
  show(base.mark_bar(size=41).encode(y2='start:Q',color=alt.condition(alt.datum.value>=0,alt.value(teal),alt.value(red)),tooltip=['step',alt.Tooltip('value',format='.2f')])+base.mark_text(dy=-9,color='#8595a5').encode(text=alt.Text('value:Q',format='.2f')))
  st.caption('Revenue = 22% × (GMV − discount) + delivery fee. Refunds enter net GMV separately.')
 with b:
  st.subheader('Margin by local hour')
  heat=x.groupby(['hr','city']).cm.mean().reset_index()
  show(alt.Chart(heat).mark_rect(cornerRadius=2).encode(x='hr:O',y='city:N',color=alt.Color('cm:Q',scale=alt.Scale(domainMid=0,range=[red,'#efeee5',teal]),title='₹ / order'),tooltip=['city','hr',alt.Tooltip('cm',format='.2f')]))
 st.subheader('Network break-even at the trial fee mix')
 v=(night.cm+night.fixed).mean()
 observed=len(night)/896
 needed=2300/v
 st.bar_chart(pd.DataFrame({'Orders per store-night':[observed,needed]},index=['Current','Required']),horizontal=True,height=165)
 st.caption(f'All nights, independent of filters · {observed:.1f} observed vs {needed:.1f} needed. Volume must rise {(needed/observed-1):.2%} if variable contribution and shift costs stay fixed.')
 st.subheader('Break-even simulator')
 st.caption('Hold mix and allocated store spend constant. Changes apply to each selected order. Volume is a user assumption, not an estimated response to price.')
 a,b,c=st.columns(3)
 fee=a.slider('Fee change ₹',0,40,0)
 rider=b.slider('Rider cost change %',-30,30,0)
 volume=c.slider('Order volume change %',-40,80,0)
 n=round(len(x)*(1+volume/100))
 total=n*((x.cm+x.fixed).mean()+fee-x.rider.mean()*rider/100)-x.fixed.sum()
 need=target(x,fee,rider)
 cards({'Scenario orders':f'{n:,}','Contribution':f'₹{total:,.0f}','Change':f'₹{total-x.cm.sum():+,.0f}','Break-even orders':f'{need:,}' if need else 'Unreachable'})
elif page=='Fee experiment':
 hero('RANDOMIZED TEST','The waiver lifted orders by 14.85%','Free delivery reduced variable contribution by ₹12.48 per assigned user. The frequency advantage faded by week eight.')
 cards({'Control users':'20,902','Free delivery':'21,098','Conversion change':'+0.35 pp','Allocated CM/user':'−₹19.17'})
 st.table(pd.DataFrame({'Outcome':['Orders per user','Variable contribution per user','Conversion','Basket value','Week 8 orders per user'],'Free minus paid':['+0.0966 (+14.85%)','−₹12.48','+0.35 pp','+₹0.99','≈ 0'],'95% interval':['0.067 to 0.126','−₹14.16 to −₹10.80','−0.43 to 1.14 pp','−₹4.21 to ₹6.19','−0.006 to 0.006'],'Interpretation':['Higher frequency','Lower contribution','Inconclusive','Inconclusive','No clear remaining lift']}))
 st.subheader('Extra night orders per assigned user')
 w=exp.iloc[6:14].copy()
 base=alt.Chart(w).encode(x=alt.X('Metric:O',title=None,axis=alt.Axis(labelAngle=0)))
 show(base.mark_area(opacity=.17,color=teal).encode(y=alt.Y('Low:Q',title='Free minus control'),y2='High:Q')+base.mark_line(point=True,color=teal).encode(y='Change:Q',tooltip=list(w.columns))+alt.Chart(pd.DataFrame({'zero':[0]})).mark_rule(color=red,strokeDash=[4,3]).encode(y='zero:Q'))
 st.caption('Shading shows pointwise 95% intervals. First four weeks minus last four weeks = +0.048 orders per user [0.032, 0.064]. Weekly comparisons are exploratory.')
 t=exp.iloc[:6].copy()
 t['p']=t.p.map(lambda p:'<0.0001' if p<.0001 else f'{p:.4f}')
 table(t.round(4))
 st.write('Assignment split p = 0.34. Pre-launch order rates were similar. All assigned users count, including non-buyers. Conversion is in percentage points. AOV uses a user-level ratio estimate.')
 st.info('Shared store allocation shifts with order volume. Use variable contribution for the fee decision at fixed capacity. Conversion and AOV intervals include zero.')
elif page=='Customers':
 hero('CUSTOMERS','Who comes back?','Segments reflect the selected orders. Narrowing the time window reduces the opportunity to repeat.')
 buyers=x.groupby('buyer').agg(orders=('g','size'),sales=('g','sum'),margin=('cm','sum'))
 buyers['Visits']=pd.cut(buyers.orders,[0,1,3,7,np.inf],labels=['1','2–3','4–7','8+'])
 segments=buyers.groupby('Visits',observed=True).agg(Buyers=('orders','size'),Orders=('orders','sum'),GMV=('sales','sum'),Contribution=('margin','sum')).reset_index()
 show(alt.Chart(segments).mark_bar(color=blue).encode(x='Visits:O',y='Buyers:Q',tooltip=list(segments.columns)),200)
 table(segments.round(2))
 st.subheader('Do night buyers order more by day?')
 c=pd.read_csv('data/cohorts.csv')
 c.night=c.night.map({1:'Night buyers',0:'No night order'})
 table(c.rename(columns={'night':'Full cohort','assigned':'Users','daytime':'Day orders per user'}).round(4))
 st.caption('Full 42,000-user cohort, independent of filters. The observed difference is under 0.002 orders per user. Self-selection prevents a causal interpretation.')
elif page=='Forecast':
 hero('DEMAND PLANNING','14,280 night orders over four weeks','23 Nov – 20 Dec 2026 · Flat recent demand with the trial fee mix and unchanged coverage.')
 errors=weekly[4:]-np.array([weekly[i-4:i].mean() for i in range(4,8)])
 half=3.18245*weekly[-4:].std(ddof=1)*math.sqrt(1.25)
 cards({'Weekly baseline':f'{baseline:,.0f}','Approx. 95% weekly range':f'{baseline-half:,.0f} – {baseline+half:,.0f}','Backtest MAE':f'{abs(errors).mean():.1f}','Last-week MAE':f'{abs(np.diff(weekly)[3:]).mean():.1f}'})
 t=pd.DataFrame({'Week':range(1,13),'Actual':[*weekly,*[None]*4],'Forecast':[None]*7+[weekly[-1]]+[baseline]*4})
 base=alt.Chart(t).encode(x='Week:O')
 show(base.mark_line(color=blue,point=True).encode(y=alt.Y('Actual:Q',scale=alt.Scale(zero=False),title='Orders'),tooltip=['Week','Actual'])+base.mark_line(color=teal,strokeDash=[6,3],point=True).encode(y='Forecast:Q',tooltip=['Week','Forecast']))
 st.info('Carrying forward week eight gives 3,538 orders per week, or 14,152 over four weeks. It had lower one-step error in this short test. Use 14,152–14,280 as two planning scenarios, not a confidence interval.')
 st.write('Solid line shows observed demand. Dashed line connects week eight to the next four forecasts. The four-week mean smooths spikes. Compare with carrying forward the previous week.')
 table(pd.DataFrame({'Week':range(5,9),'Observed':weekly[4:],'Prior four mean':weekly[4:]-errors,'Previous week':weekly[3:7]}))
 st.caption('Four rolling one-step tests only. The weekly Student t interval assumes independent normal demand around a constant mean over the last four weeks. Trend or policy changes can invalidate it. It is not a four-week total interval.')
 from src.planning import plan
 history,scores,cases=plan(data)
 st.subheader('Actual orders and one-week predictions')
 st.line_chart(history,y_label='Night orders',x_label='Launch week')
 st.table(scores.round(2))
 st.caption('MAE averages absolute errors. WAPE divides total absolute error by total observed orders. Both use weeks 5–8.')
 st.subheader('What if everyone paid the same fee?')
 st.dataframe(cases,hide_index=True)
 st.caption('Scale weeks 5–8 orders and variable contribution in each arm to 42,000 assigned users, then deduct ₹1,030,400 for 448 shifts. Assumes unchanged capacity and behaviour. The fading lift could make free demand lower.')
 st.download_button('Download policy scenarios',cases.to_csv(index=False),'policy.csv')
 st.subheader('City stress test')
 st.write('Which cities could cover staffing if demand or rider costs changed? Both sliders apply to both policies. Set both to zero for the base case.')
 from src.planning import city_policy
 left,right=st.columns(2)
 change=left.slider('Demand change (%)',-30,30,-5)
 extra=right.slider('Extra rider cost per delivery (₹)',0,15,3)
 impact=city_policy(data,change,extra)[['Paid','Free']]
 plot=impact.reset_index().melt('city',var_name='Policy',value_name='Contribution')
 bars=alt.Chart(plot).mark_bar().encode(y=alt.Y('city:N',title=None,sort=impact.index.tolist()),yOffset='Policy:N',x=alt.X('Contribution:Q',title='Four-week contribution after staffing (₹)'),color=alt.Color('Policy:N',scale=alt.Scale(domain=['Paid','Free'],range=['#087e78','#be6139'])),tooltip=['city','Policy',alt.Tooltip('Contribution:Q',format=',.0f')])
 show(bars+alt.Chart(pd.DataFrame({'zero':[0]})).mark_rule(color='#88939f').encode(x='zero:Q'),260)
 winners=', '.join(impact.index[impact.Paid>0]) or 'None'
 st.write(f'Cities with positive contribution under the ₹25 fee · {winners}')
 st.caption('All cities, weeks 5–8. Multiply each arm’s orders and variable contribution by 42,000 divided by its assigned users. Apply the demand change after adjusting rider costs. Keep ₹257,600 in staffing per city. These assumptions do not measure the effect of closing a store.')
 st.download_button('Download city comparison',impact.round(2).to_csv(),f'cities_demand_{change}_cost_{extra}.csv')

else:
 from src.questions import answer
 hero('ASK THE DATA','Explore the launch in plain English','Local question matching with live calculations. Defaults to night orders across all cities. No external AI service.')
 for prompt in ['Which city loses the most money?','Which city has the highest overall net GMV?','What if rider costs decrease by 10%?','How many orders to break even in Mumbai?','Should we discontinue free delivery?']:
  if st.button(prompt):st.session_state.setdefault('history',[]).append(prompt)
 prompt=st.chat_input('Ask about orders, margin, AOV, repeat, refunds, forecast or fees')
 if prompt:st.session_state.setdefault('history',[]).append(prompt)
 for prompt in st.session_state.get('history',[])[-5:]:
  st.chat_message('user').write(prompt)
  st.chat_message('assistant').text(answer(prompt,data,exp))
