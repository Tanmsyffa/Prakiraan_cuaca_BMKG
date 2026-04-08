import requests
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

API_URL = "https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4=31.74.10.1001"

class CuacaJam:
    def __init__(self, waktu, t, hu, ws, wd, weather_desc, vs_text):
        self.waktu = waktu
        self.t = t
        self.hu = hu
        self.ws = ws
        self.wd = wd
        self.weather_desc = weather_desc
        self.vs_text = vs_text

def fetch_bmkg_data():
    """Mengambil data prakiraan cuaca dari API BMKG."""
    try:
        resp = requests.get(API_URL, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        messagebox.showerror("Error", f"Gagal mengambil data BMKG:\n{e}")
        return None


def scan_tokens(json_data):
    tokens = []
    if not json_data:
        return tokens

    try:
        lokasi = json_data.get("lokasi", {})
        data_list = json_data.get("data", [])
        if not data_list:
            return tokens

        cuaca_all = data_list[0].get("cuaca", [])

        for hari in cuaca_all:
            for jam in hari:
                token = {
                    "lokasi": lokasi.get("nama", ""),
                    "waktu": jam.get("local_datetime", ""),
                    "t": jam.get("t", None),
                    "hu": jam.get("hu", None),
                    "ws": jam.get("ws", None),
                    "wd": jam.get("wd", ""),
                    "weather_desc": jam.get("weather_desc", ""),
                    "vs_text": jam.get("vs_text", ""),
                }
                tokens.append(token)
    except Exception as e:
        messagebox.showerror("Error", f"Gagal memindai JSON BMKG:\n{e}")
    return tokens


def parse_tokens_to_objects(tokens):
    objek = []
    for t in tokens:
        cj = CuacaJam(
            waktu=t.get("waktu", ""),
            t=t.get("t", 0),
            hu=t.get("hu", 0),
            ws=t.get("ws", 0),
            wd=t.get("wd", ""),
            weather_desc=t.get("weather_desc", ""),
            vs_text=t.get("vs_text", ""),
        )
        objek.append(cj)
    return objek


def translate_entry(entry: CuacaJam, lokasi_nama: str):
    lokasi_text = lokasi_nama if lokasi_nama else "lokasi prakiraan"
    return (
        f"Pada {entry.waktu}, di {lokasi_text}, "
        f"cuaca {entry.weather_desc.lower()} dengan suhu {entry.t}°C, "
        f"kelembapan {entry.hu}%, kecepatan angin {entry.ws} knot "
        f"arah {entry.wd}, dan jarak pandang {entry.vs_text}."
    )


def evaluate_entry(entry: CuacaJam):
    """
    Evaluator:
    - Jika deskripsi cuaca mengandung 'debu', 'dust', 'asap', 'haze', 'abu' -> minimal WASPADA.
    - Jika juga jarak pandang jelek ('pendek', 'buruk') -> level BAHAYA.
    """
    desc_lower = (entry.weather_desc or "").lower()
    vs_lower = (entry.vs_text or "").lower()

    risiko = "Aman"
    pesan = "Kondisi normal, tidak ada indikasi debu/abu berbahaya."

    kata_debu = any(k in desc_lower for k in ["debu", "dust", "asap", "haze", "abu"])
    jarak_buruk = any(k in vs_lower for k in ["pendek", "buruk"])

    if kata_debu and not jarak_buruk:
        risiko = "Waspada"
        pesan = (
            "Terdapat indikasi debu/asap di udara.\n"
            "Saran: gunakan masker bila beraktivitas di luar ruangan."
        )
    if kata_debu and jarak_buruk:
        risiko = "Bahaya"
        pesan = (
            "Udara berdebu/asap dengan jarak pandang buruk.\n"
            "Saran: kurangi aktivitas di luar, gunakan pelindung pernapasan."
        )

    return risiko, pesan

class CuacaTranslatorApp:
    def __init__(self, root):
        self.root = root

        self.tokens = []
        self.objek_cuaca = []

        # variabel lokasi lengkap
        self.adm4 = "-"
        self.desa = "-"
        self.kecamatan = "-"
        self.kotkab = "-"
        self.provinsi = "-"
        self.lokasi_nama = "-"

        self.root.title("Mesin Penterjemah Cuaca BMKG")

        intro = (
            "Selamat datang!\n"
            "Ikuti TAB dari kiri ke kanan: Scanner → Parser → Translator → Evaluator."
        )
        lbl_intro = tk.Label(root, text=intro, justify="left", fg="darkblue")
        lbl_intro.pack(fill="x", padx=10, pady=5)

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=1, fill="both")

        self.create_scanner_tab()
        self.create_parser_tab()
        self.create_translator_tab()
        self.create_evaluator_tab()

        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)

    # ------------- TAB SCANNER -------------
    def create_scanner_tab(self):
        self.tab_scanner = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_scanner, text="Scanner")

        lbl_step = ttk.Label(
            self.tab_scanner,
            text=(
                "Langkah 1 (Scanner):\n"
                "Klik 'Ambil Data BMKG' untuk data asli dari internet.\n"
                "Atau klik 'Gunakan Data Contoh' jika koneksi internet tidak tersedia.\n"
                "Scanner = komputer membaca data mentah (JSON) dan mengubahnya menjadi token per jam."
            ),
            wraplength=650,
            foreground="darkgreen",
            justify="left",
        )
        lbl_step.pack(anchor="w", padx=5, pady=5)

        frame_top = ttk.Frame(self.tab_scanner)
        frame_top.pack(fill="x", padx=5, pady=5)

        btn_fetch = ttk.Button(frame_top, text="Ambil Data BMKG (Online)", command=self.on_fetch_data)
        btn_fetch.pack(side="left")

        btn_demo = ttk.Button(frame_top, text="Gunakan Data Contoh (Offline)", command=self.use_demo_data)
        btn_demo.pack(side="left", padx=5)

        # label ringkas
        self.lbl_lokasi = ttk.Label(
            frame_top,
            text="Lokasi: -",
            foreground="blue",
            wraplength=350,
            justify="left",
        )
        self.lbl_lokasi.pack(side="left", padx=10)

        lbl_json = ttk.Label(self.tab_scanner, text="Data JSON Mentah dari BMKG (Scanner):")
        lbl_json.pack(anchor="w", padx=5)

        self.txt_json = scrolledtext.ScrolledText(self.tab_scanner, height=10)
        self.txt_json.pack(fill="both", expand=True, padx=5, pady=5)

        # label detail semua field lokasi
        self.lbl_lokasi_detail = ttk.Label(
            self.tab_scanner,
            text="Detail lokasi: adm4=-, desa=-, kecamatan=-, kotkab=-, provinsi=-",
            foreground="brown",
            wraplength=650,
            justify="left",
        )
        self.lbl_lokasi_detail.pack(anchor="w", padx=5, pady=3)

        lbl_ket_param = ttk.Label(
            self.tab_scanner,
            text=(
                "Keterangan parameter: "
                "t = suhu udara (°C), "
                "hu = kelembapan udara (%), "
                "ws = kecepatan angin, "
                "wd = arah angin, "
                "weather_desc = deskripsi cuaca, "
                "vs_text = jarak pandang (teks)."
            ),
            wraplength=650,
            foreground="purple",
            justify="left",
        )
        lbl_ket_param.pack(anchor="w", padx=5, pady=3)

        lbl_tokens = ttk.Label(self.tab_scanner, text="Token Hasil Scanner (per jam cuaca):")
        lbl_tokens.pack(anchor="w", padx=5)

        columns = ("waktu", "t", "hu", "ws", "wd", "weather_desc", "vs_text")
        self.tree_tokens = ttk.Treeview(self.tab_scanner, columns=columns, show="headings", height=10)
        for col in columns:
            self.tree_tokens.heading(col, text=col)
            self.tree_tokens.column(col, width=100)
        self.tree_tokens.pack(fill="both", expand=True, padx=5, pady=5)

    def on_fetch_data(self):
        json_data = fetch_bmkg_data()
        if not json_data:
            return
        self.show_json_and_tokens(json_data, sumber="BMKG (Online)")

    def use_demo_data(self):
        demo_json = {
            "lokasi": {
                "adm4": "31.71.03.1001",
                "desa": "Kemayoran",
                "kecamatan": "Kemayoran",
                "kotkab": "Kota Adm. Jakarta Pusat",
                "provinsi": "DKI Jakarta",
                "nama": "Kemayoran",
            },
            "data": [{
                "cuaca": [[
                    {
                        "local_datetime": "2026-01-07 09:00",
                        "t": 30,
                        "hu": 70,
                        "ws": 5,
                        "wd": "SE",
                        "weather_desc": "Cerah Berawan",
                        "vs_text": "Jarak pandang jauh"
                    },
                    {
                        "local_datetime": "2026-01-07 12:00",
                        "t": 32,
                        "hu": 65,
                        "ws": 8,
                        "wd": "E",
                        "weather_desc": "Berawan Debu",
                        "vs_text": "Jarak pandang pendek"
                    }
                ]]
            }]
        }
        self.show_json_and_tokens(demo_json, sumber="Data Contoh (Offline)")

    def show_json_and_tokens(self, json_data, sumber=""):
        import json as _json

        self.txt_json.delete("1.0", tk.END)
        self.txt_json.insert(tk.END, _json.dumps(json_data, indent=2, ensure_ascii=False))

        # --- ambil semua informasi lokasi dari JSON BMKG --- [file:1]
        lokasi = json_data.get("lokasi", {})

        self.adm4 = lokasi.get("adm4", "-")
        self.desa = lokasi.get("desa", "-")
        self.kecamatan = lokasi.get("kecamatan", "-")
        self.kotkab = lokasi.get("kotkab", "-")
        self.provinsi = lokasi.get("provinsi", "-")

        # teks lokasi ringkas
        komponen = [self.desa, self.kotkab, self.provinsi]
        self.lokasi_nama = ", ".join([p for p in komponen if p and p != "-"]) or lokasi.get("nama", "Lokasi tidak diketahui")

        self.lbl_lokasi.config(text=f"Lokasi: {self.lokasi_nama}")

        # update detail lokasi lengkap
        self.lbl_lokasi_detail.config(
            text=(
                f"Detail lokasi: adm4={self.adm4}, "
                f"desa={self.desa}, kecamatan={self.kecamatan}, "
                f"kotkab={self.kotkab}, provinsi={self.provinsi}"
            )
        )

        # --- lanjut proses scanner ---
        self.tokens = scan_tokens(json_data)

        for i in self.tree_tokens.get_children():
            self.tree_tokens.delete(i)
        for t in self.tokens:
            self.tree_tokens.insert(
                "", tk.END,
                values=(
                    t.get("waktu", ""),
                    t.get("t", ""),
                    t.get("hu", ""),
                    t.get("ws", ""),
                    t.get("wd", ""),
                    t.get("weather_desc", ""),
                    t.get("vs_text", ""),
                )
            )

        messagebox.showinfo("Sukses", f"Berhasil memindai {len(self.tokens)} token cuaca dari {sumber}.")

    # ------------- TAB PARSER -------------
    def create_parser_tab(self):
        self.tab_parser = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_parser, text="Parser")

        frame_top = ttk.Frame(self.tab_parser)
        frame_top.pack(fill="x", padx=5, pady=5)

        lbl_step = ttk.Label(
            frame_top,
            text=(
                "Langkah 2 (Parser):\n"
                "Setelah data terbaca di Scanner, klik 'Parse Token ke Objek'.\n"
                "Parser = merapikan token menjadi tabel yang mudah dilihat."
            ),
            wraplength=600,
            foreground="darkgreen",
            justify="left",
        )
        lbl_step.pack(side="left", padx=5)

        btn_parse = ttk.Button(frame_top, text="Parse Token ke Objek", command=self.on_parse_tokens)
        btn_parse.pack(side="right")

        lbl_ket_param = ttk.Label(
            self.tab_parser,
            text=(
                "Keterangan kolom: "
                "t = suhu (°C), hu = kelembapan (%), ws = kecepatan angin, "
                "wd = arah angin, weather_desc = kondisi cuaca, vs_text = jarak pandang."
            ),
            wraplength=650,
            foreground="purple",
            justify="left",
        )
        lbl_ket_param.pack(anchor="w", padx=5, pady=3)

        columns = ("waktu", "t", "hu", "ws", "wd", "weather_desc", "vs_text")
        self.tree_parsed = ttk.Treeview(self.tab_parser, columns=columns, show="headings", height=20)
        for col in columns:
            self.tree_parsed.heading(col, text=col)
            self.tree_parsed.column(col, width=100)
        self.tree_parsed.pack(fill="both", expand=True, padx=5, pady=5)

    def on_parse_tokens(self):
        if not self.tokens:
            messagebox.showwarning("Peringatan", "Belum ada token. Ambil data di tab Scanner dulu.")
            return

        self.objek_cuaca = parse_tokens_to_objects(self.tokens)

        for i in self.tree_parsed.get_children():
            self.tree_parsed.delete(i)

        for obj in self.objek_cuaca:
            self.tree_parsed.insert(
                "", tk.END,
                values=(
                    obj.waktu,
                    obj.t,
                    obj.hu,
                    obj.ws,
                    obj.wd,
                    obj.weather_desc,
                    obj.vs_text,
                )
            )

        messagebox.showinfo("Sukses", f"Berhasil mem-parse {len(self.objek_cuaca)} objek CuacaJam.")

    # ------------- TAB TRANSLATOR -------------
    def create_translator_tab(self):
        self.tab_translator = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_translator, text="Translator")

        frame_top = ttk.Frame(self.tab_translator)
        frame_top.pack(fill="x", padx=5, pady=5)

        lbl_step = ttk.Label(
            frame_top,
            text=(
                "Langkah 3 (Translator):\n"
                "Di tabel bawah, pilih satu baris data cuaca lalu klik 'Terjemahkan Baris Terpilih'.\n"
                "Translator = mengubah data angka menjadi kalimat bahasa sehari-hari."
            ),
            wraplength=600,
            foreground="darkgreen",
            justify="left",
        )
        lbl_step.pack(side="left", padx=5)

        btn_translate = ttk.Button(frame_top, text="Terjemahkan Baris Terpilih", command=self.on_translate_selected)
        btn_translate.pack(side="right")

        lbl_ket_param = ttk.Label(
            self.tab_translator,
            text=(
                "Ingat: t = suhu (semakin tinggi biasanya makin panas), "
                "hu = kelembapan (semakin besar udara terasa lembap), "
                "ws & wd = kecepatan dan arah angin, "
                "weather_desc = jenis cuaca, vs_text = jarak pandang."
            ),
            wraplength=650,
            foreground="purple",
            justify="left",
        )
        lbl_ket_param.pack(anchor="w", padx=5, pady=3)

        columns = ("waktu", "t", "hu", "ws", "wd", "weather_desc", "vs_text")
        self.tree_translator = ttk.Treeview(self.tab_translator, columns=columns, show="headings", height=12)
        for col in columns:
            self.tree_translator.heading(col, text=col)
            self.tree_translator.column(col, width=100)
        self.tree_translator.pack(fill="both", expand=True, padx=5, pady=5)

        lbl_hasil = ttk.Label(self.tab_translator, text="Kalimat Hasil Terjemahan:")
        lbl_hasil.pack(anchor="w", padx=5)

        self.txt_translate = scrolledtext.ScrolledText(self.tab_translator, height=6)
        self.txt_translate.pack(fill="both", expand=False, padx=5, pady=5)

    def refresh_translator_table(self):
        for i in self.tree_translator.get_children():
            self.tree_translator.delete(i)

        for obj in self.objek_cuaca:
            self.tree_translator.insert(
                "", tk.END,
                values=(
                    obj.waktu,
                    obj.t,
                    obj.hu,
                    obj.ws,
                    obj.wd,
                    obj.weather_desc,
                    obj.vs_text,
                )
            )

    def on_translate_selected(self):
        selected = self.tree_translator.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih satu baris data terlebih dahulu.")
            return

        index = self.tree_translator.index(selected[0])
        if index >= len(self.objek_cuaca):
            messagebox.showerror("Error", "Index di luar jangkauan.")
            return

        entry = self.objek_cuaca[index]
        kalimat = translate_entry(entry, self.lokasi_nama)
        self.txt_translate.delete("1.0", tk.END)
        self.txt_translate.insert(tk.END, kalimat)

    # ------------- TAB EVALUATOR -------------
    def create_evaluator_tab(self):
        self.tab_evaluator = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_evaluator, text="Evaluator")

        frame_top = ttk.Frame(self.tab_evaluator)
        frame_top.pack(fill="x", padx=5, pady=5)

        lbl_step = ttk.Label(
            frame_top,
            text=(
                "Langkah 4 (Evaluator):\n"
                "Pilih satu baris data lalu klik 'Evaluasi Risiko Debu/Abu'.\n"
                "Evaluator = memberi label Aman / Waspada / Bahaya dan saran singkat."
            ),
            wraplength=600,
            foreground="darkgreen",
            justify="left",
        )
        lbl_step.pack(side="left", padx=5)

        btn_eval = ttk.Button(frame_top, text="Evaluasi Risiko Debu/Abu", command=self.on_evaluate_selected)
        btn_eval.pack(side="right")

        lbl_ket_param = ttk.Label(
            self.tab_evaluator,
            text=(
                "Parameter penting untuk risiko debu/abu: "
                "weather_desc (misalnya berdebu, asap, haze, abu) dan vs_text (jarak pandang). "
                "Jika cuaca berdebu dan jarak pandang pendek, risiko bisa meningkat."
            ),
            wraplength=650,
            foreground="purple",
            justify="left",
        )
        lbl_ket_param.pack(anchor="w", padx=5, pady=3)

        columns = ("waktu", "t", "hu", "ws", "wd", "weather_desc", "vs_text")
        self.tree_evaluator = ttk.Treeview(self.tab_evaluator, columns=columns, show="headings", height=12)
        for col in columns:
            self.tree_evaluator.heading(col, text=col)
            self.tree_evaluator.column(col, width=100)
        self.tree_evaluator.pack(fill="both", expand=True, padx=5, pady=5)

        frame_result = ttk.Frame(self.tab_evaluator)
        frame_result.pack(fill="x", padx=5, pady=5)

        self.lbl_risk_level = ttk.Label(frame_result, text="Level Risiko: -", font=("Arial", 14, "bold"))
        self.lbl_risk_level.pack(anchor="w")

        self.txt_evaluate = scrolledtext.ScrolledText(self.tab_evaluator, height=6)
        self.txt_evaluate.pack(fill="both", expand=False, padx=5, pady=5)

    def refresh_evaluator_table(self):
        for i in self.tree_evaluator.get_children():
            self.tree_evaluator.delete(i)

        for obj in self.objek_cuaca:
            self.tree_evaluator.insert(
                "", tk.END,
                values=(
                    obj.waktu,
                    obj.t,
                    obj.hu,
                    obj.ws,
                    obj.wd,
                    obj.weather_desc,
                    obj.vs_text,
                )
            )

    def on_evaluate_selected(self):
        selected = self.tree_evaluator.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih satu baris data terlebih dahulu.")
            return

        index = self.tree_evaluator.index(selected[0])
        if index >= len(self.objek_cuaca):
            messagebox.showerror("Error", "Index di luar jangkauan.")
            return

        entry = self.objek_cuaca[index]
        level, pesan = evaluate_entry(entry)

        color = "green"
        if level == "Waspada":
            color = "orange"
        elif level == "Bahaya":
            color = "red"

        self.lbl_risk_level.config(text=f"Level Risiko: {level}", foreground=color)
        self.txt_evaluate.delete("1.0", tk.END)
        self.txt_evaluate.insert(tk.END, pesan)

    # ------------- EVENT GANTI TAB -------------
    def on_tab_changed(self, event):
        current_tab = event.widget.select()
        tab_text = event.widget.tab(current_tab, "text")
        if tab_text == "Translator":
            self.refresh_translator_table()
        elif tab_text == "Evaluator":
            self.refresh_evaluator_table()


# ==========================
# MAIN PROGRAM
# ==========================
if __name__ == "__main__":
    root = tk.Tk()
    app = CuacaTranslatorApp(root)
    root.mainloop()
