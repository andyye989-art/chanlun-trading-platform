import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { TrendingUp, TrendingDown, Minus, Search, Filter, Star, StarOff } from 'lucide-react';

const StockList = ({ onStockSelect }) => {
  const [stocks, setStocks] = useState([]);
  const [filteredStocks, setFilteredStocks] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('all');
  const [sortBy, setSortBy] = useState('code');
  const [favorites, setFavorites] = useState(new Set());

  // 模拟股票数据生成
  const generateMockStocks = () => {
    const industries = ['银行', '证券', '保险', '房地产', '钢铁', '煤炭', '有色金属', '化工', '医药', '食品饮料'];
    const riskLevels = ['low', 'medium', 'high'];
    const trendTypes = ['上涨', '下跌', '盘整'];
    const signalTypes = ['一类买点', '二类买点', '三类买点', '一类卖点', '二类卖点', '三类卖点', '无信号'];
    
    const mockStocks = [];
    
    for (let i = 0; i < 50; i++) {
      const isShanghai = i < 25;
      const code = isShanghai ? `sh.60${String(i).padStart(4, '0')}` : `sz.00${String(i - 25).padStart(4, '0')}`;
      const basePrice = 8 + Math.random() * 40;
      const change = (Math.random() - 0.5) * 0.1;
      const changePercent = change * 100;
      
      mockStocks.push({
        code,
        name: `股票${String(i).padStart(3, '0')}`,
        industry: industries[Math.floor(Math.random() * industries.length)],
        price: Number(basePrice.toFixed(2)),
        change: Number(change.toFixed(2)),
        changePercent: Number(changePercent.toFixed(2)),
        volume: Math.floor(Math.random() * 100000000) + 10000000,
        turnover: Number((Math.random() * 5).toFixed(2)),
        riskLevel: riskLevels[Math.floor(Math.random() * riskLevels.length)],
        trendType: trendTypes[Math.floor(Math.random() * trendTypes.length)],
        currentSignal: signalTypes[Math.floor(Math.random() * signalTypes.length)],
        signalProbability: Math.random() * 0.4 + 0.5,
        entryDate: new Date(Date.now() - Math.random() * 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
        ma20Price: Number((basePrice * (0.95 + Math.random() * 0.1)).toFixed(2)),
        isSelected: Math.random() > 0.7, // 30%的股票被选中
        selectionReason: ['突破20日均线', '20日均线支撑', '形成底分型', '成交量放大'].slice(0, Math.floor(Math.random() * 4) + 1).join('; ')
      });
    }
    
    return mockStocks;
  };

  useEffect(() => {
    const mockData = generateMockStocks();
    setStocks(mockData);
    setFilteredStocks(mockData);
  }, []);

  // 搜索和过滤逻辑
  useEffect(() => {
    let filtered = stocks;

    // 搜索过滤
    if (searchTerm) {
      filtered = filtered.filter(stock => 
        stock.code.toLowerCase().includes(searchTerm.toLowerCase()) ||
        stock.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        stock.industry.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    // 类型过滤
    switch (filterType) {
      case 'selected':
        filtered = filtered.filter(stock => stock.isSelected);
        break;
      case 'favorites':
        filtered = filtered.filter(stock => favorites.has(stock.code));
        break;
      case 'buy_signals':
        filtered = filtered.filter(stock => stock.currentSignal.includes('买点'));
        break;
      case 'sell_signals':
        filtered = filtered.filter(stock => stock.currentSignal.includes('卖点'));
        break;
      case 'rising':
        filtered = filtered.filter(stock => stock.changePercent > 0);
        break;
      case 'falling':
        filtered = filtered.filter(stock => stock.changePercent < 0);
        break;
      default:
        break;
    }

    // 排序
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'code':
          return a.code.localeCompare(b.code);
        case 'name':
          return a.name.localeCompare(b.name);
        case 'change':
          return b.changePercent - a.changePercent;
        case 'volume':
          return b.volume - a.volume;
        case 'probability':
          return b.signalProbability - a.signalProbability;
        default:
          return 0;
      }
    });

    setFilteredStocks(filtered);
  }, [stocks, searchTerm, filterType, sortBy, favorites]);

  // 切换收藏状态
  const toggleFavorite = (stockCode) => {
    const newFavorites = new Set(favorites);
    if (newFavorites.has(stockCode)) {
      newFavorites.delete(stockCode);
    } else {
      newFavorites.add(stockCode);
    }
    setFavorites(newFavorites);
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

  // 获取风险等级颜色
  const getRiskLevelColor = (level) => {
    switch (level) {
      case 'low':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'high':
        return 'bg-red-100 text-red-800 border-red-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  // 获取信号颜色
  const getSignalColor = (signalType) => {
    if (signalType.includes('买')) {
      return 'bg-red-100 text-red-800 border-red-200';
    } else if (signalType.includes('卖')) {
      return 'bg-green-100 text-green-800 border-green-200';
    } else {
      return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  // 格式化成交量
  const formatVolume = (volume) => {
    if (volume >= 100000000) {
      return `${(volume / 100000000).toFixed(1)}亿`;
    } else if (volume >= 10000) {
      return `${(volume / 10000).toFixed(0)}万`;
    } else {
      return volume.toString();
    }
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="text-xl font-bold">股票池</CardTitle>
          <div className="flex items-center space-x-2">
            <Badge variant="outline" className="text-sm">
              共 {filteredStocks.length} 只股票
            </Badge>
            <Badge variant="default" className="text-sm">
              已选 {stocks.filter(s => s.isSelected).length} 只
            </Badge>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        {/* 搜索和过滤控件 */}
        <div className="flex flex-col sm:flex-row gap-4 mb-6">
          <div className="flex-1">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
              <Input
                placeholder="搜索股票代码、名称或行业..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>
          <div className="flex gap-2">
            <Select value={filterType} onValueChange={setFilterType}>
              <SelectTrigger className="w-40">
                <Filter className="w-4 h-4 mr-2" />
                <SelectValue placeholder="筛选类型" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">全部股票</SelectItem>
                <SelectItem value="selected">自选股票</SelectItem>
                <SelectItem value="favorites">收藏股票</SelectItem>
                <SelectItem value="buy_signals">买入信号</SelectItem>
                <SelectItem value="sell_signals">卖出信号</SelectItem>
                <SelectItem value="rising">上涨股票</SelectItem>
                <SelectItem value="falling">下跌股票</SelectItem>
              </SelectContent>
            </Select>
            <Select value={sortBy} onValueChange={setSortBy}>
              <SelectTrigger className="w-32">
                <SelectValue placeholder="排序" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="code">代码</SelectItem>
                <SelectItem value="name">名称</SelectItem>
                <SelectItem value="change">涨跌幅</SelectItem>
                <SelectItem value="volume">成交量</SelectItem>
                <SelectItem value="probability">信号概率</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* 股票列表表格 */}
        <div className="border rounded-lg overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="w-12"></TableHead>
                <TableHead>股票代码</TableHead>
                <TableHead>股票名称</TableHead>
                <TableHead>行业</TableHead>
                <TableHead>最新价</TableHead>
                <TableHead>涨跌幅</TableHead>
                <TableHead>成交量</TableHead>
                <TableHead>换手率</TableHead>
                <TableHead>走势</TableHead>
                <TableHead>当前信号</TableHead>
                <TableHead>风险等级</TableHead>
                <TableHead>操作</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filteredStocks.map((stock) => (
                <TableRow 
                  key={stock.code} 
                  className={`hover:bg-muted/50 cursor-pointer ${stock.isSelected ? 'bg-blue-50' : ''}`}
                  onClick={() => onStockSelect && onStockSelect(stock)}
                >
                  <TableCell>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={(e) => {
                        e.stopPropagation();
                        toggleFavorite(stock.code);
                      }}
                      className="p-1 h-auto"
                    >
                      {favorites.has(stock.code) ? (
                        <Star className="w-4 h-4 text-yellow-500 fill-current" />
                      ) : (
                        <StarOff className="w-4 h-4 text-gray-400" />
                      )}
                    </Button>
                  </TableCell>
                  <TableCell className="font-mono text-sm">{stock.code}</TableCell>
                  <TableCell className="font-medium">{stock.name}</TableCell>
                  <TableCell className="text-sm text-muted-foreground">{stock.industry}</TableCell>
                  <TableCell className="font-semibold">{stock.price}</TableCell>
                  <TableCell>
                    <span className={`font-semibold ${
                      stock.changePercent > 0 ? 'text-red-500' : 
                      stock.changePercent < 0 ? 'text-green-500' : 'text-gray-500'
                    }`}>
                      {stock.changePercent > 0 ? '+' : ''}{stock.changePercent.toFixed(2)}%
                    </span>
                  </TableCell>
                  <TableCell className="text-sm">{formatVolume(stock.volume)}</TableCell>
                  <TableCell className="text-sm">{stock.turnover}%</TableCell>
                  <TableCell>
                    <div className="flex items-center space-x-1">
                      {getTrendIcon(stock.trendType)}
                      <span className="text-sm">{stock.trendType}</span>
                    </div>
                  </TableCell>
                  <TableCell>
                    {stock.currentSignal !== '无信号' ? (
                      <div className="space-y-1">
                        <Badge className={`text-xs ${getSignalColor(stock.currentSignal)}`}>
                          {stock.currentSignal}
                        </Badge>
                        <div className="text-xs text-muted-foreground">
                          {(stock.signalProbability * 100).toFixed(0)}%
                        </div>
                      </div>
                    ) : (
                      <span className="text-xs text-muted-foreground">无信号</span>
                    )}
                  </TableCell>
                  <TableCell>
                    <Badge className={`text-xs ${getRiskLevelColor(stock.riskLevel)}`}>
                      {stock.riskLevel === 'low' ? '低风险' : 
                       stock.riskLevel === 'medium' ? '中风险' : '高风险'}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={(e) => {
                        e.stopPropagation();
                        onStockSelect && onStockSelect(stock);
                      }}
                      className="text-xs"
                    >
                      查看详情
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>

        {/* 空状态 */}
        {filteredStocks.length === 0 && (
          <div className="text-center py-8">
            <div className="text-muted-foreground">
              {searchTerm || filterType !== 'all' ? '没有找到匹配的股票' : '暂无股票数据'}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default StockList;

