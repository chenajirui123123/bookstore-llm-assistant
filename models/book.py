from . import db

class Book(db.Model):
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    author = db.Column(db.String(255), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    description = db.Column(db.String(2000), nullable=True)
    category = db.Column(db.String(100), nullable=True)
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)  # 库存数量

    def __repr__(self):
        return f"<Book id={self.id} title={self.title!r} author={self.author!r} price={self.price!r} stock={self.stock_quantity}>"
