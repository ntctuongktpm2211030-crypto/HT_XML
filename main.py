#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Đồng bộ sản phẩm từ XML nhà cung cấp vào MySQL
- Đọc & kiểm tra hợp lệ XML theo XSD
- Tạo bảng nếu chưa có
- Truy xuất dữ liệu bằng XPath
- Upsert (thêm mới nếu chưa có, nếu có thì cập nhật)

Ví dụ chạy:
  python main.py --xml catalog.xml --xsd catalog.xsd \
    --db-host localhost --db-port 3306 --db-user root --db-password "" --db-name shopdb
"""
import argparse
import sys
from pathlib import Path
from typing import Tuple, List
from decimal import Decimal, InvalidOperation

from lxml import etree
import mysql.connector

# ---------------- Tham số dòng lệnh ----------------
def parse_args():
    ap = argparse.ArgumentParser(
        description="Kiểm tra XML theo XSD và đồng bộ dữ liệu vào MySQL (Categories, Products).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    ap.add_argument("--xml", required=True, help="Đường dẫn file XML (catalog nhà cung cấp).")
    ap.add_argument("--xsd", required=True, help="Đường dẫn file XSD (schema kiểm tra hợp lệ).")
    ap.add_argument("--db-host", required=True, help="MySQL host, ví dụ: localhost")
    ap.add_argument("--db-port", type=int, default=3306, help="MySQL port")
    ap.add_argument("--db-user", required=True, help="Tài khoản MySQL")
    ap.add_argument("--db-password", required=True, help="Mật khẩu MySQL (có thể để rỗng bằng \"\")")
    ap.add_argument("--db-name", required=True, help="Tên CSDL MySQL (đã tồn tại)")
    ap.add_argument("--table-prefix", default="", help="Tiền tố tên bảng, ví dụ 'ecom_' → ecom_categories, ecom_products")
    return ap.parse_args()

# ---------------- XML / XSD ----------------
def load_xml_and_schema(xml_path: Path, xsd_path: Path) -> Tuple[etree._ElementTree, etree.XMLSchema]:
    if not xml_path.exists():
        raise FileNotFoundError(f"Không tìm thấy XML: {xml_path}")
    if not xsd_path.exists():
        raise FileNotFoundError(f"Không tìm thấy XSD: {xsd_path}")

    try:
        xml_doc = etree.parse(str(xml_path))
    except etree.XMLSyntaxError as e:
        raise ValueError(f"Lỗi cú pháp XML ở {xml_path}:\n{e}")

    try:
        with open(xsd_path, "rb") as f:
            schema_doc = etree.parse(f)
        schema = etree.XMLSchema(schema_doc)
    except etree.XMLSchemaParseError as e:
        raise ValueError(f"XSD không hợp lệ {xsd_path}:\n{e}")
    return xml_doc, schema

def validate_xml(xml_doc: etree._ElementTree, schema: etree.XMLSchema) -> None:
    if not schema.validate(xml_doc):
        # Gom lỗi dễ đọc
        errors = []
        for err in schema.error_log:
            errors.append(f"Dòng {err.line}: {err.message}")
        raise ValueError("XML KHÔNG phù hợp XSD:\n" + "\n".join(errors))

# ---------------- MySQL Helpers ----------------
def get_db_connection(host: str, port: int, user: str, password: str, database: str):
    thieu = []
    if not user:
        thieu.append("user")
    if password is None:
        thieu.append("password")
    if not database:
        thieu.append("database")
    if thieu:
        raise ValueError("Thiếu tham số DB bắt buộc: " + ", ".join(thieu))
    try:
        cnx = mysql.connector.connect(
            host=host, port=port, user=user, password=password, database=database, autocommit=False
        )
        return cnx
    except mysql.connector.Error as e:
        raise ConnectionError(f"Kết nối MySQL thất bại: {e}")

def create_tables(cnx, prefix: str = ""):
    cur = cnx.cursor()
    categories_sql = f"""
        CREATE TABLE IF NOT EXISTS {prefix}categories (
            id VARCHAR(32) PRIMARY KEY,
            name VARCHAR(255) NOT NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    products_sql = f"""
        CREATE TABLE IF NOT EXISTS {prefix}products (
            id VARCHAR(64) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            price DECIMAL(12,2) NOT NULL,
            currency VARCHAR(8) NOT NULL,
            stock INT NOT NULL,
            category_id VARCHAR(32) NOT NULL,
            CONSTRAINT {prefix}fk_category
              FOREIGN KEY (category_id) REFERENCES {prefix}categories(id)
              ON UPDATE CASCADE ON DELETE RESTRICT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    cur.execute(categories_sql)
    cur.execute(products_sql)
    cur.close()
    cnx.commit()

# ---------------- Trích xuất bằng XPath ----------------
def extract_categories(xml_doc: etree._ElementTree) -> List[Tuple[str, str]]:
    ds = []
    for node in xml_doc.xpath("/catalog/categories/category"):
        cat_id = node.get("id")
        name = (node.text or "").strip()
        if not cat_id or not name:
            continue
        ds.append((cat_id, name))
    return ds

def extract_products(xml_doc: etree._ElementTree) -> List[Tuple[str, str, Decimal, str, int, str]]:
    ds = []
    for p in xml_doc.xpath("/catalog/products/product"):
        pid = p.get("id")
        cat_ref = p.get("categoryRef")
        name_node = p.find("name")
        price_node = p.find("price")
        stock_node = p.find("stock")

        if not (pid and cat_ref and name_node is not None and price_node is not None and stock_node is not None):
            continue

        name = (name_node.text or "").strip()
        currency = price_node.get("currency") or ""
        price_text = (price_node.text or "").strip()
        stock_text = (stock_node.text or "").strip()

        try:
            price = Decimal(price_text).quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError):
            raise ValueError(f"Giá không hợp lệ cho sản phẩm {pid}: {price_text!r}")

        try:
            stock = int(stock_text)
        except ValueError:
            raise ValueError(f"Tồn kho không hợp lệ cho sản phẩm {pid}: {stock_text!r}")

        ds.append((pid, name, price, currency, stock, cat_ref))
    return ds

# ---------------- Upsert vào DB ----------------
def upsert_categories(cnx, categories: List[Tuple[str, str]], prefix: str = ""):
    if not categories:
        return
    sql = f"""
        INSERT INTO {prefix}categories (id, name)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE name = VALUES(name);
    """
    cur = cnx.cursor()
    cur.executemany(sql, categories)
    cur.close()
    cnx.commit()

def upsert_products(cnx, products: List[Tuple[str, str, Decimal, str, int, str]], prefix: str = ""):
    if not products:
        return
    sql = f"""
        INSERT INTO {prefix}products (id, name, price, currency, stock, category_id)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            name = VALUES(name),
            price = VALUES(price),
            currency = VALUES(currency),
            stock = VALUES(stock),
            category_id = VALUES(category_id);
    """
    cur = cnx.cursor()
    cur.executemany(sql, products)
    cur.close()
    cnx.commit()

# ---------------- main ----------------
def main():
    args = parse_args()
    xml_path = Path(args.xml)
    xsd_path = Path(args.xsd)

    print("▶ Đang đọc XML & XSD ...")
    xml_doc, schema = load_xml_and_schema(xml_path, xsd_path)
    try:
        validate_xml(xml_doc, schema)
    except ValueError as e:
        print("❌ XML KHÔNG hợp lệ theo XSD:")
        print(str(e))
        return 2
    print("✅ XML hợp lệ theo XSD.")

    print("▶ Kết nối MySQL ...")
    cnx = get_db_connection(args.db_host, args.db_port, args.db_user, args.db_password, args.db_name)
    print("✅ Kết nối MySQL thành công.")

    print("▶ Kiểm tra / tạo bảng ...")
    create_tables(cnx, args.table_prefix)
    print("✅ Bảng sẵn sàng.")

    print("▶ Đọc dữ liệu từ XML ...")
    categories = extract_categories(xml_doc)
    products = extract_products(xml_doc)
    print(f"   - Categories: {len(categories)}")
    print(f"   - Products  : {len(products)}")

    print("▶ Ghi dữ liệu vào MySQL ...")
    upsert_categories(cnx, categories, args.table_prefix)
    upsert_products(cnx, products, args.table_prefix)
    print(f"✅ Hoàn tất: upsert {len(categories)} categories và {len(products)} products.")

    cnx.close()
    return 0

if __name__ == "__main__":
    sys.exit(main())
