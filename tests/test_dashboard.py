from pathlib import Path
import sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
from streamlit.testing.v1 import AppTest
a=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),default_timeout=120).run()
def check():
 assert not a.exception,a.exception
 print([x.value for x in a.metric])
check()
a.multiselect[1].select('Night').run();check()
assert [m.value for m in a.metric]==['29,343','13,940,154.26','475.08','-21.52','85.72','80.31']
a.multiselect[0].select('Hyderabad').run();check()
assert a.metric[3].value=='-52.14'
a.multiselect[2].select(1)
a.multiselect[3].select('free_delivery')
a.multiselect[4].select(0).run();check()


for widget in a.multiselect:widget.set_value([])
for page in ['Unit economics','Fee experiment','Customers','Forecast','Ask the data']:
 a.radio[0].set_value(page).run()
 print(page);check()
 if page=='Unit economics':
  a.slider[1].set_value(-10).run();check()
 if page=='Ask the data':
  for button in range(5):a.button[button].click().run();check()

import pandas as pd
from src.questions import answer
data=pd.read_csv('data/dashboard.csv.gz')
experiment=pd.read_csv('data/experiment.csv')
for prompt,expected in [
 ('Which city loses the most money?', 'Gurugram ₹-265,379.95'),
 ('Which city has the worst margin per night order?', 'Hyderabad ₹-52.14'),
 ('Which city has the highest overall net GMV?', 'Bengaluru ₹32,123,771.74'),
 ('How many orders to break even in Mumbai?', '10,732'),
 ('What if rider costs decrease by 10%?', '-15.72'),
 ('Should we discontinue free delivery?', '14.85%')]:
 result=answer(prompt,data,experiment)
 assert expected in result,(prompt,result)
 print(result)


from src.planning import city_policy, plan
base = city_policy(data)
stress = city_policy(data, -5, 3)
assert list(base.index[base.Paid > 0]) == ['Bengaluru', 'Mumbai']
assert list(stress.index[stress.Paid > 0]) == ['Bengaluru']
assert list(base[['Paid','Free']].sum().round()) == list(plan(data)[2]['Contribution (INR)'])
a.radio[0].set_value('Forecast').run()
check()
assert [widget.value for widget in a.slider] == [-5, 3]
a.slider[0].set_value(0)
a.slider[1].set_value(0).run()
check()
assert any('Bengaluru, Mumbai' in item.value for item in a.markdown)
print('City stress test passed')

a.toggle[0].set_value(True).run()
check()
assert a.metric[0].value == '29,343'
for stop in [1,2,3]:
    next(w for w in a.selectbox if w.label == 'Tour stop').select_index(stop).run()
    check()
a.toggle[0].set_value(False).run()
check()
assert len(a.radio[0].options)==6
print('Tour passed')
