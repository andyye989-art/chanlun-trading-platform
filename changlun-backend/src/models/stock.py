#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据模型
定义股票相关的数据库模型

作者: Manus AI
日期: 2025-08-17
"""

from src.models.user import db
from datetime import datetime
import json


class Stock(db.Model):
    """股票基本信息模型"""
    __tablename__ = 'stocks'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)  # 股票代码
    name = db.Column(db.String(100), nullable=False)  # 股票名称
    industry = db.Column(db.String(50))  # 所属行业
    market = db.Column(db.String(10))  # 市场（SH/SZ）
    ipo_date = db.Column(db.Date)  # 上市日期
    status = db.Column(db.String(20), default='active')  # 状态
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    kline_data = db.relationship('KLineData', backref='stock', lazy='dynamic', cascade='all, delete-orphan')
    selected_stocks = db.relationship('SelectedStock', backref='stock', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'industry': self.industry,
            'market': self.market,
            'ipo_date': self.ipo_date.isoformat() if self.ipo_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class KLineData(db.Model):
    """K线数据模型"""
    __tablename__ = 'kline_data'
    
    id = db.Column(db.Integer, primary_key=True)
    stock_id = db.Column(db.Integer, db.ForeignKey('stocks.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)  # 交易日期
    time = db.Column(db.String(20))  # 时间（分钟线用）
    frequency = db.Column(db.String(10), nullable=False, index=True)  # 周期（1m, 5m, 30m, 1d, 1w, 1M）
    
    # OHLCV数据
    open_price = db.Column(db.Float, nullable=False)
    high_price = db.Column(db.Float, nullable=False)
    low_price = db.Column(db.Float, nullable=False)
    close_price = db.Column(db.Float, nullable=False)
    volume = db.Column(db.BigInteger, nullable=False)
    amount = db.Column(db.Float)  # 成交额
    
    # 技术指标
    ma5 = db.Column(db.Float)
    ma10 = db.Column(db.Float)
    ma20 = db.Column(db.Float)
    ma60 = db.Column(db.Float)
    
    # MACD指标
    dif = db.Column(db.Float)
    dea = db.Column(db.Float)
    macd = db.Column(db.Float)
    
    # 其他指标
    turnover_rate = db.Column(db.Float)  # 换手率
    pct_change = db.Column(db.Float)  # 涨跌幅
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 复合索引
    __table_args__ = (
        db.Index('idx_stock_date_freq', 'stock_id', 'date', 'frequency'),
        db.UniqueConstraint('stock_id', 'date', 'time', 'frequency', name='uq_kline_data'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'stock_id': self.stock_id,
            'date': self.date.isoformat(),
            'time': self.time,
            'frequency': self.frequency,
            'open': self.open_price,
            'high': self.high_price,
            'low': self.low_price,
            'close': self.close_price,
            'volume': self.volume,
            'amount': self.amount,
            'ma5': self.ma5,
            'ma10': self.ma10,
            'ma20': self.ma20,
            'ma60': self.ma60,
            'dif': self.dif,
            'dea': self.dea,
            'macd': self.macd,
            'turnover_rate': self.turnover_rate,
            'pct_change': self.pct_change,
            'created_at': self.created_at.isoformat()
        }


class SelectedStock(db.Model):
    """自选股票模型"""
    __tablename__ = 'selected_stocks'
    
    id = db.Column(db.Integer, primary_key=True)
    stock_id = db.Column(db.Integer, db.ForeignKey('stocks.id'), nullable=False, index=True)
    entry_date = db.Column(db.Date, nullable=False)  # 入选日期
    entry_price = db.Column(db.Float, nullable=False)  # 入选价格
    entry_reason = db.Column(db.Text)  # 入选原因
    
    # 风险评估
    risk_level = db.Column(db.String(20))  # 风险等级：low, medium, high
    priority_score = db.Column(db.Float)  # 优先级评分
    
    # 状态
    status = db.Column(db.String(20), default='active')  # active, removed
    exit_date = db.Column(db.Date)  # 移出日期
    exit_reason = db.Column(db.Text)  # 移出原因
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'stock_id': self.stock_id,
            'stock_code': self.stock.code if self.stock else None,
            'stock_name': self.stock.name if self.stock else None,
            'industry': self.stock.industry if self.stock else None,
            'entry_date': self.entry_date.isoformat(),
            'entry_price': self.entry_price,
            'entry_reason': self.entry_reason,
            'risk_level': self.risk_level,
            'priority_score': self.priority_score,
            'status': self.status,
            'exit_date': self.exit_date.isoformat() if self.exit_date else None,
            'exit_reason': self.exit_reason,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class ChangLunAnalysis(db.Model):
    """缠论分析结果模型"""
    __tablename__ = 'changlun_analysis'
    
    id = db.Column(db.Integer, primary_key=True)
    stock_id = db.Column(db.Integer, db.ForeignKey('stocks.id'), nullable=False, index=True)
    frequency = db.Column(db.String(10), nullable=False, index=True)  # 分析周期
    analysis_date = db.Column(db.Date, nullable=False, index=True)  # 分析日期
    
    # 分型数据（JSON格式存储）
    fenxings = db.Column(db.Text)  # 分型点列表
    bis = db.Column(db.Text)  # 笔列表
    line_segments = db.Column(db.Text)  # 线段列表
    zhongshus = db.Column(db.Text)  # 中枢列表
    
    # 走势分析
    trend_type = db.Column(db.String(20))  # 走势类型：up, down, consolidation
    trend_strength = db.Column(db.Float)  # 走势强度
    
    # 交易信号
    trading_signals = db.Column(db.Text)  # 交易信号列表（JSON）
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 复合索引
    __table_args__ = (
        db.Index('idx_stock_freq_date', 'stock_id', 'frequency', 'analysis_date'),
        db.UniqueConstraint('stock_id', 'frequency', 'analysis_date', name='uq_changlun_analysis'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'stock_id': self.stock_id,
            'frequency': self.frequency,
            'analysis_date': self.analysis_date.isoformat(),
            'fenxings': json.loads(self.fenxings) if self.fenxings else [],
            'bis': json.loads(self.bis) if self.bis else [],
            'line_segments': json.loads(self.line_segments) if self.line_segments else [],
            'zhongshus': json.loads(self.zhongshus) if self.zhongshus else [],
            'trend_type': self.trend_type,
            'trend_strength': self.trend_strength,
            'trading_signals': json.loads(self.trading_signals) if self.trading_signals else [],
            'created_at': self.created_at.isoformat()
        }
    
    def set_fenxings(self, fenxings_list):
        """设置分型数据"""
        self.fenxings = json.dumps([f.__dict__ if hasattr(f, '__dict__') else f for f in fenxings_list])
    
    def set_bis(self, bis_list):
        """设置笔数据"""
        self.bis = json.dumps([b.__dict__ if hasattr(b, '__dict__') else b for b in bis_list])
    
    def set_line_segments(self, segments_list):
        """设置线段数据"""
        self.line_segments = json.dumps([s.__dict__ if hasattr(s, '__dict__') else s for s in segments_list])
    
    def set_zhongshus(self, zhongshus_list):
        """设置中枢数据"""
        self.zhongshus = json.dumps([z.__dict__ if hasattr(z, '__dict__') else z for z in zhongshus_list])
    
    def set_trading_signals(self, signals_list):
        """设置交易信号数据"""
        self.trading_signals = json.dumps([s.__dict__ if hasattr(s, '__dict__') else s for s in signals_list])


class TradingSignal(db.Model):
    """交易信号模型"""
    __tablename__ = 'trading_signals'
    
    id = db.Column(db.Integer, primary_key=True)
    stock_id = db.Column(db.Integer, db.ForeignKey('stocks.id'), nullable=False, index=True)
    frequency = db.Column(db.String(10), nullable=False)  # 信号周期
    signal_date = db.Column(db.Date, nullable=False, index=True)  # 信号日期
    signal_time = db.Column(db.String(20))  # 信号时间
    
    # 信号信息
    signal_type = db.Column(db.String(50), nullable=False)  # 信号类型
    signal_price = db.Column(db.Float, nullable=False)  # 信号价格
    probability = db.Column(db.Float)  # 成功概率
    position_advice = db.Column(db.Float)  # 仓位建议（-1到1）
    
    # 信号状态
    status = db.Column(db.String(20), default='active')  # active, triggered, expired
    triggered_date = db.Column(db.Date)  # 触发日期
    result = db.Column(db.String(20))  # 结果：success, failure, pending
    
    # 描述信息
    description = db.Column(db.Text)  # 信号描述
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    stock = db.relationship('Stock', backref='trading_signals')
    
    def to_dict(self):
        return {
            'id': self.id,
            'stock_id': self.stock_id,
            'stock_code': self.stock.code if self.stock else None,
            'stock_name': self.stock.name if self.stock else None,
            'frequency': self.frequency,
            'signal_date': self.signal_date.isoformat(),
            'signal_time': self.signal_time,
            'signal_type': self.signal_type,
            'signal_price': self.signal_price,
            'probability': self.probability,
            'position_advice': self.position_advice,
            'status': self.status,
            'triggered_date': self.triggered_date.isoformat() if self.triggered_date else None,
            'result': self.result,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class MarketData(db.Model):
    """市场数据模型"""
    __tablename__ = 'market_data'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, unique=True, index=True)
    
    # 指数数据
    shanghai_index = db.Column(db.Float)  # 上证指数
    shanghai_change = db.Column(db.Float)  # 上证涨跌幅
    shenzhen_index = db.Column(db.Float)  # 深证成指
    shenzhen_change = db.Column(db.Float)  # 深证涨跌幅
    
    # 市场统计
    total_stocks = db.Column(db.Integer)  # 总股票数
    rising_stocks = db.Column(db.Integer)  # 上涨股票数
    falling_stocks = db.Column(db.Integer)  # 下跌股票数
    unchanged_stocks = db.Column(db.Integer)  # 平盘股票数
    
    # 成交数据
    total_volume = db.Column(db.Float)  # 总成交额（亿元）
    total_turnover = db.Column(db.Float)  # 总换手率
    
    # 市场情绪
    fear_greed_index = db.Column(db.Float)  # 恐慌贪婪指数
    market_sentiment = db.Column(db.String(20))  # 市场情绪
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat(),
            'shanghai_index': self.shanghai_index,
            'shanghai_change': self.shanghai_change,
            'shenzhen_index': self.shenzhen_index,
            'shenzhen_change': self.shenzhen_change,
            'total_stocks': self.total_stocks,
            'rising_stocks': self.rising_stocks,
            'falling_stocks': self.falling_stocks,
            'unchanged_stocks': self.unchanged_stocks,
            'total_volume': self.total_volume,
            'total_turnover': self.total_turnover,
            'fear_greed_index': self.fear_greed_index,
            'market_sentiment': self.market_sentiment,
            'created_at': self.created_at.isoformat()
        }

