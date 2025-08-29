#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票选股算法实现
基于缠论技术和均线系统的动态选股策略

作者: Manus AI
日期: 2025-08-17
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import logging
from changlun_algorithm import ChangLunAnalyzer, FenXing

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class StockSelectionCriteria:
    """选股条件数据结构"""
    ma20_breakthrough: bool = False  # 突破20日均线
    ma20_support: bool = False       # 回踩20日均线不破
    bottom_fenxing: bool = False     # 形成底分型
    volume_increase: bool = False    # 成交量放大
    industry_rotation: bool = False  # 行业轮动


@dataclass
class SelectedStock:
    """入选股票数据结构"""
    code: str
    name: str
    industry: str
    entry_date: str
    entry_price: float
    entry_reason: str
    ma20_price: float
    fenxing_info: Dict
    risk_level: str  # 'low', 'medium', 'high'


class StockSelector:
    """股票选股器"""
    
    def __init__(self):
        self.changlun_analyzer = ChangLunAnalyzer()
        self.selected_stocks = []
        self.blacklist = set()  # 黑名单股票
    
    def daily_selection(self, all_stocks_data: Dict[str, pd.DataFrame]) -> List[SelectedStock]:
        """
        执行每日选股任务
        
        Args:
            all_stocks_data: 所有股票的K线数据字典 {股票代码: DataFrame}
            
        Returns:
            入选股票列表
        """
        logger.info("开始执行每日选股任务...")
        
        candidates = []
        
        for stock_code, kline_data in all_stocks_data.items():
            if stock_code in self.blacklist:
                continue
                
            try:
                # 检查选股条件
                criteria = self._check_selection_criteria(kline_data)
                
                if self._is_qualified(criteria):
                    # 执行缠论分析
                    changlun_result = self.changlun_analyzer.process_kline_data(kline_data)
                    
                    # 创建入选股票对象
                    selected_stock = self._create_selected_stock(
                        stock_code, kline_data, criteria, changlun_result
                    )
                    
                    if selected_stock:
                        candidates.append(selected_stock)
                        
            except Exception as e:
                logger.warning(f"分析股票 {stock_code} 时出现错误: {e}")
                continue
        
        # 按优先级排序
        candidates.sort(key=self._calculate_priority_score, reverse=True)
        
        # 限制选股数量（例如最多50只）
        final_selection = candidates[:50]
        
        logger.info(f"选股完成，共选出 {len(final_selection)} 只股票")
        return final_selection
    
    def _check_selection_criteria(self, kline_data: pd.DataFrame) -> StockSelectionCriteria:
        """
        检查选股条件
        
        Args:
            kline_data: 股票K线数据
            
        Returns:
            选股条件检查结果
        """
        criteria = StockSelectionCriteria()
        
        if len(kline_data) < 30:  # 数据不足
            return criteria
        
        # 计算技术指标
        kline_data = self._calculate_technical_indicators(kline_data)
        
        # 检查20日均线突破
        criteria.ma20_breakthrough = self._check_ma20_breakthrough(kline_data)
        
        # 检查20日均线支撑
        criteria.ma20_support = self._check_ma20_support(kline_data)
        
        # 检查底分型
        criteria.bottom_fenxing = self._check_bottom_fenxing(kline_data)
        
        # 检查成交量
        criteria.volume_increase = self._check_volume_increase(kline_data)
        
        return criteria
    
    def _calculate_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算技术指标"""
        df = df.copy()
        
        # 计算移动平均线
        df['ma5'] = df['close'].rolling(window=5).mean()
        df['ma10'] = df['close'].rolling(window=10).mean()
        df['ma20'] = df['close'].rolling(window=20).mean()
        df['ma60'] = df['close'].rolling(window=60).mean()
        
        # 计算成交量均线
        df['vol_ma5'] = df['volume'].rolling(window=5).mean()
        df['vol_ma20'] = df['volume'].rolling(window=20).mean()
        
        # 计算MACD
        df = self._calculate_macd(df)
        
        return df
    
    def _calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算MACD指标"""
        df = df.copy()
        
        # 计算EMA
        ema12 = df['close'].ewm(span=12).mean()
        ema26 = df['close'].ewm(span=26).mean()
        
        # 计算DIF和DEA
        df['dif'] = ema12 - ema26
        df['dea'] = df['dif'].ewm(span=9).mean()
        df['macd'] = (df['dif'] - df['dea']) * 2
        
        return df
    
    def _check_ma20_breakthrough(self, df: pd.DataFrame) -> bool:
        """
        检查20日均线突破
        
        条件：近期股价突破20日均线
        """
        if len(df) < 25:
            return False
        
        recent_data = df.tail(10)  # 最近10个交易日
        
        # 检查是否有突破20日均线的情况
        for i in range(1, len(recent_data)):
            prev_close = recent_data.iloc[i-1]['close']
            curr_close = recent_data.iloc[i]['close']
            prev_ma20 = recent_data.iloc[i-1]['ma20']
            curr_ma20 = recent_data.iloc[i]['ma20']
            
            # 向上突破20日均线
            if prev_close <= prev_ma20 and curr_close > curr_ma20:
                return True
        
        return False
    
    def _check_ma20_support(self, df: pd.DataFrame) -> bool:
        """
        检查20日均线支撑
        
        条件：回踩20日均线但不跌破，形成支撑
        """
        if len(df) < 25:
            return False
        
        recent_data = df.tail(15)  # 最近15个交易日
        
        # 寻找回踩20日均线的情况
        support_found = False
        
        for i in range(5, len(recent_data)):
            close = recent_data.iloc[i]['close']
            low = recent_data.iloc[i]['low']
            ma20 = recent_data.iloc[i]['ma20']
            
            # 检查是否接近20日均线但未跌破
            if abs(low - ma20) / ma20 < 0.02 and close > ma20:  # 2%以内的回踩
                support_found = True
                break
        
        return support_found
    
    def _check_bottom_fenxing(self, df: pd.DataFrame) -> bool:
        """
        检查底分型形成
        
        使用缠论分析识别底分型
        """
        try:
            # 使用缠论分析器识别分型
            processed_df = self.changlun_analyzer._handle_inclusion_relation(df)
            fenxings = self.changlun_analyzer._identify_fenxing(processed_df)
            
            if not fenxings:
                return False
            
            # 检查最近是否有底分型
            recent_fenxings = [f for f in fenxings if f.index >= len(processed_df) - 10]
            bottom_fenxings = [f for f in recent_fenxings if f.type == 'bottom']
            
            return len(bottom_fenxings) > 0
            
        except Exception as e:
            logger.warning(f"检查底分型时出现错误: {e}")
            return False
    
    def _check_volume_increase(self, df: pd.DataFrame) -> bool:
        """
        检查成交量放大
        
        条件：近期成交量明显放大
        """
        if len(df) < 10:
            return False
        
        recent_volume = df.tail(5)['volume'].mean()
        historical_volume = df.tail(20)['volume'].mean()
        
        # 成交量放大50%以上
        return recent_volume > historical_volume * 1.5
    
    def _is_qualified(self, criteria: StockSelectionCriteria) -> bool:
        """
        判断是否符合选股条件
        
        Args:
            criteria: 选股条件检查结果
            
        Returns:
            是否符合条件
        """
        # 核心条件：必须同时满足
        core_conditions = [
            criteria.ma20_breakthrough,  # 突破20日均线
            criteria.ma20_support,       # 20日均线支撑
            criteria.bottom_fenxing      # 形成底分型
        ]
        
        # 辅助条件：至少满足一个
        auxiliary_conditions = [
            criteria.volume_increase     # 成交量放大
        ]
        
        # 核心条件必须全部满足
        core_satisfied = all(core_conditions)
        
        # 辅助条件至少满足一个
        auxiliary_satisfied = any(auxiliary_conditions)
        
        return core_satisfied and auxiliary_satisfied
    
    def _create_selected_stock(self, stock_code: str, kline_data: pd.DataFrame,
                             criteria: StockSelectionCriteria,
                             changlun_result: Dict) -> Optional[SelectedStock]:
        """
        创建入选股票对象
        
        Args:
            stock_code: 股票代码
            kline_data: K线数据
            criteria: 选股条件
            changlun_result: 缠论分析结果
            
        Returns:
            入选股票对象
        """
        try:
            latest_data = kline_data.iloc[-1]
            
            # 构建入选原因
            reasons = []
            if criteria.ma20_breakthrough:
                reasons.append("突破20日均线")
            if criteria.ma20_support:
                reasons.append("20日均线支撑")
            if criteria.bottom_fenxing:
                reasons.append("形成底分型")
            if criteria.volume_increase:
                reasons.append("成交量放大")
            
            # 获取底分型信息
            fenxing_info = {}
            if changlun_result['fenxings']:
                bottom_fenxings = [f for f in changlun_result['fenxings'] if f.type == 'bottom']
                if bottom_fenxings:
                    latest_bottom = bottom_fenxings[-1]
                    fenxing_info = {
                        'time': latest_bottom.time,
                        'price': latest_bottom.price,
                        'index': latest_bottom.index
                    }
            
            # 评估风险等级
            risk_level = self._assess_risk_level(kline_data, changlun_result)
            
            selected_stock = SelectedStock(
                code=stock_code,
                name=f"股票{stock_code}",  # 实际应用中从数据库获取
                industry="未知",  # 实际应用中从数据库获取
                entry_date=latest_data['time'],
                entry_price=latest_data['close'],
                entry_reason="; ".join(reasons),
                ma20_price=latest_data.get('ma20', 0),
                fenxing_info=fenxing_info,
                risk_level=risk_level
            )
            
            return selected_stock
            
        except Exception as e:
            logger.error(f"创建入选股票对象时出现错误: {e}")
            return None
    
    def _assess_risk_level(self, kline_data: pd.DataFrame, changlun_result: Dict) -> str:
        """
        评估风险等级
        
        Args:
            kline_data: K线数据
            changlun_result: 缠论分析结果
            
        Returns:
            风险等级: 'low', 'medium', 'high'
        """
        risk_score = 0
        
        # 基于价格波动率评估
        if len(kline_data) >= 20:
            returns = kline_data['close'].pct_change().dropna()
            volatility = returns.std()
            
            if volatility > 0.05:  # 5%以上波动率
                risk_score += 2
            elif volatility > 0.03:  # 3-5%波动率
                risk_score += 1
        
        # 基于技术指标评估
        latest_data = kline_data.iloc[-1]
        if 'ma20' in latest_data:
            price_ma_ratio = latest_data['close'] / latest_data['ma20']
            if price_ma_ratio > 1.1:  # 价格远离均线
                risk_score += 1
        
        # 基于缠论分析结果评估
        if changlun_result['trading_signals']:
            # 有交易信号的风险相对较低
            risk_score -= 1
        
        # 确定风险等级
        if risk_score <= 0:
            return 'low'
        elif risk_score <= 2:
            return 'medium'
        else:
            return 'high'
    
    def _calculate_priority_score(self, stock: SelectedStock) -> float:
        """
        计算股票优先级评分
        
        Args:
            stock: 入选股票
            
        Returns:
            优先级评分（越高越优先）
        """
        score = 0.0
        
        # 基于风险等级评分
        risk_scores = {'low': 3.0, 'medium': 2.0, 'high': 1.0}
        score += risk_scores.get(stock.risk_level, 1.0)
        
        # 基于入选原因数量评分
        reason_count = len(stock.entry_reason.split(";"))
        score += reason_count * 0.5
        
        # 基于底分型强度评分（如果有）
        if stock.fenxing_info and 'price' in stock.fenxing_info:
            # 简化的强度评分
            score += 1.0
        
        return score
    
    def remove_from_pool(self, stock_code: str, reason: str = "击穿20日均线"):
        """
        从选股池中移除股票
        
        Args:
            stock_code: 股票代码
            reason: 移除原因
        """
        self.selected_stocks = [s for s in self.selected_stocks if s.code != stock_code]
        logger.info(f"股票 {stock_code} 已从选股池移除，原因: {reason}")
    
    def check_exit_conditions(self, stock_code: str, current_data: pd.DataFrame) -> bool:
        """
        检查股票是否应该移出选股池
        
        Args:
            stock_code: 股票代码
            current_data: 当前K线数据
            
        Returns:
            是否应该移出
        """
        if len(current_data) < 20:
            return False
        
        # 计算20日均线
        current_data = self._calculate_technical_indicators(current_data)
        latest_data = current_data.iloc[-1]
        
        # 检查是否击穿20日均线
        if latest_data['close'] < latest_data['ma20'] * 0.95:  # 跌破5%
            return True
        
        # 检查是否连续下跌
        recent_closes = current_data.tail(5)['close']
        if len(recent_closes) >= 5 and all(recent_closes.diff().dropna() < 0):
            return True
        
        return False


def test_stock_selector():
    """测试选股器"""
    # 创建测试数据
    def create_test_stock_data(code: str, trend: str = 'up') -> pd.DataFrame:
        """创建测试股票数据"""
        np.random.seed(hash(code) % 1000)  # 基于股票代码设置随机种子
        
        dates = pd.date_range('2024-01-01', periods=60, freq='D')
        
        if trend == 'up':
            # 上涨趋势的股票
            base_price = 10 + np.random.rand() * 20
            price_trend = np.cumsum(np.random.normal(0.02, 0.03, 60))
            prices = base_price + price_trend
        else:
            # 下跌趋势的股票
            base_price = 20 + np.random.rand() * 10
            price_trend = np.cumsum(np.random.normal(-0.01, 0.02, 60))
            prices = base_price + price_trend
        
        # 生成OHLC数据
        opens = prices + np.random.normal(0, 0.1, 60)
        highs = np.maximum(opens, prices) + np.random.exponential(0.2, 60)
        lows = np.minimum(opens, prices) - np.random.exponential(0.2, 60)
        closes = prices
        
        # 确保价格逻辑正确
        for i in range(60):
            highs[i] = max(opens[i], closes[i], highs[i])
            lows[i] = min(opens[i], closes[i], lows[i])
        
        volumes = np.random.randint(1000000, 10000000, 60)
        amounts = volumes * closes * (1 + np.random.normal(0, 0.1, 60))
        
        return pd.DataFrame({
            'time': dates.strftime('%Y-%m-%d'),
            'open': opens,
            'high': highs,
            'low': lows,
            'close': closes,
            'volume': volumes,
            'amount': amounts
        })
    
    # 创建测试股票池
    test_stocks = {}
    
    # 创建一些上涨趋势的股票（更容易被选中）
    for i in range(10):
        code = f"00000{i:01d}"
        test_stocks[code] = create_test_stock_data(code, 'up')
    
    # 创建一些下跌趋势的股票（不太容易被选中）
    for i in range(10, 15):
        code = f"00000{i:01d}"
        test_stocks[code] = create_test_stock_data(code, 'down')
    
    # 创建选股器并测试
    selector = StockSelector()
    selected_stocks = selector.daily_selection(test_stocks)
    
    print(f"测试完成，共选出 {len(selected_stocks)} 只股票:")
    for stock in selected_stocks[:5]:  # 显示前5只
        print(f"  {stock.code}: {stock.entry_reason} (风险等级: {stock.risk_level})")
    
    return selected_stocks


if __name__ == "__main__":
    # 运行测试
    test_result = test_stock_selector()

