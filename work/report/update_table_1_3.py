# -*- coding: utf-8 -*-
"""Rút gọn nội dung phân công trong mục 1.5 (Bảng 1.3): chỉ thay chữ, giữ nguyên định dạng.
python update_table_1_3.py "<tệp .docx>"   (sau đó mở bằng Word để cập nhật mục lục)
"""
import sys
import docx      # python-docx

INTRO = ("Cả ba thành viên cùng tham gia các công đoạn chính gồm chuẩn bị dữ liệu, xây dựng và tối ưu mô hình, phát triển "
         "ứng dụng và viết báo cáo. Nhóm thống nhất mức đóng góp của ba thành viên là như nhau. Bảng 1.3 nêu phần việc mỗi "
         "người phụ trách chính.")
WORK = {
    "Ngô Gia Bảo": "Làm sạch và chia Human Dataset; fine-tune YOLO11n, lượng tử hóa INT8; kiểm thử ứng dụng; viết Chương 1 và phần kết quả mô hình",
    "Phan Minh Nhân": "Chuẩn bị và gán nhãn video; đo tốc độ, đánh giá mô hình FP32/INT8; kiểm thử cảnh báo; viết Chương 2, Chương 5 và phần đánh giá cảnh báo",
    "Trần Đình Tiễn": "Tích hợp mô hình với theo dõi và cảnh báo; lập trình giao diện, lưu bằng chứng SQLite; viết Chương 3 và làm slide",
}



def put(par, text):
    """Thay chữ của đoạn văn, giữ định dạng của run đầu tiên có chữ."""
    runs = [r for r in par.runs if r.text]; assert runs, par.text
    assert len({(r.bold, r.italic, r.font.size, r.font.name) for r in runs}) == 1, "đoạn có nhiều định dạng"
    runs[0].text = text
    for r in runs[1:]: r._r.getparent().remove(r._r)


if __name__ == "__main__":
    path = sys.argv[1]; d = docx.Document(path)
    intro = [p for p in d.paragraphs if p.text.startswith("Ba thành viên cùng tham gia đầy đủ")]; assert len(intro) == 1
    put(intro[0], INTRO)
    tb = [t for t in d.tables if t.cell(0, len(t.columns) - 1).text.strip().startswith("Tỷ lệ")]; assert len(tb) == 1
    done = 0
    for row in tb[0].rows:
        name = row.cells[0].text.strip()
        if name in WORK:
            assert len(row.cells[2].paragraphs) == 1; put(row.cells[2].paragraphs[0], WORK[name]); done += 1
    assert done == 3; d.save(path); print("da cap nhat Bang 1.3:", path)
