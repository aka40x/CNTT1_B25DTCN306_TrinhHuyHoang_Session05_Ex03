""" 
1. Phân tích bài toán
Input API nhận: student_id và course_id (kiểu số nguyên), gửi qua body JSON khi gọi POST /registrations.
Output khi thành công: trả về status code 201, kèm thông tin phiếu đăng ký vừa tạo (id, student_id, course_id).
Output khi thất bại: trả về status code 400 hoặc 404 tùy lỗi, kèm message mô tả lý do, ví dụ:

Không tìm thấy student_id: 404, {"detail": "Student not found"}
Không tìm thấy course_id: 404, {"detail": "Course not found"}
Đăng ký trùng: 400, {"detail": "Student already registered this course"}
Khóa học đầy: 400, {"detail": "Course is full"}

2. Đề xuất giải pháp
Khi nhận request, kiểm tra tuần tự theo thứ tự sau rồi mới cho tạo phiếu đăng ký:

Kiểm tra student_id có tồn tại trong danh sách students không.
Kiểm tra course_id có tồn tại trong danh sách courses không.
Duyệt qua danh sách registrations để xem học viên đó đã đăng ký khóa học đó chưa.
Đếm số lượng registrations hiện có của course_id đó, so sánh với capacity của khóa học.
Nếu qua hết các bước kiểm tra, tạo phiếu mới với id tự tăng, thêm vào danh sách registrations, trả về 201.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"}
]

courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2}
]

registrations = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1}
]


class RegistrationCreate(BaseModel):
    student_id: int
    course_id: int


@app.post("/registrations", status_code=201)
def create_registration(data: RegistrationCreate):
    student = None
    for s in students:
        if s["id"] == data.student_id:
            student = s
            break
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    course = None
    for c in courses:
        if c["id"] == data.course_id:
            course = c
            break
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    for r in registrations:
        if r["student_id"] == data.student_id and r["course_id"] == data.course_id:
            raise HTTPException(status_code=400, detail="Student already registered this course")

    count = 0
    for r in registrations:
        if r["course_id"] == data.course_id:
            count += 1
    if count >= course["capacity"]:
        raise HTTPException(status_code=400, detail="Course is full")

    new_id = 1
    if len(registrations) > 0:
        new_id = registrations[-1]["id"] + 1

    new_registration = {
        "id": new_id,
        "student_id": data.student_id,
        "course_id": data.course_id
    }
    registrations.append(new_registration)

    return new_registration