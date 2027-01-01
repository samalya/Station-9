"""Recreate the project's three result graphics in the competition poster's visual style.
All plotted values come from recovered model output CSVs or the original Station 7 figure.
Requires matplotlib and numpy. The upstream simulation is not rerun here.
"""
from pathlib import Path
import csv, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, ConnectionPatch
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.ticker import FuncFormatter

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"processed"; OUT=ROOT/"figures"
CREAM="#FAF5E9"; BLACK="#101010"; RED="#F32D1B"; GRAY="#C5C0B6"; DARKGRAY="#79756E"; LIGHT="#E3DED3"
def font_file(name, fallback, weight):
    f=Path("/System/Library/Fonts/Supplemental")/name
    return FontProperties(fname=str(f)) if f.exists() else FontProperties(family=fallback,weight=weight)
HEAVY=font_file("Arial Black.ttf","DejaVu Sans","heavy")
BOLD=font_file("Arial Bold.ttf","DejaVu Sans","bold")
NORMAL=font_file("Arial.ttf","DejaVu Sans","normal")
plt.rcParams.update({"font.family":"DejaVu Sans","axes.labelcolor":BLACK,"axes.edgecolor":BLACK,"xtick.color":BLACK,"ytick.color":BLACK,"figure.facecolor":CREAM,"axes.facecolor":CREAM,"savefig.facecolor":CREAM})
def data(name):
    with (DATA/name).open(newline="") as f:return list(csv.DictReader(f))
def text(fig,x,y,s,size=15,color=BLACK,font=NORMAL,**kw):
    return fig.text(x,y,s,fontproperties=font,fontsize=size,color=color,**kw)
def rect(fig,x,y,w,h,fc):
    fig.add_artist(Rectangle((x,y),w,h,transform=fig.transFigure,color=fc,clip_on=False,linewidth=0))
def base(label,title,sub,foot):
    fig=plt.figure(figsize=(16,9),facecolor=CREAM)
    rect(fig,0,.942,1,.058,BLACK);rect(fig,0,.938,1,.004,RED)
    text(fig,.035,.967,"STATION 9",14,CREAM,HEAVY,va="center")
    text(fig,.965,.967,"A HELPING HAND  /  "+label,10,CREAM,BOLD,ha="right",va="center")
    text(fig,.04,.881,title,29,BLACK,HEAVY,va="center")
    text(fig,.04,.818,sub,14,BLACK,NORMAL,va="center")
    rect(fig,.04,.787,.92,.003,BLACK)
    text(fig,.04,.024,foot,9,BLACK,NORMAL,va="bottom")
    return fig
def save(fig,name):
    fig.savefig(OUT/name,dpi=150,pad_inches=0)
    plt.close(fig)

# 1. Impact. Two separate zero-based bar scales; mode-specific result callouts.
gain=data("01_time_gains.csv")[0]; drive=data("02_drive_times.csv")[0]
als=next(r for r in data("03_als_target.csv") if r["location"]=="Southern and McClintock")
b=float(drive["without_station9_seconds"]);a=float(drive["with_station9_seconds"])
late=int(als["late_without_station9"]);after=int(als["late_with_station9"])
def mss(t):
    i=round(t); return f"{i//60}:{i%60:02d}"
fig=base("04  MODEL IMPACT","WHAT STATION 9 COULD CHANGE","Southern & McClintock  /  Simulated emergencies, January–October 2025",
         "Estimated outcomes, not observed results. Assumes Station 8 opens and Station 3 relocates.  |  Original model outputs")
def bars(y,title,old,new,oldlabel,newlabel,call1,call2):
    text(fig,.04,y,title,17,BLACK,BOLD,va="center")
    maxwidth=.33;x=.275;h=.063
    for i,(v,l,c) in enumerate([(old,oldlabel,GRAY),(new,newlabel,RED)]):
        yy=y-.09-i*.106
        text(fig,.045,yy+.033,("Without" if i==0 else "With")+" Station 9",14,BLACK,BOLD,va="center")
        rect(fig,x,yy,maxwidth*v/old,h,c)
        text(fig,x+maxwidth*v/old+.014,yy+.032,l,23,BLACK,HEAVY,va="center")
    text(fig,.74,y-.103,call1,30,RED,HEAVY,va="center")
    text(fig,.74,y-.162,call2,15,BLACK,BOLD,va="center")
bars(.736,f"Average drive for the {int(gain['expected_emergencies_rounded']):,} calls gaining at least one minute",
     b,a,mss(b),mss(a),f"{round(float(drive['drive_reduction_percent']))}% shorter","1 min 44 sec saved")
rect(fig,.04,.438,.92,.002,BLACK)
bars(.377,"Arrivals after seven minutes among 7,195 matched ALS calls",late,after,f"{late:,}",f"{after:,}",
     f"{round(float(als['reduction_percent']))}% fewer","148 more on time")
save(fig,"impact.png")

# 2. Trade-off graph. Recompute bins and exact undominated frontier from all eligible sites.
rows=[r for r in data("06_all_candidate_scores.csv") if r["eligible"]=="True"]; assert len(rows)==45317
x=np.array([float(r["minutes"]) for r in rows]); y=np.array([float(r["two"]) for r in rows])
idx={r["id"]:r for r in rows}
fig=base("05  MODEL DEVELOPMENT","McCLINTOCK SAVES THE MOST TIME","Compare the greatest individual gains against total driving time saved  /  45,317 eligible exits",
         "15,177 modeled emergencies, Jan–Oct 2025  |  Gray density = locations per bin; red = recommended location.")
ax=fig.add_axes([.075,.13,.625,.60]); ax.set_axisbelow(True)
ax.grid(axis="y",color=LIGHT,linewidth=1)
cmap=LinearSegmentedColormap.from_list("station9-density",["#E3DED3","#B7B2A9","#7B7770","#302E2A"])
cm=ax.hist2d(x,y,bins=[170,124],range=[[0,1700],[0,372]],cmap=cmap,cmin=1,norm=LogNorm(vmin=1))[3]
ax.set_xlim(0,1700);ax.set_ylim(0,372)
ax.set_xlabel("TOTAL MINUTES SAVED",labelpad=10,fontproperties=BOLD,fontsize=14)
ax.set_ylabel("CALLS GAINING AT LEAST TWO MINUTES",labelpad=9,fontproperties=BOLD,fontsize=12)
ax.set_xticks(np.arange(0,1701,200));ax.set_yticks(np.arange(0,351,50))
ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:f"{v:,.0f}"))
ax.tick_params(labelsize=11,length=4)
ax.spines[["top","right"]].set_visible(False)
frontier=[]; highest=-1
for r in sorted(rows,key=lambda r:(-float(r["minutes"]),-float(r["two"]))):
    if float(r["two"])>highest:
        frontier.append(r);highest=float(r["two"])
ax.plot([float(r["minutes"]) for r in frontier],[float(r["two"]) for r in frontier],color=BLACK,linewidth=2.1,marker="o",markersize=3,zorder=4)
ax.text(1540,328,"Best trade-offs",color=BLACK,fontsize=11,fontproperties=BOLD,ha="right")
for id_,col in [("n41638553",RED),("n10239235360",BLACK),("n7280628305",BLACK),("n330675445",BLACK),("NW",BLACK)]:
    q=idx[id_];ax.scatter(float(q["minutes"]),float(q["two"]),s=120 if col==RED else 75,c=col,edgecolor=CREAM,linewidth=1.5,zorder=6)
# Direct label two points without putting lines across dense bins.
def annotate(id_,label,xytext):
    q=idx[id_];xy=(float(q["minutes"]),float(q["two"]))
    ax.annotate(label,xy,xytext=xytext,textcoords="data",ha="left",fontproperties=BOLD,fontsize=11,
        arrowprops=dict(arrowstyle="-",color=BLACK,linewidth=1),bbox=dict(boxstyle="square,pad=.18",fc=CREAM,ec="none"),zorder=7)
annotate("n10239235360","West of George\n1,346 min · 352 calls",(615,319))
annotate("NW","Priest & University\n990 min · 68 calls",(355,143))
def side(y,label,site,color=BLACK):
    r=idx[site]
    text(fig,.731,y,label,14,color,HEAVY,va="center")
    text(fig,.731,y-.038,f"{float(r['minutes']):,.0f} min  /  {float(r['two']):,.0f} calls",13,BLACK,NORMAL,va="center")
side(.655,"Southern & Price (NW)","n7280628305")
text(fig,.731,.507,"OUR RECOMMENDATION",14,RED,HEAVY,va="center")
text(fig,.731,.472,"Southern & McClintock",14,RED,HEAVY,va="center")
text(fig,.731,.429,f"{float(idx['n41638553']['minutes']):,.0f} min  /  {float(idx['n41638553']['two']):,.0f} calls",13,BLACK,NORMAL,va="center")
side(.285,"Apache & Price","n330675445")
for site,fy,col in [("n7280628305",.655,BLACK),("n41638553",.485,RED),("n330675445",.285,BLACK)]:
    r=idx[site]
    link=ConnectionPatch(xyA=(float(r["minutes"]),float(r["two"])),coordsA=ax.transData,
                         xyB=(.725,fy),coordsB=fig.transFigure,
                         color=col,linewidth=1,shrinkA=5,shrinkB=2,zorder=3)
    fig.add_artist(link)
cax=fig.add_axes([.733,.139,.215,.018]);cb=fig.colorbar(cm,cax=cax,orientation="horizontal")
cb.set_label("Locations per bin (log color scale)",fontsize=9);cb.ax.tick_params(labelsize=8)
save(fig,"frontier-print.png")

# 3. Station 7 observed comparison. Original team's published figure supplied these aggregates.
s=data("15_station7_observed.csv"); near,rest=s
fig=base("VALIDATION  /  HISTORICAL CONTEXT","WAITS NEAR STATION 7 FELL 41 SECONDS","Average alarm-to-arrival time before and after the November 2019 opening",
         "Historical comparison from the teammate's original Station 7 figure; other changes in demand and crew assignment may explain some difference.")
ax=fig.add_axes([.29,.32,.37,.40]); ax.set_xlim(-.18,1.17); ax.set_ylim(288,345)
ax.set_xticks([0,1],["JAN–FEB 2019","JAN–FEB 2020"]);ax.xaxis.set_ticks_position("top");ax.tick_params(axis="x",length=0,pad=8,labelsize=14)
ax.set_yticks([]);ax.spines[:].set_visible(False)
for row,col in [(near,RED),(rest,DARKGRAY)]:
    before=float(row["jan_feb_2019_mean_seconds"]);after=float(row["jan_feb_2020_mean_seconds"])
    ax.plot([0,1],[before,after],color=col,lw=3.4,marker="o",ms=12,zorder=3)
    ax.text(-.035,before,f"{before:.1f} s",ha="right",va="center",color=col,fontproperties=HEAVY,fontsize=17)
    ax.text(1.035,after,f"{after:.1f} s",ha="left",va="center",color=col,fontproperties=HEAVY,fontsize=17)
text(fig,.055,.665,"STATION 7 AREA",18,RED,HEAVY,va="center")
text(fig,.055,.38,"REST OF TEMPE",18,DARKGRAY,HEAVY,va="center")
text(fig,.76,.45,"9.5 s longer",18,DARKGRAY,HEAVY,va="center")
text(fig,.76,.37,"40.8 s shorter",18,RED,HEAVY,va="center")
rect(fig,.04,.286,.92,.002,BLACK)
text(fig,.045,.233,"50 SECONDS",32,RED,HEAVY,va="center")
text(fig,.045,.166,"Relative improvement vs. the rest of Tempe",14,BLACK,BOLD,va="center")
text(fig,.045,.127,"Observed difference with 95% interval",12,BLACK,NORMAL,va="center")
ci=fig.add_axes([.59,.135,.343,.102]);ci.set_xlim(15,85);ci.set_ylim(0,1)
lo=float(near["relative_improvement_ci_low_seconds"]);hi=float(near["relative_improvement_ci_high_seconds"]);point=float(near["relative_improvement_rounded_seconds"])
ci.plot([lo,hi],[.57,.57],lw=4,color=RED);ci.scatter(point,.57,c=RED,s=145,zorder=4)
ci.vlines([lo,hi],.40,.74,lw=2,color=RED)
for xx,lab in [(lo,"26 s"),(point,"50 s"),(hi,"75 s")]:ci.text(xx,.08,lab,ha="center",va="bottom",fontproperties=BOLD,fontsize=12)
ci.axis("off")
save(fig,"station7.png")
print("Recreated all three result graphics from documented values.")
