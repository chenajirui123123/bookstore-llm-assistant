from flask import Blueprint, render_template, request, redirect, flash
from models import db
from models.book import Book
from flask_login import login_required, current_user
from decimal import Decimal, InvalidOperation
from sqlalchemy import or_

book_bp = Blueprint('book', __name__)
@book_bp.route('/')
@login_required
def index():
    books = Book.query.all()
    return render_template('index.html', books=books, user=current_user)

@book_bp.route('/book-search', methods=['GET'])
@login_required
def search():
    q = request.args.get('q', '').strip()
    if not q:
        return redirect('/')
    pattern = f'%{q}%'
    books = Book.query.filter(or_(Book.title.ilike(pattern), Book.author.ilike(pattern))).all()
    return render_template('index.html', books=books, user=current_user, search_query=q)

@book_bp.route('/add', methods=['POST'])
@login_required
def add_book():
    title = request.form.get('title', '').strip()
    author = request.form.get('author', '').strip()
    price_str = request.form.get('price', '').strip()
    
    if not title or not author or not price_str:
        flash('请填写完整信息', 'warning')
        return redirect('/')
    
    try:
        price = Decimal(price_str)
    except InvalidOperation:
        flash('价格格式不正确', 'warning')
        return redirect('/')
    
    new_book = Book(title=title, author=author, price=price)
    db.session.add(new_book)
    db.session.commit()
    flash('书籍添加成功！', 'success')
    return redirect('/')

@book_bp.route('/delete/<int:book_id>', methods=['POST'])
@login_required
def delete_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        flash('未找到书籍', 'warning')
        return redirect('/')
    db.session.delete(book)
    db.session.commit()
    flash('书籍已删除', 'success')
    return redirect('/')

@book_bp.route('/edit/<int:book_id>', methods=['GET', 'POST'])
@login_required
def edit_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        flash('未找到书籍', 'warning')
        return redirect('/')
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        price_str = request.form.get('price', '').strip()
        
        if not title or not author or not price_str:
            flash('请填写完整信息', 'warning')
            return redirect(f'/edit/{book_id}')
        
        try:
            price = Decimal(price_str)
        except InvalidOperation:
            flash('价格格式不正确', 'warning')
            return redirect(f'/edit/{book_id}')
        
        book.title = title
        book.author = author
        book.price = price
        db.session.commit()
        flash('书籍已更新', 'success')
        return redirect('/')
    
    return render_template('edit_book.html', book=book)

@book_bp.route('/book/<int:book_id>')
def book_detail(book_id):
    """书籍详情页面"""
    book = Book.query.get(book_id)
    if not book:
        flash('未找到该书籍', 'warning')
        return redirect('/')
    return render_template('book_detail.html', book=book)
