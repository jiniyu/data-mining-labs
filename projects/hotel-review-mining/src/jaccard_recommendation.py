import pandas as pd
import numpy as np
from collections import defaultdict

class JaccardRecommender:
    def __init__(self, file_path):
        self.df = pd.read_csv(file_path)
        self.user_hotel_sets = {}
        self.user_hotel_ratings = {}
    
    def build_user_hotel_sets(self, rating_threshold=4.0):
        """构建每个用户的好评酒店集合"""
        print("正在构建用户好评酒店集合...")
        
        # 筛选评分>=threshold的数据
        high_rated = self.df[self.df['overall'] >= rating_threshold].copy()
        
        # 为每个用户构建好评酒店集合
        for user_id in high_rated['userid'].unique():
            user_data = high_rated[high_rated['userid'] == user_id]
            hotel_set = set(user_data['hotel_name'].unique())
            self.user_hotel_sets[user_id] = hotel_set
            
            # 存储用户对酒店的评分
            self.user_hotel_ratings[user_id] = dict(zip(user_data['hotel_name'], user_data['overall']))
        
        print(f"共构建了 {len(self.user_hotel_sets)} 个用户的好评酒店集合")
        return self.user_hotel_sets
    
    def calculate_jaccard_similarity(self, user1, user2):
        """计算两个用户之间的 Jaccard 相似度"""
        if user1 not in self.user_hotel_sets or user2 not in self.user_hotel_sets:
            return 0.0
        
        set1 = self.user_hotel_sets[user1]
        set2 = self.user_hotel_sets[user2]
        
        # 计算交集和并集
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        # Jaccard 相似度 = |A ∩ B| / |A ∪ B|
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def find_similar_users(self, target_user, top_n=5):
        """为目标用户找到最相似的 Top N 用户"""
        if target_user not in self.user_hotel_sets:
            print(f"警告: 用户 {target_user} 不在数据集中")
            return []
        
        print(f"\n正在为用户 {target_user} 寻找最相似的 {top_n} 个用户...")
        
        similarities = []
        for user_id in self.user_hotel_sets:
            if user_id == target_user:
                continue
            
            similarity = self.calculate_jaccard_similarity(target_user, user_id)
            similarities.append((user_id, similarity))
        
        # 按相似度降序排序
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # 返回 Top N 相似用户
        top_similar_users = similarities[:top_n]
        
        print(f"找到 {len(top_similar_users)} 个相似用户:")
        for idx, (user_id, sim) in enumerate(top_similar_users, 1):
            print(f"  {idx}. 用户 {user_id}: 相似度 = {sim:.4f}")
        
        return top_similar_users
    
    def recommend_hotels(self, target_user, top_n=5, recommend_n=10):
        """为目标用户推荐酒店"""
        if target_user not in self.user_hotel_sets:
            print(f"警告: 用户 {target_user} 不在数据集中")
            return []
        
        print(f"\n正在为用户 {target_user} 推荐酒店...")
        
        # 获取目标用户已经好评过的酒店
        target_user_hotels = self.user_hotel_sets[target_user]
        print(f"目标用户已好评过的酒店数量: {len(target_user_hotels)}")
        
        # 找到 Top N 相似用户
        similar_users = self.find_similar_users(target_user, top_n)
        
        if not similar_users:
            print("未找到相似用户，无法生成推荐")
            return []
        
        # 收集相似用户喜欢但目标用户没住过的酒店
        recommended_hotels = defaultdict(float)
        
        for similar_user_id, similarity in similar_users:
            similar_user_hotels = self.user_hotel_sets[similar_user_id]
            
            # 找出相似用户喜欢但目标用户没住过的酒店
            new_hotels = similar_user_hotels - target_user_hotels
            
            for hotel in new_hotels:
                # 使用相似度作为权重
                recommended_hotels[hotel] += similarity
        
        # 按权重降序排序
        sorted_recommendations = sorted(recommended_hotels.items(), key=lambda x: x[1], reverse=True)
        
        # 获取推荐酒店的评分信息
        final_recommendations = []
        for hotel, weight in sorted_recommendations[:recommend_n]:
            # 计算该酒店在相似用户中的平均评分
            ratings = []
            for similar_user_id, _ in similar_users:
                if hotel in self.user_hotel_ratings[similar_user_id]:
                    ratings.append(self.user_hotel_ratings[similar_user_id][hotel])
            
            avg_rating = np.mean(ratings) if ratings else 0.0
            final_recommendations.append({
                'hotel_name': hotel,
                'weight': weight,
                'avg_rating': avg_rating,
                'rating_count': len(ratings)
            })
        
        return final_recommendations
    
    def generate_recommendation_report(self, target_user, top_n=5, recommend_n=10):
        """生成推荐报告"""
        print("\n" + "="*80)
        print(f"基于 Jaccard 相似度的酒店推荐报告")
        print("="*80)
        
        # 构建用户酒店集合
        self.build_user_hotel_sets(rating_threshold=4.0)
        
        # 生成推荐
        recommendations = self.recommend_hotels(target_user, top_n, recommend_n)
        
        if not recommendations:
            print("未能生成推荐")
            return
        
        print("\n" + "-"*80)
        print(f"推荐结果 (Top {len(recommendations)} 酒店推荐)")
        print("-"*80)
        
        for idx, rec in enumerate(recommendations, 1):
            print(f"\n{idx}. {rec['hotel_name']}")
            print(f"   推荐权重: {rec['weight']:.4f}")
            print(f"   相似用户平均评分: {rec['avg_rating']:.2f}")
            print(f"   评分来源用户数: {rec['rating_count']}")
        
        print("\n" + "="*80)
        print("推荐完成！")
        print("="*80)
        
        return recommendations
    
    def get_user_statistics(self, user_id):
        """获取用户统计信息"""
        if user_id not in self.user_hotel_sets:
            return None
        
        user_data = self.df[self.df['userid'] == user_id]
        
        stats = {
            'user_id': user_id,
            'total_reviews': len(user_data),
            'high_rated_hotels': len(self.user_hotel_sets[user_id]),
            'avg_rating': user_data['overall'].mean(),
            'reviewed_regions': user_data['hotel_region'].unique().tolist(),
            'reviewed_hotel_classes': user_data['hotel_class'].unique().tolist()
        }
        
        return stats

def main():
    # 创建推荐系统实例
    recommender = JaccardRecommender('hotel_review_data_mini.csv')
    
    # 选择一个有足够评论的用户作为示例
    print("正在查找合适的示例用户...")
    
    # 构建用户酒店集合
    recommender.build_user_hotel_sets(rating_threshold=4.0)
    
    # 找一个有较多好评酒店的用户作为示例
    user_with_most_reviews = max(recommender.user_hotel_sets.items(), 
                                 key=lambda x: len(x[1]))
    target_user = user_with_most_reviews[0]
    
    print(f"\n选择用户 {target_user} 作为示例用户")
    print(f"该用户的好评酒店数量: {len(user_with_most_reviews[1])}")
    
    # 显示用户统计信息
    user_stats = recommender.get_user_statistics(target_user)
    if user_stats:
        print(f"\n用户统计信息:")
        print(f"  总评论数: {user_stats['total_reviews']}")
        print(f"  好评酒店数: {user_stats['high_rated_hotels']}")
        print(f"  平均评分: {user_stats['avg_rating']:.2f}")
        print(f"  评论地区: {', '.join(user_stats['reviewed_regions'])}")
        print(f"  评论酒店等级: {', '.join(map(str, user_stats['reviewed_hotel_classes']))}")
    
    # 生成推荐
    recommendations = recommender.generate_recommendation_report(
        target_user=target_user,
        top_n=5,
        recommend_n=10
    )
    
    # 保存推荐结果到CSV
    if recommendations:
        rec_df = pd.DataFrame(recommendations)
        rec_df['target_user'] = target_user
        rec_df = rec_df[['target_user', 'hotel_name', 'weight', 'avg_rating', 'rating_count']]
        output_file = 'jaccard_recommendations.csv'
        rec_df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"\n推荐结果已保存到: {output_file}")

if __name__ == "__main__":
    main()
