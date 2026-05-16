import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
from django.conf import settings
from api.models import MarketHall
import pickle
import os
import json
from datetime import datetime, timedelta
from decimal import Decimal


class PricePredictor:
    """
    价格预测器，使用机器学习算法预测农产品价格
    """
    
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.is_trained = False
        self.model_path = os.path.join(settings.BASE_DIR, 'model.pkl')
        self.load_model()
    
    def prepare_data(self):
        """
        准备训练数据
        """
        # 从数据库获取数据
        records = MarketHall.objects.all().values(
            'release_time', 'category', 'addr', 'price', 'create_time', 'product'
        )
        
        if not records:
            raise ValueError("数据库中没有足够的数据进行训练")
        
        # 转换为DataFrame
        df = pd.DataFrame(list(records))
        
        # 先过滤空值和无效价格
        df = df[df['price'].notna() & (df['price'] > 0)]
        
        if len(df) < 10:
            raise ValueError("数据量太少，无法训练模型")
        
        # 数据预处理
        df['price'] = df['price'].astype(float)
        
        # 将日期转换为数字（天数）
        df['release_day'] = pd.to_datetime(df['release_time'], errors='coerce').map(
            lambda x: (x - datetime(2020, 1, 1)).days if pd.notna(x) else 0
        )
        
        # 使用LabelEncoder对分类变量进行编码
        categorical_columns = ['category', 'addr', 'product']
        self.label_encoders = {}  # 每次训练前重新初始化
        
        for col in categorical_columns:
            self.label_encoders[col] = LabelEncoder()
            df[col] = df[col].fillna('未知').astype(str)
            self.label_encoders[col].fit(df[col].unique())
            df[col + '_encoded'] = self.label_encoders[col].transform(df[col])
        
        # 选择特征列
        feature_columns = [
            'category_encoded', 'addr_encoded', 'product_encoded', 'release_day'
        ]
        
        X = df[feature_columns]
        y = df['price']
        
        # 删除价格为0或负数的异常值
        mask = y > 0
        X = X[mask]
        y = y[mask]
        
        return X, y
    
    def train(self):
        """
        训练模型
        """
        try:
            X, y = self.prepare_data()
            
            if len(X) < 10:
                raise ValueError("数据量太少，无法训练模型")
            
            # 分割训练集和测试集
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # 标准化特征
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # 训练模型
            self.model.fit(X_train_scaled, y_train)
            
            # 评估模型
            y_pred = self.model.predict(X_test_scaled)
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            print(f"模型训练完成 - MSE: {mse:.2f}, R²: {r2:.2f}")
            
            self.is_trained = True
            
            # 保存模型
            self.save_model()
            
            return {
                'mse': mse,
                'r2_score': r2,
                'train_samples': len(X_train),
                'test_samples': len(X_test)
            }
        except Exception as e:
            print(f"模型训练失败: {str(e)}")
            return {'error': str(e)}
    
    def predict(self, category, addr, product, days_ahead=0):
        """
        预测价格
        """
        if not self.is_trained:
            raise ValueError("模型尚未训练，请先调用train()方法")
        
        try:
            # 获取最新的release_day
            latest_day = (datetime.now() - datetime(2020, 1, 1)).days + days_ahead
            
            # 编码分类变量
            category_encoded = self.encode_category('category', category)
            addr_encoded = self.encode_category('addr', addr)
            product_encoded = self.encode_category('product', product)
            
            # 构造输入特征
            features = np.array([[category_encoded, addr_encoded, product_encoded, latest_day]])
            
            # 标准化特征
            features_scaled = self.scaler.transform(features)
            
            # 预测
            prediction = self.model.predict(features_scaled)[0]
            
            # 确保预测值为正数
            prediction = max(0.01, prediction)  # 保证最小价格为0.01
            
            return float(prediction)
        except Exception as e:
            print(f"预测失败: {str(e)}")
            # 如果预测失败，返回该类别历史平均价格
            return self.get_historical_average_price(category, product)
    
    def encode_category(self, col_name, value):
        """
        对分类变量进行编码
        """
        try:
            encoder = self.label_encoders[col_name]
            # 如果值不在训练集中，使用默认值（0）
            if value in encoder.classes_:
                return encoder.transform([value])[0]
            else:
                # 对于未见过的值，返回一个接近平均值的编码
                return 0
        except:
            return 0
    
    def get_historical_average_price(self, category, product):
        """
        获取历史平均价格作为备用
        """
        records = MarketHall.objects.filter(
            category=category, 
            product=product
        ).values_list('price', flat=True)
        
        if records:
            avg_price = sum([float(p) for p in records]) / len(records)
            return max(0.01, avg_price)  # 确保价格为正数
        else:
            # 如果找不到特定类别的数据，返回总体平均价格
            all_prices = MarketHall.objects.values_list('price', flat=True)
            if all_prices:
                avg_price = sum([float(p) for p in all_prices]) / len(all_prices)
                return max(0.01, avg_price)
            else:
                return 1.0  # 默认价格
    
    def save_model(self):
        """
        保存模型到文件
        """
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'is_trained': self.is_trained
        }
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self):
        """
        从文件加载模型
        """
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    model_data = pickle.load(f)
                
                self.model = model_data['model']
                self.scaler = model_data['scaler']
                self.label_encoders = model_data['label_encoders']
                self.is_trained = model_data['is_trained']
                
                print("模型已从文件加载")
            except Exception as e:
                print(f"加载模型失败: {str(e)}")
                self.is_trained = False
        else:
            print("模型文件不存在，需要重新训练")
            self.is_trained = False


# 创建全局预测器实例
predictor = PricePredictor()