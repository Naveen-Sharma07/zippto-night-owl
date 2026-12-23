from experiment import *
from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
a=o.copy(); a['week']=(a.ts_ist-pd.Timestamp('2026-08-03')).dt.days//7+1
store=c.sql('select * from night_store').df().set_index('city').cost/8
k=a[a.band=='night'].groupby(['city','week']).size()
a['cm']=a.cm_before_store-[store[ci]/k[(ci,wk)] if b=='night' else 0 for ci,wk,b in zip(a.city,a.week,a.band)]
a['hour_band']=np.select([a.ts_ist.dt.hour<4,a.ts_ist.dt.hour<12,a.ts_ist.dt.hour<18],['00-04','04-12','12-18'],'18-24')
a['on_time']=a.delivered_minutes<=a.promised_minutes
a['rev']=0.22*(a.gmv-a.discount)+a.delivery_fee
a[['order_id','customer_id','store_id','city','week','hour_band','band','g','gmv','refund','cm','on_time']].to_parquet('orders_clean.parquet',index=False)
S=getSampleStyleSheet(); S['BodyText'].fontSize=9; S['BodyText'].leading=12
P=lambda t,s='BodyText':Paragraph(t,S[s]); H=lambda t:P(t,'Heading2')
def T(rows): return Table([[str(v) for v in r] for r in rows],style=[('GRID',(0,0),(-1,-1),.4,colors.grey),('FONTSIZE',(0,0),(-1,-1),8),('BACKGROUND',(0,0),(-1,0),colors.lightgrey)],hAlign='LEFT')
F=[P('Zippto night delivery: CFO memo','Title'),P('<b>Decision:</b> end free night delivery now. Keep night service in Bengaluru and Mumbai with the INR 25 fee. Close it in Gurugram and Hyderabad. Review Mumbai after 4 weeks, as it only breaks even.'),H('Evidence'),
P('1. <b>Nights lose money today.</b> Contribution per order is INR -21.52 at night and 97.17 by day since 28 Sep. All four cities are negative at night.'),
P('2. <b>Free delivery costs more than it brings.</b> It raised night orders per user 14.9% (p&lt;0.001), but night margin per user fell 31% and total margin per user (before store cost) fell 2.0% (INR -7.47, 95% CI -13.77 to -1.16).'),
P('3. <b>The lift did not last.</b> It was 37% in week 1 and about 0% in week 8. There was no significant change in night conversion or day orders.'),
H('City outlook if everyone paid the fee (8 weeks, from control users scaled up)'),
T([['City','Night profit, INR','Per order, INR'],['Bengaluru','+75,430','+7.9'],['Mumbai','-6,086','-0.7'],['Gurugram','-226,502','-47.9'],['Hyderabad','-210,871','-43.8']]),
H('Risks'),P('Only 8 weeks of data. The city outlook is a projection: it was not tested, and it assumes control users are representative. Store cost is treated as fully avoidable on closure. Closing two cities may lose some day orders from night customers. 85.72% of night customers ordered at night at least twice, so some habit exists; the experiment shows free delivery is not a lasting way to build it.'),PageBreak()]
F+=[H('Data quality'),T([['Issue','Rows','Fix'],['Duplicate order_id (app and legacy_pos)','3,702','Keep one'],['UTC timestamps (raw rows)','102,224','Add 5:30'],['City spelling variants','many','Map to 4 names'],['Test orders (after de-dup)','900','Remove'],['Cancelled (after de-dup)','8,661','Remove'],['Refund rows (after de-dup)','10,005','Join to parent order']]),P('340,249 raw rows, 336,547 after de-duplication, 316,981 clean delivered orders.')]
a2=a[a.since_launch]
g=a2.groupby(['hour_band','city']).agg(orders=('gmv','size'),gmv=('gmv','mean'),net_rev=('rev','mean'),cm=('cm','mean')).reset_index()
F+=[H('Unit economics since launch (per order, INR)'),P('Net revenue = 22% of (GMV - discount) + delivery fee. Contribution = net revenue - rider - packaging (7) - night store cost (2,300 per store-night). Refunds are not deducted, following the cost sheet; deducting them in full gives night -34.44 and day 86.76.'),T([['Hours','City','Orders','GMV','Net revenue','Contribution']]+[[r.hour_band,r.city,r.orders,f'{r.gmv:.0f}',f'{r.net_rev:.1f}',f'{r.cm:.1f}'] for r in g.itertuples()])]
F+=[H('Experiment: free delivery vs control'),P(f'Randomisation: {cnt.free_delivery} vs {cnt.control} users (sample ratio p={srm:.2f}); city mix p={city_p:.2f}; pre-launch orders and margin show no significant difference. All assigned users are included. Tests: Welch t-test; delta method for AOV.'),
T([['Metric (per user unless AOV)','Free','Control','Diff','95% CI','p']]+[[r.metric.replace(' (before store cost)',', pre-store'),f'{r.free:.3f}',f'{r.control:.3f}',f'{r.diff:.3f}',f'{r.ci_low:.3f} to {r.ci_high:.3f}',f'{r.p:.3f}'] for r in res.itertuples()]),Spacer(1,8),
T([['Week','Control night orders/user','Free','Lift %']]+[[i,f'{r.control:.4f}',f'{r.free_delivery:.4f}',f'{r.lift_pct:.1f}'] for i,r in w.iterrows()])]
F+=[H('AI judgment'),P('<b>Where AI helped:</b> Claude (an AI assistant) wrote the cleaning SQL, the analysis, the dashboard and the draft of this report.'),P('<b>Checks run:</b> row counts reconcile from raw to clean; duplicate order_ids agree on time, amount, city, status and customer after standardising; every refund matches a delivered order; randomisation was tested.'),P('<b>Where AI was wrong:</b> its first plain-language explanation said contribution margin is after refunds. The cost sheet formula does not deduct them. The margin here follows the cost sheet, with the other version shown as a sensitivity.'),PageBreak(),H('The 12 answers and queries')]
ans=open('answers.md').read().split('\n## Data')[0].split('\n')
ans=[l.split('|')[2].strip() for l in ans if l.startswith('| ') and l[2].isdigit()]
for q,v in zip(open('sql/02_questions.sql').read().split('-- Q')[1:],ans):
    n_,s=q.split('\n',1); F+=[P(f'<b>Q{n_}. Answer:</b> {v.replace(">","&gt;")}'),Preformatted(s.strip(),S['Code'],maxLineLength=85)]
F+=[H('Cleaning query'),Preformatted(open('sql/01_clean.sql').read(),S['Code'],maxLineLength=85)]
SimpleDocTemplate('report.pdf').build(F)
