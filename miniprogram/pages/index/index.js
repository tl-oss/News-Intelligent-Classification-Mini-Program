const api = require('../../utils/api.js');
const util = require('../../utils/util.js');
const app = getApp();

Page({
  data: {
    categories: [],
    currentCategory: '全部',
    newsList: [],
    newsListDisplay: [],
    page: 1,
    pageSize: 10,
    totalPages: 1,
    total: 0,
    loading: false,
    loadingMore: false,
    hasMore: true,
    searchKeyword: ''
  },

  onLoad() {
    this.setData({
      categories: app.globalData.categories
    });
    this.loadNews();
  },

  onShow() {
    if (this.data.newsList.length > 0) {
      this.refreshNews();
    }
  },

  onPullDownRefresh() {
    this.refreshNews();
  },

  onReachBottom() {
    if (!this.data.loadingMore && this.data.hasMore) {
      this.loadMore();
    }
  },

  onSearchInput(e) {
    this.setData({
      searchKeyword: e.detail.value
    });
  },

  onSearchConfirm() {
    this.setData({
      page: 1,
      newsList: [],
      hasMore: true
    });
    this.loadNews();
  },

  clearSearch() {
    this.setData({
      searchKeyword: '',
      page: 1,
      newsList: [],
      hasMore: true
    });
    this.loadNews();
  },

  onCategoryChange(e) {
    const category = e.currentTarget.dataset.category;
    this.setData({
      currentCategory: category,
      page: 1,
      newsList: [],
      hasMore: true
    });
    this.loadNews();
  },

  async loadNews() {
    if (this.data.loading) return;
    
    this.setData({ loading: true });
    util.showLoading('加载中...');

    try {
      const params = {
        page: this.data.page,
        page_size: this.data.pageSize
      };

      if (this.data.currentCategory !== '全部') {
        params.category = this.data.currentCategory;
      }

      if (this.data.searchKeyword) {
        params.keyword = this.data.searchKeyword;
      }

      const result = await api.getNewsList(params);
      
      const newList = result.list.map(item => ({
        ...item,
        _createTime: Date.now()
      }));
      
      const newListDisplay = newList.map(item => ({
        ...item,
        categoryClass: util.getCategoryClass(item.category),
        timeAgoDisplay: util.timeAgo(item.publish_time || item.created_at)
      }));

      this.setData({
        newsList: this.data.page === 1 ? newList : [...this.data.newsList, ...newList],
        newsListDisplay: this.data.page === 1 ? newListDisplay : [...this.data.newsListDisplay, ...newListDisplay],
        totalPages: result.total_pages,
        total: result.total,
        hasMore: result.page < result.total_pages
      });

    } catch (error) {
      console.error('加载新闻失败:', error);
    } finally {
      this.setData({ loading: false });
      util.hideLoading();
      wx.stopPullDownRefresh();
    }
  },

  async loadMore() {
    if (this.data.loadingMore || !this.data.hasMore) return;
    
    this.setData({ 
      loadingMore: true,
      page: this.data.page + 1
    });

    try {
      const params = {
        page: this.data.page,
        page_size: this.data.pageSize
      };

      if (this.data.currentCategory !== '全部') {
        params.category = this.data.currentCategory;
      }

      if (this.data.searchKeyword) {
        params.keyword = this.data.searchKeyword;
      }

      const result = await api.getNewsList(params);
      
      const newList = result.list.map(item => ({
        ...item,
        _createTime: Date.now()
      }));
      
      const newListDisplay = newList.map(item => ({
        ...item,
        categoryClass: util.getCategoryClass(item.category),
        timeAgoDisplay: util.timeAgo(item.publish_time || item.created_at)
      }));

      this.setData({
        newsList: [...this.data.newsList, ...newList],
        newsListDisplay: [...this.data.newsListDisplay, ...newListDisplay],
        totalPages: result.total_pages,
        total: result.total,
        hasMore: result.page < result.total_pages
      });

    } catch (error) {
      console.error('加载更多失败:', error);
      this.setData({ page: this.data.page - 1 });
    } finally {
      this.setData({ loadingMore: false });
    }
  },

  async refreshNews() {
    this.setData({
      page: 1,
      newsList: [],
      hasMore: true
    });
    await this.loadNews();
  },

  goToDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/detail/detail?id=${id}`
    });
  },

  onShareAppMessage() {
    return {
      title: '新闻智能分类 - 最新资讯',
      path: '/pages/index/index'
    };
  }
});
