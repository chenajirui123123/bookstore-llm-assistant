from flask import Blueprint, render_template, redirect, request, flash
from flask_login import login_required, current_user
from models import db, Comment, Book

comment_bp = Blueprint('comment', __name__, url_prefix='/comments')

@comment_bp.route('/add/<int:book_id>', methods=['POST'])
@login_required
def add_comment(book_id):
    book = Book.query.get_or_404(book_id)
    content = request.form.get('content')
    
    if not content:
        flash('评论内容不能为空', 'warning')
        return redirect('/')
    
    # 创建新评论
    new_comment = Comment(
        user_id=current_user.id,
        book_id=book_id,
        content=content
    )
    
    db.session.add(new_comment)
    db.session.commit()
    
    flash('评论已发表', 'success')
    return redirect('/')
