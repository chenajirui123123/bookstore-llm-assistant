from . import db
from datetime import datetime

class CartItem(db.Model):
    __tablename__ = 'cart_items'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # 关联关系
    book = db.relationship('Book', backref=db.backref('cart_items', lazy=True))

    def __repr__(self):
        return f"<CartItem id={self.id} user_id={self.user_id} book_id={self.book_id} quantity={self.quantity}>"