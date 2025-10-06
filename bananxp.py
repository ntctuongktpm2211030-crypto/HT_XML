from pathlib import Path
from lxml import etree


XML_PATH = Path(__file__).with_name("quanlybanan.xml")


def load_tree():
    parser = etree.XMLParser(remove_blank_text=False)
    return etree.parse(str(XML_PATH), parser)


def run():
    tree = load_tree()
    queries = {
        "1. Tat ca ban": "/QUANLY/BANS/BAN/TENBAN",
        "2. Tat ca nhan vien": "/QUANLY/NHANVIENS/NHANVIEN/TENV",
        "3. Tat ca ten mon": "/QUANLY/MONS/MON/TENMON",
        "4. Ten NV ma NV02": "/QUANLY/NHANVIENS/NHANVIEN[MANV='NV02']/TENV",
        "5. Ten + SDT NV03": "concat(/QUANLY/NHANVIENS/NHANVIEN[MANV='NV03']/TENV, ' - ', /QUANLY/NHANVIENS/NHANVIEN[MANV='NV03']/SDT)",
        "6. Ten mon gia > 50000": "/QUANLY/MONS/MON[GIA > 50000]/TENMON",
        "7. So ban cua HD03": "/QUANLY/HOADONS/HOADON[SOHD='HD03']/SOBAN",
        "8. Ten mon ma M02": "/QUANLY/MONS/MON[MAMON='M02']/TENMON",
        "9. Ngay lap HD03": "/QUANLY/HOADONS/HOADON[SOHD='HD03']/NGAYLAP",
        "10. Ma mon trong HD01": "/QUANLY/HOADONS/HOADON[SOHD='HD01']/CTHDS/CTHD/MAMON",
        "11. Ten mon trong HD01": "/QUANLY/MONS/MON[MAMON = /QUANLY/HOADONS/HOADON[SOHD='HD01']/CTHDS/CTHD/MAMON]/TENMON",
        "12. Ten nhan vien lap HD02": "/QUANLY/NHANVIENS/NHANVIEN[MANV = /QUANLY/HOADONS/HOADON[SOHD='HD02']/MANV]/TENV",
        "13. Dem so ban": "count(/QUANLY/BANS/BAN)",
        "14. Dem so HD lap boi NV01": "count(/QUANLY/HOADONS/HOADON[MANV='NV01'])",
        "15. Ten mon trong HD cua ban so 2": "/QUANLY/MONS/MON[MAMON = /QUANLY/HOADONS/HOADON[SOBAN=2]/CTHDS/CTHD/MAMON]/TENMON",
        "16. Nhan vien tung lap HD cho ban so 3": "/QUANLY/NHANVIENS/NHANVIEN[MANV = /QUANLY/HOADONS/HOADON[SOBAN=3]/MANV]",
        "17. Tat ca hoa don do nhan vien nu lap": "/QUANLY/HOADONS/HOADON[MANV = /QUANLY/NHANVIENS/NHANVIEN[GIOITINH='Nữ']/MANV]",
        "18. Nhan vien tung phuc vu ban so 1": "/QUANLY/NHANVIENS/NHANVIEN[MANV = /QUANLY/HOADONS/HOADON[SOBAN=1]/MANV]",
        "19. Mon duoc goi > 1 lan": "/QUANLY/MONS/MON[MAMON = /QUANLY/HOADONS/HOADON/CTHDS/CTHD[SOLUONG > 1]/MAMON]/TENMON",
        "20. Ten ban + ngay lap cua HD02": "(/QUANLY/BANS/BAN[SOBAN = /QUANLY/HOADONS/HOADON[SOHD='HD02']/SOBAN]/TENBAN | /QUANLY/HOADONS/HOADON[SOHD='HD02']/NGAYLAP)",
    }

    for title, expr in queries.items():
        try:
            result = tree.xpath(expr)
        except etree.XPathError as e:
            result = [f"XPathError: {e}"]
        if not isinstance(result, list):
            result = [result]
        print("\n==>", title)
        for i, node in enumerate(result, 1):
            if isinstance(node, etree._Element):
                text = node.text if node.text is not None else etree.tostring(node, encoding=str)
            else:
                text = str(node)
            print(f"  {i}. {text}")


if __name__ == "__main__":
    run()


