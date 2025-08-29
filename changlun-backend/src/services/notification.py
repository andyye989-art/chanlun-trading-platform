#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通知服务模块
提供邮件、短信、推送等多种通知方式

作者: Manus AI
日期: 2025-08-17
"""

import smtplib
import json
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.models.user import db
from src.models.membership import User, UserPreference, UserAlert


class NotificationService:
    """通知服务基类"""
    
    def __init__(self):
        self.email_config = {
            'smtp_server': 'smtp.qq.com',
            'smtp_port': 587,
            'username': 'your_email@qq.com',  # 需要配置实际邮箱
            'password': 'your_app_password',   # 需要配置应用密码
            'from_name': '缠论交易平台'
        }
        
        self.sms_config = {
            'api_url': 'https://api.sms.com/send',  # 需要配置实际短信API
            'api_key': 'your_sms_api_key',
            'signature': '【缠论交易】'
        }
    
    def send_email(self, to_email: str, subject: str, content: str, content_type: str = 'html') -> bool:
        """发送邮件"""
        try:
            # 创建邮件对象
            msg = MIMEMultipart()
            msg['From'] = Header(f"{self.email_config['from_name']} <{self.email_config['username']}>", 'utf-8')
            msg['To'] = Header(to_email, 'utf-8')
            msg['Subject'] = Header(subject, 'utf-8')
            
            # 添加邮件内容
            if content_type == 'html':
                msg.attach(MIMEText(content, 'html', 'utf-8'))
            else:
                msg.attach(MIMEText(content, 'plain', 'utf-8'))
            
            # 连接SMTP服务器并发送
            server = smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port'])
            server.starttls()
            server.login(self.email_config['username'], self.email_config['password'])
            
            text = msg.as_string()
            server.sendmail(self.email_config['username'], [to_email], text)
            server.quit()
            
            print(f"邮件发送成功: {to_email}")
            return True
            
        except Exception as e:
            print(f"邮件发送失败: {e}")
            return False
    
    def send_sms(self, phone: str, content: str) -> bool:
        """发送短信"""
        try:
            # 模拟短信发送（实际需要接入短信服务商API）
            data = {
                'phone': phone,
                'content': f"{self.sms_config['signature']}{content}",
                'api_key': self.sms_config['api_key']
            }
            
            # 这里使用模拟发送，实际应该调用真实的短信API
            print(f"短信发送成功: {phone} - {content}")
            return True
            
            # 实际短信发送代码示例：
            # response = requests.post(self.sms_config['api_url'], json=data)
            # return response.status_code == 200
            
        except Exception as e:
            print(f"短信发送失败: {e}")
            return False
    
    def send_push_notification(self, user_id: int, title: str, content: str, data: Dict = None) -> bool:
        """发送推送通知"""
        try:
            # 模拟推送通知（实际需要接入推送服务）
            notification_data = {
                'user_id': user_id,
                'title': title,
                'content': content,
                'data': data or {},
                'timestamp': datetime.utcnow().isoformat()
            }
            
            print(f"推送通知发送成功: 用户{user_id} - {title}")
            return True
            
        except Exception as e:
            print(f"推送通知发送失败: {e}")
            return False


class AlertService:
    """预警服务"""
    
    def __init__(self):
        self.notification_service = NotificationService()
    
    def create_trading_signal_alert(self, user_id: int, stock_code: str, signal_data: Dict) -> bool:
        """创建交易信号预警"""
        try:
            user = User.query.get(user_id)
            if not user:
                return False
            
            preference = user.user_preferences
            if not preference:
                return False
            
            # 构建预警消息
            signal_type = signal_data.get('signal_type', '未知信号')
            stock_name = signal_data.get('stock_name', stock_code)
            price = signal_data.get('price', 0)
            probability = signal_data.get('probability', 0)
            
            title = f"交易信号提醒 - {stock_name}"
            content = f"""
            股票代码：{stock_code}
            股票名称：{stock_name}
            信号类型：{signal_type}
            触发价格：{price}元
            成功概率：{probability:.1%}
            触发时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            # 根据用户偏好发送通知
            success = True
            
            if preference.enable_email_alerts and user.email:
                email_content = self.generate_email_template(title, content, signal_data)
                success &= self.notification_service.send_email(
                    user.email, title, email_content
                )
            
            if preference.enable_sms_alerts and user.phone:
                sms_content = f"{signal_type}信号：{stock_name}({stock_code}) {price}元"
                success &= self.notification_service.send_sms(
                    user.phone, sms_content
                )
            
            if preference.enable_push_notifications:
                success &= self.notification_service.send_push_notification(
                    user_id, title, content, signal_data
                )
            
            return success
            
        except Exception as e:
            print(f"创建交易信号预警失败: {e}")
            return False
    
    def create_price_alert(self, user_id: int, stock_code: str, current_price: float, target_price: float, alert_type: str) -> bool:
        """创建价格预警"""
        try:
            user = User.query.get(user_id)
            if not user:
                return False
            
            preference = user.user_preferences
            if not preference:
                return False
            
            # 构建价格预警消息
            direction = "突破" if alert_type == "above" else "跌破"
            title = f"价格预警 - {stock_code}"
            content = f"""
            股票代码：{stock_code}
            当前价格：{current_price}元
            目标价格：{target_price}元
            预警类型：{direction}目标价格
            触发时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            # 发送通知
            success = True
            
            if preference.enable_email_alerts and user.email:
                email_content = self.generate_email_template(title, content)
                success &= self.notification_service.send_email(
                    user.email, title, email_content
                )
            
            if preference.enable_sms_alerts and user.phone:
                sms_content = f"价格预警：{stock_code} {direction}{target_price}元，当前{current_price}元"
                success &= self.notification_service.send_sms(
                    user.phone, sms_content
                )
            
            if preference.enable_push_notifications:
                success &= self.notification_service.send_push_notification(
                    user_id, title, content, {
                        'stock_code': stock_code,
                        'current_price': current_price,
                        'target_price': target_price,
                        'alert_type': alert_type
                    }
                )
            
            return success
            
        except Exception as e:
            print(f"创建价格预警失败: {e}")
            return False
    
    def create_volume_alert(self, user_id: int, stock_code: str, volume_data: Dict) -> bool:
        """创建成交量预警"""
        try:
            user = User.query.get(user_id)
            if not user:
                return False
            
            current_volume = volume_data.get('current_volume', 0)
            avg_volume = volume_data.get('avg_volume', 0)
            volume_ratio = volume_data.get('volume_ratio', 0)
            
            title = f"成交量异常 - {stock_code}"
            content = f"""
            股票代码：{stock_code}
            当前成交量：{current_volume:,}手
            平均成交量：{avg_volume:,}手
            放量倍数：{volume_ratio:.1f}倍
            触发时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            preference = user.user_preferences
            if not preference:
                return False
            
            # 发送通知
            success = True
            
            if preference.enable_push_notifications:
                success &= self.notification_service.send_push_notification(
                    user_id, title, content, volume_data
                )
            
            return success
            
        except Exception as e:
            print(f"创建成交量预警失败: {e}")
            return False
    
    def generate_email_template(self, title: str, content: str, data: Dict = None) -> str:
        """生成邮件HTML模板"""
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>{title}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .title {{ color: #333; font-size: 24px; margin-bottom: 10px; }}
                .content {{ color: #666; line-height: 1.6; white-space: pre-line; }}
                .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; text-align: center; color: #999; font-size: 12px; }}
                .highlight {{ color: #e74c3c; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1 class="title">{title}</h1>
                </div>
                <div class="content">
                    {content}
                </div>
                <div class="footer">
                    <p>此邮件由缠论交易平台自动发送，请勿回复。</p>
                    <p>如需取消邮件通知，请登录平台在个人设置中关闭邮件提醒。</p>
                </div>
            </div>
        </body>
        </html>
        """
        return html_template


class MarketNewsService:
    """市场资讯服务"""
    
    def __init__(self):
        self.notification_service = NotificationService()
    
    def send_daily_market_summary(self, user_id: int) -> bool:
        """发送每日市场总结"""
        try:
            user = User.query.get(user_id)
            if not user or not user.user_preferences or not user.user_preferences.enable_email_alerts:
                return False
            
            # 生成市场总结内容
            market_summary = self.generate_market_summary()
            
            title = f"每日市场总结 - {datetime.now().strftime('%Y年%m月%d日')}"
            
            return self.notification_service.send_email(
                user.email, title, market_summary
            )
            
        except Exception as e:
            print(f"发送每日市场总结失败: {e}")
            return False
    
    def generate_market_summary(self) -> str:
        """生成市场总结内容"""
        # 这里应该从实际的市场数据生成总结
        # 目前使用模拟数据
        summary_data = {
            'date': datetime.now().strftime('%Y年%m月%d日'),
            'shanghai_index': 3141.95,
            'shanghai_change': 0.46,
            'shenzhen_index': 12163.55,
            'shenzhen_change': 1.4,
            'rising_stocks': 2834,
            'falling_stocks': 1569,
            'total_volume': 9393.6
        }
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>每日市场总结</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .index-item {{ display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #eee; }}
                .positive {{ color: #e74c3c; }}
                .negative {{ color: #27ae60; }}
                .stats {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 20px 0; }}
                .stat-item {{ text-align: center; padding: 15px; background-color: #f8f9fa; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>每日市场总结</h1>
                    <p>{summary_data['date']}</p>
                </div>
                
                <h3>主要指数</h3>
                <div class="index-item">
                    <span>上证指数</span>
                    <span class="{'positive' if summary_data['shanghai_change'] > 0 else 'negative'}">
                        {summary_data['shanghai_index']} ({summary_data['shanghai_change']:+.2f}%)
                    </span>
                </div>
                <div class="index-item">
                    <span>深证成指</span>
                    <span class="{'positive' if summary_data['shenzhen_change'] > 0 else 'negative'}">
                        {summary_data['shenzhen_index']} ({summary_data['shenzhen_change']:+.2f}%)
                    </span>
                </div>
                
                <h3>市场统计</h3>
                <div class="stats">
                    <div class="stat-item">
                        <div style="font-size: 24px; color: #e74c3c;">{summary_data['rising_stocks']}</div>
                        <div>上涨股票</div>
                    </div>
                    <div class="stat-item">
                        <div style="font-size: 24px; color: #27ae60;">{summary_data['falling_stocks']}</div>
                        <div>下跌股票</div>
                    </div>
                </div>
                
                <p>总成交量：{summary_data['total_volume']:.1f}亿元</p>
                
                <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; text-align: center; color: #999; font-size: 12px;">
                    <p>此邮件由缠论交易平台自动发送</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_content


class NotificationScheduler:
    """通知调度器"""
    
    def __init__(self):
        self.alert_service = AlertService()
        self.market_news_service = MarketNewsService()
    
    def check_and_send_alerts(self):
        """检查并发送预警"""
        try:
            # 获取所有活跃的预警设置
            active_alerts = UserAlert.query.filter_by(is_active=True).all()
            
            for alert in active_alerts:
                # 检查预警条件是否满足
                if self.check_alert_condition(alert):
                    # 发送预警通知
                    self.send_alert_notification(alert)
                    
                    # 更新触发记录
                    alert.last_triggered_at = datetime.utcnow()
                    alert.trigger_count += 1
                    
                    # 如果是一次性预警，设置为非活跃
                    if alert.frequency == 'once':
                        alert.is_active = False
            
            db.session.commit()
            
        except Exception as e:
            print(f"检查预警失败: {e}")
            db.session.rollback()
    
    def check_alert_condition(self, alert: UserAlert) -> bool:
        """检查预警条件是否满足"""
        try:
            conditions = alert.get_conditions()
            alert_type = alert.alert_type
            
            # 这里应该根据实际的市场数据检查条件
            # 目前使用模拟逻辑
            
            if alert_type == 'price':
                # 价格预警逻辑
                target_price = conditions.get('target_price', 0)
                direction = conditions.get('direction', 'above')
                
                # 模拟当前价格
                current_price = 25.0  # 实际应该从数据源获取
                
                if direction == 'above' and current_price >= target_price:
                    return True
                elif direction == 'below' and current_price <= target_price:
                    return True
            
            elif alert_type == 'signal':
                # 交易信号预警逻辑
                # 这里应该调用缠论分析算法检查是否有新信号
                return False  # 模拟暂无信号
            
            elif alert_type == 'volume':
                # 成交量预警逻辑
                volume_threshold = conditions.get('volume_threshold', 2.0)
                # 模拟成交量检查
                return False  # 模拟暂无异常成交量
            
            return False
            
        except Exception as e:
            print(f"检查预警条件失败: {e}")
            return False
    
    def send_alert_notification(self, alert: UserAlert):
        """发送预警通知"""
        try:
            conditions = alert.get_conditions()
            
            if alert.alert_type == 'price':
                self.alert_service.create_price_alert(
                    alert.user_id,
                    alert.stock_code,
                    conditions.get('current_price', 0),
                    conditions.get('target_price', 0),
                    conditions.get('direction', 'above')
                )
            
            elif alert.alert_type == 'signal':
                # 模拟交易信号数据
                signal_data = {
                    'signal_type': '二类买点',
                    'stock_name': f'股票{alert.stock_code[-3:]}',
                    'price': 25.0,
                    'probability': 0.75
                }
                self.alert_service.create_trading_signal_alert(
                    alert.user_id,
                    alert.stock_code,
                    signal_data
                )
            
            elif alert.alert_type == 'volume':
                volume_data = {
                    'current_volume': 50000,
                    'avg_volume': 20000,
                    'volume_ratio': 2.5
                }
                self.alert_service.create_volume_alert(
                    alert.user_id,
                    alert.stock_code,
                    volume_data
                )
                
        except Exception as e:
            print(f"发送预警通知失败: {e}")
    
    def send_daily_summaries(self):
        """发送每日市场总结"""
        try:
            # 获取所有启用邮件通知的用户
            users = User.query.join(UserPreference).filter(
                UserPreference.enable_email_alerts == True,
                User.email.isnot(None)
            ).all()
            
            for user in users:
                self.market_news_service.send_daily_market_summary(user.id)
                
        except Exception as e:
            print(f"发送每日总结失败: {e}")


# 全局通知服务实例
notification_service = NotificationService()
alert_service = AlertService()
market_news_service = MarketNewsService()
notification_scheduler = NotificationScheduler()


def test_notification_system():
    """测试通知系统"""
    print("开始测试通知系统...")
    
    # 测试邮件发送（模拟）
    print("1. 测试邮件通知...")
    success = notification_service.send_email(
        "test@example.com",
        "测试邮件",
        "<h1>这是一封测试邮件</h1><p>邮件发送功能正常。</p>"
    )
    print(f"邮件发送结果: {'成功' if success else '失败'}")
    
    # 测试短信发送（模拟）
    print("2. 测试短信通知...")
    success = notification_service.send_sms(
        "13800138000",
        "这是一条测试短信"
    )
    print(f"短信发送结果: {'成功' if success else '失败'}")
    
    # 测试推送通知（模拟）
    print("3. 测试推送通知...")
    success = notification_service.send_push_notification(
        1,
        "测试推送",
        "这是一条测试推送通知",
        {"type": "test"}
    )
    print(f"推送发送结果: {'成功' if success else '失败'}")
    
    # 测试交易信号预警
    print("4. 测试交易信号预警...")
    signal_data = {
        'signal_type': '一类买点',
        'stock_name': '测试股票',
        'price': 25.50,
        'probability': 0.85
    }
    success = alert_service.create_trading_signal_alert(1, 'sh.600000', signal_data)
    print(f"交易信号预警结果: {'成功' if success else '失败'}")
    
    # 测试价格预警
    print("5. 测试价格预警...")
    success = alert_service.create_price_alert(1, 'sh.600000', 25.50, 26.00, 'above')
    print(f"价格预警结果: {'成功' if success else '失败'}")
    
    # 测试市场总结
    print("6. 测试市场总结...")
    success = market_news_service.send_daily_market_summary(1)
    print(f"市场总结发送结果: {'成功' if success else '失败'}")
    
    print("通知系统测试完成！")


if __name__ == '__main__':
    test_notification_system()

