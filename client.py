"""校园选课系统 - 命令行客户端。
通过 HTTP 调用 FastAPI 服务端，不直接读写数据文件。
"""
import requests

BASE = "http://127.0.0.1:8000"
token = ""
role = ""
username = ""


def hdr():
    return {"Authorization": f"Bearer {token}"}


def safe(fn, *a, **k):
    """统一异常处理:网络错误不崩"""
    try:
        r = fn(*a, **k)
        if r.status_code in (200, 201, 204):
            if r.status_code == 204 or not r.content:
                return {"ok": True}
            try:
                return r.json()
            except ValueError:
                return {"ok": True, "text": r.text}
        try:
            msg = r.json().get("detail", r.text)
        except Exception:
            msg = r.text
        if isinstance(msg, list):
            msg = "; ".join(
                f"{'.'.join(str(i) for i in e.get('loc', []))}: {e.get('msg', '')}"
                for e in msg
            )
        print(f"操作失败({r.status_code}):{msg}")
    except requests.exceptions.ConnectionError:
        print("无法连接服务器，请先启动 FastAPI 服务端")
    except requests.exceptions.Timeout:
        print("请求超时，请稍后重试")
    except Exception as e:
        print(f"发生异常{e}")
    return None


def as_list(r, key=None):
    """兼容服务端返回 list 或 {"courses": [...]} 两种格式。"""
    if not r:
        return []
    if isinstance(r, list):
        return r
    if isinstance(r, dict):
        for k in (key, "courses", "items", "data", "list"):
            if k and isinstance(r.get(k), list):
                return r[k]
    return [r]


# 登录 
def do_login():
    global token, role, username
    u = input("用户名：").strip()
    p = input("密码：").strip()
    if not u or not p:
        print("  用户名和密码不能为空")
        return ""
    r = safe(requests.post, f"{BASE}/auth/login",
             json={"username": u, "password": p})
    if r:
        token = r.get("access_token", "")
        role = r.get("role", "")
        username = r.get("username", u)
        print(f"登录成功,身份：{role}")
        return role
    return ""


#学生菜单
def student_menu():
    while True:
        print("""
===== 学生菜单 =====
1. 查看全部课程
2. 搜索课程
3. 查看课程详情
4. 选择课程
5. 退选课程
6. 查看我的课程
7. 退出登录
""")
        c = input("请选择：").strip()
        if c == "1":
            r = safe(requests.get, f"{BASE}/courses", headers=hdr())
            rows = as_list(r)
            if rows:
                print(f"  {'编号':<8}{'课程名':<14}{'教师':<8}{'学分':<6}剩余")
                for x in rows:
                    print(f"  {x.get('course_id',''):<8}"
                          f"{x.get('name',''):<14}"
                          f"{str(x.get('teacher','')):<8}"
                          f"{str(x.get('credit','')):<6}"
                          f"{x.get('remain', '-')}")
                print(f"  共 {len(rows)} 门")
        elif c == "2":
            k = input("关键词(名称/编号/教师):").strip()
            r = safe(requests.get, f"{BASE}/courses",
                     headers=hdr(), params={"keyword": k} if k else None)
            rows = as_list(r)
            if rows:
                for x in rows:
                    print(f"  {x.get('course_id')} | {x.get('name')} "
                          f"| {x.get('teacher')}")
                print(f"  共 {len(rows)} 门")
            else:
                print("  没有匹配的课程")
        elif c == "3":
            cid = input("课程编号：").strip()
            r = safe(requests.get, f"{BASE}/courses/{cid}", headers=hdr())
            if r:
                for k2, v in r.items():
                    print(f"  {k2}: {v}")
        elif c == "4":
            cid = input("课程编号：").strip()
            if cid and safe(requests.post, f"{BASE}/enroll/{cid}", headers=hdr()):
                print("  选课成功")
        elif c == "5":
            cid = input("课程编号：").strip()
            if cid and safe(requests.delete, f"{BASE}/enroll/{cid}", headers=hdr()):
                print("  退选成功")
        elif c == "6":
            r = safe(requests.get, f"{BASE}/my/courses", headers=hdr())
            if r:
                rows = as_list(r, key="courses")
                print(f"  共 {r.get('count', len(rows))} 门，"
                      f"总学分 {r.get('total_credit', 0)}")
                for x in rows:
                    print(f"  {x.get('course_id')} | {x.get('name')} "
                          f"| {x.get('credit')}学分")
        elif c == "7":
            print("  已退出登录")
            break


#管理员菜单
def admin_menu():
    while True:
        print("""
===== 管理员菜单 =====
1. 创建学生
2. 查看学生
3. 启用或停用学生
4. 创建课程
5. 修改课程
6. 删除课程
7. 查看课程选课名单
8. 查看课程列表
9. 退出登录
""")
        c = input("请选择：").strip()
        if c == "1":
            u = input("用户名：").strip()
            p = input("密码：").strip()
            if u and p:
                r = safe(requests.post, f"{BASE}/admin/users", headers=hdr(), json={
                    "username": u, "password": p,
                    "role": "student", "enabled": True})
                if r:
                    print("  已创建")
        elif c == "2":
            r = safe(requests.get, f"{BASE}/admin/users", headers=hdr())
            rows = as_list(r, key="users")
            if rows:
                for x in rows:
                    print(f"  {x.get('username')} | role={x.get('role')} "
                          f"| enabled={x.get('enabled')}")
                print(f"  共 {len(rows)} 人")
        elif c == "3":
            n = input("用户名：").strip()
            v = input("1=启用 0=停用：").strip()
            if n:
                r = safe(requests.put,
                         f"{BASE}/admin/users/{n}/enabled",
                         headers=hdr(), json={"enabled": v == "1"})
                if r:
                    print("  已更新")
        elif c == "4":
            cid = input("编号：").strip()
            name = input("名称：").strip()
            tea = input("教师：").strip()
            try:
                credit = float(input("学分：").strip())
                cap = int(input("容量：").strip())
            except ValueError:
                print("  学分需为数字，容量需为整数")
                continue
            if cid and name:
                r = safe(requests.post, f"{BASE}/admin/courses", headers=hdr(),
                         json={"course_id": cid, "name": name, "teacher": tea,
                               "credit": credit, "capacity": cap,
                               "status": "open"})
                if r:
                    print("  已创建")
        elif c == "5":
            cid = input("课程编号：").strip()
            if not cid:
                continue
            print("  （留空=不修改）")
            d = {}
            for f in ("name", "teacher", "credit", "capacity", "status"):
                v = input(f"  {f}:").strip()
                if v:
                    try:
                        d[f] = float(v) if f == "credit" else (
                            int(v) if f == "capacity" else v)
                    except ValueError:
                        print(f"  {f} 格式不正确，已跳过")
            if d:
                r = safe(requests.put, f"{BASE}/admin/courses/{cid}",
                         headers=hdr(), json=d)
                if r:
                    print("  已修改")
        elif c == "6":
            cid = input("课程编号：").strip()
            if cid and safe(requests.delete,
                            f"{BASE}/admin/courses/{cid}", headers=hdr()):
                print("  已删除")
        elif c == "7":
            cid = input("课程编号：").strip()
            if cid:
                r = safe(requests.get,
                         f"{BASE}/admin/courses/{cid}/students", headers=hdr())
                rows = as_list(r, key="students")
                if rows:
                    for x in rows:
                        if isinstance(x, dict):
                            print(f"  {x.get('username', x)}")
                        else:
                            print(f"  {x}")
                    print(f"  共 {len(rows)} 人")
                elif r:
                    print("  暂无学生选课")
        elif c == "8":
            r = safe(requests.get, f"{BASE}/admin/courses", headers=hdr())
            rows = as_list(r, key="courses")
            if rows:
                for x in rows:
                    print(f"  {x.get('course_id')} | {x.get('name')} "
                          f"| {x.get('status')} | {x.get('teacher')}")
                print(f"  共 {len(rows)} 门")
        elif c == "9":
            print("  已退出登录")
            break


# ---------- 主菜单 ----------
def main():
    global token, role, username
    print("=" * 30)
    print("      校园选课系统（客户端）")
    print("=" * 30)
    while True:
        print("""
1. 登录
0. 退出
""")
        c = input("请选择：").strip()
        if c == "1":
            r = do_login()
            if r == "admin":
                admin_menu()
            elif r == "student":
                student_menu()
            else:
                print("  登录未成功，已返回主菜单")
            token = ""
            role = ""
            username = ""
        elif c == "0":
            print("已退出")
            break
        else:
            print("  无效选项，请重新输入")


if __name__ == "__main__":
    main()