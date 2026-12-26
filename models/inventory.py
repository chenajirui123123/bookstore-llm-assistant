from . import db
from datetime import datetime

class Inventory(db.Model):
    __tablename__ = 'inventory'

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    operation = db.Column(db.String(20), nullable=False)  # 'add', 'remove', 'purchase', 'restock'
    note = db.Column(db.String(255), nullable=True)  # 操作备注
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)  # 操作人，管理员ID

    # 关联关系
    book = db.relationship('Book', backref=db.backref('inventory_records', lazy=True))

    def __repr__(self):
        return f"<Inventory id={self.id} book_id={self.book_id} quantity={self.quantity} operation={self.operation!r}>"