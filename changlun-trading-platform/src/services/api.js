// API服务模块
// 提供与后端API的统一接口

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
    this.token = localStorage.getItem('session_token');
  }

  // 设置认证令牌
  setToken(token) {
    this.token = token;
    if (token) {
      localStorage.setItem('session_token', token);
    } else {
      localStorage.removeItem('session_token');
    }
  }

  // 获取认证令牌
  getToken() {
    return this.token || localStorage.getItem('session_token');
  }

  // 通用请求方法
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const token = this.getToken();

    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    try {
      const response = await fetch(url, config);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || `HTTP error! status: ${response.status}`);
      }

      return data;
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  // GET请求
  async get(endpoint, params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const url = queryString ? `${endpoint}?${queryString}` : endpoint;
    return this.request(url, { method: 'GET' });
  }

  // POST请求
  async post(endpoint, data = {}) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // PUT请求
  async put(endpoint, data = {}) {
    return this.request(endpoint, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // DELETE请求
  async delete(endpoint) {
    return this.request(endpoint, { method: 'DELETE' });
  }

  // 用户认证相关API
  async login(username, password) {
    const response = await this.post('/auth/login', { username, password });
    if (response.success && response.data.session_token) { // 修改这里
      this.setToken(response.data.session_token);
    }
    return response;
  }

  async register(userData) {
    return this.post('/auth/register', userData);
  }

  async logout() {
    try {
      await this.post('/auth/logout');
    } finally {
      this.setToken(null);
    }
  }

  async verifySession() {
    return this.get('/auth/verify-session');
  }

  // 仪表板相关API
  async getDashboardOverview() {
    return this.get('/dashboard/overview');
  }

  async getAlerts() {
    return this.get('/dashboard/alerts');
  }

  async getPerformance() {
    return this.get('/dashboard/performance');
  }

  async getQuickStats() {
    return this.get('/dashboard/quick-stats');
  }

  // 股票相关API
  async getSelectedStocks(params = {}) {
    return this.get('/selected-stocks', params);
  }

  async getTradingSignals(params = {}) {
    return this.get('/trading-signals', params);
  }

  async getStockDetail(stockCode) {
    return this.get(`/stocks/${stockCode}`);
  }

  async getKlineData(stockCode, frequency) {
    return this.get(`/stocks/${stockCode}/kline`, { frequency });
  }

  async getChanglunAnalysis(stockCode, frequency) {
    return this.get(`/stocks/${stockCode}/changlun-analysis`, { frequency });
  }

  async executeStockSelection() {
    return this.post('/daily-stock-selection');
  }

  // 会员相关API
  async getMembershipLevels() {
    return this.get('/membership/levels');
  }

  async getCurrentMembership() {
    return this.get('/membership/current');
  }

  async upgradeMembership(data) {
    return this.post('/membership/upgrade', data);
  }

  async getUserPreferences() {
    return this.get('/membership/preferences');
  }

  async updateUserPreferences(preferences) {
    return this.put('/membership/preferences', preferences);
  }

  async getMyStocks(params = {}) {
    return this.get('/membership/my-stocks', params);
  }

  async addMyStock(stockData) {
    return this.post('/membership/my-stocks', stockData);
  }

  async removeMyStock(stockId) {
    return this.delete(`/membership/my-stocks/${stockId}`);
  }

  // 通知相关API
  async getUserAlerts(params = {}) {
    return this.get('/notification/alerts', params);
  }

  async createAlert(alertData) {
    return this.post('/notification/alerts', alertData);
  }

  async updateAlert(alertId, data) {
    return this.put(`/notification/alerts/${alertId}`, data);
  }

  async deleteAlert(alertId) {
    return this.delete(`/notification/alerts/${alertId}`);
  }

  async getAlertTemplates() {
    return this.get('/notification/alert-templates');
  }

  async testNotification(type) {
    return this.post('/notification/test-notification', { type });
  }

  async sendSignalAlert(signalData) {
    return this.post('/notification/send-signal-alert', signalData);
  }

  async sendMarketSummary() {
    return this.post('/notification/send-market-summary');
  }

  async getNotificationStats() {
    return this.get('/notification/notification-stats');
  }

  async initDemoAlerts() {
    return this.post('/notification/init-demo-alerts');
  }
}

// 创建全局API服务实例
const apiService = new ApiService();

export default apiService;


