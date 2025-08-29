import os
import sys
# DON\'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models.user import db
from src.routes.user import user_bp
from src.routes.stock import stock_bp
from src.routes.dashboard import dashboard_bp
from src.routes.auth import auth_bp
from src.routes.membership import membership_bp
from src.routes.notification import notification_bp
from datetime import date
from src.models.stock import Stock

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# 启用CORS支持
CORS(app, origins="*")

# 注册蓝图
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(stock_bp, url_prefix='/api')
app.register_blueprint(dashboard_bp, url_prefix='/api')
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(membership_bp, url_prefix='/api/membership')
app.register_blueprint(notification_bp, url_prefix='/api/notification')

# 数据库配置
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
db.init_app(app)

def create_mock_stocks():
    with app.app_context():
        if Stock.query.count() == 0:
            print("Creating mock stock data...")
            mock_stocks = [
                Stock(code='sh.600000', name='股票000', industry='房地产', market='SH', ipo_date=date(2000, 1, 1)),
                Stock(code='sh.600001', name='股票001', industry='钢铁', market='SH', ipo_date=date(2001, 1, 1)),
                Stock(code='sh.600002', name='股票002', industry='有色金属', market='SH', ipo_date=date(2002, 1, 1)),
                Stock(code='sh.600003', name='股票003', industry='银行', market='SH', ipo_date=date(2003, 1, 1)),
                Stock(code='sh.600004', name='股票004', industry='食品饮料', market='SH', ipo_date=date(2004, 1, 1)),
                Stock(code='sz.000000', name='股票005', industry='科技', market='SZ', ipo_date=date(2005, 1, 1)),
                Stock(code='sz.000001', name='股票006', industry='医药', market='SZ', ipo_date=date(2006, 1, 1)),
                Stock(code='sz.000002', name='股票007', industry='新能源', market='SZ', ipo_date=date(2007, 1, 1)),
                Stock(code='sz.000003', name='股票008', industry='消费', market='SZ', ipo_date=date(2008, 1, 1)),
                Stock(code='sz.000004', name='股票009', industry='金融', market='SZ', ipo_date=date(2009, 1, 1)),
            ]
            db.session.add_all(mock_stocks)
            db.session.commit()
            print("Mock stock data created.")

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_mock_stocks()
    app.run(host='0.0.0.0', port=5000, debug=True)


