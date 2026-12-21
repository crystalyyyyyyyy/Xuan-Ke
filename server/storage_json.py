"""JSON文件存储,把数据存进data目录下的三个json文件"""
import json
from pathlib import Path
from threading import Lock
DATE_DIR=Path(__file__).resolve().parent.parent/ "data"

class JsonStorage:
    def __init__(self):
        DATE_DIR.mkdir(parents=True,exist_ok=True)
        self.users=DATE_DIR/"user.json"
        self.courses=DATE_DIR/"courses.json"
        self.enrollments=DATE_DIR/"enrollments.json"
        self.lock=Lock()

    #文件操作
    def _read(self,path,default):
        if not path.exists():
            return default
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except(json.JSONDecodeError,OSError):
            return default
    def _write(self,path,data):
        path.write_text(
            json.dumps(data,ensure_ascii=False,indent=2),
            encoding="utf-8",
        )

    #用户
    def get_user(self,username):
        """查一个"""
        for i in self._read(self.users,[]):
            if i["username"]==username:
                return i
        return None
    def get_users(self):
        """查全部"""
        return self._read(self.users,[])
    def add_user(self,user):
        """建号"""
        with self.lock:
            users=self._read(self.users,[])
            users.append(user)
            self._write(self.users,users)
        return user

    def update_user(self,username,**kw):
        """改，停用或者启用"""
        with self.lock:
            users=self._read(self.users,[])
            for i in users:
                if i["username"]==username:
                    i.update(kw)
                    self._write(self.users,users)
                    return i
        return None

    #课程
    def list_courses(self):
        """查全部"""
        return self._read(self.courses,[])
    def get_course(self,course_id):
        """查一门"""
        for c in self.list_courses():
            if c["course_id"]==course_id:
                return c
        return None
    def add_course(self,course):
        """建课"""
        with self.lock:
            courses=self._read(self.courses,[])
            courses.append(course)
            self._write(self.courses,courses)
        return course
    def update_course(self,course_id,**kw):
        """改课"""
        with self.lock:
            courses=self._read(self.courses,[])
            for c in courses:
                if c["course_id"] == course_id:
                    c.update(kw)
                    self._write(self.courses, courses)
                    return c
        return None

    def delete_course(self,course_id):
        """删课"""
        with self.lock:
            courses=self._read(self.courses,[])
            left=[c for c in courses if c["course_id"]!=course_id]
            if len(left)==len(courses):
                return False
            self._write(self.courses,left)
            return True

    #选课
    def get_enrollment(self,username,course_id):
        """查看一条选课"""
        for r in self._read(self.enrollments,[]):
            if r["username"] == username and r["course_id"]==course_id:
                return r
        return None

    def get_enrollment_by_student(self,username):
        """查我的课表"""
        return [e for e in self._read(self.enrollments,[])
                if e["username"]==username]

    def get_enrollment_by_course(self,course_id):
        """查一门课程的课表"""
        return [e for e in self._read(self.enrollments,[])
                        if e["course_id"]==course_id]
    def add_enrollment(self,enrollment):
            """选课"""
            with self.lock:
                records=self._read(self.enrollments,[])
                records.append(enrollment)
                self._write(self.enrollments,records)
            return enrollment

    def delete_enrollment(self,username,course_id):
        """退课"""
        with self.lock:
            rows=self._read(self.enrollments,[])
            left=[e for e in rows if e["course_id"]!=course_id or e["username"] != username]
            if len(left)==len(rows):
                return False
            self._write(self.enrollments,left)
            return True

store=JsonStorage()