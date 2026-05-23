const api = require('../../utils/api.js');
const util = require('../../utils/util.js');

Page({
  data: {
    newsId: null,
    newsDetail: null,
    newsDetailDisplay: null,
    loading: true,
    error: null,
    classifying: false,
    classifyResult: null,
    classifyResultDisplay: null,
    probList: [],
    probListDisplay: [],
    hasProbabilities: false
  },

  onLoad(options) {
    if (options.id) {
      this.setData({ newsId: parseInt(options.id) });
      this.loadDetail();
    } else {
      this.setData({
        loading: false,
        error: '缺少新闻ID参数'
      });
    }
  },

  async loadDetail() {
    this.setData({ loading: true, error: null });
    util.showLoading('加载中...');

    try {
      const detail = await api.getNewsDetail(this.data.newsId);
      
      const detailDisplay = {
        ...detail,
        categoryClass: util.getCategoryClass(detail.category),
        publishTimeDisplay: util.formatTime(detail.publish_time || detail.created_at)
      };
      
      this.setData({
        newsDetail: detail,
        newsDetailDisplay: detailDisplay,
        loading: false
      });
    } catch (error) {
      console.error('加载详情失败:', error);
      this.setData({
        loading: false,
        error: error.message || '加载失败，请稍后重试'
      });
    } finally {
      util.hideLoading();
    }
  },

  retryLoad() {
    this.loadDetail();
  },

  async classifyThis() {
    if (!this.data.newsDetail || this.data.classifying) return;

    this.setData({ classifying: true });
    util.showLoading('分析中...');

    try {
      const text = this.data.newsDetail.title + '\n' + this.data.newsDetail.content;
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
        confidenceDisplay: (result.confidence * 100).toFixed(1)
      };

      this.setData({
        classifyResult: result,
        classifyResultDisplay: resultDisplay,
        probList,
        probListDisplay,
        hasProbabilities
      });

      util.showToast('分类完成', 'success');

    } catch (error) {
      console.error('分类失败:', error);
      util.showToast(error.message || '分类失败');
    } finally {
      this.setData({ classifying: false });
      util.hideLoading();
    }
  },

  onShareAppMessage() {
    return {
      title: this.data.newsDetail ? this.data.newsDetail.title : '新闻智能分类',
      path: `/pages/detail/detail?id=${this.data.newsId}`
    };
  }
});
