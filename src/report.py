import textwrap
pages=[]
def page(title,tag):
 global y
 pages.append([])
 y=786
 line('ZIPPTO    /    NIGHT OWL                                      '+tag+'    /    0'+str(len(pages)),10,'B',True,34)
 line(title,23,'B',False,46)
def line(t,size=11,font='R',green=False,step=17):
 global y
 t=t.replace('\\','\\\\').replace('(','\\(').replace(')','\\)')
 color='0 .42 .39' if green else '.06 .12 .22'
 pages[-1].append(f'BT {color} rg /{font} {size} Tf 48 {y} Td ({t}) Tj ET')
 y-=step
 assert y>15,y
def head(t):line(t,14,'B',True,24)
def para(t):
 for row in textwrap.wrap(t,88):line(row)
 line('',step=7)
def mono(t):
 for row in t.splitlines():line(row,10,'M')
page('Keep the fee. Narrow the night pilot.','CFO MEMO')
head('INR 631,513 lost in eight weeks')
para("Pause expansion. Keep the INR 25 fee and run a four-week Bengaluru pilot with fewer overlapping night shifts. Review Mumbai, Hyderabad and Gurugram coverage using the pilot's results.")
head('1    Store coverage costs more than orders earn')
para('Each night order generates INR 48.71 before store costs. The network handles 32.7 orders per store-night and needs 47.2 at the current mix to break even. Across 896 shifts, INR 2.06 million of fixed expense turns positive variable contribution into a loss of INR 21.52 per order. Day orders earn INR 97.17.')
head('2    Two cities account for 84% of the loss')
para('Hyderabad loses INR 52.14 per order and Gurugram loses INR 50.65. Bengaluru is within INR 1.77 of break-even. Start there and require positive fully loaded contribution before adding coverage.')
head('3    The initial increase in orders faded')
para('Waiving INR 25 raises orders per assigned user by 14.85% but costs INR 12.48 per user even before shared store costs. By week eight the measured order lift is essentially zero. Conversion and basket size show no clear improvement.')
head('What could change the decision')
para('Closing stores may lengthen routes and erode the 80.31% night on-time rate. Compare matched catchments, track lost orders, rider cost and daytime contribution, and keep service at or above the current baseline. Eight weeks cannot establish lifetime value. Do not assume the high repeat rate pays for the waiver.')
head('Four-week decision')
para('At unchanged coverage, the paid scenario still loses INR 172,811 over four weeks. Test whether fewer shifts can close that gap. See page 7 for the assumptions and pilot plan.')
line('Finance review    /    28 September - 22 November 2026    /    INR',10,'B',True)
page('From 340,249 rows to 316,981 sales','DATA QUALITY')
head('Normalize first, then classify the local hour')
para('102,224 raw timestamps end in Z. Add 330 minutes to those only. Leave app timestamps in IST. All repeated IDs agree on the corrected timestamp. Night is [00:00, 04:00). The launch cutoff is 28 September 2026 at local midnight.')
para('Use the store directory for city. This resolves 102,359 raw differences including BLR, Bangalore, Bombay, Gurgaon, Hyd, case and trailing spaces. All 340,249 rows match stores. After deduplication 101,238 city labels differ from the directory.')
head('Reconciliation across all 16 weeks')
mono("""Stage                                     Removed       Remaining
Raw ledger                                                340,249
Keep first row per order ID                 3,702         336,547
Exclude test rows                             900         335,647
Exclude cancellations                       8,661         326,986
Separate refund entries                    10,005         316,981
Restrict to launch and later              143,255         173,726""")
line('')
para('There are 917 raw test flags. After deduplication these comprise 870 delivered and 30 cancelled rows. Strip the -R suffix and sum negative GMV as positive refund amounts. All 10,005 refunds link to delivered sales. Attribute each to the original order date and city. No refund counts as an order.')
head('AI review and a corrected mistake')
para('AI drafted the SQLite transformations, statistical tests and dashboard. Its first pass used DISTINCT across all columns and found only 1,133 duplicates. Comparing IDs exposed 2,569 more copies with changed city or timestamp encoding. A field comparison and a zero-conflict local timestamp check supported keeping one row per ID. The correction lowered delivered volume from 319,394 to 316,981.')
para('Cross-checks after joins recover all 173,726 launch sales and all 29,343 night sales. Store allocations sum to exactly 16 x 56 x INR 2,300.')
page('Night orders earn less at every stage','ECONOMICS')
head('Average INR per delivered order')
mono("""                              Day            Night
Orders                    144,383           29,343
GMV                        575.30           475.08
Discount                    11.73            10.84
Delivery fee                15.00            11.58
Net revenue                138.99           113.71
Rider                       34.81            58.00
Packaging                    7.00             7.00
Store                        0.00            70.23
Contribution                97.17           -21.52""")
line('')
para('Net revenue equals 22% of (GMV less discounts) plus fees. Deduct the hourly rider rate, INR 7 packaging and the store share. The supplied formula treats refunds separately in net GMV and refund rate. Figures round independently.')
para('Cross 16 enabled stores with 56 dates and left join orders. Divide INR 2,300 by volume within each store-date. Charge any empty shifts directly to city and network totals. All 896 shifts had orders. See economics.csv for each city and IST hour.')
head('Contribution margin per order since launch (INR)')
with open('data/economics.csv', newline='') as source:
    hourly = list(csv.DictReader(source))

def city_row(label, rows):
    def totals(band):
        selected = [r for r in rows if r['band'] == band]
        return sum(int(r['orders']) for r in selected), sum(float(r['margin']) for r in selected)

    day_n, day_cm = totals('Day')
    night_n, night_cm = totals('Night')
    mono(f'{label:<16}{day_cm/day_n:>12,.2f}{night_cm/night_n:>14,.2f}'
         f'{night_n:>16,}{night_cm:>17,.0f}')

mono(f'{"City":<16}{"Day/order":>12}{"Night/order":>14}{"Night orders":>16}{"Night total CM":>17}')
for city in ('Bengaluru', 'Mumbai', 'Gurugram', 'Hyderabad'):
    city_row(city, [r for r in hourly if r['city'] == city])
city_row('All cities', hourly)
line('')
head('Demand outlook and daytime overlap')
para('Night buyers averaged 3.439 daytime orders versus 3.437 among other assigned users. This comparison is observational and cannot establish incremental demand.')
para('Weeks 5-8 recorded 3,538, 3,637, 3,567 and 3,538 orders. A flat four-week moving average projects 3,570 per week for 23 Nov - 20 Dec, or 14,280 total. This short baseline assumes the trial fee mix and coverage. Reforecast after any intervention.')
page('More orders, lower contribution','EXPERIMENT')
head('Randomization and exposure')
para('Control has 20,902 users and free delivery has 21,098. Against a 50/50 split the two-sided allocation test gives p = 0.34. Pre-launch orders are balanced. City shares differ by less than one percentage point each. Observed night fees are uniformly INR 25 in control and zero in treatment.')
head('Free delivery minus control   /   95% intervals')
mono('Metric          Control     Free    Change       95% interval       p')
for row in tests:mono(row.replace(' 0.0000',' <.0001'))
line('')
para('All 42,000 assigned users enter the analysis, including non-buyers. Conversion is any night purchase, with differences in percentage points. Weekly rows show orders per user. Early minus late compares weeks 1-4 with 5-8 within user. The positive interaction supports fading lift. Individual weekly tests are exploratory.')
para('Use independent arm sample variances divided by arm sizes, summed for the variance of the difference. Report two-sided normal tests and +/- 1.96 standard errors. For AOV use the user influence (sales - arm AOV x orders) / mean orders. Basket mix can shift when the waiver changes who orders.')
head('Interpretation')
para('Allocated CM includes shared store expenses. Those shares depend on other users, so its interval is descriptive. Variable contribution excludes fixed costs and is the better fee decision metric at constant capacity. Shared rider congestion, seasonality and a short follow-up limit extrapolation to a full rollout.')
names=['Delivered orders | 16 weeks','Net GMV ranked | INR','Night share | %','GMV per order | INR','On time | %','Contribution per order | INR','Lowest night contribution | INR','Repeat night buyers | %','Refunded GMV | %','Duplicate rows','Raw UTC timestamps','Free / control / lift %']
for i,s in enumerate(queries):
 if i in (0,6):page('Business answers   /   '+('01 - 06' if not i else '07 - 12'),'SQLITE')
 if i == 0:
  line('The tables clean, f, slots, users and u used in these queries are defined in src/build.py.', 10, step=24)
 head(f'{i+1:02}   '+names[i])
 for row in textwrap.wrap('   /   '.join(' '.join(f'{v:,.6f}' if i==11 else f'{v:,.2f}' if isinstance(v,float) else str(v) for v in r) for r in q(s)),75):line(row,11,'B')
 for row in textwrap.wrap(s,78,break_on_hyphens=False):mono(row)
 line('',step=15)
page('What would make nights pay?','PILOT PLAN')
head('Orders per store-night   /   network average')
for label,value,color in [('Observed',29343/896,'0.17 0.35 0.58'),('Break-even',47.22,'0 .42 .39')]:
 pages[-1].append(f'{color} rg 155 {y-3} {value*7} 15 re f')
 line(label,11,'B',step=0)
 pages[-1].append(f'BT 0.06 .12 .22 rg /B 11 Tf {164+value*7} {y} Td ({value:.1f}) Tj ET')
 y-=26
para('At the observed mix, each shift needs about 14.5 more orders (+44.18%). This assumes the same variable contribution per order and no extra staffing. A paid pilot will have a different mix. Recalculate its threshold using actual paid orders.')
head('Four weeks under one fee policy   /   23 Nov - 20 Dec')
mono('Policy        Trial orders, W5-8    Projected orders    Contribution INR\nINR 25                     6,850              13,764            -172,811\nFree                       7,430              14,791            -478,507')
line('')
para('Scale each arm by 42,000 divided by its assigned users, including non-buyers. Scale variable contribution the same way, then subtract INR 1,030,400 for 448 shifts. Both scenarios lose money. The paid policy alone does not solve excess capacity.')
para('These scenarios assume stable demand, costs and capacity. The waiver effect faded, so recent averages may overstate future free orders. A full rollout could change congestion.')
head('How much confidence to place in demand estimates')
para('Four rolling tests gave the previous week a mean absolute error of 55 orders (1.54% WAPE), versus 89.1 (2.50%) for the four-week mean. Both use the trial mix. Four tests are too few to establish a reliable winner.')
head('Bengaluru pilot   /   four-week review')
para('Week 1    Match similar areas and record paid demand, on-time delivery and rider costs.')
para('Week 2    Reduce overlapping shifts in pilot areas. Keep comparison areas unchanged.')
para('Week 3    Track lost orders, route length, daytime sales and actual staffing savings.')
para('Week 4    Expand only if contribution after store costs is positive and on-time delivery holds at or above the local baseline. Restore coverage if service deteriorates.')
objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 7 /Kids ['+' '.join(f'{6+i*2} 0 R' for i in range(7))+'] >>']
for font in ['Helvetica','Helvetica-Bold','Courier']:objs.append(f'<< /Type /Font /Subtype /Type1 /BaseFont /{font} >>')
for i,p in enumerate(pages):
 stream='\n'.join(p)+'\n'
 objs.extend([f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /R 3 0 R /B 4 0 R /M 5 0 R >> >> /Contents {7+i*2} 0 R >>',f'<< /Length {len(stream)} >>\nstream\n{stream}endstream'])
pdf='%PDF-1.4\n';offsets=[]
for j,obj in enumerate(objs,1):
 offsets.append(len(pdf));pdf+=f'{j} 0 obj\n{obj}\nendobj\n'
start=len(pdf)
pdf+=f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'+''.join(f'{v:010} 00000 n \n' for v in offsets)+f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF'
Path('reports/report.pdf').write_bytes(pdf.encode('ascii'))
