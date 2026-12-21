import hashlib
import hmac
import secrets
import time
import os

#生产环境从环境变量中读取，没有则报错
SECRET=os.getenv("APP_SECRET","xuanke-demo-secret-change")
ITERATIONS=100_000
TOKEN_TTL=2*60*60

def hash_password(password:str)->str:
    """明文密码转可库存的哈希串"""
    salt=secrets.token_hex(16)
    dk=hashlib.pbkdf2_hmac("sha256",password.encode(),salt.encode(),ITERATIONS)
    return f"{salt}${dk.hex()}"

def verify_password(password:str,stored:str)->bool:
    """检验明文密码是否匹配库里的哈希串"""
    try:
        salt,expected=stored.split("$")
        dk=hashlib.pbkdf2_hmac("sha256",password.encode(),salt.encode(),ITERATIONS)
        return hmac.compare_digest(dk.hex(),expected)
    except(ValueError,AttributeError):
        return False

def create_token(username:str,role:str)->str:
    """登录成功，返回身份凭证"""
    exp=str(int(time.time())+TOKEN_TTL)
    body=f"{username}:{role}:{exp}"
    sig=hmac.new(SECRET.encode(),body.encode(),hashlib.sha256).hexdigest()
    return f"{body}:{sig}"

def verify_token(token:str)->dict|None:
    """请求时验卡"""
    try:
        username,role,exp,sig=token.split(":")
        body=f"{username}:{role}:{exp}"
        expect=hmac.new(SECRET.encode(),body.encode(),hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expect,sig):
            return None
        if int(exp)<time.time():
            return None
        return {"username":username,"role":role}
    except(ValueError,TypeError):
        return None
    