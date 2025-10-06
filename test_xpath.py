import sys
from pathlib import Path

from lxml import etree


XML_PATH = Path(__file__).with_name("sinhvien.xml")


def load_xml(xml_path: Path) -> etree._ElementTree:
    parser = etree.XMLParser(remove_blank_text=False)
    with xml_path.open("rb") as f:
        return etree.parse(f, parser)


def eval_xpath(tree: etree._ElementTree, expr: str):
    try:
        return tree.xpath(expr)
    except etree.XPathError as e:
        return f"XPathError: {e}"


def text_or_str(node):
    if isinstance(node, (str, int, float)):
        return str(node)
    if isinstance(node, etree._ElementUnicodeResult):
        return str(node)
    if isinstance(node, etree._Element):
        return etree.tostring(node, encoding=str)
    return str(node)


def main():
    if not XML_PATH.exists():
        print(f"XML not found: {XML_PATH}")
        sys.exit(1)

    tree = load_xml(XML_PATH)

    queries = {
        "1. Tat ca sinh vien": "/school/student",
        "2. Ten tat ca sinh vien": "/school/student/name",
        "3. Tat ca id": "/school/student/id",
        "4. Ngay sinh SV01": "/school/student[id='SV01']/date",
        "5. Cac khoa hoc": "/school/enrollment/course",
        "6. Thong tin sinh vien dau tien": "/school/student[1]",
        "7. Ma SV hoc VatLy203": "/school/enrollment[course='VatLy203']/studentRef",
        "8. Ten SV hoc Toan101": "/school/student[id=/school/enrollment[course='Toan101']/studentRef]/name",
        "9. Ten SV hoc VatLy203": "/school/student[id=/school/enrollment[course='VatLy203']/studentRef]/name",
        "10. Ngay sinh SV01 (lap)": "/school/student[id='SV01']/date",
        "11. Ten + ngay sinh truoc 1998": "/school/student[number(substring(date,1,4)) < 1998]/name | /school/student[number(substring(date,1,4)) < 1998]/date",
        "12. Ten SV sinh truoc 1998": "/school/student[date < '1998-01-01']/name",
        "13. Dem tong so SV": "count(/school/student)",
        "14. SV chua dang ky": "/school/student[not(id = /school/enrollment/studentRef)]",
        "15. <date> sau <name> SV01": "/school/student[id='SV01']/name/following-sibling::date",
        "16. <id> truoc <name> SV02": "/school/student[id='SV02']/name/preceding-sibling::id",
        "17. Tat ca <course> cung enrollment voi SV03": "/school/enrollment[studentRef='SV03']/course",
        "18. SV ho 'Tran'": "/school/student[starts-with(name, 'Trần')]",
        "19. Nam sinh SV01": "substring(/school/student[id='SV01']/date, 1, 4)",
    }

    for title, expr in queries.items():
        result = eval_xpath(tree, expr)
        if isinstance(result, list):
            out = [text_or_str(x) for x in result]
        else:
            out = [text_or_str(result)]
        print("\n==>", title)
        for i, item in enumerate(out, 1):
            print(f"  {i}. {item}")


if __name__ == "__main__":
    main()


