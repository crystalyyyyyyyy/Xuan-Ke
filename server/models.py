"""请求体数据校验"""
from pydantic import BaseModel,Field
from typing import Literal

class CourseIn(BaseModel):
    """创建课程"""
    course_id:str=Field(min_length=1,max_length=20)
    name:str=Field(min_length=1,max_length=100)
    teacher:str=Field(min_length=1,max_length=100)
    credit:float=Field(gt=0,le=5)
    capacity:int=Field(gt=0,le=500)
    status:Literal["open","closed"]="open"
class CourseUpdate(BaseModel):
    """修改课程信息"""
    name:str|None=Field(default=None,min_length=1,max_length=100)
    teacher:str|None=Field(default=None,min_length=1,max_length=100)
    credit:float|None=Field(default=None,gt=0,le=5)
    capacity:int|None=Field(default=None,gt=0,le=500)
    status:Literal["open","closed"]|None=None
class StatusIN(BaseModel):
    """改课程状态 open/closed"""
    status:Literal["open","closed"]
class UserIn(BaseModel):
    """管理员创建学生账号"""
    username:str=Field(min_length=2,max_length=32)
    password:str=Field(min_length=6,max_length=128)
    role:str="student"
    enabled:bool=True
class UserUpdate(BaseModel):
    """启用或者体用学生"""
    enabled:bool
class LoginIn(BaseModel):
    """登录"""
    username:str
    password:str