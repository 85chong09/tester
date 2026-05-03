import sys
import os
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from app.config import settings

async def migrate_database():
    print("=" * 60)
    print("开始数据库迁移...")
    print("=" * 60)
    
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    
    async with engine.begin() as conn:
        try:
            print("\n[1/2] 检查并添加 bugs.module_id 列...")
            try:
                await conn.execute(text("ALTER TABLE bugs ADD COLUMN module_id INTEGER"))
                print("  ✓ bugs.module_id 列已添加")
            except Exception as e:
                if "duplicate column name" in str(e).lower() or "duplicate column" in str(e).lower():
                    print("  - bugs.module_id 列已存在，跳过")
                else:
                    print(f"  ⚠ 添加列时出错: {e}")
            
            print("\n[2/2] 创建 project_modules 表...")
            try:
                await conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS project_modules (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name VARCHAR(100) NOT NULL,
                        description TEXT,
                        project_id INTEGER NOT NULL,
                        is_active INTEGER DEFAULT 1,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (project_id) REFERENCES projects (id)
                    )
                """))
                print("  ✓ project_modules 表已创建")
            except Exception as e:
                print(f"  ⚠ 创建表时出错: {e}")
            
            print("\n" + "=" * 60)
            print("数据库迁移完成！")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n✗ 迁移失败: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(migrate_database())
