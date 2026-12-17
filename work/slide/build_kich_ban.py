# -*- coding: utf-8 -*-
"""Dựng 'Kich ban thuyet trinh va demo.docx' (10 phút, 3 người) theo slide 'Slide bao cao do an - Final.pptx'.
Cần python-docx. Chạy: python build_kich_ban.py   (in kèm ước lượng thời gian nói của từng phần)
"""
import os, re, sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../Kich ban thuyet trinh va demo.docx"))
BLUE, GREY = RGBColor(0x1D, 0x4F, 0x9C), RGBColor(0x59, 0x59, 0x59)

# (slide, tiêu đề, số giây, [lời nói], thao tác)
NHAN = [
    ("Slide 1–2", "Trang bìa và nội dung", 20, [
        "Em chào thầy. Nhóm em gồm Bảo, Nhân và Tiễn. Đề tài của nhóm là hệ thống tự động phát hiện và cảnh báo người xâm nhập khu vực cấm qua camera. Em là Nhân, em trình bày phần tổng quan và cơ sở lý thuyết."],
     "Nói xong câu giới thiệu thì lướt qua slide 2, không đọc mục lục."),
    ("Slide 3", "Tổng quan đề tài", 30, [
        "Nhà xưởng, công trường hay cửa hàng đều có khu vực không phải ai cũng được vào. Hiện nay chủ yếu vẫn là người ngồi nhìn màn hình nên dễ bỏ sót.",
        "Học sâu giúp camera tự phát hiện người. Nhưng thiết bị biên thường không có GPU, nên mô hình phải được tối ưu. Đây là trọng tâm của đồ án."], ""),
    ("Slide 4", "Mục tiêu", 30, [
        "Câu hỏi nghiên cứu là: lượng tử hóa INT8 giúp YOLO11n nhanh và nhẹ hơn bao nhiêu, và có làm giảm khả năng cảnh báo không.",
        "Từ đó nhóm có bốn mục tiêu: huấn luyện mô hình, lượng tử hóa, xây dựng ứng dụng, và đánh giá ở cả cấp mô hình lẫn cấp cảnh báo. Tiêu chí nhóm tự đặt là bản INT8 không giảm quá khoảng hai điểm phần trăm."], "Chỉ vào khung câu hỏi nghiên cứu."),
    ("Slide 5", "Nghiên cứu liên quan", 30, [
        "Nhóm tham khảo bốn nghiên cứu. Hai bài trong nước dùng YOLO kết hợp vùng giám sát, cho kết quả tốt nhưng chưa lượng tử hóa mô hình. Trong các bài này, chưa bài nào đo xem lượng tử hóa ảnh hưởng thế nào đến chính việc cảnh báo. Đồ án của nhóm tập trung vào điểm này."], "Chỉ vào dòng màu đỏ cuối bảng."),
    ("Slide 6", "Phát hiện và theo dõi người", 40, [
        "Hệ thống có ba bước. Một, YOLO11n phát hiện người. Hai, ByteTrack gán cho mỗi người một mã ID để theo dõi qua các khung hình.",
        "Ba, nhóm lấy điểm giữa cạnh dưới khung bao, gọi là điểm chân, rồi kiểm tra điểm này có nằm trong vùng cấm không. Dùng điểm chân vì vùng cấm nằm trên mặt sàn, còn đầu hay tay có thể che lên vùng dù người đó chưa bước vào."], "Chỉ vào chấm vàng trên hình."),
    ("Slide 7", "Edge AI và lượng tử hóa", 45, [
        "Xử lý tại biên giúp giảm độ trễ và giữ riêng tư, nhưng tài nguyên hạn chế. Vì vậy nhóm dùng lượng tử hóa, tức là chuyển các số thực 32 bit trong mô hình sang số nguyên 8 bit. Mô hình nhẹ hơn, CPU tính nhanh hơn, đổi lại có sai số làm tròn.",
        "Nhóm chọn lượng tử hóa sau huấn luyện, vì chỉ cần vài trăm ảnh hiệu chuẩn, không phải huấn luyện lại. Công cụ là OpenVINO và NNCF của Intel.",
        "Em mời Bảo trình bày phần thiết kế hệ thống."], "Chuyển lượt cho Bảo."),
]
BAO = [
    ("Slide 8", "Kiến trúc tổng thể", 35, [
        "Em là Bảo. Hệ thống có hai phần. Phần tối ưu chỉ làm một lần: từ cùng một mô hình đã huấn luyện, nhóm tạo ba phiên bản là PyTorch, OpenVINO FP32 và OpenVINO INT8 để so sánh.",
        "Phần chạy trực tiếp thì khung hình đi qua phát hiện, theo dõi, kiểm tra vùng cấm, rồi đến cảnh báo và lưu bằng chứng."], "Đưa tay theo chiều mũi tên."),
    ("Slide 9", "Phần cứng", 15, [
        "GPU chỉ dùng để huấn luyện. Mọi phép đo tốc độ đều trên CPU, giới hạn bốn luồng để mô phỏng thiết bị biên."], ""),
    ("Slide 10", "Dữ liệu", 35, [
        "Nhóm dùng ba nguồn dữ liệu: Human Dataset hơn 17 nghìn ảnh, 10 video CAVIAR nhìn từ trên xuống, và 2 video thật của cửa hàng giày.",
        "Video để chỉnh tham số luôn tách riêng với video kiểm thử. Riêng video cửa hàng chỉ dùng để kiểm thử, vì nhóm muốn xem hệ thống chạy thế nào ở cảnh hoàn toàn mới."], ""),
    ("Slide 11", "Huấn luyện và lượng tử hóa", 35, [
        "Nhóm fine-tune 50 epoch, có thêm khoảng 1.400 khung hình CAVIAR để mô hình quen góc nhìn từ trên xuống. Nhóm giữ nguyên 80 lớp của mô hình gốc để không mất khả năng nhận ra người.",
        "Sau đó nhóm lượng tử hóa INT8 với 300 ảnh hiệu chuẩn, không lấy từ tập kiểm thử."], "Chỉ vào bốn khối quy trình."),
    ("Slide 12", "Cảnh báo và lưu bằng chứng", 45, [
        "Khi điểm chân ở trong vùng liên tục 8 khung hình, tức khoảng 0,3 giây, hệ thống mới báo, và mỗi lượt chỉ báo một lần. Nhờ vậy tránh báo lặp khi có người đứng sát mép vùng.",
        "Để giảm báo nhầm, nhóm chọn ngưỡng tin cậy 0,5 trên video phát triển. Mỗi lượt vi phạm được lưu vào SQLite kèm ảnh và clip 6 giây.",
        "Em mời Tiễn demo và trình bày kết quả."], "Chuyển lượt cho Tiễn."),
]
TIEN1 = [
    ("Slide 13", "Kết quả triển khai", 10, [
        "Em là Tiễn. Đây là giao diện ứng dụng của nhóm, em xin demo luôn."], "Nói xong bấm Alt + Tab sang ứng dụng."),
]
# (mốc, thao tác, lời nói)
DEMO_SEC = 75
DEMO = [
    ("0:00 – 0:35", "Ứng dụng đã mở sẵn video **Meet_WalkTogether1**, mô hình INT8, ngưỡng 0,50.\nBấm **▶ Bắt đầu**. Video chạy 28 giây.\nCảnh báo ở khoảng giây **8**, giây **15** (hai người) và giây **27** (hai người).",
     ["Đây là video kiểm thử, không dùng khi huấn luyện. Vùng màu là vùng cấm, chấm vàng là điểm chân.",
      "Khi có người bước vào, khung chuyển sang đỏ và có tiếng bíp. Hai người cùng vào thì hệ thống báo riêng từng người. Cả video có năm lượt, hệ thống báo đủ cả năm."]),
    ("0:35 – 1:08", "Video chạy xong, **nhấp đúp một dòng** trong bảng vi phạm, rồi đóng cửa sổ ảnh.\nChọn lại dòng đó, bấm **Mở clip**, cho chạy 3–4 giây rồi đóng.",
     ["Mỗi lượt vi phạm được lưu thành một dòng, có thời điểm vào, lúc cảnh báo và lúc ra.",
      "Nhấp vào một dòng thì có ảnh toàn cảnh, ảnh cắt người vi phạm, và một clip ngắn trước và sau lúc cảnh báo."]),
    ("1:08 – 1:15", "Alt + Tab về PowerPoint, chuyển sang slide 14.",
     ["Tiếp theo là kết quả đánh giá."]),
]
TIEN2 = [
    ("Slide 14", "Đánh giá trên CAVIAR", 45, [
        "Trên 10 video CAVIAR, mô hình gốc chỉ báo đúng 2 trên 33 lượt vì không quen góc nhìn từ trên xuống. Sau khi fine-tune, hệ thống báo đúng 32 trên 33 lượt. Riêng 5 video kiểm thử đạt 14 trên 14, độ trễ khoảng 0,3 giây. Trong khi đó mAP trên ảnh chỉ tăng từ 0,549 lên 0,604, nên mAP chưa nói hết khả năng cảnh báo."], "Chỉ vào ô 2 → 32/33."),
    ("Slide 15", "Video cửa hàng và bộ lọc", 30, [
        "Cảnh cửa hàng thì mô hình chưa từng học nên còn báo nhầm, chủ yếu do quần áo treo bị nhận thành người. Ngưỡng 0,5 giảm báo nhầm từ 37 xuống 2, nhưng lượt đúng cũng giảm từ 54 xuống 42. Vì vậy nhóm để ngưỡng là thanh trượt cho người dùng tự chọn."], "Chỉ vào bảng số liệu."),
    ("Slide 16", "Đánh giá lượng tử hóa INT8", 45, [
        "Đây là câu trả lời cho câu hỏi nghiên cứu. So với bản OpenVINO FP32, bản INT8 nhỏ hơn 3,2 lần và nhanh hơn khoảng 2,15 lần, chỉ còn 14 mili giây mỗi khung.",
        "Đổi lại, mAP chỉ giảm 0,13 điểm phần trăm. Trên 12 video, số lượt báo đúng là 74 so với 75, chỉ lệch một lượt. Như vậy INT8 đạt tiêu chí đã đặt ra."], "Chỉ lần lượt vào bốn ô số."),
    ("Slide 17–18", "Kết luận và phân công", 35, [
        "Tóm lại, nhóm đã đạt cả bốn mục tiêu, hệ thống chạy thời gian thực trên CPU. Hạn chế là sang cảnh mới còn báo nhầm, và nhóm chưa chạy trên thiết bị nhúng thật. Đó cũng là hướng phát triển tiếp theo.",
        "Phân công công việc như trên slide. Nhóm em cảm ơn thầy, mời thầy đặt câu hỏi."], "Lướt qua slide 18 và 19, dừng ở slide 20 (Hỏi và đáp)."),
]
QA = [
    ("Vì sao chọn lượng tử hóa sau huấn luyện mà không dùng QAT?", "Nhân",
     "PTQ chỉ cần 300 ảnh hiệu chuẩn và vài phút. mAP chỉ giảm 0,13 điểm nên chưa cần tới QAT. QAT là hướng mở rộng."),
    ("Vì sao dùng điểm chân mà không dùng tâm khung bao?", "Nhân",
     "Vùng cấm nằm trên mặt sàn, camera nhìn xiên xuống. Đầu hoặc thân có thể che lên vùng trong khi chân vẫn ở ngoài."),
    ("Vì sao mAP chỉ khoảng 0,6?", "Bảo",
     "Nhãn của Human Dataset có nhiều khung bao trùm cả nhóm người, có cả tranh và tượng. Vì vậy nhóm đánh giá thêm bằng số lượt cảnh báo trên video."),
    ("Nhãn video cửa hàng lấy từ đâu, có khách quan không?", "Bảo",
     "Vùng Z1 gán tay. Vùng Z3 do YOLO11x gợi ý, rồi xem lại với sự hỗ trợ của công cụ AI. Nhãn chưa được thành viên kiểm tra chéo, nhóm ghi nhận đây là hạn chế."),
    ("Vì sao bản INT8 sót một lượt ở Walk2, sao không hạ ngưỡng?", "Tiễn",
     "Lượt đó sát mép vùng, độ tin cậy dưới 0,5. Hạ xuống 0,45 thì báo được, nhưng như vậy là chỉnh theo tập kiểm thử nên nhóm không làm."),
    ("Sao không dùng ảnh 416 cho nhanh hơn?", "Tiễn",
     "Ảnh 416 chỉ mất 8 mili giây, nhưng mAP giảm khoảng 3,5 điểm. Ảnh 640 đã đủ thời gian thực nên nhóm giữ lại."),
    ("Chạy trên Raspberry Pi được không?", "Tiễn",
     "Nhóm chưa thử. Nhóm mới giới hạn bốn luồng CPU để mô phỏng, nên chưa dám khẳng định tốc độ trên thiết bị thật."),
]


# ------------------------------------------------------------------ ước lượng thời gian nói
def syll(t):
    t = re.sub(r"\*\*", "", t); n = 0
    for w in re.findall(r"[\wÀ-ỹ]+(?:[.,]\d+)*%?", t):
        if re.match(r"^\d", w): n += max(1, len(re.sub(r"\D", "", w)) * 2 - 1) + (1 if "," in w else 0)
        elif re.match(r"^(YOLO11n|YOLO11x|ByteTrack|OpenVINO|PyTorch|PySide6|SQLite|CAVIAR|NNCF|INT8|FP32|GPU|CPU|mAP)$", w): n += 3
        else: n += 1
    return n


RATE = 175 / 60          # âm tiết mỗi giây, tốc độ nói vừa phải khi thuyết trình


def check():
    tot = 0
    for who, parts in (("Nhân", NHAN), ("Bảo", BAO), ("Tiễn", TIEN1 + TIEN2)):
        s = 0
        for sl, ti, sec, lines, _ in parts:
            est = sum(map(syll, lines)) / RATE; s += sec
            print(f"{who:5s} {sl:9s} cấp {sec:3d}s  nói ~{est:4.0f}s {'  <<< DÀI' if est > sec else ''}")
        if who == "Tiễn":
            for m, _, l in DEMO: print(f"      demo {m}  nói ~{sum(map(syll, l)) / RATE:.0f}s")
            s += DEMO_SEC
        print(f"  -> {who}: {s // 60}:{s % 60:02d}"); tot += s
    print(f"TỔNG {tot // 60}:{tot % 60:02d}")


# ------------------------------------------------------------------ dựng Word
doc = Document(); sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2)


def font(style, size, bold=None, color=None):
    f = style.font; f.name = "Times New Roman"; f.size = Pt(size)
    rpr = style.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(a), "Times New Roman")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    if bold is not None: f.bold = bold
    if color is not None: f.color.rgb = color


font(doc.styles["Normal"], 13); pf = doc.styles["Normal"].paragraph_format; pf.space_after = Pt(5); pf.line_spacing = 1.15
font(doc.styles["Title"], 20, True, BLUE); font(doc.styles["Heading 1"], 16, True, BLUE); font(doc.styles["Heading 2"], 13, True, RGBColor(0, 0, 0))
doc.styles["Heading 1"].paragraph_format.space_after = Pt(6)
doc.styles["Heading 2"].paragraph_format.space_before = Pt(10); doc.styles["Heading 2"].paragraph_format.space_after = Pt(3)


def rich(p, t, size=None, color=None, italic=False):
    for part in re.split(r"(\*\*.+?\*\*)", t):
        if not part: continue
        b = part.startswith("**"); r = p.add_run(part[2:-2] if b else part); r.bold = b or None; r.italic = italic or None
        if size: r.font.size = Pt(size)
        if color is not None: r.font.color.rgb = color
    return p


def para(t, **k): return rich(doc.add_paragraph(), t, **k)


def bullet(t):
    p = doc.add_paragraph(style="List Bullet"); p.paragraph_format.space_after = Pt(3); return rich(p, t)


def shade(c, hexcol):
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexcol); c._tc.get_or_add_tcPr().append(s)


def table(head, rows, widths, size=12):
    t = doc.add_table(rows=1 + len(rows), cols=len(head)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for i, row in enumerate([head] + rows):
        trpr = t.rows[i]._tr.get_or_add_trPr(); trpr.append(OxmlElement("w:cantSplit"))
        if i == 0: trpr.append(OxmlElement("w:tblHeader"))
        for j, v in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j])
            if i == 0: shade(c, "D9E2F3")
            for k, line in enumerate(v if isinstance(v, list) else str(v).split("\n")):
                p = c.paragraphs[0] if k == 0 else c.add_paragraph(); p.paragraph_format.space_after = Pt(3); p.paragraph_format.line_spacing = 1.05
                rich(p, f"**{line}**" if i == 0 else line, size=size)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def mmss(s): return f"{s // 60}:{s % 60:02d}"


def segment(parts, start):
    for sl, ti, secs, lines, act in parts:
        h = doc.add_heading(f"{sl} – {ti}", 2); r = h.add_run(f"   [{mmss(start)} – {mmss(start + secs)}]"); r.bold = False; r.font.color.rgb = GREY
        if act:
            p = para(f"Thao tác: {act}", size=12, color=GREY, italic=True); p.paragraph_format.keep_with_next = True
        for l in lines: para(l)
        start += secs
    return start


def total(parts): return sum(p[2] for p in parts)


def build():
    doc.add_heading("KỊCH BẢN THUYẾT TRÌNH VÀ DEMO", 0).alignment = WD_ALIGN_PARAGRAPH.CENTER
    para("Đề tài: Xây dựng hệ thống tự động phát hiện và cảnh báo khi có người xâm nhập khu vực cấm qua camera").alignment = WD_ALIGN_PARAGRAPH.CENTER
    para("Tổng đúng 10 phút, gồm cả demo 1 phút 15 giây, chưa tính phần hỏi đáp. Mỗi người nói một lượt liền mạch.").alignment = WD_ALIGN_PARAGRAPH.CENTER
    t1 = total(NHAN); t2 = t1 + total(BAO); t3 = t2 + total(TIEN1); t4 = t3 + DEMO_SEC; t5 = t4 + total(TIEN2)
    assert t5 == 600, t5
    doc.add_heading("Bảng phân chia thời gian", 1)
    table(["Lượt", "Người nói", "Nội dung", "Từ – đến", "Thời lượng"], [
        ["1", "**Phan Minh Nhân**", "Phần 1, 2 (slide 1–7): tổng quan, cơ sở lý thuyết", f"0:00 – {mmss(t1)}", mmss(t1)],
        ["2", "**Ngô Gia Bảo**", "Phần 3 (slide 8–12): phân tích và thiết kế hệ thống", f"{mmss(t1)} – {mmss(t2)}", mmss(t2 - t1)],
        ["3", "**Trần Đình Tiễn**", "Phần 4, 5 (slide 13–18): demo, kết quả, kết luận", f"{mmss(t2)} – {mmss(t5)}", mmss(t5 - t2)]], [1.3, 3.8, 6.6, 2.9, 2.2])
    para("Mốc để canh giờ khi tập: Nhân xong trước **%s**, Bảo xong trước **%s**, demo xong trước **%s**." % (mmss(t1), mmss(t2), mmss(t4)))
    doc.add_heading("Chuẩn bị trước khi vào phòng", 1)
    for b in ["Cắm sạc laptop, để chế độ điện hiệu năng cao, tắt Unikey và các ứng dụng nặng.",
              "Mở slide ở chế độ trình chiếu. Mở ứng dụng bằng lệnh **python code/app/gui.py** trong thư mục đồ án, rồi thử Alt + Tab qua lại.",
              "Trong ứng dụng: mở video **Videos/CAVIAR/Meet_WalkTogether1**, chọn **OpenVINO INT8**, ngưỡng **0,50**, giữ tick clip, tốc độ gốc và âm thanh.",
              "Chạy thử mô hình INT8 một lần trước giờ báo cáo, để lúc demo không phải chờ nạp lâu. Kiểm tra loa.",
              "Quay sẵn màn hình một lần demo chạy tốt để dự phòng."]: bullet(b)

    def person(name, sub):
        h = doc.add_heading(name, 1); h.paragraph_format.page_break_before = True; para(sub, color=GREY, italic=True)
    person("PHAN MINH NHÂN – phần 1 và 2, slide 1 đến 7", f"{mmss(t1)} phút, nói một lượt."); segment(NHAN, 0)
    person("NGÔ GIA BẢO – phần 3, slide 8 đến 12", f"{mmss(t2 - t1)} phút, nói một lượt."); segment(BAO, t1)
    person("TRẦN ĐÌNH TIỄN – phần 4 và 5, slide 13 đến 18", f"{mmss(t5 - t2)} phút, trong đó demo {mmss(DEMO_SEC)} phút.")
    segment(TIEN1, t2)
    h = doc.add_heading("Demo ứng dụng", 2); r = h.add_run(f"   [{mmss(t3)} – {mmss(t4)}]"); r.bold = False; r.font.color.rgb = GREY
    table(["Phút demo", "Thao tác", "Lời nói"], [[m, a, l] for m, a, l in DEMO], [2.3, 6.7, 7.8], size=12)
    segment(TIEN2, t4)
    h = doc.add_heading("Xử lý tình huống", 1); h.paragraph_format.page_break_before = True
    for b in ["**Ứng dụng lỗi hoặc đứng:** không sửa tại chỗ. Mở video demo dự phòng, hoặc quay lại slide 13 và nói theo hình.",
              "**Đang chậm giờ:** bỏ bước mở clip trong demo, bớt được khoảng 10–15 giây. Cần bớt nữa thì Nhân lướt qua slide 5, Bảo lướt qua slide 9.",
              "**Bảng vi phạm hiện thiếu dòng khi video đang chạy:** bình thường, bảng sẽ đủ khi video chạy xong hoặc bấm Dừng. Vì vậy chỉ mở bằng chứng sau khi video kết thúc.",
              "**Số FPS trên ứng dụng khác với báo cáo:** ứng dụng đo cả bước theo dõi và thay đổi theo máy lúc chạy, còn số 14 mili giây trong báo cáo chỉ tính phần mô hình, đo với bốn luồng."]: bullet(b)
    doc.add_heading("Câu hỏi thầy có thể hỏi", 1)
    table(["Câu hỏi", "Người trả lời", "Ý chính"], [[f"**{q}**", w, a] for q, w, a in QA], [5.6, 2.4, 8.8])
    doc.save(OUT); print("saved", OUT)


check(); build()
