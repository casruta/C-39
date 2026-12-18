"""Rebuild the report graphics from reviewed tables. No network or system fonts."""
from __future__ import annotations
import os
import sys
from common import ROOT, RESULTS, read_csv, require, save

os.environ.setdefault("XDG_CACHE_HOME", str(ROOT / "build/cache"))
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "build" / "matplotlib"))
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.text import Text
from PIL import Image

sys.path.insert(0, str(ROOT / "docs/tools"))
from chart_labels import aligned_values, check_labels

NAVY, RUST, INK, MUTED, PAPER = "#1A3A6E", "#B23F15", "#0B0C0F", "#5E5F66", "#F7F4ED"
FIG = ROOT / "figures"
INPUT = ROOT / "data/charts"


def data():
    r = read_csv(RESULTS / "national/thresholds.csv")
    save(INPUT / "01-inventory.csv", [x for x in r if x["dimension"] == "all"])
    r = read_csv(RESULTS / "cases/participation.csv")
    save(INPUT / "02-positions.csv", [x for x in r if x["frame"] == "original leads"
         and x["window"] == "in period" and x["actor_class"] != "any_target"])
    r = read_csv(RESULTS / "auc/notice-splits.csv")
    save(INPUT / "03-time.csv", [{k: x[k] for k in ("group", "request", "n", "application_notice_n",
            "application_notice_median_days")} for x in r if x["group"] in ("all","both notice types")
            and x["request"] != "unclear"])
    save(INPUT / "04-coal.csv", read_csv(RESULTS / "minerals/grassy-fiscal.csv"))


def font_setup():
    for face in (ROOT / "analysis/fonts").glob("*.ttf"):
        fm.fontManager.addfont(str(face))
    for name, weight, file in [("Inter", 400, "Inter400.ttf"), ("Inter", 700, "Inter700.ttf"),
                               ("JetBrains Mono", 400, "JetBrainsMono.ttf")]:
        found = fm.findfont(fm.FontProperties(family=name, weight=weight), fallback_to_default=False)
        require(fm.FontProperties(fname=found).get_name() == name, (file,found))
    return {x: fm.FontProperties(fname=ROOT / "analysis/fonts" / x) for x in
            ("Inter700.ttf","Inter400.ttf","Inter600.ttf","JetBrainsMono.ttf")}


def graphic(key, title, subtitle, note, cats, values, maximum, ticks, left, *,
            labels=None, decimals=0, top=120, bottom=80, height=420, size=26, annotations=None):
    faces = font_setup()
    fig = plt.figure(layout="none", figsize=(6.4,height/100), dpi=100)
    def label(x, y, s, px=16, col=INK, face="Inter400.ttf", align="left"):
        return fig.text(x/640, 1-y/height, s, va="top", ha=align, color=col, fontsize=px*.72,
                        fontproperties=faces[face], linespacing=1.32)
    label(20,18,title,size,INK,"Inter700.ttf")
    label(20,58,subtitle,16,MUTED)
    label(20,height-33,note,13,MUTED,"JetBrainsMono.ttf")
    right=548 if decimals else 556
    ax=fig.add_axes((left/640,bottom/height,(right-left)/640,(height-top-bottom)/height))
    ax.set_xlim(0,maximum)
    ax.set_xticks(ticks)
    ax.tick_params(axis="both", length=0, pad=7)
    ax.grid(False)
    ax.grid(axis="x")
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.axvline(0,lw=1.7,color=MUTED,zorder=3)
    if labels:
        centers=[i*2.75 for i in range(len(cats))]
        positions=[c+d for c in centers for d in (-.52,.52)]
        ax.set_ylim(centers[-1]+1.31,-1.31)
        for i, (x, series) in enumerate(zip([20, 308], labels, strict=True)):
            fig.add_artist(plt.Rectangle((x/640,1-121/height),13/640,13/height,transform=fig.transFigure,
                                         color=[NAVY,RUST][i]))
            label(x+20,105,series,15)
        bar=.76
    else:
        centers=positions=list(range(len(cats)))
        ax.set_ylim(centers[-1]+.6,-.6)
        bar=.57
    for i,(c,y) in enumerate(zip(cats,centers,strict=True)):
        ax.text(-.03,y,c,va="center",ha="right",fontsize=10.8,linespacing=1.28,
                transform=ax.get_yaxis_transform(),fontproperties=faces["Inter600.ttf"])
    for i,(y,v) in enumerate(zip(positions,values,strict=True)):
        ax.barh(y,v,height=bar,color=RUST if labels and i%2 else NAVY)
        if annotations:
            ax.text(v-10,y,annotations[i],ha="right",va="center",fontsize=10.8,color=PAPER,
                    fontproperties=faces["Inter600.ttf"])
    nums=aligned_values(ax,positions,values,horizontal=True,offset=(619-right)*.72,decimals=decimals,signed=False)
    for num in nums:
        num.set_fontproperties(faces["Inter600.ttf"])
        num.set_fontsize(10.8)
    check_labels(fig, nums)
    renderer=fig.canvas.get_renderer()
    for item in fig.findobj(Text):
        if item.get_text() and item.get_visible():
            bounds=item.get_window_extent(renderer)
            require(all(fig.bbox.contains(*xy) for xy in bounds.get_points()),(key,item.get_text(),bounds))
    out=FIG/(key+".png")
    fig.savefig(out, dpi=200, metadata={"Software":"Matplotlib"})
    plt.close(fig)
    with Image.open(out) as check:
        require(check.width==1280 and check.height==height*2 and
                check.convert("RGBA").getchannel("A").getextrema()==(255,255),key)


def make():
    def rows(stem):
        return read_csv(INPUT / (stem+".csv"))
    key="01-inventory"
    r=rows(key)
    require([x["strict_gt_million"] for x in r]==["100","250","500","1000","5000"], key)
    graphic(key,"How many projects clear each cut-off?",
            "Active Canadian resource projects in 2025, out of 474 entries\nCount above each stated capital cost in Canadian dollars, as reported",
            "Source  Natural Resources Canada · Major Projects Inventory",
            ["C$100 million","C$250 million","C$500 million","C$1 billion","C$5 billion"],
            [int(x["above"]) for x in r],400,[0,100,200,300,400],157,top=121)
    key="02-positions"
    r=rows(key)
    require([x["actor_class"] for x in r]==["Indigenous","environmental","labour"],key)
    graphic(key,"Positions varied across 17 project files",
            "Number of 17 selected Canadian files with each position\n4 November 2015 to 16 December 2026 · Positions can overlap",
            "Source  Case files · Includes requests for changes",
            ["Indigenous","Environmental","Labour"],
            [int(x[f]) for x in r for f in ("adverse_files","favourable_files")],
            17,[0,5,10,15],158,top=141, height=458,
            labels=["Opposition or objection","Support, including conditional"])
    key="03-time"
    r=rows(key)
    require([x["request"] for x in r]==["yes","no","yes","no"],key)
    graphic(key,"The gap narrows with both notices",
            "Alberta wind and solar rulings, 2023–25 · Median calendar days\nFrom application notice to ruling · File counts appear inside bars",
            "Source  Alberta Utilities Commission · Selected initial rulings",
            ["All with an\napplication notice","Also with a\nhearing notice"],
            [float(x["application_notice_median_days"]) for x in r],360,[0,90,180,270,360],
            174, top=145,height=426,decimals=1,annotations=[x["application_notice_n"]+" files" for x in r],
            labels=["Organized objection recorded","None found in the ruling"])
    key="04-coal"
    r=rows(key)
    graphic(key,"Tax and royalty forecasts rise with price",
            "Grassy Mountain, Alberta · Annual taxes and royalties if built\nMillions of 2019 Canadian dollars at three prices per tonne of coal",
            "Source  Benga Mining · Addendum 11, table 6.3-1 · 23-year plan",
            [f"US${x['benchmark_usd_t']}"+("\nReference" if x["case"]=="reference" else "") for x in r],
            [int(x["annual_2019_cad_m"]) for x in r],180,[0,45,90,135,180],133,top=118)


if __name__ == "__main__":
    data()
    FIG.mkdir(exist_ok=True)
    with plt.style.context(ROOT / "docs/styles/velocity.mplstyle"):
        make()
