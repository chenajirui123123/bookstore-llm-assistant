from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session
from flask_login import login_required, current_user
from models.book import Book
import json
import time

# 创建AI助手相关的蓝图
ai_assistant_bp = Blueprint('ai_assistant', __name__)

# 存储对话历史（实际项目中应该使用数据库）
chat_history = []

@ai_assistant_bp.route('/')
def index():
    """
    AI助手聊天界面
    """
    return render_template('ai_assistant/index.html')

@ai_assistant_bp.route('/chat', methods=['POST'])
def chat():
    """
    处理AI助手聊天请求
    """
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({'error': '消息不能为空'}), 400
        
        # 添加用户消息到历史
        user_message = {
            'type': 'user',
            'content': message,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        chat_history.append(user_message)
        
        # 生成AI回复
        ai_response = generate_ai_response(message)
        
        # 添加AI回复到历史
        ai_message = {
            'type': 'assistant', 
            'content': ai_response,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        chat_history.append(ai_message)
        
        return jsonify({
            'response': ai_response,
            'history': chat_history[-10:]  # 返回最近10条消息
        })
        
    except Exception as e:
        return jsonify({'error': f'处理消息时出错: {str(e)}'}), 500

@ai_assistant_bp.route('/history', methods=['GET'])
def get_history():
    """
    获取对话历史
    """
    return jsonify({'history': chat_history[-20:]})  # 返回最近20条消息

def generate_ai_response(message):
    """
    生成AI回复（这里使用模拟响应，实际项目中应该调用LLM API）
    """
    message_lower = message.lower()
    
    # 书籍推荐相关
    if any(keyword in message_lower for keyword in ['推荐', '建议', '好看', '不错']):
        return get_book_recommendations(message)
    
    # 书籍搜索相关
    elif any(keyword in message_lower for keyword in ['搜索', '找', '查询', '书名']):
        return get_book_search_response(message)
    
    # 价格询问
    elif any(keyword in message_lower for keyword in ['价格', '多少钱', '费用']):
        return get_price_info(message)
    
    # 库存询问
    elif any(keyword in message_lower for keyword in ['库存', '还有', '数量']):
        return get_stock_info(message)
    
    # 问候语
    elif any(keyword in message_lower for keyword in ['你好', 'hello', 'hi']):
        return "你好！我是书城的AI助手，很高兴为您服务！我可以帮您：\n📚 推荐书籍\n🔍 搜索书籍\n💰 查询价格\n📦 查看库存\n有什么可以帮助您的吗？"
    
    # 帮助信息
    elif any(keyword in message_lower for keyword in ['帮助', '功能', '能做什么']):
        return """我可以为您提供以下服务：

📖 书籍推荐：告诉我您喜欢的类型，我为您推荐相关书籍
🔍 智能搜索：搜索您想要的书籍信息
💰 价格查询：询问书籍的价格信息
📦 库存查询：查看书籍的库存情况
💬 聊天交流：随时与我对话

请直接告诉我您的需求！"""
    
    # 默认回复
    else:
        return f"""我理解您提到了「{message}」。

作为书城的AI助手，我可以帮您：
• 推荐适合的书籍
• 搜索特定书籍
• 查询价格和库存信息
• 回答关于书籍的问题

请更具体地告诉我您的需求，或者直接说"推荐一些书"、"搜索XX书籍"等，我会更好地为您服务！"""

def get_book_recommendations(message):
    """获取书籍推荐"""
    recommendations = Book.query.limit(5).all()
    if not recommendations:
        return "抱歉，目前还没有书籍库存。"
    
    response = "📚 根据您的需求，我为您推荐以下书籍：\n\n"
    for i, book in enumerate(recommendations, 1):
        response += f"{i}. 《{book.title}》- {book.author}\n   💰 价格：¥{book.price} | 📦 库存：{book.stock_quantity}本\n\n"
    
    response += "💡 您可以点击'添加到购物车'按钮购买，或者告诉我您想了解更多关于某本书的信息。"
    return response

def get_book_search_response(message):
    """获取书籍搜索响应"""
    # 简单的关键词搜索
    books = Book.query.filter(
        Book.title.contains(message) | 
        Book.author.contains(message)
    ).limit(10).all()
    
    if not books:
        return f"很抱歉，没有找到与 '{message}' 相关的书籍。试试其他关键词或者告诉我您想找什么类型的书？"
    
    response = f"🔍 找到 {len(books)} 本相关书籍：\n\n"
    for i, book in enumerate(books, 1):
        response += f"{i}. 《{book.title}》- {book.author}\n   💰 ¥{book.price} | 📦 {book.stock_quantity}本\n\n"
    
    return response

def get_price_info(message):
    """获取价格信息"""
    # 查找匹配的书籍
    books = Book.query.filter(
        Book.title.contains(message) | 
        Book.author.contains(message)
    ).all()
    
    if not books:
        return f"没有找到与 '{message}' 相关的书籍价格信息。请确认书名或作者名称。"
    
    if len(books) == 1:
        book = books[0]
        return f"💰 《{book.title}》的价格是 ¥{book.price}，目前库存 {book.stock_quantity} 本。"
    else:
        response = f"找到多本相关书籍的价格信息：\n\n"
        for book in books:
            response += f"《{book.title}》- ¥{book.price} (库存: {book.stock_quantity}本)\n"
        return response

def get_stock_info(message):
    """获取库存信息"""
    books = Book.query.filter(
        Book.title.contains(message) | 
        Book.author.contains(message)
    ).all()
    
    if not books:
        return f"没有找到与 '{message}' 相关的库存信息。"
    
    if len(books) == 1:
        book = books[0]
        stock_status = "有库存" if book.stock_quantity > 0 else "缺货"
        return f"📦 《{book.title}》当前库存 {book.stock_quantity} 本 ({stock_status})。"
    else:
        response = "相关书籍库存情况：\n\n"
        for book in books:
            stock_status = "有库存" if book.stock_quantity > 0 else "缺货"
            response += f"《{book.title}》: {book.stock_quantity}本 ({stock_status})\n"
        return response