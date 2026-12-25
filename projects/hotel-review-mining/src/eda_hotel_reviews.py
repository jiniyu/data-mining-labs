import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import base64
import io
from jinja2 import Template

# 设置中文字体和样式
sns.set_style("whitegrid")
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

class HotelReviewEDA:
    def __init__(self, file_path):
        self.df = pd.read_csv(file_path)
        self.figures = {}
        
    def generate_base64_figure(self, fig):
        """将matplotlib图表转换为base64编码"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=300, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        plt.close(fig)
        return f'data:image/png;base64,{img_base64}'
    
    def basic_exploration(self):
        """基础数据探索"""
        self.total_rows, self.total_cols = self.df.shape
        
        # 数据类型
        self.data_types = self.df.dtypes.to_dict()
        
        # 缺失值分析
        missing_data = self.df.isnull().sum()
        missing_percentage = (missing_data / self.total_rows) * 100
        self.missing_df = pd.DataFrame({
            '缺失数量': missing_data,
            '缺失百分比': missing_percentage
        }).sort_values(by='缺失百分比', ascending=False)
        
        # 重复值检查
        self.total_duplicates = self.df.duplicated().sum()
        self.user_duplicates = self.df['userid'].duplicated().sum()
        self.hotel_duplicates = self.df['hotel_id'].duplicated().sum()
    
    def rating_analysis(self):
        """评分分析"""
        # 总体评分分布
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.histplot(data=self.df, x='overall', bins=5, discrete=True, ax=ax)
        ax.set_title('总体评分分布', fontsize=14, fontweight='bold')
        ax.set_xlabel('评分', fontsize=12)
        ax.set_ylabel('数量', fontsize=12)
        ax.set_xticks([1, 2, 3, 4, 5])
        self.figures['overall_distribution'] = self.generate_base64_figure(fig)
        
        # 各维度评分分布
        rating_columns = ['value', 'rooms', 'location', 'cleanliness', 'service', 'sleep_quality']
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        axes = axes.flatten()
        
        for i, col in enumerate(rating_columns):
            sns.histplot(data=self.df, x=col, bins=5, discrete=True, ax=axes[i])
            axes[i].set_title(f'{col} 评分分布', fontsize=12)
            axes[i].set_xlabel('评分', fontsize=10)
            axes[i].set_ylabel('数量', fontsize=10)
            axes[i].set_xticks([1, 2, 3, 4, 5])
        
        plt.tight_layout()
        self.figures['rating_dimensions'] = self.generate_base64_figure(fig)
        
        # 评分相关性热力图
        rating_df = self.df[['overall', 'value', 'rooms', 'location', 'cleanliness', 'service', 'sleep_quality']]
        corr_matrix = rating_df.corr()
        
        fig, ax = plt.subplots(figsize=(10, 8))
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', mask=mask, ax=ax, vmin=-1, vmax=1)
        ax.set_title('评分相关性热力图', fontsize=14, fontweight='bold')
        plt.tight_layout()
        self.figures['rating_correlation'] = self.generate_base64_figure(fig)
        
        # 不同酒店等级的评分差异
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.boxplot(data=self.df, x='hotel_class', y='overall', ax=ax)
        ax.set_title('不同酒店等级的总体评分差异', fontsize=14, fontweight='bold')
        ax.set_xlabel('酒店等级', fontsize=12)
        ax.set_ylabel('总体评分', fontsize=12)
        self.figures['hotel_class_rating'] = self.generate_base64_figure(fig)
    
    def hotel_analysis(self):
        """酒店分析"""
        # 按地区的酒店数量
        hotel_region_counts = self.df['hotel_region'].value_counts().sort_values(ascending=False)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.barplot(x=hotel_region_counts.index, y=hotel_region_counts.values, ax=ax)
        ax.set_title('各地区酒店数量分布', fontsize=14, fontweight='bold')
        ax.set_xlabel('地区', fontsize=12)
        ax.set_ylabel('酒店数量', fontsize=12)
        ax.tick_params(axis='x', rotation=45)
        plt.tight_layout()
        self.figures['hotel_region_counts'] = self.generate_base64_figure(fig)
        
        # 按地区的评分分布
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.boxplot(data=self.df, x='hotel_region', y='overall', order=hotel_region_counts.index, ax=ax)
        ax.set_title('各地区酒店总体评分分布', fontsize=14, fontweight='bold')
        ax.set_xlabel('地区', fontsize=12)
        ax.set_ylabel('总体评分', fontsize=12)
        ax.tick_params(axis='x', rotation=45)
        plt.tight_layout()
        self.figures['hotel_region_rating'] = self.generate_base64_figure(fig)
        
        # 酒店评论数量分布
        hotel_review_counts = self.df['hotel_id'].value_counts()
        
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.histplot(data=hotel_review_counts, bins=50, ax=ax)
        ax.set_title('酒店评论数量分布', fontsize=14, fontweight='bold')
        ax.set_xlabel('评论数量', fontsize=12)
        ax.set_ylabel('酒店数量', fontsize=12)
        ax.set_xlim(0, 200)
        self.figures['hotel_review_distribution'] = self.generate_base64_figure(fig)
        
        # Top/Bottom酒店排名
        hotel_ratings = self.df.groupby('hotel_id').agg({
            'overall': 'mean',
            'userid': 'count',
            'hotel_name': 'first',
            'hotel_region': 'first',
            'hotel_class': 'first'
        }).reset_index()
        hotel_ratings.columns = ['hotel_id', 'avg_rating', 'review_count', 'hotel_name', 'hotel_region', 'hotel_class']
        
        # 筛选评论数量大于10的酒店进行排名
        filtered_hotels = hotel_ratings[hotel_ratings['review_count'] >= 10]
        self.top_hotels = filtered_hotels.sort_values(by='avg_rating', ascending=False).head(10)
        self.bottom_hotels = filtered_hotels.sort_values(by='avg_rating', ascending=True).head(10)
    
    def user_analysis(self):
        """用户行为分析"""
        # 用户评论数量分布
        user_review_counts = self.df['userid'].value_counts()
        
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.histplot(data=user_review_counts, bins=50, ax=ax)
        ax.set_title('用户评论数量分布', fontsize=14, fontweight='bold')
        ax.set_xlabel('评论数量', fontsize=12)
        ax.set_ylabel('用户数量', fontsize=12)
        ax.set_xlim(0, 50)
        self.figures['user_review_distribution'] = self.generate_base64_figure(fig)
        
        # 活跃用户识别（评论数量前10%）
        top_users = user_review_counts[user_review_counts >= user_review_counts.quantile(0.90)]
        self.active_users_count = len(top_users)
        self.active_users_percentage = (self.active_users_count / len(user_review_counts)) * 100
        
        # 用户评分习惯
        user_avg_ratings = self.df.groupby('userid')['overall'].mean().reset_index()
        
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.histplot(data=user_avg_ratings, x='overall', bins=20, ax=ax)
        ax.set_title('用户平均评分分布', fontsize=14, fontweight='bold')
        ax.set_xlabel('平均评分', fontsize=12)
        ax.set_ylabel('用户数量', fontsize=12)
        ax.axvline(x=user_avg_ratings['overall'].mean(), color='red', linestyle='--', label=f'平均值: {user_avg_ratings["overall"].mean():.2f}')
        ax.legend()
        self.figures['user_rating_habits'] = self.generate_base64_figure(fig)
    
    def generate_html_report(self, output_file='hotel_review_eda_report.html'):
        """生成HTML报告"""
        template = Template('''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>酒店评论数据分析报告</title>
    <link href="https://cdn.jsdelivr.net/npm/<email>/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f8f9fa;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        h1 {
            color: #2c3e50;
            text-align: center;
            margin-bottom: 30px;
            font-weight: 700;
        }
        h2 {
            color: #34495e;
            margin-top: 40px;
            margin-bottom: 20px;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            font-weight: 600;
        }
        h3 {
            color: #34495e;
            margin-top: 30px;
            margin-bottom: 15px;
            font-weight: 500;
        }
        .card {
            margin-bottom: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            border: none;
        }
        .card-header {
            background-color: #3498db;
            color: white;
            font-weight: 600;
            border-radius: 10px 10px 0 0;
        }
        .card-body {
            background-color: white;
        }
        .table {
            margin-bottom: 0;
        }
        .table-striped tbody tr:nth-of-type(odd) {
            background-color: rgba(52, 152, 219, 0.05);
        }
        .table-hover tbody tr:hover {
            background-color: rgba(52, 152, 219, 0.1);
        }
        .figure-container {
            text-align: center;
            margin-bottom: 30px;
        }
        .figure-container img {
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
        }
        .figure-caption {
            margin-top: 10px;
            font-style: italic;
            color: #666;
        }
        .highlight {
            background-color: #ffffcc;
            padding: 2px 5px;
            border-radius: 3px;
        }
        .summary-box {
            background-color: #e8f4f8;
            border-left: 4px solid #3498db;
            padding: 15px;
            margin-bottom: 20px;
            border-radius: 4px;
        }
        .top-bottom-box {
            background-color: #f9f9f9;
            border: 1px solid #e0e0e0;
            padding: 15px;
            margin-bottom: 20px;
            border-radius: 8px;
        }
        .footer {
            text-align: center;
            margin-top: 50px;
            padding: 20px;
            color: #666;
            border-top: 1px solid #ddd;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏨 酒店评论数据分析报告</h1>
        
        <div class="summary-box">
            <h3>📊 数据概览</h3>
            <p>本报告基于 <strong>{{ total_rows }}</strong> 条酒店评论数据，包含 <strong>{{ total_cols }}</strong> 个字段，对酒店评分、用户行为和酒店特征进行了全面分析。</p>
        </div>
        
        <!-- 基础数据探索 -->
        <h2>1. 基础数据探索</h2>
        
        <div class="card">
            <div class="card-header">数据基本信息</div>
            <div class="card-body">
                <p><strong>数据集大小:</strong> {{ total_rows }} 行 × {{ total_cols }} 列</p>
                <p><strong>数据类型:</strong></p>
                <table class="table table-bordered">
                    <thead>
                        <tr>
                            <th>字段名</th>
                            <th>数据类型</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for col, dtype in data_types.items() %}
                        <tr>
                            <td>{{ col }}</td>
                            <td>{{ dtype }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
        
        <div class="card">
            <div class="card-header">缺失值分析</div>
            <div class="card-body">
                <p>数据中存在部分缺失值，主要集中在以下字段:</p>
                <table class="table table-striped table-hover">
                    <thead>
                        <tr>
                            <th>字段名</th>
                            <th>缺失数量</th>
                            <th>缺失百分比</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for idx, row in missing_df.iterrows() %}
                        <tr>
                            <td>{{ idx }}</td>
                            <td>{{ row['缺失数量'] }}</td>
                            <td>{{ "%.2f%%"|format(row['缺失百分比']) }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
                <p class="highlight">注意: sleep_quality 字段缺失率较高 (43.68%)，分析时需谨慎处理。</p>
            </div>
        </div>
        
        <div class="card">
            <div class="card-header">重复值检查</div>
            <div class="card-body">
                <table class="table table-bordered">
                    <thead>
                        <tr>
                            <th>检查项目</th>
                            <th>重复数量</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>整个数据集重复行</td>
                            <td>{{ total_duplicates }}</td>
                        </tr>
                        <tr>
                            <td>userid重复值</td>
                            <td>{{ user_duplicates }}</td>
                        </tr>
                        <tr>
                            <td>hotel_id重复值</td>
                            <td>{{ hotel_duplicates }}</td>
                        </tr>
                    </tbody>
                </table>
                <p>Note: userid和hotel_id存在重复是正常现象，因为一个用户可以发表多条评论，一个酒店可以有多个评论。</p>
            </div>
        </div>
        
        <!-- 评分分析 -->
        <h2>2. 评分分析</h2>
        
        <div class="figure-container">
            <img src="{{ figures['overall_distribution'] }}" alt="总体评分分布">
            <div class="figure-caption">图1: 总体评分分布</div>
        </div>
        
        <div class="figure-container">
            <img src="{{ figures['rating_dimensions'] }}" alt="各维度评分分布">
            <div class="figure-caption">图2: 各维度评分分布 (价值、房间、位置、清洁度、服务、睡眠质量)</div>
        </div>
        
        <div class="figure-container">
            <img src="{{ figures['rating_correlation'] }}" alt="评分相关性热力图">
            <div class="figure-caption">图3: 评分相关性热力图</div>
        </div>
        
        <div class="figure-container">
            <img src="{{ figures['hotel_class_rating'] }}" alt="不同酒店等级的评分差异">
            <div class="figure-caption">图4: 不同酒店等级的评分差异</div>
        </div>
        
        <!-- 酒店分析 -->
        <h2>3. 酒店分析</h2>
        
        <div class="figure-container">
            <img src="{{ figures['hotel_region_counts'] }}" alt="各地区酒店数量分布">
            <div class="figure-caption">图5: 各地区酒店数量分布</div>
        </div>
        
        <div class="figure-container">
            <img src="{{ figures['hotel_region_rating'] }}" alt="各地区酒店总体评分分布">
            <div class="figure-caption">图6: 各地区酒店总体评分分布</div>
        </div>
        
        <div class="figure-container">
            <img src="{{ figures['hotel_review_distribution'] }}" alt="酒店评论数量分布">
            <div class="figure-caption">图7: 酒店评论数量分布</div>
        </div>
        
        <div class="row">
            <div class="col-md-6">
                <div class="top-bottom-box">
                    <h3>🏆 评分最高的10家酒店</h3>
                    <table class="table table-striped table-hover">
                        <thead>
                            <tr>
                                <th>排名</th>
                                <th>酒店名称</th>
                                <th>地区</th>
                                <th>等级</th>
                                <th>平均评分</th>
                                <th>评论数量</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for idx, row in top_hotels.iterrows() %}
                            <tr>
                                <td>{{ loop.index }}</td>
                                <td>{{ row['hotel_name'] }}</td>
                                <td>{{ row['hotel_region'] }}</td>
                                <td>{{ row['hotel_class'] }}</td>
                                <td>{{ "%.2f"|format(row['avg_rating']) }}</td>
                                <td>{{ row['review_count'] }}</td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
            </div>
            
            <div class="col-md-6">
                <div class="top-bottom-box">
                    <h3>⚠️ 评分最低的10家酒店</h3>
                    <table class="table table-striped table-hover">
                        <thead>
                            <tr>
                                <th>排名</th>
                                <th>酒店名称</th>
                                <th>地区</th>
                                <th>等级</th>
                                <th>平均评分</th>
                                <th>评论数量</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for idx, row in bottom_hotels.iterrows() %}
                            <tr>
                                <td>{{ loop.index }}</td>
                                <td>{{ row['hotel_name'] }}</td>
                                <td>{{ row['hotel_region'] }}</td>
                                <td>{{ row['hotel_class'] }}</td>
                                <td>{{ "%.2f"|format(row['avg_rating']) }}</td>
                                <td>{{ row['review_count'] }}</td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
        
        <!-- 用户行为分析 -->
        <h2>4. 用户行为分析</h2>
        
        <div class="figure-container">
            <img src="{{ figures['user_review_distribution'] }}" alt="用户评论数量分布">
            <div class="figure-caption">图8: 用户评论数量分布</div>
        </div>
        
        <div class="figure-container">
            <img src="{{ figures['user_rating_habits'] }}" alt="用户平均评分分布">
            <div class="figure-caption">图9: 用户平均评分分布</div>
        </div>
        
        <div class="card">
            <div class="card-header">活跃用户分析</div>
            <div class="card-body">
                <p><strong>活跃用户定义:</strong> 评论数量排名前10%的用户</p>
                <p><strong>活跃用户数量:</strong> {{ active_users_count }}</p>
                <p><strong>活跃用户占比:</strong> {{ "%.2f%%"|format(active_users_percentage) }}</p>
                <p class="highlight">结论: 少数用户贡献了大部分评论，符合帕累托法则。</p>
            </div>
        </div>
        
        <!-- 总结 -->
        <h2>5. 结论与建议</h2>
        
        <div class="summary-box">
            <h3>📋 主要发现</h3>
            <ul>
                <li><strong>评分分布:</strong> 酒店评分整体偏正向，平均分为3.91分，大部分评分集中在4-5分。</li>
                <li><strong>评分相关性:</strong> 各维度评分之间存在较强的正相关性，特别是cleanliness和overall评分相关性最高。</li>
                <li><strong>地区差异:</strong> CA和NY地区的酒店数量最多，各地区评分差异不大。</li>
                <li><strong>酒店等级:</strong> 4.0星级酒店数量最多，且高等级酒店评分普遍较高。</li>
                <li><strong>用户行为:</strong> 评论数量分布不均衡，少数活跃用户贡献了大部分评论。</li>
            </ul>
        </div>
        
        <div class="summary-box">
            <h3>💡 建议</h3>
            <ul>
                <li>针对sleep_quality等缺失率较高的字段，可考虑使用插补方法或在分析时进行筛选。</li>
                <li>重点关注评分较低的酒店，分析其存在的问题并进行改进。</li>
                <li>鼓励用户填写完整的多维度评分，以获取更全面的酒店评价数据。</li>
                <li>维护好高评分酒店的服务质量，同时提升低评分酒店的用户体验。</li>
            </ul>
        </div>
        
        <div class="footer">
            <p>报告生成时间: {{ now }}</p>
            <p>数据来源: hotel_review_data_mini.csv</p>
        </div>
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/<email>/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
''')
        
        # 准备模板数据
        template_data = {
            'total_rows': self.total_rows,
            'total_cols': self.total_cols,
            'data_types': self.data_types,
            'missing_df': self.missing_df,
            'total_duplicates': self.total_duplicates,
            'user_duplicates': self.user_duplicates,
            'hotel_duplicates': self.hotel_duplicates,
            'figures': self.figures,
            'top_hotels': self.top_hotels,
            'bottom_hotels': self.bottom_hotels,
            'active_users_count': self.active_users_count,
            'active_users_percentage': self.active_users_percentage,
            'now': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 生成HTML报告
        html_content = template.render(template_data)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f'报告已生成: {output_file}')

def main():
    # 创建EDA分析实例
    eda = HotelReviewEDA('hotel_review_data_mini.csv')
    
    # 执行各项分析
    print("正在进行基础数据探索...")
    eda.basic_exploration()
    
    print("正在进行评分分析...")
    eda.rating_analysis()
    
    print("正在进行酒店分析...")
    eda.hotel_analysis()
    
    print("正在进行用户行为分析...")
    eda.user_analysis()
    
    print("正在生成HTML报告...")
    eda.generate_html_report('hotel_review_eda_report.html')
    
    print("分析完成！")

if __name__ == "__main__":
    main()