import streamlit as st
import pandas as pd
import plotly.express as px

# Konfigurasi Halaman
st.set_page_config(
    page_title="Dashboard Kuesioner Mahasiswa",
    page_icon="📊",
    layout="wide"
)

# Fungsi untuk memuat dan membersihkan data
@st.cache_data
def load_data(file_path):
    try:
        # Load CSV
        df = pd.read_csv(file_path)
        
        # CLEANING DATA
        # 1. Menghapus baris yang kosong semua (pemisah antara data utama dan tabel rekap di bawah)
        df = df.dropna(how='all')
        
        # 2. Membuang bagian agregasi di bawah file dengan memastikan kolom 'NIM' terisi 
        # dan bukan berisi string dari tabel agregasi (seperti 'Kategori' atau 'Universitas')
        df = df[df['NIM'].notna()]
        df = df[~df['NIM'].astype(str).str.contains('Universitas|Kategori|Polinema|Uinsa|ITS', case=False, na=False)]
        
        # 3. Menghapus kolom 'Unnamed' jika tidak ada isinya
        cols_to_drop = [col for col in df.columns if 'Unnamed' in col]
        df = df.drop(columns=cols_to_drop)
        
        return df
    except Exception as e:
        st.error(f"Terjadi kesalahan saat memuat data: {e}")
        return pd.DataFrame()

# Memuat data
DATA_URL = "Kuesioner_Mahasiswa_Clean.csv"
df = load_data(DATA_URL)

# --- TAMPILAN UTAMA ---
st.title("📊 Dashboard Hasil Kuesioner Mahasiswa")
st.markdown("Aplikasi ini menampilkan ringkasan dan visualisasi dari data kuesioner mahasiswa.")

if df.empty:
    st.warning("Data kosong atau tidak ditemukan. Pastikan file CSV berada di folder yang sama.")
else:
    # --- METRIK KPI ---
    st.subheader("Ringkasan Data")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="Total Responden", value=len(df))
    
    with col2:
        # Mencari kolom program studi secara dinamis (berdasarkan nama yang mirip)
        prodi_col = [col for col in df.columns if 'Program Studi' in col]
        if prodi_col:
            st.metric(label="Total Program Studi", value=df[prodi_col[0]].nunique())
            
    with col3:
        # Mencari kolom kehadiran
        hadir_col = [col for col in df.columns if 'hari ke berapa' in col.lower() or 'hadir' in col.lower()]
        if hadir_col:
             st.metric(label="Opsi Hari Kehadiran", value=df[hadir_col[0]].nunique())

    st.divider()

    # --- VISUALISASI DATA ---
    st.subheader("Visualisasi Interaktif")
    
    # Sidebar untuk kontrol pengguna
    st.sidebar.header("Pengaturan Visualisasi")
    st.sidebar.write("Pilih kolom untuk dianalisis:")
    
    # Hanya mengambil kolom yang tipenya object/kategorikal untuk visualisasi Bar/Pie
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    # Filter kolom panjang yang mungkin berupa komentar bebas (misal kolom 'Batasan makanan' atau masukan)
    # agar tidak dimasukkan ke dalam pilihan chart kategori
    valid_chart_cols = [col for col in categorical_cols if df[col].nunique() < 20]
    
    if valid_chart_cols:
        selected_col = st.sidebar.selectbox("Pilih Kolom:", valid_chart_cols)
        
        # Membuat visualisasi berdasarkan kolom yang dipilih
        chart_data = df[selected_col].value_counts().reset_index()
        chart_data.columns = [selected_col, 'Jumlah']
        
        tab1, tab2 = st.tabs(["📊 Bar Chart", "🍩 Pie Chart"])
        
        with tab1:
            fig_bar = px.bar(chart_data, x=selected_col, y='Jumlah', text='Jumlah', 
                             title=f"Distribusi Berdasarkan {selected_col}",
                             color=selected_col,
                             color_discrete_sequence=px.colors.qualitative.Pastel)
            fig_bar.update_traces(textposition='outside')
            st.plotly_chart(fig_bar, use_container_width=True)
            
        with tab2:
            fig_pie = px.pie(chart_data, names=selected_col, values='Jumlah', 
                             title=f"Proporsi {selected_col}",
                             hole=0.4,
                             color_discrete_sequence=px.colors.qualitative.Pastel)
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("Tidak ada kolom kategorikal yang cocok untuk divisualisasikan.")

    st.divider()

    # --- TABEL DATA RAW ---
    st.subheader("Data Lengkap (Tabel)")
    st.dataframe(df, use_container_width=True)