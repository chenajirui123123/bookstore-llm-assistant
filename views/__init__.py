from .book_views import book_bp
from .login_views import login_bp

def register_views(app):
    app.register_blueprint(book_bp)
    app.register_blueprint(login_bp, url_prefix='/auth')
