from flask import Flask, jsonify, request

app = Flask(__name__)

# Dữ liệu mẫu gọn
BOOK = {
    "title": "Học Python cơ bản",
    "author": "Nguyễn Minh",
    "price": 120000,
    "inStock": True,
    "categories": ["Lập trình", "Python", "Cơ bản"],
    "rating": 4.5
}

USERS = {
    "minh123": {
        "username": "minh123",
        "password": "Abc@1234",
        "emails": ["minh123@example.com", "backup@gmail.com"],
        "age": 16,
        "address": {"city": "Cần Thơ", "street": "45 Nguyễn Trãi"},
        "hobbies": ["đọc sách", "chơi game"],
        "isVerified": False
    },
    "lan456": {
        "username": "lan456",
        "password": "Xyz@5678",
        "emails": ["lan456@example.com"],
        "age": 18,
        "address": {"city": "Hà Nội"},
        "hobbies": ["vẽ", "nghe nhạc"]
    }
}

@app.get("/")
def home():
    return "Xin chào từ Flask – Máy chủ đang hoạt động!"
# GET /api/book – trả về thông tin sách
@app.get("/api/book")
def get_book():
    return jsonify({
        "thông_báo": "Lấy thông tin sách thành công!",
        "dữ_liệu": BOOK
    })
# GET /api/user/<username> – trả về thông tin người dùng
@app.get("/api/user/<username>")
def get_user(username):
    user = USERS.get(username)
    if not user:
        return jsonify({"lỗi": f"Không tìm thấy người dùng '{username}'"}), 404
    return jsonify({
        "thông_báo": f"Thông tin người dùng '{username}'",
        "dữ_liệu": user
    })
# POST /api/subtract – trừ hai số a - b
@app.post("/api/subtract")
def subtract():
    data = request.get_json(silent=True) or {}
    a, b = data.get("a"), data.get("b")
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        return jsonify({"lỗi": "Dữ liệu không hợp lệ: cần số a và b"}), 400
    return jsonify({
        "thông_báo": "Phép trừ thực hiện thành công",
        "a": a,
        "b": b,
        "kết_quả": a - b
    })
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)