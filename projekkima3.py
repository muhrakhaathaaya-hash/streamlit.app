import re
import streamlit as st


# ================= DATABASE FASA & TITIK LELEH/DIDIH (°C) =================
DATA_ZAT = {
    # Gas umum
    "H2": ("g", -259.2, -252.9),
    "N2": ("g", -210.0, -195.8),
    "O2": ("g", -218.8, -183.0),
    "F2": ("g", -219.7, -188.1),
    "Cl2": ("g", -101.5, -34.0),
    "NH3": ("g", -77.7, -33.3),
    "CO": ("g", -205.0, -191.5),
    "CO2": ("g", -78.5, -57.0),
    "SO2": ("g", -72.0, -10.0),
    "SO3": ("g", 16.9, 44.8),
    "NO": ("g", -163.6, -151.8),
    "NO2": ("g", -11.2, 21.2),
    "N2O4": ("g", -11.2, 21.2),
    "CH4": ("g", -182.5, -161.5),
    "C2H6": ("g", -182.8, -88.6),
    "C2H4": ("g", -169.2, -103.7),
    "C2H2": ("g", -80.8, -84.0),
    "H2S": ("g", -82.0, -60.0),
    "HCl": ("g", -114.2, -85.1),
    "HBr": ("g", -86.9, -66.8),
    "HI": ("g", -50.8, -35.4),

    # Cairan murni (25°C)
    "H2O": ("l", 0.0, 100.0),
    "Br2": ("l", -7.2, 58.8),
    "Hg": ("l", -38.8, 356.7),
    "C2H5OH": ("l", -114.1, 78.4),
    "CH3OH": ("l", -97.6, 64.7),
    "CCl4": ("l", -22.9, 76.7),

    # Padatan umum (25°C)
    "C": ("s", 3550.0, 4027.0),
    "S": ("s", 115.2, 444.6),
    "P": ("s", 44.1, 280.5),
    "I2": ("s", 113.7, 184.3),
    "Fe": ("s", 1538.0, 2862.0),
    "Cu": ("s", 1084.6, 2562.0),
    "Zn": ("s", 419.5, 907.0),
    "Mg": ("s", 650.0, 1091.0),
    "Al": ("s", 660.3, 2470.0),
    "Ag": ("s", 961.8, 2162.0),
    "Ca": ("s", 842.0, 1484.0),
    "Na": ("s", 97.8, 883.0),
    "CaCO3": ("s", 825.0, None),
    "CaO": ("s", 2572.0, 2850.0),
    "Ca(OH)2": ("s", 580.0, None),
    "Fe2O3": ("s", 1565.0, None),
    "Fe3O4": ("s", 1597.0, None),
    "AgCl": ("s", 455.0, 1547.0),
    "BaSO4": ("s", 1580.0, None),
    "NH4Cl": ("s", 338.0, None),
    "NaHCO3": ("s", 50.0, None),
    "Na2CO3": ("s", 851.0, None),
    "NaCl": ("s", 801.0, 1413.0),
    "KCl": ("s", 770.0, 1420.0),
}


def tentukan_fasa_otomatis(
    zat: str,
    fasa_tertulis: str | None = None,
    suhu_c: float | None = None,
    auto_suhu: bool = True,
) -> tuple[str, str]:
    bersih = zat.strip()

    if "+" in bersih or "-" in bersih:
        return "aq", f"ion ({bersih}) → aq"

    if bersih in DATA_ZAT:
        fasa_dasar, t_leleh, t_didih = DATA_ZAT[bersih]
        if auto_suhu and suhu_c is not None:
            if t_leleh is not None and suhu_c < t_leleh:
                return "s", f"suhu {suhu_c:g}°C < titik leleh {t_leleh:g}°C → s"
            if t_didih is not None and suhu_c >= t_didih:
                return "g", f"suhu {suhu_c:g}°C ≥ titik didih {t_didih:g}°C → g"
            if t_leleh is not None and t_didih is not None and t_leleh <= suhu_c < t_didih:
                return "l", f"suhu {suhu_c:g}°C di antara {t_leleh:g}°C dan {t_didih:g}°C → l"
        return fasa_dasar, f"standar {bersih} → {fasa_dasar}"

    if fasa_tertulis in ("g", "aq", "s", "l"):
        return fasa_tertulis, f"tertulis di persamaan ({fasa_tertulis})"

    return "g", "default gas → g"


def parse_sisi_reaksi(
    sisi_str: str, suhu_c: float | None = None, auto_suhu: bool = True
) -> list[dict]:
    komponen = []
    bagian_zat = [item.strip() for item in sisi_str.split("+") if item.strip()]
    if not bagian_zat:
        raise ValueError("Sisi reaksi tidak boleh kosong.")

    pola = re.compile(r"^(\d*)\s*([A-Za-z0-9_+-]+)(?:\s*\(([glsaq]+)\))?$")
    for item in bagian_zat:
        cocok = pola.match(item)
        if not cocok:
            raise ValueError(
                f"Format '{item}' salah. Contoh benar: N2 + 3H2 = 2NH3 atau CaCO3(s) = CaO(s) + CO2(g)"
            )
        koef_str, zat, fasa_tulis = cocok.groups()
        koef = int(koef_str) if koef_str else 1
        fasa_final, alasan = tentukan_fasa_otomatis(
            zat, fasa_tulis, suhu_c=suhu_c, auto_suhu=auto_suhu
        )
        komponen.append(
            {
                "koef": koef,
                "zat": zat,
                "fasa_tulis": fasa_tulis,
                "fasa": fasa_final,
                "alasan": alasan,
            }
        )
    return komponen


st.set_page_config(
    page_title="Simulator Kesetimbangan Kimia",
    page_icon="⚗️",
    layout="wide",
)

st.title("⚗️ Simulator Kesetimbangan Kimia")
st.caption("Auto-Fasa Zat, Perhitungan Kc & Kp, serta Simulasi Prinsip Le Chatelier")

st.subheader("1. Persamaan Reaksi, Entalpi & Suhu")
col_r1, col_r2, col_r3, col_r4 = st.columns([3.2, 1.2, 1.2, 1.4])

with col_r1:
    persamaan_input = st.text_input(
        "Persamaan Reaksi",
        value="N2 + 3H2 = 2NH3",
        help="Bisa tanpa fasa (otomatis terdeteksi) atau pakai (g)/(aq)/(s)/(l)",
    )
with col_r2:
    delta_h = st.number_input("ΔH (kJ)", value=-92.0, step=1.0)
with col_r3:
    suhu_c = st.number_input("Suhu (°C)", value=25.0, step=5.0)
with col_r4:
    st.write("")
    st.write("")
    auto_suhu = st.checkbox("Fasa ikut suhu", value=True)

st.info(
    "💡 **Auto-Fasa Aktif:** Fasa zat otomatis berubah saat rumus/persamaan atau suhu (°C) diubah "
    "(contoh `H2O`: `< 0°C` jadi `(s)`, `0–99°C` jadi `(l)`, `≥ 100°C` jadi `(g)`)."
)

if "=" not in persamaan_input:
    st.error("Persamaan reaksi harus dipisahkan dengan tanda '=' (contoh: N2 + 3H2 = 2NH3).")
    st.stop()

try:
    kiri, kanan = persamaan_input.split("=", 1)
    reaktan = parse_sisi_reaksi(kiri, suhu_c=suhu_c, auto_suhu=auto_suhu)
    produk = parse_sisi_reaksi(kanan, suhu_c=suhu_c, auto_suhu=auto_suhu)
except ValueError as err:
    st.error(str(err))
    st.stop()

kunci_konfig = (persamaan_input.strip(), suhu_c, auto_suhu)
if st.session_state.get("kunci_konfig") != kunci_konfig:
    st.session_state["kunci_konfig"] = kunci_konfig
    for key in list(st.session_state.keys()):
        if key.startswith("fasa_"):
            del st.session_state[key]

st.divider()

st.subheader("2. Data Keadaan Setimbang & Fasa Otomatis (Kc & Kp)")

col_v1, col_v2 = st.columns([1.5, 3.5])
with col_v1:
    volume = st.number_input("Volume Wadah (Liter) untuk Kc", min_value=0.01, value=2.0, step=0.5)
with col_v2:
    st.write("")
    st.write("")
    if st.button("🔄 Sinkronkan Ulang Semua Fasa Otomatis"):
        for key in list(st.session_state.keys()):
            if key.startswith("fasa_"):
                del st.session_state[key]
        st.rerun()

semua_zat = [("R", i, r) for i, r in enumerate(reaktan)] + [
    ("P", i, p) for i, p in enumerate(produk)
]

opsi_fasa = ["g", "aq", "s", "l"]
data_mol = {}
data_atm = {}

h1, h2, h3, h4, h5 = st.columns([2.0, 1.1, 1.6, 1.6, 2.7])
h1.markdown("**Zat**")
h2.markdown("**Fasa**")
h3.markdown("**Jumlah Mol (mol)**")
h4.markdown("**Tekanan (atm)**")
h5.markdown("**Keterangan Auto-Fasa**")

for sisi, idx, item in semua_zat:
    key_unik = f"{sisi}_{idx}_{item['zat']}"
    fasa_key = f"fasa_{key_unik}"
    if fasa_key not in st.session_state:
        st.session_state[fasa_key] = item["fasa"]

    c1, c2, c3, c4, c5 = st.columns([2.0, 1.1, 1.6, 1.6, 2.7])
    koef_str = str(item["koef"]) if item["koef"] > 1 else ""
    label_sisi = "Reaktan" if sisi == "R" else "Produk"

    with c1:
        st.write(f"**{koef_str}{item['zat']}** ({label_sisi})")
    with c2:
        fasa_aktif = st.selectbox(
            f"Fasa {key_unik}",
            options=opsi_fasa,
            key=fasa_key,
            label_visibility="collapsed",
        )
        item["fasa"] = fasa_aktif
    with c3:
        if fasa_aktif in ["g", "aq"]:
            data_mol[(sisi, idx)] = st.number_input(
                f"Mol {key_unik}",
                min_value=0.0,
                value=1.0,
                step=0.1,
                key=f"mol_{key_unik}",
                label_visibility="collapsed",
            )
        else:
            st.text_input(
                f"Mol {key_unik}",
                value="Diabaikan (s/l)",
                disabled=True,
                key=f"mol_dis_{key_unik}",
                label_visibility="collapsed",
            )
    with c4:
        if fasa_aktif == "g":
            data_atm[(sisi, idx)] = st.number_input(
                f"Atm {key_unik}",
                min_value=0.0,
                value=1.0,
                step=0.1,
                key=f"atm_{key_unik}",
                label_visibility="collapsed",
            )
        else:
            st.text_input(
                f"Atm {key_unik}",
                value="Khusus gas (g)",
                disabled=True,
                key=f"atm_dis_{key_unik}",
                label_visibility="collapsed",
            )
    with c5:
        st.caption(item["alasan"])

reaksi_terbaca = (
    " + ".join(
        f"{r['koef'] if r['koef'] > 1 else ''}{r['zat']}({r['fasa']})" for r in reaktan
    )
    + " ⇌ "
    + " + ".join(
        f"{p['koef'] if p['koef'] > 1 else ''}{p['zat']}({p['fasa']})" for p in produk
    )
)
st.success(f"**Persamaan Reaksi Aktif:** `{reaksi_terbaca}`")

col_k1, col_k2 = st.columns(2)

with col_k1:
    if st.button("🧮 Hitung Kc (dari Mol & Volume)", use_container_width=True):
        pembilang, penyebut = 1.0, 1.0
        rumus_atas, rumus_bawah, rincian_m = [], [], []

        for idx, p in enumerate(produk):
            if p["fasa"] in ["g", "aq"]:
                mol = data_mol[("P", idx)]
                m = mol / volume
                pembilang *= m ** p["koef"]
                pangkat = f"^{p['koef']}" if p["koef"] > 1 else ""
                rumus_atas.append(f"[{p['zat']}]{pangkat}")
                rincian_m.append(f"[{p['zat']}] = {mol} mol / {volume} L = {m:.4f} M")

        for idx, r in enumerate(reaktan):
            if r["fasa"] in ["g", "aq"]:
                mol = data_mol[("R", idx)]
                m = mol / volume
                penyebut *= m ** r["koef"]
                pangkat = f"^{r['koef']}" if r["koef"] > 1 else ""
                rumus_bawah.append(f"[{r['zat']}]{pangkat}")
                rincian_m.append(f"[{r['zat']}] = {mol} mol / {volume} L = {m:.4f} M")

        if penyebut == 0:
            st.error("Konsentrasi reaktan tidak boleh nol.")
        else:
            kc = pembilang / penyebut
            rumus_teks = f"Kc = ({' * '.join(rumus_atas) or '1'}) / ({' * '.join(rumus_bawah) or '1'})"
            st.info(
                "**Hasil Perhitungan Kc**\n\n"
                + ("\n".join(f"- `{b}`" for b in rincian_m) or "- Semua zat berfasa `(s)` / `(l)`")
                + f"\n\n- **Rumus:** `{rumus_teks}`\n- **Nilai Kc:** **{kc:.4f}**"
            )

with col_k2:
    if st.button("🌡️ Hitung Kp (dari Tekanan atm)", use_container_width=True):
        if not data_atm:
            st.warning("Reaksi ini tidak memiliki zat berfasa gas `(g)`, sehingga Kp tidak dihitung.")
        else:
            pembilang, penyebut = 1.0, 1.0
            rumus_atas, rumus_bawah, rincian_p = [], [], []

            for idx, p in enumerate(produk):
                if p["fasa"] == "g":
                    atm = data_atm[("P", idx)]
                    pembilang *= atm ** p["koef"]
                    pangkat = f"^{p['koef']}" if p["koef"] > 1 else ""
                    rumus_atas.append(f"(P_{p['zat']}){pangkat}")
                    rincian_p.append(f"P_{p['zat']} = {atm} atm")

            for idx, r in enumerate(reaktan):
                if r["fasa"] == "g":
                    atm = data_atm[("R", idx)]
                    penyebut *= atm ** r["koef"]
                    pangkat = f"^{r['koef']}" if r["koef"] > 1 else ""
                    rumus_bawah.append(f"(P_{r['zat']}){pangkat}")
                    rincian_p.append(f"P_{r['zat']} = {atm} atm")

            if penyebut == 0:
                st.error("Tekanan parsial reaktan tidak boleh nol.")
            else:
                kp = pembilang / penyebut
                rumus_teks = f"Kp = ({' * '.join(rumus_atas) or '1'}) / ({' * '.join(rumus_bawah) or '1'})"
                st.info(
                    "**Hasil Perhitungan Kp**\n\n"
                    + "\n".join(f"- `{b}`" for b in rincian_p)
                    + f"\n\n- **Rumus:** `{rumus_teks}`\n- **Nilai Kp:** **{kp:.4f}**"
                )

st.divider()

st.subheader("3. Simulasi Gangguan (Prinsip Le Chatelier)")

daftar_gangguan = [
    "Tambah mol / konsentrasi zat",
    "Kurangi mol / konsentrasi zat",
    "Naikkan tekanan (perkecil volume)",
    "Turunkan tekanan (perbesar volume)",
    "Naikkan suhu",
    "Turunkan suhu",
]

semua_item_label = [
    f"{r['zat']} ({r['fasa']}) - Reaktan" for r in reaktan
] + [
    f"{p['zat']} ({p['fasa']}) - Produk" for p in produk
]

col_l1, col_l2 = st.columns(2)
with col_l1:
    gangguan = st.selectbox("Pilih Gangguan", daftar_gangguan)
with col_l2:
    target_label = st.selectbox(
        "Zat Target",
        semua_item_label,
        disabled=("zat" not in gangguan),
    )

if st.button("⚡ Simulasikan Pergeseran Kesetimbangan", use_container_width=True):
    zat, fasa_target, sisi_target = "", "", ""
    if target_label:
        cocok = re.match(r"^(.+?)\s*\(([glsaq]+)\)\s*-\s*(Reaktan|Produk)$", target_label)
        if cocok:
            zat, fasa_target, sisi_target = cocok.groups()

    nama_reaktan = [f"{r['zat']}({r['fasa']})" for r in reaktan]
    nama_produk = [f"{p['zat']}({p['fasa']})" for p in produk]

    mol_gas_kiri = sum(r["koef"] for r in reaktan if r["fasa"] == "g")
    mol_gas_kanan = sum(p["koef"] for p in produk if p["fasa"] == "g")

    arah = ""
    status_k = "TETAP (Kc dan Kp hanya berubah jika suhu berubah)"
    penjelasan = ""

    if gangguan == "Tambah mol / konsentrasi zat":
        if fasa_target in ["s", "l"]:
            arah = "TIDAK BERGESER"
            penjelasan = (
                f"Zat **{zat}** berfasa `({fasa_target})`. Penambahan zat padat murni atau cairan murni "
                "tidak mengubah konsentrasi sehingga tidak menggeser kesetimbangan."
            )
        elif sisi_target == "Reaktan":
            arah = "Bergeser ke KANAN (arah produk)"
            penjelasan = (
                f"Mol/konsentrasi reaktan **{zat}({fasa_target})** ditambah → sistem mengurangi "
                f"kelebihan {zat} dengan membentuk lebih banyak produk ({', '.join(nama_produk)})."
            )
        else:
            arah = "Bergeser ke KIRI (arah reaktan)"
            penjelasan = (
                f"Mol/konsentrasi produk **{zat}({fasa_target})** ditambah → sistem mengurangi "
                f"kelebihan {zat} dengan menguraikannya kembali menjadi reaktan ({', '.join(nama_reaktan)})."
            )

    elif gangguan == "Kurangi mol / konsentrasi zat":
        if fasa_target in ["s", "l"]:
            arah = "TIDAK BERGESER"
            penjelasan = (
                f"Zat **{zat}** berfasa `({fasa_target})`. Pengurangan zat padat/cair murni tidak "
                "menggeser kesetimbangan (selama zatnya masih tersisa)."
            )
        elif sisi_target == "Reaktan":
            arah = "Bergeser ke KIRI (arah reaktan)"
            penjelasan = (
                f"Mol/konsentrasi reaktan **{zat}({fasa_target})** dikurangi → sistem mengompensasi "
                "kekurangan dengan menggeser reaksi ke arah reaktan."
            )
        else:
            arah = "Bergeser ke KANAN (arah produk)"
            penjelasan = (
                f"Mol/konsentrasi produk **{zat}({fasa_target})** dikurangi → sistem mengompensasi "
                "kekurangan dengan memproduksi lebih banyak produk."
            )

    elif gangguan == "Naikkan tekanan (perkecil volume)":
        if mol_gas_kiri > mol_gas_kanan:
            arah = "Bergeser ke KANAN (arah produk)"
            penjelasan = (
                f"Koefisien gas reaktan ({mol_gas_kiri} mol) > produk ({mol_gas_kanan} mol). "
                "Tekanan naik menggeser kesetimbangan ke sisi dengan jumlah mol gas lebih kecil."
            )
        elif mol_gas_kanan > mol_gas_kiri:
            arah = "Bergeser ke KIRI (arah reaktan)"
            penjelasan = (
                f"Koefisien gas produk ({mol_gas_kanan} mol) > reaktan ({mol_gas_kiri} mol). "
                "Tekanan naik menggeser kesetimbangan ke sisi dengan jumlah mol gas lebih kecil."
            )
        else:
            arah = "TIDAK BERGESER"
            penjelasan = (
                f"Jumlah koefisien gas reaktan dan produk sama ({mol_gas_kiri} mol), "
                "sehingga perubahan tekanan/volume tidak menggeser kesetimbangan."
            )

    elif gangguan == "Turunkan tekanan (perbesar volume)":
        if mol_gas_kiri < mol_gas_kanan:
            arah = "Bergeser ke KANAN (arah produk)"
            penjelasan = (
                f"Koefisien gas produk ({mol_gas_kanan} mol) > reaktan ({mol_gas_kiri} mol). "
                "Tekanan turun menggeser kesetimbangan ke sisi dengan jumlah mol gas lebih besar."
            )
        elif mol_gas_kanan < mol_gas_kiri:
            arah = "Bergeser ke KIRI (arah reaktan)"
            penjelasan = (
                f"Koefisien gas reaktan ({mol_gas_kiri} mol) > produk ({mol_gas_kanan} mol). "
                "Tekanan turun menggeser kesetimbangan ke sisi dengan jumlah mol gas lebih besar."
            )
        else:
            arah = "TIDAK BERGESER"
            penjelasan = (
                f"Jumlah koefisien gas reaktan dan produk sama ({mol_gas_kiri} mol), "
                "sehingga perubahan tekanan/volume tidak menggeser kesetimbangan."
            )

    elif gangguan == "Naikkan suhu":
        if delta_h < 0:
            arah = "Bergeser ke KIRI (arah endoterm)"
            status_k = "TURUN (reaksi eksoterm bergeser ke kiri saat suhu naik)"
            penjelasan = (
                f"Reaksi maju eksoterm (ΔH = {delta_h} kJ). Kenaikan suhu diserap sistem "
                "dengan bergeser ke arah reaksi endoterm (kiri)."
            )
        elif delta_h > 0:
            arah = "Bergeser ke KANAN (arah endoterm)"
            status_k = "NAIK (reaksi endoterm bergeser ke kanan saat suhu naik)"
            penjelasan = (
                f"Reaksi maju endoterm (ΔH = +{delta_h} kJ). Kenaikan suhu diserap sistem "
                "dengan bergeser ke arah reaksi endoterm (kanan)."
            )
        else:
            arah = "TIDAK BERGESER"
            penjelasan = "Nilai ΔH = 0 kJ, perubahan suhu tidak menggeser kesetimbangan."

    elif gangguan == "Turunkan suhu":
        if delta_h < 0:
            arah = "Bergeser ke KANAN (arah eksoterm)"
            status_k = "NAIK (reaksi eksoterm bergeser ke kanan saat suhu turun)"
            penjelasan = (
                f"Reaksi maju eksoterm (ΔH = {delta_h} kJ). Penurunan suhu direspons sistem "
                "dengan melepas kalor ke arah eksoterm (kanan)."
            )
        elif delta_h > 0:
            arah = "Bergeser ke KIRI (arah eksoterm)"
            status_k = "TURUN (reaksi endoterm bergeser ke kiri saat suhu turun)"
            penjelasan = (
                f"Reaksi maju endoterm (ΔH = +{delta_h} kJ). Penurunan suhu direspons sistem "
                "dengan melepas kalor ke arah eksoterm (kiri)."
            )
        else:
            arah = "TIDAK BERGESER"
            penjelasan = "Nilai ΔH = 0 kJ, perubahan suhu tidak menggeser kesetimbangan."

    st.success(
        f"**Arah Pergeseran:** {arah}\n\n"
        f"**Nilai Kc / Kp:** {status_k}\n\n"
        f"**Penjelasan:** {penjelasan}"
    )
