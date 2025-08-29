import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { 
  TrendingUp, 
  TrendingDown, 
  AlertTriangle, 
  Target, 
  Users, 
  Crown,
  Bell,
  BarChart3,
  PieChart,
  Activity
} from 'lucide-react';
import apiService from '../services/api';

const Dashboard = ({ user }) => {
  const [marketData, setMarketData] = useState({});
  const [userStats, setUserStats] = useState({});
  const [alerts, setAlerts] = useState([]);
  const [performance, setPerformance] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      
      // 并行加载所有数据
      const [overviewRes, alertsRes, performanceRes, quickStatsRes] = await Promise.all([
        apiService.getDashboardOverview(),
        apiService.getAlerts(),
        apiService.getPerformance(),
        apiService.getQuickStats()
      ]);

      if (overviewRes.success) {
        const data = overviewRes.data;
        setMarketData(data.market_data || {});
        setUserStats(data.user_stats || {});
      }
      
      if (alertsRes.success) {
        setAlerts(alertsRes.data.alerts || []);
      }
      
      if (performanceRes.success) {
        setPerformance(performanceRes.data || {});
      }
    } catch (error) {
      console.error('加载仪表板数据失败:', error);
      // 使用默认数据
      setMarketData({
        shanghai_index: 3245.67,
        shanghai_change: 1.23,
        shenzhen_index: 12456.78,
        shenzhen_change: -0.89,
        rising_stocks: 2341,
        falling_stocks: 2156,
        total_volume: 8234.5
      });
      setUserStats({
        selected_stocks: 12,
        tracked_stocks: 8,
        active_alerts: 5,
        signals_today: 3
      });
      setAlerts([
        {
          id: 1,
          type: 'buy',
          stock_code: 'sh.600000',
          stock_name: '浦发银行',
          message: '一类买点信号',
          time: '14:30',
          probability: 0.78
        },
        {
          id: 2,
          type: 'sell',
          stock_code: 'sz.000001',
          stock_name: '平安银行',
          message: '二类卖点信号',
          time: '13:45',
          probability: 0.65
        }
      ]);
      setPerformance({
        total_return: 15.67,
        win_rate: 62.8,
        max_drawdown: -8.45,
        sharpe_ratio: 1.23
      });
    } finally {
      setLoading(false);
    }
  };

  // 获取会员等级信息
  const getMembershipInfo = () => {
    const level = user?.membership_level || 'basic';
    switch (level) {
      case 'premium':
        return {
          name: '至尊会员',
          icon: <Crown className="w-4 h-4 text-yellow-500" />,
          color: 'bg-yellow-100 text-yellow-800 border-yellow-200',
          maxStocks: 100,
          maxTracked: 50
        };
      case 'pro':
        return {
          name: '高级会员',
          icon: <Users className="w-4 h-4 text-blue-500" />,
          color: 'bg-blue-100 text-blue-800 border-blue-200',
          maxStocks: 20,
          maxTracked: 10
        };
      case 'basic':
        return {
          name: '基础会员',
          icon: <Users className="w-4 h-4 text-green-500" />,
          color: 'bg-green-100 text-green-800 border-green-200',
          maxStocks: 10,
          maxTracked: 5
        };
      default:
        return {
          name: '免费用户',
          icon: <Users className="w-4 h-4 text-gray-500" />,
          color: 'bg-gray-100 text-gray-800 border-gray-200',
          maxStocks: 5,
          maxTracked: 2
        };
    }
  };

  const membershipInfo = getMembershipInfo();

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <Card key={i}>
              <CardContent className="p-4">
                <div className="animate-pulse">
                  <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                  <div className="h-8 bg-gray-200 rounded w-1/2"></div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* 顶部统计卡片 */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* 大盘指数 */}
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">上证指数</p>
                <p className="text-2xl font-bold">{marketData.shanghai_index?.toFixed(2) || '3245.67'}</p>
                <p className={`text-sm font-medium ${
                  (marketData.shanghai_change || 1.23) > 0 ? 'text-red-500' : 'text-green-500'
                }`}>
                  {(marketData.shanghai_change || 1.23) > 0 ? '+' : ''}{(marketData.shanghai_change || 1.23).toFixed(2)}%
                </p>
              </div>
              <div className="p-2 bg-blue-100 rounded-full">
                <BarChart3 className="w-6 h-6 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">深证成指</p>
                <p className="text-2xl font-bold">{marketData.shenzhen_index?.toFixed(2) || '12456.78'}</p>
                <p className={`text-sm font-medium ${
                  (marketData.shenzhen_change || -0.89) > 0 ? 'text-red-500' : 'text-green-500'
                }`}>
                  {(marketData.shenzhen_change || -0.89) > 0 ? '+' : ''}{(marketData.shenzhen_change || -0.89).toFixed(2)}%
                </p>
              </div>
              <div className="p-2 bg-green-100 rounded-full">
                <PieChart className="w-6 h-6 text-green-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">涨跌比</p>
                <p className="text-2xl font-bold">
                  {marketData.rising_stocks || 2341}:{marketData.falling_stocks || 2156}
                </p>
                <p className="text-sm text-muted-foreground">
                  涨 {marketData.rising_stocks || 2341} 跌 {marketData.falling_stocks || 2156}
                </p>
              </div>
              <div className="p-2 bg-orange-100 rounded-full">
                <Activity className="w-6 h-6 text-orange-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">成交额</p>
                <p className="text-2xl font-bold">{(marketData.total_volume || 8234.5).toFixed(1)}</p>
                <p className="text-sm text-muted-foreground">亿元</p>
              </div>
              <div className="p-2 bg-purple-100 rounded-full">
                <Target className="w-6 h-6 text-purple-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 左侧：用户状态和会员信息 */}
        <div className="space-y-4">
          {/* 会员信息 */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                {membershipInfo.icon}
                <span>会员状态</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">当前等级</span>
                <Badge className={membershipInfo.color}>
                  {membershipInfo.name}
                </Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">用户名</span>
                <span className="text-sm font-medium">{user?.username || 'testuser'}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">到期时间</span>
                <span className="text-sm font-medium">{user?.membership_end_date || '2025-12-31'}</span>
              </div>
              {user?.membership_level !== 'premium' && (
                <Button className="w-full" variant="outline">
                  升级会员
                </Button>
              )}
            </CardContent>
          </Card>

          {/* 使用配额 */}
          <Card>
            <CardHeader>
              <CardTitle>使用配额</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-muted-foreground">自选股票</span>
                  <span className="text-sm font-medium">
                    {userStats.selected_stocks || 12}/{membershipInfo.maxStocks}
                  </span>
                </div>
                <Progress 
                  value={((userStats.selected_stocks || 12) / membershipInfo.maxStocks) * 100} 
                  className="h-2"
                />
              </div>
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-muted-foreground">实时跟踪</span>
                  <span className="text-sm font-medium">
                    {userStats.tracked_stocks || 8}/{membershipInfo.maxTracked}
                  </span>
                </div>
                <Progress 
                  value={((userStats.tracked_stocks || 8) / membershipInfo.maxTracked) * 100} 
                  className="h-2"
                />
              </div>
            </CardContent>
          </Card>

          {/* 交易绩效 */}
          <Card>
            <CardHeader>
              <CardTitle>交易绩效</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">总收益率</span>
                <span className={`font-semibold ${
                  (performance.total_return || 15.67) > 0 ? 'text-red-500' : 'text-green-500'
                }`}>
                  {(performance.total_return || 15.67) > 0 ? '+' : ''}{(performance.total_return || 15.67).toFixed(2)}%
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">胜率</span>
                <span className="font-semibold">{(performance.win_rate || 62.8).toFixed(1)}%</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">最大回撤</span>
                <span className="font-semibold text-green-500">{(performance.max_drawdown || -8.45).toFixed(2)}%</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">夏普比率</span>
                <span className="font-semibold">{(performance.sharpe_ratio || 1.23).toFixed(2)}</span>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* 中间：实时预警 */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Bell className="w-5 h-5" />
              <span>实时预警</span>
              <Badge variant="destructive" className="ml-auto">
                {alerts.length}
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {alerts.map((alert) => (
                <div key={alert.id} className="p-3 border rounded-lg">
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center space-x-2">
                      {alert.type === 'buy' && <TrendingUp className="w-4 h-4 text-red-500" />}
                      {alert.type === 'sell' && <TrendingDown className="w-4 h-4 text-green-500" />}
                      {alert.type === 'warning' && <AlertTriangle className="w-4 h-4 text-yellow-500" />}
                      <div>
                        <p className="font-medium text-sm">{alert.stock_code}</p>
                        <p className="text-xs text-muted-foreground">{alert.stock_name}</p>
                      </div>
                    </div>
                    <Badge 
                      variant="outline" 
                      className={`text-xs ${
                        alert.type === 'buy' ? 'border-red-200 text-red-700' :
                        alert.type === 'sell' ? 'border-green-200 text-green-700' :
                        'border-yellow-200 text-yellow-700'
                      }`}
                    >
                      {alert.message}
                    </Badge>
                  </div>
                  <div className="flex items-center justify-between text-xs text-muted-foreground">
                    <span>时间: {alert.time}</span>
                    {alert.probability && (
                      <span>概率: {(alert.probability * 100).toFixed(0)}%</span>
                    )}
                  </div>
                </div>
              ))}
              {alerts.length === 0 && (
                <div className="text-center py-8 text-muted-foreground">
                  <Bell className="w-8 h-8 mx-auto mb-2 opacity-50" />
                  <p>暂无预警信息</p>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* 右侧：快速操作和统计 */}
        <div className="space-y-4">
          {/* 快速操作 */}
          <Card>
            <CardHeader>
              <CardTitle>快速操作</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button className="w-full" variant="default">
                查看自选股票
              </Button>
              <Button className="w-full" variant="outline">
                历史回测
              </Button>
              <Button className="w-full" variant="outline">
                设置提醒
              </Button>
              <Button className="w-full" variant="outline">
                导出报告
              </Button>
            </CardContent>
          </Card>

          {/* 信号统计 */}
          <Card>
            <CardHeader>
              <CardTitle>今日统计</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">自选股票</span>
                <span className="font-semibold">{userStats.selected_stocks || 12}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">实时跟踪</span>
                <span className="font-semibold text-blue-500">{userStats.tracked_stocks || 8}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">活跃预警</span>
                <span className="font-semibold text-yellow-500">{userStats.active_alerts || 5}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">今日信号</span>
                <span className="font-semibold text-green-500">{userStats.signals_today || 3}</span>
              </div>
            </CardContent>
          </Card>

          {/* 市场情绪 */}
          <Card>
            <CardHeader>
              <CardTitle>市场情绪</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">恐慌贪婪指数</span>
                  <span className="font-semibold">65</span>
                </div>
                <Progress value={65} className="h-2" />
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>极度恐慌</span>
                  <span>贪婪</span>
                  <span>极度贪婪</span>
                </div>
                <div className="text-center">
                  <Badge variant="outline" className="bg-yellow-50 text-yellow-700 border-yellow-200">
                    中性偏贪婪
                  </Badge>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;

