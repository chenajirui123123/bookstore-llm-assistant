import openai
from flask import current_app
from models.book import Book
from models.user import User

class LLMService:
    _instance = None
    _app = None
    
    def __new__(cls, app=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        # 如果提供了app参数，并且还没有初始化，则初始化实例
        if app is not None and cls._app is None:
            cls._app = app
            with app.app_context():
                cls._instance._init_client()
        return cls._instance
    
    def _init_client(self):
        # 初始化OpenAI客户端
        self.client = openai.OpenAI(
            api_key=current_app.config['OPENAI_API_KEY']
        )
        self.model = current_app.config['OPENAI_MODEL']
        self.temperature = current_app.config['OPENAI_TEMPERATURE']
        self.max_tokens = current_app.config['OPENAI_MAX_TOKENS']
    
    def get_book_recommendations(self, user=None, book=None, category=None, limit=5):
        """
        根据用户、书籍或类别获取书籍推荐
        
        参数:
            user: User对象，当前登录用户
            book: Book对象，参考书籍
            category: str，书籍类别
            limit: int，推荐数量
            
        返回:
            list: 推荐的Book对象列表
        """
        # 构建推荐提示
        prompt = """
你是一个专业的图书推荐助手，请根据以下信息推荐{limit}本相关书籍：
        """.format(limit=limit)
        
        # 添加用户阅读历史（如果有）
        if user:
            # 这里可以扩展，比如获取用户的购买历史或浏览历史
            prompt += "\n用户可能喜欢的书籍类型："
        
        # 添加参考书籍信息（如果有）
        if book:
            prompt += "\n参考书籍：{title} (作者：{author}，类别：{category}，简介：{description})"
            prompt = prompt.format(
                title=book.title,
                author=book.author,
                category=book.category or "未知类别",
                description=(book.description[:100] + "..." if book.description and len(book.description) > 100 else book.description or "暂无简介")
            )
        
        # 添加类别信息（如果有）
        if category:
            prompt += "\n书籍类别：{category}".format(category=category)
        
        prompt += "\n\n请以JSON格式返回推荐结果，包含以下字段：title, author, category, description。"
        
        try:
            # 调用OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的图书推荐助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                response_format={"type": "json_object"}
            )
            
            # 解析响应
            import json
            try:
                if response.choices and len(response.choices) > 0:
                    message = response.choices[0].message
                    if message and message.content:
                        recommendations = json.loads(message.content)
                        return self._get_similar_books_from_db(recommendations, limit)
            except (json.JSONDecodeError, KeyError, IndexError, AttributeError) as e:
                current_app.logger.error(f"解析推荐结果失败: {e}")
            
            # 如果解析失败，返回数据库中的热门书籍
            return Book.query.limit(limit).all()
            
        except Exception as e:
            current_app.logger.error(f"获取书籍推荐失败: {e}")
            # 如果大模型调用失败，返回数据库中的热门书籍作为备选
            return Book.query.limit(limit).all()
    
    def intelligent_search(self, query, limit=10):
        """
        根据用户查询进行智能搜索
        
        参数:
            query: str，用户查询
            limit: int，搜索结果数量
            
        返回:
            list: 搜索结果的Book对象列表
        """
        # 构建搜索提示
        prompt = """
你是一个专业的图书搜索助手，请根据用户的查询提取关键信息，包括可能的书名、作者、类别、关键词等。

用户查询：{query}

请以JSON格式返回提取的关键信息，包含以下可能的字段：titles, authors, categories, keywords。
如果某个字段没有匹配结果，可以省略。
        """.format(query=query)
        
        try:
            # 调用OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的图书搜索助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # 搜索场景使用较低的temperature
                max_tokens=200,
                response_format={"type": "json_object"}
            )
            
            # 解析响应
            import json
            search_params = {}
            try:
                if response.choices and len(response.choices) > 0:
                    message = response.choices[0].message
                    if message and message.content:
                        search_params = json.loads(message.content)
            except (json.JSONDecodeError, KeyError, IndexError, AttributeError) as e:
                current_app.logger.error(f"解析搜索参数失败: {e}")
            
            # 根据提取的关键信息构建数据库查询
            books_query = Book.query
            
            # 搜索书名
            if search_params and "titles" in search_params and isinstance(search_params["titles"], list):
                for title in search_params["titles"]:
                    if title:
                        books_query = books_query.filter(Book.title.like(f"%{title}%"))
            
            # 搜索作者
            if search_params and "authors" in search_params and isinstance(search_params["authors"], list):
                for author in search_params["authors"]:
                    if author:
                        books_query = books_query.filter(Book.author.like(f"%{author}%"))
            
            # 搜索类别
            if search_params and "categories" in search_params and isinstance(search_params["categories"], list):
                for category in search_params["categories"]:
                    if category:
                        books_query = books_query.filter(Book.category.like(f"%{category}%"))
            
            # 搜索关键词
            if search_params and "keywords" in search_params and isinstance(search_params["keywords"], list):
                for keyword in search_params["keywords"]:
                    if keyword:
                        books_query = books_query.filter(
                            (Book.title.like(f"%{keyword}%")) | 
                            ((Book.description is not None) & (Book.description.like(f"%{keyword}%"))) |
                            (Book.author.like(f"%{keyword}%"))
                        )
            
            # 如果没有提取到具体的搜索参数，直接进行模糊搜索
            if not any(field in search_params for field in ["titles", "authors", "categories", "keywords"]):
                books_query = books_query.filter(
                    (Book.title.like(f"%{query}%")) | 
                    (Book.author.like(f"%{query}%")) |
                    ((Book.description.isnot(None)) & (Book.description.like(f"%{query}%")))
                )
            
            # 执行查询
            return books_query.limit(limit).all()
            
        except Exception as e:
            current_app.logger.error(f"智能搜索失败: {e}")
            # 如果大模型调用失败，返回常规搜索结果
            return Book.query.filter(
                (Book.title.like(f"%{query}%")) | 
                (Book.author.like(f"%{query}%")) |
                ((Book.description.isnot(None)) & (Book.description.like(f"%{query}%")))
            ).limit(limit).all()
    
    def _get_similar_books_from_db(self, recommendations, limit):
        """
        根据推荐结果从数据库中查找相似书籍
        
        参数:
            recommendations: dict，大模型返回的推荐结果
            limit: int，返回数量
            
        返回:
            list: Book对象列表
        """
        if not recommendations or "books" not in recommendations:
            return Book.query.limit(limit).all()
        
        books = []
        for book_info in recommendations["books"]:
            # 根据推荐的书籍信息在数据库中查找相似书籍
            # 这里可以使用更复杂的匹配算法，目前使用简单的模糊匹配
            book = Book.query.filter(
                (Book.title.like(f"%{book_info['title'][:10]}%")) |
                (Book.author.like(f"%{book_info['author'][:10]}%"))
            ).first()
            
            if book and book not in books:
                books.append(book)
            
            if len(books) >= limit:
                break
        
        # 如果推荐的书籍数量不足，补充一些热门书籍
        if len(books) < limit:
            remaining = limit - len(books)
            additional_books = Book.query.filter(~Book.id.in_([b.id for b in books])).limit(remaining).all()
            books.extend(additional_books)
        
        return books

# 全局LLM服务实例，将在应用初始化时创建
llm_service = None

def init_llm_service(app):
    """
    初始化LLM服务实例
    
    参数:
        app: Flask应用实例
    """
    global llm_service
    print(f"初始化LLM服务... app: {app}")
    llm_service = LLMService(app)
    print(f"LLM服务初始化完成: {llm_service}")