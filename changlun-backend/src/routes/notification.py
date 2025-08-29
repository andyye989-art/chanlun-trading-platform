#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通知管理API路由
提供预警设置、通知历史、通知测试等相关接口

作者: Manus AI
日期: 2025-08-17
"""

from flask import Blueprint, request, jsonify, session
from datetime import datetime, date, timedelta
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.models.user import db
from src.models.membership import User, UserAlert
from src.services.notification import alert_service, notification_service, market_news_service

notification_bp = Blueprint('notification', __name__)


@notification_bp.route('/alerts', methods=['GET'])
def get_user_alerts():
    """获取用户预警设置列表"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        is_active = request.args.get('is_active')
        alert_type = request.args.get('alert_type')
        
        query = UserAlert.query.filter_by(user_id=user_id)
        
        if is_active is not None:
            query = query.filter_by(is_active=is_active.lower() == 'true')
        
        if alert_type:
            query = query.filter_by(alert_type=alert_type)
        
        pagination = query.order_by(UserAlert.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': {
                'alerts': [alert.to_dict() for alert in pagination.items],
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': pagination.total,
                    'pages': pagination.pages,
                    'has_next': pagination.has_next,
                    'has_prev': pagination.has_prev
                }
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@notification_bp.route('/alerts', methods=['POST'])
def create_alert():
    """创建预警设置"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['stock_code', 'alert_type', 'conditions']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'缺少必填字段: {field}'
                }), 400
        
        stock_code = data['stock_code']
        alert_type = data['alert_type']
        conditions = data['conditions']
        
        # 验证预警类型
        valid_types = ['price', 'signal', 'volume', 'technical']
        if alert_type not in valid_types:
            return jsonify({
                'success': False,
                'error': f'无效的预警类型，支持的类型: {", ".join(valid_types)}'
            }), 400
        
        # 检查用户预警数量限制
        user = User.query.get(user_id)
        from src.models.membership import MembershipLevel
        level_info = MembershipLevel.query.filter_by(level_code=user.get_membership_level()).first()
        current_count = UserAlert.query.filter_by(user_id=user_id, is_active=True).count()
        
        if level_info and current_count >= level_info.max_alerts:
            return jsonify({
                'success': False,
                'error': f'当前会员等级最多只能创建{level_info.max_alerts}个预警'
            }), 400
        
        # 创建预警
        alert = UserAlert(
            user_id=user_id,
            stock_code=stock_code,
            alert_type=alert_type,
            frequency=data.get('frequency', 'once'),
            notify_email=data.get('notify_email', True),
            notify_sms=data.get('notify_sms', False),
            notify_push=data.get('notify_push', True)
        )
        alert.set_conditions(conditions)
        
        db.session.add(alert)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '预警创建成功',
                'alert': alert.to_dict()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@notification_bp.route('/alerts/<int:alert_id>', methods=['PUT'])
def update_alert(alert_id):
    """更新预警设置"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        alert = UserAlert.query.filter_by(id=alert_id, user_id=user_id).first()
        if not alert:
            return jsonify({
                'success': False,
                'error': '预警不存在'
            }), 404
        
        data = request.get_json()
        
        # 更新允许修改的字段
        updatable_fields = ['is_active', 'frequency', 'notify_email', 'notify_sms', 'notify_push']
        for field in updatable_fields:
            if field in data:
                setattr(alert, field, data[field])
        
        # 更新条件
        if 'conditions' in data:
            alert.set_conditions(data['conditions'])
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '预警更新成功',
                'alert': alert.to_dict()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@notification_bp.route('/alerts/<int:alert_id>', methods=['DELETE'])
def delete_alert(alert_id):
    """删除预警设置"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        alert = UserAlert.query.filter_by(id=alert_id, user_id=user_id).first()
        if not alert:
            return jsonify({
                'success': False,
                'error': '预警不存在'
            }), 404
        
        db.session.delete(alert)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '预警删除成功'
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@notification_bp.route('/test-notification', methods=['POST'])
def test_notification():
    """测试通知功能"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        data = request.get_json()
        notification_type = data.get('type', 'email')
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': '用户不存在'
            }), 404
        
        success = False
        message = ""
        
        if notification_type == 'email' and user.email:
            success = notification_service.send_email(
                user.email,
                "通知测试 - 缠论交易平台",
                "<h1>测试邮件</h1><p>您的邮件通知功能正常工作！</p><p>发送时间：" + 
                datetime.now().strftime('%Y-%m-%d %H:%M:%S') + "</p>"
            )
            message = "测试邮件已发送" if success else "邮件发送失败"
            
        elif notification_type == 'sms' and user.phone:
            success = notification_service.send_sms(
                user.phone,
                "这是一条测试短信，您的短信通知功能正常工作！"
            )
            message = "测试短信已发送" if success else "短信发送失败"
            
        elif notification_type == 'push':
            success = notification_service.send_push_notification(
                user_id,
                "通知测试",
                "您的推送通知功能正常工作！",
                {"test": True}
            )
            message = "测试推送已发送" if success else "推送发送失败"
            
        else:
            return jsonify({
                'success': False,
                'error': '无效的通知类型或缺少联系方式'
            }), 400
        
        return jsonify({
            'success': success,
            'data': {
                'message': message
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@notification_bp.route('/send-signal-alert', methods=['POST'])
def send_signal_alert():
    """发送交易信号预警（用于测试）"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['stock_code', 'signal_type', 'price']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'缺少必填字段: {field}'
                }), 400
        
        signal_data = {
            'signal_type': data['signal_type'],
            'stock_name': data.get('stock_name', data['stock_code']),
            'price': data['price'],
            'probability': data.get('probability', 0.75)
        }
        
        success = alert_service.create_trading_signal_alert(
            user_id,
            data['stock_code'],
            signal_data
        )
        
        return jsonify({
            'success': success,
            'data': {
                'message': '交易信号预警已发送' if success else '预警发送失败'
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@notification_bp.route('/send-market-summary', methods=['POST'])
def send_market_summary():
    """发送市场总结（用于测试）"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        success = market_news_service.send_daily_market_summary(user_id)
        
        return jsonify({
            'success': success,
            'data': {
                'message': '市场总结已发送' if success else '发送失败'
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@notification_bp.route('/notification-stats', methods=['GET'])
def get_notification_stats():
    """获取通知统计信息"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        # 统计用户的预警数据
        total_alerts = UserAlert.query.filter_by(user_id=user_id).count()
        active_alerts = UserAlert.query.filter_by(user_id=user_id, is_active=True).count()
        triggered_alerts = UserAlert.query.filter_by(user_id=user_id).filter(
            UserAlert.trigger_count > 0
        ).count()
        
        # 按类型统计
        alert_types = db.session.query(
            UserAlert.alert_type,
            db.func.count(UserAlert.id).label('count')
        ).filter_by(user_id=user_id).group_by(UserAlert.alert_type).all()
        
        type_stats = {alert_type: count for alert_type, count in alert_types}
        
        # 最近7天的触发统计
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        recent_triggers = UserAlert.query.filter_by(user_id=user_id).filter(
            UserAlert.last_triggered_at >= seven_days_ago
        ).count()
        
        return jsonify({
            'success': True,
            'data': {
                'total_alerts': total_alerts,
                'active_alerts': active_alerts,
                'triggered_alerts': triggered_alerts,
                'recent_triggers': recent_triggers,
                'alert_types': type_stats
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@notification_bp.route('/alert-templates', methods=['GET'])
def get_alert_templates():
    """获取预警模板"""
    try:
        templates = {
            'price': {
                'name': '价格预警',
                'description': '当股票价格达到指定条件时触发',
                'conditions': {
                    'target_price': {'type': 'number', 'required': True, 'description': '目标价格'},
                    'direction': {'type': 'select', 'options': ['above', 'below'], 'required': True, 'description': '方向'}
                }
            },
            'signal': {
                'name': '交易信号预警',
                'description': '当出现缠论交易信号时触发',
                'conditions': {
                    'signal_types': {'type': 'multiselect', 'options': ['一类买点', '二类买点', '三类买点', '一类卖点', '二类卖点', '三类卖点'], 'description': '信号类型'},
                    'min_probability': {'type': 'number', 'min': 0, 'max': 1, 'description': '最小成功概率'}
                }
            },
            'volume': {
                'name': '成交量预警',
                'description': '当成交量异常时触发',
                'conditions': {
                    'volume_threshold': {'type': 'number', 'min': 1, 'description': '放量倍数阈值'},
                    'period': {'type': 'select', 'options': ['5', '10', '20'], 'description': '对比周期（天）'}
                }
            },
            'technical': {
                'name': '技术指标预警',
                'description': '当技术指标满足条件时触发',
                'conditions': {
                    'indicator': {'type': 'select', 'options': ['MACD', 'RSI', 'KDJ'], 'description': '技术指标'},
                    'condition': {'type': 'text', 'description': '触发条件'}
                }
            }
        }
        
        return jsonify({
            'success': True,
            'data': {
                'templates': templates
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# 创建一些模拟预警数据的函数
def create_demo_alerts(user_id: int):
    """为用户创建演示预警数据"""
    try:
        # 检查是否已有预警数据
        if UserAlert.query.filter_by(user_id=user_id).count() > 0:
            return
        
        demo_alerts = [
            {
                'stock_code': 'sh.600000',
                'alert_type': 'price',
                'conditions': {'target_price': 26.0, 'direction': 'above'},
                'frequency': 'once',
                'notify_email': True,
                'notify_push': True
            },
            {
                'stock_code': 'sh.600001',
                'alert_type': 'signal',
                'conditions': {'signal_types': ['一类买点', '二类买点'], 'min_probability': 0.7},
                'frequency': 'always',
                'notify_email': True,
                'notify_push': True
            },
            {
                'stock_code': 'sz.000001',
                'alert_type': 'volume',
                'conditions': {'volume_threshold': 2.0, 'period': '10'},
                'frequency': 'daily',
                'notify_push': True
            }
        ]
        
        for alert_data in demo_alerts:
            alert = UserAlert(
                user_id=user_id,
                stock_code=alert_data['stock_code'],
                alert_type=alert_data['alert_type'],
                frequency=alert_data['frequency'],
                notify_email=alert_data.get('notify_email', False),
                notify_sms=alert_data.get('notify_sms', False),
                notify_push=alert_data.get('notify_push', True)
            )
            alert.set_conditions(alert_data['conditions'])
            db.session.add(alert)
        
        db.session.commit()
        print(f"为用户{user_id}创建演示预警数据成功")
        
    except Exception as e:
        db.session.rollback()
        print(f"创建演示预警数据失败: {e}")


@notification_bp.route('/init-demo-alerts', methods=['POST'])
def init_demo_alerts():
    """初始化演示预警数据"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        create_demo_alerts(user_id)
        
        return jsonify({
            'success': True,
            'data': {
                'message': '演示预警数据初始化成功'
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

