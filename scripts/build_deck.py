"""Build the submission PDF on Windows with ReportLab and the Segoe UI fonts."""

from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'submission/deck/mootrade.pdf'
pdfmetrics.registerFont(TTFont('Segoe','C:/Windows/Fonts/segoeui.ttf'))
pdfmetrics.registerFont(TTFont('SegoeBold','C:/Windows/Fonts/segoeuib.ttf'))
W,H=960,540
BG='#F8F7F3'; INK='#152333'; MUTED='#56616C'; ORANGE='#D95420'; LINE='#D8DBDB'; GREEN='#217359'
c=canvas.Canvas(str(OUT),pagesize=(W,H),pageCompression=1)
c.setTitle('MooTrade | Competition presentation')
c.setAuthor('MooTrade')
c.setSubject('Moomoo x Qoder AI Trading Agent Challenge. Strategy, risk controls, paper fills and results.')
page=0

def text(x,y,value,size=23,bold=False,color=INK):
    assert pdfmetrics.stringWidth(value,'SegoeBold' if bold else 'Segoe',size)<=W-x-40, value
    c.setFillColor(HexColor(color)); c.setFont('SegoeBold' if bold else 'Segoe',size)
    c.drawString(x,H-y-size*.82,value)

def line(x1,y1,x2,y2,color=LINE,width=1):
    c.setStrokeColor(HexColor(color));c.setLineWidth(width);c.line(x1,H-y1,x2,H-y2)

def slide(title,dark=False):
    global page
    page+=1
    c.setFillColor(HexColor(INK if dark else BG));c.rect(0,0,W,H,fill=1,stroke=0)
    if title:text(54,48,title,35,True)

def finish():c.showPage()

slide('',True)
c.setFillColor(HexColor('#FF6900'));c.rect(0,0,W,H,fill=1,stroke=0)
text(56,112,'MooTrade',86,True,color='#FFFFFF')
text(62,230,'Paper trading with Qoder',32,color='#FFFFFF')
text(62,350,'Moomoo x Qoder AI Trading Agent Challenge',24,color='#FFFFFF')
text(62,398,'2026',24,color='#FFFFFF')
finish()

slide('From research to execution')
for y,title,detail in [
 (130,'Three Qoder Cloud Agents','Coordinator, researcher and independent risk auditor.'),
 (220,'Deterministic Python','Computes the signal, position size and risk decision.'),
 (310,'One paper-only broker adapter','Submits only after risk checks and owner authority.'),
 (400,'Reconciliation and audit','Broker status confirms fills. SQLite preserves events.')]:
 text(56,y,title,27,True);text(56,y+37,detail,22)
finish()

slide('Strategy: SPY, SH or cash')
text(56,114,'SPY 10-session return sets direction and allocation.',24)
text(56,177,'Absolute return',22,True);text(530,177,'Target allocation',22,True)
for y,left,right in [(223,'Below 1.5%','Cash'),(268,'1.5% to below 3%','10%'),(313,'3% to below 5%','25%, or 40% with trend confirmation'),(358,'5% or more','40%')]:
 text(56,y,left,22);text(530,y,right,20)
text(56,423,'Positive selects SPY. Negative selects SH.',23,True)
text(56,465,'20-session annualised volatility above 40% forces cash.',21)
finish()

slide('Risk limits')
rows=[('Position cap','Lower of 40% of equity and $40,000'),('Daily drawdown','2% blocks new buying'),('Portfolio','One directional ETF position, cash-only'),('Data freshness','Quote within 300s, account within 60s'),('Cash reserve','$5 minimum buffer'),('Order controls','Durable keys, reconciliation and kill switch')]
for i,(label,value) in enumerate(rows):
 y=133+i*49
 text(56,y,label,22,True);text(300,y,value,22)
text(56,451,'Every supervised order needs exact owner approval.',22,True)
finish()

slide('A broker-confirmed paper fill')
text(56,124,'288 SH',65,True);text(505,124,'$34.84',65,True,color=ORANGE)
text(59,200,'Shares bought',23);text(509,200,'Average fill price',23)
for y,when,event in [(284,'19 November','Qoder reviewed the bearish 288 SH proposal.'),(346,'20 Nov, 14:35 UTC','Executor received ACKNOWLEDGED.'),(408,'20 Nov, 14:43 UTC','Separate broker read confirmed FILLED.')]:
 text(56,y,when,21,True);text(320,y,event,22)
text(56,468,'Order 3120451',20,color=MUTED)
finish()

slide('An uncertain order stopped trading')
for y,date,title,detail in [
 (136,'23 NOV','UNKNOWN','A transport failure left the submission outcome uncertain.'),
 (251,'24-25 NOV','ABSTAINED','Scheduled runs blocked new submissions. No blind retry.'),
 (366,'27 NOV','RESOLVED','Owner-gated broker checks resolved the local record to REJECTED.')]:
 text(56,y,date,22,True,ORANGE);text(240,y,title,25,True);text(240,y+43,detail,21)
finish()

slide('Recorded paper-account results')
text(56,121,'-0.0906%',54,True);text(540,121,'0.2315%',54,True,color=ORANGE)
text(59,187,'Account return',23);text(544,187,'Sampled maximum drawdown',23)
data=json.loads((ROOT/'submission/dashboard.json').read_text())
pts=data['responses']['analytics']['datasets'][0]['curves'][0]['points']
vals=[p['value'] for p in pts]
text(56,232,'Equity indexed to 100',20)
x0,x1,y0,y1=145,890,270,379
lo,hi=99.75,100.20
for tick in [99.8,100,100.2]:
 yy=y1-(tick-lo)/(hi-lo)*(y1-y0);line(x0,yy,x1,yy);text(56,yy-8,f'{tick:.1f}',19,color=MUTED)
for i in range(1,len(vals)):
 line(x0+(i-1)*(x1-x0)/(len(vals)-1),y1-(vals[i-1]-lo)/(hi-lo)*(y1-y0),x0+i*(x1-x0)/(len(vals)-1),y1-(vals[i]-lo)/(hi-lo)*(y1-y0),GREEN,3)
for i,v in enumerate(vals):
 xx=x0+i*(x1-x0)/(len(vals)-1);yy=y1-(v-lo)/(hi-lo)*(y1-y0)
 c.setFillColor(HexColor(GREEN));c.circle(xx,H-yy,3,fill=1,stroke=0)
text(145,398,'17 Nov',20);text(811,398,'27 Nov',20)
text(56,443,'Eight day-start equity observations. No final closing valuation.',22)
text(56,478,'One filled entry. No completed strategy round trip or proven edge.',21)
finish()

slide('Qoder decision review')
# An original connected-dashboard screenshot, preserved without changing pixels.
c.drawImage(ImageReader(str(ROOT/'submission/screenshots/agents.png')),W/2-330,H-105-412.5,width=660,height=412.5,mask='auto')
finish()

slide('What worked and what failed')
text(56,127,'Worked',30,True,color=GREEN)
for y,t in [(182,'Genuine three-agent Qoder reviews'),(230,'A broker-confirmed strategy entry'),(278,'Fail-closed UNKNOWN handling')]:text(56,y,t,23)
text(56,359,'Current account access is blocked',29,True,color=ORANGE)
text(56,411,'The API omits the competition account after reauthorisation.',23)
text(56,453,'The owner still sees it in Moomoo. The cause is unresolved.',23)
finish()

slide('Runnable package and evidence')
for y,title,detail in [(132,'Python backend and Next.js dashboard','Locked dependencies, setup guide and verification commands.'),(238,'Original trading evidence','Qoder runs, decisions, broker fill and failure records.'),(344,'Verified locally','580 backend tests and 19 frontend tests passed.')]:
 text(56,y,title,28,True);text(56,y+43,detail,23)
text(56,453,'Autonomous authority expired 27 Nov at 18:00 UTC.',22,color=ORANGE)
finish()
assert page==10
c.save()
print(OUT)
