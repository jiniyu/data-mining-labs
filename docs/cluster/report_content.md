## 一、实验目的

1. 掌握 K-means 与 K-means++ 两种划分式聚类的原理，理解初始中心点选择对聚类结果与收敛稳定性的影响。
2. 掌握层次聚类 AGNES（自底向上凝聚）与 DIANA（自顶向下分裂）的思想，理解 ward、complete、average、single 四种链接准则的差别。
3. 能够用轮廓系数（Silhouette Coefficient）和 SSE（簇内平方和）等内部指标评价无监督聚类结果，并用肘部法确定合理的簇数 k。
4. 熟练使用 scikit-learn 完成数据标准化、缺失值填充、文本 TF-IDF 向量化、PCA 降维与聚类可视化。
5. 在理解教材代码的基础上进行修改与增强，体会"无监督学习没有标准答案、评价口径决定结论"这一核心思想。

## 二、实验环境与数据

本实验在本地等价 Python 环境中复现天池 AI 实训平台「第六章 聚类分析」的 Notebook。环境为 Python 3.13、scikit-learn 1.9.1、pandas 3.0、numpy 2.5、matplotlib 3.x、seaborn，中文字体使用 Arial Unicode MS。所用数据集来自实验包，如表1所示。

表1 实验数据集及规模与用途

| 数据集 | 规模 | 在本实验中的用途 |
|---|---|---|
| kmeans.csv | 2000×8 | 客户分群（年龄、收入等），教材 K-means 案例 |
| kmeans++.csv | 8950×18 | 信用卡客户 17 维行为特征，K-means++ 案例 |
| 层次聚类data.csv | 3658×2 | 中文短文本（qid 编号 + text_a 正文），AGNES/DIANA 文本聚类 |
| THUCNews.zip | 约 1.5 GB | 6.3 新闻分类数据源，压缩包不完整且无配套代码，未能运行 |

说明：6.3「基于密度的聚类」目录仅提供一个 1.5 GB 的 THUCNews.zip，且该文件缺失压缩包中央目录（下载中断），同时目录内没有任何 ipynb 实验代码，因此本实验聚焦可完整复现的 6.1、6.2 两部分，并在心得体会中说明这一情况。

## 三、实验原理概述

### 3.1 划分式聚类：K-means 与 K-means++

K-means 以最小化簇内平方和（SSE）为目标，迭代执行"分配样本到最近质心—重算质心"两步。其缺陷是对初始中心敏感，随机初始化可能陷入局部最优。K-means++ 通过"距离越远被选为中心的概率越大"的方式初始化中心点，使初始中心尽可能分散，从而提升收敛稳定性与结果质量。

### 3.2 距离度量与标准化

K-means 使用欧氏距离，对量纲敏感，因此聚类前需用 StandardScaler 将各特征标准化为均值 0、方差 1。对于含缺失值的数据，先用 SimpleImputer 以均值填充，再标准化，避免 NA 传播。

### 3.3 层次聚类：AGNES 与 DIANA

层次聚类不需要预先指定簇数，通过逐步合并（AGNES，自底向上）或分裂（DIANA，自顶向下）构造一棵谱系树，再在合适高度切分得到簇。链接准则决定"簇间距离"的定义：ward 最小化合并后的方差增量，complete 取最远样本距离，average 取平均距离，single 取最近样本距离。

### 3.4 聚类效果评价

轮廓系数综合衡量样本与同簇的紧密度及与异簇的分离度，取值 [-1,1]，越大越好；SSE 随 k 增大单调下降，肘部法取下降趋缓的拐点作为合适 k。对于高维稀疏文本，先用 TF-IDF 向量化、PCA 降维，再聚类与可视化。

## 四、实验过程与结果

### 4.1 实验 6.1-A：K-means 客户分群

读取 kmeans.csv（2000 行，无缺失），剔除 ID 列后对 7 个特征标准化，执行 `KMeans(n_clusters=3, random_state=42)`。三个簇的样本数分别为 859、282、859，占比 42.95%、14.10%、42.95%。散点图与饼图如所示；各簇特征均值热力图如所示。

　　df = pd.read_csv(r"DataSet/kmeans.csv")
　　scaled_data = scaler.fit_transform(df.drop('ID', axis=1))
　　kmeans = KMeans(n_clusters=3, random_state=42)
　　df['Cluster'] = kmeans.fit(scaled_data).labels_

【IMG:fig01_kmeans_original.png】

图1 教材复现：年龄—收入散点与 K-means 三簇占比

【IMG:fig03_kmeans_heatmap.png】

图2 教材复现：各簇特征均值热力图（簇画像）

### 4.2 改进一：肘部法与轮廓系数选 k

教材直接固定 k=3。我补充了 k=2~8 的 SSE 与轮廓系数对比，结果如表2所示。SSE 随 k 增大单调下降，没有明显肘部；轮廓系数在 k=8 时最大（0.2870），k=3 为 0.2712，两者接近。这说明本数据集簇结构不强，k=3 是合理的业务化选择，但并非统计最优。

表2 K-means 不同 k 的 SSE 与轮廓系数

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| SSE | 10514 | 8632 | 7170 | 6403 | 5831 | 5370 | 4969 |
| 轮廓系数 | 0.2498 | 0.2712 | 0.2688 | 0.2542 | 0.2632 | 0.2653 | 0.2870 |

【IMG:fig04_kmeans_k_selection.png】

图3 改进：SSE 肘部法与轮廓系数随 k 变化对照

### 4.3 改进二：初始化策略对比

对 random 与 k-means++ 两种初始化各运行 10 次（k=3）。random 的 SSE 均值 8741.28、标准差 168.45；k-means++ 的 SSE 均值 8699.39、标准差 79.37。k-means++ 不仅平均 SSE 更低，波动也显著更小，验证了"分散初始化"能稳定收敛到更优解。

### 4.4 实验 6.1-B：K-means++ 信用卡客户分群

读取 kmeans++.csv（8950 行、18 列），对 17 个行为特征先均值填充 314 个缺失值，再标准化，执行 `KMeans(n_clusters=4, init='k-means++', max_iter=300, n_init=10, random_state=0)`。四簇样本数 3366、1198、409、3977，占比 37.61%、13.39%、4.57%、44.44%。标准化空间中质心分布与簇画像如所示。

　　features = ['BALANCE', 'BALANCE_FREQUENCY', 'PURCHASES', ...]
　　data[features] = SimpleImputer(strategy='mean').fit_transform(data[features])
　　data_scaled = StandardScaler().fit_transform(data[features])
　　data['cluster'] = KMeans(n_clusters=4, init='k-means++',
　　　　　　　　　　　　　max_iter=300, n_init=10, random_state=0).fit_predict(data_scaled)

【IMG:fig05_kmeanspp_original.png】

图4 教材复现：K-means++ 客户分群占比与特征相关性热力图

【IMG:fig06_kmeanspp_profile.png】

图5 改进：四个客户簇的关键特征画像（标准化均值热力图）

【IMG:fig07_kmeanspp_k_select.png】

图6 改进：K-means++ 轮廓系数随 k 变化（k=3 最优，教材固定 k=4）

从簇画像看：簇2 的购买额（+3.13）、信用额度（+1.43）、还款额（+1.92）显著偏高，是高价值活跃客户；簇1 的余额（+1.46）与预借现金（+1.69）高但购买频率低（-0.50），是"高余额低消费"型；簇3 各项多为负值，是低活跃客户。轮廓系数在 k=3 时最高（0.2506），k=4 为 0.1976，提示教材固定 k=4 可能偏多。

### 4.5 实验 6.2：AGNES 与 DIANA 文本聚类

读取层次聚类data.csv（3658 条中文短文本，qid 为文档编号而非类别标签），用 TfidfVectorizer（max_features=1000，去英文停用词）得到 3658×1000 的稀疏矩阵。分别用 ward 链接的 AGNES 与 complete 链接的 DIANA 聚为 3 簇，再 PCA 降维可视化，如所示。

　　vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
　　X = vectorizer.fit_transform(data['text_a'])
　　agnes = AgglomerativeClustering(n_clusters=3).fit_predict(X.toarray())
　　diana = AgglomerativeClustering(n_clusters=3, linkage='complete',
　　　　　　　　　　　　　　　　　metric='euclidean').fit_predict(X.toarray())

【IMG:fig08_hier_original.png】

图7 教材复现：AGNES 与 DIANA 在 PCA 二维空间的聚类结果

AGNES 三簇样本数为 3480、160、18，DIANA 分布类似，均呈"一大两小"的极端不均衡。这说明 k=3 的设定与文本数据的自然结构并不匹配——三条簇的解释是：绝大多数新闻文本在 TF-IDF 空间里彼此差异不大，只有少数文本因特殊词汇被单独分出。AGNES 轮廓系数 0.4456，DIANA 为 0.4871。

【IMG:fig09_hier_linkage_compare.png】

图8 改进：四种链接准则的轮廓系数对比（complete 最优）

【IMG:fig10_hier_dendrogram.png】

图9 改进：Ward 层次聚类谱系图（抽样 60 条文本，红线为三簇切分位置）

【IMG:fig11_topic_words.png】

图10 改进：AGNES 三簇的 TF-IDF 高频主题词对比

我补充了四项改进：其一，对比 ward/complete/average/single 四种链接，complete 最优（0.4871），single 最差（0.4378）；其二，绘制谱系图直观展示合并过程与切分位置；其三，因数据无外部真值标签，改用 5 次 80% 抽样的轮廓系数波动来评估稳定性，ward 均值 0.4435（标准差 0.0059）、complete 均值 0.4749（标准差 0.0107）；其四，提取各簇高频主题词，发现簇0 多为"演员/歌手/大学"等人物百科类文本，簇1 集中于"教授/博士/中共党员"等学者简介，簇2 仅 18 条且以 HTML 实体（amp/quot）为主，属于噪声簇。

## 五、代码修改与我的理解

在理解教材代码的基础上，我做了以下修改与增强，如表3所示。

表3 代码修改与我的理解对照

| 实验点 | 教材写法 | 我的修改 / 增强 | 理解与理由 |
|---|---|---|---|
| k 值确定 | 直接固定 k=3 / k=4 | 用 SSE 肘部法 + 轮廓系数扫描 k=2~8 | 无监督学习无标准答案，应让数据说话，避免"拍脑袋定 k" |
| 初始化策略 | 只用默认或 k-means++ | 对比 random 与 k-means++ 各 10 次的 SSE 分布 | 验证分散初始化对收敛稳定性的量化收益 |
| 结果评价 | 仅打印数量与占比 | 引入轮廓系数、抽样稳定性检验 | 数量占比只描述结果，轮廓系数才能评价质量 |
| 特征解读 | 只画相关性热力图 | 增加标准化簇画像热力图、高频主题词 | 把"分成了几类"推进到"每类是什么业务含义" |
| 层次链接 | ward 与 complete 各跑一次 | 补全 average/single 对比并画谱系图 | 链接准则决定簇形状，谱系图能直观解释切分 |
| 评估口径 | 教材未做外部校验 | 识别 qid 是编号而非标签，放弃 ARI/NMI，改内部指标 | 用错真值会得出"ARI=0"的荒谬结论，口径比算法更关键 |
| 字体兼容 | 平台相关字体列表 | 显式加载 Arial Unicode MS 字体文件 | 保证图表中文不出现方块乱码，可移植可复现 |
| 6.3 数据集 | 提供 1.5GB THUCNews.zip | 检查发现压缩包损坏、无代码，报告中如实说明 | 实验应诚实报告不可复现项，不虚构结果 |

补充说明：教材 6.2 代码使用 `affinity='euclidean'` 参数，在 scikit-learn 1.9 中已移除，需改为 `metric='euclidean'` 才能运行。我在复现时做了这一兼容性修正，并在实验中保持 ward 与 complete 两种设置的本来含义。

## 六、实验截图

【IMG:fig02_kmeans_scaled_centers.png】

图11 运行环境：K-means 客户分群、标准化质心与簇画像热力图

【IMG:fig01_kmeans_original.png】

图12 运行环境：k 值选择（肘部法 / 轮廓系数）与初始化策略对比

【IMG:fig05_kmeanspp_original.png】

图13 运行环境：K-means++ 信用卡客户分群与关键特征画像

【IMG:fig10_hier_dendrogram.png】

图14 运行环境：层次聚类 AGNES / DIANA、链接对比与谱系图

## 七、心得体会

本次实验让我对聚类分析有了从"会调包"到"懂评价"的认识。教材代码很短，几十行就能跑出簇，但真正决定实验质量的不是调用哪个 API，而是三个前置判断：数据要不要标准化、k 该取几、用什么指标评价。

最深的体会来自 k 值的选择。教材把 k 固定为 3 或 4，我一开始以为这是权威设定；当我把 k=2~8 的 SSE 与轮廓系数都算出来，才发现 k=3 的轮廓系数（0.2712）与 k=8（0.2870）差距并不大，信用卡数据在 k=3 时反而比 k=4 更高。这让我意识到，聚类结果没有"标准答案"，教材的 k 更多是教学上的简化，真实分析必须结合业务可解释性与内部指标共同定夺。

第二个体会是"评价口径比算法更重要"。6.2 的数据里有 qid 列，我起初想当然地把它当类别标签，算出 ARI 接近 0，差点得出"聚类完全失败"的结论；仔细核对才发现 qid 只是文档编号，每条都不同，用它做外部校验本身就是错的。改用轮廓系数和抽样稳定性后，才得到有意义的评价。这个教训让我格外警惕：无监督学习中，先确认手里到底有没有真值，再选指标。

第三，初始化策略的对比很直观。random 初始化 10 次的 SSE 标准差是 168.45，k-means++ 只有 79.37，差距近一半。这解释了为什么 K-means++ 能成为默认初始化方法——它不是让每次结果都更好，而是让结果更稳定、更少掉进坏局部最优。

最后，6.3 的实验没能完成：提供的 THUCNews.zip 有 1.5 GB 但压缩包损坏、缺少中央目录，且目录里没有任何 ipynb 代码。我没有编造结果，而是在报告里如实说明并聚焦前两个可完整复现的实验。这种"诚实报告边界"的态度，我觉得比强行拼出一个好看的结论更重要。总的来说，聚类不是把数据分成几堆就结束，而是要用合适的距离、合适的 k、合适的指标，讲清楚每一堆到底意味着什么。
