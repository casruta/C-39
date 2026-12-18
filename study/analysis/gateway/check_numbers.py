"""Reconcile selected published values. Reads local CSV only. Python standard library.
All dollar flows and NPVs here are millions of constant 2012 Canadian dollars.
Output checks concern historical assumptions. No probability of proceeding is assigned.
"""
import csv,re
from decimal import Decimal as D
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parent
def data(name):
 with ((root.parent.parent/'data'/'records'/'G' if name in ('sources.csv','measures.csv') else root)/name).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))
def value(t):return D(t.replace(',','').replace('(','-').replace(')',''))
slices={row['source_id']:row for row in data('sources.csv') if row['source_id'].startswith('G')}
measures=[r for r in data('measures.csv') if r['project_id']=='NG' and r['sources'].startswith('G')]
for r in measures:
 assert all(i in slices for i in r['sources'].split('|'))
assert len(measures)==len(set((r['measure'],r['as_of']) for r in measures))
def obs(term):
 matches=[r for r in measures if term==r['measure'] or r['measure'].endswith(' — '+term)]
 assert len(matches)==1,(term,matches)
 return D(matches[0]['value'])
def quoted(key):
 return slices[key]['excerpt']
def npv_row(key):
 row=quoted(key).split()
 assert row[:4]==['NPV','at','2012','at']
 vals=[value(x) for x in row[5:]]
 assert len(vals)==18
 return vals
report=[]
def fmt(x):
 if x is None:return ''
 return str(D(x).quantize(D('0.000001'))) if D(x)%1 else str(int(x))
def compare(label,calc,printed,keys,allow=0,unit='million 2012 CAD'):
 diff=calc-printed
 if abs(diff)>D(allow):raise AssertionError((label,calc,printed,diff))
 report.append([label,unit,fmt(calc),fmt(printed),fmt(diff),fmt(allow),keys])
def show(label,x,keys,unit='million 2012 CAD'):
 report.append([label,unit,fmt(x),'','','',keys])
# More detailed spill rows in Appendix C cause small differences relative to Table 5.1.
keys=['G034','G041','G037','G038','G039','G040']
tot=[value(x) for x in quoted('G014').split()[3:]]
assert len(tot)==len(keys)
measured=[D(r['value']) for r in measures if r['measure'].startswith('Modelled social net benefit at 8%')]
assert tot==measured
for ix,key in enumerate(keys):
 z=npv_row(key)
 compare(f'Table 5.1 vs Appendix C case {ix}',tot[ix],z[-1],'G014|'+key)
 compare(f'Rounded appendix components case {ix}',sum(z[:-1]),z[-1],key,allow=2)
for key,rate in [('G035',5),('G036',10)]:
 z=npv_row(key)
 compare(f'No price change at {rate} percent',z[-1],obs(f'Modelled social net benefit at {rate}% — No higher oil price'),key)
base=npv_row('G034'); alternative=npv_row('G041')
assert base[:6]==alternative[:6] and base[9:17]==alternative[9:17] and alternative[6:9]==[0,0,0]
assert base[:5]==[obs(v) for v in ['Net project cash flows','Project property taxes','Project income taxes','Assumed benefit from lower unemployment','Mainline displacement cost']]
assert base[6:9]==[obs(v) for v in ['Private producer price benefit','Taxes and royalties on higher producer revenue','Additional refinery costs']]
compare('Price effect net of Canadian refinery costs vs difference between cases 0 and 1',sum(base[6:9]),tot[0]-tot[1],'G014|G034|G041')
compare('CFN change in treatment of taxes and labour',tot[1]-sum(base[1:4]),obs('Coastal First Nations recalculation of sponsor sensitivity 1'),'G014|G022|G023|G068|G069')
compare('Net price effect without discount vs operations price line',sum(value(x) for x in quoted('G042').split()[7:10]),obs('GDP from higher prices'),'G042|G049|G054|G055')
m=data('national_components.csv')
assert len(m)==6 and m[-1]['component']=='total'
natkeys='|'.join(row['source_id'] for row in m)+'|G045|G046'
for col,name in [('gdp','Canadian GDP'),('government_revenue','Government revenue'),('labour_income','Labour income'),('federal_revenue','Federal government revenue'),('provincial_revenue','Provincial government revenue'),('employment_person_years','Cumulative employment')]:
 qty=sum(D(row[col]) for row in m[:-1])
 assert obs(name)==D(m[-1][col])
 emp=col=='employment_person_years'
 compare('Canada macroeconomic components for '+name,qty,obs(name),natkeys,1 if emp else 0,'person-years' if emp else 'million 2012 CAD')
compare('Federal plus provincial revenue',obs('Federal government revenue')+obs('Provincial government revenue'),obs('Government revenue'),'G045|G046')
price_gdp=sum(D(row['gdp']) for row in m[2:5])
assert price_gdp==obs('GDP from higher prices')+obs('GDP from reinvestment')+obs('GDP from production after reinvestment')
show('GDP labelled as price, reinvestment and subsequent production',price_gdp,'G049|G051|G052')
show('Share of macroeconomic GDP projection in these three rows',100*price_gdp/obs('Canadian GDP'),'G044|G049|G051|G052','percent')
show('Construction and operations GDP rows',obs('GDP from construction')+obs('GDP from operations'),'G047|G048')
# Timing check only. A 2019 end-year flow is eight periods from start 2012.
# Discount separately the complete short blocks. Do not interpolate missing 2029–46.
annual=defaultdict(lambda:defaultdict(D))
fields=set()
for row in data('flows.csv'):
 label,y,col=row['model_line'],int(row['year']),int(row['column_excluding_year'])
 assert (label,y,col) not in fields
 fields.add((label,y,col))
 annual[label][y]+=D(row['million_cad_2012'])
assert len(fields)==27
def present(amounts,rate=D('0.08')):
 return sum(x/(1+rate)**(y-2011) for y,x in amounts.items())
for label,printed,keys in [('base_mainline',obs('Mainline displacement cost'),'G034'),('sensitivity_2_net_price',tot[2]-tot[1],'G037|G041'),('sensitivity_4_excess_capacity',tot[4]-tot[3],'G038|G039')]:
 compare('Rounded annual flows for '+label,present(annual[label]),printed,keys,1)
# Stated annual cost assumptions already contain probability-weighted expected values.
def dollars(key):return [D(a) for a in re.findall(r'\$(\d+(?:\.\d+)?)',quoted(key))]
ghg=dollars('G032')
assert ghg==[D('2.00'),D('4.00')]
assert [x*dollars('G029')[0]/D(1000000) for x in (100000,200000)]==ghg
compare('Annual greenhouse gas cost schedule',present({year:-ghg[int(year>=2019)] for year in range(2015,2049)}),obs('Greenhouse gas cost'),'G026|G029|G030|G032',D('0.5'))
spill=sum(sum(dollars(k)) for k in ['G101','G102','G103'])
assert spill==D('12.42')
compare('Annual spill expectations as positive cost',present({year:spill for year in range(2019,2049)}),obs('Aggregate spill cost expectation'),'G033|G101|G102|G103',D('0.5'))
with (root/'reconciliation.csv').open('w',encoding='utf8',newline='') as f:
 writer=csv.writer(f,lineterminator='\n')
 writer.writerow(['check','unit','calculated','reference','calculated_less_reference','tolerance','sources'])
 writer.writerows(report)
print(len(report),'reconciliations and analytical subtotals')
