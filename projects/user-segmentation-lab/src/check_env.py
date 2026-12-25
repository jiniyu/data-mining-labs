# -*- coding: utf-8 -*-
"""
《人工智能营销》第二章 第五节　课前环境自检
================================================================
用途
    在正式上课前确认本机具备实验所需的全部依赖库。
    本文件不需要提交，运行后看到「环境配置完成」即可。

运行方式（任选一种）
    1. 在 IDE 中打开本文件，点击运行（PyCharm 为 Run，IDLE 为 F5）；
    2. 在命令行中执行：python check_env.py

说明
    本项检查不需要实验数据文件，全程约 5 秒。
================================================================
"""

import os
import sys
import tempfile

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ---------------------------------------------------------------- 配置
MIN_PYTHON = (3, 9)

# (import 名称, 发行包名称, 最低版本, 用途)
REQUIRED = [
    ("numpy", "numpy", "1.21", "数值计算"),
    ("pandas", "pandas", "1.3", "数据表处理"),
    ("matplotlib", "matplotlib", "3.5", "绘制图表"),
    ("sklearn", "scikit-learn", "1.0", "聚类与降维"),
    ("scipy", "scipy", "1.7", "稀疏矩阵"),
]

CJK_FONTS = [
    "Microsoft YaHei", "SimHei", "SimSun",
    "PingFang SC", "Hiragino Sans GB",
    "Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Micro Hei",
]

BAR = "=" * 64
OK, BAD, WARN = "通过", "未通过", "提示"


def head(title=""):
    print("\n" + BAR)
    if title:
        print("  " + title)
        print(BAR)


def parse_version(text):
    """将 '2.2.2' 解析为 (2, 2, 2)，忽略 rc/alpha 等后缀"""
    nums = []
    for part in str(text).replace("-", ".").split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        if digits == "":
            break
        nums.append(int(digits))
    return tuple(nums[:3]) or (0,)


def ge(ver, need):
    a, b = parse_version(ver), parse_version(need)
    n = max(len(a), len(b))
    a = a + (0,) * (n - len(a))
    b = b + (0,) * (n - len(b))
    return a >= b


def main():
    failures = []
    warnings = []

    head("《人工智能营销》第二章 第五节　课前环境自检")
    print("  本文件不需要提交。全部显示「通过」即表示环境可用。")

    # ------------------------------------------------------------ 1
    head("一、Python 解释器")
    ver = ".".join(str(x) for x in sys.version_info[:3])
    bits = 64 if sys.maxsize > 2 ** 32 else 32
    print(f"  版本          {ver}")
    print(f"  位数          {bits} 位")
    print(f"  路径          {sys.executable}")
    print(f"  系统          {sys.platform}")

    if sys.version_info[:2] >= MIN_PYTHON:
        print("  检查结果      [通过]")
    else:
        need = ".".join(str(x) for x in MIN_PYTHON)
        print(f"  检查结果      [未通过]  需要 Python {need} 或更高版本")
        failures.append(f"Python 版本过低（当前 {ver}，需要 {need}+）")

    if bits == 32:
        warnings.append("当前为 32 位 Python，处理较大数据时内存受限，建议改用 64 位")

    # ------------------------------------------------------------ 2
    head("二、依赖库")
    print(f"  {'名称':<14}{'版本':<12}{'状态':<10}用途")
    print("  " + "-" * 56)

    modules = {}
    for mod, dist, need, use in REQUIRED:
        try:
            text = __import__("importlib.metadata", fromlist=["version"]).version(dist)
        except Exception:
            text = None

        if text is None:
            try:
                m = __import__(mod)
                text = getattr(m, "__version__", "未知")
            except Exception:
                text = None

        if text is None:
            print(f"  {dist:<14}{'—':<12}{'[未通过]':<10}{use}")
            failures.append(f"缺少 {dist}")
            continue

        modules[mod] = text
        if ge(text, need):
            print(f"  {dist:<14}{text:<12}{'[通过]':<10}{use}")
        else:
            print(f"  {dist:<14}{text:<12}{'[偏低]':<10}{use}（要求 {need}+）")
            failures.append(f"{dist} 版本过低（当前 {text}，需要 {need}+）")

    # ------------------------------------------------------------ 3
    head("三、功能测试")
    tests = []

    # 3.1 数值计算
    try:
        import numpy as np
        a = np.array([[1.0, 2.0], [3.0, 4.0]])
        s = np.linalg.svd(a, compute_uv=False)
        assert abs(float(s[0]) - 5.4650) < 1e-3
        tests.append(("数值计算", OK, ""))
    except Exception as e:
        tests.append(("数值计算", BAD, type(e).__name__))
        if "numpy" in modules:
            failures.append("numpy 功能异常")

    # 3.2 数据表处理
    try:
        import pandas as pd
        df = pd.DataFrame({"u": [1, 1, 2], "v": [3.0, 4.0, 5.0]})
        assert df.groupby("u")["v"].sum().tolist() == [7.0, 5.0]
        tests.append(("数据表处理", OK, ""))
    except Exception as e:
        tests.append(("数据表处理", BAD, type(e).__name__))
        if "pandas" in modules:
            failures.append("pandas 功能异常")

    # 3.3 聚类与降维
    try:
        from sklearn.decomposition import TruncatedSVD
        x = np.array([[1.0, 2.0, 3.0], [2.0, 1.0, 0.0], [3.0, 3.0, 3.0]])
        out = TruncatedSVD(n_components=2, random_state=0).fit_transform(x)
        assert out.shape == (3, 2)
        tests.append(("聚类与降维", OK, ""))
    except Exception as e:
        tests.append(("聚类与降维", BAD, type(e).__name__))
        if "scikit-learn" in modules:
            failures.append("scikit-learn 功能异常")

    # 3.4 稀疏矩阵
    try:
        from scipy.sparse import coo_matrix
        m = coo_matrix(([1.0, 2.0], ([0, 1], [0, 1])), shape=(2, 2)).toarray()
        assert m.shape == (2, 2)
        tests.append(("稀疏矩阵", OK, ""))
    except Exception as e:
        tests.append(("稀疏矩阵", BAD, type(e).__name__))
        if "scipy" in modules:
            failures.append("scipy 功能异常")

    # 3.5 绘图输出
    tmp = None
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fd, tmp = tempfile.mkstemp(suffix=".png")
        os.close(fd)
        fig, ax = plt.subplots(figsize=(2, 2))
        ax.plot([1, 2, 3], [1, 3, 2])
        fig.savefig(tmp, dpi=60)
        plt.close(fig)
        size = os.path.getsize(tmp)
        assert size > 1000
        tests.append(("绘图输出", OK, ""))
    except Exception as e:
        tests.append(("绘图输出", BAD, type(e).__name__))
        if "matplotlib" in modules:
            failures.append("matplotlib 无法生成图片")
    finally:
        if tmp and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except Exception:
                pass

    # 3.6 中文字体（影响图表标注，缺字体不算失败）
    try:
        from matplotlib import font_manager
        found = {f.name for f in font_manager.fontManager.ttflist}
        hit = [f for f in CJK_FONTS if f in found]
        if hit:
            tests.append(("中文字体", OK, hit[0]))
        else:
            tests.append(("中文字体", WARN, "图表中文将显示为方框"))
            warnings.append("未检测到中文字体，建议安装 Microsoft YaHei 或 SimHei")
    except Exception:
        tests.append(("中文字体", WARN, "无法检测"))

    # 3.7 目录写入权限
    try:
        with tempfile.NamedTemporaryFile(dir=".", prefix="_wtest_", suffix=".tmp",
                                         delete=False) as fh:
            fh.write(b"ok")
            name = fh.name
        os.remove(name)
        tests.append(("目录写入", OK, ""))
    except Exception as e:
        tests.append(("目录写入", BAD, type(e).__name__))
        failures.append("当前目录不可写入，实验中的图片与结果表将无法保存")

    for name, status, note in tests:
        tail = f"  {note}" if note else ""
        print(f"  {name:<14}[{status}]{tail}")

    # ------------------------------------------------------------ 4
    head("四、检查结论")

    if not failures:
        print("  【环境配置完成】")
        print("  各依赖库齐备，功能测试通过，可以关闭本窗口。")
        if warnings:
            print("\n  以下为提示项，不影响实验运行：")
            for w in warnings:
                print(f"    · {w}")
        print("\n  本文件不需要提交。")
        print(BAR + "\n")
        return 0

    print(f"  【未完成】共 {len(failures)} 项需要处理：")
    for f in failures:
        print(f"    · {f}")

    missing = [d for _, d, _, _ in REQUIRED
               if d not in [k for k in modules]]
    print("\n  处理方式：在命令行执行下列命令安装或升级依赖库")
    print("    pip install -U numpy pandas matplotlib scikit-learn scipy")
    print("\n  若下载缓慢，可先设置国内镜像源，再重新执行上述命令")
    print("    pip config set global.index-url "
          "https://pypi.tuna.tsinghua.edu.cn/simple")
    print("\n  安装完成后重新运行本文件。")
    print("  若仍无法通过，请于课前告知任课教师。")
    if warnings:
        print("\n  以下为提示项，不影响实验运行：")
        for w in warnings:
            print(f"    · {w}")
    print(BAR + "\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
