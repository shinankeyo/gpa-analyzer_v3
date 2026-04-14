import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

st.set_page_config(page_title="GPA Analyzer", layout="wide")

# ================== STYLE ==================
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background-color: #0e1117;
    color: white;
}
h1, h2, h3 {
    color: #00d4ff;
}
</style>
""", unsafe_allow_html=True)

# ================== XẾP LOẠI ==================
def xeploai_hl(d):
    if d >= 9: return "Xuất sắc"
    elif d >= 8: return "Giỏi"
    elif d >= 6.5: return "Khá"
    elif d >= 5: return "Trung bình"
    else: return "Yếu"

def xeploai_rl(d):
    if d >= 90: return "Xuất sắc"
    elif d >= 80: return "Giỏi"
    elif d >= 65: return "Khá"
    elif d >= 50: return "Trung bình"
    elif d >= 35: return "Yếu"
    else: return "Kém"

def danh_hieu(hl, rl):
    muc = {"Xuất sắc":6,"Giỏi":5,"Khá":4,"Trung bình":3,"Yếu":2,"Kém":1}
    return min([hl, rl], key=lambda x: muc[x])

# ================== AI ĐÁNH GIÁ ==================
def ai_danh_gia(diem, rl):
    # Xuất sắc
    if diem >= 9 and rl >= 90:
        return "🌟 Xuất sắc: Kết quả rất nổi bật, học tập và rèn luyện đều toàn diện, phù hợp làm leader hoặc nòng cốt nhóm."

    # Giỏi (tách riêng rõ)
    elif diem >= 8 and rl >= 80:
        return "🔥 Giỏi: Thành tích học tập tốt, ý thức rèn luyện cao, có khả năng phát triển lên mức xuất sắc nếu duy trì phong độ."

    # Khá
    elif diem >= 6.5 and rl >= 65:
        return "👍 Khá: Học lực ổn định, cần nâng cao thêm tính chủ động để đạt mức giỏi."

    # Trung bình
    elif diem >= 5 and rl >= 50:
        return "⚠️ Trung bình: Cần cải thiện phương pháp học và nâng cao ý thức rèn luyện."

    # Yếu
    elif diem < 5:
        return "🚨 Yếu: Nguy cơ trượt, cần hỗ trợ học tập ngay."

    # Rèn luyện thấp
    elif rl < 50:
        return "⚠️ Rèn luyện kém: Cần chấn chỉnh thái độ và kỷ luật."

    # fallback
    else:
        return "📊 Mức trung bình, cần theo dõi thêm."

# ================== TITLE ==================
st.title("📊 Hệ thống phân tích kết quả sinh viên")

file = st.file_uploader("📂 Tải file Excel", type=["xlsx"])

if file:
    df = pd.read_excel(file, header=1)

    df.columns = [
        'STT',
        'N1_HK1_DHL','N1_HK1_RL',
        'N1_HK2_DHL','N1_HK2_RL',
        'N2_HK1_DHL','N2_HK1_RL'
    ]

    # ================== CHỌN HỌC KỲ ==================
    st.subheader("🎓 Chọn học kỳ")

    hoc_ky = st.selectbox(
        "Chọn học kỳ phân tích",
        ["HK1 - Năm 1", "HK2 - Năm 1", "HK1 - Năm 2"]
    )

    if hoc_ky == "HK1 - Năm 1":
        diem = "N1_HK1_DHL"
        rl = "N1_HK1_RL"
    elif hoc_ky == "HK2 - Năm 1":
        diem = "N1_HK2_DHL"
        rl = "N1_HK2_RL"
    else:
        diem = "N2_HK1_DHL"
        rl = "N2_HK1_RL"

    # ================== XỬ LÝ ==================
    df["Học lực"] = df[diem].apply(xeploai_hl)
    df["Rèn luyện"] = df[rl].apply(xeploai_rl)

    df["Danh hiệu"] = df.apply(
        lambda x: danh_hieu(x["Học lực"], x["Rèn luyện"]),
        axis=1
    )

    # ================== KMEANS ==================
    st.subheader("⚙️ Phân cụm sinh viên")

    k = st.slider("Số nhóm (K)", 2, 10, 3)

    X = df[[diem, rl]]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    kmeans = KMeans(n_clusters=k, random_state=0, n_init=10)
    df['Nhóm'] = kmeans.fit_predict(X_scaled)

    # ================== AI PHÂN TÍCH ==================
    df["AI đánh giá"] = df.apply(
        lambda x: ai_danh_gia(x[diem], x[rl]),
        axis=1
    )

    # ================== FILTER ==================
    st.subheader("🔎 Bộ lọc")

    col1, col2, col3 = st.columns(3)

    with col1:
        stt_input = st.text_input("STT (vd: 1 hoặc 1,2,5)")

    with col2:
        danh_hieu_filter = st.selectbox(
            "Danh hiệu",
            ["Tất cả"] + sorted(df["Danh hiệu"].unique())
        )

    with col3:
        min_diem, max_diem = st.slider(
            "Khoảng điểm học lực",
            0.0, 10.0, (0.0, 10.0)
        )

    # ================== ÁP DỤNG FILTER ==================
    df_filter = df.copy()

    if stt_input:
        try:
            ds = [int(x.strip()) for x in stt_input.split(",")]
            df_filter = df_filter[df_filter["STT"].isin(ds)]
        except:
            st.warning("⚠️ Nhập STT dạng: 1 hoặc 1,2,3")

    if danh_hieu_filter != "Tất cả":
        df_filter = df_filter[df_filter["Danh hiệu"] == danh_hieu_filter]

    df_filter = df_filter[
        (df_filter[diem] >= min_diem) &
        (df_filter[diem] <= max_diem)
    ]

    # ================== KPI ==================
    st.subheader("📊 Thống kê tổng quan")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("<h3 style='text-align: center;'>Tổng sinh viên</h3>", unsafe_allow_html=True)
        st.markdown(f"<h2 style='text-align: center;'>{len(df_filter)}</h2>", unsafe_allow_html=True)

    with col2:
        tb = round(df_filter[diem].mean(), 2) if not df_filter.empty else 0
        st.markdown("<h3 style='text-align: center;'>Điểm trung bình</h3>", unsafe_allow_html=True)
        st.markdown(f"<h2 style='text-align: center;'>{tb}</h2>", unsafe_allow_html=True)

    with col3:
        max_d = df_filter[diem].max() if not df_filter.empty else 0
        st.markdown("<h3 style='text-align: center;'>Điểm cao nhất</h3>", unsafe_allow_html=True)
        st.markdown(f"<h2 style='text-align: center;'>{max_d}</h2>", unsafe_allow_html=True)

    # ================== TABLE ==================
    st.subheader("📋 Danh sách sinh viên")

    hien_thi = df_filter[
        ["STT", diem, rl, "Học lực", "Rèn luyện", "Danh hiệu", "Nhóm", "AI đánh giá"]
    ]

    hien_thi.columns = [
        "STT", "Điểm học lực", "Điểm rèn luyện",
        "Học lực", "Rèn luyện",
        "Danh hiệu", "Nhóm", "AI đánh giá"
    ]

    st.dataframe(hien_thi, use_container_width=True)

    # ================== BIỂU ĐỒ ==================
    st.subheader("📊 Biểu đồ")

    if not df_filter.empty:
        col1, col2 = st.columns(2)

        tk = df_filter["Danh hiệu"].value_counts()

        with col1:
            fig, ax = plt.subplots()
            tk.plot(kind='bar', ax=ax)
            st.pyplot(fig)

        with col2:
            fig2, ax2 = plt.subplots()
            tk.plot(kind='pie', autopct='%1.1f%%', ax=ax2)
            st.pyplot(fig2)

        # ================== SCATTER ==================
        st.subheader("📍 Biểu đồ phân cụm")

        col_mid = st.columns([1,2,1])[1]

        with col_mid:
            fig3, ax3 = plt.subplots(figsize=(5,4))

            ax3.scatter(
                df_filter[diem],
                df_filter[rl],
                c=df_filter["Nhóm"]
            )

            ax3.set_xlabel("Điểm học lực")
            ax3.set_ylabel("Điểm rèn luyện")

            st.pyplot(fig3)

        # ================== AI NHÓM ==================
        st.subheader("🤖 Nhận xét theo nhóm")

        nhom_tb = df.groupby("Nhóm")[[diem, rl]].mean().reset_index()

        for _, row in nhom_tb.iterrows():
            st.markdown(f"""
            🔹 Nhóm {int(row['Nhóm'])}:
            - Điểm TB: {round(row[diem],2)}
            - RL TB: {round(row[rl],2)}
            - Nhận xét: {ai_danh_gia(row[diem], row[rl])}
            """)

    else:
        st.warning("⚠️ Không có dữ liệu")

    # ================== EXPORT ==================
    st.subheader("📁 Xuất dữ liệu")

    if st.button("Xuất file kết quả"):
        df.to_excel("ket_qua.xlsx", index=False)
        st.success("✔ Đã xuất file")