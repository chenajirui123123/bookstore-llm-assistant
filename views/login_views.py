from flask import Blueprint, render_template, redirect, request, flash
from flask_login import login_user, logout_user, login_required
from models.user import User
from models import db
from werkzeug.security import generate_password_hash, check_password_hash

login_bp = Blueprint('login', __name__)

@login_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('登录成功', 'success')
            return redirect('/')
        flash('用户名或密码错误', 'danger')
        return redirect('/auth/login')
    return render_template('login.html')

@login_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not username or not password:
            flash('请填写用户名和密码', 'warning')
            return redirect('/auth/register')
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'warning')
            return redirect('/auth/register')
        user = User(username=username,
                   password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('注册成功', 'success')
        return redirect('/')
    return render_template('register.html')

@login_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('已退出登录', 'info')
    return redirect('/')

@login_bp.route('/users')
@login_required
def users():
    users = User.query.all()
    return render_template('users.html', users=users)

@login_bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if username:
            user.username = username
        if password:
            user.password_hash = generate_password_hash(password)
        db.session.commit()
        flash('用户信息已更新', 'success')
        return redirect('/auth/users')
    return render_template('edit_user.html', user=user)

@login_bp.route('/users/delete/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('用户已删除', 'success')
    return redirect('/auth/users')
