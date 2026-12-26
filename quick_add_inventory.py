#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速添加库存脚本
"""

from app import app, db
from models.book import Book
from models.inventory import Inventory

def quick_add_inventory():
    """快速添加库存"""
    
    with app.app_context():
        print("=== 快速添加库存 ===\n")
        
        # 显示当前书籍
        books = Book.query.all()
        print("当前书籍列表:")
        for i, book in enumerate(books, 1):
            print(f"{i}. {book.title} (ID: {book.id}) - 当前库存: {book.stock_quantity} 本")
        
        print("\n请选择要添加库存的书籍:")
        try:
            choice = input("请输入书籍编号 (1-{}): ".format(len(books)))
            choice_idx = int(choice) - 1
            
            if choice_idx < 0 or choice_idx >= len(books):
                print("❌ 无效的选择")
                return
            
            selected_book = books[choice_idx]
            
            # 输入数量
            quantity_input = input(f"请输入要添加的库存数量 (当前: {selected_book.stock_quantity} 本): ")
            quantity = int(quantity_input)
            
            if quantity <= 0:
                print("❌ 数量必须大于0")
                return
            
            # 输入备注
            note = input("请输入备注 (可选，直接回车跳过): ")
            if not note:
                note = "管理员手动添加"
            
            # 执行添加操作
            original_stock = selected_book.stock_quantity
            selected_book.stock_quantity += quantity
            
            # 记录操作历史
            inventory_record = Inventory(
                book_id=selected_book.id,
                quantity=quantity,
                operation='add',
                note=note,
                created_by=1  # 假设管理员ID为1
            )
            db.session.add(inventory_record)
            db.session.commit()
            
            print(f"\n✅ 成功!")
            print(f"《{selected_book.title}》")
            print(f"  库存从 {original_stock} 本增加到 {selected_book.stock_quantity} 本")
            print(f"  添加数量: +{quantity} 本")
            print(f"  备注: {note}")
            
        except ValueError:
            print("❌ 请输入有效的数字")
        except Exception as e:
            print(f"❌ 操作失败: {e}")
            db.session.rollback()

if __name__ == '__main__':
    quick_add_inventory()