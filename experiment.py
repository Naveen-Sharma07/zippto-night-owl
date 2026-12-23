import numpy as np, pandas as pd, duckdb
from scipy import stats
c=duckdb.connect(); c.execute(open('sql/01_clean.sql').read())
o=c.sql("select om.*, experiment_group g from om join exp using(customer_id)").df()
e=c.sql("select e.customer_id,experiment_group g,city from exp e join 'customers.csv' using(customer_id)").df().set_index('customer_id')
post=o[o.since_launch]; pre=o[~o.since_launch]; n=post[post.band=='night']; d=post[post.band=='day']
def per(x,col=None): 
    s=x.groupby('customer_id').size() if col is None else x.groupby('customer_id')[col].sum()
    return s.reindex(e.index).fillna(0)
m={'pre orders':per(pre),'pre margin':per(pre,'cm_before_store'),'night conversion':(per(n)>0)*1.0,'night orders':per(n),'day orders':per(d),'all orders':per(post),'margin/user (before store cost)':per(post,'cm_before_store'),'night margin/user':per(n,'cm_before_store')}
rows=[]
def test(name,a,b):
    diff=a.mean()-b.mean(); se=np.sqrt(a.var()/len(a)+b.var()/len(b)); p=stats.ttest_ind(a,b,equal_var=False).pvalue
    rows.append((name,a.mean(),b.mean(),diff,diff-1.96*se,diff+1.96*se,diff/b.mean()*100,p))
for k,v in m.items(): test(k,v[e.g=='free_delivery'],v[e.g=='control'])
for name,x in [('night AOV',n),('all AOV',post)]:
    u=x.groupby('customer_id').gmv.agg(['sum','size']).join(e.g)
    r={}
    for g,z in u.groupby('g'):
        R=z['sum'].sum()/z['size'].sum(); r[g]=(R,(z['sum']-R*z['size']).var()/len(z)/z['size'].mean()**2)
    a,b=r['free_delivery'],r['control']; diff=a[0]-b[0]; se=np.sqrt(a[1]+b[1])
    rows.append((name,a[0],b[0],diff,diff-1.96*se,diff+1.96*se,diff/b[0]*100,2*stats.norm.sf(abs(diff/se))))
res=pd.DataFrame(rows,columns=['metric','free','control','diff','ci_low','ci_high','lift_pct','p'])
cnt=e.g.value_counts(); srm=stats.chisquare(cnt).pvalue
city_p=stats.chi2_contingency(pd.crosstab(e.city,e.g)).pvalue
n=n.assign(week=(n.ts_ist-pd.Timestamp('2026-09-28')).dt.days//7+1)
w=n.groupby(['week','g']).size().unstack()/cnt
w['lift_pct']=(w.free_delivery/w.control-1)*100
if __name__=='__main__':
    print(res.round(4).to_string(index=False)); print('counts',cnt.to_dict(),'srm p',srm,'city p',city_p); print(w.round(4))
    print(post.groupby(['g','band'])[['cm_before_store','gmv','delivery_fee']].mean())
