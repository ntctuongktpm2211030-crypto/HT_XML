import requests, json
from jsonschema import validate, ValidationError

BASE = "http://127.0.0.1:5000"

# ====== Màu và định dạng terminal ======
GREEN = "\033[92m"
RED   = "\033[91m"
YEL   = "\033[93m"
BLUE  = "\033[94m"
CYAN  = "\033[96m"
BOLD  = "\033[1m"
RESET = "\033[0m"

def pretty(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2)

def line(title="", color=CYAN):
    bar = "─" * 50
    if title:
        print(f"{color}{bar} {title} {bar}{RESET}")
    else:
        print(f"{color}{bar*2}{RESET}")

# ====== SCHEMA ======
BOOK_SCHEMA = {
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Book Schema",
  "type": "object",
  "required": ["title", "author", "price", "inStock"],
  "properties": {
    "title": { "type": "string", "minLength": 3, "maxLength": 100 },
    "author": { "type": "string", "minLength": 1 },
    "price": { "type": "number", "exclusiveMinimum": 0 },
    "inStock": { "type": "boolean" },
    "categories": {
      "type": "array",
      "items": { "type": "string", "minLength": 2 }
    },
    "rating": { "type": "number", "minimum": 0, "maximum": 5 }
  },
  "additionalProperties": False
}

# Schema cho MỘT user (phù hợp với /api/user/<username>)
USER_SCHEMA = {
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Student Profile",
  "type": "object",
  "required": ["id", "name", "age", "email", "address", "courses", "createdAt", "role"],
  "properties": {
    "id": { "type": "string", "pattern": "^U\\d{5}$" },
    "name": { "type": "string", "minLength": 3, "maxLength": 50 },
    "age": { "type": "integer", "minimum": 10, "maximum": 18 },
    "email": { "type": "string", "format": "email" },
    "isActive": { "type": "boolean" },
    "address": {
      "type": "object",
      "required": ["city", "district", "street"],
      "properties": {
        "city": { "type": "string", "minLength": 1 },
        "district": { "type": "string", "minLength": 1 },
        "street": { "type": "string", "minLength": 1 },
        "postalCode": { "type": "string", "pattern": "^[0-9]{6}$" }
      },
      "additionalProperties": False
    },
    "courses": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "required": ["name", "score", "teacher"],
        "properties": {
          "name": { "type": "string", "minLength": 1 },
          "score": { "type": "number", "minimum": 0, "maximum": 10 },
          "teacher": {
            "type": "object",
            "required": ["name", "email"],
            "properties": {
              "name": { "type": "string", "minLength": 1 },
              "email": { "type": "string", "format": "email" }
            },
            "additionalProperties": False
          }
        },
        "additionalProperties": False
      }
    },
    "createdAt": { "type": "string", "format": "date-time" },
    "role": { "type": "string", "enum": ["student", "teacher", "admin"] }
  },
  "additionalProperties": False

}

SUBTRACT_REQ_SCHEMA = {
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "required": ["a", "b"],
  "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
  "additionalProperties": False
}

def validate_data(data, schema, label):
    try:
        validate(data, schema)
        print(f"{GREEN}✔ {label} hợp lệ theo schema.{RESET}")
        return True
    except ValidationError as e:
        loc = " > ".join(map(str, e.path)) if e.path else "(gốc)"
        print(f"{RED}✖ {label} KHÔNG hợp lệ:{RESET} {e.message}")
        print(f"{YEL}Vị trí:{RESET} {loc}")
        return False

# ====== Tests ======
def test_book():
    line("📘 TEST 1: GET /api/book", BLUE)
    try:
        r = requests.get(f"{BASE}/api/book", timeout=5)
    except requests.exceptions.RequestException as ex:
        print(f"{RED}Không kết nối được server:{RESET} {ex}")
        return
    print(f"{BOLD}Trạng thái:{RESET} {r.status_code}")

    try:
        raw = r.json()
    except Exception:
        print(f"{RED}Server không trả JSON hợp lệ.{RESET}")
        print(r.text)
        return

    print(f"{BOLD}Phản hồi đầy đủ:{RESET}\n{pretty(raw)}")

    if "dữ_liệu" in raw:
        data = raw["dữ_liệu"]
        print(f"{BOLD}Dữ liệu để validate (BOOK):{RESET}\n{pretty(data)}")
        validate_data(data, BOOK_SCHEMA, "BOOK")
    else:
        print(f"{RED}Thiếu khóa 'dữ_liệu' trong phản hồi /api/book.{RESET}")

def test_user():
    line("👤 TEST 2: GET /api/user/<username>", BLUE)
    for u in ["minh123", "abc999"]:
        print(f"{YEL}→ Kiểm tra user:{RESET} {u}")
        try:
            r = requests.get(f"{BASE}/api/user/{u}", timeout=5)
        except requests.exceptions.RequestException as ex:
            print(f"{RED}Không kết nối được server:{RESET} {ex}")
            continue

        print(f"{BOLD}Trạng thái:{RESET} {r.status_code}")
        try:
            raw = r.json()
        except Exception:
            print(f"{RED}Server không trả JSON hợp lệ.{RESET}")
            print(r.text); print(); continue

        print(f"{BOLD}Phản hồi đầy đủ:{RESET}\n{pretty(raw)}")

        if r.status_code == 200:
            if "dữ_liệu" in raw:
                data = raw["dữ_liệu"]
                print(f"{BOLD}Dữ liệu để validate (USER):{RESET}\n{pretty(data)}")
                validate_data(data, USER_SCHEMA, f"USER {u}")
            else:
                print(f"{RED}Thiếu khóa 'dữ_liệu' trong phản hồi /api/user/{u}.{RESET}")
        else:
            # lỗi tiếng Việt từ server: {"lỗi": "..."}
            msg = raw.get("lỗi") or raw
            print(f"{RED}Lỗi từ server:{RESET} {msg}")
        print()

def test_subtract():
    line("➗ TEST 3: POST /api/subtract", BLUE)
    tests = [
        {"label": "Hợp lệ", "payload": {"a": 10, "b": 3}},
        {"label": "Thiếu b (không hợp lệ)", "payload": {"a": 7}},
        {"label": "Sai kiểu (không hợp lệ)", "payload": {"a": "x", "b": 5}}
    ]
    for t in tests:
        payload = t["payload"]
        print(f"{YEL}→ Gửi payload ({t['label']}):{RESET} {payload}")

        # Validate client-side trước khi gửi (tùy chọn)
        ok = validate_data(payload, SUBTRACT_REQ_SCHEMA, "SUBTRACT payload (client-side)")
        try:
            r = requests.post(f"{BASE}/api/subtract", json=payload, timeout=5)
        except requests.exceptions.RequestException as ex:
            print(f"{RED}Không kết nối được server:{RESET} {ex}")
            print(); continue

        print(f"{BOLD}Trạng thái server:{RESET} {r.status_code}")
        try:
            resp = r.json()
            print(f"{BOLD}Phản hồi server:{RESET}\n{pretty(resp)}")
        except Exception:
            print(f"{RED}(Server không trả JSON hợp lệ){RESET}")
            print(r.text); print(); continue

        # Validate response khi 200
        if r.status_code == 200:
            validate_data(resp, SUBTRACT_REQ_SCHEMA, "SUBTRACT response (server-side)")
        print()

def main():
    test_book()
    print()
    test_user()
    print()
    test_subtract()
    print()
    line("HOÀN TẤT", BLUE)

if __name__ == "__main__":
    main()
