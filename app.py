import streamlit as st, pandas as pd
st.set_page_config('Zippto night owl',layout='wide')
d=st.cache_data(lambda:pd.read_parquet('orders_clean.parquet'))()
st.title('Zippto night delivery')
for col,label in [('city','City'),('hour_band','Hour band'),('g','Experiment group')]:
    sel=st.sidebar.multiselect(label,sorted(d[col].unique()))
    if sel: d=d[d[col].isin(sel)]
lo,hi=st.sidebar.slider('Week (9 = night launch, 28 Sep)',1,16,(9,16)); d=d[d.week.between(lo,hi)]
if d.empty: st.info('No orders match these filters.'); st.stop()
rep=lambda x:(x.groupby('customer_id').size()>=2).mean()*100
k=st.columns(6)
for c,(n,v) in zip(k,[('Orders',f'{len(d):,}'),('GMV',f'₹{d.gmv.sum()/1e7:.2f} cr'),('AOV',f'₹{d.gmv.mean():.0f}'),('Margin/order',f'₹{d.cm.mean():.2f}'),('Repeat rate',f'{rep(d):.1f}%'),('On time',f'{d.on_time.mean()*100:.1f}%')]): c.metric(n,v)
def table(by): 
    g=d.groupby(by)
    t=g.agg(orders=('gmv','size'),gmv=('gmv','sum'),aov=('gmv','mean'),margin_per_order=('cm','mean'),on_time_pct=('on_time','mean'))
    t['on_time_pct']*=100; t['repeat_pct']=g.apply(rep); return t.round(2)
w=table('week')
for col,m in zip(st.columns(2)+st.columns(2),['orders','aov','margin_per_order','on_time_pct']):
    col.subheader(m.replace('_',' ').capitalize()); col.line_chart(w[m])
st.subheader('GMV and repeat rate by week'); a,b=st.columns(2); a.bar_chart(w.gmv); b.line_chart(w.repeat_pct)
st.subheader('Drill down: city, then store'); st.dataframe(table('city'),width='stretch')
city=st.selectbox('Open a city',sorted(d.city.unique())); d=d[d.city==city]; st.dataframe(table(['store_id','hour_band']),width='stretch')
st.caption('Repeat rate: share of customers with 2+ orders in the current selection. Night store cost is spread over each city-week’s night orders. Margin follows the cost sheet (refunds not deducted).')
