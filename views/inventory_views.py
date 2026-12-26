from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import current_user, login_required
from models import db, Book, Inventory

inventory_bp = Blueprint('inventory', __name__, url_prefix='/inventory')

@inventory_bp.route('/')
@login_required
def index():
    """显示所有书籍的库存信息"""
    books = Book.query.all()
    return render_template('inventory/index.html', books=books)

@inventory_bp.route('/add', methods=['POST'])
@login_required
def add_inventory():
    """添加库存"""
    book_id = request.form.get('book_id')
    quantity = request.form.get('quantity', type=int)
    note = request.form.get('note', '')

    if not book_id or quantity is None or quantity <= 0:
        flash('请提供有效的书籍ID和数量', 'error')
        return redirect(url_for('inventory.index'))

    book = Book.query.get(book_id)
    if not book:
        flash('找不到指定的书籍', 'error')
        return redirect(url_for('inventory.index'))

    # 更新书籍库存数量
    book.stock_quantity += quantity
    db.session.commit()

    # 记录库存操作
    inventory_record = Inventory(
        book_id=book_id,
        quantity=quantity,
        operation='add',
        note=note,
        created_by=current_user.id
    )
    db.session.add(inventory_record)
    db.session.commit()

    flash(f'已为《{book.title}》添加 {quantity} 本库存', 'success')
    return redirect(url_for('inventory.index'))

@inventory_bp.route('/remove', methods=['POST'])
@login_required
def remove_inventory():
    """移除库存"""
    book_id = request.form.get('book_id')
    quantity = request.form.get('quantity', type=int)
    note = request.form.get('note', '')

    if not book_id or quantity is None or quantity <= 0:
        flash('请提供有效的书籍ID和数量', 'error')
        return redirect(url_for('inventory.index'))

    book = Book.query.get(book_id)
    if not book:
        flash('找不到指定的书籍', 'error')
        return redirect(url_for('inventory.index'))

    if book.stock_quantity < quantity:
        flash(f'库存不足，无法移除 {quantity} 本，当前库存为 {book.stock_quantity} 本', 'error')
        return redirect(url_for('inventory.index'))

    # 更新书籍库存数量
    book.stock_quantity -= quantity
    db.session.commit()

    # 记录库存操作
    inventory_record = Inventory(
        book_id=book_id,
        quantity=quantity,
        operation='remove',
        note=note,
        created_by=current_user.id
    )
    db.session.add(inventory_record)
    db.session.commit()

    flash(f'已从《{book.title}》移除 {quantity} 本库存', 'success')
    return redirect(url_for('inventory.index'))

@inventory_bp.route('/restock', methods=['POST'])
@login_required
def restock():
    """补货（相当于大量添加库存）"""
    book_id = request.form.get('book_id')
    quantity = request.form.get('quantity', type=int)
    note = request.form.get('note', '')

    if not book_id or quantity is None or quantity <= 0:
        flash('请提供有效的书籍ID和数量', 'error')
        return redirect(url_for('inventory.index'))

    book = Book.query.get(book_id)
    if not book:
        flash('找不到指定的书籍', 'error')
        return redirect(url_for('inventory.index'))

    # 更新书籍库存数量
    book.stock_quantity += quantity
    db.session.commit()

    # 记录库存操作
    inventory_record = Inventory(
        book_id=book_id,
        quantity=quantity,
        operation='restock',
        note=note,
        created_by=current_user.id
    )
    db.session.add(inventory_record)
    db.session.commit()

    flash(f'已为《{book.title}》补货 {quantity} 本', 'success')
    return redirect(url_for('inventory.index'))

@inventory_bp.route('/history/<int:book_id>')
@login_required
def history(book_id):
    """显示特定书籍的库存历史"""
    book = Book.query.get_or_404(book_id)
    history_records = Inventory.query.filter_by(book_id=book_id).order_by(Inventory.created_at.desc()).all()
    return render_template('inventory/history.html', book=book, history_records=history_records)

@inventory_bp.route('/check_stock/<int:book_id>')
@login_required
def check_stock(book_id):
    """检查特定书籍的库存数量（API端点）"""
    book = Book.query.get(book_id)
    if not book:
        return jsonify({'error': '书籍不存在'}), 404
    
    return jsonify({
        'book_id': book.id,
        'title': book.title,
        'stock_quantity': book.stock_quantity,
        'price': float(book.price)
    })

@inventory_bp.route('/update_stock', methods=['POST'])
@login_required
def update_stock():
    """直接设置库存数量"""
    book_id = request.form.get('book_id')
    new_quantity = request.form.get('quantity', type=int)
    note = request.form.get('note', '')

    if not book_id:
        flash('请选择要操作的书籍', 'error')
        return redirect(url_for('inventory.index'))

    if new_quantity is None or new_quantity < 0:
        flash('请提供有效的库存数量（不能为负数）', 'error')
        return redirect(url_for('inventory.index'))

    book = Book.query.get(book_id)
    if not book:
        flash('找不到指定的书籍', 'error')
        return redirect(url_for('inventory.index'))

    old_quantity = book.stock_quantity
    difference = new_quantity - old_quantity

    # 更新库存数量
    book.stock_quantity = new_quantity
    db.session.commit()

    # 记录库存操作
    if difference != 0:
        operation = 'add' if difference > 0 else 'remove'
        inventory_record = Inventory(
            book_id=book_id,
            quantity=abs(difference),
            operation=operation,
            note=f'从 {old_quantity} 调整到 {new_quantity} - {note}',
            created_by=current_user.id
        )
        db.session.add(inventory_record)
        db.session.commit()

    flash(f'《{book.title}》库存已更新为 {new_quantity} 本', 'success')
    return redirect(url_for('inventory.index'))