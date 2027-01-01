"""Build a self-contained HTML report for the simulated sensor logger."""
import argparse
import csv
from collections import Counter
from pathlib import Path

FIELDS = ["sample_ms","adc","raw_mv","median_mv","filtered_mv","window","alarm","status","event"]

def read_rows(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("unexpected logger header")
        rows = []
        for i, row in enumerate(reader, 2):
            if None in row or None in row.values():
                raise ValueError(f"row {i}: wrong column count")
            if row["status"] not in {"ok","gap","bad_time","invalid_adc"} or row["event"] not in {"none","raised","cleared"}:
                raise ValueError(f"row {i}: invalid state")
            item = {k: int(row[k]) if row[k] else None for k in FIELDS[:-2]}
            item.update(status=row["status"], event=row["event"])
            if item["sample_ms"] is None or item["adc"] is None or item["alarm"] not in (0, 1):
                raise ValueError(f"row {i}: required field missing")
            valid = item["status"] in ("ok", "gap")
            measures = [item[k] for k in ("raw_mv","median_mv","filtered_mv")]
            if valid and (not all(v is not None and 0<=v<=3300 for v in measures) or not 1<=int(item["window"] or 0)<=5):
                raise ValueError(f"row {i}: measurement out of range")
            if not valid and (any(v is not None for v in measures) or item["window"] is not None):
                raise ValueError(f"row {i}: rejected sample contains measurements")
            rows.append(item)
    if not rows: raise ValueError("no samples")
    return rows

def render(rows):
    counts = Counter(r["status"] for r in rows)
    ev = Counter(r["event"] for r in rows)
    width, height = 960, 310
    left, right, top, bottom = 60, 940, 18, 272
    def x(i):return left+(right-left)*i/max(1,len(rows)-1)
    def y(v):return bottom-(bottom-top)*v/3300
    def line(field, color):
        groups, current = [], []
        for i, r in enumerate(rows):
            v=r[field]
            if v is None or r["status"]=="gap":
                if current: groups.append(current); current=[]
            if v is not None: current.append(f"{x(i):.1f},{y(v):.1f}")
        if current:groups.append(current)
        return "".join(f'<polyline points="{" ".join(g)}" fill="none" stroke="{color}" stroke-width="2" vector-effect="non-scaling-stroke"/>' for g in groups)
    grid="".join(f'<path d="M{left} {y(v):.1f} H{right}" stroke="#d5e0e8" stroke-width="1"/><text x="9" y="{y(v)+4:.1f}">{v}</text>' for v in (0,1100,2200,3300))
    thresholds="".join(f'<path d="M{left} {y(v):.1f} H{right}" stroke="{color}" stroke-dasharray="5 5"/><text x="{right-8}" y="{y(v)-5:.1f}" text-anchor="end" fill="{color}">{label}</text>' for v,color,label in ((2100,"#a54735","HIGH 2100 mV"),(1800,"#257860","LOW 1800 mV")))
    bands="".join(f'<rect x="{x(i):.1f}" y="{top}" width="{max(2,(right-left)/max(1,len(rows)-1)):.1f}" height="{bottom-top}" fill="#e08a67" opacity=".14"/>' for i,r in enumerate(rows) if r["alarm"])
    markers="".join(f'<path d="M{x(i):.1f} {top} V{bottom}" stroke="#9b6c2f" stroke-dasharray="2 3"/>' for i,r in enumerate(rows) if r["status"] not in ("ok",))
    event_rows="".join(f'<tr><td>{i+1}</td><td>{r["sample_ms"]}</td><td>{r["status"]}</td><td>{r["event"]}</td><td>{r["alarm"]}</td></tr>' for i,r in enumerate(rows) if r["event"]!="none" or r["status"]!="ok")
    metrics=[("输入记录",len(rows)),("有效测量",counts["ok"]+counts["gap"]),("拒绝记录",counts["bad_time"]+counts["invalid_adc"]),("告警 / 清除",f'{ev["raised"]} / {ev["cleared"]}')]
    cards="".join(f'<div class="card"><small>{title}</small><strong>{v}</strong></div>' for title,v in metrics)
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sensor Logger Lab · 模拟验证</title>
<style>body{{font-family:system-ui,sans-serif;background:#f0f4f7;color:#172f3b;margin:0}}main{{max-width:1100px;margin:auto;padding:30px}}header{{border-bottom:2px solid #c8d9e4;margin-bottom:20px}}h1{{font-size:30px;margin-bottom:7px}}.tag{{color:#376d82;letter-spacing:.09em;font-size:12px;font-weight:800}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}}.card,section{{background:white;border:1px solid #d7e3eb;border-radius:14px;padding:16px;margin-bottom:16px}}small{{display:block;color:#526d7b}}strong{{font-size:30px}}svg{{width:100%;height:auto;font-size:11px}}table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{text-align:left;padding:9px;border-bottom:1px solid #e2e9ef}}.key{{font-size:13px;color:#486372}}.notice{{color:#566a72;font-size:13px}}@media(max-width:500px){{main{{padding:13px}}}}</style></head>
<body><main><header><span class="tag">EMBEDDED QA / CIVILIAN SENSOR SIMULATION</span><h1>传感器记录与阈值告警 · 验证报告</h1><p>12 位模拟 ADC · 中值滤波 + 滑动平均 · 滞回 + 连续确认</p></header><div class="cards">{cards}</div>
<section><h2>波形与告警</h2><p class="key"><span style="color:#9ca8ad">━ 原始电压</span>　<span style="color:#087c92">━ 滤波电压</span>　橙色底为告警；竖虚线表示异常或采样间隔过长。</p><svg viewBox="0 0 {width} {height}" role="img" aria-label="Simulated raw voltage, filtered voltage and alarm windows"><g>{bands}{grid}{thresholds}{markers}{line("raw_mv","#9ca8ad")}{line("filtered_mv","#087c92")}</g><text x="500" y="300" text-anchor="middle">Sample index / 记录序号（保留异常记录）</text><text x="10" y="12">mV</text></svg></section>
<section><h2>事件台账</h2><table><thead><tr><th>序号</th><th>时刻 (ms)</th><th>采样状态</th><th>告警变化</th><th>告警状态</th></tr></thead><tbody>{event_rows}</tbody></table><p>间隔过长和无效 ADC 清除滤波连续确认，但不会隐式解除已有告警。重复或逆序时间戳拒绝。</p></section><p class="notice">AI-assisted practice · 数据由固定随机种子生成；桌面 C 与 Python 验证，不是实物采集、实际传感器校准或安全级告警系统。</p></main></body></html>'''

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input"); p.add_argument("output")
    args=p.parse_args()
    try:
        rows=read_rows(args.input)
        Path(args.output).write_text(render(rows),encoding="utf-8")
    except (OSError, ValueError) as e:
        p.exit(2,f"report: {e}\n")
