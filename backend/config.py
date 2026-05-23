import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'news.db')

DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')
MODEL_DIR = os.path.join(DATA_DIR, 'models')

MODEL_PATH = os.path.join(MODEL_DIR, 'news_classifier.joblib')
VECTORIZER_PATH = os.path.join(MODEL_DIR, 'tfidf_vectorizer.joblib')
LABEL_ENCODER_PATH = os.path.join(MODEL_DIR, 'label_encoder.joblib')

CATEGORIES = ['国内', '国际', '军事', '体育', '社会', '娱乐', '财经']

CATEGORY_URLS = {
    '国内': 'https://www.chinanews.com.cn/china.shtml',
    '国际': 'https://www.chinanews.com.cn/world.shtml',
    '军事': 'https://www.chinanews.com.cn/mil.shtml',
    '体育': 'https://www.chinanews.com.cn/ty.shtml',
    '社会': 'https://www.chinanews.com.cn/sh.shtml',
    '娱乐': 'https://www.chinanews.com.cn/yl.shtml',
    '财经': 'https://www.chinanews.com.cn/cj.shtml'
}

FLASK_HOST = '0.0.0.0'
FLASK_PORT = 5000
FLASK_DEBUG = True

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

for dir_path in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODEL_DIR]:
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)
