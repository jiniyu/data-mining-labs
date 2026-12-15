import os
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""8.1 基于BP算法的手写数字识别：复现课件代码 + 结合理解的修改增强。

修改点：
  1. 课件 sigmoid + 标准正态初始化  ->  He 初始化 + ReLU，缓解深层梯度衰减
  2. 课件全批量梯度下降(BGD)       ->  小批量梯度下降(mini-batch)，加快收敛
  3. 无正则化                      ->  加入 L2 权重衰减，抑制过拟合
  4. softmax 直接 exp(x)           ->  减去最大值保证数值稳定
  5. 仅输出最终准确率              ->  记录训练/测试损失与 accuracy 曲线、混淆矩阵、错分样本
  6. 固定随机种子                  ->  结果可复现，并做隐藏节点数/学习率敏感性对比
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix

OUT = os.path.join(BASE, "neural")
FP = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.family'] = 'Arial Unicode MS'


def set_cn(ax):
    """对标题/坐标轴/图例统一指定中文字体，避免豆腐块。"""
    ax.set_title(ax.get_title(), fontproperties=FP)
    ax.set_xlabel(ax.get_xlabel(), fontproperties=FP)
    ax.set_ylabel(ax.get_ylabel(), fontproperties=FP)
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontproperties(FP)
    leg = ax.get_legend()
    if leg is not None:
        for t in leg.get_texts():
            t.set_fontproperties(FP)


# ============ 数据（与课件一致） ============
digits = load_digits()
X = digits.data / 16.0          # 归一化到 [0,1]
y = digits.target
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)

# ============ 课件原版 BP 网络（对照基线） ============
class NeuralNetworkOriginal:
    """完全复刻课件：sigmoid 隐藏层 + softmax，标准正态初始化，BGD。"""

    def __init__(self, input_size, hidden_size, output_size, seed=None):
        rng = np.random.RandomState(seed)
        self.W1 = rng.randn(input_size, hidden_size)
        self.W2 = rng.randn(hidden_size, output_size)

    def sigmoid(self, x):
        return 1 / (1 + np.exp(-x))

    def sigmoid_derivative(self, x):
        return x * (1 - x)          # x 已为 sigmoid 输出

    def softmax(self, x):
        exps = np.exp(x)
        return exps / np.sum(exps, axis=1, keepdims=True)

    def forward(self, X):
        self.z2 = self.sigmoid(np.dot(X, self.W1))
        return self.softmax(np.dot(self.z2, self.W2))

    def loss(self, X, y):
        out = self.forward(X)
        return -np.mean(np.log(out[np.arange(len(y)), y] + 1e-12))

    def backward(self, X, y, output, lr):
        m = len(X)
        d_out = output.copy()
        d_out[np.arange(len(y)), y] -= 1
        d_out /= m
        d_hidden = np.dot(d_out, self.W2.T) * self.sigmoid_derivative(self.z2)
        self.W2 -= lr * np.dot(self.z2.T, d_out)
        self.W1 -= lr * np.dot(X.T, d_hidden)

    def train(self, X, y, epochs, lr):
        losses = []
        for _ in range(epochs):
            out = self.forward(X)
            self.backward(X, y, out, lr)
            losses.append(self.loss(X, y))
        return losses

    def predict(self, X):
        return np.argmax(self.forward(X), axis=1)


# ============ 修改版 BP 网络 ============
class NeuralNetworkImproved:
    """He 初始化 + ReLU + mini-batch + L2 + 数值稳定 softmax。"""

    def __init__(self, input_size, hidden_size, output_size, seed=42, l2=1e-4):
        rng = np.random.RandomState(seed)
        self.W1 = rng.randn(input_size, hidden_size) * np.sqrt(2.0 / input_size)
        self.W2 = rng.randn(hidden_size, output_size) * np.sqrt(2.0 / hidden_size)
        self.l2 = l2

    @staticmethod
    def relu(x):
        return np.maximum(0, x)

    @staticmethod
    def relu_derivative(x):
        return (x > 0).astype(float)

    @staticmethod
    def softmax(x):
        x = x - np.max(x, axis=1, keepdims=True)   # 数值稳定
        e = np.exp(x)
        return e / np.sum(e, axis=1, keepdims=True)

    def forward(self, X):
        self.z = X @ self.W1
        self.a = self.relu(self.z)
        self.logits = self.a @ self.W2
        return self.softmax(self.logits)

    def loss(self, X, y):
        out = self.forward(X)
        ce = -np.mean(np.log(out[np.arange(len(y)), y] + 1e-12))
        reg = 0.5 * self.l2 * (np.sum(self.W1 ** 2) + np.sum(self.W2 ** 2))
        return ce + reg

    @staticmethod
    def accuracy(model, X, y):
        return np.mean(model.predict(X) == y)

    def predict(self, X):
        return np.argmax(self.forward(X), axis=1)

    def train(self, X, y, epochs, lr, batch_size=32,
              X_val=None, y_val=None, verbose=False):
        hist = {'loss': [], 'acc': [], 'val_loss': [], 'val_acc': []}
        n = len(X)
        for ep in range(epochs):
            idx = np.random.permutation(n)      # 每轮打乱
            for s in range(0, n, batch_size):
                b = idx[s:s + batch_size]
                Xb, yb = X[b], y[b]
                m = len(Xb)
                out = self.forward(Xb)
                d = out.copy()
                d[np.arange(m), yb] -= 1
                d /= m
                dW2 = self.a.T @ d + self.l2 * self.W2
                da = d @ self.W2.T
                dz = da * self.relu_derivative(self.z)
                dW1 = Xb.T @ dz + self.l2 * self.W1
                self.W2 -= lr * dW2
                self.W1 -= lr * dW1
            if verbose and (ep + 1) % 50 == 0:
                print(f"epoch {ep+1:4d}  loss={self.loss(X, y):.4f}  "
                      f"acc={self.accuracy(self, X, y):.4f}")
            hist['loss'].append(self.loss(X, y))
            hist['acc'].append(self.accuracy(self, X, y))
            if X_val is not None:
                hist['val_loss'].append(self.loss(X_val, y_val))
                hist['val_acc'].append(self.accuracy(self, X_val, y_val))
        return hist


def main():
    print("数据规模:", X_train.shape, X_test.shape)

    # --- 图1：手写数字样本 ---
    fig, axes = plt.subplots(4, 10, figsize=(11, 5))
    for i, ax in enumerate(axes.flat):
        ax.imshow(digits.images[i], cmap='gray_r')
        ax.set_title(str(digits.target[i]))
        ax.axis('off')
    fig.suptitle("手写数字数据集样本示例（load_digits）", fontproperties=FP, fontsize=15)
    fig.tight_layout()
    fig.savefig(f"{OUT}/bp1_digits_samples.png", dpi=140)
    plt.close(fig)

    # --- 原版基线 ---
    base = NeuralNetworkOriginal(64, 32, 10, seed=42)
    base_losses = base.train(X_train, y_train, epochs=1000, lr=0.1)
    base_acc = base.predict(X_test).__eq__(y_test).mean()
    print("原版测试集准确率:", base_acc)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(range(1, 1001), base_losses, color='#1565c0', lw=1.2)
    ax.set_xlabel("Epoch"); ax.set_ylabel("Cross-Entropy Loss")
    ax.set_title("课件原版 BP 网络训练损失曲线（sigmoid + BGD）")
    ax.grid(alpha=.3); set_cn(ax)
    fig.tight_layout(); fig.savefig(f"{OUT}/bp2_original_loss.png", dpi=140)
    plt.close(fig)

    # --- 修改版：主模型 ---
    np.random.seed(42)
    imp = NeuralNetworkImproved(64, 32, 10, seed=42, l2=1e-4)
    hist = imp.train(X_train, y_train, epochs=200, lr=0.1, batch_size=32,
                     X_val=X_test, y_val=y_test, verbose=True)
    imp_acc = imp.accuracy(imp, X_test, y_test)
    print("修改版测试集准确率:", imp_acc)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(hist['loss'], label='训练损失', color='#1565c0')
    ax.plot(hist['val_loss'], label='测试损失', color='#d32f2f', ls='--')
    ax.set_xlabel("Epoch"); ax.set_ylabel("Loss（交叉熵 + L2）")
    ax.set_title("修改版 BP 网络损失曲线（ReLU + mini-batch + L2）")
    ax.legend(); ax.grid(alpha=.3); set_cn(ax)
    fig.tight_layout(); fig.savefig(f"{OUT}/bp3_improved_loss.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(hist['acc'], label='训练准确率', color='#1565c0')
    ax.plot(hist['val_acc'], label='测试准确率', color='#2e7d32', ls='--')
    ax.set_xlabel("Epoch"); ax.set_ylabel("Accuracy")
    ax.set_title("修改版 BP 网络准确率曲线")
    ax.legend(); ax.grid(alpha=.3); set_cn(ax)
    fig.tight_layout(); fig.savefig(f"{OUT}/bp4_improved_accuracy.png", dpi=140)
    plt.close(fig)

    # --- 原版 vs 修改版准确率对比 ---
    fig, ax = plt.subplots(figsize=(5.5, 4))
    bars = ax.bar(['课件原版', '修改版'], [base_acc, imp_acc],
                  color=['#90a4ae', '#1565c0'], width=.5)
    for b, v in zip(bars, [base_acc, imp_acc]):
        ax.text(b.get_x() + b.get_width()/2, v + .008, f'{v:.4f}',
                ha='center', fontproperties=FP, fontsize=11)
    ax.set_ylim(0, 1.08); ax.set_ylabel("测试集准确率")
    ax.set_title("原版与修改版测试准确率对比")
    ax.grid(axis='y', alpha=.3); set_cn(ax)
    fig.tight_layout(); fig.savefig(f"{OUT}/bp5_accuracy_compare.png", dpi=140)
    plt.close(fig)

    # --- 混淆矩阵 ---
    ypred = imp.predict(X_test)
    cm = confusion_matrix(y_test, ypred)
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(cm, cmap='Blues')
    ax.set_xticks(range(10)); ax.set_yticks(range(10))
    ax.set_xlabel("预测类别"); ax.set_ylabel("真实类别")
    ax.set_title("修改版 BP 网络混淆矩阵（测试集）")
    for i in range(10):
        for j in range(10):
            if cm[i, j]:
                ax.text(j, i, str(cm[i, j]), ha='center', va='center',
                        color='white' if cm[i, j] > cm.max()/2 else 'black', fontsize=9)
    fig.colorbar(im, ax=ax); set_cn(ax)
    fig.tight_layout(); fig.savefig(f"{OUT}/bp6_confusion_matrix.png", dpi=140)
    plt.close(fig)

    # --- 错分样本 ---
    wrong = np.where(ypred != y_test)[0][:12]
    fig, axes = plt.subplots(3, 4, figsize=(9, 7))
    for ax, ix in zip(axes.flat, wrong):
        ax.imshow(X_test[ix].reshape(8, 8), cmap='gray_r')
        ax.set_title(f"真实 {y_test[ix]} / 预测 {ypred[ix]}", fontproperties=FP, fontsize=10)
        ax.axis('off')
    fig.suptitle("测试集错分样本示例", fontproperties=FP, fontsize=15)
    fig.tight_layout(); fig.savefig(f"{OUT}/bp7_misclassified.png", dpi=140)
    plt.close(fig)

    # --- 隐藏节点数敏感性 ---
    hidden_list = [8, 16, 32, 64, 128]
    accs_h = []
    for h in hidden_list:
        np.random.seed(42)
        m = NeuralNetworkImproved(64, h, 10, seed=42, l2=1e-4)
        m.train(X_train, y_train, epochs=120, lr=0.1, batch_size=32)
        accs_h.append(m.accuracy(m, X_test, y_test))
        print("hidden", h, "acc", accs_h[-1])
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(hidden_list, accs_h, marker='o', color='#1565c0', lw=2)
    ax.set_xlabel("隐藏层节点数"); ax.set_ylabel("测试集准确率")
    ax.set_title("敏感性分析：隐藏层节点数对准确率的影响")
    ax.grid(alpha=.3); set_cn(ax)
    fig.tight_layout(); fig.savefig(f"{OUT}/bp8_hidden_sensitivity.png", dpi=140)
    plt.close(fig)

    # --- 学习率敏感性 ---
    lr_list = [0.01, 0.03, 0.1, 0.3, 0.6]
    accs_lr, loss_lr = [], []
    for lr in lr_list:
        np.random.seed(42)
        m = NeuralNetworkImproved(64, 32, 10, seed=42, l2=1e-4)
        m.train(X_train, y_train, epochs=120, lr=lr, batch_size=32)
        accs_lr.append(m.accuracy(m, X_test, y_test))
        loss_lr.append(m.loss(X_test, y_test))
        print("lr", lr, "acc", accs_lr[-1])
    fig, ax1 = plt.subplots(figsize=(7, 4))
    ax1.plot([str(x) for x in lr_list], accs_lr, marker='o', color='#1565c0', label='测试准确率')
    ax1.set_xlabel("学习率"); ax1.set_ylabel("测试集准确率", color='#1565c0')
    ax1.set_title("敏感性分析：学习率对模型表现的影响")
    ax1.grid(alpha=.3); set_cn(ax1)
    fig.tight_layout(); fig.savefig(f"{OUT}/bp9_lr_sensitivity.png", dpi=140)
    plt.close(fig)

    print("\n===== 汇总 =====")
    print("原版准确率:", round(base_acc, 4))
    print("修改版准确率:", round(imp_acc, 4))
    print("隐藏节点数:", dict(zip(hidden_list, [round(a,4) for a in accs_h])))
    print("学习率:", dict(zip(lr_list, [round(a,4) for a in accs_lr])))


if __name__ == '__main__':
    main()
