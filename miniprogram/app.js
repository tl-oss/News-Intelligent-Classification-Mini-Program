App({
  onLaunch() {
    console.log('新闻智能分类小程序启动');
    
    const sysInfo = wx.getSystemInfoSync();
    this.globalData.statusBarHeight = sysInfo.statusBarHeight || 20;
    this.globalData.windowWidth = sysInfo.windowWidth;
    this.globalData.windowHeight = sysInfo.windowHeight;
    
    if (!wx.getStorageSync('apiBaseUrl')) {
      wx.setStorageSync('apiBaseUrl', 'http://localhost:5000');
    }
  },

  globalData: {
    statusBarHeight: 20,
    windowWidth: 375,
    windowHeight: 667,
    categories: ['全部', '国内', '国际', '军事', '体育', '社会', '娱乐', '财经']
  }
})
