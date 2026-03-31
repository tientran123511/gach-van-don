import streamlit as st
import pandas as pd
from datetime import datetime
import base64
from io import BytesIO

# 1. Cấu hình giao diện
st.set_page_config(page_title="Hệ thống Gạch Đơn & Ảnh", layout="wide")
st.title("📦 Hệ thống Gạch Vận Đơn - Xác Nhận Hình Ảnh")

# Khởi tạo bộ nhớ tạm
if 'scanned_data' not in st.session_state:
    st.session_state.scanned_data = {}

# Hàm chuyển đổi ảnh sang chuỗi Base64 để hiển thị chắc chắn 100%
def get_image_base64(image_file):
    if image_file is not None:
        if hasattr(image_file, "getvalue"):
            base64_str = base64.b64encode(image_file.getvalue()).decode()
        else:
            base64_str = base64.b64encode(image_file).decode()
        return f"data:image/jpeg;base64,{base64_str}"
    return None

# 2. Thanh bên trái (Sidebar)
st.sidebar.header("1. Cài đặt hệ thống")
ten_nhan_vien = st.sidebar.text_input("Tên nhân viên phát hàng:", value="Nguyễn Văn A")
uploaded_file = st.sidebar.file_uploader("Tải lên file Excel đối soát", type=['xlsx', 'xls'])

if uploaded_file:
    df_goc = pd.read_excel(uploaded_file)
    columns = df_goc.columns.tolist()
    col_vandon = st.sidebar.selectbox("Chọn cột Mã vận đơn", columns)
    df_goc[col_vandon] = df_goc[col_vandon].astype(str).str.strip()

    # 3. Khu vực xử lý Giao hàng
    st.subheader("2. Thông tin giao hàng thực tế")
    c1, c2 = st.columns([1, 2])
    
    with c1:
        nguoi_nhan_thuc_te = st.text_input("Tên người nhận:", value="Chính chủ")
        option_anh = st.radio("Cách lấy ảnh:", ('Chụp trực tiếp', 'Chọn từ máy'), horizontal=True)
        
        final_img = None
        if option_anh == 'Chụp trực tiếp':
            final_img = st.camera_input("📸 Chụp ảnh")
        else:
            final_img = st.file_uploader("📁 Tải ảnh", type=['jpg', 'png', 'jpeg'])

        st.divider()
        barcode_input = st.text_input("👉 BẮN MÃ QUÉT TẠI ĐÂY:", key="barcode_input")

    with c2:
        if barcode_input:
            code = barcode_input.strip()
            if code in df_goc[col_vandon].values:
                if final_img is not None:
                    if code not in st.session_state.scanned_data:
                        # CHUYỂN ẢNH SANG BASE64 NGAY LẬP TỨC
                        img_b64 = get_image_base64(final_img)
                        st.session_state.scanned_data[code] = {
                            "Người nhận": nguoi_nhan_thuc_te,
                            "Nhân viên": ten_nhan_vien,
                            "Thời gian": datetime.now().strftime("%H:%M:%S - %d/%m/%Y"),
                            "Hinh_Anh": img_b64
                        }
                        st.success(f"✅ Đã gạch đơn {code}!")
                    else:
                        st.warning(f"⚠️ Đơn {code} đã quét rồi.")
                else:
                    st.error("📸 Bạn chưa chụp/chọn ảnh bằng chứng!")
            else:
                st.error("❌ Mã không có trong file Excel.")

    # 4. HIỂN THỊ BẢNG
    st.divider()
    st.subheader("📊 Nhật ký giao hàng chi tiết")

    display_list = []
    for _, row in df_goc.iterrows():
        code = row[col_vandon]
        is_done = code in st.session_state.scanned_data
        
        display_list.append({
            "Mã Vận Đơn": code,
            "Trạng thái": '✅ ĐÃ GIAO' if is_done else '❌ CHỜ GIAO',
            "Người nhận thực tế": st.session_state.scanned_data[code]["Người nhận"] if is_done else "",
            "Nhân viên phát": st.session_state.scanned_data[code]["Nhân viên"] if is_done else "",
            "Thời gian": st.session_state.scanned_data[code]["Thời gian"] if is_done else "",
            "Ảnh bằng chứng": st.session_state.scanned_data[code]["Hinh_Anh"] if is_done else None
        })

    df_display = pd.DataFrame(display_list)

    # Hiển thị bảng bằng st.dataframe (Cách hiển thị ảnh ổn định nhất)
    st.dataframe(
        df_display,
        column_config={
            "Ảnh bằng chứng": st.column_config.ImageColumn("Ảnh bằng chứng", width="large"),
        },
        use_container_width=True,
        hide_index=True
    )

    # 5. Nút tải báo cáo
    st.download_button("📥 Tải báo cáo CSV", df_display.drop(columns=['Ảnh bằng chứng']).to_csv(index=False).encode('utf-8-sig'), "bao_cao.csv")

else:
    st.info("👋 Chào bạn! Hãy tải file Excel đối soát ở thanh bên trái để bắt đầu.")