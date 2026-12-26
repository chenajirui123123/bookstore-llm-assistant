from flask import Flask
from models import db
from flask_login import LoginManager
from views.book_views import book_bp
from views.login_views import login_bp
from views.cart_views import cart_bp
from views.comment_views import comment_bp
from views.llm_views import llm_bp
from views.inventory_views import inventory_bp
from views.ai_assistant_views import ai_assistant_bp
from config import Config
from services.llm_service import init_llm_service

app = Flask(__name__)

# 加载配置
app.config.from_object(Config)

# 初始化数据库
db.init_app(app)

# 初始化LLM服务
init_llm_service(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login.login' # 登录视图的名称
login_manager.login_message = '请先登录以访问此页面' # 自定义中文登录提示消息

from models.user import User # 确保 User 模型被导⼊

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 直接注册蓝图
app.register_blueprint(book_bp)
app.register_blueprint(login_bp, url_prefix='/auth')
app.register_blueprint(cart_bp)
app.register_blueprint(comment_bp)
app.register_blueprint(llm_bp)
app.register_blueprint(inventory_bp)
app.register_blueprint(ai_assistant_bp, url_prefix='/ai_assistant')

if __name__ == '__main__':
    with app.app_context():
        db.create_all() # 创建数据库表
    app.run(debug=True)
