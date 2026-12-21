from fastapi import APIRouter, HTTPException,Depends
from .models import CourseIn
from .storage_json import JsonStorage
from .auth import require_student

store=JsonStorage()

router = APIRouter(prefix="", tags=["学生"])

def _course_brief(c, enroll_count: int = 0):
    """学生查看课程详细信息和剩余名额"""
    return {
        "course_id": c.get("course_id"),
        "name": c.get("name"),
        "teacher": c.get("teacher"),
        "credit": c.get("credit"),
        "capacity": c.get("capacity"),
        "enrolled": enroll_count,
        "remain": max((c.get("capacity") or 0) - enroll_count, 0),
        "status": c.get("status"),
    }

@router.get("/courses")
def list_courses(keyword: str | None = None,user: dict = Depends(require_student)):
    """查看课程列表(只显示开放选课的，支持按名称/编号/教师搜索)"""
    courses = store.list_courses_by_status("open")      # ← 用真实方法名
    result = []
    for c in courses:
        cnt = len(store.get_enrollment_by_course(c.get("course_id")))
        brief = _course_brief(c, cnt)
        if keyword:
            blob = f"{brief.get('name') or ''}{brief.get('course_id') or ''}{brief.get('teacher') or ''}"
            if keyword not in blob:
                continue
        result.append(brief)
    return result

@router.get("/courses/{cid}")
def course_detail(cid: str, user: dict = Depends(require_student)):
    """查看课程详细信息（含剩余名额）"""
    c = store.get_course(cid)
    if not c:
        raise HTTPException(404, f"课程 {cid} 不存在")
    return _course_brief(c, len(store.get_enrollment_by_course(cid)))

@router.post("/enroll/{cid}", status_code=201)
def enroll_course(cid: str, user: dict = Depends(require_student)):
    """选择课程"""
    course = store.get_course(cid)
    if not course:
        raise HTTPException(404, f"课程 {cid} 不存在")
    if course.get("status") != "open":
        raise HTTPException(400, "该课程未开放选课")
    mine = store.get_enrollment_by_student(user["username"])
    if any(e.get("course_id") == cid for e in mine):
        raise HTTPException(409, "你已经选过这门课")
    cnt = len(store.get_enrollment_by_course(cid))
    if cnt >= (course.get("capacity") or 0):
        raise HTTPException(409, "课程已满员")
    store.add_enrollment({"username": user["username"], "course_id": cid})
    return {"msg": "选课成功", "course_id": cid}

@router.delete("/enroll/{cid}", status_code=204)
def drop_course(cid: str, user: dict= Depends(require_student)):
    """退课。"""
    if not store.get_course(cid):
        raise HTTPException(404, f"课程 {cid} 不存在")
    mine = store.get_enrollment_by_student(user["username"])
    if not any(e.get("course_id") == cid for e in mine):
        raise HTTPException(404, "你还没选这门课，无法退")
    store.delete_enrollment(user["username"], cid)

@router.get("/my/courses")
def my_courses(user: dict= Depends(require_student)):
    """查看自己已经选择的课"""
    mine = store.get_enrollment_by_student(user["username"])
    result = []
    total_credit = 0.0
    for e in mine:
        c = store.get_course(e.get("course_id"))
        if not c:
            continue
        result.append(_course_brief(c, len(store.get_enrollment_by_course(c["course_id"]))))
        total_credit += c.get("credit") or 0
    return {
        "username": user["username"],
        "count": len(result),
        "total_credit": total_credit,
        "courses": result,
    }