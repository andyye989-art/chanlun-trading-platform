import React, { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import Dashboard from './components/Dashboard';
import StockList from './components/StockList';
import KLineChart from './components/KLineChart';
import Login from './components/Login';
import apiService from './services/api';
import { 
  BarChart3, 
  TrendingUp, 
  Users, 
  Settings, 
  Bell,
  Menu,
  X,
  LogOut
} from 'lucide-react';
import './App.css';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [selectedStock, setSelectedStock] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  useEffect(() => {
    // 检查是否已登录
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      const token = apiService.getToken();
      if (token) {
        const response = await apiService.verifySession();
        if (response.success) {
          setUser(response.data.user);
        } else {
          apiService.setToken(null);
        }
      }
    } catch (error) {
      console.error('验证登录状态失败:', error);
      apiService.setToken(null);
    } finally {
      setLoading(false);
    }
  };

  const handleLoginSuccess = (userData) => {
    setUser(userData);
  };

  const handleLogout = async () => {
    try {
      await apiService.logout();
    } catch (error) {
      console.error('登出失败:', error);
    } finally {
      setUser(null);
    }
  };

  const handleStockSelect = (stock) => {
    setSelectedStock(stock);
    setActiveTab('analysis');
  };

  const getMembershipLevelName = (level) => {
    const levelMap = {
      'free': '免费用户',
      'basic': '基础会员',
      'pro': '高级会员',
      'premium': '至尊会员'
    };
    return levelMap[level] || '未知等级';
  };

  const navigation = [
    { id: 'dashboard', name: '仪表板', icon: BarChart3 },
    { id: 'stocks', name: '股票池', icon: TrendingUp },
    { id: 'analysis', name: '技术分析', icon: BarChart3 },
    { id: 'alerts', name: '预警设置', icon: Bell },
    { id: 'account', name: '账户管理', icon: Users },
    { id: 'settings', name: '系统设置', icon: Settings },
  ];

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">加载中...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* 顶部导航栏 */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-40">
        <div className="px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* 左侧：Logo和标题 */}
            <div className="flex items-center space-x-4">
              <Button
                variant="ghost"
                size="sm"
                className="lg:hidden"
                onClick={() => setSidebarOpen(!sidebarOpen)}
              >
                {sidebarOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
              </Button>
              <div className="flex items-center space-x-3">
                <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
                  <BarChart3 className="w-5 h-5 text-white" />
                </div>
                <div>
                  <h1 className="text-xl font-bold text-gray-900">缠论交易平台</h1>
                  <p className="text-xs text-gray-500 hidden sm:block">智能A股分析系统</p>
                </div>
              </div>
            </div>

            {/* 右侧：用户信息和通知 */}
            <div className="flex items-center space-x-4">
              <Button variant="ghost" size="sm" className="relative">
                <Bell className="w-5 h-5" />
                <Badge className="absolute -top-1 -right-1 w-5 h-5 p-0 flex items-center justify-center text-xs">
                  3
                </Badge>
              </Button>
              <div className="flex items-center space-x-2">
                <Badge variant={user.membership_level === 'premium' ? 'default' : 'secondary'}>
                  {getMembershipLevelName(user.membership_level)}
                </Badge>
                <div className="hidden sm:block">
                  <p className="text-sm font-medium text-gray-900">{user.real_name || user.username}</p>
                  <p className="text-xs text-gray-500">到期: {user.membership_end_date}</p>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleLogout}
                  className="text-gray-500 hover:text-gray-700"
                >
                  <LogOut className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* 侧边栏 */}
        <aside className={`
          fixed inset-y-0 left-0 z-30 w-64 bg-white border-r border-gray-200 transform transition-transform duration-300 ease-in-out lg:translate-x-0 lg:static lg:inset-0
          ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}
        `}>
          <div className="flex flex-col h-full pt-16 lg:pt-0">
            <nav className="flex-1 px-4 py-6 space-y-2">
              {navigation.map((item) => {
                const Icon = item.icon;
                return (
                  <Button
                    key={item.id}
                    variant={activeTab === item.id ? 'default' : 'ghost'}
                    className="w-full justify-start"
                    onClick={() => {
                      setActiveTab(item.id);
                      setSidebarOpen(false);
                    }}
                  >
                    <Icon className="w-5 h-5 mr-3" />
                    {item.name}
                  </Button>
                );
              })}
            </nav>
            
            {/* 底部信息 */}
            <div className="p-4 border-t border-gray-200">
              <div className="text-xs text-gray-500 space-y-1">
                <p>版本: v1.0.0</p>
                <p>数据更新: 实时</p>
                <p>© 2025 缠论交易平台</p>
              </div>
            </div>
          </div>
        </aside>

        {/* 遮罩层 */}
        {sidebarOpen && (
          <div 
            className="fixed inset-0 z-20 bg-black bg-opacity-50 lg:hidden"
            onClick={() => setSidebarOpen(false)}
          />
        )}

        {/* 主内容区域 */}
        <main className="flex-1 lg:ml-0">
          <div className="p-4 sm:p-6 lg:p-8">
            {/* 仪表板 */}
            {activeTab === 'dashboard' && (
              <div>
                <div className="mb-6">
                  <h2 className="text-2xl font-bold text-gray-900">仪表板</h2>
                  <p className="text-gray-600">实时市场概览和个人交易统计</p>
                </div>
                <Dashboard user={user} />
              </div>
            )}

            {/* 股票池 */}
            {activeTab === 'stocks' && (
              <div>
                <div className="mb-6">
                  <h2 className="text-2xl font-bold text-gray-900">股票池</h2>
                  <p className="text-gray-600">基于缠论技术分析的智能选股结果</p>
                </div>
                <StockList onStockSelect={handleStockSelect} />
              </div>
            )}

            {/* 技术分析 */}
            {activeTab === 'analysis' && (
              <div>
                <div className="mb-6">
                  <h2 className="text-2xl font-bold text-gray-900">技术分析</h2>
                  <p className="text-gray-600">
                    {selectedStock ? 
                      `${selectedStock.code} ${selectedStock.name} 的缠论技术分析` : 
                      '选择股票进行详细的缠论技术分析'
                    }
                  </p>
                </div>
                {selectedStock ? (
                  <KLineChart 
                    stockCode={selectedStock.code} 
                    stockName={selectedStock.name} 
                  />
                ) : (
                  <Card>
                    <CardContent className="flex items-center justify-center h-64">
                      <div className="text-center">
                        <BarChart3 className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                        <h3 className="text-lg font-medium text-gray-900 mb-2">选择股票进行分析</h3>
                        <p className="text-gray-500 mb-4">请从股票池中选择一只股票查看详细的技术分析</p>
                        <Button onClick={() => setActiveTab('stocks')}>
                          前往股票池
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                )}
              </div>
            )}

            {/* 预警设置 */}
            {activeTab === 'alerts' && (
              <div>
                <div className="mb-6">
                  <h2 className="text-2xl font-bold text-gray-900">预警设置</h2>
                  <p className="text-gray-600">配置买卖点提醒和风险预警</p>
                </div>
                <Card>
                  <CardHeader>
                    <CardTitle>预警功能</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-center py-12">
                      <Bell className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                      <h3 className="text-lg font-medium text-gray-900 mb-2">预警设置功能</h3>
                      <p className="text-gray-500">此功能正在开发中，敬请期待</p>
                    </div>
                  </CardContent>
                </Card>
              </div>
            )}

            {/* 账户管理 */}
            {activeTab === 'account' && (
              <div>
                <div className="mb-6">
                  <h2 className="text-2xl font-bold text-gray-900">账户管理</h2>
                  <p className="text-gray-600">会员信息和订阅管理</p>
                </div>
                <Card>
                  <CardHeader>
                    <CardTitle>账户信息</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="text-sm font-medium text-gray-500">用户名</label>
                          <p className="text-lg font-medium">{user.username}</p>
                        </div>
                        <div>
                          <label className="text-sm font-medium text-gray-500">真实姓名</label>
                          <p className="text-lg font-medium">{user.real_name || '未设置'}</p>
                        </div>
                        <div>
                          <label className="text-sm font-medium text-gray-500">邮箱</label>
                          <p className="text-lg font-medium">{user.email}</p>
                        </div>
                        <div>
                          <label className="text-sm font-medium text-gray-500">会员等级</label>
                          <p className="text-lg font-medium">{getMembershipLevelName(user.membership_level)}</p>
                        </div>
                        <div>
                          <label className="text-sm font-medium text-gray-500">注册时间</label>
                          <p className="text-lg font-medium">{new Date(user.created_at).toLocaleDateString()}</p>
                        </div>
                        <div>
                          <label className="text-sm font-medium text-gray-500">会员到期</label>
                          <p className="text-lg font-medium">{user.membership_end_date}</p>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            )}

            {/* 系统设置 */}
            {activeTab === 'settings' && (
              <div>
                <div className="mb-6">
                  <h2 className="text-2xl font-bold text-gray-900">系统设置</h2>
                  <p className="text-gray-600">个性化配置和系统参数</p>
                </div>
                <Card>
                  <CardHeader>
                    <CardTitle>系统配置</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-center py-12">
                      <Settings className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                      <h3 className="text-lg font-medium text-gray-900 mb-2">系统设置功能</h3>
                      <p className="text-gray-500">此功能正在开发中，敬请期待</p>
                    </div>
                  </CardContent>
                </Card>
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;

