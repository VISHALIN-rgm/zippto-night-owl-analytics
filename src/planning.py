import pandas as pd
def plan(data):
    n=data[data.hr<4]
    w=n.groupby('wk').size().astype(float)
    t=pd.DataFrame({'Actual':w,'Previous week':w.shift(),'Four-week mean':w.shift().rolling(4).mean()}).dropna()
    err=t.iloc[:,1:].sub(t.Actual,axis=0).abs()
    scores=pd.DataFrame({'MAE (orders)':err.mean(),'WAPE (%)':100*err.sum()/t.Actual.sum()})
    rows=[]
    for arm,label,size in [('control','Paid (INR 25)',20902),('free_delivery','Free',21098)]:
        a=n[(n.wk>=5)&(n.arm==arm)]
        rows.append([label,len(a),round(len(a)*42000/size),round((a.cm+a.fixed).sum()*42000/size-n[n.wk>=5].fixed.sum())])
    return t,scores,pd.DataFrame(rows,columns=['Policy','Observed orders','Projected orders','Contribution (INR)'])
if __name__=='__main__':
    for frame in plan(pd.read_csv('data/dashboard.csv.gz')): print(frame)

def city_policy(data, demand_change=0, extra_rider_cost=0):
    """Allocate the network scenarios by store city at unchanged staffing."""
    recent = data.loc[(data.hr < 4) & data.wk.between(5, 8)].copy()
    recent['variable'] = recent.cm + recent.fixed
    fixed = recent.groupby('city').fixed.sum()
    result = pd.DataFrame(index=fixed.index)
    for arm, assigned, label in [('control', 20902, 'Paid'), ('free_delivery', 21098, 'Free')]:
        group = recent.loc[recent.arm == arm].groupby('city')
        orders = group.size() * 42000 / assigned
        variable = group.variable.sum() * 42000 / assigned
        if label == 'Paid':
            result['Paid orders'] = orders
            result['Paid break-even change %'] = 100 * (fixed / variable - 1)
        result[label] = (variable - orders * extra_rider_cost) * (1 + demand_change/100) - fixed
    return result.sort_values('Paid', ascending=False)
