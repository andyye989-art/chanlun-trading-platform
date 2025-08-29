#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户认证API路由
提供用户注册、登录、注销等认证相关接口

作者: Manus AI
日期: 2025-08-17
"""

from flask import Blueprint, request, jsonify, session
from datetime import datetime, date, timedelta
import secrets
import re
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.models.user import db
from src.models.membership import User, Membership, MembershipLevel, UserPreference, UserSession

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'缺少必填字段: {field}'
                }), 400
        
        username = data['username'].strip()
        email = data['email'].strip().lower()
        password = data['password']
        phone = data.get('phone', '').strip()
        
        # 验证用户名格式
        if not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
            return jsonify({
                'success': False,
                'error': '用户名格式不正确，只能包含字母、数字和下划线，长度3-20位'
            }), 400
        
        # 验证邮箱格式
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            return jsonify({
                'success': False,
                'error': '邮箱格式不正确'
            }), 400
        
        # 验证密码强度
        if len(password) < 6:
            return jsonify({
                'success': False,
                'error': '密码长度至少6位'
            }), 400
        
        # 验证手机号格式（如果提供）
        if phone and not re.match(r'^1[3-9]\d{9}$', phone):
            return jsonify({
                'success': False,
                'error': '手机号格式不正确'
            }), 400
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            return jsonify({
                'success': False,
                'error': '用户名已存在'
            }), 400
        
        # 检查邮箱是否已存在
        if User.query.filter_by(email=email).first():
            return jsonify({
                'success': False,
                'error': '邮箱已被注册'
            }), 400
        
        # 检查手机号是否已存在（如果提供）
        if phone and User.query.filter_by(phone=phone).first():
            return jsonify({
                'success': False,
                'error': '手机号已被注册'
            }), 400
        
        # 创建新用户
        user = User(
            username=username,
            email=email,
            phone=phone if phone else None
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.flush()  # 获取用户ID
        
        # 创建免费会员记录（1个月试用）
        free_membership = Membership(
            user_id=user.id,
            level='free',
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
            payment_status='paid'
        )
        db.session.add(free_membership)
        
        # 创建用户偏好设置
        user_preference = UserPreference(user_id=user.id)
        db.session.add(user_preference)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '注册成功',
                'user': user.to_dict()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        if not data.get('username') or not data.get('password'):
            return jsonify({
                'success': False,
                'error': '用户名和密码不能为空'
            }), 400
        
        username = data['username'].strip()
        password = data['password']
        
        # 查找用户（支持用户名或邮箱登录）
        user = User.query.filter(
            db.or_(
                User.username == username,
                User.email == username.lower()
            )
        ).first()
        
        if not user or not user.check_password(password):
            return jsonify({
                'success': False,
                'error': '用户名或密码错误'
            }), 401
        
        if not user.is_active:
            return jsonify({
                'success': False,
                'error': '账户已被禁用'
            }), 401
        
        # 更新最后登录时间
        user.last_login_at = datetime.utcnow()
        
        # 创建会话
        session_token = secrets.token_urlsafe(32)
        user_session = UserSession(
            user_id=user.id,
            session_token=session_token,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent', ''),
            expires_at=datetime.utcnow() + timedelta(days=7)  # 7天过期
        )
        
        db.session.add(user_session)
        db.session.commit()
        
        # 设置会话
        session['user_id'] = user.id
        session['session_token'] = session_token
        
        return jsonify({
            'success': True,
            'data': {
                'message': '登录成功',
                'user': user.to_dict(),
                'session_token': session_token
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """用户注销"""
    try:
        session_token = session.get('session_token') or request.headers.get('Authorization', '').replace('Bearer ', '')
        
        if session_token:
            # 删除会话记录
            user_session = UserSession.query.filter_by(session_token=session_token).first()
            if user_session:
                user_session.is_active = False
                db.session.commit()
        
        # 清除会话
        session.clear()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '注销成功'
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@auth_bp.route('/profile', methods=['GET'])
def get_profile():
    """获取用户资料"""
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
        
        # 获取用户偏好设置
        preference = user.user_preferences
        
        return jsonify({
            'success': True,
            'data': {
                'user': user.to_dict(),
                'preferences': preference.to_dict() if preference else None
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@auth_bp.route('/profile', methods=['PUT'])
def update_profile():
    """更新用户资料"""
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
        
        data = request.get_json()
        
        # 更新允许修改的字段
        updatable_fields = ['real_name', 'gender', 'birth_date', 'location']
        for field in updatable_fields:
            if field in data:
                if field == 'birth_date' and data[field]:
                    # 处理日期格式
                    try:
                        birth_date = datetime.strptime(data[field], '%Y-%m-%d').date()
                        setattr(user, field, birth_date)
                    except ValueError:
                        return jsonify({
                            'success': False,
                            'error': '出生日期格式不正确，应为YYYY-MM-DD'
                        }), 400
                else:
                    setattr(user, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '资料更新成功',
                'user': user.to_dict()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@auth_bp.route('/change-password', methods=['POST'])
def change_password():
    """修改密码"""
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
        
        data = request.get_json()
        
        # 验证必填字段
        if not data.get('old_password') or not data.get('new_password'):
            return jsonify({
                'success': False,
                'error': '旧密码和新密码不能为空'
            }), 400
        
        old_password = data['old_password']
        new_password = data['new_password']
        
        # 验证旧密码
        if not user.check_password(old_password):
            return jsonify({
                'success': False,
                'error': '旧密码错误'
            }), 400
        
        # 验证新密码强度
        if len(new_password) < 6:
            return jsonify({
                'success': False,
                'error': '新密码长度至少6位'
            }), 400
        
        # 更新密码
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '密码修改成功'
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@auth_bp.route('/verify-session', methods=['GET'])
def verify_session():
    """验证会话有效性"""
    try:
        session_token = session.get('session_token') or request.headers.get('Authorization', '').replace('Bearer ', '')
        
        if not session_token:
            return jsonify({
                'success': False,
                'error': '未提供会话令牌'
            }), 401
        
        user_session = UserSession.query.filter_by(
            session_token=session_token,
            is_active=True
        ).first()
        
        if not user_session or user_session.is_expired():
            return jsonify({
                'success': False,
                'error': '会话已过期'
            }), 401
        
        # 更新最后活动时间
        user_session.last_activity_at = datetime.utcnow()
        db.session.commit()
        
        user = User.query.get(user_session.user_id)
        
        return jsonify({
            'success': True,
            'data': {
                'user': user.to_dict(),
                'session': user_session.to_dict()
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# 模拟数据生成函数

def generate_mock_users():
    """生成模拟用户数据"""
    try:
        # 检查是否已有用户数据
        if User.query.count() > 0:
            return
        
        # 创建会员等级
        levels = [
            {
                'level_code': 'free',
                'level_name': '免费用户',
                'description': '免费试用1个月，基础功能体验',
                'monthly_price': 0,
                'yearly_price': 0,
                'max_selected_stocks': 5,
                'max_tracked_stocks': 2,
                'max_alerts': 5,
                'enable_daily_analysis': True
            },
            {
                'level_code': 'basic',
                'level_name': '基础会员',
                'description': '基础服务，推荐3支股票，实时跟踪2支',
                'monthly_price': 99,
                'yearly_price': 999,
                'max_selected_stocks': 10,
                'max_tracked_stocks': 5,
                'max_alerts': 10,
                'enable_daily_analysis': True,
                'enable_weekly_analysis': True
            },
            {
                'level_code': 'pro',
                'level_name': '高级会员',
                'description': '高级服务，推荐5支股票，支持多级别分析',
                'monthly_price': 199,
                'yearly_price': 1999,
                'max_selected_stocks': 20,
                'max_tracked_stocks': 10,
                'max_alerts': 20,
                'enable_1min_analysis': True,
                'enable_5min_analysis': True,
                'enable_30min_analysis': True,
                'enable_daily_analysis': True,
                'enable_weekly_analysis': True,
                'enable_backtest': True
            },
            {
                'level_code': 'premium',
                'level_name': '至尊会员',
                'description': '至尊服务，无限制使用所有功能',
                'monthly_price': 500,
                'yearly_price': 5000,
                'max_selected_stocks': 100,
                'max_tracked_stocks': 50,
                'max_alerts': 100,
                'enable_1min_analysis': True,
                'enable_5min_analysis': True,
                'enable_30min_analysis': True,
                'enable_daily_analysis': True,
                'enable_weekly_analysis': True,
                'enable_monthly_analysis': True,
                'enable_backtest': True,
                'enable_export': True,
                'enable_api_access': True,
                'enable_priority_support': True
            }
        ]
        
        for level_data in levels:
            level = MembershipLevel(**level_data)
            db.session.add(level)
        
        # 创建测试用户
        test_users = [
            {
                'username': 'testuser',
                'email': 'test@example.com',
                'password': '123456',
                'real_name': '测试用户',
                'level': 'pro'
            },
            {
                'username': 'demo',
                'email': 'demo@example.com',
                'password': '123456',
                'real_name': '演示用户',
                'level': 'basic'
            }
        ]
        
        for user_data in test_users:
            user = User(
                username=user_data['username'],
                email=user_data['email'],
                real_name=user_data['real_name'],
                is_verified=True,
                email_verified=True
            )
            user.set_password(user_data['password'])
            
            db.session.add(user)
            db.session.flush()
            
            # 创建会员记录
            membership = Membership(
                user_id=user.id,
                level=user_data['level'],
                start_date=date.today(),
                end_date=date.today() + timedelta(days=365),
                payment_status='paid'
            )
            db.session.add(membership)
            
            # 创建用户偏好
            preference = UserPreference(user_id=user.id)
            db.session.add(preference)
        
        db.session.commit()
        print("模拟用户数据创建成功")
        
    except Exception as e:
        db.session.rollback()
        print(f"创建模拟用户数据失败: {e}")


@auth_bp.route('/init-demo-data', methods=['POST'])
def init_demo_data():
    """初始化演示数据"""
    try:
        generate_mock_users()
        
        return jsonify({
            'success': True,
            'data': {
                'message': '演示数据初始化成功'
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

