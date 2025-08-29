#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
会员管理API路由
提供会员等级、订阅管理、用户偏好等相关接口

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
from src.models.membership import User, Membership, MembershipLevel, UserPreference, UserStock, UserAlert

membership_bp = Blueprint('membership', __name__)


@membership_bp.route('/levels', methods=['GET'])
def get_membership_levels():
    """获取会员等级列表"""
    try:
        levels = MembershipLevel.query.filter_by(is_active=True).order_by(MembershipLevel.sort_order).all()
        
        return jsonify({
            'success': True,
            'data': {
                'levels': [level.to_dict() for level in levels]
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@membership_bp.route('/current', methods=['GET'])
def get_current_membership():
    """获取当前用户的会员信息"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': '用户不存在'
            }), 404
        
        current_membership = user.get_current_membership()
        membership_level = user.get_membership_level()
        
        # 获取会员等级详情
        level_info = MembershipLevel.query.filter_by(level_code=membership_level).first()
        
        # 获取使用统计
        usage_stats = get_user_usage_stats(user_id)
        
        return jsonify({
            'success': True,
            'data': {
                'current_membership': current_membership.to_dict() if current_membership else None,
                'level_info': level_info.to_dict() if level_info else None,
                'usage_stats': usage_stats
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@membership_bp.route('/upgrade', methods=['POST'])
def upgrade_membership():
    """升级会员"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        data = request.get_json()
        target_level = data.get('level')
        payment_method = data.get('payment_method', 'alipay')
        duration_months = data.get('duration_months', 12)  # 默认12个月
        
        if not target_level:
            return jsonify({
                'success': False,
                'error': '请选择会员等级'
            }), 400
        
        # 验证目标等级是否存在
        level_info = MembershipLevel.query.filter_by(level_code=target_level, is_active=True).first()
        if not level_info:
            return jsonify({
                'success': False,
                'error': '无效的会员等级'
            }), 400
        
        user = User.query.get(user_id)
        current_membership = user.get_current_membership()
        
        # 计算价格
        if duration_months == 12:
            price = level_info.yearly_price
        else:
            price = level_info.monthly_price * duration_months
        
        # 生成订单ID
        order_id = f"ORDER_{user_id}_{int(datetime.utcnow().timestamp())}"
        
        # 计算开始和结束日期
        start_date = date.today()
        if current_membership and not current_membership.is_expired():
            # 如果当前会员未过期，从过期日期开始
            start_date = current_membership.end_date + timedelta(days=1)
        
        end_date = start_date + timedelta(days=duration_months * 30)
        
        # 创建新的会员记录
        new_membership = Membership(
            user_id=user_id,
            level=target_level,
            start_date=start_date,
            end_date=end_date,
            order_id=order_id,
            payment_method=payment_method,
            payment_amount=price,
            payment_status='paid'  # 模拟支付成功
        )
        
        # 如果有当前会员，设置为非活跃
        if current_membership:
            current_membership.is_active = False
        
        db.session.add(new_membership)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '会员升级成功',
                'membership': new_membership.to_dict(),
                'order_id': order_id
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@membership_bp.route('/history', methods=['GET'])
def get_membership_history():
    """获取会员历史记录"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        pagination = Membership.query.filter_by(user_id=user_id).order_by(
            Membership.created_at.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'success': True,
            'data': {
                'memberships': [membership.to_dict() for membership in pagination.items],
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


@membership_bp.route('/preferences', methods=['GET'])
def get_user_preferences():
    """获取用户偏好设置"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        preference = UserPreference.query.filter_by(user_id=user_id).first()
        
        if not preference:
            # 如果没有偏好设置，创建默认设置
            preference = UserPreference(user_id=user_id)
            db.session.add(preference)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'data': preference.to_dict()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@membership_bp.route('/preferences', methods=['PUT'])
def update_user_preferences():
    """更新用户偏好设置"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        data = request.get_json()
        
        preference = UserPreference.query.filter_by(user_id=user_id).first()
        if not preference:
            preference = UserPreference(user_id=user_id)
            db.session.add(preference)
        
        # 更新允许修改的字段
        updatable_fields = [
            'preferred_timeframe', 'risk_tolerance', 'trading_style',
            'enable_email_alerts', 'enable_sms_alerts', 'enable_push_notifications',
            'theme', 'language', 'timezone'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(preference, field, data[field])
        
        # 处理自定义设置
        if 'custom_settings' in data:
            preference.set_custom_settings(data['custom_settings'])
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '偏好设置更新成功',
                'preferences': preference.to_dict()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@membership_bp.route('/my-stocks', methods=['GET'])
def get_user_stocks():
    """获取用户自选股票"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        is_tracked = request.args.get('is_tracked')
        
        query = UserStock.query.filter_by(user_id=user_id)
        
        if is_tracked is not None:
            query = query.filter_by(is_tracked=is_tracked.lower() == 'true')
        
        pagination = query.order_by(UserStock.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': {
                'stocks': [stock.to_dict() for stock in pagination.items],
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


@membership_bp.route('/my-stocks', methods=['POST'])
def add_user_stock():
    """添加自选股票"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        data = request.get_json()
        stock_code = data.get('stock_code')
        stock_name = data.get('stock_name', '')
        notes = data.get('notes', '')
        tags = data.get('tags', [])
        
        if not stock_code:
            return jsonify({
                'success': False,
                'error': '股票代码不能为空'
            }), 400
        
        # 检查是否已添加
        existing_stock = UserStock.query.filter_by(
            user_id=user_id,
            stock_code=stock_code
        ).first()
        
        if existing_stock:
            return jsonify({
                'success': False,
                'error': '该股票已在自选列表中'
            }), 400
        
        # 检查用户权限
        user = User.query.get(user_id)
        level_info = MembershipLevel.query.filter_by(level_code=user.get_membership_level()).first()
        current_count = UserStock.query.filter_by(user_id=user_id).count()
        
        if level_info and current_count >= level_info.max_selected_stocks:
            return jsonify({
                'success': False,
                'error': f'当前会员等级最多只能添加{level_info.max_selected_stocks}只自选股票'
            }), 400
        
        # 添加股票
        user_stock = UserStock(
            user_id=user_id,
            stock_code=stock_code,
            stock_name=stock_name,
            notes=notes
        )
        user_stock.set_tags_list(tags)
        
        db.session.add(user_stock)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '股票添加成功',
                'stock': user_stock.to_dict()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@membership_bp.route('/my-stocks/<int:stock_id>', methods=['DELETE'])
def remove_user_stock(stock_id):
    """移除自选股票"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        user_stock = UserStock.query.filter_by(
            id=stock_id,
            user_id=user_id
        ).first()
        
        if not user_stock:
            return jsonify({
                'success': False,
                'error': '股票不存在'
            }), 404
        
        db.session.delete(user_stock)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '股票移除成功'
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@membership_bp.route('/my-alerts', methods=['GET'])
def get_user_alerts():
    """获取用户预警设置"""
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
        
        query = UserAlert.query.filter_by(user_id=user_id)
        
        if is_active is not None:
            query = query.filter_by(is_active=is_active.lower() == 'true')
        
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


@membership_bp.route('/usage-stats', methods=['GET'])
def get_usage_stats():
    """获取用户使用统计"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({
                'success': False,
                'error': '未登录'
            }), 401
        
        stats = get_user_usage_stats(user_id)
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def get_user_usage_stats(user_id):
    """获取用户使用统计数据"""
    try:
        user = User.query.get(user_id)
        level_info = MembershipLevel.query.filter_by(level_code=user.get_membership_level()).first()
        
        # 统计数据
        selected_stocks_count = UserStock.query.filter_by(user_id=user_id).count()
        tracked_stocks_count = UserStock.query.filter_by(user_id=user_id, is_tracked=True).count()
        active_alerts_count = UserAlert.query.filter_by(user_id=user_id, is_active=True).count()
        
        return {
            'selected_stocks': {
                'current': selected_stocks_count,
                'limit': level_info.max_selected_stocks if level_info else 0,
                'usage_rate': round(selected_stocks_count / max(level_info.max_selected_stocks, 1) * 100, 1) if level_info else 0
            },
            'tracked_stocks': {
                'current': tracked_stocks_count,
                'limit': level_info.max_tracked_stocks if level_info else 0,
                'usage_rate': round(tracked_stocks_count / max(level_info.max_tracked_stocks, 1) * 100, 1) if level_info else 0
            },
            'alerts': {
                'current': active_alerts_count,
                'limit': level_info.max_alerts if level_info else 0,
                'usage_rate': round(active_alerts_count / max(level_info.max_alerts, 1) * 100, 1) if level_info else 0
            }
        }
        
    except Exception as e:
        return {
            'selected_stocks': {'current': 0, 'limit': 0, 'usage_rate': 0},
            'tracked_stocks': {'current': 0, 'limit': 0, 'usage_rate': 0},
            'alerts': {'current': 0, 'limit': 0, 'usage_rate': 0}
        }

