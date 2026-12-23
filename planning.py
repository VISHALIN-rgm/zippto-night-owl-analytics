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
    for frame in plan(pd.read_csv('dashboard.csv.gz')): print(frame)
