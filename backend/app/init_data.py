import asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select
from app.database import Base, engine
from app.models.user import User, Role, Permission, RolePermission
from app.models.bug import Bug, BugComment, BugHistory, BugAttachment
from app.models.project import Project, ProjectModule
from app.services.auth_service import get_password_hash

async def init_roles(db: AsyncSession):
    default_roles = [
        {"name": "superadmin", "description": "超级管理员，拥有所有权限"},
        {"name": "developer", "description": "开发人员，负责修复Bug"},
        {"name": "tester", "description": "测试人员，负责创建和验证Bug"},
        {"name": "product", "description": "产品经理，负责需求管理"},
        {"name": "project_manager", "description": "项目经理，负责项目管理"}
    ]
    
    for role_data in default_roles:
        result = await db.execute(select(Role).where(Role.name == role_data["name"]))
        existing_role = result.scalar_one_or_none()
        if not existing_role:
            role = Role(**role_data)
            db.add(role)
    
    await db.commit()

async def init_users(db: AsyncSession):
    roles = {}
    result = await db.execute(select(Role))
    for role in result.scalars().all():
        roles[role.name] = role
    
    default_users = [
        {
            "username": "admin",
            "email": "admin@example.com",
            "password": "admin123",
            "full_name": "超级管理员",
            "role_name": "superadmin",
            "is_superuser": 1
        },
        {
            "username": "dev",
            "email": "dev@example.com",
            "password": "dev123",
            "full_name": "张开发",
            "role_name": "developer",
            "is_superuser": 0
        },
        {
            "username": "tester",
            "email": "tester@example.com",
            "password": "tester123",
            "full_name": "李测试",
            "role_name": "tester",
            "is_superuser": 0
        },
        {
            "username": "product",
            "email": "product@example.com",
            "password": "product123",
            "full_name": "王产品",
            "role_name": "product",
            "is_superuser": 0
        },
        {
            "username": "pm",
            "email": "pm@example.com",
            "password": "pm123",
            "full_name": "赵经理",
            "role_name": "project_manager",
            "is_superuser": 0
        }
    ]
    
    for user_data in default_users:
        result = await db.execute(select(User).where(User.username == user_data["username"]))
        existing_user = result.scalar_one_or_none()
        if not existing_user:
            role = roles.get(user_data["role_name"])
            hashed_password = get_password_hash(user_data["password"])
            user = User(
                username=user_data["username"],
                email=user_data["email"],
                hashed_password=hashed_password,
                full_name=user_data["full_name"],
                role_id=role.id if role else None,
                is_superuser=user_data["is_superuser"],
                is_active=1
            )
            db.add(user)
    
    await db.commit()

async def init_all():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session_maker() as session:
        await init_roles(session)
        await init_users(session)
    
    print("初始化完成！")
    print("默认用户账号：")
    print("  超级管理员: admin / admin123")
    print("  开发人员: dev / dev123")
    print("  测试人员: tester / tester123")
    print("  产品经理: product / product123")
    print("  项目经理: pm / pm123")

if __name__ == "__main__":
    asyncio.run(init_all())
