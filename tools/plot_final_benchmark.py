"""Figuras exportáveis a partir dos dados da comparação final, sem novos jogos."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

NAMES=("Aleatório","Guloso","Busca","Monte Carlo")
COLORS=("#64748B","#D39328","#12826E","#3366B5")


def generate(source,output):
    report=json.loads(source.read_text(encoding="utf-8"));rows=report["rows"]
    output.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.spines.top":False,
                         "axes.spines.right":False,"figure.facecolor":"white"})
    for measure,title,label,log in [
        ("win_rate_pct","Taxa de vitória por configuração","Vitórias / participações (%)",False),
        ("mean_ms","Tempo médio por ação","Milissegundos (escala logarítmica)",True),
        ("mean_score","Score médio e intervalo exploratório","Score médio (vitória=1, empate=0,5)",False),
    ]:
        fig,axes=plt.subplots(2,3,figsize=(14,8),sharey=True)
        fig.suptitle(title,fontsize=20,fontweight="bold",x=.07,ha="left")
        for si,stock in enumerate((False,True)):
            for ni,n in enumerate((2,3,4)):
                ax=axes[si,ni];selected=[next(r for r in rows if r["players"]==n and r["stock"]==stock and r["agent"]==a) for a in NAMES]
                values=[r[measure] for r in selected]
                bars=ax.bar(NAMES,values,color=COLORS,width=.65)
                if measure=="mean_score":
                    errors=np.array([[r[measure]-r["score_ci95"][0] for r in selected],
                                     [r["score_ci95"][1]-r[measure] for r in selected]])
                    ax.errorbar(range(4),values,yerr=errors,fmt="none",ecolor="#172D34",capsize=4)
                    ax.set_ylim(0,1)
                elif log:ax.set_yscale("log");ax.set_ylim(.001,100)
                else:
                    ax.set_ylim(0,100)
                    ax.bar_label(bars,labels=[f"{v:.1f}%" for v in values],padding=4,fontsize=10)
                ax.set_title(f"{n} jogadores, {'com' if stock else 'sem'} monte\n{selected[0]['participations']} participações por agente",fontsize=11,pad=14)
                ax.tick_params(axis="x",labelrotation=20)
                ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
                if ni==0:ax.set_ylabel(label)
        footer=("20 seeds, rotações cíclicas, 5 peças iniciais. Comparações exploratórias, sem vencedor universal."
                if measure!="mean_score" else "IC 95% exploratório por bootstrap em blocos de seed. Não representa probabilidade de vitória.")
        fig.text(.07,.02,footer,fontsize=10,color="#475569")
        fig.subplots_adjust(top=.83,bottom=.13,hspace=.6,wspace=.2,left=.07,right=.98)
        fig.savefig(output/f"{measure}.png",dpi=180)
        fig.savefig(output/f"{measure}.svg")
        plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,default=Path("reports/final/benchmark_summary.json"))
    p.add_argument("--output",type=Path,default=Path("reports/final/charts"));args=p.parse_args()
    generate(args.source,args.output)
