import sqlite3
import json
from datetime import datetime
from config import DATABASE_PATH

def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT NOT NULL,
            source TEXT,
            publish_time TEXT,
            url TEXT UNIQUE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def insert_news(title, content, category, source=None, publish_time=None, url=None):
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT OR IGNORE INTO news (title, content, category, source, publish_time, url)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, content, category, source, publish_time, url))
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"插入新闻失败: {e}")
        return None
    finally:
        conn.close()

def get_news_list(page=1, page_size=10, category=None, keyword=None):
    conn = get_connection()
    cursor = conn.cursor()
    
    query = 'SELECT id, title, content, category, source, publish_time, url, created_at FROM news WHERE 1=1'
    params = []
    
    if category:
        query += ' AND category = ?'
        params.append(category)
    
    if keyword:
        query += ' AND (title LIKE ? OR content LIKE ?)'
        params.extend([f'%{keyword}%', f'%{keyword}%'])
    
    query += ' ORDER BY id DESC LIMIT ? OFFSET ?'
    params.extend([page_size, (page - 1) * page_size])
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    count_query = 'SELECT COUNT(*) as total FROM news WHERE 1=1'
    count_params = []
    
    if category:
        count_query += ' AND category = ?'
        count_params.append(category)
    
    if keyword:
        count_query += ' AND (title LIKE ? OR content LIKE ?)'
        count_params.extend([f'%{keyword}%', f'%{keyword}%'])
    
    cursor.execute(count_query, count_params)
    total = cursor.fetchone()['total']
    
    conn.close()
    
    news_list = []
    for row in rows:
        news_list.append({
            'id': row['id'],
            'title': row['title'],
            'content': row['content'][:200] + '...' if len(row['content']) > 200 else row['content'],
            'category': row['category'],
            'source': row['source'],
            'publish_time': row['publish_time'],
            'url': row['url'],
            'created_at': row['created_at']
        })
    
    return {
        'list': news_list,
        'total': total,
        'page': page,
        'page_size': page_size,
        'total_pages': (total + page_size - 1) // page_size
    }

def get_news_detail(news_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM news WHERE id = ?', (news_id,))
    row = cursor.fetchone()
    
    conn.close()
    
    if row:
        return {
            'id': row['id'],
            'title': row['title'],
            'content': row['content'],
            'category': row['category'],
            'source': row['source'],
            'publish_time': row['publish_time'],
            'url': row['url'],
            'created_at': row['created_at']
        }
    return None

def get_all_categories():
    from config import CATEGORIES
    return CATEGORIES

def get_news_count():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT category, COUNT(*) as count FROM news GROUP BY category')
    rows = cursor.fetchall()
    
    conn.close()
    
    result = {}
    for row in rows:
        result[row['category']] = row['count']
    
    return result
