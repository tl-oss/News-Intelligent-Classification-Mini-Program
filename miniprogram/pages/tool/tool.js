const api = require('../../utils/api.js');
const util = require('../../utils/util.js');

Page({
  data: {
    inputText: '',
    classifying: false,
    classifyResult: null,
    classifyResultDisplay: null,
    probList: [],
    probListDisplay: [],
    hasProbabilities: false,
    resultTime: '',
    stats: null,
    statItems: [],
    samplesDisplay: [],
    samples: [
      {
        text: '国务院今日召开常务会议，部署下一步经济工作重点，决定加大减税降费力度，支持中小企业发展，预计全年减税规模将超过1万亿元。',
        preview: '国务院决定加大减税降费力度...',
        category: '国内'
      },
      {
        text: 'NBA季后赛激战正酣，湖人队在詹姆斯的带领下以4-2的总比分淘汰对手，成功晋级西部决赛，詹姆斯砍下30分三双。',
        preview: '湖人队晋级西部决赛...',
        category: '体育'
      },
      {
        text: '美联储今日宣布维持基准利率不变，同时暗示年内可能开始降息，受此影响美元指数小幅下跌，黄金价格上涨。',
        preview: '美联储暗示年内可能降息...',
        category: '财经'
      },
      {
        text: '海军舰艇编队近日赴西太平洋开展远海实战化训练，编队由驱逐舰、护卫舰等多艘舰艇组成，完成多项训练科目。',
        preview: '海军编队赴西太平洋训练...',
        category: '军事'
      },
      {
        text: '春节档电影总票房突破80亿元，多部国产大片口碑票房双丰收，观众观影热情高涨，电影市场持续回暖。',
        preview: '春节档票房突破80亿...',
        category: '娱乐'
      }
    ]
  },

  onLoad() {
    const samplesDisplay = this.data.samples.map(s => ({
      ...s,
      categoryClass: util.getCategoryClass(s.category)
    }));
    this.setData({ samplesDisplay });
    this.loadStats();
  },

  onShow() {
    this.loadStats();
  },

  async loadStats() {
    try {
      const stats = await api.getStats();
      const statItems = [];
      const categories = ['国内', '国际', '军事', '体育', '社会', '娱乐', '财经'];
      
      for (const cat of categories) {
        statItems.push({
          category: cat,
          count: stats.by_category[cat] || 0
        });
      }
      
      this.setData({
        stats,
        statItems
      });
    } catch (error) {
      console.error('加载统计数据失败:', error);
    }
  },

  onInput(e) {
    this.setData({
      inputText: e.detail.value
    });
  },

  clearInput() {
    this.setData({
      inputText: '',
      classifyResult: null,
      probList: []
    });
  },

  useSample(e) {
    const index = e.currentTarget.dataset.index;
    const sample = this.data.samples[index];
    this.setData({
      inputText: sample.text,
      classifyResult: null,
      probList: []
    });
  },

  async doClassify() {
    const text = this.data.inputText.trim();
    
    if (text.length < 10) {
      util.showToast('请输入至少10个字符');
      return;
    }

    this.setData({ classifying: true });
    util.showLoading('AI分析中...');

    try {
      const result = await api.classifyNews(text);
      
      const probList = [];
      const probListDisplay = [];
      const categoryColors = {
        '国内': '#1890ff',
        '国际': '#fa8c16',
        '军事': '#722ed1',
        '体育': '#52c41a',
        '社会': '#eb2f96',
        '娱乐': '#faad14',
        '财经': '#13c2c2'
      };

      let hasProbabilities = false;
      if (result.probabilities && Object.keys(result.probabilities).length > 0) {
        hasProbabilities = true;
        for (const [category, prob] of Object.entries(result.probabilities)) {
          probList.push({
            category,
            prob,
            percent: prob * 100,
            color: categoryColors[category] || '#1890ff'
          });
          probListDisplay.push({
            category,
            prob,
            percent: prob * 100,
            percentDisplay: (prob * 100).toFixed(1),
            color: categoryColors[category] || '#1890ff'
          });
        }
        probList.sort((a, b) => b.prob - a.prob);
        probListDisplay.sort((a, b) => b.prob - a.prob);
      }

      const resultDisplay = {
        ...result,
        categoryClass: util.getCategoryClass(result.category),
        confidenceDisplay: (result.confidence * 100).toFixed(1),
        confidencePercent: result.confidence * 100
      };

      const now = new Date();
      const resultTime = `${util.formatNumber(now.getHours())}:${util.formatNumber(now.getMinutes())}:${util.formatNumber(now.getSeconds())}`;

      this.setData({
        classifyResult: result,
        classifyResultDisplay: resultDisplay,
        probList,
        probListDisplay,
        hasProbabilities,
        resultTime
      });

      wx.vibrateShort({ type: 'light' });

    } catch (error) {
      console.error('分类失败:', error);
      util.showToast(error.message || '分类失败，请稍后重试');
    } finally {
      this.setData({ classifying: false });
      util.hideLoading();
    }
  },

  onShareAppMessage() {
    return {
      title: '新闻智能分类工具 - AI自动识别新闻分类',
      path: '/pages/tool/tool'
    };
  }
});
