from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
import pandas as pd
from typing import Tuple, List
import joblib
import os
from pathlib import Path

def custom_tokenizer(text):
    """替代原来的 lambda x: x.split()"""
    return text.split()

class FeatureEngineer:
    def __init__(self, max_features: int = 1000, model_dir: str = "models"):
        self.tfidf = TfidfVectorizer(
            tokenizer=custom_tokenizer,  # 使用模块级函数
            max_features=max_features
        )
        self.min_max_scaler = {}
        self.model_dir = Path(model_dir)
        self.model_path = self.model_dir / "tfidf_model.joblib"
        self.model_dir.mkdir(parents=True, exist_ok=True)

    def fit_tfidf(self, texts: pd.Series) -> None:
        """训练或加载TF-IDF模型"""
        # 如果已有保存的模型则加载
        if self.model_path.exists():
            print("🔍 加载已存在的TF-IDF模型")
            self._load_model()
            print(f"✅ 加载模型特征数: {len(self.tfidf.get_feature_names_out())}")
            # 检查特征词是否合理
            print("\n随机采样10个特征词：")
            print(np.random.choice(self.tfidf.get_feature_names_out(), 10))

            # 检查IDF值范围
            idf_values = self.tfidf.idf_
            print(f"\nIDF值范围: {idf_values.min():.2f} ~ {idf_values.max():.2f}")


        else:
            print("🛠️ 训练新TF-IDF模型")
            self._train_new_model(texts)
            

    
    def _train_new_model(self, texts: pd.Series):
        """训练并保存新模型"""
        cleaned_texts = [text if text is not None else '' for text in texts]
        self.tfidf.fit(cleaned_texts)
        
        # 保存完整FeatureEngineer实例
        joblib.dump(self, self.model_path)
        print(f"💾 模型已保存到 {self.model_path}")

    def _load_model(self):
        """从磁盘加载模型"""
        loaded = joblib.load(self.model_path)
        self.tfidf = loaded.tfidf
        self.min_max_scaler = loaded.min_max_scaler
  
    def transform_text_features(self, texts: pd.Series) -> np.ndarray:
        """将文本转换为TF-IDF向量"""
        
        cleaned_texts = [text if text is not None else '' for text in texts]
        return self.tfidf.transform(cleaned_texts).toarray()
    
    def normalize_features(self, df: pd.DataFrame, numeric_cols: List[str]) -> pd.DataFrame:
        """
        数值特征归一化
        :param df: 包含待归一化列的DataFrame
        :param numeric_cols: 需要归一化的数值列名列表
        :return: 包含归一化列的DataFrame
        """
        df_normalized = df.copy()
        
        for col in numeric_cols:
            min_val = df[col].min()
            max_val = df[col].max()
            
            # 保存归一化参数
            self.min_max_scaler[col] = {'min': min_val, 'max': max_val}
            
            # 执行归一化
            df_normalized[f'norm_{col}'] = (df[col] - min_val) / (max_val - min_val + 1e-10)
        
        return df_normalized
    
    def get_feature_names(self) -> List[str]:
        """获取TF-IDF特征名称"""
        return self.tfidf.get_feature_names_out().tolist()
