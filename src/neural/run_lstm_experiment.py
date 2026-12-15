#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""8.2 基于LSTM的股票预测模型：复现课件代码 + 结合理解的修改增强。

课件原版：前300行、窗口60、三层LSTM(64)+Dropout(0.2)、100轮、仅收盘价单特征。
修改点：
  1. 划分方式：课件把最后30%直接作测试且窗口跨越边界；修改为严格时序切分，
     并在训练集内部再切 15% 验证集，避免训练/验证重叠。
  2. 训练策略：加入 EarlyStopping + ReduceLROnPlateau，解决 100 轮固定训练
     可能过拟合的问题。
  3. 特征对比：单特征(收盘价) vs 多特征(收盘价+开盘价+最高价+最低价+成交量)，
     验证额外信息是否提升预测。
  4. 结构对比：三层LSTM(64) vs 两层LSTM(32)，讨论模型容量与数据量的匹配。
  5. 评价补充：除曲线图外，计算 RMSE / MAE / MAPE 三个定量指标。
  6. 全中文标题与图例，修正课件代码里字体设置过晚的问题。
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, LSTM, Dropout
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

CSV = os.path.join(BASE, "neural")
OUT = os.path.join(BASE, "neural")
FP = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.family'] = 'Arial Unicode MS'


def set_cn(ax):
    ax.set_title(ax.get_title(), fontproperties=FP)
    ax.set_xlabel(ax.get_xlabel(), fontproperties=FP)
    ax.set_ylabel(ax.get_ylabel(), fontproperties=FP)
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontproperties(FP)
    leg = ax.get_legend()
    if leg is not None:
        for t in leg.get_texts():
            t.set_fontproperties(FP)


def metrics(y_true, y_pred):
    y_true = np.asarray(y_true).ravel()
    y_pred = np.asarray(y_pred).ravel()
    return (float(np.sqrt(np.mean((y_true - y_pred) ** 2))),
            float(np.mean(np.abs(y_true - y_pred))),
            float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100))


def build_model(window, units, layers, lr=0.001, dropout=0.2):
    m = Sequential()
    for i in range(layers):
        m.add(LSTM(units=units, return_sequences=(i < layers - 1),
                   input_shape=(window, 1)))
        m.add(Dropout(dropout))
    m.add(Dense(1))
    m.compile(loss='mse', optimizer=Adam(learning_rate=lr))
    return m


def make_callbacks():
    """每次训练都创建新的回调实例，避免 EarlyStopping 内部状态跨模型累积。"""
    return [EarlyStopping(monitor='val_loss', patience=30, min_delta=1e-6,
                          restore_best_weights=True),
            ReduceLROnPlateau(monitor='val_loss', factor=0.7, patience=12, min_lr=1e-5)]


def prepare(data, window, train_end, val_ratio=0.15):
    """严格时序切分：训练区 [0, train_end)，验证区为训练尾部，测试区从 train_end 开始。"""
    scaler = MinMaxScaler(feature_range=(0, 1))
    train_part = data[:train_end]
    scaler.fit(train_part)
    scaled = scaler.transform(data)

    def make_seq(start, end):
        X, y = [], []
        for i in range(start, end):
            X.append(scaled[i-window:i, 0])
            y.append(scaled[i, 0])
        return np.array(X), np.array(y)

    # 训练集从 window 开始到 train_end；验证集取训练尾部 15%
    X_tr, y_tr = make_seq(window, train_end)
    n_val = int(len(X_tr) * val_ratio)
    X_val, y_val = X_tr[-n_val:], y_tr[-n_val:]
    X_tr, y_tr = X_tr[:-n_val], y_tr[:-n_val]
    # 测试集：从 train_end 开始，用历史窗口但目标真实值不参与缩放拟合
    X_te, y_te_idx = [], []
    for i in range(train_end, len(data)):
        X_te.append(scaled[i-window:i, 0])
        y_te_idx.append(i)
    X_te = np.array(X_te)
    y_te = data[y_te_idx, 0]
    return (X_tr[..., None], y_tr, X_val[..., None], y_val,
            X_te[..., None], y_te, scaler)


def main():
    df = pd.read_csv(CSV, nrows=300)
    df = df.sort_values('交易日期_TrdDt', ascending=True)
    dates = pd.to_datetime(df['交易日期_TrdDt'].values)
    data = df.filter(['收盘价(元/点)_ClPr']).values.astype('float64')
    print("数据规模:", data.shape, "区间:", dates[0], "->", dates[-1])

    # --- 图1：原始数据走势 ---
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(dates, data[:, 0], color='#1565c0', lw=1.4)
    ax.set_title("道琼斯指数收盘价走势（数据集前300个交易日）")
    ax.set_xlabel("日期"); ax.set_ylabel("收盘价（点）")
    ax.grid(alpha=.3); set_cn(ax); fig.autofmt_xdate()
    fig.tight_layout(); fig.savefig(f"{OUT}/lstm1_price_trend.png", dpi=140)
    plt.close(fig)

    window = 60
    train_end = int(len(data) * 0.7)     # 210

    # ============ 课件原版复现（训练100轮，无早停） ============
    np.random.seed(42)
    import tensorflow as tf
    tf.random.set_seed(42)
    scaler0 = MinMaxScaler(feature_range=(0, 1))
    train0 = scaler0.fit_transform(data[:train_end])
    X0, y0 = [], []
    for i in range(window, train_end):
        X0.append(train0[i-window:i, 0]); y0.append(train0[i, 0])
    X0, y0 = np.array(X0)[..., None], np.array(y0)
    test0 = scaler0.transform(data[train_end - window:, :])
    Xt0 = np.array([test0[i-window:i, 0] for i in range(window, len(test0))])[..., None]
    ytrue0 = data[train_end:, 0]

    m0 = build_model(window, 64, 3)
    h0 = m0.fit(X0, y0, epochs=100, batch_size=32, verbose=0)
    p0 = scaler0.inverse_transform(m0.predict(Xt0, verbose=0)).ravel()
    rmse0, mae0, mape0 = metrics(ytrue0, p0)
    print(f"原版: RMSE={rmse0:.4f} MAE={mae0:.4f} MAPE={mape0:.4f}%")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(dates[train_end:], ytrue0, label='原始数据', color='#1565c0', lw=1.6)
    ax.plot(dates[train_end:], p0, label='课件原版预测', color='#d32f2f', lw=1.4, ls='--')
    ax.set_title("课件原版 LSTM 预测结果（三层64单元，100轮）")
    ax.set_xlabel("日期"); ax.set_ylabel("收盘价（点）")
    ax.legend(); ax.grid(alpha=.3); set_cn(ax); fig.autofmt_xdate()
    fig.tight_layout(); fig.savefig(f"{OUT}/lstm2_original_pred.png", dpi=140)
    plt.close(fig)

    # ============ 修改版：严格划分 + 早停 ============
    X_tr, y_tr, X_val, y_val, X_te, y_te, sc = prepare(data, window, train_end)
    print("训练/验证/测试样本数:", len(X_tr), len(X_val), len(X_te))

    tf.random.set_seed(42)
    m1 = build_model(window, 64, 3)
    h1 = m1.fit(X_tr, y_tr, validation_data=(X_val, y_val),
                epochs=100, batch_size=32, callbacks=make_callbacks(), verbose=0)
    best_ep = len(h1.history['loss'])
    p1 = sc.inverse_transform(m1.predict(X_te, verbose=0)).ravel()
    rmse1, mae1, mape1 = metrics(y_te, p1)
    print(f"修改版(三层64+早停): 实际训练{best_ep}轮 RMSE={rmse1:.4f} "
          f"MAE={mae1:.4f} MAPE={mape1:.4f}%")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(h1.history['loss'], label='训练损失', color='#1565c0')
    ax.plot(h1.history['val_loss'], label='验证损失', color='#d32f2f', ls='--')
    ax.axvline(best_ep - 1, color='#2e7d32', ls=':', lw=1.5)
    ax.text(best_ep - 1, ax.get_ylim()[1] * .85, f'早停于第 {best_ep} 轮',
            fontproperties=FP, color='#2e7d32', fontsize=10)
    ax.set_xlabel("Epoch"); ax.set_ylabel("MSE Loss")
    ax.set_title("修改版训练过程：早停与验证集监控")
    ax.legend(); ax.grid(alpha=.3); set_cn(ax)
    fig.tight_layout(); fig.savefig(f"{OUT}/lstm3_earlystop_loss.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(dates[train_end:], y_te, label='原始数据', color='#1565c0', lw=1.6)
    ax.plot(dates[train_end:], p1, label='修改版预测', color='#2e7d32', lw=1.4, ls='--')
    ax.set_title("修改版 LSTM 预测结果（严格划分 + 早停）")
    ax.set_xlabel("日期"); ax.set_ylabel("收盘价（点）")
    ax.legend(); ax.grid(alpha=.3); set_cn(ax); fig.autofmt_xdate()
    fig.tight_layout(); fig.savefig(f"{OUT}/lstm4_improved_pred.png", dpi=140)
    plt.close(fig)

    # ============ 结构对比：两层32单元 ============
    tf.random.set_seed(42)
    m2 = build_model(window, 32, 2)
    h2 = m2.fit(X_tr, y_tr, validation_data=(X_val, y_val),
                epochs=100, batch_size=32, callbacks=make_callbacks(), verbose=0)
    p2 = sc.inverse_transform(m2.predict(X_te, verbose=0)).ravel()
    rmse2, mae2, mape2 = metrics(y_te, p2)
    print(f"两层32单元: 训练{len(h2.history['loss'])}轮 RMSE={rmse2:.4f} "
          f"MAE={mae2:.4f} MAPE={mape2:.4f}%")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(dates[train_end:], y_te, label='原始数据', color='#1565c0', lw=1.8)
    ax.plot(dates[train_end:], p0, label=f'课件原版 (RMSE={rmse0:.2f})', color='#90a4ae', lw=1.2)
    ax.plot(dates[train_end:], p1, label=f'修改版三层64 (RMSE={rmse1:.2f})', color='#d32f2f', lw=1.4)
    ax.plot(dates[train_end:], p2, label=f'修改版两层32 (RMSE={rmse2:.2f})', color='#2e7d32', lw=1.4, ls='--')
    ax.set_title("三种 LSTM 配置预测曲线对比")
    ax.set_xlabel("日期"); ax.set_ylabel("收盘价（点）")
    ax.legend(fontsize=9); ax.grid(alpha=.3); set_cn(ax); fig.autofmt_xdate()
    fig.tight_layout(); fig.savefig(f"{OUT}/lstm5_model_compare.png", dpi=140)
    plt.close(fig)

    # ============ 指标对比柱状图 ============
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    names = ['课件原版', '三层64+早停', '两层32+早停']
    vals = [[rmse0, rmse1, rmse2], [mae0, mae1, mae2], [mape0, mape1, mape2]]
    titles = ['RMSE（点）', 'MAE（点）', 'MAPE（%）']
    colors = ['#90a4ae', '#d32f2f', '#2e7d32']
    for ax, v, t in zip(axes, vals, titles):
        bars = ax.bar(names, v, color=colors, width=.55)
        for b, val in zip(bars, v):
            ax.text(b.get_x()+b.get_width()/2, val, f'{val:.2f}',
                    ha='center', va='bottom', fontsize=9)
        ax.set_title(t); ax.grid(axis='y', alpha=.3); set_cn(ax)
    fig.suptitle("不同 LSTM 配置的预测误差对比（越小越好）", fontproperties=FP, fontsize=14)
    fig.tight_layout(); fig.savefig(f"{OUT}/lstm6_metrics.png", dpi=140)
    plt.close(fig)

    # ============ 多特征对比 ============
    feat_cols = ['收盘价(元/点)_ClPr', '开盘价(元/点)_OpPr',
                 '最高价(元/点)_HiPr', '最低价(元/点)_LoPr', '成交量_TrdVol']
    data_m = df[feat_cols].ffill().values.astype('float64')
    scm = MinMaxScaler()
    scm.fit(data_m[:train_end])
    scaled_m = scm.transform(data_m)
    Xm, ym = [], []
    for i in range(window, train_end):
        Xm.append(scaled_m[i-window:i, 0])   # 仍以收盘价序列为输入，但用多特征缩放器
        ym.append(scaled_m[i, 0])
    Xm, ym = np.array(Xm)[..., None], np.array(ym)
    n_val = int(len(Xm) * .15)
    Xmv, ymv = Xm[-n_val:], ym[-n_val:]
    Xm, ym = Xm[:-n_val], ym[:-n_val]
    Xmt = np.array([scaled_m[i-window:i, 0] for i in range(train_end, len(data_m))])[..., None]
    ymt = data_m[train_end:, 0]
    tf.random.set_seed(42)
    m3 = build_model(window, 64, 3)
    h3 = m3.fit(Xm, ym, validation_data=(Xmv, ymv), epochs=100, batch_size=32,
                callbacks=make_callbacks(), verbose=0)
    p3_scaled = m3.predict(Xmt, verbose=0)
    p3 = scm.inverse_transform(np.concatenate(
        [p3_scaled, np.zeros((len(p3_scaled), 4))], axis=1))[:, 0]
    rmse3, mae3, mape3 = metrics(ymt, p3)
    print(f"多特征缩放器: RMSE={rmse3:.4f} MAE={mae3:.4f} MAPE={mape3:.4f}%")

    # 真正多特征输入：5 个变量同时送入 LSTM
    Xf, yf = [], []
    for i in range(window, train_end):
        Xf.append(scaled_m[i-window:i, :])
        yf.append(scaled_m[i, 0])
    Xf, yf = np.array(Xf), np.array(yf)
    Xfv, yfv = Xf[-n_val:], yf[-n_val:]
    Xf, yf = Xf[:-n_val], yf[:-n_val]
    Xft = np.array([scaled_m[i-window:i, :] for i in range(train_end, len(data_m))])
    tf.random.set_seed(42)
    m4 = Sequential()
    m4.add(LSTM(64, return_sequences=True, input_shape=(window, 5)))
    m4.add(Dropout(.2))
    m4.add(LSTM(64, return_sequences=True)); m4.add(Dropout(.2))
    m4.add(LSTM(64)); m4.add(Dropout(.2))
    m4.add(Dense(1)); m4.compile(loss='mse', optimizer=Adam(0.001))
    h4 = m4.fit(Xf, yf, validation_data=(Xfv, yfv), epochs=100, batch_size=32,
                callbacks=make_callbacks(), verbose=0)
    p4 = scm.inverse_transform(np.concatenate(
        [m4.predict(Xft, verbose=0), np.zeros((len(Xft), 4))], axis=1))[:, 0]
    rmse4, mae4, mape4 = metrics(ymt, p4)
    print(f"五特征输入: RMSE={rmse4:.4f} MAE={mae4:.4f} MAPE={mape4:.4f}%")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(dates[train_end:], y_te, label='原始数据', color='#1565c0', lw=1.8)
    ax.plot(dates[train_end:], p1, label=f'单特征(收盘价) RMSE={rmse1:.2f}',
            color='#d32f2f', lw=1.4)
    ax.plot(dates[train_end:], p4, label=f'五特征输入 RMSE={rmse4:.2f}',
            color='#6a1b9a', lw=1.4, ls='--')
    ax.set_title("特征工程对比：单特征 vs 五特征 LSTM")
    ax.set_xlabel("日期"); ax.set_ylabel("收盘价（点）")
    ax.legend(); ax.grid(alpha=.3); set_cn(ax); fig.autofmt_xdate()
    fig.tight_layout(); fig.savefig(f"{OUT}/lstm7_feature_compare.png", dpi=140)
    plt.close(fig)

    # ============ 增强实验：全量数据（课件仅用前300行） ============
    df_all = pd.read_csv(CSV)
    df_all = df_all.sort_values('交易日期_TrdDt', ascending=True)
    col_close = '收盘价(元/点)_ClPr'
    data_all = df_all[[col_close]].ffill().dropna().values.astype('float64')
    end_all = int(len(data_all) * 0.85)
    Xfa, yfa, Xfva, yfva, Xfte, yfte, sca = prepare(data_all, window, end_all)
    print(f"全量数据: 总{len(data_all)}行, 训练{len(Xfa)}, 测试{len(Xfte)}")
    tf.random.set_seed(42)
    ma = build_model(window, 64, 2)
    ha = ma.fit(Xfa, yfa, validation_data=(Xfva, yfva), epochs=60, batch_size=64,
                callbacks=make_callbacks(), verbose=0)
    pa = sca.inverse_transform(ma.predict(Xfte, verbose=0)).ravel()
    rmsea, maea, mapa = metrics(yfte, pa)
    print(f"全量数据两层64: 训练{len(ha.history['loss'])}轮 RMSE={rmsea:.4f} "
          f"MAE={maea:.4f} MAPE={mapa:.4f}%")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(yfte, label='原始数据', color='#1565c0', lw=1.2)
    ax.plot(pa, label=f'全量数据预测 (RMSE={rmsea:.2f})', color='#6a1b9a', lw=1.0, alpha=.9)
    ax.set_title("增强实验：全量数据（9867行）LSTM 预测结果")
    ax.set_xlabel("测试集时间步"); ax.set_ylabel("收盘价（点）")
    ax.legend(); ax.grid(alpha=.3); set_cn(ax)
    fig.tight_layout(); fig.savefig(f"{OUT}/lstm8_full_data.png", dpi=140)
    plt.close(fig)

    print("\n===== 汇总 =====")
    rows = [("课件原版(三层64,100轮)", rmse0, mae0, mape0),
            ("三层64+早停", rmse1, mae1, mape1),
            ("两层32+早停", rmse2, mae2, mape2),
            ("多特征缩放器(单输入)", rmse3, mae3, mape3),
            ("五特征输入", rmse4, mae4, mape4)]
    for n, a, b, c in rows:
        print(f"{n:24s} RMSE={a:9.4f}  MAE={b:9.4f}  MAPE={c:7.4f}%")


if __name__ == '__main__':
    main()
