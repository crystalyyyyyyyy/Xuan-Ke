from fastapi import APIRouter, HTTPException
from .models import CourseIn, CourseUpdate, StatusIN,UserUpdate,UserIn
from .storage_json import store,JsonStorage
from .security import hash_password
router=APIRouter(prefix="/admin",tags=["管理员"])

@router.post("/courses", status_code=201)
def create_course(data: CourseIn,tags=["管理员"]):
    """建课"""
    if store.get_course(data.course_id):
        raise HTTPException(409, f"课程号 {data.course_id} 已存在")
    return store.add_course(data.model_dump())

@router.get("/courses")
def list_courses():
    """查看课程列表"""
    return JsonStorage().list_courses()

@router.put("/courses/{cid}")
def update_course(cid: str, data: CourseUpdate):
    """改课(部分)"""
    if not store.get_course(cid):
        raise HTTPException(404, f"课程 {cid} 不存在")
    changes = data.model_dump(exclude_none=True)
    if not changes:
        raise HTTPException(400, "没有要修改的字段")
    return store.update_course(cid, **changes)

@router.delete("/courses/{cid}", status_code=204)
def delete_course(cid: str):
    """删课"""
    if not store.get_course(cid):
        raise HTTPException(404, f"课程 {cid} 不存在")
    store.delete_course(cid)
    return None

@router.put("/courses/{cid}/status")
def toggle_course_status(cid: str, data: StatusIN):
    """开放/关闭选课"""
    if not store.get_course(cid):
        raise HTTPException(404, f"课程 {cid} 不存在")
    return store.update_course(cid, status=data.status)

@router.put("/users/{name}/enabled")
def toggle_user(name: str, data: UserUpdate):
    """停用/启用学生。"""
    target = store.get_user(name)
    if not target:
        raise HTTPException(404, f"用户 {name} 不存在")
    if target.get("role") == "admin":
        raise HTTPException(400, "不能停用自己的账号")
    return store.update_user(name, enabled=data.enabled)

@router.post("/users", status_code=201)
def create_user(data: UserIn):
    """管理员创建学生账号。"""
    if store.get_user(data.username):
        raise HTTPException(409, f"用户 {data.username} 已存在")
    store.add_user({
        "username": data.username,
        "password": hash_password(data.password),
        "role": data.role,
        "enabled": data.enabled,
    })
    return {"username": data.username, "role": data.role,
            "enabled": data.enabled}

@router.get("/users")
def list_users(user: str | None = None):
    """查学生列表"""
    users = store.get_users()
    if user:
        users = [u for u in users if u.get("role") == user]
    return [{"username": u.get("username"), "role": u.get("role"),
             "enabled": u.get("enabled", True)} for u in users]

@router.get("/courses/{cid}/students")
def list_course_students(cid: str):
    """查看某一门课的选课学生"""
    course = store.get_course(cid)
    if not course:
        raise HTTPException(404, f"课程 {cid} 不存在")
    enrolls = store.get_enrollment_by_course(cid)
    result = []
    for e in enrolls:
        u = store.get_user(e["username"])
        result.append({
            "username": e["username"],
            "name": u.get("name", e["username"]) if u else e["username"],
            "enroll_time": e.get("created_at") or e.get("time") or e.get("enroll_time"),
        })
    return {
        "course_id": cid,
        "course_name": course.get("name"),
        "capacity": course.get("capacity"),
        "enrolled": len(result),
        "remain": max((course.get("capacity") or 0) - len(result), 0),
        "students": result,
    }