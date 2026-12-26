"""Analyze video data without making live scraping requests."""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REQUIRED={"video_id","category","views","likes","comments","duration_seconds","published_hour"}

def clean(frame):
    missing=REQUIRED-set(frame.columns)
    if missing:
        raise ValueError("Missing CSV fields: "+", ".join(sorted(missing)))
    a=frame.copy()
    for c in ("views","likes","comments","duration_seconds","published_hour"):
        a[c]=pd.to_numeric(a[c], errors="coerce")
    a=a.dropna(subset=list(REQUIRED))
    a["category"]=a["category"].astype(str).str.strip()
    a["video_id"]=a["video_id"].astype(str).str.strip()
    a=a[(a.category!="") & (a.video_id!="") & (a.views>0) & (a.likes>=0) & (a.comments>=0) & (a.duration_seconds>0) & a.published_hour.between(0,23)]
    a=a[(a.published_hour % 1)==0].drop_duplicates("video_id")
    a["engagement"]=(a.likes+a.comments)/a.views
    return a

def summarize(a):
    if a.empty:
        raise ValueError("No valid rows after cleaning.")
    out=a.groupby("category").agg(videos=("video_id","count"),views=("views","sum"),likes=("likes","sum"),comments=("comments","sum"),median_video_rate=("engagement","median"))
    out["weighted_engagement"]=(out.likes+out.comments)/out.views
    return out.sort_values("weighted_engagement", ascending=False)

def run(source, out):
    raw=pd.read_csv(source)
    a=clean(raw)
    s=summarize(a)
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    s.to_csv(out/"category_metrics.csv")
    h=a.groupby("published_hour").agg(videos=("video_id","count"),median_rate=("engagement","median"))
    h.to_csv(out/"hour_metrics.csv")
    fig,axs=plt.subplots(1,2,figsize=(10,4))
    (100*s.weighted_engagement).plot.bar(ax=axs[0], color="#375baf")
    axs[0].set(title="Engagement by category", ylabel="Weighted rate (%)", xlabel="")
    (100*h.median_rate).plot(ax=axs[1],marker="o",color="#168a7c")
    axs[1].set(title="Median rate by publish hour", ylabel="Median rate (%)", xlabel="Hour")
    fig.tight_layout(); fig.savefig(out/"overview.png",dpi=140); plt.close(fig)
    html=f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Video engagement demo</title><body style="max-width:1000px;margin:3em auto;font:17px system-ui"><h1>Video engagement overview</h1><p>Accepted {len(a)} of {len(raw)} rows. Rates count likes and comments per view. Example input is synthetic and is not evidence about Bilibili. Selection bias and category differences prevent causal claims.</p>{s.round(4).to_html(escape=True)}<p><img src="overview.png" style="max-width:100%" alt="Two engagement charts"></p><h2>How to use the analysis</h2><ul><li>Compare weighted and median rates to check whether a few high-view videos dominate.</li><li>Use sample counts before comparing hours; validate promising time windows in real experimental data.</li></ul></body></html>"""
    (out/"report.html").write_text(html,encoding="utf-8")
    return len(a), len(raw)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",default="synthetic_videos.csv")
    p.add_argument("--out",default="output/content")
    ns=p.parse_args()
    print("Valid / input rows:", *run(ns.input,ns.out))

if __name__=="__main__":
    main()
