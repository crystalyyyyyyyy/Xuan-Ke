from fastapi import FastAPI,Depends,Header,HTTPException
from server.models import LoginIn
from server.security import create_token,verify_password
from server.storage_json import JsonStorage
from server.admin_api import router as admin_router
from server.student_api import router as student_router
from server.auth import get_token,require_admin,require_student
app=FastAPI(title="校园选课系统")
app.include_router(admin_router, dependencies=[Depends(require_admin)])
app.include_router(student_router, dependencies=[Depends(require_student)])

storage=JsonStorage()
@app.post("/auth/login")
def login(data:LoginIn):
    """登录->验证账号->发token"""
    user=storage.get_user(data.username)
    if user is None:
        raise HTTPException(401,"用户名或者密码错误")
    if not user.get("enabled",True):
        raise HTTPException(403,"账号已被停用")
    if not verify_password(data.password,user["password"]):
        raise HTTPException(401,"用户密码错误")
    token = create_token(user["username"], user["role"])
    return {
        "access_token": token,
        "token_type": "Bearer",
        "role": user["role"],
        "username": user["username"],
    }
@app.get("/me")
def me(user:dict=Depends(get_token)):
    """返回当前登录身份,验证token"""
    return {"username":user["username"],"role":user["role"]}
