# -*- coding: utf-8 -*-
"""把 examples/data.json 注入模板，生成可直接打开的数据大屏 index.html。"""
import argparse, pathlib

ECHARTS_URL = "https://cdn.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", default="src/index_template.html")
    ap.add_argument("--data", default="examples/data.json")
    ap.add_argument("--out", default="index.html")
    a = ap.parse_args()
    tpl = pathlib.Path(a.template).read_text(encoding="utf-8")
    data = pathlib.Path(a.data).read_text(encoding="utf-8")
    html = tpl.replace("__DATA_JSON__", data)
    pathlib.Path(a.out).write_text(html, encoding="utf-8")
    assets = pathlib.Path("assets/echarts.min.js")
    print("已生成", a.out)
    if not assets.exists():
        print("提示：未检测到 assets/echarts.min.js，模板会自动回退到 CDN（需联网）。")
        print("若需离线使用，请下载 ECharts：")
        print(f"  mkdir -p assets && curl -L -o assets/echarts.min.js {ECHARTS_URL}")

if __name__ == "__main__":
    main()
