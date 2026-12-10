import re
import tkinter as tk
from tkinter import ttk, messagebox


# ================= DATABASE FASA & TITIK LELEH/DIDIH (°C) =================
# Format: "Rumus": (fasa_default_25C, titik_leleh_C, titik_didih_C)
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
    """
    Menentukan fasa zat secara otomatis berdasarkan:
    1. Muatan ion (+ / -) -> aq
    2. Suhu (°C) jika auto_suhu aktif dan zat punya titik leleh/didih di DATA_ZAT
    3. Fasa standar zat di DATA_ZAT
    4. Fasa yang ditulis pada persamaan reaksi (jika ada)
    5. Default gas (g)
    """
    bersih = zat.strip()

    if "+" in bersih or "-" in bersih:
        return "aq", f"ion ({bersih}) -> aq"

    if bersih in DATA_ZAT:
        fasa_dasar, t_leleh, t_didih = DATA_ZAT[bersih]
        if auto_suhu and suhu_c is not None:
            if t_leleh is not None and suhu_c < t_leleh:
                return "s", f"suhu {suhu_c:g}°C < titik leleh {t_leleh:g}°C -> s"
            if t_didih is not None and suhu_c >= t_didih:
                return "g", f"suhu {suhu_c:g}°C >= titik didih {t_didih:g}°C -> g"
            if t_leleh is not None and t_didih is not None and t_leleh <= suhu_c < t_didih:
                return "l", f"suhu {suhu_c:g}°C di antara {t_leleh:g}°C dan {t_didih:g}°C -> l"
        return fasa_dasar, f"standar {bersih} -> {fasa_dasar}"

    if fasa_tertulis in ("g", "aq", "s", "l"):
        return fasa_tertulis, f"tertulis di persamaan ({fasa_tertulis})"

    return "g", "default gas -> g"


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
                f"Format '{item}' salah.\nGunakan format seperti: N2 + 3H2 = 2NH3 atau CaCO3 = CaO + CO2"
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
                "manual_override": False,
            }
        )
    return komponen


class SimulatorKesetimbanganApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Simulator Kesetimbangan Kimia (Auto-Fasa, Le Chatelier, Kc & Kp)")
        self.root.geometry("840x780")
        self.root.configure(padx=14, pady=12)

        self.reaktan = []
        self.produk = []
        self.entry_mol = {}
        self.entry_atm = {}
        self.baris_widgets = {}
        self._after_id = None
        self._syncing_fasa = False

        self._bangun_tampilan()
        self.muat_reaksi(diam=True, paksa_otomatis=True)

    def _baca_suhu_aman(self) -> float | None:
        try:
            return float(self.var_suhu.get())
        except ValueError:
            return None

    def _bangun_tampilan(self):
        frame_reaksi = ttk.LabelFrame(
            self.root, text="1. Persamaan Reaksi, Entalpi & Suhu (Auto-Fasa)", padding=10
        )
        frame_reaksi.pack(fill="x", pady=(0, 8))

        ttk.Label(frame_reaksi, text="Persamaan:").grid(row=0, column=0, sticky="w")
        self.var_reaksi = tk.StringVar(value="N2 + 3H2 = 2NH3")
        entry_reaksi = ttk.Entry(frame_reaksi, textvariable=self.var_reaksi, width=34)
        entry_reaksi.grid(row=0, column=1, padx=6, sticky="w")
        entry_reaksi.bind("<Return>", lambda e: self.muat_reaksi(paksa_otomatis=True))
        entry_reaksi.bind("<KeyRelease>", self._jadwal_auto_muat)

        ttk.Label(frame_reaksi, text="ΔH (kJ):").grid(row=0, column=2, sticky="w")
        self.var_dh = tk.StringVar(value="-92")
        ttk.Entry(frame_reaksi, textvariable=self.var_dh, width=8).grid(
            row=0, column=3, padx=4, sticky="w"
        )

        ttk.Label(frame_reaksi, text="Suhu (°C):").grid(row=0, column=4, sticky="w")
        self.var_suhu = tk.StringVar(value="25")
        entry_suhu = ttk.Entry(frame_reaksi, textvariable=self.var_suhu, width=8)
        entry_suhu.grid(row=0, column=5, padx=4, sticky="w")
        entry_suhu.bind("<KeyRelease>", self._jadwal_auto_suhu)

        self.var_auto_suhu = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            frame_reaksi,
            text="Fasa ikut suhu",
            variable=self.var_auto_suhu,
            command=self._perbarui_fasa_otomatis_semua,
        ).grid(row=0, column=6, padx=4)

        ttk.Button(
            frame_reaksi,
            text="Terapkan & Auto-Fasa",
            command=lambda: self.muat_reaksi(paksa_otomatis=True),
        ).grid(row=0, column=7, padx=4)

        self.label_info_fasa = ttk.Label(
            frame_reaksi,
            text="Fasa otomatis berubah saat rumus/persamaan atau suhu (°C) diubah (misal H2O: <0°C jadi s, 0–99°C jadi l, >=100°C jadi g).",
            foreground="#444444",
        )
        self.label_info_fasa.grid(row=1, column=0, columnspan=8, sticky="w", pady=(6, 0))

        frame_data = ttk.LabelFrame(
            self.root, text="2. Data Keadaan Setimbang & Fasa Otomatis (Kc & Kp)", padding=10
        )
        frame_data.pack(fill="x", pady=(0, 8))

        baris_vol = ttk.Frame(frame_data)
        baris_vol.pack(fill="x", pady=(0, 6))
        ttk.Label(baris_vol, text="Volume Wadah (Liter) untuk Kc:").pack(side="left")
        self.var_volume = tk.StringVar(value="2.0")
        ttk.Entry(baris_vol, textvariable=self.var_volume, width=10).pack(side="left", padx=8)

        ttk.Button(
            baris_vol,
            text="Sinkronkan Ulang Fasa Otomatis",
            command=self._perbarui_fasa_otomatis_semua,
        ).pack(side="left", padx=6)

        self.frame_input_zat = ttk.Frame(frame_data)
        self.frame_input_zat.pack(fill="x", pady=4)

        baris_tombol_k = ttk.Frame(frame_data)
        baris_tombol_k.pack(fill="x", pady=(8, 0))
        ttk.Button(
            baris_tombol_k, text="Hitung Kc (dari Mol & Volume)", command=self.hitung_kc
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            baris_tombol_k, text="Hitung Kp (dari Tekanan atm)", command=self.hitung_kp
        ).pack(side="left")

        frame_le = ttk.LabelFrame(
            self.root, text="3. Simulasi Gangguan (Prinsip Le Chatelier)", padding=10
        )
        frame_le.pack(fill="x", pady=(0, 8))

        ttk.Label(frame_le, text="Pilih Gangguan:").grid(row=0, column=0, sticky="w")
        self.var_gangguan = tk.StringVar()
        self.combo_gangguan = ttk.Combobox(
            frame_le,
            textvariable=self.var_gangguan,
            state="readonly",
            width=34,
            values=[
                "Tambah mol / konsentrasi zat",
                "Kurangi mol / konsentrasi zat",
                "Naikkan tekanan (perkecil volume)",
                "Turunkan tekanan (perbesar volume)",
                "Naikkan suhu",
                "Turunkan suhu",
            ],
        )
        self.combo_gangguan.current(0)
        self.combo_gangguan.grid(row=0, column=1, padx=6, sticky="w")
        self.combo_gangguan.bind("<<ComboboxSelected>>", self._atur_status_zat)

        ttk.Label(frame_le, text="Zat Target:").grid(row=0, column=2, sticky="w")
        self.var_zat_target = tk.StringVar()
        self.combo_zat = ttk.Combobox(
            frame_le, textvariable=self.var_zat_target, state="readonly", width=22
        )
        self.combo_zat.grid(row=0, column=3, padx=6, sticky="w")

        ttk.Button(
            frame_le, text="Simulasikan Pergeseran", command=self.simulasi_le_chatelier
        ).grid(row=0, column=4, padx=6)

        frame_hasil = ttk.LabelFrame(self.root, text="4. Hasil Perhitungan & Penjelasan", padding=10)
        frame_hasil.pack(fill="both", expand=True)

        self.teks_output = tk.Text(
            frame_hasil, height=13, wrap="word", font=("Consolas", 10), bg="#F8F9FA", padx=10, pady=10
        )
        self.teks_output.pack(fill="both", expand=True)

    def _jadwal_auto_muat(self, event=None):
        if self._after_id:
            self.root.after_cancel(self._after_id)
        self._after_id = self.root.after(350, lambda: self.muat_reaksi(diam=True, paksa_otomatis=True))

    def _jadwal_auto_suhu(self, event=None):
        if self._after_id:
            self.root.after_cancel(self._after_id)
        self._after_id = self.root.after(300, self._perbarui_fasa_otomatis_semua)

    def tampilkan_pesan(self, judul: str, isi: str):
        self.teks_output.delete("1.0", tk.END)
        self.teks_output.insert(tk.END, f"=== {judul} ===\n\n{isi}")

    def _terapkan_fasa_ke_baris(self, key: tuple, item: dict, fasa_baru: str, alasan: str):
        self._syncing_fasa = True
        try:
            item["fasa"] = fasa_baru
            item["alasan"] = alasan

            w = self.baris_widgets[key]
            w["var_fasa"].set(fasa_baru)
            w["lbl_alasan"].configure(text=alasan)

            e_mol = w["e_mol"]
            e_atm = w["e_atm"]

            e_mol.configure(state="normal")
            e_mol.delete(0, tk.END)
            if fasa_baru in ["g", "aq"]:
                e_mol.insert(0, "1.0")
                self.entry_mol[key] = e_mol
            else:
                e_mol.insert(0, "Diabaikan (s/l)")
                e_mol.configure(state="disabled")
                self.entry_mol.pop(key, None)

            e_atm.configure(state="normal")
            e_atm.delete(0, tk.END)
            if fasa_baru == "g":
                e_atm.insert(0, "1.0")
                self.entry_atm[key] = e_atm
            else:
                e_atm.insert(0, "Khusus gas (g)")
                e_atm.configure(state="disabled")
                self.entry_atm.pop(key, None)
        finally:
            self._syncing_fasa = False

    def _ubah_fasa_manual(self, key: tuple, item: dict):
        if self._syncing_fasa:
            return
        w = self.baris_widgets[key]
        fasa_pilihan = w["var_fasa"].get()
        item["manual_override"] = True
        self._terapkan_fasa_ke_baris(key, item, fasa_pilihan, f"dipilih manual -> {fasa_pilihan}")
        self._perbarui_combo_zat()

    def _perbarui_fasa_otomatis_semua(self):
        suhu = self._baca_suhu_aman()
        auto_suhu = self.var_auto_suhu.get()

        semua = [("R", i, r) for i, r in enumerate(self.reaktan)] + [
            ("P", i, p) for i, p in enumerate(self.produk)
        ]
        for key_tuple in [(sisi, idx) for sisi, idx, _ in semua]:
            if key_tuple not in self.baris_widgets:
                return

        for sisi, idx, item in semua:
            item["manual_override"] = False
            fasa_baru, alasan = tentukan_fasa_otomatis(
                item["zat"], item.get("fasa_tulis"), suhu_c=suhu, auto_suhu=auto_suhu
            )
            self._terapkan_fasa_ke_baris((sisi, idx), item, fasa_baru, alasan)

        self._perbarui_combo_zat()

    def _perbarui_combo_zat(self):
        semua_item = [("Reaktan", r) for r in self.reaktan] + [("Produk", p) for p in self.produk]
        daftar_label = [f"{z['zat']} ({z['fasa']}) - {sisi}" for sisi, z in semua_item]
        self.combo_zat["values"] = daftar_label
        if daftar_label:
            self.combo_zat.current(0)
        self._atur_status_zat()

    def muat_reaksi(self, diam: bool = False, paksa_otomatis: bool = True):
        try:
            teks = self.var_reaksi.get().strip()
            if "=" not in teks:
                if not diam:
                    raise ValueError("Persamaan reaksi harus dipisahkan dengan tanda '='.")
                return

            suhu = self._baca_suhu_aman()
            auto_suhu = self.var_auto_suhu.get()

            kiri, kanan = teks.split("=", 1)
            self.reaktan = parse_sisi_reaksi(kiri, suhu_c=suhu, auto_suhu=auto_suhu)
            self.produk = parse_sisi_reaksi(kanan, suhu_c=suhu, auto_suhu=auto_suhu)

            for widget in self.frame_input_zat.winfo_children():
                widget.destroy()
            self.entry_mol.clear()
            self.entry_atm.clear()
            self.baris_widgets.clear()

            headers = ["Zat", "Fasa (Auto)", "Jumlah Mol (mol)", "Tekanan (atm)", "Keterangan Auto-Fasa"]
            for col, h in enumerate(headers):
                ttk.Label(self.frame_input_zat, text=h, font=("Segoe UI", 9, "bold")).grid(
                    row=0, column=col, padx=6, pady=2, sticky="w"
                )

            semua_zat = [("R", i, r) for i, r in enumerate(self.reaktan)] + [
                ("P", i, p) for i, p in enumerate(self.produk)
            ]

            for row_idx, (sisi, idx_sisi, item) in enumerate(semua_zat, start=1):
                key = (sisi, idx_sisi)
                koef_str = str(item["koef"]) if item["koef"] > 1 else ""
                ttk.Label(
                    self.frame_input_zat,
                    text=f"{koef_str}{item['zat']} ({'Reaktan' if sisi == 'R' else 'Produk'})",
                ).grid(row=row_idx, column=0, padx=6, pady=3, sticky="w")

                var_fasa = tk.StringVar(value=item["fasa"])
                combo_fasa = ttk.Combobox(
                    self.frame_input_zat,
                    textvariable=var_fasa,
                    values=["g", "aq", "s", "l"],
                    state="readonly",
                    width=5,
                )
                combo_fasa.grid(row=row_idx, column=1, padx=6, pady=3)

                e_mol = ttk.Entry(self.frame_input_zat, width=15)
                e_mol.grid(row=row_idx, column=2, padx=6, pady=3)

                e_atm = ttk.Entry(self.frame_input_zat, width=15)
                e_atm.grid(row=row_idx, column=3, padx=6, pady=3)

                lbl_alasan = ttk.Label(
                    self.frame_input_zat, text=item["alasan"], foreground="#555555"
                )
                lbl_alasan.grid(row=row_idx, column=4, padx=6, pady=3, sticky="w")

                self.baris_widgets[key] = {
                    "var_fasa": var_fasa,
                    "combo_fasa": combo_fasa,
                    "e_mol": e_mol,
                    "e_atm": e_atm,
                    "lbl_alasan": lbl_alasan,
                }

                self._terapkan_fasa_ke_baris(key, item, item["fasa"], item["alasan"])

                combo_fasa.bind(
                    "<<ComboboxSelected>>",
                    lambda e, k=key, it=item: self._ubah_fasa_manual(k, it),
                )

            self._perbarui_combo_zat()

            if not diam:
                reaksi_terbaca = (
                    " + ".join(
                        f"{r['koef'] if r['koef'] > 1 else ''}{r['zat']}({r['fasa']})"
                        for r in self.reaktan
                    )
                    + " = "
                    + " + ".join(
                        f"{p['koef'] if p['koef'] > 1 else ''}{p['zat']}({p['fasa']})"
                        for p in self.produk
                    )
                )
                self.tampilkan_pesan(
                    "REAKSI & FASA OTOMATIS DIMUAT",
                    f"Reaksi aktif : {reaksi_terbaca}\n"
                    "Fasa setiap zat sudah diperbarui otomatis dan input Mol/atm menyesuaikan.",
                )
        except ValueError as e:
            if not diam:
                messagebox.showerror("Format Reaksi Salah", str(e))

    def _atur_status_zat(self, event=None):
        pilihan = self.var_gangguan.get()
        if "zat" in pilihan:
            self.combo_zat.configure(state="readonly")
        else:
            self.combo_zat.configure(state="disabled")

    def hitung_kc(self):
        try:
            vol = float(self.var_volume.get())
            if vol <= 0:
                raise ValueError("Volume wadah harus lebih besar dari 0 Liter.")

            pembilang, penyebut = 1.0, 1.0
            rumus_atas, rumus_bawah = [], []
            rincian_m = []

            for idx, p in enumerate(self.produk):
                if p["fasa"] in ["g", "aq"]:
                    mol = float(self.entry_mol[("P", idx)].get())
                    m = mol / vol
                    pembilang *= m ** p["koef"]
                    pangkat = f"^{p['koef']}" if p["koef"] > 1 else ""
                    rumus_atas.append(f"[{p['zat']}]{pangkat}")
                    rincian_m.append(f"[{p['zat']}] = {mol} mol / {vol} L = {m:.4f} M")

            for idx, r in enumerate(self.reaktan):
                if r["fasa"] in ["g", "aq"]:
                    mol = float(self.entry_mol[("R", idx)].get())
                    m = mol / vol
                    penyebut *= m ** r["koef"]
                    pangkat = f"^{r['koef']}" if r["koef"] > 1 else ""
                    rumus_bawah.append(f"[{r['zat']}]{pangkat}")
                    rincian_m.append(f"[{r['zat']}] = {mol} mol / {vol} L = {m:.4f} M")

            if penyebut == 0:
                raise ZeroDivisionError("Konsentrasi reaktan tidak boleh nol.")

            kc = pembilang / penyebut
            rumus_teks = (
                f"Kc = ({' * '.join(rumus_atas) or '1'}) / ({' * '.join(rumus_bawah) or '1'})"
            )
            hasil = (
                "Konversi Mol ke Konsentrasi Molar (M = n / V):\n"
                + ("\n".join(f"  • {baris}" for baris in rincian_m) or "  • Semua zat berfasa (s)/(l)")
                + f"\n\nRumus Tetapan : {rumus_teks}"
                + f"\nNilai Kc      : {kc:.4f}"
            )
            self.tampilkan_pesan("HASIL PERHITUNGAN Kc", hasil)
        except (ValueError, ZeroDivisionError) as e:
            messagebox.showerror("Error Input Kc", str(e))

    def hitung_kp(self):
        try:
            if not self.entry_atm:
                self.tampilkan_pesan(
                    "INFO Kp",
                    "Reaksi ini tidak memiliki zat berfasa gas (g), sehingga Kp tidak dihitung.",
                )
                return

            pembilang, penyebut = 1.0, 1.0
            rumus_atas, rumus_bawah = [], []
            rincian_p = []

            for idx, p in enumerate(self.produk):
                if p["fasa"] == "g":
                    atm = float(self.entry_atm[("P", idx)].get())
                    pembilang *= atm ** p["koef"]
                    pangkat = f"^{p['koef']}" if p["koef"] > 1 else ""
                    rumus_atas.append(f"(P_{p['zat']}){pangkat}")
                    rincian_p.append(f"P_{p['zat']} = {atm} atm")

            for idx, r in enumerate(self.reaktan):
                if r["fasa"] == "g":
                    atm = float(self.entry_atm[("R", idx)].get())
                    penyebut *= atm ** r["koef"]
                    pangkat = f"^{r['koef']}" if r["koef"] > 1 else ""
                    rumus_bawah.append(f"(P_{r['zat']}){pangkat}")
                    rincian_p.append(f"P_{r['zat']} = {atm} atm")

            if penyebut == 0:
                raise ZeroDivisionError("Tekanan parsial reaktan tidak boleh nol.")

            kp = pembilang / penyebut
            rumus_teks = (
                f"Kp = ({' * '.join(rumus_atas) or '1'}) / ({' * '.join(rumus_bawah) or '1'})"
            )
            hasil = (
                "Tekanan Parsial Gas:\n"
                + "\n".join(f"  • {baris}" for baris in rincian_p)
                + f"\n\nRumus Tetapan : {rumus_teks}"
                + f"\nNilai Kp      : {kp:.4f}"
            )
            self.tampilkan_pesan("HASIL PERHITUNGAN Kp", hasil)
        except (ValueError, ZeroDivisionError) as e:
            messagebox.showerror("Error Input Kp", str(e))

    def simulasi_le_chatelier(self):
        try:
            delta_h = float(self.var_dh.get())
        except ValueError:
            messagebox.showerror(
                "Error Input", "Nilai ΔH harus berupa angka (contoh: -92 atau 45)."
            )
            return

        gangguan = self.var_gangguan.get()
        target_label = self.var_zat_target.get()

        zat, fasa_target, sisi_target = "", "", ""
        if target_label:
            cocok = re.match(r"^(.+?)\s*\(([glsaq]+)\)\s*-\s*(Reaktan|Produk)$", target_label)
            if cocok:
                zat, fasa_target, sisi_target = cocok.groups()

        nama_reaktan = [f"{r['zat']}({r['fasa']})" for r in self.reaktan]
        nama_produk = [f"{p['zat']}({p['fasa']})" for p in self.produk]

        mol_gas_kiri = sum(r["koef"] for r in self.reaktan if r["fasa"] == "g")
        mol_gas_kanan = sum(p["koef"] for p in self.produk if p["fasa"] == "g")

        arah = ""
        status_k = "TETAP (Kc dan Kp hanya berubah jika suhu berubah)"
        penjelasan = ""

        if gangguan == "Tambah mol / konsentrasi zat":
            if fasa_target in ["s", "l"]:
                arah = "TIDAK BERGESER"
                penjelasan = (
                    f"Zat {zat} berfasa ({fasa_target}). Penambahan zat padat murni atau cairan murni "
                    "tidak mengubah konsentrasi sehingga tidak menggeser kesetimbangan."
                )
            elif sisi_target == "Reaktan":
                arah = "Bergeser ke KANAN (arah produk)"
                penjelasan = (
                    f"Mol/konsentrasi reaktan {zat}({fasa_target}) ditambah -> sistem mengurangi "
                    f"kelebihan {zat} dengan membentuk lebih banyak produk ({', '.join(nama_produk)})."
                )
            else:
                arah = "Bergeser ke KIRI (arah reaktan)"
                penjelasan = (
                    f"Mol/konsentrasi produk {zat}({fasa_target}) ditambah -> sistem mengurangi "
                    f"kelebihan {zat} dengan menguraikannya kembali menjadi reaktan ({', '.join(nama_reaktan)})."
                )

        elif gangguan == "Kurangi mol / konsentrasi zat":
            if fasa_target in ["s", "l"]:
                arah = "TIDAK BERGESER"
                penjelasan = (
                    f"Zat {zat} berfasa ({fasa_target}). Pengurangan zat padat/cair murni tidak "
                    "menggeser kesetimbangan (selama zatnya masih tersisa)."
                )
            elif sisi_target == "Reaktan":
                arah = "Bergeser ke KIRI (arah reaktan)"
                penjelasan = (
                    f"Mol/konsentrasi reaktan {zat}({fasa_target}) dikurangi -> sistem mengompensasi "
                    "kekurangan dengan menggeser reaksi ke arah reaktan."
                )
            else:
                arah = "Bergeser ke KANAN (arah produk)"
                penjelasan = (
                    f"Mol/konsentrasi produk {zat}({fasa_target}) dikurangi -> sistem mengompensasi "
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

        hasil = (
            f"Gangguan        : {gangguan}"
            + (f" [{target_label}]" if "zat" in gangguan else "")
            + f"\nArah Pergeseran : {arah}"
            + f"\nNilai Kc / Kp   : {status_k}"
            + f"\n\nPenjelasan:\n{penjelasan}"
        )
        self.tampilkan_pesan("HASIL SIMULASI LE CHATELIER", hasil)


if __name__ == "__main__":
    root = tk.Tk()
    app = SimulatorKesetimbanganApp(root)
    root.mainloop()