import streamlit as st
import pandas as pd
import numpy as np
import joblib
import sqlite3
import hashlib
import io

st.set_page_config(
    page_title="SPK Dropout Mahasiswa",
    layout="wide"
)

st.markdown("""
<style>
    .judul {
        background: linear-gradient(135deg, #1e3a8a, #1e40af);
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .judul h1 { color: #facc15; font-size: 2rem; margin: 0; font-weight: 800; }
    .judul p  { color: #e0e7ff; font-size: 1.1rem; margin: .5rem 0 0; opacity: 0.9; }

    .section-label {
        font-weight: 700;
        font-size: 1.1rem;
        color: #1e293b;
        border-left: 5px solid #3b82f6;
        padding-left: 0.7rem;
        margin: 1.5rem 0 1rem;
    }

    .kartu-hasil {
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        margin-top: 1.5rem;
        animation: fadeIn 0.5s ease-in;
    }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
    
    .dropout  { background: #fee2e2; border: 2px solid #ef4444; }
    .graduate { background: #dcfce7; border: 2px solid #22c55e; }
    .enrolled { background: #fef9c3; border: 2px solid #eab308; }
    
    .dropout h2 { color: #b91c1c; margin: 0; }
    .graduate h2 { color: #15803d; margin: 0; }
    .enrolled h2 { color: #a16207; margin: 0; }

    /* Probabilitas Bar */
    .prob-container { margin-top: 1.5rem; background: #f8fafc; padding: 1.2rem; border-radius: 12px; }
    .prob-label { display: flex; justify-content: space-between; font-size: 0.9rem; font-weight: 600; color: #475569; margin-bottom: 4px; }
    .prob-bar-bg { background: #e2e8f0; border-radius: 10px; height: 14px; overflow: hidden; margin-bottom: 12px; }
    .prob-bar-fill { height: 100%; transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1); }

    div[data-testid="stForm"] {
        background: #ffffff;
        border-radius: 16px;
        padding: 2rem;
        border: 1px solid #e2e8f0;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
    }
    
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)')
    c.execute('SELECT * FROM users WHERE username="adminspk"')
    if not c.fetchone():
        hashed_pw = hashlib.sha256("adminspk123".encode()).hexdigest()
        c.execute('INSERT INTO users (username, password) VALUES (?, ?)', ("adminspk", hashed_pw))
    conn.commit()
    conn.close()

def login_user(username, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    c.execute('SELECT * FROM users WHERE username=? AND password=?', (username, hashed_pw))
    data = c.fetchone()
    conn.close()
    return data

init_db()

@st.cache_resource(show_spinner=False)
def load_artifacts():
    pipeline = joblib.load("svm_pipeline.pkl")
    le       = joblib.load("label_encoder.pkl")
    features = joblib.load("selected_features.pkl")
    return pipeline, le, features

try:
    pipeline, le, FEATURES = load_artifacts()
    MODEL_OK = True
except Exception as e:
    MODEL_OK = False
    ERR_MSG  = str(e)

COURSE_OPTIONS = [33, 171, 8014, 9003, 9070, 9085, 9119, 9130, 9147, 9238, 9254, 9500, 9556, 9670, 9773, 9853, 9991]
MOTHER_OCC_OPTIONS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 90, 99, 123, 125, 132, 134, 141, 143, 144, 151, 152, 153, 171, 175, 191, 192, 193, 194]
NATION_OPTIONS = [1, 2, 6, 11, 13, 14, 17, 21, 22, 24, 25, 26, 41, 62, 100, 101, 103, 105, 109]

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if not st.session_state["logged_in"]:
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col2:
        st.markdown("""
        <div style='text-align: center; margin-bottom: 1.5rem;'>
            <h1 style='color: #1e3a8a; font-weight: 800; font-size: 2.2rem; margin-bottom: 0.2rem;'>Portal Sistem</h1>
            <p style='color: #64748b; font-size: 1rem; margin-top: 0;'>Deteksi Dini Mahasiswa Berisiko Dropout</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("form_login"): 
            st.markdown("<p style='font-weight: 600; color: #334155; margin-bottom: 10px;'>Silakan masuk ke akun Anda</p>", unsafe_allow_html=True)
            
            username = st.text_input("Username", placeholder="Masukkan username admin...")
            password = st.text_input("Password", type="password", placeholder="Masukkan kata sandi...")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            btn_login = st.form_submit_button(
                "Masuk Sistem", 
                use_container_width=True, 
                type="primary", 
                icon=":material/login:"
            )
            
            if btn_login:
                if login_user(username, password):
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = username
                    st.rerun()
                else:
                    st.error("❌ Kredensial tidak valid. Silakan periksa kembali Username atau Password Anda.")

else:
    with st.sidebar:
        st.markdown(f"### Halo, {st.session_state['username'].capitalize()}!")
        st.markdown("---")
        if st.button("Logout", use_container_width=True, icon=":material/logout:"): # Menambahkan ikon logout
            st.session_state["logged_in"] = False
            st.session_state.pop("username", None)
            st.rerun()

    st.markdown("""
    <div class="judul">
        <h1>Sistem Pendukung Keputusan</h1>
        <p>Analisis Prediksi Kelulusan Mahasiswa</p>
    </div>
    """, unsafe_allow_html=True)

    if not MODEL_OK:
        st.error(f"❌ File model tidak ditemukan: {ERR_MSG}")
        st.stop()

    tab_manual, tab_csv = st.tabs(["Input Prediksi Manual", "Upload File CSV"])

    with tab_manual:
        with st.form("form_prediksi"):
            col1, col2 = st.columns(2, gap="large")

            with col1:
                st.markdown('<div class="section-label">Capaian Akademik Sem 1</div>', unsafe_allow_html=True)
                cu1_approved = st.number_input("SKS Lulus Sem 1", min_value=0, max_value=26, value=5)
                cu1_enrolled = st.number_input("SKS Diambil Sem 1", min_value=0, max_value=26, value=6)
                cu1_credited = st.number_input("SKS Diakui Sem 1", min_value=0, max_value=20, value=0)
                cu1_grade    = st.number_input("IP Semester 1", min_value=0.0, max_value=18.9, value=12.0, step=0.1)

                st.markdown('<div class="section-label">Capaian Akademik Sem 2</div>', unsafe_allow_html=True)
                cu2_approved = st.number_input("SKS Lulus Sem 2", min_value=0, max_value=20, value=5)
                cu2_enrolled = st.number_input("SKS Diambil Sem 2", min_value=0, max_value=23, value=6)
                cu2_credited = st.number_input("SKS Diakui Sem 2", min_value=0, max_value=19, value=0)
                cu2_grade    = st.number_input("IP Semester 2", min_value=0.0, max_value=18.6, value=12.0, step=0.1)

            with col2:
                st.markdown('<div class="section-label">Finansial & Beasiswa</div>', unsafe_allow_html=True)
                tuition = st.selectbox("SPP Terkini Lunas?", ["Ya", "Tidak"])
                debtor  = st.selectbox("Memiliki Hutang SPP?", ["Tidak", "Ya"])
                scholar = st.selectbox("Penerima Beasiswa?", ["Tidak", "Ya"])

                st.markdown('<div class="section-label">Profil & Demografi</div>', unsafe_allow_html=True)
                course      = st.selectbox("Kode Program Studi", options=COURSE_OPTIONS, index=COURSE_OPTIONS.index(9773))
                mother_occ  = st.selectbox("Kode Pekerjaan Ibu", options=MOTHER_OCC_OPTIONS, index=MOTHER_OCC_OPTIONS.index(5))
                nation      = st.selectbox("Kode Nasionalitas", options=NATION_OPTIONS, index=NATION_OPTIONS.index(1))
                internat    = st.selectbox("Mahasiswa Internasional?", ["Tidak", "Ya"])

            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button("Hitung Prediksi", use_container_width=True)

        if submitted:
            input_dict = {
                "Curricular units 2nd sem (approved)": cu2_approved,
                "Curricular units 1st sem (approved)": cu1_approved,
                "Curricular units 2nd sem (enrolled)": cu2_enrolled,
                "Tuition fees up to date"            : 1 if tuition  == "Ya" else 0,
                "Curricular units 1st sem (credited)": cu1_credited,
                "International"                      : 1 if internat == "Ya" else 0,
                "Curricular units 1st sem (enrolled)": cu1_enrolled,
                "Curricular units 2nd sem (grade)"   : cu2_grade,
                "Debtor"                             : 1 if debtor   == "Ya" else 0,
                "Nacionality"                        : nation,
                "Curricular units 2nd sem (credited)": cu2_credited,
                "Curricular units 1st sem (grade)"   : cu1_grade,
                "Mother's occupation"                : mother_occ,
                "Course"                             : course,
                "Scholarship holder"                 : 1 if scholar  == "Ya" else 0,
            }

            df_in = pd.DataFrame([input_dict])[FEATURES]
            probas  = pipeline.predict_proba(df_in)[0]
            classes = list(le.classes_)
            
            max_prob_index = np.argmax(probas)
            pred_label     = classes[max_prob_index]

            st.markdown('<div class="section-label">Hasil Analisis Sistem</div>', unsafe_allow_html=True)

            if pred_label == "Dropout":
                tema_kelas, ikon, pesan = "dropout", "⚠️", "Mahasiswa terdeteksi berisiko Dropout."
            elif pred_label == "Graduate":
                tema_kelas, ikon, pesan = "graduate", "✅", "Mahasiswa diprediksi berpeluang Lulus."
            else:
                tema_kelas, ikon, pesan = "enrolled", "⏳", "Mahasiswa aktif, butuh pantauan."

            st.markdown(f"""
            <div class="kartu-hasil {tema_kelas}">
                <div style="font-size:3rem; margin-bottom:1rem;">{ikon}</div>
                <h2>{pred_label.upper()}</h2>
                <p>{pesan}</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown('<div class="prob-container">', unsafe_allow_html=True)
            for cls, prob in zip(classes, probas):
                pct = round(prob * 100, 1)
                color = "#ef4444" if cls == "Dropout" else "#22c55e" if cls == "Graduate" else "#eab308"
                st.markdown(f"""
                <div class="prob-label"><span>{cls}</span><span>{pct}%</span></div>
                <div class="prob-bar-bg"><div class="prob-bar-fill" style="width: {pct}%; background-color: {color};"></div></div>
                """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    with tab_csv:
        st.markdown('<div class="section-label">Upload File Dataset (CSV)</div>', unsafe_allow_html=True)
        st.info("Pastikan file CSV Anda memiliki pemisah kolom berupa titik koma (;) atau koma (,) dan memiliki nama-nama kolom fitur yang sama dengan model.")
        
        uploaded_file = st.file_uploader("Pilih file CSV", type=['csv'])

        if uploaded_file is not None:
            try:
                try:
                    df_upload = pd.read_csv(uploaded_file, sep=';')
                    if len(df_upload.columns) == 1:
                        uploaded_file.seek(0)
                        df_upload = pd.read_csv(uploaded_file, sep=',')
                except Exception:
                    uploaded_file.seek(0)
                    df_upload = pd.read_csv(uploaded_file, sep=',')

                missing_features = [f for f in FEATURES if f not in df_upload.columns]
                
                if missing_features:
                    st.error("❌ Gagal memproses! File CSV Anda kehilangan kolom berikut:")
                    st.write(missing_features)
                else:
                    st.success("✅ File berhasil dimuat! Sedang memproses prediksi...")
                    
                    df_batch = df_upload[FEATURES].copy()
                    
                    probas_batch = pipeline.predict_proba(df_batch)
                    
                    max_indices = np.argmax(probas_batch, axis=1)
                    predictions = le.inverse_transform(max_indices)
                    
                    df_result = df_upload.copy()
                    df_result.insert(0, "PREDIKSI_SISTEM", predictions)
                    
                    idx_dropout = list(le.classes_).index("Dropout") if "Dropout" in le.classes_ else -1
                    if idx_dropout != -1:
                        df_result.insert(1, "PROBABILITAS_DROPOUT (%)", np.round(probas_batch[:, idx_dropout] * 100, 1))

                    col1, col2, col3 = st.columns(3)
                    total_mhs = len(df_result)
                    count_dropout = (df_result["PREDIKSI_SISTEM"] == "Dropout").sum()
                    count_graduate = (df_result["PREDIKSI_SISTEM"] == "Graduate").sum()
                    count_enrolled = total_mhs - count_dropout - count_graduate

                    col1.metric("👥 Total Mahasiswa Dievaluasi", total_mhs)
                    col2.metric("🔴 Terdeteksi Risiko Dropout", count_dropout)
                    col3.metric("✅ Prediksi Aman / Lulus", count_graduate)

                    st.markdown('<div class="section-label">Detail Hasil Prediksi</div>', unsafe_allow_html=True)
                    st.dataframe(df_result, use_container_width=True)

                    csv_export = df_result.to_csv(index=False, sep=";").encode('utf-8')
                    st.download_button(
                        label="Download Hasil Prediksi (CSV)",
                        data=csv_export,
                        file_name="hasil_prediksi_massal.csv",
                        mime="text/csv",
                        icon=":material/download:"
                    )

            except Exception as e:
                st.error(f"❌ Terjadi kesalahan saat membaca file: {e}")