from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()

# 导入所有模型
from .book import Book
from .user import User
from .cart import CartItem
from .comment import Comment
from .inventory import Inventory