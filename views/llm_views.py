from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_required, current_user
from models.book import Book

# 创建大模型相关的蓝图
llm_bp = Blueprint('llm', __name__)

@llm_bp.route('/recommend', methods=['GET', 'POST'])
def recommend_books():
    """
    书籍推荐页面
    """
    from services.llm_service import llm_service
    
    recommendations = []
    category = request.args.get('category')
    book_id = request.args.get('book_id')
    
    # 获取推荐书籍
    book = None
    if book_id:
        book = Book.query.get(book_id)
    
    recommendations = llm_service.get_book_recommendations(
        user=current_user if current_user.is_authenticated else None,
        book=book,
        category=category,
        limit=10
    )
    
    return render_template('recommendations.html', 
                         recommendations=recommendations,
                         category=category,
                         book=book)

@llm_bp.route('/search', methods=['GET'])
def intelligent_search():
    """
    智能搜索页面
    """
    from services.llm_service import llm_service
    
    query = request.args.get('query', '')
    books = []
    
    if query:
        books = llm_service.intelligent_search(query, limit=20)
    
    return render_template('search_results.html', 
                         books=books,
                         query=query)

@llm_bp.route('/api/recommend', methods=['POST'])
def api_recommend_books():
    """
    书籍推荐API接口
    """
    from services.llm_service import llm_service
    
    data = request.get_json()
    book_id = data.get('book_id')
    category = data.get('category')
    limit = data.get('limit', 5)
    
    book = None
    if book_id:
        book = Book.query.get(book_id)
    
    recommendations = llm_service.get_book_recommendations(
        user=current_user if current_user.is_authenticated else None,
        book=book,
        category=category,
        limit=limit
    )
    
    # 转换为JSON格式返回
    results = []
    for book in recommendations:
        results.append({
            'id': book.id,
            'title': book.title,
            'author': book.author,
            'category': book.category,
            'price': str(book.price),
            'description': book.description
        })
    
    return jsonify({
        'success': True,
        'data': results
    })

@llm_bp.route('/api/search', methods=['GET'])
def api_search():
    """
    智能搜索API接口
    """
    from services.llm_service import llm_service
    
    query = request.args.get('query', '')
    limit = request.args.get('limit', 10)
    
    if not query:
        return jsonify({
            'success': False,
            'message': '搜索关键词不能为空'
        })
    
    books = llm_service.intelligent_search(query, limit=limit)
    
    # 转换为JSON格式返回
    results = []
    for book in books:
        results.append({
            'id': book.id,
            'title': book.title,
            'author': book.author,
            'category': book.category,
            'price': str(book.price),
            'description': book.description
        })
    
    return jsonify({
        'success': True,
        'data': results
    })