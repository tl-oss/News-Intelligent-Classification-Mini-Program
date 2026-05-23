import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
from bs4 import BeautifulSoup
import time
import random
import re
from datetime import datetime
import json

from config import CATEGORY_URLS, USER_AGENT, RAW_DATA_DIR
from database.db import insert_news

class ChinanewsCrawler:
    def __init__(self):
        self.headers = {
            'User-Agent': USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def get_category_page(self, category, url):
        try:
            response = self.session.get(url, timeout=15)
            response.encoding = 'utf-8'
            
            if response.status_code == 200:
                return response.text
            else:
                print(f"获取 {category} 页面失败，状态码: {response.status_code}")
                return None
        except Exception as e:
            print(f"获取 {category} 页面异常: {e}")
            return None
    
    def parse_news_list(self, html, category):
        soup = BeautifulSoup(html, 'lxml')
        news_items = []
        
        pattern = re.compile(r'/[a-z]+/\d{4}/\d{2}-\d{2}/\d+\.shtml')
        
        for link in soup.find_all('a', href=pattern):
            href = link.get('href', '')
            title = link.get_text(strip=True)
            
            if not href or not title or len(title) < 5:
                continue
            
            if href.startswith('//'):
                href = 'https:' + href
            elif href.startswith('/'):
                href = 'https://www.chinanews.com.cn' + href
            
            if href not in [item['url'] for item in news_items]:
                news_items.append({
                    'title': title,
                    'url': href,
                    'category': category
                })
        
        return news_items
    
    def parse_news_detail(self, html):
        soup = BeautifulSoup(html, 'lxml')
        
        title_tag = soup.find('h1')
        title = title_tag.get_text(strip=True) if title_tag else ''
        
        content_div = soup.find('div', class_='left_zw') or soup.find('div', id='con')
        if not content_div:
            content_div = soup.find('div', class_='content')
        
        content = ''
        if content_div:
            paragraphs = content_div.find_all('p')
            content = '\n'.join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
        
        publish_time = ''
        time_tag = soup.find('span', class_='left-t') or soup.find('div', class_='pubtime')
        if time_tag:
            time_str = time_tag.get_text(strip=True)
            time_match = re.search(r'\d{4}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日\s*\d{1,2}:\d{1,2}', time_str)
            if time_match:
                publish_time = time_match.group()
        
        source = '中国新闻网'
        source_tag = soup.find('span', class_='left_b')
        if source_tag:
            source_text = source_tag.get_text(strip=True)
            source_match = re.search(r'来源[:：]\s*(.+)', source_text)
            if source_match:
                source = source_match.group(1).strip()
        
        return {
            'title': title,
            'content': content,
            'publish_time': publish_time,
            'source': source
        }
    
    def fetch_news_detail(self, url):
        try:
            time.sleep(random.uniform(1, 3))
            response = self.session.get(url, timeout=15)
            response.encoding = 'utf-8'
            
            if response.status_code == 200:
                return self.parse_news_detail(response.text)
            else:
                print(f"获取详情页失败，状态码: {response.status_code}, URL: {url}")
                return None
        except Exception as e:
            print(f"获取详情页异常: {e}, URL: {url}")
            return None
    
    def crawl_category(self, category, url, max_news=5):
        print(f"正在爬取分类: {category}")
        
        html = self.get_category_page(category, url)
        if not html:
            return []
        
        news_list = self.parse_news_list(html, category)
        print(f"在 {category} 分类找到 {len(news_list)} 条新闻")
        
        news_data = []
        count = 0
        
        for item in news_list:
            if count >= max_news:
                break
            
            print(f"正在爬取第 {count + 1}/{min(max_news, len(news_list))} 条: {item['title'][:30]}...")
            
            detail = self.fetch_news_detail(item['url'])
            if detail and detail['content'] and len(detail['content']) > 50:
                news_data.append({
                    'title': detail['title'] or item['title'],
                    'content': detail['content'],
                    'category': category,
                    'source': detail['source'],
                    'publish_time': detail['publish_time'],
                    'url': item['url']
                })
                count += 1
            else:
                print(f"跳过内容不足的新闻: {item['title']}")
        
        return news_data
    
    def crawl_all(self, max_news_per_category=3, save_to_db=True):
        all_news = []
        
        for category, url in CATEGORY_URLS.items():
            news_data = self.crawl_category(category, url, max_news_per_category)
            all_news.extend(news_data)
            
            if save_to_db:
                for news in news_data:
                    insert_news(
                        title=news['title'],
                        content=news['content'],
                        category=news['category'],
                        source=news['source'],
                        publish_time=news['publish_time'],
                        url=news['url']
                    )
            
            print(f"{category} 分类爬取完成，获取 {len(news_data)} 条新闻\n")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = os.path.join(RAW_DATA_DIR, f'chinanews_{timestamp}.json')
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(all_news, f, ensure_ascii=False, indent=2)
        
        print(f"爬取完成！共获取 {len(all_news)} 条新闻")
        print(f"数据已保存到: {filename}")
        
        return all_news

def main():
    crawler = ChinanewsCrawler()
    
    print("=== 中国新闻网爬虫 ===")
    print("1. 爬取所有分类（每类3条）")
    print("2. 爬取所有分类（每类5条）")
    print("3. 爬取指定分类")
    print("4. 仅保存到JSON文件，不入库")
    
    choice = input("请选择操作 (默认1): ").strip() or '1'
    
    if choice == '1':
        crawler.crawl_all(max_news_per_category=3, save_to_db=True)
    elif choice == '2':
        crawler.crawl_all(max_news_per_category=5, save_to_db=True)
    elif choice == '3':
        print("可用分类:")
        for i, cat in enumerate(CATEGORY_URLS.keys(), 1):
            print(f"{i}. {cat}")
        cat_choice = input("请选择分类编号: ").strip()
        try:
            cat_idx = int(cat_choice) - 1
            categories = list(CATEGORY_URLS.keys())
            if 0 <= cat_idx < len(categories):
                category = categories[cat_idx]
                news_data = crawler.crawl_category(category, CATEGORY_URLS[category], max_news=5)
                for news in news_data:
                    insert_news(**news)
                print(f"已入库 {len(news_data)} 条新闻")
            else:
                print("无效的分类编号")
        except ValueError:
            print("请输入有效的数字")
    elif choice == '4':
        crawler.crawl_all(max_news_per_category=3, save_to_db=False)
    else:
        print("无效选择，使用默认选项")
        crawler.crawl_all(max_news_per_category=3, save_to_db=True)

if __name__ == '__main__':
    main()
