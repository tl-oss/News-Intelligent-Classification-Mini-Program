import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import jieba
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder
import joblib
import re

from config import MODEL_PATH, VECTORIZER_PATH, LABEL_ENCODER_PATH, PROCESSED_DATA_DIR
from database.db import get_connection, get_all_categories

def load_stopwords():
    stopwords = set()
    stopwords_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stopwords.txt')
    
    if os.path.exists(stopwords_path):
        with open(stopwords_path, 'r', encoding='utf-8') as f:
            for line in f:
                word = line.strip()
                if word:
                    stopwords.add(word)
    
    default_stopwords = {
        '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要',
        '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '他', '她', '它', '们', '这个', '那个', '什么',
        '怎么', '怎样', '为什么', '可以', '可能', '应该', '应当', '必须', '需要', '以及', '等等', '例如', '比如',
        '但是', '然而', '虽然', '如果', '因为', '所以', '因此', '于是', '然后', '后来', '最后', '现在', '目前',
        '今天', '昨天', '明天', '今年', '去年', '明年', '已经', '正在', '将要', '将会', '就是', '还是', '或者',
        '与', '及', '或', '而', '且', '但', '之', '所', '其', '为', '以', '于', '对', '等', '啊', '呢', '吧', '吗',
        '哦', '呀', '哈', '呵', '嗯', '啊哈', '哈哈', '嘿嘿', '呵呵', '嘎嘎', '的话', '而已', '罢了', '等等',
        '新闻', '中新网', '记者', '报道', '消息', '近日', '日前', '据介绍', '据了解', '据统计', '据报道',
        '表示', '说', '告诉', '指出', '认为', '称', '道', '说', '讲', '谈', '提及', '透露', '披露', '显示',
        '表明', '说明', '证明', '发现', '研究', '调查', '结果', '数据', '显示', '称', '表示', '说',
    }
    stopwords.update(default_stopwords)
    return stopwords

def clean_text(text):
    if not text:
        return ''
    
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', ' ', text)
    text = text.strip()
    return text

def tokenize(text, stopwords):
    text = clean_text(text)
    words = jieba.lcut(text)
    words = [w for w in words if w not in stopwords and len(w) > 1]
    return ' '.join(words)

def load_data_from_db():
    conn = get_connection()
    query = 'SELECT title, content, category FROM news'
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    df['text'] = df['title'] + ' ' + df['content']
    df = df.dropna(subset=['text', 'category'])
    df = df[df['text'].str.len() > 20]
    
    return df

def generate_augmented_data():
    augmented_data = []
    
    templates = {
        '国内': [
            '全国两会在北京召开，代表委员们积极参政议政，共商国是。李克强总理作政府工作报告，回顾过去一年工作，部署今年任务。',
            '国务院常务会议召开，部署进一步促进经济发展的政策措施。会议决定实施更大规模的减税降费，激发市场主体活力。',
            '国家统计局发布最新经济数据显示，国民经济运行总体平稳，稳中有进。主要指标保持在合理区间，发展质量稳步提升。',
            '国家主席习近平出席重要会议并发表重要讲话，强调要全面深化改革，扩大对外开放，推动高质量发展。',
            '教育部发布新政策，进一步推进教育公平，优化教育资源配置，促进学生全面发展。',
            '我国在科技创新领域取得重大突破，国产大飞机、量子通信、人工智能等领域达到国际先进水平。',
            '乡村振兴战略深入推进，农村基础设施不断完善，农民收入持续增长，农业现代化水平显著提升。',
            '新型城镇化建设稳步推进，城市群协同发展取得新进展，户籍制度改革持续深化。',
            '生态环境保护力度加大，蓝天保卫战成效显著，绿水青山就是金山银山理念深入人心。',
            '医疗卫生体制改革不断深化，医保覆盖范围扩大，药品集中采购政策惠及更多群众。',
        ],
        '国际': [
            '联合国安理会就地区热点问题召开紧急会议，各方就和平解决方案进行磋商。中方呼吁通过对话谈判解决争端。',
            '美国总统大选进入关键阶段，两党候选人展开激烈角逐。民调显示双方支持率差距不大，选情胶着。',
            '欧盟召开首脑会议，讨论经济复苏计划和气候变化议题。会议通过多项决议，加强欧盟内部团结。',
            '俄罗斯与乌克兰局势持续紧张，国际社会呼吁双方保持克制。中方始终站在和平一边，积极劝和促谈。',
            '中东局势复杂多变，多个国家爆发冲突。联合国积极开展斡旋，推动局势降温。',
            '亚太经合组织领导人非正式会议举行，与会领导人就区域经济合作达成广泛共识。',
            '二十国集团峰会召开，聚焦全球经济治理和可持续发展。会议通过联合宣言，承诺加强国际合作。',
            '北约举行大规模军事演习，引发地区国家关切。俄罗斯采取相应措施回应，局势趋于紧张。',
            '国际货币基金组织发布世界经济展望报告，下调全球经济增长预期，警告通胀风险。',
            '世界贸易组织部长级会议召开，各方就改革世贸组织、促进自由贸易进行讨论。',
        ],
        '军事': [
            '海军舰艇编队赴西太平洋进行远海训练，检验和提升远海作战能力。编队由多艘新型驱护舰组成。',
            '空军歼-20战机开展实战化训练，锤炼飞行员过硬本领。训练包括超视距空战、对地突击等科目。',
            '陆军某合成旅在朱日和训练基地举行实兵演习，全面检验部队联合作战能力。演习设置复杂敌情背景。',
            '火箭军某部开展夜间实弹发射训练，提升全天候作战能力。导弹精确命中目标，训练取得圆满成功。',
            '武警部队举行反恐维稳演习，锤炼应急处突能力。演习模拟多种突发情况，检验协同作战水平。',
            '国防科技大学取得重大科研突破，新型装备研发取得重要进展。成果将显著提升我军战斗力。',
            '我军参加国际军事比赛，与多国军队同台竞技。中国代表队取得优异成绩，展现过硬实力。',
            '军委政治工作会议召开，部署新时代军队政治工作。强调要坚持党对军队的绝对领导。',
            '北部战区组织多军兵种联合演习，检验体系作战能力。演习出动舰艇、战机、装甲车等多种装备。',
            '解放军仪仗队执行重大国事活动司礼任务，展现国威军威。仪仗队官兵训练有素，精神抖擞。',
        ],
        '体育': [
            '中超联赛进行焦点战，上海上港主场迎战广州恒大。双方球员展开激烈拼抢，最终以2:2握手言和。',
            'NBA总决赛开打，洛杉矶湖人对阵波士顿凯尔特人。詹姆斯砍下40分三双，带领球队取得开门红。',
            '世界杯预选赛亚洲区比赛继续进行，中国男足客场挑战日本队。经过90分钟激战，双方战成1:1平。',
            '网球大满贯澳网公开赛男单决赛上演，德约科维奇对阵阿尔卡拉斯。经过五盘大战，德约成功卫冕。',
            '冬奥会在哈尔滨举行，中国代表团表现出色，斩获多枚金牌。冰雪运动在中国迎来发展新机遇。',
            '乒乓球世锦赛在南非德班举行，中国队包揽全部五个单项冠军。展现了中国乒乓球队的强大实力。',
            '亚洲运动会在杭州隆重举办，开幕式精彩纷呈。来自亚洲各国的运动员同场竞技，增进友谊。',
            'F1赛车上海站比赛举行，汉密尔顿夺得杆位并最终夺冠。比赛过程跌宕起伏，精彩纷呈。',
            '中国女排参加世界女排联赛，连战连捷。朱婷发挥出色，成为球队得分王。',
            '田径世锦赛举行，苏炳添闯入男子100米决赛。创造了中国田径新的历史，值得铭记。',
        ],
        '社会': [
            '春运大幕正式开启，全国铁路、公路、民航迎来客流高峰。各地各部门多措并举，保障旅客平安出行。',
            '多地出现强降雨天气，引发洪涝灾害。当地政府迅速启动应急预案，转移安置受灾群众。',
            '消费者权益保护日来临，市场监管部门开展专项整治行动。严厉打击制售假冒伪劣商品行为。',
            '高考期间，各地各部门全力保障考试顺利进行。考场周边交通管制，为考生营造安静环境。',
            '网络诈骗案件频发，警方发布预警提示。提醒广大群众提高防范意识，不轻信陌生来电。',
            '食品安全问题引发关注，市场监管总局部署专项检查。重点排查餐饮企业和食品生产厂家。',
            '城市轨道交通新线路开通运营，市民出行更加便捷。地铁线网不断完善，缓解城市交通拥堵。',
            '老旧小区改造工程稳步推进，居民居住环境明显改善。加装电梯、改造管网等惠民举措广受好评。',
            '快递业务量突破千亿件，物流业保持快速发展。绿色包装、智能分拣等新技术广泛应用。',
            '旅游市场持续火爆，各大景区游人如织。文化和旅游融合发展，催生更多新业态新体验。',
        ],
        '娱乐': [
            '春节档电影票房再创新高，多部国产大片口碑票房双丰收。观众观影热情高涨，影院一票难求。',
            '热门综艺节目《乘风破浪的姐姐》新一季开播，话题热度居高不下。多位女明星展现别样魅力。',
            '金鹰电视艺术节颁奖典礼举行，多位实力派演员获奖。现场星光熠熠，精彩纷呈。',
            '华语乐坛天王周杰伦发布新专辑，歌迷翘首以盼。多首歌曲登上各大音乐排行榜榜首。',
            '知名导演张艺谋新作《悬崖之上2》开机，全明星阵容曝光。影片有望再创票房佳绩。',
            '微博之夜盛典在上海举行，众多明星盛装出席。红毯环节星光璀璨，引发网友热议。',
            '选秀节目《创造营》总决赛落幕，新偶像团体正式出道。成员们发表感言，感谢粉丝支持。',
            '国产动画电影《姜子牙2》定档国庆，预告片曝光。影片制作精良，被寄予厚望。',
            '知名演员胡歌主演的电视剧《县委大院》热播，收视口碑双丰收。现实题材作品广受好评。',
            '周杰伦世界巡回演唱会上海站开唱，场内座无虚席。经典歌曲引发万人大合唱。',
        ],
        '财经': [
            'A股三大指数今日集体上涨，沪指收复3000点整数关口。市场成交额突破万亿，投资者信心回暖。',
            '中国人民银行宣布下调存款准备金率，释放长期流动性。专家预计将对实体经济形成有力支撑。',
            '新能源汽车销量持续增长，比亚迪月销量突破30万辆。国产新能源车品牌竞争力不断提升。',
            '房地产市场出现积极信号，多地放宽限购政策。成交量环比明显回升，市场预期改善。',
            '人民币对美元汇率企稳回升，外汇储备保持稳定。专家认为人民币不存在长期贬值基础。',
            '上市公司年报密集披露，多家龙头企业业绩超预期。高比例分红方案回报投资者。',
            '数字经济规模突破50万亿元，成为经济增长新引擎。人工智能、大数据等产业发展迅速。',
            '美联储宣布加息25个基点，符合市场预期。同时暗示年内可能结束加息周期。',
            '原油价格大幅波动，OPEC+减产协议延长。分析人士认为油价仍有上行空间。',
            '互联网巨头财报亮眼，人工智能业务成为新增长点。科技股集体走强，带动市场情绪。',
        ]
    }
    
    for category, texts in templates.items():
        for text in texts:
            augmented_data.append({
                'title': text[:30] + '...' if len(text) > 30 else text,
                'content': text,
                'category': category,
                'text': text
            })
    
    return pd.DataFrame(augmented_data)

def prepare_data():
    stopwords = load_stopwords()
    
    print("从数据库加载数据...")
    db_df = load_data_from_db()
    print(f"从数据库加载 {len(db_df)} 条数据")
    
    print("生成增强数据...")
    aug_df = generate_augmented_data()
    print(f"生成 {len(aug_df)} 条增强数据")
    
    df = pd.concat([db_df, aug_df], ignore_index=True)
    print(f"总数据量: {len(df)}")
    
    print("文本预处理...")
    df['processed_text'] = df['text'].apply(lambda x: tokenize(x, stopwords))
    
    df = df[df['processed_text'].str.len() > 0]
    df = df.drop_duplicates(subset=['processed_text'])
    
    print(f"预处理后数据量: {len(df)}")
    
    category_counts = df['category'].value_counts()
    print("各类别数据分布:")
    print(category_counts)
    
    output_path = os.path.join(PROCESSED_DATA_DIR, 'processed_data.csv')
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"处理后数据已保存到: {output_path}")
    
    return df

def train_model():
    print("=== 新闻分类模型训练 ===")
    
    df = prepare_data()
    
    if len(df) < 50:
        print("数据量不足，建议先爬取更多新闻数据")
    
    X = df['processed_text']
    y = df['category']
    
    print("\n标签编码...")
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)
    
    print("\nTF-IDF特征提取...")
    vectorizer = TfidfVectorizer(
        max_features=10000,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.9
    )
    X_tfidf = vectorizer.fit_transform(X)
    
    print(f"特征维度: {X_tfidf.shape}")
    
    X_train, X_test, y_train, y_test = train_test_split(
        X_tfidf, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )
    
    print(f"训练集大小: {X_train.shape[0]}")
    print(f"测试集大小: {X_test.shape[0]}")
    
    print("\n训练多个分类器...")
    
    models = {
        'MultinomialNB': MultinomialNB(alpha=0.01),
        'LogisticRegression': LogisticRegression(max_iter=1000, C=5.0, class_weight='balanced'),
        'LinearSVC': LinearSVC(C=1.0, class_weight='balanced', max_iter=2000),
        'RandomForest': RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=42)
    }
    
    results = {}
    for name, model in models.items():
        print(f"\n训练 {name}...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        results[name] = accuracy
        print(f"{name} 测试集准确率: {accuracy:.4f}")
        print(classification_report(y_test, y_pred, target_names=label_encoder.classes_))
    
    print("\n集成学习 - 投票分类器...")
    voting_clf = VotingClassifier(
        estimators=[(name, model) for name, model in models.items()],
        voting='hard'
    )
    voting_clf.fit(X_train, y_train)
    y_pred = voting_clf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"投票分类器 测试集准确率: {accuracy:.4f}")
    print(classification_report(y_test, y_pred, target_names=label_encoder.classes_))
    
    best_model = max(results, key=results.get)
    if results[best_model] > accuracy:
        final_model = models[best_model]
        print(f"\n选择最佳单模型: {best_model}, 准确率: {results[best_model]:.4f}")
    else:
        final_model = voting_clf
        print(f"\n选择投票集成模型, 准确率: {accuracy:.4f}")
    
    final_model.fit(X_tfidf, y_encoded)
    
    print("\n保存模型...")
    joblib.dump(final_model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump(label_encoder, LABEL_ENCODER_PATH)
    
    print(f"模型已保存到: {MODEL_PATH}")
    print(f"向量器已保存到: {VECTORIZER_PATH}")
    print(f"标签编码器已保存到: {LABEL_ENCODER_PATH}")
    
    print("\n=== 模型训练完成 ===")
    
    return final_model, vectorizer, label_encoder

if __name__ == '__main__':
    train_model()
