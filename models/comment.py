from . import db
from datetime import datetime

class Comment(db.Model):
    __tablename__ = 'comments'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # 关联关系
    user = db.relationship('User', backref=db.backref('comments', lazy=True))
    book = db.relationship('Book', backref=db.backref('comments', lazy=True))

    def __repr__(self):
        return f"<Comment id={self.id} user_id={self.user_id} book_id={self.book_id} created_at={self.created_at}>"