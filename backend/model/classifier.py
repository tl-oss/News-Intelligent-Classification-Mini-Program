import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import jieba
import joblib
import re
import numpy as np

from config import MODEL_PATH, VECTORIZER_PATH, LABEL_ENCODER_PATH
from model.train import load_stopwords, clean_text, tokenize

class NewsClassifier:
    _instance = None
    _model = None
    _vectorizer = None
    _label_encoder = None
    _stopwords = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_models()
        return cls._instance
    
    def _load_models(self):
        print("加载分类模型...")
        
        if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH) and os.path.exists(LABEL_ENCODER_PATH):
            self._model = joblib.load(MODEL_PATH)
            self._vectorizer = joblib.load(VECTORIZER_PATH)
            self._label_encoder = joblib.load(LABEL_ENCODER_PATH)
            self._stopwords = load_stopwords()
            print("模型加载成功")
        else:
            print("模型文件不存在，请先运行 train.py 训练模型")
    
    def is_model_loaded(self):
        return self._model is not None and self._vectorizer is not None and self._label_encoder is not None
    
    def predict(self, text, return_prob=False):
        if not self.is_model_loaded():
            raise Exception("模型未加载，请先训练模型")
        
        if not text or len(text.strip()) < 10:
            return {
                'category': '未知',
                'confidence': 0.0,
                'probabilities': {}
            }
        
        processed_text = tokenize(text, self._stopwords)
        
        if not processed_text:
            return {
                'category': '未知',
                'confidence': 0.0,
                'probabilities': {}
            }
        
        X = self._vectorizer.transform([processed_text])
        
        prediction = self._model.predict(X)[0]
        category = self._label_encoder.inverse_transform([prediction])[0]
        
        probabilities = {}
        confidence = 0.0
        
        if hasattr(self._model, 'predict_proba'):
            proba = self._model.predict_proba(X)[0]
            for i, label in enumerate(self._label_encoder.classes_):
                probabilities[label] = float(proba[i])
            confidence = float(np.max(proba))
        else:
            confidence = 0.85
            probabilities = {category: 0.85}
            for label in self._label_encoder.classes_:
                if label != category:
                    probabilities[label] = 0.025
        
        sorted_probs = sorted(probabilities.items(), key=lambda x: x[1], reverse=True)
        top_probs = {k: round(v, 4) for k, v in sorted_probs[:5]}
        
        return {
            'category': category,
            'confidence': round(confidence, 4),
            'probabilities': top_probs,
            'processed_text': processed_text[:100] + '...' if len(processed_text) > 100 else processed_text
        }
    
    def batch_predict(self, texts):
        if not self.is_model_loaded():
            raise Exception("模型未加载，请先训练模型")
        
        results = []
        for text in texts:
            results.append(self.predict(text))
        
        return results
    
    def get_categories(self):
        if self._label_encoder:
            return list(self._label_encoder.classes_)
        return []

def classify_news(text):
    classifier = NewsClassifier()
    return classifier.predict(text)

if __name__ == '__main__':
    classifier = NewsClassifier()
    
    if not classifier.is_model_loaded():
        print("请先运行 python model/train.py 训练模型")
    else:
        test_texts = [
            "国务院今日召开常务会议，部署下一步经济工作重点，决定加大减税降费力度，支持中小企业发展。",
            "NBA季后赛激战正酣，湖人队在詹姆斯的带领下取得系列赛开门红，砍下30分三双。",
            "海军舰艇编队近日赴西太平洋开展远海训练，检验多兵种协同作战能力。",
            "美联储宣布维持利率不变，市场预期年内可能开始降息，美元指数小幅下跌。",
            "春节档电影票房突破80亿，多部国产大片口碑票房双丰收，观众反响热烈。",
            "多地迎来强降雨天气，部分地区发生洪涝灾害，当地政府积极组织抢险救灾。",
            "A股三大指数集体上涨，新能源板块领涨，宁德时代比亚迪等龙头股表现强势。"
        ]
        
        print("=== 测试新闻分类 ===")
        for i, text in enumerate(test_texts, 1):
            result = classifier.predict(text)
            print(f"\n第 {i} 条新闻:")
            print(f"内容: {text[:50]}...")
            print(f"预测分类: {result['category']}")
            print(f"置信度: {result['confidence']:.2%}")
            print(f"各类概率: {result['probabilities']}")
