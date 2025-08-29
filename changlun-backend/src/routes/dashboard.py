#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
仪表板API路由
提供仪表板相关的数据接口

作者: Manus AI
日期: 2025-08-17
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, date, timedelta
import numpy as np

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard/overview', methods=['GET'])
def get_dashboard_overview():
    """获取仪表板概览数据"""
    try:
        user_level = request.args.get('user_level', 'basic')
        
        # 生成模拟数据
        overview_data = {
            'market_data': {
                'shanghai_index': round(3200 + np.random.normal(0, 50), 2),
                'shanghai_change': round(np.random.normal(0, 1.5), 2),
                'shenzhen_index': round(12000 + np.random.normal(0, 200), 2),
                'shenzhen_change': round(np.random.normal(0, 1.5), 2),
                'total_stocks': 4856,
                'rising_stocks': np.random.randint(2000, 3000),
                'falling_stocks': np.random.randint(1500, 2500),
                'unchanged_stocks': np.random.randint(200, 500),
                'total_volume': round(8000 + np.random.normal(0, 1000), 1)
            },
            'user_stats': generate_user_stats(user_level),
            'alerts': generate_recent_alerts(),
            'performance': generate_performance_data(),
            'market_sentiment': {
                'fear_greed_index': round(np.random.uniform(20, 80), 1),
                'sentiment': np.random.choice(['极度恐慌', '恐慌', '中性', '贪婪', '极度贪婪']),
                'description': '当前市场情绪偏向中性，投资者情绪相对稳定'
            }
        }
        
        return jsonify({
            'success': True,
            'data': overview_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@dashboard_bp.route('/dashboard/alerts', methods=['GET'])
def get_dashboard_alerts():
    """获取仪表板预警信息"""
    try:
        limit = request.args.get('limit', 10, type=int)
        alert_type = request.args.get('type', '')  # buy, sell, warning
        
        alerts = generate_recent_alerts(limit, alert_type)
        
        return jsonify({
            'success': True,
            'data': {
                'alerts': alerts,
                'total_count': len(alerts),
                'unread_count': len([a for a in alerts if not a.get('read', False)])
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@dashboard_bp.route('/dashboard/performance', methods=['GET'])
def get_performance_data():
    """获取交易绩效数据"""
    try:
        period = request.args.get('period', '1M')  # 1W, 1M, 3M, 6M, 1Y
        
        performance_data = generate_performance_data(period)
        
        return jsonify({
            'success': True,
            'data': performance_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@dashboard_bp.route('/dashboard/quick-stats', methods=['GET'])
def get_quick_stats():
    """获取快速统计数据"""
    try:
        stats = {
            'today_signals': np.random.randint(5, 15),
            'active_positions': np.random.randint(8, 20),
            'success_rate_today': round(np.random.uniform(55, 85), 1),
            'portfolio_change': round(np.random.normal(0.5, 2), 2),
            'top_gainers': generate_top_gainers(),
            'top_losers': generate_top_losers(),
            'most_active': generate_most_active()
        }
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@dashboard_bp.route('/dashboard/market-heatmap', methods=['GET'])
def get_market_heatmap():
    """获取市场热力图数据"""
    try:
        industries = [
            '银行', '证券', '保险', '房地产', '钢铁', '煤炭', 
            '有色金属', '化工', '医药', '食品饮料', '电子', '计算机'
        ]
        
        heatmap_data = []
        for industry in industries:
            heatmap_data.append({
                'industry': industry,
                'change_percent': round(np.random.normal(0, 3), 2),
                'volume_ratio': round(np.random.uniform(0.8, 1.5), 2),
                'stock_count': np.random.randint(50, 200),
                'rising_count': np.random.randint(20, 120),
                'falling_count': np.random.randint(20, 120)
            })
        
        return jsonify({
            'success': True,
            'data': {
                'heatmap': heatmap_data,
                'update_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def generate_user_stats(user_level):
    """生成用户统计数据"""
    level_configs = {
        'basic': {'max_selected': 5, 'max_tracked': 3},
        'pro': {'max_selected': 20, 'max_tracked': 10},
        'premium': {'max_selected': 50, 'max_tracked': 20}
    }
    
    config = level_configs.get(user_level, level_configs['basic'])
    
    return {
        'user_level': user_level,
        'selected_stocks': np.random.randint(1, config['max_selected']),
        'max_selected_stocks': config['max_selected'],
        'tracked_stocks': np.random.randint(1, config['max_tracked']),
        'max_tracked_stocks': config['max_tracked'],
        'total_signals': np.random.randint(100, 300),
        'successful_signals': np.random.randint(60, 200),
        'membership_days': np.random.randint(10, 300),
        'membership_expiry': (datetime.now() + timedelta(days=np.random.randint(30, 365))).strftime('%Y-%m-%d')
    }


def generate_recent_alerts(limit=10, alert_type=''):
    """生成最近的预警信息"""
    alert_types = ['buy', 'sell', 'warning'] if not alert_type else [alert_type]
    signal_types = {
        'buy': ['一类买点', '二类买点', '三类买点'],
        'sell': ['一类卖点', '二类卖点', '三类卖点'],
        'warning': ['击穿20日均线', '成交量异常', '技术指标背离']
    }
    
    alerts = []
    for i in range(limit):
        alert_type_selected = np.random.choice(alert_types)
        signal_type = np.random.choice(signal_types[alert_type_selected])
        
        is_shanghai = i < limit // 2
        code = f"sh.60{i:04d}" if is_shanghai else f"sz.00{i-(limit//2):04d}"
        
        alerts.append({
            'id': i + 1,
            'type': alert_type_selected,
            'stock_code': code,
            'stock_name': f'股票{i:03d}',
            'signal_type': signal_type,
            'probability': round(0.5 + np.random.rand() * 0.4, 2),
            'price': round(8 + np.random.rand() * 40, 2),
            'time': (datetime.now() - timedelta(hours=np.random.randint(0, 24))).strftime('%Y-%m-%d %H:%M:%S'),
            'read': np.random.rand() > 0.3,  # 70%已读
            'priority': np.random.choice(['high', 'medium', 'low'])
        })
    
    return alerts


def generate_performance_data(period='1M'):
    """生成绩效数据"""
    # 根据周期生成不同长度的数据
    period_days = {
        '1W': 7,
        '1M': 30,
        '3M': 90,
        '6M': 180,
        '1Y': 365
    }
    
    days = period_days.get(period, 30)
    
    # 生成每日收益率数据
    daily_returns = []
    cumulative_return = 0
    
    for i in range(days):
        daily_return = np.random.normal(0.1, 1.5)  # 平均日收益0.1%，标准差1.5%
        cumulative_return += daily_return
        
        daily_returns.append({
            'date': (datetime.now() - timedelta(days=days-i)).strftime('%Y-%m-%d'),
            'daily_return': round(daily_return, 2),
            'cumulative_return': round(cumulative_return, 2)
        })
    
    return {
        'period': period,
        'total_return': round(cumulative_return, 2),
        'win_rate': round(np.random.uniform(55, 75), 1),
        'max_drawdown': round(np.random.uniform(-15, -5), 2),
        'sharpe_ratio': round(np.random.uniform(0.8, 2.0), 2),
        'volatility': round(np.random.uniform(15, 25), 2),
        'daily_returns': daily_returns,
        'monthly_returns': generate_monthly_returns()
    }


def generate_monthly_returns():
    """生成月度收益率数据"""
    months = []
    for i in range(12):
        month_date = datetime.now() - timedelta(days=30*i)
        months.append({
            'month': month_date.strftime('%Y-%m'),
            'return': round(np.random.normal(2, 5), 2)
        })
    
    return list(reversed(months))


def generate_top_gainers():
    """生成涨幅榜"""
    gainers = []
    for i in range(5):
        code = f"sh.60{i:04d}"
        gainers.append({
            'stock_code': code,
            'stock_name': f'股票{i:03d}',
            'change_percent': round(np.random.uniform(5, 10), 2),
            'price': round(8 + np.random.rand() * 40, 2)
        })
    
    return sorted(gainers, key=lambda x: x['change_percent'], reverse=True)


def generate_top_losers():
    """生成跌幅榜"""
    losers = []
    for i in range(5):
        code = f"sz.00{i:04d}"
        losers.append({
            'stock_code': code,
            'stock_name': f'股票{i+100:03d}',
            'change_percent': round(np.random.uniform(-10, -5), 2),
            'price': round(8 + np.random.rand() * 40, 2)
        })
    
    return sorted(losers, key=lambda x: x['change_percent'])


def generate_most_active():
    """生成成交活跃榜"""
    active = []
    for i in range(5):
        code = f"sh.60{i+10:04d}"
        active.append({
            'stock_code': code,
            'stock_name': f'股票{i+200:03d}',
            'volume': np.random.randint(100000000, 500000000),
            'turnover_rate': round(np.random.uniform(5, 15), 2),
            'change_percent': round(np.random.normal(0, 3), 2)
        })
    
    return sorted(active, key=lambda x: x['volume'], reverse=True)

