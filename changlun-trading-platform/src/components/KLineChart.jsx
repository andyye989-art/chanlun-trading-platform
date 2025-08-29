import React, { useState, useEffect, useRef } from 'react';
import {
  ComposedChart,
  Line,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceArea,
  ReferenceDot,
  ReferenceLine
} from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';
import apiService from '../services/api';

const KLineChart = ({ stockCode = 'sh.600000', stockName = '浦发银行' }) => {
  const [timeframe, setTimeframe] = useState('1d');
  const [klineData, setKlineData] = useState([]);
  const [changLunData, setChangLunData] = useState({
    fenxings: [],
    bis: [],
    line_segments: [],
    zhongshus: [],
    trend_type: '盘整',
    trading_signals: []
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchKlineAndChangLunData();
  }, [stockCode, timeframe]);

  const fetchKlineAndChangLunData = async () => {
    setLoading(true);
    setError(null);
    try {
      const klineRes = await apiService.getKlineData(stockCode, timeframe);
      const changLunRes = await apiService.getChanglunAnalysis(stockCode, timeframe);

      if (klineRes.success && changLunRes.success) {
        const formattedKline = klineRes.data.kline_data.map(item => ({
          ...item,
          date: item.date,
          isRising: item.close >= item.open,
          macd_histogram: item.macd, // Use macd as histogram
          macd_dif: item.dif,
          macd_dea: item.dea
        }));
        setKlineData(formattedKline);
        setChangLunData(changLunRes.data);
      } else {
        setError(klineRes.message || changLunRes.message || '获取数据失败');
      }
    } catch (err) {
      console.error('Error fetching data:', err);
      setError('加载数据时发生错误');
    } finally {
      setLoading(false);
    }
  };

  // 自定义K线图形组件
  const CustomCandlestick = (props) => {
    const { x, y, width, height, fill, payload } = props;
    const { open, close, high, low } = payload;
    const isRising = close >= open;
    const color = isRising ? '#ef4444' : '#22c55e'; // 红涨绿跌（中国习惯）

    // 计算K线实体和影线的高度和位置
    const bodyHeight = Math.abs(close - open);
    const bodyY = Math.min(open, close);

    // 确保影线和实体在图表范围内
    const scaleY = (value) => y + (high - value) * (height / (high - low));

    return (
      <g>
        {/* 影线 */}
        <line
          x1={x + width / 2}
          y1={scaleY(high)}
          x2={x + width / 2}
          y2={scaleY(low)}
          stroke={color}
          strokeWidth={1}
        />
        {/* 实体 */}
        <rect
          x={x}
          y={scaleY(Math.max(open, close))}
          width={width}
          height={bodyHeight * (height / (high - low)) || 1}
          fill={color}
          stroke={color}
        />
      </g>
    );
  };

  // 获取趋势图标
  const getTrendIcon = (trendType) => {
    switch (trendType) {
      case '上涨':
        return <TrendingUp className="w-4 h-4 text-red-500" />;
      case '下跌':
        return <TrendingDown className="w-4 h-4 text-green-500" />;
      default:
        return <Minus className="w-4 h-4 text-gray-500" />;
    }
  };

  // 获取信号颜色
  const getSignalColor = (signalType) => {
    if (signalType.includes('买')) {
      return 'bg-red-100 text-red-800 border-red-200';
    } else {
      return 'bg-green-100 text-green-800 border-green-200';
    }
  };

  if (loading) {
    return <div className="text-center py-8">加载中...</div>;
  }

  if (error) {
    return <div className="text-center py-8 text-red-500">错误: {error}</div>;
  }

  return (
    <div className="space-y-4">
      {/* 股票信息和控制面板 */}
      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <CardTitle className="text-xl font-bold">{stockCode}</CardTitle>
              <span className="text-lg text-muted-foreground">{stockName}</span>
              <div className="flex items-center space-x-1">
                {getTrendIcon(changLunData.trend_type)}
                <span className="text-sm font-medium">{changLunData.trend_type}</span>
              </div>
            </div>
            <div className="flex space-x-2">
              {['1m', '5m', '30m', '1d', '1w', '1M'].map((tf) => (
                <Button
                  key={tf}
                  variant={timeframe === tf ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setTimeframe(tf)}
                  className="text-xs"
                >
                  {tf}
                </Button>
              ))}
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-4 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">最新价:</span>
              <span className="ml-2 font-semibold text-lg">
                {klineData.length > 0 ? klineData[klineData.length - 1].close : '--'}
              </span>
            </div>
            <div>
              <span className="text-muted-foreground">涨跌幅:</span>
              <span className="ml-2 font-semibold text-red-500">
                {klineData.length > 0 ? 
                  ((klineData[klineData.length - 1].close - klineData[klineData.length - 1].open) / klineData[klineData.length - 1].open * 100).toFixed(2) : '--'}
                %
              </span>
            </div>
            <div>
              <span className="text-muted-foreground">成交量:</span>
              <span className="ml-2 font-semibold">
                {klineData.length > 0 ? (klineData[klineData.length - 1].volume / 10000).toFixed(2) : '--'}万手
              </span>
            </div>
            <div>
              <span className="text-muted-foreground">换手率:</span>
              <span className="ml-2 font-semibold">1.23%</span> {/* 模拟数据中没有换手率，暂时固定 */}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* K线图表 */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">K线图 & 缠论分析</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-96">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={klineData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis 
                  dataKey="date" 
                  tick={{ fontSize: 12 }}
                  interval="preserveStartEnd"
                  minTickGap={30}
                />
                <YAxis 
                  yAxisId="price"
                  domain={['dataMin - 0.5', 'dataMax + 0.5']}
                  tick={{ fontSize: 12 }}
                  orientation="left"
                />
                <Tooltip 
                  content={({ active, payload, label }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="bg-white p-3 border rounded shadow-lg">
                          <p className="font-semibold">{label}</p>
                          <p className="text-sm">开盘: <span className="font-medium">{data.open}</span></p>
                          <p className="text-sm">最高: <span className="font-medium text-red-500">{data.high}</span></p>
                          <p className="text-sm">最低: <span className="font-medium text-green-500">{data.low}</span></p>
                          <p className="text-sm">收盘: <span className="font-medium">{data.close}</span></p>
                          <p className="text-sm">成交量: <span className="font-medium">{(data.volume / 10000).toFixed(0)}万</span></p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Legend />
                
                {/* K线图 */}
                <Bar 
                  yAxisId="price"
                  dataKey="open"
                  barSize={0} // 隐藏默认的Bar，使用自定义的CustomCandlestick
                  shape={<CustomCandlestick />}
                />

                {/* 移动平均线 */}
                <Line 
                  yAxisId="price"
                  type="monotone" 
                  dataKey="ma5" 
                  stroke="#8884d8" 
                  strokeWidth={1}
                  dot={false}
                  name="MA5"
                />
                <Line 
                  yAxisId="price"
                  type="monotone" 
                  dataKey="ma10" 
                  stroke="#82ca9d" 
                  strokeWidth={1}
                  dot={false}
                  name="MA10"
                />
                <Line 
                  yAxisId="price"
                  type="monotone" 
                  dataKey="ma20" 
                  stroke="#ffc658" 
                  strokeWidth={1}
                  dot={false}
                  name="MA20"
                />

                {/* 缠论分型 */}
                {changLunData.fenxings.map((fenxing, index) => {
                  const klineItem = klineData.find(d => d.date === fenxing.date); // 使用fenxing.date
                  if (!klineItem) return null;
                  const price = fenxing.type === 'top' ? klineItem.high : klineItem.low; // 使用fenxing.type
                  return (
                    <ReferenceDot
                      key={`fenxing-${index}`}
                      x={fenxing.date}
                      y={price}
                      yAxisId="price"
                      r={5}
                      fill={fenxing.type === 'top' ? 'red' : 'green'}
                      stroke="#fff"
                      strokeWidth={1}
                      isFront={true}
                    />
                  );
                })}

                {/* 缠论笔 */}
                {changLunData.bis.map((bi, index) => {
                  const startKline = klineData.find(d => d.date === bi.start_date);
                  const endKline = klineData.find(d => d.date === bi.end_date);
                  if (!startKline || !endKline) return null;
                  return (
                    <ReferenceLine
                      key={`bi-${index}`}
                      x1={bi.start_date}
                      y1={bi.start_price}
                      x2={bi.end_date}
                      y2={bi.end_price}
                      yAxisId="price"
                      stroke={bi.type === 'up' ? 'red' : 'green'} // 使用bi.type
                      strokeWidth={2}
                      strokeDasharray="5 5"
                      isFront={true}
                    />
                  );
                })}

                {/* 缠论线段 */}
                {changLunData.line_segments.map((segment, index) => {
                  const startKline = klineData.find(d => d.date === segment.start_date);
                  const endKline = klineData.find(d => d.date === segment.end_date);
                  if (!startKline || !endKline) return null;
                  return (
                    <ReferenceLine
                      key={`segment-${index}`}
                      x1={segment.start_date}
                      y1={segment.start_price}
                      x2={segment.end_date}
                      y2={segment.end_price}
                      yAxisId="price"
                      stroke={segment.type === 'up' ? 'red' : 'green'} // 使用segment.type
                      strokeWidth={3}
                      isFront={true}
                    />
                  );
                })}

                {/* 缠论中枢 */}
                {changLunData.zhongshus.map((zhongshu, index) => {
                  const startKline = klineData.find(d => d.date === zhongshu.start_date);
                  const endKline = klineData.find(d => d.date === zhongshu.end_date);
                  if (!startKline || !endKline) return null;
                  return (
                    <ReferenceArea
                      key={`zhongshu-${index}`}
                      x1={zhongshu.start_date}
                      x2={zhongshu.end_date}
                      y1={zhongshu.low}
                      y2={zhongshu.high}
                      yAxisId="price"
                      fill="#8884d8"
                      fillOpacity={0.2}
                      stroke="#8884d8"
                      strokeOpacity={0.6}
                      isFront={true}
                    />
                  );
                })}

                {/* 交易信号 */}
                {changLunData.trading_signals.map((signal, index) => {
                  const klineItem = klineData.find(d => d.date === signal.date);
                  if (!klineItem) return null;
                  const yPos = signal.signal_type.includes('买') ? klineItem.low - 0.2 : klineItem.high + 0.2;
                  return (
                    <ReferenceDot
                      key={`signal-${index}`}
                      x={signal.date}
                      y={yPos}
                      yAxisId="price"
                      r={6}
                      fill={signal.signal_type.includes('买') ? 'red' : 'green'}
                      stroke="#fff"
                      strokeWidth={1}
                      isFront={true}
                    >
                      <text x={signal.date} y={yPos} dy={signal.signal_type.includes('买') ? 15 : -10} textAnchor="middle" fill={signal.signal_type.includes('买') ? 'red' : 'green'} fontSize={10}>
                        {signal.signal_type}
                      </text>
                    </ReferenceDot>
                  );
                })}

              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>

      {/* 成交量图表 */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">成交量</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-32">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={klineData} margin={{ top: 10, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis 
                  dataKey="date" 
                  tick={{ fontSize: 12 }}
                  interval="preserveStartEnd"
                  minTickGap={30}
                />
                <YAxis 
                  yAxisId="volume"
                  tick={{ fontSize: 12 }}
                  orientation="left"
                />
                <Tooltip 
                  content={({ active, payload, label }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="bg-white p-3 border rounded shadow-lg">
                          <p className="font-semibold">{label}</p>
                          <p className="text-sm">成交量: <span className="font-medium">{(data.volume / 10000).toFixed(0)}万</span></p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Bar 
                  yAxisId="volume"
                  dataKey="volume" 
                  fill={(entry) => entry.isRising ? '#ef4444' : '#22c55e'}
                  name="成交量"
                />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>

      {/* MACD指标 */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">MACD指标</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-32">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={klineData} margin={{ top: 10, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis 
                  dataKey="date" 
                  tick={{ fontSize: 12 }}
                  interval="preserveStartEnd"
                  minTickGap={30}
                />
                <YAxis 
                  yAxisId="macd"
                  tick={{ fontSize: 12 }}
                  orientation="left"
                />
                <Tooltip 
                  content={({ active, payload, label }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="bg-white p-3 border rounded shadow-lg">
                          <p className="font-semibold">{label}</p>
                          <p className="text-sm">MACD: <span className="font-medium">{data.macd_histogram?.toFixed(4)}</span></p>
                          <p className="text-sm">DIF: <span className="font-medium">{data.macd_dif?.toFixed(4)}</span></p>
                          <p className="text-sm">DEA: <span className="font-medium">{data.macd_dea?.toFixed(4)}</span></p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Legend />
                <Bar 
                  yAxisId="macd"
                  dataKey="macd_histogram" 
                  fill={(entry) => entry.macd_histogram >= 0 ? '#ef4444' : '#22c55e'}
                  name="MACD"
                />
                <Line 
                  yAxisId="macd"
                  type="monotone" 
                  dataKey="macd_dif" 
                  stroke="#8884d8" 
                  strokeWidth={1}
                  dot={false}
                  name="DIF"
                />
                <Line 
                  yAxisId="macd"
                  type="monotone" 
                  dataKey="macd_dea" 
                  stroke="#82ca9d" 
                  strokeWidth={1}
                  dot={false}
                  name="DEA"
                />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>

      {/* 交易信号列表 */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">交易信号</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {changLunData.trading_signals.length > 0 ? (
              changLunData.trading_signals.map((signal, index) => (
                <div key={index} className="flex items-center justify-between p-2 border rounded-md">
                  <div className="flex items-center space-x-2">
                    <Badge className={getSignalColor(signal.signal_type)}>{signal.signal_type}</Badge>
                    <span className="text-sm font-medium">{signal.date}</span>
                    <span className="text-sm text-muted-foreground">价格: {signal.price}</span>
                  </div>
                  <div className="text-sm">
                    <span className="text-muted-foreground">概率: { (signal.probability * 100).toFixed(0) }%</span>
                    <span className="ml-4 text-muted-foreground">仓位建议: { (signal.position_advice * 100).toFixed(0) }%</span>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-center text-muted-foreground">暂无交易信号</p>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default KLineChart;

