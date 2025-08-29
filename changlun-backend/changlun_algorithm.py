#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
缠论技术分析算法实现
包含分型识别、笔构建、线段识别、中枢构建、走势类型判断和买卖点识别等核心算法

作者: Manus AI
日期: 2025-08-17
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrendType(Enum):
    """走势类型枚举"""
    UP = "上涨"
    DOWN = "下跌"
    CONSOLIDATION = "盘整"


class SignalType(Enum):
    """买卖点类型枚举"""
    BUY1 = "一类买点"
    BUY2 = "二类买点"
    BUY3 = "三类买点"
    SELL1 = "一类卖点"
    SELL2 = "二类卖点"
    SELL3 = "三类卖点"


@dataclass
class FenXing:
    """分型数据结构"""
    index: int  # K线索引
    time: str   # 时间
    price: float  # 价格（顶分型为高点，底分型为低点）
    type: str   # 'top' 或 'bottom'
    high: float  # 该K线的最高价
    low: float   # 该K线的最低价


@dataclass
class Bi:
    """笔数据结构"""
    start_fenxing: FenXing  # 起始分型
    end_fenxing: FenXing    # 结束分型
    direction: str          # 'up' 或 'down'
    strength: float         # 笔的强度（价格变化幅度）


@dataclass
class LineSegment:
    """线段数据结构"""
    start_bi: Bi           # 起始笔
    end_bi: Bi             # 结束笔
    direction: str         # 'up' 或 'down'
    high: float           # 线段最高价
    low: float            # 线段最低价
    start_time: str       # 开始时间
    end_time: str         # 结束时间


@dataclass
class ZhongShu:
    """中枢数据结构"""
    segments: List[LineSegment]  # 构成中枢的线段
    high: float                  # 中枢上沿
    low: float                   # 中枢下沿
    start_time: str             # 中枢开始时间
    end_time: str               # 中枢结束时间
    level: str                  # 中枢级别


@dataclass
class TradingSignal:
    """交易信号数据结构"""
    signal_type: SignalType
    time: str
    price: float
    probability: float  # 成功概率
    position_advice: float  # 仓位建议


class ChangLunAnalyzer:
    """缠论分析器主类"""
    
    def __init__(self):
        self.fenxings = []
        self.bis = []
        self.line_segments = []
        self.zhongshus = []
        self.trading_signals = []
    
    def process_kline_data(self, df: pd.DataFrame) -> Dict:
        """
        处理K线数据，执行完整的缠论分析
        
        Args:
            df: K线数据DataFrame，包含time, open, high, low, close, volume等列
            
        Returns:
            分析结果字典
        """
        try:
            # 1. 处理包含关系
            processed_df = self._handle_inclusion_relation(df)
            
            # 2. 识别分型
            self.fenxings = self._identify_fenxing(processed_df)
            
            # 3. 构建笔
            self.bis = self._build_bi(self.fenxings)
            
            # 4. 识别线段
            self.line_segments = self._identify_line_segments(self.bis)
            
            # 5. 构建中枢
            self.zhongshus = self._build_zhongshu(self.line_segments)
            
            # 6. 判断走势类型
            trend_type = self._determine_trend_type(self.line_segments, self.zhongshus)
            
            # 7. 识别买卖点
            self.trading_signals = self._identify_trading_signals(
                self.line_segments, self.zhongshus, trend_type
            )
            
            return {
                'fenxings': self.fenxings,
                'bis': self.bis,
                'line_segments': self.line_segments,
                'zhongshus': self.zhongshus,
                'trend_type': trend_type,
                'trading_signals': self.trading_signals
            }
            
        except Exception as e:
            logger.error(f"缠论分析过程中出现错误: {e}")
            raise
    
    def _handle_inclusion_relation(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        处理K线包含关系
        
        包含关系处理规则：
        1. 如果第二根K线被第一根K线包含，则合并
        2. 向上趋势中，取高点的最高价和低点的最高价
        3. 向下趋势中，取高点的最低价和低点的最低价
        """
        processed_data = []
        i = 0
        
        while i < len(df):
            current = df.iloc[i].copy()
            
            # 检查是否有包含关系
            if i + 1 < len(df):
                next_k = df.iloc[i + 1]
                
                # 判断包含关系
                if self._is_inclusion(current, next_k):
                    # 确定趋势方向
                    trend_direction = self._get_trend_direction(df, i)
                    
                    # 合并K线
                    merged = self._merge_klines(current, next_k, trend_direction)
                    processed_data.append(merged)
                    i += 2  # 跳过下一根K线
                else:
                    processed_data.append(current)
                    i += 1
            else:
                processed_data.append(current)
                i += 1
        
        return pd.DataFrame(processed_data)
    
    def _is_inclusion(self, k1: pd.Series, k2: pd.Series) -> bool:
        """判断两根K线是否存在包含关系"""
        return (k1['high'] >= k2['high'] and k1['low'] <= k2['low']) or \
               (k2['high'] >= k1['high'] and k2['low'] <= k1['low'])
    
    def _get_trend_direction(self, df: pd.DataFrame, index: int) -> str:
        """获取当前位置的趋势方向"""
        if index < 2:
            return 'up'  # 默认向上
        
        # 简单判断：比较前两根K线的高低点
        prev_high = df.iloc[index-1]['high']
        prev_low = df.iloc[index-1]['low']
        prev2_high = df.iloc[index-2]['high']
        prev2_low = df.iloc[index-2]['low']
        
        if prev_high > prev2_high and prev_low > prev2_low:
            return 'up'
        elif prev_high < prev2_high and prev_low < prev2_low:
            return 'down'
        else:
            return 'up'  # 默认向上
    
    def _merge_klines(self, k1: pd.Series, k2: pd.Series, trend_direction: str) -> pd.Series:
        """合并两根有包含关系的K线"""
        merged = k1.copy()
        
        if trend_direction == 'up':
            # 向上趋势：取高点的最高价和低点的最高价
            merged['high'] = max(k1['high'], k2['high'])
            merged['low'] = max(k1['low'], k2['low'])
        else:
            # 向下趋势：取高点的最低价和低点的最低价
            merged['high'] = min(k1['high'], k2['high'])
            merged['low'] = min(k1['low'], k2['low'])
        
        # 成交量相加
        merged['volume'] = k1['volume'] + k2['volume']
        merged['amount'] = k1['amount'] + k2['amount']
        
        return merged
    
    def _identify_fenxing(self, df: pd.DataFrame) -> List[FenXing]:
        """
        识别分型
        
        分型识别规则：
        1. 顶分型：中间K线的高点是三根K线中最高的，且低点也不是最低的
        2. 底分型：中间K线的低点是三根K线中最低的，且高点也不是最高的
        """
        fenxings = []
        
        for i in range(1, len(df) - 1):
            prev_k = df.iloc[i-1]
            curr_k = df.iloc[i]
            next_k = df.iloc[i+1]
            
            # 检查顶分型
            if (curr_k['high'] > prev_k['high'] and curr_k['high'] > next_k['high'] and
                curr_k['low'] >= min(prev_k['low'], next_k['low'])):
                
                fenxing = FenXing(
                    index=i,
                    time=curr_k['time'],
                    price=curr_k['high'],
                    type='top',
                    high=curr_k['high'],
                    low=curr_k['low']
                )
                fenxings.append(fenxing)
            
            # 检查底分型
            elif (curr_k['low'] < prev_k['low'] and curr_k['low'] < next_k['low'] and
                  curr_k['high'] <= max(prev_k['high'], next_k['high'])):
                
                fenxing = FenXing(
                    index=i,
                    time=curr_k['time'],
                    price=curr_k['low'],
                    type='bottom',
                    high=curr_k['high'],
                    low=curr_k['low']
                )
                fenxings.append(fenxing)
        
        return self._filter_fenxings(fenxings)
    
    def _filter_fenxings(self, fenxings: List[FenXing]) -> List[FenXing]:
        """
        过滤分型，确保顶底分型交替出现
        """
        if not fenxings:
            return []
        
        filtered = [fenxings[0]]
        
        for fenxing in fenxings[1:]:
            last_fenxing = filtered[-1]
            
            # 确保顶底分型交替
            if fenxing.type != last_fenxing.type:
                filtered.append(fenxing)
            else:
                # 同类型分型，保留更极端的那个
                if fenxing.type == 'top':
                    if fenxing.price > last_fenxing.price:
                        filtered[-1] = fenxing
                else:  # bottom
                    if fenxing.price < last_fenxing.price:
                        filtered[-1] = fenxing
        
        return filtered
    
    def _build_bi(self, fenxings: List[FenXing]) -> List[Bi]:
        """
        构建笔
        
        笔的构建规则：
        1. 相邻的顶底分型构成一笔
        2. 笔必须有明确的方向性
        """
        bis = []
        
        for i in range(len(fenxings) - 1):
            start_fenxing = fenxings[i]
            end_fenxing = fenxings[i + 1]
            
            # 确定笔的方向
            if start_fenxing.type == 'bottom' and end_fenxing.type == 'top':
                direction = 'up'
                strength = end_fenxing.price - start_fenxing.price
            elif start_fenxing.type == 'top' and end_fenxing.type == 'bottom':
                direction = 'down'
                strength = start_fenxing.price - end_fenxing.price
            else:
                continue  # 跳过无效的笔
            
            bi = Bi(
                start_fenxing=start_fenxing,
                end_fenxing=end_fenxing,
                direction=direction,
                strength=strength
            )
            bis.append(bi)
        
        return bis
    
    def _identify_line_segments(self, bis: List[Bi]) -> List[LineSegment]:
        """
        识别线段
        
        线段识别规则：
        1. 至少由三笔构成
        2. 线段的破坏：被一笔完全包含或突破
        """
        if len(bis) < 3:
            return []
        
        line_segments = []
        i = 0
        
        while i < len(bis) - 2:
            # 寻找线段的起始
            start_bi = bis[i]
            current_direction = start_bi.direction
            
            # 寻找同方向的笔构成线段
            segment_bis = [start_bi]
            j = i + 1
            
            while j < len(bis):
                if bis[j].direction == current_direction:
                    segment_bis.append(bis[j])
                j += 1
                
                # 检查是否构成有效线段（至少3笔）
                if len(segment_bis) >= 3:
                    # 检查线段是否被破坏
                    if self._is_segment_broken(segment_bis, bis[j:]):
                        break
            
            if len(segment_bis) >= 3:
                # 创建线段
                end_bi = segment_bis[-1]
                
                if current_direction == 'up':
                    high = max([bi.end_fenxing.price for bi in segment_bis])
                    low = min([bi.start_fenxing.price for bi in segment_bis])
                else:
                    high = max([bi.start_fenxing.price for bi in segment_bis])
                    low = min([bi.end_fenxing.price for bi in segment_bis])
                
                line_segment = LineSegment(
                    start_bi=start_bi,
                    end_bi=end_bi,
                    direction=current_direction,
                    high=high,
                    low=low,
                    start_time=start_bi.start_fenxing.time,
                    end_time=end_bi.end_fenxing.time
                )
                line_segments.append(line_segment)
            
            i = j if j < len(bis) else len(bis)
        
        return line_segments
    
    def _is_segment_broken(self, segment_bis: List[Bi], remaining_bis: List[Bi]) -> bool:
        """判断线段是否被破坏"""
        if not remaining_bis:
            return False
        
        # 简化的线段破坏判断逻辑
        # 实际实现中需要更复杂的判断
        return len(segment_bis) > 5  # 临时简化逻辑
    
    def _build_zhongshu(self, line_segments: List[LineSegment]) -> List[ZhongShu]:
        """
        构建中枢
        
        中枢构建规则：
        1. 至少由三个连续的线段重叠区间构成
        2. 中枢的上沿和下沿由重叠区间确定
        """
        if len(line_segments) < 3:
            return []
        
        zhongshus = []
        i = 0
        
        while i < len(line_segments) - 2:
            # 检查三个连续线段是否构成中枢
            seg1, seg2, seg3 = line_segments[i:i+3]
            
            # 计算重叠区间
            overlap_high = min(seg1.high, seg2.high, seg3.high)
            overlap_low = max(seg1.low, seg2.low, seg3.low)
            
            # 检查是否有有效重叠
            if overlap_high > overlap_low:
                # 寻找更多参与中枢的线段
                zhongshu_segments = [seg1, seg2, seg3]
                j = i + 3
                
                while j < len(line_segments):
                    seg = line_segments[j]
                    # 检查是否在中枢范围内
                    if seg.low <= overlap_high and seg.high >= overlap_low:
                        zhongshu_segments.append(seg)
                        # 更新中枢范围
                        overlap_high = min(overlap_high, seg.high)
                        overlap_low = max(overlap_low, seg.low)
                    else:
                        break
                    j += 1
                
                zhongshu = ZhongShu(
                    segments=zhongshu_segments,
                    high=overlap_high,
                    low=overlap_low,
                    start_time=zhongshu_segments[0].start_time,
                    end_time=zhongshu_segments[-1].end_time,
                    level='1min'  # 根据实际周期设置
                )
                zhongshus.append(zhongshu)
                
                i = j
            else:
                i += 1
        
        return zhongshus
    
    def _determine_trend_type(self, line_segments: List[LineSegment], 
                            zhongshus: List[ZhongShu]) -> TrendType:
        """
        判断走势类型
        
        走势类型判断规则：
        1. 上涨：离开中枢向上突破
        2. 下跌：离开中枢向下突破
        3. 盘整：在中枢内震荡
        """
        if not line_segments or not zhongshus:
            return TrendType.CONSOLIDATION
        
        last_segment = line_segments[-1]
        last_zhongshu = zhongshus[-1]
        
        # 简化的走势类型判断
        if last_segment.direction == 'up' and last_segment.low > last_zhongshu.high:
            return TrendType.UP
        elif last_segment.direction == 'down' and last_segment.high < last_zhongshu.low:
            return TrendType.DOWN
        else:
            return TrendType.CONSOLIDATION
    
    def _identify_trading_signals(self, line_segments: List[LineSegment], 
                                zhongshus: List[ZhongShu], 
                                trend_type: TrendType) -> List[TradingSignal]:
        """
        识别买卖点
        
        买卖点识别规则：
        1. 一类买卖点：趋势背驰点
        2. 二类买卖点：回抽确认点
        3. 三类买卖点：突破确认点
        """
        signals = []
        
        if not line_segments or not zhongshus:
            return signals
        
        # 简化的买卖点识别逻辑
        # 实际实现中需要更复杂的背驰判断和MACD分析
        
        for i, segment in enumerate(line_segments[-3:], start=len(line_segments)-3):
            if i < 1:
                continue
                
            prev_segment = line_segments[i-1]
            
            # 一类买点：下跌趋势中的背驰
            if (segment.direction == 'down' and prev_segment.direction == 'down' and
                segment.low > prev_segment.low):  # 简化的背驰判断
                
                signal = TradingSignal(
                    signal_type=SignalType.BUY1,
                    time=segment.end_time,
                    price=segment.low,
                    probability=0.75,  # 示例概率
                    position_advice=0.3  # 示例仓位建议
                )
                signals.append(signal)
            
            # 一类卖点：上涨趋势中的背驰
            elif (segment.direction == 'up' and prev_segment.direction == 'up' and
                  segment.high < prev_segment.high):  # 简化的背驰判断
                
                signal = TradingSignal(
                    signal_type=SignalType.SELL1,
                    time=segment.end_time,
                    price=segment.high,
                    probability=0.75,
                    position_advice=-0.5  # 负数表示减仓
                )
                signals.append(signal)
        
        return signals
    
    def calculate_success_probability(self, signal: TradingSignal, 
                                    market_sentiment: float = 0.5) -> float:
        """
        计算买卖点成功概率
        
        Args:
            signal: 交易信号
            market_sentiment: 市场情绪指标 (0-1)
            
        Returns:
            成功概率 (0-1)
        """
        base_probability = 0.6  # 基础概率
        
        # 根据信号类型调整概率
        if signal.signal_type in [SignalType.BUY1, SignalType.SELL1]:
            base_probability = 0.75  # 一类买卖点概率较高
        elif signal.signal_type in [SignalType.BUY2, SignalType.SELL2]:
            base_probability = 0.65  # 二类买卖点概率中等
        else:
            base_probability = 0.55  # 三类买卖点概率较低
        
        # 根据市场情绪调整
        sentiment_adjustment = (market_sentiment - 0.5) * 0.2
        
        final_probability = base_probability + sentiment_adjustment
        return max(0.1, min(0.9, final_probability))  # 限制在0.1-0.9之间


def test_changlun_analyzer():
    """测试缠论分析器"""
    # 创建测试数据
    test_data = {
        'time': pd.date_range('2024-01-01', periods=100, freq='D'),
        'open': np.random.randn(100).cumsum() + 100,
        'high': np.random.randn(100).cumsum() + 102,
        'low': np.random.randn(100).cumsum() + 98,
        'close': np.random.randn(100).cumsum() + 100,
        'volume': np.random.randint(1000000, 10000000, 100),
        'amount': np.random.randint(100000000, 1000000000, 100)
    }
    
    df = pd.DataFrame(test_data)
    df['time'] = df['time'].dt.strftime('%Y-%m-%d')
    
    # 确保high >= low, high >= open, high >= close, low <= open, low <= close
    df['high'] = df[['open', 'high', 'close']].max(axis=1) + np.random.rand(100) * 2
    df['low'] = df[['open', 'low', 'close']].min(axis=1) - np.random.rand(100) * 2
    
    # 创建分析器并测试
    analyzer = ChangLunAnalyzer()
    result = analyzer.process_kline_data(df)
    
    print(f"识别到 {len(result['fenxings'])} 个分型")
    print(f"构建了 {len(result['bis'])} 笔")
    print(f"识别了 {len(result['line_segments'])} 个线段")
    print(f"构建了 {len(result['zhongshus'])} 个中枢")
    print(f"当前走势类型: {result['trend_type'].value}")
    print(f"识别了 {len(result['trading_signals'])} 个交易信号")
    
    return result


if __name__ == "__main__":
    # 运行测试
    test_result = test_changlun_analyzer()

