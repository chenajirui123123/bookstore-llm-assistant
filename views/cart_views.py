from flask import Blueprint, render_template, redirect, request, flash
from flask_login import login_required, current_user
from models import db, CartItem, Book, Inventory

cart_bp = Blueprint('cart', __name__, url_prefix='/cart')

@cart_bp.route('/')
@login_required
def view_cart():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total_amount = sum(item.book.price * item.quantity for item in cart_items)
    return render_template('cart.html', cart_items=cart_items, total_amount=total_amount)

@cart_bp.route('/add/<int:book_id>', methods=['POST'])
def add_to_cart(book_id):
    book = Book.query.get_or_404(book_id)
    
    # 检查库存是否充足
    if book.stock_quantity <= 0:
        flash(f'《{book.title}》库存不足，添加失败', 'warning')
        return redirect('/')
    
    # 检查购物车中是否已有该商品
    cart_item = CartItem.query.filter_by(
        user_id=current_user.id, 
        book_id=book_id
    ).first()
    
    if cart_item:
        # 如果已有，检查是否会超出库存
        if cart_item.quantity >= book.stock_quantity:
            flash(f'《{book.title}》库存不足，最多只能添加 {book.stock_quantity} 本', 'warning')
            return redirect('/')
        # 如果数量未超出，增加数量
        cart_item.quantity += 1
    else:
        # 如果没有，创建新的购物车项目（最多只能添加库存数量）
        quantity_to_add = min(1, book.stock_quantity)
        if quantity_to_add <= 0:
            flash(f'《{book.title}》库存不足，无法添加', 'warning')
            return redirect('/')
            
        cart_item = CartItem(
            user_id=current_user.id,
            book_id=book_id,
            quantity=quantity_to_add
        )
        db.session.add(cart_item)
    
    db.session.commit()
    flash(f'"{book.title}" 已加入购物车', 'success')
    return redirect('/')

@cart_bp.route('/update/<int:item_id>', methods=['POST'])
@login_required
def update_cart_item(item_id):
    cart_item = CartItem.query.filter_by(
        id=item_id, 
        user_id=current_user.id
    ).first_or_404()
    
    new_quantity = int(request.form.get('quantity', 1))
    if new_quantity <= 0:
        # 如果数量为0或负数，移除该商品
        db.session.delete(cart_item)
        flash(f'"{cart_item.book.title}" 已从购物车移除', 'info')
    else:
        # 检查新数量是否超过库存
        if new_quantity > cart_item.book.stock_quantity:
            flash(f'《{cart_item.book.title}》库存不足，最多只能设置 {cart_item.book.stock_quantity} 本', 'warning')
            return redirect('/cart')
            
        # 否则更新数量
        cart_item.quantity = new_quantity
        flash(f'"{cart_item.book.title}" 数量已更新', 'success')
    
    db.session.commit()
    return redirect('/cart')

@cart_bp.route('/remove/<int:item_id>', methods=['POST'])
@login_required
def remove_from_cart(item_id):
    cart_item = CartItem.query.filter_by(
        id=item_id, 
        user_id=current_user.id
    ).first_or_404()
    
    book_title = cart_item.book.title
    db.session.delete(cart_item)
    db.session.commit()
    flash(f'"{book_title}" 已从购物车移除', 'info')
    return redirect('/cart')

@cart_bp.route('/checkout', methods=['POST'])
@login_required
def checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    
    if not cart_items:
        flash('购物车为空，无法结算', 'warning')
        return redirect('/cart')
    
    # 检查所有商品库存是否充足
    for item in cart_items:
        if item.quantity > item.book.stock_quantity:
            flash(f'《{item.book.title}》库存不足，当前库存 {item.book.stock_quantity} 本，需要 {item.quantity} 本', 'warning')
            return redirect('/cart')
    
    # 计算总金额
    total_amount = sum(item.book.price * item.quantity for item in cart_items)
    
    # 处理库存减少和记录操作历史
    for item in cart_items:
        # 减少库存
        item.book.stock_quantity -= item.quantity
        
        # 记录库存操作历史
        inventory_record = Inventory(
            book_id=item.book_id,
            quantity=item.quantity,
            operation='purchase',
            note=f'用户 {current_user.username} 购买',
            created_by=current_user.id
        )
        db.session.add(inventory_record)
        
        # 移除购物车项目
        db.session.delete(item)
    
    db.session.commit()
    
    flash(f'订单已提交，总金额：¥{total_amount:.2f}', 'success')
    return redirect('/')