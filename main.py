import analyzer
import os
import sys
import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class PinForceAnalyzerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pin Force Analyzer (Tkinter)")
        self.geometry("1500x950")
        self.minsize(1200, 800)
        
        # Ayarlar için varsayılanlar
        self.theme = "Açık"
        self.hist_bins = 30
        self.default_file = "example_data/fake_pin_data.txt"
        self.line_width = 1.5
        self.hist_color = "orange"
        self.recent_files = []
        
        # Limit Tanımlamaları
        self.min_peak_val = tk.StringVar(value="40.0")
        self.max_peak_val = tk.StringVar(value="60.0")
        self.min_energy_val = tk.StringVar(value="50.0")
        self.max_energy_val = tk.StringVar(value="120.0")
        
        self.filepath = tk.StringVar(value="example_data/fake_pin_data.txt")
        self.data = None
        self.figure = None
        self.canvas = None
        self.logo_img = None
        self.highlighted_stroke = None
        
        # Simge dosyası yükleme
        icon_path = os.path.join(os.path.dirname(__file__), "templates", "Logo.ico")
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass
                
        self.configure(bg="#f5f6fa")
        self._build_ui()
        
        # Başlangıçta varsayılan dosyayı otomatik analiz et
        self.after(500, self.analyze_and_plot)

    def _build_ui(self):
        # Menü çubuğu
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        helpmenu = tk.Menu(menubar, tearoff=0)
        helpmenu.add_command(label="Hakkında", command=self.show_about)
        menubar.add_cascade(label="Yardım", menu=helpmenu)

        # Modern üst bar
        topbar = tk.Frame(self, bg="#f0f2f5", height=64, highlightbackground="#d1d5db", highlightthickness=1)
        topbar.pack(side=tk.TOP, fill=tk.X)
        topbar.grid_propagate(False)
        topbar.pack_propagate(False)

        topbar_inner = tk.Frame(topbar, bg="#f0f2f5")
        topbar_inner.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)

        # Logo
        logo_path = os.path.join(os.path.dirname(__file__), "templates", "Logo.png")
        try:
            from PIL import Image, ImageTk
            try:
                resample_method = Image.Resampling.LANCZOS
            except AttributeError:
                resample_method = 1
            logo_img_pil = Image.open(logo_path).resize((40, 40), resample_method)
            self.logo_img = ImageTk.PhotoImage(logo_img_pil)
            logo_label = tk.Label(topbar_inner, image=self.logo_img, bg="#f0f2f5")
            logo_label.pack(side=tk.LEFT, padx=(18, 8), pady=8)
        except Exception:
            logo_label = tk.Label(topbar_inner, text="", bg="#f0f2f5")
            logo_label.pack(side=tk.LEFT, padx=(18, 8), pady=8)

        # Başlık
        title_label = tk.Label(topbar_inner, text="Pin Force Analyzer", bg="#f0f2f5", fg="#22223b", font=("Segoe UI", 20, "bold"))
        title_label.pack(side=tk.LEFT, padx=(0, 16), pady=8)

        # Sağ butonlar
        topbar_btns = tk.Frame(topbar, bg="#f0f2f5")
        topbar_btns.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=0)
        
        def make_icon_btn(parent, text, tooltip, cmd):
            btn = tk.Button(parent, text=text, font=("Segoe UI Symbol", 16), bg="#e5e6e8", fg="#22223b", bd=0, relief=tk.FLAT, width=3, height=1, cursor="hand2", activebackground="#d1d5db", activeforeground="#22223b")
            btn.pack(side=tk.RIGHT, padx=6, pady=10)
            btn.bind("<Enter>", lambda e: self._show_status(tooltip))
            btn.bind("<Leave>", lambda e: self._show_status(""))
            btn.config(highlightthickness=0, command=cmd)
            return btn
            
        make_icon_btn(topbar_btns, "\u2139", "Hakkında", self.show_about)
        make_icon_btn(topbar_btns, "\u2699", "Ayarlar", self.open_settings)
        make_icon_btn(topbar_btns, "\U0001F4E4", "Raporu Dışa Aktar (CSV)", self.export_report)
        make_icon_btn(topbar_btns, "\U0001F4BE", "Grafiği Kaydet", self.save_plot)

        # Status bar
        self.status = tk.StringVar()
        status_bar = tk.Label(self, textvariable=self.status, anchor="w", bg="#e5e6e8", fg="#333", font=("Segoe UI", 10))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # Ana içerik alanı (Sol Panel: Grafik ve Dosya Seçimi, Sağ Panel: Detay ve Tolerans)
        main_container = tk.Frame(self, bg="#f5f6fa")
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Sol Panel (Genişlik oranı yüksek)
        left_panel = tk.Frame(main_container, bg="#f5f6fa")
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Dosya seçme alanı
        file_frame = ttk.Frame(left_panel)
        file_frame.pack(fill=tk.X, pady=(0, 10))
        file_label = ttk.Label(file_frame, text="Veri Dosyası:")
        file_label.pack(side=tk.LEFT, padx=(10, 5), pady=10)
        file_entry = ttk.Entry(file_frame, textvariable=self.filepath, width=50)
        file_entry.pack(side=tk.LEFT, padx=(0, 5), pady=10, fill=tk.X, expand=True)
        file_btn = ttk.Button(file_frame, text="Gözat...", command=self.select_file)
        file_btn.pack(side=tk.LEFT, padx=(0, 5), pady=10)
        analyze_btn = ttk.Button(file_frame, text="▶ Analiz Et", command=self.analyze_and_plot)
        analyze_btn.pack(side=tk.LEFT, padx=(0, 10), pady=10)

        # Grafik alanı
        self.plot_frame = ttk.Frame(left_panel)
        self.plot_frame.pack(fill=tk.BOTH, expand=True)

        # Sağ Panel (Sidebar - Detaylar, Limitler ve İstatistikler)
        right_panel = tk.Frame(main_container, bg="#f5f6fa", width=380)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False)
        right_panel.pack_propagate(False)

        # 1. Metrik Kartları (Dashboard)
        stats_frame = tk.LabelFrame(right_panel, text="📊 Süreç İstatistikleri", font=("Segoe UI", 11, "bold"), bg="#f5f6fa", fg="#22223b", padx=10, pady=10)
        stats_frame.pack(fill=tk.X, pady=(0, 10))

        self.lbl_total_strokes = tk.Label(stats_frame, text="Toplam Çakma: -", anchor="w", bg="#f5f6fa", fg="#22223b", font=("Segoe UI", 10))
        self.lbl_total_strokes.pack(fill=tk.X, pady=2)
        
        self.lbl_yield_rate = tk.Label(stats_frame, text="Başarı Oranı (Yield): -", anchor="w", bg="#f5f6fa", fg="#22223b", font=("Segoe UI", 10, "bold"))
        self.lbl_yield_rate.pack(fill=tk.X, pady=2)

        self.lbl_avg_peak = tk.Label(stats_frame, text="Ortalama Tepe Kuvveti: -", anchor="w", bg="#f5f6fa", fg="#22223b", font=("Segoe UI", 10))
        self.lbl_avg_peak.pack(fill=tk.X, pady=2)

        self.lbl_avg_energy = tk.Label(stats_frame, text="Ortalama Harcanan Enerji: -", anchor="w", bg="#f5f6fa", fg="#22223b", font=("Segoe UI", 10))
        self.lbl_avg_energy.pack(fill=tk.X, pady=2)

        # 2. Tolerans Limitleri
        limits_frame = tk.LabelFrame(right_panel, text="⚙️ Kalite Tolerans Limitleri", font=("Segoe UI", 11, "bold"), bg="#f5f6fa", fg="#22223b", padx=10, pady=10)
        limits_frame.pack(fill=tk.X, pady=(0, 10))

        # Peak limits grid
        lbl_p_min = tk.Label(limits_frame, text="Min Peak F. (N):", bg="#f5f6fa", fg="#22223b", font=("Segoe UI", 9))
        lbl_p_min.grid(row=0, column=0, sticky="w", pady=4)
        self.ent_p_min = ttk.Entry(limits_frame, textvariable=self.min_peak_val, width=10)
        self.ent_p_min.grid(row=0, column=1, sticky="w", padx=(5, 10))

        lbl_p_max = tk.Label(limits_frame, text="Max Peak F. (N):", bg="#f5f6fa", fg="#22223b", font=("Segoe UI", 9))
        lbl_p_max.grid(row=0, column=2, sticky="w", pady=4)
        self.ent_p_max = ttk.Entry(limits_frame, textvariable=self.max_peak_val, width=10)
        self.ent_p_max.grid(row=0, column=3, sticky="w", padx=(5, 0))

        # Energy limits grid
        lbl_e_min = tk.Label(limits_frame, text="Min Enerji (Nmm):", bg="#f5f6fa", fg="#22223b", font=("Segoe UI", 9))
        lbl_e_min.grid(row=1, column=0, sticky="w", pady=4)
        self.ent_e_min = ttk.Entry(limits_frame, textvariable=self.min_energy_val, width=10)
        self.ent_e_min.grid(row=1, column=1, sticky="w", padx=(5, 10))

        lbl_e_max = tk.Label(limits_frame, text="Max Enerji (Nmm):", bg="#f5f6fa", fg="#22223b", font=("Segoe UI", 9))
        lbl_e_max.grid(row=1, column=2, sticky="w", pady=4)
        self.ent_e_max = ttk.Entry(limits_frame, textvariable=self.max_energy_val, width=10)
        self.ent_e_max.grid(row=1, column=3, sticky="w", padx=(5, 0))

        btn_apply_limits = ttk.Button(limits_frame, text="Limitleri Uygula", command=self.apply_limits_cmd)
        btn_apply_limits.grid(row=2, column=0, columnspan=4, pady=(10, 0), sticky="ew")

        # 3. Veri Tablosu
        table_frame = tk.LabelFrame(right_panel, text="📋 Çakma Listesi ve Durumları", font=("Segoe UI", 11, "bold"), bg="#f5f6fa", fg="#22223b")
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("no", "peak", "energy", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("no", text="Çakma No")
        self.tree.heading("peak", text="Peak F. (N)")
        self.tree.heading("energy", text="Enerji (Nmm)")
        self.tree.heading("status", text="Durum")

        self.tree.column("no", width=70, anchor="center")
        self.tree.column("peak", width=80, anchor="center")
        self.tree.column("energy", width=95, anchor="center")
        self.tree.column("status", width=70, anchor="center")

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Tablo renk etiketleri
        self.tree.tag_configure("PASS", foreground="green", font=("Segoe UI", 9, "bold"))
        self.tree.tag_configure("FAIL", foreground="red", font=("Segoe UI", 9, "bold"))

        # Seçim eventi bağlama
        self.tree.bind("<<TreeviewSelect>>", self.on_table_select)

    def open_settings(self):
        settings_win = tk.Toplevel(self)
        settings_win.title("Ayarlar")
        settings_win.geometry("400x380")
        settings_win.resizable(False, False)
        settings_win.grab_set()

        theme_var = tk.StringVar(value=self.theme)
        tk.Label(settings_win, text="Tema:").pack(anchor="w", padx=20, pady=(20, 0))
        theme_frame = tk.Frame(settings_win)
        theme_frame.pack(anchor="w", padx=20)
        tk.Radiobutton(theme_frame, text="Açık", variable=theme_var, value="Açık").pack(side=tk.LEFT)
        tk.Radiobutton(theme_frame, text="Koyu", variable=theme_var, value="Koyu").pack(side=tk.LEFT)

        tk.Label(settings_win, text="Histogram Bin Sayısı:").pack(anchor="w", padx=20, pady=(15, 0))
        bin_var = tk.IntVar(value=self.hist_bins)
        tk.Spinbox(settings_win, from_=5, to=100, textvariable=bin_var, width=5).pack(anchor="w", padx=20)

        tk.Label(settings_win, text="Grafik Çizgi Kalınlığı:").pack(anchor="w", padx=20, pady=(15, 0))
        line_width_var = tk.DoubleVar(value=self.line_width)
        tk.Spinbox(settings_win, from_=0.5, to=5.0, increment=0.1, textvariable=line_width_var, width=5).pack(anchor="w", padx=20)

        tk.Label(settings_win, text="Histogram Rengi:").pack(anchor="w", padx=20, pady=(15, 0))
        hist_color_var = tk.StringVar(value=self.hist_color)
        tk.Entry(settings_win, textvariable=hist_color_var, width=15).pack(anchor="w", padx=20)

        def save_settings():
            self.theme = theme_var.get()
            self.hist_bins = bin_var.get()
            self.line_width = line_width_var.get()
            self.hist_color = hist_color_var.get()
            self.apply_theme()
            self.show_plots()
            messagebox.showinfo("Ayarlar", "Ayarlar başarıyla güncellendi!")
            settings_win.destroy()

        btn_frame = tk.Frame(settings_win)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=15, padx=15)
        save_btn = tk.Button(btn_frame, text="Kaydet", command=save_settings, bg="#4a90e2", fg="white", font=("Segoe UI", 11, "bold"), width=12)
        save_btn.pack(side=tk.RIGHT)

    def apply_theme(self):
        if self.theme == "Koyu":
            bg = "#23272e"
            fg = "#f5f6fa"
            entry_bg = "#2d333b"
        else:
            bg = "#f5f6fa"
            fg = "#22223b"
            entry_bg = "white"

        self.configure(bg=bg)
        # Basit bir döngü ile bazı temel bileşenleri güncelle
        for widget in self.winfo_children():
            if isinstance(widget, tk.Frame) and widget != self.nametowidget(self.winfo_children()[0]):  # topbar hariç
                widget.configure(bg=bg)

    def save_plot(self):
        if self.figure:
            grafikler_dir = os.path.join(os.path.dirname(__file__), "grafikler")
            if not os.path.exists(grafikler_dir):
                os.makedirs(grafikler_dir)
            file = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png"), ("SVG Vector", "*.svg"), ("Tüm Dosyalar", "*.*")], initialdir=grafikler_dir)
            if file:
                self.figure.savefig(file, dpi=150)
                messagebox.showinfo("Kaydedildi", f"Grafik başarıyla kaydedildi:\n{file}")
        else:
            messagebox.showwarning("Uyarı", "Kaydedilecek aktif bir analiz grafiği bulunmuyor!")

    def export_report(self):
        if not self.data:
            messagebox.showwarning("Uyarı", "Önce bir veri dosyası analiz etmelisiniz!")
            return
            
        p_limits, e_limits = self.get_current_limits()
        results = analyzer.evaluate_strokes(self.data, peak_limits=p_limits, energy_limits=e_limits)
        
        file = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Raporu", "*.csv")], title="Analiz Raporunu Kaydet")
        if not file:
            return
            
        try:
            total = len(results)
            passed = sum(1 for v in results.values() if v['status'] == "PASS")
            failed = total - passed
            yield_rate = (passed / total) * 100 if total > 0 else 0.0
            
            with open(file, 'w', encoding='utf-8') as f:
                f.write("# PIN FORCE ANALYZER ANALİZ RAPORU\n")
                f.write(f"# Dosya: {self.filepath.get()}\n")
                f.write(f"# Toplam Çakma: {total}\n")
                f.write(f"# Başarılı (PASS): {passed}\n")
                f.write(f"# Hatalı (FAIL): {failed}\n")
                f.write(f"# Başarı Oranı (Yield): %{yield_rate:.2f}\n\n")
                f.write("Çakma No;Tepe Kuvveti (N);Enerji (Nmm);Durum\n")
                
                for k, v in sorted(results.items()):
                    f.write(f"{k};{v['peak_force']:.2f};{v['energy']:.2f};{v['status']}\n")
            
            messagebox.showinfo("Başarılı", f"Rapor başarıyla kaydedildi:\n{file}")
        except Exception as e:
            messagebox.showerror("Hata", f"Rapor yazılırken bir hata oluştu:\n{e}")

    def _show_status(self, msg):
        self.status.set(msg)

    def select_file(self):
        example_data_dir = os.path.join(os.path.dirname(__file__), "example_data")
        filename = filedialog.askopenfilename(title="Veri Dosyası Seç", filetypes=[("Veri Dosyaları", "*.txt *.csv"), ("Tüm Dosyalar", "*.*")], initialdir=example_data_dir)
        if filename:
            self.filepath.set(filename)

    def get_current_limits(self):
        try:
            min_p = float(self.min_peak_val.get()) if self.min_peak_val.get().strip() else None
            max_p = float(self.max_peak_val.get()) if self.max_peak_val.get().strip() else None
            min_e = float(self.min_energy_val.get()) if self.min_energy_val.get().strip() else None
            max_e = float(self.max_energy_val.get()) if self.max_energy_val.get().strip() else None
            return (min_p, max_p), (min_e, max_e)
        except ValueError:
            messagebox.showwarning("Limit Hatası", "Lütfen limit alanlarına geçerli sayısal değerler giriniz!")
            return (None, None), (None, None)

    def apply_limits_cmd(self):
        if not self.data:
            messagebox.showwarning("Uyarı", "Limitlerin uygulanabilmesi için önce veri dosyası analiz edilmelidir!")
            return
        self.highlighted_stroke = None
        self.update_analysis_dashboard()
        self.show_plots()
        self._show_status("Limitler uygulandı ve grafikler güncellendi.")

    def analyze_and_plot(self):
        filepath = self.filepath.get()
        if not os.path.isfile(filepath):
            messagebox.showerror("Dosya Hatası", "Seçilen dosya bulunamadı!")
            return
        try:
            self.data = analyzer.read_pin_data(filepath)
            if not self.data:
                messagebox.showwarning("Veri Hatası", "Veri dosyasında analiz edilecek geçerli veri bulunamadı!")
                return
            
            # Seçili çakmayı sıfırla
            self.highlighted_stroke = None
            
            # Arayüz kartlarını ve tabloyu güncelle
            self.update_analysis_dashboard()
            self.show_plots()
            self._show_status("Dosya başarıyla analiz edildi.")
        except Exception as e:
            messagebox.showerror("Analiz Hatası", f"Veri okunurken hata oluştu:\n{e}")

    def update_analysis_dashboard(self):
        p_limits, e_limits = self.get_current_limits()
        results = analyzer.evaluate_strokes(self.data, peak_limits=p_limits, energy_limits=e_limits)
        
        # 1. İstatistikleri hesapla
        total = len(results)
        if total == 0:
            return
            
        passed = sum(1 for v in results.values() if v['status'] == "PASS")
        yield_rate = (passed / total) * 100
        
        peaks = [v['peak_force'] for v in results.values() if not np.isnan(v['peak_force'])]
        energies = [v['energy'] for v in results.values() if not np.isnan(v['energy'])]
        
        avg_peak = np.mean(peaks) if peaks else 0.0
        avg_energy = np.mean(energies) if energies else 0.0
        
        # 2. Metrik kartlarını güncelle
        self.lbl_total_strokes.config(text=f"Toplam Çakma: {total}")
        self.lbl_yield_rate.config(text=f"Başarı Oranı (Yield): %{yield_rate:.1f}", fg="green" if yield_rate > 90 else "orange" if yield_rate > 70 else "red")
        self.lbl_avg_peak.config(text=f"Ortalama Tepe Kuvveti: {avg_peak:.1f} N")
        self.lbl_avg_energy.config(text=f"Ortalama Harcanan Enerji: {avg_energy:.1f} N·mm")

        # 3. Tabloyu güncelle
        # Eski kayıtları sil
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        for k, v in sorted(results.items()):
            self.tree.insert("", tk.END, iid=k, values=(k, f"{v['peak_force']:.1f}", f"{v['energy']:.1f}", v['status']), tags=(v['status'],))

    def show_plots(self):
        # Önce eski grafiği temizle
        for widget in self.plot_frame.winfo_children():
            widget.destroy()
            
        p_limits, e_limits = self.get_current_limits()
        
        # Yeni Matplotlib figürünü oluştur
        fig = Figure(figsize=(12, 6.5), dpi=100)
        
        # Matplotlib grafikleri için matris stili
        import matplotlib as mpl
        mpl.rcParams.update({
            'axes.facecolor': '#ffffff',
            'axes.edgecolor': '#cccccc',
            'figure.facecolor': '#f5f6fa',
            'grid.color': '#eeeeee',
        })
        
        analyzer.draw_plots_on_figure(
            fig, self.data,
            peak_limits=p_limits,
            energy_limits=e_limits,
            highlighted_stroke=self.highlighted_stroke,
            hist_bins=self.hist_bins,
            hist_color=self.hist_color,
            line_width=self.line_width
        )
        
        self.figure = fig
        self.canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def on_table_select(self, event):
        selected_items = self.tree.selection()
        if selected_items:
            # Seçilen çakma nosunu al
            self.highlighted_stroke = int(selected_items[0])
            self.show_plots()

    def show_about(self):
        about_text = (
            "Pin Force Analyzer\n"
            "Sürüm: 2.0 (Profesyonel Sürüm)\n"
            "Geliştirici: Melih Arslan & AI Partner\n\n"
            "Pim çakma kuvvet ve derinlik eğrilerini analiz eden, kalite kontrol standartlarında (PASS/FAIL) değerlendirme yapabilen ve detaylı istatistik raporu sunan mühendislik uygulamasıdır."
        )
        messagebox.showinfo("Hakkında", about_text)


# ===================== PYQT5 MODERN ARAYÜZÜ =====================
try:
    from PyQt5 import QtWidgets, QtGui, QtCore
    PYQT5_AVAILABLE = True
except ImportError:
    PYQT5_AVAILABLE = False

if PYQT5_AVAILABLE:
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
    
    class ModernMainWindow(QtWidgets.QMainWindow):
        def __init__(self):
            super().__init__()
            # Ayarlar için varsayılanlar
            self.theme = "Açık"
            self.hist_bins = 30
            self.default_file = "example_data/fake_pin_data.txt"
            self.line_width = 1.5
            self.hist_color = "orange"
            self.highlighted_stroke = None
            self.data = None
            
            # Limit Tanımlamaları
            self.min_peak_limit = 40.0
            self.max_peak_limit = 60.0
            self.min_energy_limit = 50.0
            self.max_energy_limit = 120.0

            self.setWindowTitle("Pin Force Analyzer (PyQt5)")
            self.setMinimumSize(1400, 850)
            
            base_dir = os.path.dirname(__file__)
            logo_path = os.path.join(base_dir, "templates", "Logo.png")
            self.setWindowIcon(QtGui.QIcon(logo_path))
            
            # Custom font
            QtGui.QFontDatabase.addApplicationFont(os.path.join(base_dir, "templates", "Segoe UI.ttf"))
            self.setFont(QtGui.QFont("Segoe UI", 9))
            
            self._build_ui(logo_path)
            self.apply_qt_theme()
            
            # Varsayılan dosyayı otomatik analiz et
            self.file_entry.setText(self.default_file)
            QtCore.QTimer.singleShot(500, self.analyze_action)

        def _build_ui(self, logo_path):
            central = QtWidgets.QWidget()
            self.setCentralWidget(central)
            
            main_layout = QtWidgets.QVBoxLayout(central)
            main_layout.setContentsMargins(0, 0, 0, 0)
            main_layout.setSpacing(0)

            # 1. Üst Bar
            topbar = QtWidgets.QFrame()
            topbar.setObjectName("topbar")
            topbar.setFixedHeight(64)
            topbar.setStyleSheet("background: #f0f2f5; border-bottom: 1px solid #d1d5db;")
            topbar_layout = QtWidgets.QHBoxLayout(topbar)
            topbar_layout.setContentsMargins(20, 0, 20, 0)
            
            # Logo ve Başlık
            logo_label = QtWidgets.QLabel()
            logo_pix = QtGui.QPixmap(logo_path).scaled(40, 40, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
            logo_label.setPixmap(logo_pix)
            topbar_layout.addWidget(logo_label)
            
            title_label = QtWidgets.QLabel("<b>Pin Force Analyzer</b> <span style='font-size:12px; color:#555;'>v2.0</span>")
            title_label.setStyleSheet("font-size: 20px; color: #22223b; margin-left: 10px;")
            topbar_layout.addWidget(title_label)
            topbar_layout.addStretch(1)
            
            # Üst Bar Butonları
            def make_btn(text, tooltip, slot):
                btn = QtWidgets.QPushButton(text)
                btn.setFixedSize(160, 36)
                btn.setStyleSheet("background:#e5e6e8; border-radius:6px; font-weight:bold; color:#22223b;")
                btn.setToolTip(tooltip)
                btn.clicked.connect(slot)
                return btn
                
            self.btn_export = make_btn("📊 Raporu Kaydet (CSV)", "Tablodaki verileri CSV olarak kaydet", self.export_report_action)
            self.btn_save_plot = make_btn("💾 Grafiği Kaydet", "Grafiği PNG/SVG olarak kaydet", self.save_plot_action)
            self.btn_settings = make_btn("⚙️ Ayarlar", "Uygulama ayarlarını aç", self.settings_action)
            self.btn_about = make_btn("ℹ️ Hakkında", "Program hakkında bilgi", self.about_action)
            
            topbar_layout.addWidget(self.btn_export)
            topbar_layout.addWidget(self.btn_save_plot)
            topbar_layout.addWidget(self.btn_settings)
            topbar_layout.addWidget(self.btn_about)
            
            main_layout.addWidget(topbar)

            # 2. Ana Çalışma Alanı (Yatay Bölme)
            workspace = QtWidgets.QWidget()
            workspace_layout = QtWidgets.QHBoxLayout(workspace)
            workspace_layout.setContentsMargins(15, 15, 15, 15)
            workspace_layout.setSpacing(15)
            
            # Sol Panel: Dosya Seçici ve Matplotlib Canvas
            left_panel = QtWidgets.QWidget()
            left_layout = QtWidgets.QVBoxLayout(left_panel)
            left_layout.setContentsMargins(0, 0, 0, 0)
            left_layout.setSpacing(10)
            
            # Dosya Seçme Kutusu
            file_box = QtWidgets.QHBoxLayout()
            file_label = QtWidgets.QLabel("Veri Dosyası:")
            file_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #22223b;")
            self.file_entry = QtWidgets.QLineEdit()
            self.file_entry.setFixedHeight(32)
            
            btn_browse = QtWidgets.QPushButton("Gözat...")
            btn_browse.setFixedSize(90, 32)
            btn_browse.clicked.connect(self.browse_action)
            
            btn_analyze = QtWidgets.QPushButton("▶ Analiz Et")
            btn_analyze.setFixedSize(110, 32)
            btn_analyze.setStyleSheet("background:#4a90e2; color:white; font-weight:bold;")
            btn_analyze.clicked.connect(self.analyze_action)
            
            file_box.addWidget(file_label)
            file_box.addWidget(self.file_entry)
            file_box.addWidget(btn_browse)
            file_box.addWidget(btn_analyze)
            left_layout.addLayout(file_box)
            
            # Grafik Alanı (Canvas)
            self.plot_container = QtWidgets.QVBoxLayout()
            self.plot_widget = QtWidgets.QWidget()
            self.plot_widget.setLayout(self.plot_container)
            self.plot_widget.setStyleSheet("background-color: white; border: 1px solid #d1d5db; border-radius: 8px;")
            left_layout.addWidget(self.plot_widget, stretch=1)
            
            workspace_layout.addWidget(left_panel, stretch=3)

            # Sağ Panel: Sidebar (İstatistik kartları + limitler + veri tablosu)
            self.sidebar = QtWidgets.QWidget()
            self.sidebar.setFixedWidth(380)
            sidebar_layout = QtWidgets.QVBoxLayout(self.sidebar)
            sidebar_layout.setContentsMargins(0, 0, 0, 0)
            sidebar_layout.setSpacing(15)

            # A. İstatistik Kartları (Dashboard)
            stats_box = QtWidgets.QGroupBox("📊 Süreç İstatistikleri")
            stats_box.setStyleSheet("font-weight: bold; font-size:12px; color: #22223b;")
            stats_layout = QtWidgets.QVBoxLayout(stats_box)
            stats_layout.setContentsMargins(12, 12, 12, 12)
            stats_layout.setSpacing(6)
            
            self.lbl_total = QtWidgets.QLabel("Toplam Çakma: -")
            self.lbl_total.setStyleSheet("font-weight: normal; font-size:13px;")
            self.lbl_yield = QtWidgets.QLabel("Başarı Oranı (Yield): -")
            self.lbl_yield.setStyleSheet("font-weight: bold; font-size:13px;")
            self.lbl_peak_avg = QtWidgets.QLabel("Ortalama Tepe Kuvveti: -")
            self.lbl_peak_avg.setStyleSheet("font-weight: normal; font-size:13px;")
            self.lbl_energy_avg = QtWidgets.QLabel("Ortalama Harcanan Enerji: -")
            self.lbl_energy_avg.setStyleSheet("font-weight: normal; font-size:13px;")
            
            stats_layout.addWidget(self.lbl_total)
            stats_layout.addWidget(self.lbl_yield)
            stats_layout.addWidget(self.lbl_peak_avg)
            stats_layout.addWidget(self.lbl_energy_avg)
            sidebar_layout.addWidget(stats_box)

            # B. Tolerans Limitleri
            limits_box = QtWidgets.QGroupBox("⚙️ Kalite Tolerans Limitleri")
            limits_box.setStyleSheet("font-weight: bold; font-size:12px; color: #22223b;")
            limits_layout = QtWidgets.QGridLayout(limits_box)
            limits_layout.setContentsMargins(12, 12, 12, 12)
            limits_layout.setSpacing(8)
            
            limits_layout.addWidget(QtWidgets.QLabel("Min Peak (N):"), 0, 0)
            self.spn_p_min = QtWidgets.QDoubleSpinBox()
            self.spn_p_min.setRange(0, 10000)
            self.spn_p_min.setValue(self.min_peak_limit)
            limits_layout.addWidget(self.spn_p_min, 0, 1)

            limits_layout.addWidget(QtWidgets.QLabel("Max Peak (N):"), 0, 2)
            self.spn_p_max = QtWidgets.QDoubleSpinBox()
            self.spn_p_max.setRange(0, 10000)
            self.spn_p_max.setValue(self.max_peak_limit)
            limits_layout.addWidget(self.spn_p_max, 0, 3)

            limits_layout.addWidget(QtWidgets.QLabel("Min Enerji (Nmm):"), 1, 0)
            self.spn_e_min = QtWidgets.QDoubleSpinBox()
            self.spn_e_min.setRange(0, 100000)
            self.spn_e_min.setValue(self.min_energy_limit)
            limits_layout.addWidget(self.spn_e_min, 1, 1)

            limits_layout.addWidget(QtWidgets.QLabel("Max Enerji (Nmm):"), 1, 2)
            self.spn_e_max = QtWidgets.QDoubleSpinBox()
            self.spn_e_max.setRange(0, 100000)
            self.spn_e_max.setValue(self.max_energy_limit)
            limits_layout.addWidget(self.spn_e_max, 1, 3)
            
            btn_apply = QtWidgets.QPushButton("Limitleri Uygula")
            btn_apply.setStyleSheet("background:#2a9d8f; color:white; font-weight:bold; height:28px;")
            btn_apply.clicked.connect(self.apply_limits_action)
            limits_layout.addWidget(btn_apply, 2, 0, 1, 4)
            sidebar_layout.addWidget(limits_box)

            # C. Çakma Listesi (Tablo)
            table_box = QtWidgets.QGroupBox("📋 Çakma Listesi ve Durumları")
            table_box.setStyleSheet("font-weight: bold; font-size:12px; color: #22223b;")
            table_layout = QtWidgets.QVBoxLayout(table_box)
            table_layout.setContentsMargins(6, 6, 6, 6)
            
            self.table = QtWidgets.QTableWidget()
            self.table.setColumnCount(4)
            self.table.setHorizontalHeaderLabels(["Çakma No", "Peak F. (N)", "Enerji (Nmm)", "Durum"])
            self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
            self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
            self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
            self.table.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
            self.table.itemSelectionChanged.connect(self.table_selection_changed)
            
            table_layout.addWidget(self.table)
            sidebar_layout.addWidget(table_box)

            workspace_layout.addWidget(self.sidebar, stretch=0)
            main_layout.addWidget(workspace)
            
            # Status Bar
            self.status_bar = QtWidgets.QStatusBar()
            self.status_bar.showMessage("Hazır")
            self.status_bar.setStyleSheet("background: #e5e6e8; color: #333;")
            main_layout.addWidget(self.status_bar)

        def browse_action(self):
            example_data_dir = os.path.join(os.path.dirname(__file__), "example_data")
            file_path, _ = QtWidgets.QFileDialog.getOpenFileName(None, "Veri Dosyası Seç", example_data_dir, "Veri Dosyaları (*.txt *.csv);;Tüm Dosyalar (*)")
            if file_path:
                self.file_entry.setText(file_path)

        def analyze_action(self):
            file_path = self.file_entry.text()
            if not file_path or not os.path.isfile(file_path):
                QtWidgets.QMessageBox.warning(self, "Dosya Hatası", "Geçerli bir dosya seçiniz!")
                return
            try:
                self.data = analyzer.read_pin_data(file_path)
                if not self.data:
                    QtWidgets.QMessageBox.warning(self, "Veri Hatası", "Veri dosyasında analiz edilecek geçerli veri bulunamadı!")
                    return
                
                self.highlighted_stroke = None
                self.update_dashboard()
                self.draw_plots()
                self.status_bar.showMessage("Analiz ve çizim başarıyla tamamlandı.", 4000)
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Analiz Hatası", f"Veri okunurken hata oluştu:\n{e}")

        def apply_limits_action(self):
            if self.data is None:
                QtWidgets.QMessageBox.warning(self, "Uyarı", "Önce bir veri dosyası analiz etmelisiniz!")
                return
            self.min_peak_limit = self.spn_p_min.value()
            self.max_peak_limit = self.spn_p_max.value()
            self.min_energy_limit = self.spn_e_min.value()
            self.max_energy_limit = self.spn_e_max.value()
            
            self.highlighted_stroke = None
            self.update_dashboard()
            self.draw_plots()
            self.status_bar.showMessage("Limit değerleri güncellendi.", 4000)

        def update_dashboard(self):
            # Limitleri al
            p_limits = (self.min_peak_limit, self.max_peak_limit)
            e_limits = (self.min_energy_limit, self.max_energy_limit)
            
            # Sonuçları değerlendir
            results = analyzer.evaluate_strokes(self.data, peak_limits=p_limits, energy_limits=e_limits)
            
            # İstatistikleri hesapla
            total = len(results)
            if total == 0:
                return
                
            passed = sum(1 for v in results.values() if v['status'] == "PASS")
            yield_rate = (passed / total) * 100
            
            peaks = [v['peak_force'] for v in results.values() if not np.isnan(v['peak_force'])]
            energies = [v['energy'] for v in results.values() if not np.isnan(v['energy'])]
            
            avg_peak = np.mean(peaks) if peaks else 0.0
            avg_energy = np.mean(energies) if energies else 0.0
            
            # Metrikleri güncelle
            self.lbl_total.setText(f"Toplam Çakma: {total}")
            self.lbl_yield.setText(f"Başarı Oranı (Yield): %{yield_rate:.1f}")
            if yield_rate > 90:
                self.lbl_yield.setStyleSheet("font-weight: bold; font-size:13px; color: green;")
            elif yield_rate > 70:
                self.lbl_yield.setStyleSheet("font-weight: bold; font-size:13px; color: darkorange;")
            else:
                self.lbl_yield.setStyleSheet("font-weight: bold; font-size:13px; color: red;")
                
            self.lbl_peak_avg.setText(f"Ortalama Tepe Kuvveti: {avg_peak:.1f} N")
            self.lbl_energy_avg.setText(f"Ortalama Harcanan Enerji: {avg_energy:.1f} N·mm")

            # Tabloyu güncelle
            self.table.setRowCount(0)
            for row_idx, (k, v) in enumerate(sorted(results.items())):
                self.table.insertRow(row_idx)
                
                # Sütun hücrelerini ekle
                item_no = QtWidgets.QTableWidgetItem(str(k))
                item_no.setTextAlignment(QtCore.Qt.AlignCenter)
                
                item_peak = QtWidgets.QTableWidgetItem(f"{v['peak_force']:.1f}")
                item_peak.setTextAlignment(QtCore.Qt.AlignCenter)
                
                item_energy = QtWidgets.QTableWidgetItem(f"{v['energy']:.1f}")
                item_energy.setTextAlignment(QtCore.Qt.AlignCenter)
                
                item_status = QtWidgets.QTableWidgetItem(v['status'])
                item_status.setTextAlignment(QtCore.Qt.AlignCenter)
                
                # Duruma göre renklendirme
                if v['status'] == "PASS":
                    item_status.setForeground(QtGui.QColor("green"))
                    item_status.setFont(QtGui.QFont("Segoe UI", 9, QtGui.QFont.Bold))
                else:
                    item_status.setForeground(QtGui.QColor("red"))
                    item_status.setFont(QtGui.QFont("Segoe UI", 9, QtGui.QFont.Bold))
                    
                self.table.setItem(row_idx, 0, item_no)
                self.table.setItem(row_idx, 1, item_peak)
                self.table.setItem(row_idx, 2, item_energy)
                self.table.setItem(row_idx, 3, item_status)

        def draw_plots(self):
            # Canvas temizleme ve çizme
            for i in reversed(range(self.plot_container.count())): 
                self.plot_container.itemAt(i).widget().setParent(None)
                
            p_limits = (self.min_peak_limit, self.max_peak_limit)
            e_limits = (self.min_energy_limit, self.max_energy_limit)
            
            fig = Figure(figsize=(12, 6.5), dpi=100)
            
            # Matplotlib stilleri
            import matplotlib as mpl
            if self.theme == "Koyu":
                mpl.rcParams.update({
                    'axes.facecolor': '#23272e',
                    'axes.edgecolor': '#444444',
                    'axes.labelcolor': '#f5f6fa',
                    'figure.facecolor': '#23272e',
                    'xtick.color': '#f5f6fa',
                    'ytick.color': '#f5f6fa',
                    'text.color': '#f5f6fa',
                    'legend.facecolor': '#23272e',
                    'legend.edgecolor': '#444444',
                })
            else:
                mpl.rcParams.update({
                    'axes.facecolor': '#ffffff',
                    'axes.edgecolor': '#cccccc',
                    'axes.labelcolor': '#22223b',
                    'figure.facecolor': '#ffffff',
                    'xtick.color': '#22223b',
                    'ytick.color': '#22223b',
                    'text.color': '#22223b',
                    'legend.facecolor': '#ffffff',
                    'legend.edgecolor': '#d1d5db',
                })

            analyzer.draw_plots_on_figure(
                fig, self.data,
                peak_limits=p_limits,
                energy_limits=e_limits,
                highlighted_stroke=self.highlighted_stroke,
                hist_bins=self.hist_bins,
                hist_color=self.hist_color,
                line_width=self.line_width
            )
            
            self.plot_canvas = FigureCanvas(fig)
            self.plot_container.addWidget(self.plot_canvas)
            self.plot_canvas.draw()

        def table_selection_changed(self):
            selected_ranges = self.table.selectedRanges()
            if selected_ranges:
                row = selected_ranges[0].topRow()
                stroke_item = self.table.item(row, 0)
                if stroke_item:
                    self.highlighted_stroke = int(stroke_item.text())
                    self.draw_plots()

        def export_report_action(self):
            if self.data is None:
                QtWidgets.QMessageBox.warning(self, "Uyarı", "Önce bir veri dosyası analiz etmelisiniz!")
                return
            p_limits = (self.min_peak_limit, self.max_peak_limit)
            e_limits = (self.min_energy_limit, self.max_energy_limit)
            results = analyzer.evaluate_strokes(self.data, peak_limits=p_limits, energy_limits=e_limits)
            
            grafikler_dir = os.path.join(os.path.dirname(__file__), "grafikler")
            file_path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Analiz Raporunu Kaydet", grafikler_dir, "CSV Files (*.csv)")
            if not file_path:
                return
                
            try:
                total = len(results)
                passed = sum(1 for v in results.values() if v['status'] == "PASS")
                failed = total - passed
                yield_rate = (passed / total) * 100 if total > 0 else 0.0
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("# PIN FORCE ANALYZER ANALİZ RAPORU\n")
                    f.write(f"# Dosya: {self.file_entry.text()}\n")
                    f.write(f"# Toplam Çakma: {total}\n")
                    f.write(f"# Başarılı (PASS): {passed}\n")
                    f.write(f"# Hatalı (FAIL): {failed}\n")
                    f.write(f"# Başarı Oranı (Yield): %{yield_rate:.2f}\n\n")
                    f.write("Çakma No;Tepe Kuvveti (N);Enerji (Nmm);Durum\n")
                    
                    for k, v in sorted(results.items()):
                        f.write(f"{k};{v['peak_force']:.2f};{v['energy']:.2f};{v['status']}\n")
                
                QtWidgets.QMessageBox.information(self, "Başarılı", f"Rapor başarıyla kaydedildi:\n{file_path}")
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Hata", f"Rapor yazılırken bir hata oluştu:\n{e}")

        def save_plot_action(self):
            if hasattr(self, 'plot_canvas') and self.plot_canvas is not None:
                grafikler_dir = os.path.join(os.path.dirname(__file__), "grafikler")
                file_path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Grafiği Kaydet", grafikler_dir, "PNG Files (*.png);;SVG Files (*.svg);;All Files (*)")
                if file_path:
                    fig = self.plot_canvas.figure
                    fig.savefig(file_path, dpi=150)
                    QtWidgets.QMessageBox.information(self, "Kaydedildi", f"Grafik başarıyla kaydedildi:\n{file_path}")
            else:
                QtWidgets.QMessageBox.warning(self, "Uyarı", "Kaydedilecek bir grafik yok!")

        def settings_action(self):
            dlg = QtWidgets.QDialog(self)
            dlg.setWindowTitle("Ayarlar")
            dlg.setFixedSize(380, 360)
            layout = QtWidgets.QVBoxLayout(dlg)
            
            layout.addWidget(QtWidgets.QLabel("Tema:"))
            theme_combo = QtWidgets.QComboBox()
            theme_combo.addItems(["Açık", "Koyu"])
            theme_combo.setCurrentText(self.theme)
            layout.addWidget(theme_combo)
            
            layout.addWidget(QtWidgets.QLabel("Histogram Bin Sayısı:"))
            bin_spin = QtWidgets.QSpinBox()
            bin_spin.setRange(5, 100)
            bin_spin.setValue(self.hist_bins)
            layout.addWidget(bin_spin)
            
            layout.addWidget(QtWidgets.QLabel("Grafik Çizgi Kalınlığı:"))
            line_width_spin = QtWidgets.QDoubleSpinBox()
            line_width_spin.setRange(0.5, 5.0)
            line_width_spin.setSingleStep(0.1)
            line_width_spin.setValue(self.line_width)
            layout.addWidget(line_width_spin)
            
            layout.addWidget(QtWidgets.QLabel("Histogram Rengi:"))
            hist_color_edit = QtWidgets.QLineEdit(self.hist_color)
            layout.addWidget(hist_color_edit)
            
            save_btn = QtWidgets.QPushButton("Ayarları Kaydet")
            save_btn.setStyleSheet("background:#4a90e2; color:white; font-weight:bold; height:32px;")
            
            def save_settings():
                self.theme = theme_combo.currentText()
                self.hist_bins = bin_spin.value()
                self.line_width = line_width_spin.value()
                self.hist_color = hist_color_edit.text()
                self.apply_qt_theme()
                self.draw_plots()
                dlg.accept()
                
            save_btn.clicked.connect(save_settings)
            layout.addWidget(save_btn)
            dlg.exec_()

        def about_action(self):
            QtWidgets.QMessageBox.information(
                self, "Hakkında", 
                "Pin Force Analyzer\n"
                "Sürüm: 2.0 (Profesyonel Sürüm)\n"
                "Geliştirici: Melih Arslan & AI Partner\n\n"
                "Pim çakma kuvvet ve yol grafiklerini analiz eder, tolerans limitlerine göre kalite değerlendirmesi yapar ve CSV formatında raporlama sunar."
            )

        def apply_qt_theme(self):
            dark_qss = '''
            QWidget { background: #23272e; color: #f5f6fa; }
            QFrame#topbar { background: #1c1f24; border-bottom: 1px solid #333333; }
            QGroupBox { border: 1px solid #444444; border-radius: 8px; margin-top: 12px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px 0 3px; }
            QPushButton { background: #2d333b; color: #f5f6fa; border: 1px solid #444444; border-radius: 6px; font-weight: bold; }
            QPushButton:hover { background: #4a90e2; color: white; border: 1px solid #4a90e2; }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QTableWidget {
                background: #1c1f24; color: #f5f6fa; border: 1px solid #444444; border-radius: 4px; padding: 2px 4px; }
            QTableWidget::item:selected { background-color: #3b5998; color: white; }
            QHeaderView::section { background-color: #2d333b; color: #f5f6fa; border: 1px solid #444444; }
            QLabel { color: #f5f6fa; }
            '''
            
            light_qss = '''
            QWidget { background: #f5f6fa; color: #22223b; }
            QFrame#topbar { background: #f0f2f5; border-bottom: 1px solid #d1d5db; }
            QGroupBox { border: 1px solid #cccccc; border-radius: 8px; margin-top: 12px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px 0 3px; }
            QPushButton { background: #e5e6e8; color: #22223b; border: 1px solid #cccccc; border-radius: 6px; font-weight: bold; }
            QPushButton:hover { background: #4a90e2; color: white; border: 1px solid #4a90e2; }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QTableWidget {
                background: white; color: #22223b; border: 1px solid #cccccc; border-radius: 4px; padding: 2px 4px; }
            QTableWidget::item:selected { background-color: #a5c4f7; color: #22223b; }
            QHeaderView::section { background-color: #e5e6e8; color: #22223b; border: 1px solid #cccccc; }
            QLabel { color: #22223b; }
            '''
            if self.theme == 'Koyu':
                self.setStyleSheet(dark_qss)
                # Üst barı özel renklendirelim
                topbar = self.findChild(QtWidgets.QFrame, "topbar")
                if topbar:
                    topbar.setStyleSheet("background: #1c1f24; border-bottom: 1px solid #333;")
            else:
                self.setStyleSheet(light_qss)
                topbar = self.findChild(QtWidgets.QFrame, "topbar")
                if topbar:
                    topbar.setStyleSheet("background: #f0f2f5; border-bottom: 1px solid #d1d5db;")

# ===================== BAŞLATICI (SAFE LAUNCHER) =====================
if __name__ == "__main__":
    if PYQT5_AVAILABLE:
        try:
            app = QtWidgets.QApplication(sys.argv)
            win = ModernMainWindow()
            win.show()
            sys.exit(app.exec_())
        except Exception as e:
            # PyQt5 başlatılırken hata çıkarsa otomatik olarak Tkinter'a geç
            print(f"PyQt5 arayüzü başlatılamadı, Tkinter sürümüne geçiliyor. Hata: {e}", file=sys.stderr)
            app = PinForceAnalyzerApp()
            app.mainloop()
    else:
        # PyQt5 yüklü değilse direkt Tkinter arayüzünü çalıştır
        app = PinForceAnalyzerApp()
        app.mainloop()
