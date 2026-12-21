from fastapi import Header, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .security import verify_token
_bearer = HTTPBearer()

def get_token(cred: HTTPAuthorizationCredentials = Depends(_bearer)) -> dict:
    """验证登录：自动从 Authorization 头取 Bearer token。"""
    payload = verify_token(cred.credentials)
    if payload is None:
        raise HTTPException(401, "无效或过期的登录凭证")
    return payload

def require_student(user:dict=Depends(get_token))->str:
    """验证学生身份"""
    if user["role"]!="student":
        raise HTTPException(403,"只有学生可以操作")
    return user

def require_admin(user:dict=Depends(get_token))->str:
    """验证管理员身份"""
    if user["role"]!="admin":
        raise HTTPException(403,"只有管理员可以操作")
    return user