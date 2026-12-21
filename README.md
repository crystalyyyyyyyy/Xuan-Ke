# 校园选课系统

FastAPI + 命令行客户端 + JSON 文件存储

## 启动
    pip install -r requirements.txt
    uvicorn app:app --reload --port 8000
    python client.py        # 另开一个终端

## 账号
- admin / admin123 （管理员）
- 学生账号由管理员创建

## 功能
- 学生：课程浏览、搜索、选课、退课、课表学分
- 管理员：用户管理、课程管理、选课名单

## 项目结构

    app.py              入口 + 路由注册
    client.py           命令行客户端
    server/
        auth.py         登录/token 校验
        security.py     HMAC 签名 + 密码哈希
        models.py       Pydantic 校验
        storage_json.py 数据持久化
        admin_api.py    管理员接口
        student_api.py  学生接口
    data/*.json         数据文件
    
## 技术
FastAPI、Pydantic、HMAC-SHA256 Token、线程锁+原子写
