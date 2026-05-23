const app = getApp();

function getBaseUrl() {
  return wx.getStorageSync('apiBaseUrl') || 'http://localhost:5000';
}

function request(options) {
  const { url, method = 'GET', data = {}, header = {} } = options;
  
  const baseUrl = getBaseUrl();
  const fullUrl = url.startsWith('http') ? url : `${baseUrl}${url}`;
  
  return new Promise((resolve, reject) => {
    wx.request({
      url: fullUrl,
      method,
      data,
      header: {
        'Content-Type': 'application/json',
        ...header
      },
      timeout: 10000,
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          if (res.data.code === 200) {
            resolve(res.data.data);
          } else {
            wx.showToast({
              title: res.data.message || '请求失败',
              icon: 'none',
              duration: 2000
            });
            reject(res.data);
          }
        } else {
          wx.showToast({
            title: `网络错误: ${res.statusCode}`,
            icon: 'none',
            duration: 2000
          });
          reject(res);
        }
      },
      fail: (err) => {
        console.error('请求失败:', err);
        wx.showToast({
          title: '网络连接失败，请检查后端服务是否启动',
          icon: 'none',
          duration: 3000
        });
        reject(err);
      }
    });
  });
}

const api = {
  getNewsList(params = {}) {
    return request({
      url: '/api/news',
      method: 'GET',
      data: params
    });
  },

  getNewsDetail(id) {
    return request({
      url: `/api/news/${id}`,
      method: 'GET'
    });
  },

  getCategories() {
    return request({
      url: '/api/categories',
      method: 'GET'
    });
  },

  getStats() {
    return request({
      url: '/api/stats',
      method: 'GET'
    });
  },

  classifyNews(text) {
    return request({
      url: '/api/classify',
      method: 'POST',
      data: { text }
    });
  },

  healthCheck() {
    return request({
      url: '/api/health',
      method: 'GET'
    });
  }
};

module.exports = api;
