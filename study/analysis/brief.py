"""Build the linked eight-page research brief from the verified edition."""
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from common import ROOT, RESULTS, SOURCES, index, read_csv, require

doc=ROOT/"build/brief.pdf"
doc.parent.mkdir(parents=True,exist_ok=True)
W,H=612,792
L,R=45,567
B=R-L
for name,fn in [("Inter","Inter400"),("Bold","Inter700"),("Medium","Inter600"),("Mono","JetBrainsMono")]:
    pdfmetrics.registerFont(TTFont(name,str(ROOT/"analysis/fonts"/(fn+".ttf"))))
pdfmetrics.registerFontFamily("Inter",normal="Inter",bold="Bold",italic="Inter",boldItalic="Bold")
ink="#101922"; blue="#1A3A6E"; rust="#A33815"; grey="#525D66"; paper="#FBFAF6"; line="#D5D1C4"
cloud="#EBEFF4"; green="#255B46"; stone="#F1EFE7"
c=canvas.Canvas(str(doc),pagesize=(W,H),invariant=1,pageCompression=1,lang="en-CA")
c.setTitle("How organized opposition changed Canadian development projects")
c.setSubject("Research pilot, 4 November 2015 to 16 December 2026")
c.setAuthor("Canadian major projects study")
c.setCreator("Canadian major projects study · Research brief")
c.showOutline()
e=index(read_csv(RESULTS/"cases/sources.csv"),"source_id")
regs=index(read_csv(SOURCES/"manifest.csv"),"filename")
auc=index(read_csv(RESULTS/"auc/rulings.csv"),"initial_file")
for file,n in {"actions":436,"events":799,"cases":27,"measures":615,"sources":3040}.items():
    require(len(read_csv(RESULTS/"cases"/(file+".csv")))==n,file)
require(len(auc)==51,"AUC")
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def rule(y,a=L,b=R,color=line,w=.65):
    c.setStrokeColor(HexColor(color));c.setLineWidth(w);c.line(a,H-y,b,H-y)
def lineof(x,y,t,font="Inter",size=11,color=ink,align="left",limit=None):
    width=pdfmetrics.stringWidth(t,font,size)
    if limit:require(width<=limit+.1,(t,width,limit))
    if align=="right":x-=width
    require(x+width<=W-20,(x,y,t,width))
    c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,H-y,t)
    return width
def para(x,y,w,text,size=11.15,leading=16.3,font="Inter",color=ink):
    s=ParagraphStyle("p",fontName=font,textColor=HexColor(color),fontSize=size,leading=leading,spaceBefore=0,spaceAfter=0,splitLongWords=0)
    p=Paragraph(text,s);_,h=p.wrap(w,780)
    p.drawOn(c,x,H-y-h)
    return y+h
def head(page,section,title,stand):
    global num
    num=page
    box(0,0,W,H,paper)
    c.bookmarkPage("p"+str(page));c.addOutlineEntry(section.title(),"p"+str(page),level=0)
    box(L,29,6,11,rust)
    lineof(L+14,39,"CANADIAN MAJOR PROJECTS", "Mono",9.4,blue)
    lineof(R,39,f"{page:02}   /   "+section.upper(),"Mono",9,grey,"right")
    rule(54)
    y=para(L,75,B,title,28.5,33,"Bold",blue)
    y=para(L,y+11,B,stand,12.2,17.3,"Inter",ink)
    return y+17
def finish(y,links):
    print("page",num,"end",round(y,1))
    require(y<=706,(num,y))
    rule(715)
    lineof(L,733,"SOURCES","Mono",8.5,rust)
    x=L+55
    for k,title in links:
        url=(e[k]["url"] if k in e else regs[k]["url"] if k in regs else auc[k]["url"] if k in auc else k)
        require(url.startswith("https://"),k)
        w=lineof(x,733,title,"Medium",8.8,blue)
        rule(735,x,x+w,blue,.33)
        c.linkURL(url,(x,H-738,x+w,H-721),relative=0,thickness=0)
        x+=w+15
    require(x<=R+16,(num,x))
    lineof(L,760,"RESEARCH PILOT    /    04 NOV 2015 – 16 DEC 2026","Mono",8.2,grey)
    lineof(R,760,f"{num}    /    8","Mono",8.5,blue,"right")
    c.showPage()
def label(y,t,x=L):
    lineof(x,y+10,t.upper(),"Mono",9.7,rust)
    return y+18
def textblock(y,title,body):
    y=label(y,title)
    return para(L,y,B,body)+13
def fig(y,name,caption,width=460):
    path=ROOT/"figures"/name
    im=Image.open(path); h=width*im.height/im.width
    c.drawImage(ImageReader(str(path)),L+(B-width)/2,H-y-h,width,h)
    return para(L,y+h+8,B,caption,9.4,13.2,"Inter",grey)+15
def stripe(y,term,explanation,h=77):
    rule(y)
    bottom=para(L,y+11,134,term,13.3,16.6,"Bold",blue)
    stop=para(L+145,y+10,B-145,explanation,10.9,15.4)
    return max(y+h,stop+12,bottom+12)
def note(y,body):
    box(L,y,B,64,cloud);box(L,y,3,64,blue)
    end=para(L+14,y+9,B-28,body,10.6,14.7,"Inter",blue)
    require(end<=y+62,(end,y))
    return y+64
def grid(y,headers,rows,widths,align):
    require(sum(widths)==B,widths)
    columns=list(zip(headers,widths,align))
    box(L,y,B,25,blue)
    for i,row in enumerate([headers,*rows]):
        x=L
        if i and i%2:box(L,y,B,25,stone)
        for j,(text,(_,w,a)) in enumerate(zip(row,columns)):
            lineof(x+8 if a=="left" else x+w-8,y+16.5,text,"Medium" if i==0 or j==0 else "Inter",9.5,
                   "#FFFFFF" if not i else ink,a,w-14)
            x+=w
        y+=25
    rule(y)
    return y

def page1():
    global num
    num=1
    c.bookmarkPage("p1");c.addOutlineEntry("Findings and scope","p1",level=0)
    box(0,0,W,H,paper);box(0,0,W,8,blue)
    lineof(L,47,"RESEARCH BRIEF     /     CANADA","Mono",10,rust)
    lineof(R,47,"DECEMBER 2026","Mono",10,grey,"right")
    rule(63)
    y=para(L,90,B,"How organized opposition<br/>changed Canadian<br/>development projects",36,41,"Bold",blue)
    y=para(L,y+19,B,"An intervention can change an approval, a route or a site choice. The records do not establish a national cancellation rate or a dollar loss attributable to opposition.",15,21.5,"Inter")
    y+=26;rule(y)
    for i,(n,heading) in enumerate([("27","project files examined"),("51","Alberta power rulings"),("3,040","cited passages")]):
        x=L+i*177
        lineof(x,y+39,n,"Bold",29,blue)
        lineof(x,y+58,heading,"Medium",10.3,grey)
    y+=79;rule(y)
    y=para(L,y+20,B,"<b>Kincardine.</b> Ontario Power Generation had committed to respect the Saugeen Ojibway Nation’s decision. The Nation voted against the proposed repository. The sponsor withdrew from the site, but still had to manage the waste.",11.7,16.8)+14
    y=para(L,y,B,"<b>Trans Mountain.</b> A court set aside the federal approval. Further assessment and consultation preceded new authority to build. The expanded pipeline entered service on 1 May 2024.",11.7,16.8)+20
    y=note(y,"<b>How to read this brief.</b> The 17 original files were selected from disputes. Ten additional files test other explanations. A separate Alberta study compares rulings. None of these is a representative sample of Canadian proposals.")
    y=para(L,y+15,B,"Prepared with AI-assisted collection and independent agent checks. No human peer review or legal sign-off. Underlined source titles open original documents online.",9.4,13.4,"Inter",grey)
    finish(y,[("C226","Saugeen Ojibway Nation vote"),("C229","OPG accounts, note 19"),("A158","2018 FCA 153"),("A306","Service date")])

def page2():
    y=head(2,"National coverage","Who is missing from the inventory?","In 2025, 359 active resource entries exceeded C$100 million. Their reported capital budgets totalled C$630.2 billion. Twelve more were exactly at the cut.")
    y=fig(y,"01-inventory.png","<b>Figure 1.</b> The threshold is strict. The 474 active entries cover planned projects and construction with cost estimates. The nested bars cannot be added. Amounts are nominal Canadian dollars.",461)
    y=textblock(y,"Why the denominator changes","Of 111 additions to the 2025 inventory, 74 were new listings, 21 returned and 16 entered because of cost. In 2024 the inventory lost 54 completions, 49 holds, suspensions or cancellations and 49 entries removed during verification.")
    y=textblock(y,"Where the money was listed","Above C$100 million, Alberta had C$202.5 billion of active investment, Ontario C$116.7 billion and B.C. C$111.6 billion. Energy accounted for 232 of the 359 entries. These are capital estimates. They cannot identify losses or the province that bore them.")
    finish(y,[("MPI_2025_Active_Projects_en.xlsx","NRCan 2025 workbook"),("MPI_2025_Active_Projects_fr.xlsx","Données IGP 2025"),("N2024.html","2024 inventory")])

def page3():
    y=head(3,"Participants","Who backed the projects?","Every original file contained at least one objection. In 15 of 17 there was outright opposition. A request for safeguards need not imply opposition to construction.")
    y=fig(y,"02-positions.png","<b>Figure 2.</b> The 17 files include US proceedings on Keystone XL. Count each file once per group and direction from 4 November 2015 to 16 December 2026. Zero means no matching position was found. A step can be a change in route.",437)
    y=textblock(y,"Who spoke and about what?","Eight files record both Indigenous support for a step and an Indigenous objection. Five show support for development including individual leaders. Four have an institutional endorsement. Excluding equity partners or prospective owners leaves two.")
    y=textblock(y,"Labour took both sides in two files","In Energy East and Énergie Saguenay the positions differed across labour groups. At Saguenay four labour bodies endorsed the terminal in French submissions. Electrical workers made monitoring a condition. A faculty union opposed it.")
    finish(y,[("R002","Electrical workers · DM451"),("R003","Boilermakers · DM1496"),("R004","Local 791 · DM1961"),("B813","Grassy Mountain, ¶88")])

def page4():
    y=head(4,"Attribution","One order can have several winners","Each of 68 selected actions received two ratings. They matched on 55. A third reading resolved the differences. We linked the actions to decisions and counted shared outcomes once.")
    y=grid(y,["Successive restrictions","Actions","Decisions","Files"],[
        ["Relief or explicit weight in the study period","27","20","13"],
        ["Keep only objections or opposition","24","17","12"],
        ["Also require the action to fall in the period","19","15","11"],
        ["Also require Canadian authority and clear scope","16","12","10"],
        ["Also require a verified initial cost over C$100m","2","1","1"]],[299,74,83,66],["left","right","right","right"])
    y=para(L,y+8,B,"The first row includes 18 grants of relief and nine actions given explicit weight. All 20 decisions predate 14 March 2025. The last row is the 2018 Trans Mountain judgment.",9.5,13.5,"Inter",grey)+15
    y=stripe(y,"Northern Gateway","The court set aside federal approval for a consultation failure. Several applicants shared the remedy. Cabinet then directed rejection. Shipping commitments still depended on approvals and the end of appeals.")
    y=stripe(y,"Trans Mountain","After the 2018 judgment, 295 days passed to a replacement certificate and 357 to reported construction restart. These intervals overlap. A later route decision favoured an alternative 2.85 km longer than the eastern option.")
    y=stripe(y,"Clyde River and<br/>Line 9B","The Supreme Court set aside authorization for a seismic survey and upheld a pipeline authorization on the same day. The records of Crown consultation differed. A survey is distinct from a producing asset.")
    y=note(y+6,"<b>Consultation.</b> Defects contributed to all three decisions that set aside an authorization among five selected federal rulings. Adding the provincial Trans Mountain challenge gives three defects in six final rulings on adequacy.")
    finish(y,[("A025","2016 FCA 187"),("A158","2018 FCA 153"),("A197","Route reasons"),("Q091","2019 BCCA 321"),("A211","2017 SCC 40")])

def page5():
    y=head(5,"Alberta rulings","Refusal rates varied by year","In 2023–25, Alberta refused four of 24 wind and solar projects with a recorded organized objection and three of 26 without one. One ruling was unclear. The pooled gap was 5.1 percentage points.")
    y=fig(y,"03-time.png","<b>Figure 3.</b> Both comparisons run from application notice to initial ruling. Six of 50 classified files lacked a dated application notice. Of 28 with a hearing notice, 25 had both. The figures inside the bars count files.",444)
    y=textblock(y,"Why the timing gap changes","Organizations, municipalities and people acting jointly can request refusal, relocation or conditions. Hearing notices appeared in 23 of 24 files with an objection and five of 26 without. Restricting the sample changes who remains. A notice does not establish that a hearing occurred.")
    y=textblock(y,"The year matters","In 2023–24, refusals were one of 15 with an objection and three of 19 without. In 2025, they were three of nine and zero of seven. Just three of the 51 rulings clearly involved one of the three groups central to this study.")
    finish(y,[("https://www.auc.ab.ca/decisions/","Commission decisions"),("27486","Foothills Solar"),("27589","Proceeding 27589"),("28587","Proceeding 28587")])

def page6():
    y=head(6,"Mine finances","Coal prices shaped the tax forecast","Benga’s middle scenario projected C$28 million in federal tax, C$19 million in Alberta tax and C$30 million in royalties per year. The combined present value at 8% was C$503 million.")
    y=fig(y,"04-coal.png","<b>Figure 4.</b> Each annual average covers 23 projected operating years at Grassy Mountain in Alberta. All scenarios assume the mine opens. The US$140 price was the sponsor’s benchmark. The evidence assigns no probability to it.",450)
    y=textblock(y,"One filing resolves a measurement problem","The original filing has separate annual and discounted rows. The annual C$77 million in 2019 dollars equals C$93.0 million at 2025 consumer prices. It cannot be added to the discounted total. The panel questioned both the coal price and the fiscal estimates.")
    y=textblock(y,"A separate reason for refusal","The panel adopted criticism of the cumulative effects analysis for trout. Federal specialists had also raised concerns. Even accepting the sponsor’s projected benefits, the panel found water and habitat risks sufficient for refusal.")
    finish(y,[("K070","Benga, Table 6.3-1"),("B021","Joint Review Panel reasons"),("https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000501","Statistics Canada CPI")])

def page7():
    y=head(7,"Pipeline finances","What would customers have paid?","Northern Gateway’s sponsor projected C$24.932 billion of pipeline revenue across 30 operating years. The average was C$831.1 million a year in 2012 dollars. This was payment for transport.")
    y=label(y,"Canadian social value at an 8% discount rate")
    y=grid(y,["Historical Northern Gateway scenario","Present value, C$ millions"],[
      ["No increase in the price producers receive","−209"],
      ["Half of the assumed price effect for five years","3,651"],
      ["Smaller price effect, higher costs and lower benefits","2,582"],
      ["Further loss of early oil tolls","−29"],
      ["Sponsor’s base price advantage through 2048","23,533"]],[334,188],["left","right"])
    y=para(L,y+8,B,"Values are in constant Canadian dollars as of 2012. These are alternative scenarios for the same proposed system. The authors flag overlap in the treatment of lost tolls.",9.5,13.4,"Inter",grey)+15
    y=textblock(y,"Why a price change dominates","C$17.851 billion in private producer gains plus C$9.367 billion in public gains less C$3.476 billion of added refinery costs gives C$23.742 billion. Removing that net price effect turns the base case negative. The social model holds production fixed.")
    y=textblock(y,"Two different financial records","Enbridge recorded a C$373 million pre-tax impairment after allowing for amounts recoverable from potential shippers. Alberta’s public investor had a C$1.320 billion net outflow on selected Keystone XL transactions through March 2026. A write-down and a cash outflow answer different questions.")
    y=note(y+7,"<b>Timing sensitivity.</b> For Trans Mountain, six 2020 Parliamentary Budget Officer comparisons put the effect of deferring service by a year at C$700 million to C$1.1 billion in lower financial present value. None isolates the cost of the court ruling.")
    finish(y,[("G048","Gateway receipts"),("G014","Scenario table"),("A087","Enbridge accounts"),("E067","Alberta accounts"),("E045","PBO, Table 3-2")])

def page8():
    y=head(8,"What remains uncertain","What would a shorter review<br/>have changed?","A shorter legal process changes the investment outcome only when review is the binding constraint. Financing, technical feasibility, demand and other approvals can still determine whether a project proceeds.")
    y=stripe(y,"Northern Pulp","The sponsor’s own construction schedule for a replacement treatment plant already ran beyond the statutory deadline before the minister required a further assessment.")
    y=stripe(y,"Genesee 4 and 5","The partners abandoned the generating units before the commission rescinded approval. Earlier organized objections and later commercial withdrawal do not establish a causal chain.")
    y=stripe(y,"Mary River","The rejected northern expansion accounted for C$1,252.5 million of forecast Canadian construction. The larger economic forecast included an existing mine and another route. The mine continued operating.")
    y=stripe(y,"Bill C-39","Parliament recorded Royal Assent on 16 December 2026. The clause analysis uses the House-passed text. Shorter federal stages cannot by themselves cure consultation failures, replace a US permit or secure customers.",83)
    y=textblock(y+8,"What a national answer would require","Start with dated proposals before their outcomes are known. Verify original Canadian costs and search for supportive, adverse and absent participation with equal care. Follow each project for the same period. Estimate alternative production, displacement, public receipts and avoided harm separately.")
    y=note(y,"<b>Use the companion files.</b> The report answers 15 questions. The searchable casebook connects 799 milestones, 436 actions and 615 measures to the evidence. The repository includes calculation scripts, source checks and independent reviews.")
    finish(y,[("C116","Treatment assessment"),("N148","Genesee rescission"),("B201","Mary River, Table I-4"),("https://www.parl.ca/legisinfo/en/bill/45-1/c-39","Bill C-39")])

for page in (page1,page2,page3,page4,page5,page6,page7,page8):
    page()
c.save()
