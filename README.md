# 新闻智能分类微信小程序

一个完整的新闻智能分类系统，包含爬虫、机器学习分类模型、Flask后端API和微信小程序前端。

## 项目结构

```
新闻智能分类小程序/
├── backend/                    # Python后端
│   ├── app.py                 # Flask API主入口
│   ├── config.py              # 配置文件
│   ├── requirements.txt       # Python依赖
│   ├── crawler/               # 爬虫模块
│   │   └── chinanews_crawler.py  # 中国新闻网爬虫
│   ├── database/              # 数据库模块
│   │   ├── db.py              # 数据库操作
│   │   └── init_db.py         # 数据库初始化和示例数据
│   ├── model/                 # 机器学习模型
│   │   ├── train.py           # 模型训练脚本
│   │   └── classifier.py      # 分类器封装
│   └── data/                  # 数据目录
│       ├── news.db            # SQLite数据库
│       ├── raw/               # 原始爬取数据
│       ├── processed/         # 处理后数据
│       └── models/            # 训练好的模型文件
├── miniprogram/               # 微信小程序前端
│   ├── pages/
│   │   ├── index/             # 首页（新闻列表）
│   │   ├── detail/            # 新闻详情页
│   │   └── tool/              # 智能分类工具页
│   ├── utils/
│   │   ├── api.js             # API封装
│   │   └── util.js            # 工具函数
│   ├── app.js
│   ├── app.json
│   ├── app.wxss
│   └── project.config.json
├── install.bat                # 安装依赖脚本
├── init.bat                   # 初始化脚本（数据库+模型训练）
├── start.bat                  # 启动后端服务
├── crawl.bat                  # 运行爬虫
├── retrain.bat                # 重新训练模型
└── README.md                  # 本文件
```

## 功能特性

### 🕷️ 爬虫模块
- 支持爬取中国新闻网7个分类的新闻
- 自动解析新闻标题、正文、发布时间、来源
- 支持增量更新，避免重复数据
- 数据自动保存到SQLite数据库

### 🤖 机器学习分类
- 使用TF-IDF特征提取
- 多种分类算法：朴素贝叶斯、逻辑回归、SVM、随机森林
- 集成学习投票分类，提升准确率
- 7个分类：国内、国际、军事、体育、社会、娱乐、财经
- 支持增量数据训练

### 🔌 后端API
- RESTful API设计
- 新闻列表（分页、分类筛选、关键词搜索）
- 新闻详情
- 智能分类预测
- 数据统计接口
- CORS跨域支持

### 📱 微信小程序
- 新闻列表页：分类切换、搜索、下拉刷新、上拉加载
- 新闻详情页：完整内容展示、智能分类识别
- 智能分类工具页：粘贴文本一键识别分类、概率分布可视化
- 清新简洁的UI设计
- 响应式布局

## 快速开始

### 环境要求
- Python 3.8+
- 微信开发者工具
- Windows系统（脚本为bat格式，Linux/Mac可手动执行对应命令）

### 1. 安装依赖

双击运行 `install.bat`，或手动执行：

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 初始化数据库和训练模型

双击运行 `init.bat`，或手动执行：

```bash
cd backend
venv\Scripts\activate
python -m database.init_db    # 初始化数据库，导入示例数据
python -m model.train         # 训练分类模型
```

### 3. 启动后端服务

双击运行 `start.bat`，或手动执行：

```bash
cd backend
venv\Scripts\activate
python app.py
```

服务启动后访问：http://localhost:5000

### 4. 运行微信小程序

1. 打开微信开发者工具
2. 导入项目，选择 `miniprogram` 目录
3. AppID 选择"测试号"
4. 确保后端服务已启动
5. 点击编译，即可预览

### 5. （可选）爬取更多新闻数据

双击运行 `crawl.bat`，或手动执行：

```bash
cd backend
venv\Scripts\activate
python -m crawler.chinanews_crawler
```

爬取完成后可重新训练模型：运行 `retrain.bat`

## API 文档

### 获取新闻列表
```
GET /api/news
参数:
  - page: 页码，默认1
  - page_size: 每页条数，默认10
  - category: 分类筛选（国内、国际、军事、体育、社会、娱乐、财经）
  - keyword: 关键词搜索
```

### 获取新闻详情
```
GET /api/news/<id>
```

### 获取分类列表
```
GET /api/categories
```

### 获取统计数据
```
GET /api/stats
```

### 智能分类
```
POST /api/classify
Content-Type: application/json
{
  "text": "新闻正文内容..."
}
```

### 健康检查
```
GET /api/health
```

## 分类模型说明

### 数据处理流程
1. 文本清洗：去除特殊字符、标点符号
2. 中文分词：使用jieba分词
3. 停用词过滤：去除无意义的常用词
4. 特征提取：TF-IDF向量化，支持1-2元词组

### 模型选择
- **MultinomialNB**：朴素贝叶斯，速度快，适合文本分类
- **LogisticRegression**：逻辑回归，稳定性好
- **LinearSVC**：线性支持向量机，准确率高
- **RandomForest**：随机森林，抗过拟合
- **VotingClassifier**：软投票集成，综合各模型优势

### 性能指标
在示例数据集上，集成模型准确率可达 95%+。

## 注意事项

1. **爬虫使用**：请遵守网站robots协议，合理控制爬取频率，仅供学习研究使用
2. **模型优化**：如果分类效果不佳，可以爬取更多数据后重新训练
3. **小程序部署**：正式上线需要配置合法域名，本地测试可在开发者工具中关闭域名检查
4. **数据备份**：数据库文件位于 `backend/data/news.db`，建议定期备份

## 常见问题

**Q: 启动后端时提示缺少模块？**
A: 请确保已运行 install.bat 安装所有依赖

**Q: 小程序无法连接后端？**
A: 1. 确保后端服务已启动；2. 检查防火墙是否拦截5000端口；3. 小程序开发者工具中关闭URL检查

**Q: 分类准确率不高？**
A: 可以增加训练数据量，调整模型参数，或使用更多特征工程技巧

**Q: 如何更新数据？**
A: 运行 crawl.bat 爬取最新新闻，然后运行 retrain.bat 重新训练模型

## 技术栈

- **后端**: Python + Flask + SQLite
- **爬虫**: Requests + BeautifulSoup4
- **机器学习**: scikit-learn + jieba + pandas + numpy
- **前端**: 微信小程序原生开发

## 许可证

本项目仅供学习研究使用。
