import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import sqlite3
from fuzzy_engine import (
    MAX_BUILDING_AREA,
    MAX_LAND_AREA,
    MIN_BUILDING_AREA,
    MIN_LAND_AREA,
    evaluasi_tsukamoto,
    rupiah,
    linear_naik,
    linear_turun,
)
from database import (init_db, save_house_prediction, fetch_houses, fetch_history,
                      fetch_rules, fetch_rule_definitions, dashboard_stats)

st.set_page_config(page_title="FuzzyHouse | Smart Property", page_icon="⌂", layout="wide", initial_sidebar_state="expanded")
init_db()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(135deg,#f5f8fc 0%,#eef3f8 100%); color:#172b4d;}
[data-testid="stSidebar"] {background:#101f35;}
[data-testid="stSidebar"] * {color:#e9f1fb !important;}
[data-testid="stSidebar"] [data-testid="stRadio"] label {padding:9px 12px;border-radius:9px;}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {background:#203653;}
.block-container {padding-top:1.5rem;padding-bottom:3rem;max-width:1400px;}
.hero {background:linear-gradient(120deg,#10233d 0%,#183d59 65%,#087e83 100%);padding:30px 34px;border-radius:20px;color:white;margin-bottom:22px;box-shadow:0 14px 35px rgba(19,48,77,.14);}
.hero h1 {font-family:Manrope,sans-serif;font-size:34px;font-weight:800;margin:0 0 7px;color:white;}
.hero p {font-size:14px;color:#d1e2ed;margin:0;}
.eyebrow {letter-spacing:2px;text-transform:uppercase;font-size:10px;font-weight:700;color:#80d7d0;margin-bottom:9px;}
.metric-card {background:white;border:1px solid #e4ebf2;border-radius:15px;padding:14px 12px;min-width:0;box-shadow:0 5px 18px rgba(27,54,83,.045);}
.metric-label {color:#718198;font-size:clamp(10px,1vw,12px);font-weight:600;margin-bottom:8px;white-space:nowrap;}
.metric-value {font-family:Manrope,sans-serif;color:#142b46;font-size:clamp(13px,1.3vw,25px);font-weight:800;white-space:nowrap;}
.metric-foot {color:#8291a5;font-size:11px;margin-top:5px;}
.panel {background:white;border:1px solid #e4ebf2;border-radius:16px;padding:20px 22px;margin:12px 0;box-shadow:0 5px 18px rgba(27,54,83,.035);}
.panel-title {font-family:Manrope,sans-serif;font-size:17px;font-weight:800;color:#18334f;margin-bottom:4px;}
.muted {color:#7b8ba0;font-size:12px;}
.result-price {font-family:Manrope,sans-serif;font-size:35px;font-weight:800;color:#087e83;}
.pill {display:inline-block;background:#e5f6f3;color:#087e83;padding:5px 10px;border-radius:30px;font-size:11px;font-weight:700;}
div.stButton>button {border-radius:10px;border:0;background:#087e83;color:white;font-weight:700;padding:.58rem 1.1rem;}
div.stButton>button:hover {background:#066b70;color:white;}
[data-testid="stFormSubmitButton"] button {background:#087e83;color:white;border-radius:10px;font-weight:700;border:0;}
hr {border-color:#e3eaf1;}
h1,h2,h3 {font-family:Manrope,sans-serif;color:#17334f;}
[data-testid="stDataFrame"] {border:1px solid #e5ebf1;border-radius:12px;overflow:hidden;}
</style>
""", unsafe_allow_html=True)


def hero(kicker, title, subtitle):
    st.markdown(f'<div class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def metric(label, value, foot):
    foot_html = f'<div class="metric-foot">{foot}</div>' if foot else ""
    st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div>{foot_html}</div>', unsafe_allow_html=True)


def section(title, desc=None):
    st.markdown(f'<div class="panel"><div class="panel-title">{title}</div><div class="muted">{desc or ""}</div></div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<div style='padding:12px 8px 22px'><div style='font-size:12px;letter-spacing:2px;color:#79d2ca;font-weight:700'>SMART PROPERTY SYSTEM</div><div style='font-family:Manrope;font-size:27px;font-weight:800;color:white;margin-top:4px'>⌂ FuzzyHouse</div><div style='font-size:11px;color:#9eb2c8;margin-top:4px'>Fuzzy decision support</div></div>", unsafe_allow_html=True)
    page = st.radio("NAVIGASI", ["Dashboard", "Prediksi Harga", "Data Rumah", "Fuzzy & Aturan", "Riwayat Prediksi", "Tentang Sistem"], label_visibility="collapsed")
    st.markdown("<div style='position:fixed;bottom:25px;font-size:10px;color:#8ca3ba'>PRAKTIKUM LOGIKA FUZZY<br>Modul 1 & 2 · Python + SQL</div>", unsafe_allow_html=True)

stats = dashboard_stats()
houses = fetch_houses()
history = fetch_history()

if page == "Dashboard":
    hero("FUZZYHOUSE", "Dashboard", "Data rumah dan prediksi harga.")
    c1,c2,c3,c4 = st.columns([1.05,1.05,1.05,1.45])
    with c1: metric("RUMAH", f"{stats['houses']}", "")
    with c2: metric("PREDIKSI", f"{stats['predictions']}", "")
    with c3: metric("ATURAN", f"{stats['rules']}", "")
    with c4: metric("RATA-RATA", rupiah(stats['avg_price']) if stats['avg_price'] else "—", "")
    st.markdown('<div class="panel"><div class="panel-title">Dataset rumah</div>',unsafe_allow_html=True)
    df = pd.DataFrame([dict(r) for r in houses])
    if not df.empty:
        show = df[["address","bedrooms","building_area","land_area","actual_price"]].copy()
        show["actual_price"] = show["actual_price"] / 1_000_000
        show.columns = ["Lokasi","Kamar","Bang. m²","Lahan m²","Harga (jt Rp)"]
        st.dataframe(
            show,
            use_container_width=True,
            hide_index=True,
            height=min(440, max(220, 38 + 36 * len(show))),
            column_config={
                "Lokasi": st.column_config.TextColumn("Lokasi", width=150),
                "Kamar": st.column_config.NumberColumn("Kamar", format="%d", width=50),
                "Bang. m²": st.column_config.NumberColumn("Bang. m²", format="%.0f", width=75),
                "Lahan m²": st.column_config.NumberColumn("Lahan m²", format="%.0f", width=70),
                "Harga (jt Rp)": st.column_config.NumberColumn("Harga (jt Rp)", format="%.1f", width=85),
            },
        )
    else:
        st.info("Belum ada data rumah.")
    st.markdown('</div>',unsafe_allow_html=True)

elif page == "Prediksi Harga":
    hero("FUZZY TSUKAMOTO ENGINE", "Prediksi harga rumah", "Masukkan karakteristik properti. Sistem menghitung derajat keanggotaan, aturan aktif, nilai z, dan harga akhir.")
    left,right = st.columns([.9,1.1], gap="large")
    with left:
        st.markdown('<div class="panel"><div class="panel-title">Input karakteristik rumah</div><div class="muted">Bangunan 30–300 m², lahan 30–1.000 m². Luas bangunan tidak boleh melebihi luas lahan; kurva fuzzy tetap mengikuti parameter jurnal.</div>',unsafe_allow_html=True)
        with st.form("prediction_form"):
            address = st.text_input("Alamat / nama lokasi", placeholder="Contoh: Mataram, NTB")
            bedrooms = st.number_input("Jumlah kamar", min_value=1, max_value=7, value=3, step=1)
            building = st.number_input(
                "Luas bangunan (m²)",
                min_value=float(MIN_BUILDING_AREA),
                max_value=float(MAX_BUILDING_AREA),
                value=60.0,
                step=1.0,
            )
            land = st.number_input(
                "Luas lahan (m²)",
                min_value=float(MIN_LAND_AREA),
                max_value=float(MAX_LAND_AREA),
                value=86.0,
                step=1.0,
                help="Harus sama dengan atau lebih besar daripada luas bangunan.",
            )
            actual = st.number_input("Harga aktual (opsional, Rp)", min_value=0, value=0, step=5_000_000, help="Isi jika harga sebenarnya diketahui untuk evaluasi error/MAE.")
            submitted = st.form_submit_button("Hitung estimasi harga", use_container_width=True)
        st.markdown('</div>',unsafe_allow_html=True)
    with right:
        if submitted:
            try:
                result = evaluasi_tsukamoto(
                    int(bedrooms), float(building), float(land), fetch_rule_definitions()
                )
                save_house_prediction(
                    address.strip() or "Lokasi tidak dicantumkan",
                    int(bedrooms),
                    float(building),
                    float(land),
                    float(actual) if actual > 0 else None,
                    result,
                )
                st.session_state["last_result"] = result
                st.session_state["last_inputs"] = {"address":address,"bedrooms":bedrooms,"building":building,"land":land,"actual":actual}
                st.success("Perhitungan berhasil. Data rumah dan hasil prediksi telah disimpan ke database SQL.")
            except (ValueError, sqlite3.Error) as e:
                st.error(str(e))
        result = st.session_state.get("last_result")
        if result:
            inputs=st.session_state["last_inputs"]
            st.markdown('<div class="panel"><div class="panel-title">Hasil estimasi FuzzyHouse</div><div class="muted">Output crisp dari rata-rata terbobot Tsukamoto</div>',unsafe_allow_html=True)
            st.markdown(f'<div class="result-price">{rupiah(result["harga_prediksi"])}</div><span class="pill">Estimasi harga rumah</span>',unsafe_allow_html=True)
            a,b,c=st.columns(3)
            with a: metric("ATURAN AKTIF",str(result["rules_aktif"]),"Dari 18 aturan")
            with b: metric("TOTAL ALPHA",f'{result["total_alpha"]:.3f}',"Σ α-predikat")
            with c: metric("METODE","Tsukamoto","Weighted average")
            st.markdown("**Karakteristik input**")
            st.write(f"{inputs['address'] or 'Lokasi tidak dicantumkan'} · {inputs['bedrooms']} kamar · bangunan {inputs['building']:.0f} m² · lahan {inputs['land']:.0f} m²")
            if inputs['actual']>0:
                err=abs(float(inputs['actual'])-result['harga_prediksi'])
                st.write(f"Selisih absolut dari harga aktual: **{rupiah(err)}**")
            st.markdown('</div>',unsafe_allow_html=True)
            st.markdown('<div class="panel"><div class="panel-title">Derajat keanggotaan input</div><div class="muted">Hasil fuzzifikasi untuk masing-masing variabel</div>',unsafe_allow_html=True)
            rows=[]
            for var,labels in result['derajat'].items():
                for label,val in labels.items(): rows.append({"Variabel":var.title(),"Himpunan":label.title(),"Derajat μ":round(val,4)})
            st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
            st.markdown('</div>',unsafe_allow_html=True)
            st.markdown('<div class="panel"><div class="panel-title">Rincian aturan yang terpicu</div><div class="muted">α = MIN(μ kamar, μ bangunan, μ lahan)</div>',unsafe_allow_html=True)
            active=[r for r in result['rules'] if r['aktif']]
            r_df=pd.DataFrame([{"Rule":r['rule'],"Kamar":r['kamar'].title(),"Bangunan":r['bangunan'].title(),"Lahan":r['lahan'].title(),"Harga":r['output'].title(),"α-predikat":round(r['alpha'],4),"z (Rp)":round(r['z'])} for r in active])
            st.dataframe(r_df,hide_index=True,use_container_width=True)
            st.markdown('</div>',unsafe_allow_html=True)
        else:
            st.markdown('<div class="panel" style="min-height:250px;display:flex;flex-direction:column;justify-content:center;text-align:center"><div style="font-size:44px;color:#9bb8c5">⌂</div><div class="panel-title">Hasil prediksi akan tampil di sini</div><div class="muted">Lengkapi form di sebelah kiri, lalu tekan tombol hitung.</div></div>',unsafe_allow_html=True)

elif page == "Data Rumah":
    hero("PROPERTY DATASET / SQL STORAGE", "Kelola data rumah", "Data awal dari jurnal sudah dimasukkan. Tambahkan data baru melalui halaman prediksi; semua data tersimpan pada database SQLite.")
    df=pd.DataFrame([dict(r) for r in houses])
    if not df.empty:
        view=df[["id","address","bedrooms","building_area","land_area","actual_price","source","created_at"]].copy()
        view.columns=["ID","Alamat","Kamar","Bangunan m²","Lahan m²","Harga aktual Rp","Sumber","Waktu input"]
        st.dataframe(view,use_container_width=True,hide_index=True)
        csv=df.to_csv(index=False).encode("utf-8")
        st.download_button("Unduh dataset CSV",csv,"dataset_rumah_fuzzyhouse.csv","text/csv")
    st.markdown('<div class="panel"><div class="panel-title">Informasi penyimpanan</div><div class="muted">Database lokal: fuzzyhouse.db · Tabel: houses, predictions, fuzzy_rules, membership_parameters.</div></div>',unsafe_allow_html=True)

elif page == "Fuzzy & Aturan":
    hero("FUZZY KNOWLEDGE BASE", "Fungsi keanggotaan & rule base", "Lihat himpunan fuzzy, domain, dan 18 aturan IF–THEN yang digunakan mesin inferensi.")
    st.markdown('<div class="panel"><div class="panel-title">Himpunan fuzzy variabel input</div><div class="muted">Bentuk kurva mengikuti pembacaan grafik pada jurnal: jumlah kamar (hlm. 64), bangunan (hlm. 64), lahan (hlm. 65). Input bangunan dibatasi 30–300 m² dan lahan 30–1.000 m²; kategori “luas” tetap bernilai penuh mulai 80 m².</div>',unsafe_allow_html=True)
    tabs=st.tabs(["Jumlah kamar","Luas bangunan","Luas lahan","Harga output"])
    x=np.linspace(1,7,300)
    with tabs[0]:
        fig=go.Figure(); fig.add_trace(go.Scatter(x=x,y=[linear_turun(v,2,5) for v in x],name="Sedikit",line=dict(width=3,color="#0b8790"))); fig.add_trace(go.Scatter(x=x,y=[linear_naik(v,2,5) for v in x],name="Banyak",line=dict(width=3,color="#e29b50"))); fig.update_layout(xaxis_title="Jumlah kamar",yaxis_title="Derajat keanggotaan",yaxis_range=[0,1.05],template="plotly_white",height=330,margin=dict(l=10,r=10,t=20,b=10)); st.plotly_chart(fig,use_container_width=True)
    for tab,varname,domain in [(tabs[1],"bangunan",(MIN_BUILDING_AREA,MAX_BUILDING_AREA)),(tabs[2],"lahan",(MIN_LAND_AREA,MAX_LAND_AREA))]:
        with tab:
            xx=np.unique(np.concatenate((np.linspace(*domain,400),np.array([50,60,70,80])))); fig=go.Figure()
            for label,color,fn in [("Sempit","#0b8790",lambda v:linear_turun(v,50,60)),("Sedang","#e29b50",lambda v:min(linear_naik(v,50,60),linear_turun(v,70,80))),("Luas","#6478b8",lambda v:linear_naik(v,70,80))]:
                fig.add_trace(go.Scatter(x=xx,y=[fn(v) for v in xx],name=label,line=dict(width=3,color=color)))
            fig.update_layout(xaxis_title="Luas (m²)",yaxis_title="Derajat keanggotaan",yaxis_range=[0,1.05],template="plotly_white",height=330,margin=dict(l=10,r=10,t=20,b=10)); st.plotly_chart(fig,use_container_width=True)
    with tabs[3]:
        zz=np.linspace(400,500,300)
        fig=go.Figure(); fig.add_trace(go.Scatter(x=zz,y=[linear_turun(v,400,500) for v in zz],name="Murah · monoton turun",line=dict(width=3,color="#0b8790"))); fig.add_trace(go.Scatter(x=zz,y=[linear_naik(v,400,500) for v in zz],name="Mahal · monoton naik",line=dict(width=3,color="#e29b50"))); fig.update_layout(xaxis_title="Harga (juta rupiah)",yaxis_title="Derajat keanggotaan",yaxis_range=[0,1.05],template="plotly_white",height=330,margin=dict(l=10,r=10,t=20,b=10)); st.plotly_chart(fig,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)
    st.markdown('<div class="panel"><div class="panel-title">18 aturan IF–THEN</div><div class="muted">Operator AND menggunakan MIN. Konsekuen harga mengikuti rule jurnal.</div>',unsafe_allow_html=True)
    rules=pd.DataFrame([dict(r) for r in fetch_rules()]); rules.columns=["Kode","Jumlah kamar","Luas bangunan","Luas lahan","Konsekuen harga"]
    st.dataframe(rules,use_container_width=True,hide_index=True)
    st.markdown('</div>',unsafe_allow_html=True)
    st.markdown('<div class="panel"><div class="panel-title">Rumus inti Tsukamoto</div><div style="font-size:14px;line-height:2;color:#29445e"><b>Firing strength:</b> αᵢ = min(μ kamar, μ bangunan, μ lahan)<br><b>Konsekuen murah:</b> zᵢ = 500.000.000 − αᵢ × 100.000.000<br><b>Konsekuen mahal:</b> zᵢ = 400.000.000 + αᵢ × 100.000.000<br><b>Defuzzifikasi:</b> Z = Σ(αᵢ × zᵢ) / Σαᵢ</div><div class="muted">Semesta harga Rp400–500 juta digunakan untuk konsekuen monoton, sesuai implementasi Modul 2 dan jurnal.</div></div>',unsafe_allow_html=True)

elif page == "Riwayat Prediksi":
    hero("PREDICTION LOG", "Riwayat hasil prediksi", "Setiap perhitungan yang berhasil akan direkam ke tabel predictions dan terhubung dengan data rumah.")
    if history:
        df=pd.DataFrame([dict(r) for r in history])
        show=df[["id","address","bedrooms","building_area","land_area","predicted_price","active_rules","total_alpha","created_at"]].copy()
        show.columns=["ID","Alamat","Kamar","Bangunan m²","Lahan m²","Prediksi harga Rp","Aturan aktif","Total alpha","Waktu"]
        st.dataframe(show,use_container_width=True,hide_index=True)
        st.download_button("Unduh riwayat CSV",df.to_csv(index=False).encode("utf-8"),"riwayat_prediksi_fuzzyhouse.csv","text/csv")
    else:
        st.info("Belum ada prediksi tersimpan. Jalankan perhitungan melalui menu Prediksi Harga.")

else:
    hero("SYSTEM DOCUMENTATION", "Tentang FuzzyHouse", "Aplikasi praktikum untuk mengintegrasikan pemodelan himpunan fuzzy dan sistem keputusan berbasis aturan.")
    st.markdown('<div class="panel"><div class="panel-title">Dasar akademik</div><p class="muted">Modul 1 digunakan sebagai dasar variabel linguistik, himpunan fuzzy, fungsi keanggotaan, dan fuzzifikasi. Modul 2 digunakan untuk penyusunan rule base, inferensi, serta defuzzifikasi.</p><p style="font-size:14px;color:#29445e"><b>Metode:</b> Fuzzy Tsukamoto<br><b>Input:</b> jumlah kamar, luas bangunan, luas lahan<br><b>Output:</b> estimasi harga rumah<br><b>Inferensi:</b> operator AND dengan MIN<br><b>Defuzzifikasi:</b> weighted average<br><b>Penyimpanan:</b> SQLite (SQL)</p></div>',unsafe_allow_html=True)
    st.markdown('<div class="panel"><div class="panel-title">Sumber data dan batasan</div><p class="muted">Dataset awal berisi lima rumah pada Tabel 1 jurnal: Soreang, Bandung, Pasir Impun, Ujung Berung, dan Baleendah. Jurnal menyebut data tersebut dipilih dari 900 data hasil scraping.</p><p class="muted">Parameter input dibaca dari grafik fungsi keanggotaan jurnal. Modul 2 menyatakan sebagian parameter merupakan pembacaan visual/pendekatan, sehingga hasil aplikasi dapat sedikit berbeda dari hasil tabel artikel. Harga keluaran Rp400–500 juta adalah domain konsekuen yang dipakai dalam perhitungan Tsukamoto, bukan jaminan harga pasar saat ini.</p></div>',unsafe_allow_html=True)
    st.markdown('<div class="panel"><div class="panel-title">Referensi</div><p style="font-size:13px;color:#29445e">Widiyantoro, P., Febriyanti, R. D., & Muhamad, C. G. (2024). Penerapan Metode Fuzzy Tsukamoto untuk Penentuan Harga Rumah di Kota Bandung. <i>Jurnal Ilmiah Informatika Komputer, 29</i>(1), 60–72. https://doi.org/10.35760/ik.2024.v29i1.10598</p><p class="muted">Laporan Praktikum Logika Fuzzy Modul 1 dan Modul 2, Imam Zulfikar Rahman (2026).</p></div>',unsafe_allow_html=True)

st.markdown("<div style='text-align:center;color:#91a0b2;font-size:10px;padding:22px 0 5px'>FUZZYHOUSE · PYTHON + SQL · LOGIKA FUZZY TSUKAMOTO</div>",unsafe_allow_html=True)
