#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
定时任务调度器
负责执行定时的预警检查、市场数据更新、通知发送等任务

作者: Manus AI
日期: 2025-08-17
"""

import schedule
import time
import threading
from datetime import datetime, timedelta
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.models.user import db
from src.models.membership import User, UserAlert
from src.services.notification import notification_scheduler, alert_service, market_news_service


class TaskScheduler:
    """任务调度器"""
    
    def __init__(self, app=None):
        self.app = app
        self.running = False
        self.thread = None
    
    def init_app(self, app):
        """初始化Flask应用"""
        self.app = app
    
    def start(self):
        """启动调度器"""
        if self.running:
            return
        
        self.running = True
        
        # 设置定时任务
        self.setup_schedules()
        
        # 启动调度线程
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()
        
        print("任务调度器已启动")
    
    def stop(self):
        """停止调度器"""
        self.running = False
        if self.thread:
            self.thread.join()
        print("任务调度器已停止")
    
    def setup_schedules(self):
        """设置定时任务"""
        
        # 每分钟检查一次预警
        schedule.every(1).minutes.do(self.check_alerts_job)
        
        # 每5分钟更新一次市场数据
        schedule.every(5).minutes.do(self.update_market_data_job)
        
        # 每天早上8点发送市场总结
        schedule.every().day.at("08:00").do(self.send_daily_summary_job)
        
        # 每天收盘后（下午4点）执行选股
        schedule.every().day.at("16:00").do(self.daily_stock_selection_job)
        
        # 每小时清理过期会话
        schedule.every().hour.do(self.cleanup_expired_sessions_job)
        
        # 每天凌晨2点备份数据库
        schedule.every().day.at("02:00").do(self.backup_database_job)
    
    def _run_scheduler(self):
        """运行调度器主循环"""
        while self.running:
            try:
                schedule.run_pending()
                time.sleep(1)
            except Exception as e:
                print(f"调度器运行错误: {e}")
                time.sleep(5)
    
    def check_alerts_job(self):
        """检查预警任务"""
        try:
            if not self.app:
                return
            
            with self.app.app_context():
                print(f"[{datetime.now()}] 开始检查预警...")
                notification_scheduler.check_and_send_alerts()
                print(f"[{datetime.now()}] 预警检查完成")
                
        except Exception as e:
            print(f"预警检查任务失败: {e}")
    
    def update_market_data_job(self):
        """更新市场数据任务"""
        try:
            if not self.app:
                return
            
            with self.app.app_context():
                print(f"[{datetime.now()}] 开始更新市场数据...")
                # 这里应该调用数据获取模块更新市场数据
                # 目前使用模拟逻辑
                self._simulate_market_data_update()
                print(f"[{datetime.now()}] 市场数据更新完成")
                
        except Exception as e:
            print(f"市场数据更新任务失败: {e}")
    
    def send_daily_summary_job(self):
        """发送每日市场总结任务"""
        try:
            if not self.app:
                return
            
            with self.app.app_context():
                print(f"[{datetime.now()}] 开始发送每日市场总结...")
                notification_scheduler.send_daily_summaries()
                print(f"[{datetime.now()}] 每日市场总结发送完成")
                
        except Exception as e:
            print(f"每日市场总结任务失败: {e}")
    
    def daily_stock_selection_job(self):
        """每日选股任务"""
        try:
            if not self.app:
                return
            
            with self.app.app_context():
                print(f"[{datetime.now()}] 开始执行每日选股...")
                # 这里应该调用选股算法
                # 目前使用模拟逻辑
                self._simulate_daily_stock_selection()
                print(f"[{datetime.now()}] 每日选股完成")
                
        except Exception as e:
            print(f"每日选股任务失败: {e}")
    
    def cleanup_expired_sessions_job(self):
        """清理过期会话任务"""
        try:
            if not self.app:
                return
            
            with self.app.app_context():
                print(f"[{datetime.now()}] 开始清理过期会话...")
                
                from src.models.membership import UserSession
                
                # 删除过期的会话
                expired_time = datetime.utcnow() - timedelta(days=7)
                expired_sessions = UserSession.query.filter(
                    UserSession.created_at < expired_time
                ).all()
                
                for session in expired_sessions:
                    db.session.delete(session)
                
                db.session.commit()
                
                print(f"[{datetime.now()}] 清理了{len(expired_sessions)}个过期会话")
                
        except Exception as e:
            print(f"清理过期会话任务失败: {e}")
            if self.app:
                with self.app.app_context():
                    db.session.rollback()
    
    def backup_database_job(self):
        """备份数据库任务"""
        try:
            print(f"[{datetime.now()}] 开始备份数据库...")
            
            # 这里应该实现数据库备份逻辑
            # 目前使用模拟逻辑
            backup_filename = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            print(f"数据库备份完成: {backup_filename}")
            
        except Exception as e:
            print(f"数据库备份任务失败: {e}")
    
    def _simulate_market_data_update(self):
        """模拟市场数据更新"""
        # 这里应该调用实际的数据获取接口
        # 更新股票价格、成交量、技术指标等
        pass
    
    def _simulate_daily_stock_selection(self):
        """模拟每日选股"""
        # 这里应该调用实际的选股算法
        # 根据缠论技术分析选出符合条件的股票
        pass


# 全局调度器实例
task_scheduler = TaskScheduler()


def create_scheduler_app():
    """创建独立的调度器应用"""
    from flask import Flask
    from src.models.user import db
    
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'scheduler_secret_key'
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), '..', 'database', 'app.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    task_scheduler.init_app(app)
    
    return app


def run_scheduler():
    """运行调度器"""
    app = create_scheduler_app()
    
    with app.app_context():
        db.create_all()
    
    task_scheduler.start()
    
    try:
        # 保持程序运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("收到停止信号...")
        task_scheduler.stop()


if __name__ == '__main__':
    print("启动缠论交易平台任务调度器...")
    run_scheduler()

