#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票相关API路由
提供股票数据、选股结果、技术分析等API接口

作者: Manus AI
日期: 2025-08-17
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, date, timedelta
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.models.stock import db, Stock, KLineData, SelectedStock, ChangLunAnalysis, TradingSignal, MarketData
from changlun_algorithm import ChangLunAnalyzer
from stock_selection import StockSelector
from data_fetcher import StockDataFetcher
import pandas as pd
import numpy as np
import json

stock_bp = Blueprint("stock", __name__)

# 初始化分析器
changlun_analyzer = ChangLunAnalyzer()
stock_selector = StockSelector()
data_fetcher = StockDataFetcher()


@stock_bp.route("/stocks", methods=["GET"])
def get_stocks():
    """获取股票列表"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 50, type=int)
        search = request.args.get("search", "")
        industry = request.args.get("industry", "")
        
        query = Stock.query
        
        # 搜索过滤
        if search:
            query = query.filter(
                db.or_(
                    Stock.code.contains(search),
                    Stock.name.contains(search)
                )
            )
        
        # 行业过滤
        if industry:
            query = query.filter(Stock.industry == industry)
        
        # 分页
        pagination = query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        stocks = [stock.to_dict() for stock in pagination.items]
        
        return jsonify({
            "success": True,
            "data": {
                "stocks": stocks,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": pagination.total,
                    "pages": pagination.pages,
                    "has_next": pagination.has_next,
                    "has_prev": pagination.has_prev
                }
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@stock_bp.route("/stocks/<stock_code>", methods=["GET"])
def get_stock_detail(stock_code):
    """获取股票详细信息"""
    try:
        stock = Stock.query.filter_by(code=stock_code).first()
        if not stock:
            return jsonify({
                "success": False,
                "error": "股票不存在"
            }), 404
        
        return jsonify({
            "success": True,
            "data": stock.to_dict()
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@stock_bp.route("/stocks/<stock_code>/kline", methods=["GET"])
def get_kline_data(stock_code):
    """获取K线数据"""
    try:
        frequency = request.args.get("frequency", "1d")
        start_date_str = request.args.get("start_date")
        end_date_str = request.args.get("end_date")
        limit = request.args.get("limit", 100, type=int)
        
        stock = Stock.query.filter_by(code=stock_code).first()
        if not stock:
            return jsonify({
                "success": False,
                "error": "股票不存在"
            }), 404
        
        query = KLineData.query.filter_by(
            stock_id=stock.id,
            frequency=frequency
        )
        
        # 日期过滤
        if start_date_str:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            query = query.filter(KLineData.date >= start_date)
        
        if end_date_str:
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            query = query.filter(KLineData.date <= end_date)
        
        # 限制数量并按日期排序
        kline_data_db = query.order_by(KLineData.date.desc()).limit(limit).all()
        kline_data_db.reverse()  # 按时间正序
        
        # 如果数据库中没有数据，生成模拟数据
        if not kline_data_db:
            kline_data = generate_mock_kline_data(stock_code, frequency, limit)
        else:
            kline_data = [kline.to_dict() for kline in kline_data_db]
        
        return jsonify({
            "success": True,
            "data": {
                "stock_code": stock_code,
                "frequency": frequency,
                "kline_data": kline_data
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@stock_bp.route("/stocks/<stock_code>/changlun-analysis", methods=["GET"])
def get_changlun_analysis(stock_code):
    """获取缠论分析结果"""
    try:
        frequency = request.args.get("frequency", "1d")
        
        stock = Stock.query.filter_by(code=stock_code).first()
        if not stock:
            return jsonify({
                "success": False,
                "error": "股票不存在"
            }), 404
        
        # 查询最新的分析结果
        analysis = ChangLunAnalysis.query.filter_by(
            stock_id=stock.id,
            frequency=frequency
        ).order_by(ChangLunAnalysis.analysis_date.desc()).first()
        
        if not analysis:
            # 如果没有分析结果，生成模拟数据
            analysis_data = generate_mock_changlun_analysis(stock_code, frequency)
        else:
            analysis_data = analysis.to_dict()
        
        return jsonify({
            "success": True,
            "data": analysis_data
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@stock_bp.route("/selected-stocks", methods=["GET"])
def get_selected_stocks():
    """获取自选股票列表"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 50, type=int)
        status = request.args.get("status", "active")
        
        query = SelectedStock.query.filter_by(status=status)
        
        # 分页
        pagination = query.order_by(SelectedStock.priority_score.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        # 如果数据库中没有数据，生成模拟数据
        if pagination.total == 0:
            selected_stocks = generate_mock_selected_stocks()
        else:
            selected_stocks = [stock.to_dict() for stock in pagination.items]
        
        return jsonify({
            "success": True,
            "data": {
                "selected_stocks": selected_stocks,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": pagination.total or len(selected_stocks),
                    "pages": pagination.pages or 1,
                    "has_next": pagination.has_next,
                    "has_prev": pagination.has_prev
                }
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@stock_bp.route("/trading-signals", methods=["GET"])
def get_trading_signals():
    """获取交易信号"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        signal_type = request.args.get("signal_type", "")
        status = request.args.get("status", "active")
        
        query = TradingSignal.query.filter_by(status=status)
        
        if signal_type:
            query = query.filter(TradingSignal.signal_type.contains(signal_type))
        
        # 分页
        pagination = query.order_by(TradingSignal.signal_date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        # 如果数据库中没有数据，生成模拟数据
        if pagination.total == 0:
            trading_signals = generate_mock_trading_signals()
        else:
            trading_signals = [signal.to_dict() for signal in pagination.items]
        
        return jsonify({
            "success": True,
            "data": {
                "trading_signals": trading_signals,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": pagination.total or len(trading_signals),
                    "pages": pagination.pages or 1,
                    "has_next": pagination.has_next,
                    "has_prev": pagination.has_prev
                }
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@stock_bp.route("/market-data", methods=["GET"])
def get_market_data():
    """获取市场数据"""
    try:
        target_date = request.args.get("date")
        
        if target_date:
            target_date = datetime.strptime(target_date, "%Y-%m-%d").date()
        else:
            target_date = date.today()
        
        market_data = MarketData.query.filter_by(date=target_date).first()
        
        if not market_data:
            # 如果没有数据，生成模拟数据
            market_data = generate_mock_market_data()
        else:
            market_data = market_data.to_dict()
        
        return jsonify({
            "success": True,
            "data": market_data
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@stock_bp.route("/daily-selection", methods=["POST"])
def run_daily_selection():
    """执行每日选股"""
    try:
        # 这里应该调用实际的选股算法
        # 为了演示，我们返回模拟结果
        
        selected_stocks = generate_mock_selected_stocks()
        
        return jsonify({
            "success": True,
            "data": {
                "message": "选股任务执行完成",
                "selected_count": len(selected_stocks),
                "selected_stocks": selected_stocks[:10]  # 返回前10只
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@stock_bp.route("/backtest", methods=["POST"])
def run_backtest():
    """运行历史回测"""
    try:
        data = request.get_json()
        stock_code = data.get("stock_code")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        frequency = data.get("frequency", "1d")
        
        if not all([stock_code, start_date, end_date]):
            return jsonify({
                "success": False,
                "error": "缺少必要参数"
            }), 400
        
        # 这里应该调用实际的回测算法
        # 为了演示，我们返回模拟结果
        
        backtest_result = {
            "stock_code": stock_code,
            "start_date": start_date,
            "end_date": end_date,
            "frequency": frequency,
            "total_signals": 15,
            "successful_signals": 9,
            "success_rate": 60.0,
            "total_return": 12.5,
            "max_drawdown": -5.2,
            "sharpe_ratio": 1.35,
            "signals": generate_mock_backtest_signals()
        }
        
        return jsonify({
            "success": True,
            "data": backtest_result
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# 模拟数据生成函数

def generate_mock_kline_data(stock_code, frequency, limit=100):
    """生成模拟K线数据"""
    data = []
    base_price = 10 + np.random.rand() * 20
    # 确保日期是递增的，从过去某个日期开始
    start_date = datetime.now() - timedelta(days=limit * 1.5) # 留出一些余量
    
    for i in range(limit):
        current_date = start_date + timedelta(days=i)
        
        # 生成价格波动
        change = np.random.normal(0, 0.02)
        base_price = max(5, base_price * (1 + change))
        
        open_price = base_price * (1 + np.random.normal(0, 0.005))
        close_price = base_price * (1 + np.random.normal(0, 0.005))
        high_price = max(open_price, close_price) * (1 + np.random.exponential(0.01))
        low_price = min(open_price, close_price) * (1 - np.random.exponential(0.01))
        volume = np.random.randint(1000000, 50000000)
        
        data.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "time": current_date.strftime("%H:%M:%S"),
            "frequency": frequency,
            "open": round(open_price, 2),
            "high": round(high_price, 2),
            "low": round(low_price, 2),
            "close": round(close_price, 2),
            "volume": volume,
            "amount": round(volume * close_price, 2),
            "ma5": round(base_price * 0.98, 2),
            "ma10": round(base_price * 0.97, 2), # 添加ma10
            "ma20": round(base_price * 0.95, 2),
            "macd": round(np.sin(i * 0.1) * 0.2, 4),
            "dif": round(np.sin(i * 0.1) * 0.15, 4), # 添加dif
            "dea": round(np.sin(i * 0.1) * 0.1, 4), # 添加dea
            "pct_change": round(change * 100, 2)
        })
    
    return data


def generate_mock_changlun_analysis(stock_code, frequency):
    """生成模拟缠论分析数据"""
    fenxings = []
    bis = []
    line_segments = []
    zhongshus = []
    trading_signals = []
    
    # 模拟生成分型点
    for i in range(5):
        fenxings.append({
            "index": i * 10 + 5,
            "date": (datetime.now() - timedelta(days=50-i*10)).strftime("%Y-%m-%d"),
            "price": round(10 + np.random.rand() * 10, 2),
            "type": "top" if i % 2 == 0 else "bottom"
        })
    
    # 模拟生成笔
    for i in range(4):
        bis.append({
            "start_index": i * 10 + 5,
            "end_index": (i + 1) * 10 + 5,
            "start_date": (datetime.now() - timedelta(days=50-i*10)).strftime("%Y-%m-%d"),
            "end_date": (datetime.now() - timedelta(days=50-(i+1)*10)).strftime("%Y-%m-%d"),
            "start_price": round(10 + np.random.rand() * 10, 2),
            "end_price": round(10 + np.random.rand() * 10, 2),
            "type": "up" if i % 2 == 0 else "down"
        })

    # 模拟生成线段
    for i in range(2):
        line_segments.append({
            "start_index": i * 20 + 5,
            "end_index": (i + 1) * 20 + 5,
            "start_date": (datetime.now() - timedelta(days=50-i*20)).strftime("%Y-%m-%d"),
            "end_date": (datetime.now() - timedelta(days=50-(i+1)*20)).strftime("%Y-%m-%d"),
            "start_price": round(10 + np.random.rand() * 10, 2),
            "end_price": round(10 + np.random.rand() * 10, 2),
            "type": "up" if i % 2 == 0 else "down"
        })

    # 模拟生成中枢
    if len(fenxings) >= 3:
        zhongshus.append({
            "start_index": fenxings[0]["index"],
            "end_index": fenxings[2]["index"],
            "start_date": fenxings[0]["date"],
            "end_date": fenxings[2]["date"],
            "high": max(f["price"] for f in fenxings[0:3]),
            "low": min(f["price"] for f in fenxings[0:3])
        })
    
    # 生成交易信号
    signal_types = ["一类买点", "二类买点", "三类买点", "一类卖点", "二类卖点"]
    for i in range(3):
        signal_type = np.random.choice(signal_types)
        trading_signals.append({
            "date": (datetime.now() - timedelta(days=30-i*10)).strftime("%Y-%m-%d"),
            "price": round(10 + np.random.rand() * 10, 2),
            "signal_type": signal_type,
            "probability": round(0.5 + np.random.rand() * 0.4, 2),
            "position_advice": round((np.random.rand() - 0.5) * 0.8, 2)
        })
    
    return {
        "stock_code": stock_code,
        "frequency": frequency,
        "analysis_date": datetime.now().strftime("%Y-%m-%d"),
        "fenxings": fenxings,
        "bis": bis,
        "line_segments": line_segments,
        "zhongshus": zhongshus,
        "trend_type": np.random.choice(["上涨", "下跌", "盘整"]),
        "trend_strength": round(np.random.rand(), 2),
        "trading_signals": trading_signals
    }


def generate_mock_selected_stocks():
    """生成模拟自选股票数据"""
    industries = ["银行", "证券", "保险", "房地产", "钢铁", "煤炭", "有色金属", "化工", "医药", "食品饮料"]
    risk_levels = ["low", "medium", "high"]
    
    stocks = []
    for i in range(50):
        is_shanghai = i < 25
        code = f"sh.60{i:04d}" if is_shanghai else f"sz.00{i-25:04d}"
        
        stocks.append({
            "id": i + 1,
            "stock_code": code,
            "stock_name": f"股票{i:03d}",
            "industry": np.random.choice(industries),
            "entry_date": (datetime.now() - timedelta(days=np.random.randint(1, 30))).strftime("%Y-%m-%d"),
            "entry_price": round(8 + np.random.rand() * 40, 2),
            "entry_reason": "; ".join(np.random.choice(["突破20日均线", "20日均线支撑", "形成底分型", "成交量放大"], 
                                                     size=np.random.randint(1, 4), replace=False)),
            "risk_level": np.random.choice(risk_levels),
            "priority_score": round(np.random.rand() * 10, 2),
            "status": "active"
        })
    
    return stocks


def generate_mock_trading_signals():
    """生成模拟交易信号数据"""
    signal_types = ["一类买点", "二类买点", "三类买点", "一类卖点", "二类卖点", "三类卖点"]
    
    signals = []
    for i in range(20):
        is_shanghai = i < 10
        code = f"sh.60{i:04d}" if is_shanghai else f"sz.00{i-10:04d}"
        signal_type = np.random.choice(signal_types)
        
        signals.append({
            "id": i + 1,
            "stock_code": code,
            "stock_name": f"股票{i:03d}",
            "frequency": np.random.choice(["1d", "30m", "5m"]),
            "signal_date": (datetime.now() - timedelta(days=np.random.randint(0, 7))).strftime("%Y-%m-%d"),
            "signal_time": f"{np.random.randint(9, 15):02d}:{np.random.randint(0, 59):02d}:00",
            "signal_type": signal_type,
            "signal_price": round(8 + np.random.rand() * 40, 2),
            "probability": round(0.5 + np.random.rand() * 0.4, 2),
            "position_advice": round((np.random.rand() - 0.5) * 0.8, 2),
            "status": "active",
            "description": f"{signal_type}信号，建议关注"
        })
    
    return signals


def generate_mock_market_data():
    """生成模拟市场数据"""
    return {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "sh_index": round(3000 + np.random.rand() * 200, 2),
        "sz_index": round(10000 + np.random.rand() * 2000, 2),
        "change_ratio": round(np.random.normal(0, 0.03), 4),
        "volume": round(np.random.rand() * 10000, 1),
        "up_count": np.random.randint(1000, 3000),
        "down_count": np.random.randint(1000, 3000),
        "sentiment_index": np.random.randint(0, 100),
        "sentiment_text": np.random.choice(["极度恐慌", "恐慌", "中性", "贪婪", "极度贪婪"])
    }


def generate_mock_backtest_signals():
    """生成模拟回测信号数据"""
    signal_types = ["一类买点", "二类买点", "三类买点", "一类卖点", "二类卖点", "三类卖点"]
    signals = []
    for i in range(10):
        signals.append({
            "date": (datetime.now() - timedelta(days=i*5)).strftime("%Y-%m-%d"),
            "price": round(10 + np.random.rand() * 10, 2),
            "signal_type": np.random.choice(signal_types),
            "is_successful": np.random.choice([True, False])
        })
    return signals


