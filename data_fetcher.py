#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取模块
基于Baostock API获取A股数据

作者: Manus AI
日期: 2025-08-17
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import logging
import time
import json

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MockBaostock:
    """
    模拟Baostock API
    用于演示和测试，实际部署时应替换为真实的baostock
    """
    
    def __init__(self):
        self.is_logged_in = False
    
    def login(self):
        """模拟登录"""
        self.is_logged_in = True
        return type('LoginResult', (), {'error_code': '0', 'error_msg': 'success'})()
    
    def logout(self):
        """模拟登出"""
        self.is_logged_in = False
        return type('LogoutResult', (), {'error_code': '0', 'error_msg': 'success'})()
    
    def query_all_stock(self, day: str = None):
        """模拟获取所有股票列表"""
        # 生成模拟股票列表
        stocks = []
        for i in range(100):  # 模拟100只股票
            if i < 50:
                code = f"sh.60{i:04d}"
            else:
                code = f"sz.00{i-50:04d}"
            
            stocks.append({
                'code': code,
                'code_name': f"股票{i:03d}",
                'ipoDate': '2020-01-01',
                'outDate': '',
                'type': '1',
                'status': '1'
            })
        
        # 创建模拟结果对象
        result = type('QueryResult', (), {
            'error_code': '0',
            'error_msg': 'success',
            'fields': ['code', 'code_name', 'ipoDate', 'outDate', 'type', 'status'],
            'data': stocks,
            '_current_index': 0
        })()
        
        def next_func():
            if result._current_index < len(result.data):
                result._current_index += 1
                return True
            return False
        
        def get_row_data():
            if result._current_index > 0 and result._current_index <= len(result.data):
                return list(result.data[result._current_index - 1].values())
            return []
        
        result.next = next_func
        result.get_row_data = get_row_data
        
        return result
    
    def query_history_k_data_plus(self, code: str, fields: str, start_date: str, 
                                 end_date: str, frequency: str = "d", adjustflag: str = "3"):
        """模拟获取历史K线数据"""
        
        # 解析日期
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        
        # 生成日期序列
        if frequency == 'd':
            dates = pd.date_range(start, end, freq='D')
            # 过滤掉周末
            dates = [d for d in dates if d.weekday() < 5]
        elif frequency in ['5', '15', '30', '60']:
            # 分钟线数据，只生成最近几天的
            dates = pd.date_range(start, min(end, start + timedelta(days=5)), freq='D')
            dates = [d for d in dates if d.weekday() < 5]
            # 为每天生成多个时间点
            minute_dates = []
            for date in dates:
                for hour in range(9, 16):
                    for minute in range(0, 60, int(frequency)):
                        if hour == 9 and minute < 30:
                            continue  # 9:30开盘
                        if hour == 11 and minute >= 30:
                            continue  # 11:30-13:00休市
                        if hour == 12:
                            continue  # 12:00-13:00休市
                        if hour == 15 and minute > 0:
                            continue  # 15:00收盘
                        
                        minute_dates.append(date.replace(hour=hour, minute=minute))
            dates = minute_dates[:100]  # 限制数量
        else:
            dates = pd.date_range(start, end, freq='W')
        
        # 生成模拟K线数据
        np.random.seed(hash(code) % 1000)  # 基于股票代码设置随机种子
        
        base_price = 10 + np.random.rand() * 20
        prices = []
        volumes = []
        
        for i, date in enumerate(dates):
            # 生成价格走势
            if i == 0:
                price = base_price
            else:
                change = np.random.normal(0, 0.02)  # 2%的日波动
                price = prices[-1] * (1 + change)
            
            # 生成OHLC
            open_price = price * (1 + np.random.normal(0, 0.005))
            close_price = price * (1 + np.random.normal(0, 0.005))
            high_price = max(open_price, close_price) * (1 + np.random.exponential(0.01))
            low_price = min(open_price, close_price) * (1 - np.random.exponential(0.01))
            
            # 生成成交量
            volume = np.random.randint(1000000, 10000000)
            amount = volume * close_price * (1 + np.random.normal(0, 0.1))
            
            prices.append(close_price)
            volumes.append(volume)
            
            # 构建数据行
            if frequency == 'd':
                date_str = date.strftime('%Y-%m-%d')
                time_str = ''
            else:
                date_str = date.strftime('%Y-%m-%d')
                time_str = date.strftime('%H:%M:%S')
            
            row_data = {
                'date': date_str,
                'time': time_str,
                'code': code,
                'open': f"{open_price:.3f}",
                'high': f"{high_price:.3f}",
                'low': f"{low_price:.3f}",
                'close': f"{close_price:.3f}",
                'preclose': f"{prices[-2]:.3f}" if len(prices) > 1 else f"{close_price:.3f}",
                'volume': str(volume),
                'amount': f"{amount:.2f}",
                'adjustflag': adjustflag,
                'turn': f"{np.random.rand() * 5:.4f}",
                'tradestatus': '1',
                'pctChg': f"{((close_price / prices[-2] - 1) * 100):.4f}" if len(prices) > 1 else "0.0000",
                'isST': '0'
            }
        
        # 创建模拟结果对象
        field_list = fields.split(',')
        data_rows = []
        
        for i, date in enumerate(dates):
            # 重新生成数据以保持一致性
            np.random.seed(hash(code + str(i)) % 1000)
            
            if i == 0:
                price = base_price
            else:
                change = np.random.normal(0, 0.02)
                price = base_price * (1 + change * i / len(dates))
            
            open_price = price * (1 + np.random.normal(0, 0.005))
            close_price = price * (1 + np.random.normal(0, 0.005))
            high_price = max(open_price, close_price) * (1 + np.random.exponential(0.01))
            low_price = min(open_price, close_price) * (1 - np.random.exponential(0.01))
            volume = np.random.randint(1000000, 10000000)
            amount = volume * close_price
            
            if frequency == 'd':
                date_str = date.strftime('%Y-%m-%d')
                time_str = ''
            else:
                date_str = date.strftime('%Y-%m-%d')
                time_str = date.strftime('%H:%M:%S')
            
            row_dict = {
                'date': date_str,
                'time': time_str,
                'code': code,
                'open': f"{open_price:.3f}",
                'high': f"{high_price:.3f}",
                'low': f"{low_price:.3f}",
                'close': f"{close_price:.3f}",
                'preclose': f"{price:.3f}",
                'volume': str(volume),
                'amount': f"{amount:.2f}",
                'adjustflag': adjustflag,
                'turn': f"{np.random.rand() * 5:.4f}",
                'tradestatus': '1',
                'pctChg': f"{np.random.normal(0, 2):.4f}",
                'isST': '0'
            }
            
            # 只返回请求的字段
            row = [row_dict.get(field, '') for field in field_list]
            data_rows.append(row)
        
        result = type('QueryResult', (), {
            'error_code': '0',
            'error_msg': 'success',
            'fields': field_list,
            'data': data_rows,
            '_current_index': 0
        })()
        
        def next_func():
            if result._current_index < len(result.data):
                result._current_index += 1
                return True
            return False
        
        def get_row_data():
            if result._current_index > 0 and result._current_index <= len(result.data):
                return result.data[result._current_index - 1]
            return []
        
        result.next = next_func
        result.get_row_data = get_row_data
        
        return result


# 使用模拟的baostock
bs = MockBaostock()


class StockDataFetcher:
    """股票数据获取器"""
    
    def __init__(self):
        self.is_connected = False
    
    def connect(self) -> bool:
        """连接到数据源"""
        try:
            lg = bs.login()
            if lg.error_code == '0':
                self.is_connected = True
                logger.info("成功连接到数据源")
                return True
            else:
                logger.error(f"连接数据源失败: {lg.error_msg}")
                return False
        except Exception as e:
            logger.error(f"连接数据源时出现异常: {e}")
            return False
    
    def disconnect(self):
        """断开数据源连接"""
        if self.is_connected:
            bs.logout()
            self.is_connected = False
            logger.info("已断开数据源连接")
    
    def get_all_stock_codes(self) -> List[Dict[str, str]]:
        """
        获取所有股票代码列表
        
        Returns:
            股票信息列表
        """
        if not self.is_connected:
            logger.error("未连接到数据源")
            return []
        
        try:
            rs = bs.query_all_stock()
            
            if rs.error_code != '0':
                logger.error(f"获取股票列表失败: {rs.error_msg}")
                return []
            
            stock_list = []
            while rs.next():
                row = rs.get_row_data()
                stock_info = {
                    'code': row[0],
                    'name': row[1],
                    'ipo_date': row[2],
                    'out_date': row[3],
                    'type': row[4],
                    'status': row[5]
                }
                stock_list.append(stock_info)
            
            logger.info(f"获取到 {len(stock_list)} 只股票")
            return stock_list
            
        except Exception as e:
            logger.error(f"获取股票列表时出现异常: {e}")
            return []
    
    def get_kline_data(self, stock_code: str, start_date: str, end_date: str,
                      frequency: str = "d", adjustflag: str = "3") -> Optional[pd.DataFrame]:
        """
        获取K线数据
        
        Args:
            stock_code: 股票代码
            start_date: 开始日期 YYYY-MM-DD
            end_date: 结束日期 YYYY-MM-DD
            frequency: 数据频率 d=日线, w=周线, m=月线, 5=5分钟, 15=15分钟, 30=30分钟, 60=60分钟
            adjustflag: 复权类型 1=后复权, 2=前复权, 3=不复权
            
        Returns:
            K线数据DataFrame
        """
        if not self.is_connected:
            logger.error("未连接到数据源")
            return None
        
        try:
            # 根据频率选择字段
            if frequency in ['5', '15', '30', '60']:
                # 分钟线字段
                fields = "date,time,code,open,high,low,close,volume,amount,adjustflag"
            else:
                # 日线、周线、月线字段
                fields = "date,code,open,high,low,close,preclose,volume,amount,adjustflag,turn,tradestatus,pctChg,isST"
            
            rs = bs.query_history_k_data_plus(
                stock_code, fields, start_date, end_date, frequency, adjustflag
            )
            
            if rs.error_code != '0':
                logger.error(f"获取K线数据失败: {rs.error_msg}")
                return None
            
            # 解析数据
            data_list = []
            while rs.next():
                data_list.append(rs.get_row_data())
            
            if not data_list:
                logger.warning(f"股票 {stock_code} 没有数据")
                return None
            
            # 创建DataFrame
            df = pd.DataFrame(data_list, columns=rs.fields)
            
            # 数据类型转换
            numeric_columns = ['open', 'high', 'low', 'close', 'volume', 'amount']
            if 'preclose' in df.columns:
                numeric_columns.append('preclose')
            if 'turn' in df.columns:
                numeric_columns.append('turn')
            if 'pctChg' in df.columns:
                numeric_columns.append('pctChg')
            
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # 处理时间列
            if 'time' in df.columns and frequency in ['5', '15', '30', '60']:
                # 分钟线数据，合并日期和时间
                df['datetime'] = pd.to_datetime(df['date'] + ' ' + df['time'])
                df['time'] = df['datetime'].dt.strftime('%Y-%m-%d %H:%M:%S')
            else:
                # 日线数据，只有日期
                df['time'] = df['date']
            
            # 删除无效数据
            df = df.dropna(subset=['open', 'high', 'low', 'close'])
            
            logger.info(f"获取股票 {stock_code} 的 {len(df)} 条K线数据")
            return df
            
        except Exception as e:
            logger.error(f"获取K线数据时出现异常: {e}")
            return None
    
    def get_multiple_stocks_data(self, stock_codes: List[str], start_date: str, 
                               end_date: str, frequency: str = "d") -> Dict[str, pd.DataFrame]:
        """
        批量获取多只股票的K线数据
        
        Args:
            stock_codes: 股票代码列表
            start_date: 开始日期
            end_date: 结束日期
            frequency: 数据频率
            
        Returns:
            股票数据字典 {股票代码: DataFrame}
        """
        result = {}
        
        for i, code in enumerate(stock_codes):
            logger.info(f"正在获取股票 {code} 数据 ({i+1}/{len(stock_codes)})")
            
            df = self.get_kline_data(code, start_date, end_date, frequency)
            if df is not None and not df.empty:
                result[code] = df
            
            # 避免请求过于频繁
            time.sleep(0.1)
        
        logger.info(f"成功获取 {len(result)} 只股票的数据")
        return result
    
    def get_latest_data(self, stock_codes: List[str], frequency: str = "d") -> Dict[str, pd.DataFrame]:
        """
        获取最新的K线数据
        
        Args:
            stock_codes: 股票代码列表
            frequency: 数据频率
            
        Returns:
            最新数据字典
        """
        # 计算日期范围
        end_date = datetime.now().strftime('%Y-%m-%d')
        
        if frequency == 'd':
            start_date = (datetime.now() - timedelta(days=100)).strftime('%Y-%m-%d')
        elif frequency in ['5', '15', '30', '60']:
            start_date = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
        else:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        
        return self.get_multiple_stocks_data(stock_codes, start_date, end_date, frequency)
    
    def synthesize_kline(self, minute_data: pd.DataFrame, target_frequency: str) -> pd.DataFrame:
        """
        从分钟线数据合成其他周期的K线数据
        
        Args:
            minute_data: 1分钟K线数据
            target_frequency: 目标频率 '5', '15', '30', '60'
            
        Returns:
            合成的K线数据
        """
        if minute_data.empty:
            return pd.DataFrame()
        
        try:
            # 确保时间列是datetime类型
            if 'datetime' not in minute_data.columns:
                minute_data['datetime'] = pd.to_datetime(minute_data['time'])
            
            minute_data = minute_data.set_index('datetime')
            
            # 设置重采样频率
            freq_map = {
                '5': '5T',
                '15': '15T',
                '30': '30T',
                '60': '60T'
            }
            
            freq = freq_map.get(target_frequency, '5T')
            
            # 重采样
            resampled = minute_data.resample(freq).agg({
                'open': 'first',
                'high': 'max',
                'low': 'min',
                'close': 'last',
                'volume': 'sum',
                'amount': 'sum'
            }).dropna()
            
            # 重置索引并格式化时间
            resampled = resampled.reset_index()
            resampled['time'] = resampled['datetime'].dt.strftime('%Y-%m-%d %H:%M:%S')
            resampled['date'] = resampled['datetime'].dt.strftime('%Y-%m-%d')
            
            # 添加其他必要字段
            if 'code' in minute_data.columns:
                resampled['code'] = minute_data['code'].iloc[0]
            
            logger.info(f"成功合成 {target_frequency} 分钟K线数据，共 {len(resampled)} 条")
            return resampled
            
        except Exception as e:
            logger.error(f"合成K线数据时出现异常: {e}")
            return pd.DataFrame()


def test_data_fetcher():
    """测试数据获取器"""
    fetcher = StockDataFetcher()
    
    # 连接数据源
    if not fetcher.connect():
        print("连接数据源失败")
        return
    
    try:
        # 获取股票列表
        print("获取股票列表...")
        stock_list = fetcher.get_all_stock_codes()
        print(f"获取到 {len(stock_list)} 只股票")
        
        if stock_list:
            # 显示前5只股票
            print("前5只股票:")
            for stock in stock_list[:5]:
                print(f"  {stock['code']}: {stock['name']}")
        
        # 获取单只股票的K线数据
        if stock_list:
            test_code = stock_list[0]['code']
            print(f"\n获取股票 {test_code} 的日线数据...")
            
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=60)).strftime('%Y-%m-%d')
            
            df = fetcher.get_kline_data(test_code, start_date, end_date, 'd')
            if df is not None:
                print(f"获取到 {len(df)} 条日线数据")
                print("数据样例:")
                print(df.head())
            
            # 获取分钟线数据
            print(f"\n获取股票 {test_code} 的5分钟数据...")
            minute_start = (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d')
            minute_df = fetcher.get_kline_data(test_code, minute_start, end_date, '5')
            if minute_df is not None:
                print(f"获取到 {len(minute_df)} 条5分钟数据")
                
                # 测试数据合成
                print("\n测试数据合成...")
                synthesized_30min = fetcher.synthesize_kline(minute_df, '30')
                if not synthesized_30min.empty:
                    print(f"合成了 {len(synthesized_30min)} 条30分钟数据")
        
        # 批量获取数据
        if len(stock_list) >= 3:
            print("\n批量获取数据测试...")
            test_codes = [stock['code'] for stock in stock_list[:3]]
            batch_data = fetcher.get_multiple_stocks_data(test_codes, start_date, end_date, 'd')
            print(f"批量获取了 {len(batch_data)} 只股票的数据")
    
    finally:
        # 断开连接
        fetcher.disconnect()


if __name__ == "__main__":
    # 运行测试
    test_data_fetcher()

