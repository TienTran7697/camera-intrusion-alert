# -*- coding: utf-8 -*-
"""Chèn mục 1.5 "Tỷ lệ đóng góp" vào cuối Chương 1 của một báo cáo đã hoàn chỉnh (sửa trực tiếp tệp, giữ
nguyên mọi định dạng khác, dùng đúng style Heading2/Caption/bảng như các phần khác). Sau đó mở bằng Word để
cập nhật mục lục và danh mục bảng.
python add_section_1_5.py "<tệp .docx>"
"""
import os, re, shutil, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_report as B

INTRO = ("Ba thành viên cùng tham gia đầy đủ các buổi họp nhóm, các bước của quy trình thiết kế và việc viết báo cáo. "
         "Công việc được phân chia theo kế hoạch 6 tuần và các báo cáo tuần, mỗi người phụ trách một mảng chính và hỗ trợ "
         "nhau ở các mảng còn lại. Nhóm thống nhất mức đóng góp của ba thành viên là như nhau, được trình bày trong Bảng 1.3.")
ROWS = [
    ["Thành viên", "MSSV", "Công việc chính", "Tỷ lệ đóng góp"],
    ["Ngô Gia Bảo", "25210061",
     "Tìm hiểu tài liệu, viết Chương 1; làm sạch và chia lại Human Dataset; fine-tune YOLO11n; chuyển đổi OpenVINO và lượng tử hóa INT8 (tập hiệu chuẩn, ảnh 416); viết phần kết quả mô hình và lượng tử hóa; tổng hợp báo cáo",
     "33,33%"],
    ["Phan Minh Nhân", "25210153",
     "Thu thập và kiểm tra dữ liệu; tải video CAVIAR, chọn vùng cấm và tạo nhãn sự kiện; phân tích và gán nhãn video cửa hàng; đo tốc độ trên CPU, đánh giá cảnh báo FP32/INT8; viết Chương 2, phần đánh giá cảnh báo và Chương 5",
     "33,33%"],
    ["Trần Đình Tiễn", "25210216",
     "Cài đặt môi trường; lập trình theo dõi và logic cảnh báo, bộ lọc giảm báo nhầm; công cụ gán nhãn; lưu bằng chứng SQLite; giao diện PySide6; viết Chương 3; làm slide, đóng gói mã nguồn và README",
     "33,33%"],
    ["**Tổng**", "", "", "**100%**"],
]
CH1_LINE_OLD = "trình bày bối cảnh, tính cấp thiết, mục tiêu, đối tượng và phạm vi nghiên cứu của đồ án."
CH1_LINE_NEW = "trình bày bối cảnh, tính cấp thiết, mục tiêu, đối tượng và phạm vi nghiên cứu của đồ án, cấu trúc báo cáo và tỷ lệ đóng góp của các thành viên."


def insert(x):
    assert "Tỷ lệ đóng góp" not in x, "đã có mục 1.5"
    i = x.find("Kết luận và hướng phát triển:"); assert i > 0
    j = x.find("</w:p>", i) + 6
    B.CAP_N[("Bảng", 1)] = 2                       # Chương 1 đã có Bảng 1.1, 1.2
    block = (B.heading(2, "Tỷ lệ đóng góp") + B.para(INTRO) + B.caption("Bảng", "Tỷ lệ đóng góp của các thành viên", 1)
             + B.table([1900, 1300, 4387, 1200], ROWS) + '<w:p><w:pPr><w:spacing w:after="0"/></w:pPr></w:p>')
    x = x[:j] + block + x[j:]
    assert x.count(CH1_LINE_OLD) == 1; x = x.replace(CH1_LINE_OLD, CH1_LINE_NEW)
    return x


if __name__ == "__main__":
    path = sys.argv[1]; tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            data = zin.read(it.filename)
            if it.filename == "word/document.xml": data = insert(data.decode("utf-8")).encode("utf-8")
            zout.writestr(it, data)
    shutil.move(tmp, path); print("da chen muc 1.5 vao", path)
