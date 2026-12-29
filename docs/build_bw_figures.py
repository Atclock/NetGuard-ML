"""Create monochrome report figures from the existing training partition and results."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.netguard import prepare, SEED
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
OUT=ROOT/"docs/figures_bw";OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family":"Liberation Sans","font.size":11,"axes.labelsize":11,"axes.titlesize":12,
                     "axes.edgecolor":"black","axes.linewidth":0.75,"figure.facecolor":"white","axes.facecolor":"white",
                     "savefig.facecolor":"white","text.color":"black","axes.labelcolor":"black","xtick.color":"black","ytick.color":"black"})
fit,_,_,_,_=prepare(ROOT)
normal=fit.label.eq(0); attack=fit.label.eq(1)
a=np.log1p(fit.src_bytes); b=np.log1p(fit.dst_bytes)
def save(fig,name):
    fig.tight_layout(pad=1.2)
    fig.savefig(OUT/f"{name}.png",dpi=180,bbox_inches="tight")
    plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(9.5,3.2))
for ax,v,title in zip(axes,[a,b],["Source traffic","Destination traffic"]):
    bins=np.linspace(0,float(v.max()),36)
    ax.hist(v[normal],bins=bins,density=True,fill=False,histtype="step",linewidth=1.7,color="black",label="Normal")
    ax.hist(v[attack],bins=bins,density=True,fill=False,histtype="step",linestyle="--",linewidth=1.7,color="black",label="Attack")
    ax.set(title=title,xlabel="log(1 + bytes)",ylabel="Density")
    ax.legend(frameon=False,loc="upper right")
    ax.grid(axis="y",color="0.86",linewidth=.5)
    ax.spines[["top","right"]].set_visible(False)
save(fig,"histograms")
df=fit.assign(log_source=a,log_destination=b)
s=df.sample(n=6000,random_state=SEED)
fig,axes=plt.subplots(1,2,figsize=(9.5,3.55),gridspec_kw={"width_ratios":[0.85,1.15]})
ax=axes[0]
bp=ax.boxplot([a[normal],a[attack]],tick_labels=["Normal","Attack"],patch_artist=True,showfliers=True,
              boxprops={"facecolor":"white","edgecolor":"black"},medianprops={"color":"black","linewidth":1.8},
              whiskerprops={"color":"black"},capprops={"color":"black"},flierprops={"marker":"o","markersize":2,"markeredgecolor":"0.5","alpha":.35})
bp["boxes"][1].set_hatch("///")
ax.set(title="Source bytes by class",ylabel="log(1 + source bytes)")
ax=axes[1]
for label,marker,opacity in [(0,"o",.18),(1,"x",.30)]:
    z=s[s.label==label]
    ax.scatter(z.log_source,z.log_destination,s=12,c="black",alpha=opacity,marker=marker,label=["Normal","Attack"][label],linewidths=.7)
ax.set(title="Source and destination bytes",xlabel="log(1 + source bytes)",ylabel="log(1 + destination bytes)")
ax.legend(frameon=False,markerscale=2)
for ax in axes:
    ax.grid(axis="y",color=".88",linewidth=.5);ax.spines[["top","right"]].set_visible(False)
save(fig,"box_scatter")
corr=pd.read_csv(ROOT/"results/correlation.csv",index_col=0)
fig,ax=plt.subplots(figsize=(8.5,6.2))
sns.heatmap(corr,annot=True,fmt=".2f",cmap="Greys",vmin=-1,vmax=1,linewidths=.6,linecolor="white",
            cbar_kws={"label":"Spearman correlation","shrink":.8},ax=ax,annot_kws={"size":10})
ax.set_xticklabels(ax.get_xticklabels(),rotation=45,ha="right")
ax.set_yticklabels(ax.get_yticklabels(),rotation=0)
save(fig,"correlation")
# Separate compact chart for the selection gap.
metrics=pd.read_csv(ROOT/"results/test_metrics.csv").set_index("model").loc[["Logistic Regression","Decision Tree","Random Forest"]]
fig,ax=plt.subplots(figsize=(8.6,3.2))
x=np.arange(3);w=.32
a=ax.bar(x-w/2,metrics.validation_macro_f1,width=w,color="white",edgecolor="black",hatch="///",label="Validation")
b=ax.bar(x+w/2,metrics.macro_f1,width=w,color="black",edgecolor="black",label="Held-out test")
ax.bar_label(a,labels=[f"{v:.3f}" for v in metrics.validation_macro_f1],padding=3,fontsize=10)
ax.bar_label(b,labels=[f"{v:.3f}" for v in metrics.macro_f1],padding=3,fontsize=10)
ax.set_xticks(x,["Logistic regression","Decision tree","Random forest"])
ax.set_ylabel("Macro F1");ax.set_ylim(0,1.12);ax.legend(frameon=False,loc="upper center",bbox_to_anchor=(.5,1.20),ncol=2)
ax.grid(axis="y",color=".86",linewidth=.5);ax.set_axisbelow(True);ax.spines[["top","right"]].set_visible(False)
save(fig,"validation_test")
