import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, g
from flask_cors import CORS
import sqlite3

from config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG, DATABASE_PATH, CATEGORIES
from database.db import (
    get_news_list,
    get_news_detail,
    get_all_categories,
    get_news_count,
    init_db
)
from model.classifier import NewsClassifier

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

classifier = NewsClassifier()

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        'code': 200,
        'message': '新闻智能分类系统 API',
        'version': '1.0.0',
        'endpoints': {
            'GET /api/news': '获取新闻列表',
            'GET /api/news/<id>': '获取新闻详情',
            'GET /api/categories': '获取分类列表',
            'GET /api/stats': '获取统计数据',
            'POST /api/classify': '智能分类新闻文本',
        }
    })

@app.route('/api/news', methods=['GET'])
def api_get_news_list():
    try:
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 10))
        category = request.args.get('category', None)
        keyword = request.args.get('keyword', None)
        
        if page < 1:
            page = 1
        if page_size < 1 or page_size > 50:
            page_size = 10
        
        result = get_news_list(page=page, page_size=page_size, category=category, keyword=keyword)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'服务器错误: {str(e)}',
            'data': None
        }), 500

@app.route('/api/news/<int:news_id>', methods=['GET'])
def api_get_news_detail(news_id):
    try:
        news = get_news_detail(news_id)
        
        if news:
            return jsonify({
                'code': 200,
                'message': 'success',
                'data': news
            })
        else:
            return jsonify({
                'code': 404,
                'message': '新闻不存在',
                'data': None
            }), 404
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'服务器错误: {str(e)}',
            'data': None
        }), 500

@app.route('/api/categories', methods=['GET'])
def api_get_categories():
    try:
        categories = get_all_categories()
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': categories
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'服务器错误: {str(e)}',
            'data': None
        }), 500

@app.route('/api/stats', methods=['GET'])
def api_get_stats():
    try:
        counts = get_news_count()
        
        result = {
            'total': sum(counts.values()),
            'by_category': counts
        }
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'服务器错误: {str(e)}',
            'data': None
        }), 500

@app.route('/api/classify', methods=['POST'])
def api_classify():
    try:
        if not classifier.is_model_loaded():
            return jsonify({
                'code': 503,
                'message': '分类模型未加载，请先训练模型',
                'data': None
            }), 503
        
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数 text',
                'data': None
            }), 400
        
        text = data['text'].strip()
        
        if len(text) < 10:
            return jsonify({
                'code': 400,
                'message': '文本内容过短，至少需要10个字符',
                'data': None
            }), 400
        
        result = classifier.predict(text)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'服务器错误: {str(e)}',
            'data': None
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'status': 'healthy',
            'model_loaded': classifier.is_model_loaded()
        }
    })

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        'code': 404,
        'message': '请求的资源不存在',
        'data': None
    }), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({
        'code': 405,
        'message': '请求方法不允许',
        'data': None
    }), 405

if __name__ == '__main__':
    print("正在初始化数据库...")
    init_db()
    print("数据库初始化完成")
    
    print("\n" + "="*60)
    print("新闻智能分类系统 API 服务启动")
    print("="*60)
    print(f"服务地址: http://{FLASK_HOST}:{FLASK_PORT}")
    print(f"调试模式: {'开启' if FLASK_DEBUG else '关闭'}")
    print(f"模型状态: {'已加载' if classifier.is_model_loaded() else '未加载'}")
    print("="*60)
    print("\nAPI 文档:")
    print("  GET    /                      - 首页接口信息")
    print("  GET    /api/news              - 获取新闻列表")
    print("  GET    /api/news/<id>         - 获取新闻详情")
    print("  GET    /api/categories        - 获取分类列表")
    print("  GET    /api/stats             - 获取统计数据")
    print("  POST   /api/classify          - 智能分类新闻文本")
    print("  GET    /api/health            - 健康检查")
    print("\n参数说明:")
    print("  /api/news 支持参数:")
    print("    - page: 页码，默认 1")
    print("    - page_size: 每页条数，默认 10")
    print("    - category: 分类筛选")
    print("    - keyword: 关键词搜索")
    print("\n  /api/classify 请求体 (JSON):")
    print('    { "text": "新闻正文内容..." }')
    print("="*60 + "\n")
    
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
