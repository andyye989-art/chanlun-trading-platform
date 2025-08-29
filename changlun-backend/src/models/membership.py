#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
会员体系数据模型
定义用户、会员等级、订阅等相关的数据库模型

作者: Manus AI
日期: 2025-08-17
"""

from src.models.user import db
from datetime import datetime, date, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
import json


class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # 用户基本信息
    real_name = db.Column(db.String(50))
    avatar_url = db.Column(db.String(255))
    gender = db.Column(db.String(10))  # male, female, other
    birth_date = db.Column(db.Date)
    location = db.Column(db.String(100))
    
    # 账户状态
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    email_verified = db.Column(db.Boolean, default=False)
    phone_verified = db.Column(db.Boolean, default=False)
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login_at = db.Column(db.DateTime)
    
    # 关联关系
    memberships = db.relationship('Membership', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    user_preferences = db.relationship('UserPreference', backref='user', uselist=False, cascade='all, delete-orphan')
    user_stocks = db.relationship('UserStock', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    alerts = db.relationship('UserAlert', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """设置密码"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def get_current_membership(self):
        """获取当前有效的会员信息"""
        return self.memberships.filter(
            Membership.is_active == True,
            Membership.end_date >= date.today()
        ).first()
    
    def get_membership_level(self):
        """获取当前会员等级"""
        membership = self.get_current_membership()
        return membership.level if membership else 'free'
    
    def to_dict(self):
        current_membership = self.get_current_membership()
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'real_name': self.real_name,
            'avatar_url': self.avatar_url,
            'gender': self.gender,
            'birth_date': self.birth_date.isoformat() if self.birth_date else None,
            'location': self.location,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'email_verified': self.email_verified,
            'phone_verified': self.phone_verified,
            'membership_level': self.get_membership_level(),
            'membership_end_date': current_membership.end_date.isoformat() if current_membership else None,
            'created_at': self.created_at.isoformat(),
            'last_login_at': self.last_login_at.isoformat() if self.last_login_at else None
        }


class MembershipLevel(db.Model):
    """会员等级模型"""
    __tablename__ = 'membership_levels'
    
    id = db.Column(db.Integer, primary_key=True)
    level_code = db.Column(db.String(20), unique=True, nullable=False, index=True)  # free, basic, pro, premium
    level_name = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    
    # 价格信息
    monthly_price = db.Column(db.Float, default=0)
    yearly_price = db.Column(db.Float, default=0)
    
    # 功能权限
    max_selected_stocks = db.Column(db.Integer, default=0)  # 最大自选股票数
    max_tracked_stocks = db.Column(db.Integer, default=0)   # 最大实时跟踪数
    max_alerts = db.Column(db.Integer, default=0)           # 最大预警数量
    
    # 功能开关
    enable_1min_analysis = db.Column(db.Boolean, default=False)    # 1分钟级别分析
    enable_5min_analysis = db.Column(db.Boolean, default=False)    # 5分钟级别分析
    enable_30min_analysis = db.Column(db.Boolean, default=False)   # 30分钟级别分析
    enable_daily_analysis = db.Column(db.Boolean, default=True)    # 日线级别分析
    enable_weekly_analysis = db.Column(db.Boolean, default=False)  # 周线级别分析
    enable_monthly_analysis = db.Column(db.Boolean, default=False) # 月线级别分析
    
    enable_backtest = db.Column(db.Boolean, default=False)         # 历史回测功能
    enable_export = db.Column(db.Boolean, default=False)           # 数据导出功能
    enable_api_access = db.Column(db.Boolean, default=False)       # API访问权限
    enable_priority_support = db.Column(db.Boolean, default=False) # 优先客服支持
    
    # 排序和状态
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'level_code': self.level_code,
            'level_name': self.level_name,
            'description': self.description,
            'monthly_price': self.monthly_price,
            'yearly_price': self.yearly_price,
            'max_selected_stocks': self.max_selected_stocks,
            'max_tracked_stocks': self.max_tracked_stocks,
            'max_alerts': self.max_alerts,
            'features': {
                'enable_1min_analysis': self.enable_1min_analysis,
                'enable_5min_analysis': self.enable_5min_analysis,
                'enable_30min_analysis': self.enable_30min_analysis,
                'enable_daily_analysis': self.enable_daily_analysis,
                'enable_weekly_analysis': self.enable_weekly_analysis,
                'enable_monthly_analysis': self.enable_monthly_analysis,
                'enable_backtest': self.enable_backtest,
                'enable_export': self.enable_export,
                'enable_api_access': self.enable_api_access,
                'enable_priority_support': self.enable_priority_support
            },
            'sort_order': self.sort_order,
            'is_active': self.is_active
        }


class Membership(db.Model):
    """用户会员记录模型"""
    __tablename__ = 'memberships'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    level = db.Column(db.String(20), nullable=False, index=True)  # free, basic, pro, premium
    
    # 会员期限
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    
    # 订单信息
    order_id = db.Column(db.String(100), index=True)
    payment_method = db.Column(db.String(50))  # alipay, wechat, bank_card
    payment_amount = db.Column(db.Float)
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid, failed, refunded
    
    # 状态
    is_active = db.Column(db.Boolean, default=True)
    auto_renew = db.Column(db.Boolean, default=False)
    
    # 备注
    notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def is_expired(self):
        """检查是否已过期"""
        return date.today() > self.end_date
    
    def days_remaining(self):
        """剩余天数"""
        if self.is_expired():
            return 0
        return (self.end_date - date.today()).days
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'level': self.level,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'order_id': self.order_id,
            'payment_method': self.payment_method,
            'payment_amount': self.payment_amount,
            'payment_status': self.payment_status,
            'is_active': self.is_active,
            'auto_renew': self.auto_renew,
            'is_expired': self.is_expired(),
            'days_remaining': self.days_remaining(),
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }


class UserPreference(db.Model):
    """用户偏好设置模型"""
    __tablename__ = 'user_preferences'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    
    # 交易偏好
    preferred_timeframe = db.Column(db.String(20), default='1d')  # 1m, 5m, 30m, 1d, 1w, 1M
    risk_tolerance = db.Column(db.String(20), default='medium')   # low, medium, high
    trading_style = db.Column(db.String(20), default='swing')     # scalping, day, swing, position
    
    # 通知偏好
    enable_email_alerts = db.Column(db.Boolean, default=True)
    enable_sms_alerts = db.Column(db.Boolean, default=False)
    enable_push_notifications = db.Column(db.Boolean, default=True)
    
    # 界面偏好
    theme = db.Column(db.String(20), default='light')  # light, dark
    language = db.Column(db.String(10), default='zh-CN')
    timezone = db.Column(db.String(50), default='Asia/Shanghai')
    
    # 自定义设置（JSON格式）
    custom_settings = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_custom_settings(self):
        """获取自定义设置"""
        if self.custom_settings:
            return json.loads(self.custom_settings)
        return {}
    
    def set_custom_settings(self, settings):
        """设置自定义设置"""
        self.custom_settings = json.dumps(settings)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'preferred_timeframe': self.preferred_timeframe,
            'risk_tolerance': self.risk_tolerance,
            'trading_style': self.trading_style,
            'enable_email_alerts': self.enable_email_alerts,
            'enable_sms_alerts': self.enable_sms_alerts,
            'enable_push_notifications': self.enable_push_notifications,
            'theme': self.theme,
            'language': self.language,
            'timezone': self.timezone,
            'custom_settings': self.get_custom_settings(),
            'updated_at': self.updated_at.isoformat()
        }


class UserStock(db.Model):
    """用户自选股票模型"""
    __tablename__ = 'user_stocks'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    stock_code = db.Column(db.String(20), nullable=False, index=True)
    stock_name = db.Column(db.String(100))
    
    # 添加信息
    added_date = db.Column(db.Date, default=date.today)
    added_price = db.Column(db.Float)
    notes = db.Column(db.Text)
    
    # 跟踪设置
    is_tracked = db.Column(db.Boolean, default=False)  # 是否实时跟踪
    alert_enabled = db.Column(db.Boolean, default=True)  # 是否启用预警
    
    # 自定义标签
    tags = db.Column(db.String(255))  # 逗号分隔的标签
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 复合索引
    __table_args__ = (
        db.UniqueConstraint('user_id', 'stock_code', name='uq_user_stock'),
    )
    
    def get_tags_list(self):
        """获取标签列表"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []
    
    def set_tags_list(self, tags_list):
        """设置标签列表"""
        self.tags = ','.join(tags_list) if tags_list else None
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'stock_code': self.stock_code,
            'stock_name': self.stock_name,
            'added_date': self.added_date.isoformat(),
            'added_price': self.added_price,
            'notes': self.notes,
            'is_tracked': self.is_tracked,
            'alert_enabled': self.alert_enabled,
            'tags': self.get_tags_list(),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class UserAlert(db.Model):
    """用户预警设置模型"""
    __tablename__ = 'user_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    stock_code = db.Column(db.String(20), nullable=False, index=True)
    
    # 预警类型
    alert_type = db.Column(db.String(50), nullable=False)  # price, signal, volume, technical
    
    # 预警条件（JSON格式）
    conditions = db.Column(db.Text, nullable=False)
    
    # 预警设置
    is_active = db.Column(db.Boolean, default=True)
    frequency = db.Column(db.String(20), default='once')  # once, daily, always
    
    # 通知方式
    notify_email = db.Column(db.Boolean, default=True)
    notify_sms = db.Column(db.Boolean, default=False)
    notify_push = db.Column(db.Boolean, default=True)
    
    # 触发记录
    last_triggered_at = db.Column(db.DateTime)
    trigger_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_conditions(self):
        """获取预警条件"""
        if self.conditions:
            return json.loads(self.conditions)
        return {}
    
    def set_conditions(self, conditions_dict):
        """设置预警条件"""
        self.conditions = json.dumps(conditions_dict)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'stock_code': self.stock_code,
            'alert_type': self.alert_type,
            'conditions': self.get_conditions(),
            'is_active': self.is_active,
            'frequency': self.frequency,
            'notify_email': self.notify_email,
            'notify_sms': self.notify_sms,
            'notify_push': self.notify_push,
            'last_triggered_at': self.last_triggered_at.isoformat() if self.last_triggered_at else None,
            'trigger_count': self.trigger_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class UserSession(db.Model):
    """用户会话模型"""
    __tablename__ = 'user_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    session_token = db.Column(db.String(255), unique=True, nullable=False, index=True)
    
    # 会话信息
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    device_type = db.Column(db.String(50))  # web, mobile, tablet
    
    # 时间信息
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_activity_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    
    # 状态
    is_active = db.Column(db.Boolean, default=True)
    
    def is_expired(self):
        """检查会话是否已过期"""
        return datetime.utcnow() > self.expires_at if self.expires_at else False
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'session_token': self.session_token,
            'ip_address': self.ip_address,
            'device_type': self.device_type,
            'created_at': self.created_at.isoformat(),
            'last_activity_at': self.last_activity_at.isoformat(),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_active': self.is_active,
            'is_expired': self.is_expired()
        }

