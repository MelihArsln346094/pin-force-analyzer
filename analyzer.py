import numpy as np
import matplotlib.pyplot as plt
import os

def read_pin_data(filepath):
    """
    Sahte veya gerçek veri dosyasını okur. Hem virgül ',' hem de noktalı virgül ';' destekler.
    Her çakma için zaman, yol ve kuvvet verilerini döndürür.
    Dönüş: dict: {cakma_no: {'zaman': [...], 'yol': [...], 'kuvvet': [...]}}
    """
    data = {}
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dosya bulunamadı: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as f:
        for line_no, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Hem virgül hem de noktalı virgül ayracı desteği
            parts = line.split(';') if ';' in line else line.split(',')
            if len(parts) != 4:
                # Bozuk satırları sessizce atla ama logla
                continue
            
            try:
                cakma_no, zaman, yol, kuvvet = map(float, parts)
                cakma_no = int(cakma_no)
            except ValueError:
                # Sayısal olmayan hatalı satırları atla
                continue

            if cakma_no not in data:
                data[cakma_no] = {'zaman': [], 'yol': [], 'kuvvet': []}
            data[cakma_no]['zaman'].append(zaman)
            data[cakma_no]['yol'].append(yol)
            data[cakma_no]['kuvvet'].append(kuvvet)
            
    return data

def get_peak_forces(data):
    """
    Her çakma için tepe (maksimum) kuvveti döndürür.
    Dönüş: dict: {cakma_no: max_force}
    """
    return {k: max(v['kuvvet']) if v['kuvvet'] else np.nan for k, v in data.items()}

def get_energies(data):
    """
    Her çakma için harcanan enerjiyi (kuvvet-yol integrali) döndürür.
    Dönüş: dict: {cakma_no: enerji}
    """
    return {k: np.trapz(v['kuvvet'], v['yol']) if v['kuvvet'] and v['yol'] else np.nan for k, v in data.items()}

def evaluate_strokes(data, peak_limits=None, energy_limits=None):
    """
    Belirlenen tepe kuvveti ve enerji limitlerine göre çakmaları değerlendirir.
    peak_limits: (min_val, max_val) veya None
    energy_limits: (min_val, max_val) veya None
    Dönüş: dict: {cakma_no: {'peak_force': f, 'energy': e, 'status': 'PASS'/'FAIL'}}
    """
    peaks = get_peak_forces(data)
    energies = get_energies(data)
    results = {}
    
    for k in data.keys():
        peak = peaks.get(k, np.nan)
        energy = energies.get(k, np.nan)
        status = "PASS"
        
        # Limit kontrolü
        if peak_limits:
            min_p, max_p = peak_limits
            if (min_p is not None and not np.isnan(peak) and peak < min_p) or \
               (max_p is not None and not np.isnan(peak) and peak > max_p):
                status = "FAIL"
                
        if energy_limits and status == "PASS":
            min_e, max_e = energy_limits
            if (min_e is not None and not np.isnan(energy) and energy < min_e) or \
               (max_e is not None and not np.isnan(energy) and energy > max_e):
                status = "FAIL"
                
        results[k] = {
            'peak_force': peak,
            'energy': energy,
            'status': status
        }
    return results

def draw_plots_on_figure(fig, data, peak_limits=None, energy_limits=None, highlighted_stroke=None, hist_bins=30, hist_color="orange", line_width=1.5):
    """
    Verilen matplotlib Figure nesnesi üzerine 4'lü analiz grafiklerini çizer.
    Hem Tkinter hem de PyQt5 arayüzü ile uyumludur.
    """
    fig.clear()
    ax1 = fig.add_subplot(2, 2, 1)
    ax2 = fig.add_subplot(2, 2, 2)
    ax3 = fig.add_subplot(2, 2, 3)
    ax4 = fig.add_subplot(2, 2, 4)

    if not data:
        for ax in [ax1, ax2, ax3, ax4]:
            ax.text(0.5, 0.5, 'Veri yok veya yüklenmedi', ha='center', va='center')
        fig.tight_layout()
        return

    # --- Otomatik grid aralıkları ---
    all_yol = np.concatenate([d['yol'] for d in data.values() if len(d['yol']) > 1])
    all_zaman = np.concatenate([d['zaman'] for d in data.values() if len(d['zaman']) > 1])
    
    yol_grid = np.linspace(all_yol.min(), all_yol.max(), 200) if len(all_yol) > 0 else np.linspace(0, 10, 100)
    zaman_grid = np.linspace(all_zaman.min(), all_zaman.max(), 200) if len(all_zaman) > 0 else np.linspace(0, 5, 100)

    # 1. Kuvvet-Yol Grafiği
    kuvvet_matrix = []
    for k, d in data.items():
        if len(d['yol']) < 2 or len(d['kuvvet']) < 2:
            continue
        kuvvet_interp = np.interp(yol_grid, d['yol'], d['kuvvet'])
        kuvvet_matrix.append(kuvvet_interp)
        
        # Seçilen çakma değilse silik çiz
        if highlighted_stroke is not None and k == highlighted_stroke:
            continue
        ax1.plot(d['yol'], d['kuvvet'], color='gray', alpha=0.08, linewidth=line_width)

    if kuvvet_matrix:
        kuvvet_matrix = np.array(kuvvet_matrix)
        mean_force = np.mean(kuvvet_matrix, axis=0)
        std_force = np.std(kuvvet_matrix, axis=0)
        ax1.plot(yol_grid, mean_force, color='#1d3557', label='Ortalama', linewidth=line_width + 0.5)
        ax1.fill_between(yol_grid, mean_force - std_force, mean_force + std_force, color='#1d3557', alpha=0.15, label='Std Sapma')

    # Seçilen çakmayı en üstte ve belirgin çiz
    if highlighted_stroke is not None and highlighted_stroke in data:
        hd = data[highlighted_stroke]
        ax1.plot(hd['yol'], hd['kuvvet'], color='#e63946', label=f'Çakma {highlighted_stroke}', linewidth=line_width + 1.5, zorder=10)

    # Tepe kuvveti limitlerini yatay çizgi olarak çiz
    if peak_limits:
        min_p, max_p = peak_limits
        if min_p is not None:
            ax1.axhline(y=min_p, color='#e63946', linestyle='--', alpha=0.7, label='Min Limit')
        if max_p is not None:
            ax1.axhline(y=max_p, color='#e63946', linestyle='--', alpha=0.7, label='Max Limit')

    ax1.set_title('Kuvvet-Yol Grafiği (Tüm Çakmalar)', fontsize=10, fontweight='bold')
    ax1.set_xlabel('Yol (mm)', fontsize=9)
    ax1.set_ylabel('Kuvvet (N)', fontsize=9)
    ax1.grid(True, linestyle=':', alpha=0.6)
    ax1.legend(fontsize=8, loc='best')

    # 2. Kuvvet-Zaman Grafiği
    kuvvet_matrix_zaman = []
    for k, d in data.items():
        if len(d['zaman']) < 2 or len(d['kuvvet']) < 2:
            continue
        kuvvet_interp = np.interp(zaman_grid, d['zaman'], d['kuvvet'])
        kuvvet_matrix_zaman.append(kuvvet_interp)
        
        if highlighted_stroke is not None and k == highlighted_stroke:
            continue
        ax2.plot(d['zaman'], d['kuvvet'], color='gray', alpha=0.08, linewidth=line_width)

    if kuvvet_matrix_zaman:
        kuvvet_matrix_zaman = np.array(kuvvet_matrix_zaman)
        mean_force_zaman = np.mean(kuvvet_matrix_zaman, axis=0)
        std_force_zaman = np.std(kuvvet_matrix_zaman, axis=0)
        ax2.plot(zaman_grid, mean_force_zaman, color='#2a9d8f', label='Ortalama', linewidth=line_width + 0.5)
        ax2.fill_between(zaman_grid, mean_force_zaman - std_force_zaman, mean_force_zaman + std_force_zaman, color='#2a9d8f', alpha=0.15, label='Std Sapma')

    if highlighted_stroke is not None and highlighted_stroke in data:
        hd = data[highlighted_stroke]
        ax2.plot(hd['zaman'], hd['kuvvet'], color='#e63946', label=f'Çakma {highlighted_stroke}', linewidth=line_width + 1.5, zorder=10)

    if peak_limits:
        min_p, max_p = peak_limits
        if min_p is not None:
            ax2.axhline(y=min_p, color='#e63946', linestyle='--', alpha=0.7, label='Min Limit')
        if max_p is not None:
            ax2.axhline(y=max_p, color='#e63946', linestyle='--', alpha=0.7, label='Max Limit')

    ax2.set_title('Kuvvet-Zaman Grafiği (Tüm Çakmalar)', fontsize=10, fontweight='bold')
    ax2.set_xlabel('Zaman (ms)', fontsize=9)
    ax2.set_ylabel('Kuvvet (N)', fontsize=9)
    ax2.grid(True, linestyle=':', alpha=0.6)
    ax2.legend(fontsize=8, loc='best')

    # 3. Tepe Kuvveti Dağılımı (Histogram)
    peaks = get_peak_forces(data)
    peak_vals = [v for v in peaks.values() if not np.isnan(v)]
    if peak_vals:
        ax3.hist(peak_vals, bins=hist_bins, color=hist_color, alpha=0.7, edgecolor='k', linewidth=0.5)
        
        # Limitleri dikey çizgi olarak göster
        if peak_limits:
            min_p, max_p = peak_limits
            if min_p is not None:
                ax3.axvline(x=min_p, color='#e63946', linestyle='--', linewidth=1.5, label='Min Limit')
            if max_p is not None:
                ax3.axvline(x=max_p, color='#e63946', linestyle='--', linewidth=1.5, label='Max Limit')
            ax3.legend(fontsize=8)
            
        # Seçilen çakmanın tepe değerini vurgula
        if highlighted_stroke is not None and highlighted_stroke in peaks:
            hp = peaks[highlighted_stroke]
            ax3.axvline(x=hp, color='#e63946', linestyle='-', linewidth=2, label=f'Çakma {highlighted_stroke}')
            ax3.legend(fontsize=8)

        ax3.set_xlabel('Tepe Kuvveti (N)', fontsize=9)
        ax3.set_ylabel('Çakma Sayısı', fontsize=9)
        ax3.set_title('Tepe Kuvveti Dağılımı', fontsize=10, fontweight='bold')
        ax3.grid(True, linestyle=':', alpha=0.5)
    else:
        ax3.text(0.5, 0.5, 'Veri yok', ha='center', va='center')

    # 4. Enerji Dağılımı (Histogram)
    energies = get_energies(data)
    energy_vals = [v for v in energies.values() if not np.isnan(v)]
    if energy_vals:
        ax4.hist(energy_vals, bins=hist_bins, color='#9b5de5', alpha=0.7, edgecolor='k', linewidth=0.5)
        
        if energy_limits:
            min_e, max_e = energy_limits
            if min_e is not None:
                ax4.axvline(x=min_e, color='#e63946', linestyle='--', linewidth=1.5, label='Min Limit')
            if max_e is not None:
                ax4.axvline(x=max_e, color='#e63946', linestyle='--', linewidth=1.5, label='Max Limit')
            ax4.legend(fontsize=8)

        if highlighted_stroke is not None and highlighted_stroke in energies:
            he = energies[highlighted_stroke]
            ax4.axvline(x=he, color='#e63946', linestyle='-', linewidth=2, label=f'Çakma {highlighted_stroke}')
            ax4.legend(fontsize=8)

        ax4.set_xlabel('Enerji (N·mm)', fontsize=9)
        ax4.set_ylabel('Çakma Sayısı', fontsize=9)
        ax4.set_title('Enerji Dağılımı', fontsize=10, fontweight='bold')
        ax4.grid(True, linestyle=':', alpha=0.5)
    else:
        ax4.text(0.5, 0.5, 'Veri yok', ha='center', va='center')

    fig.tight_layout()

def plot_all_pin_forces(data):
    """
    Eski uyumluluk için: tüm çakmalar için grafikleri çizer ve gösterir.
    """
    fig = plt.figure(figsize=(16, 8))
    draw_plots_on_figure(fig, data)
    plt.show()
