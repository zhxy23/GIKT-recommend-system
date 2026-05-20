"""创建数据库表并初始化数据"""
from app import create_app, db
from app.entity import User, Question, Skill, Answer

app = create_app()

with app.app_context():
    # 彻底删除所有表并重建
    db.drop_all()
    print("✅ 已删除所有旧表")
    db.create_all()
    print("✅ 数据库表创建成功！")
    print("表列表:", db.metadata.tables.keys())

    # 插入初始数据
    from app.create_data import create_data
    create_data()
    print("✅ 初始数据导入完成！")
