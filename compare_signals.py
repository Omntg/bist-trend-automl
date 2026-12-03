from pathlib import Path

import pandas as pd
from pycaret.classification import load_model, predict_model
import datetime

def compare_model_vs_reality():
    print("="*60)
    print("⚖️ KARŞILAŞTIRMALI SİNYAL ANALİZİ (MODEL vs GERÇEK)")
    print("="*60)

    # 1. Yükleme
    print("📂 Veri ve Model yükleniyor...")
    try:
        model = load_model('fintech_best_model')
        df = pd.read_excel('ml_filtre_verileri.xlsx')
    except Exception as e:
        print(f"❌ Hata: {e}")
        return

    # 2. İlk 5 Hisse
    top_stocks = df['CODE'].value_counts().index[:5].tolist()
    print(f"📈 Analiz: {top_stocks}")

    report_lines = []
    
    for stock in top_stocks:
        print(f"\n👉 Karşılaştırılıyor: {stock}...")
        
        stock_df = df[df['CODE'] == stock].copy().sort_values('DATE')
        if len(stock_df) < 100: continue

        # TEST SETİ (Son %20)
        test_size = int(len(stock_df) * 0.20)
        test_df = stock_df.tail(test_size).copy()
        
        # --- A. REFERANS SİNYALLER (Current_Trend - Ham Veri) ---
        # Current_Trend: Kuralların o gün sağlandığı durum (Gecikmesiz)
        test_df['ref_prev'] = test_df['Current_Trend'].shift(1)
        
        # Ref Alım (0 -> 1)
        ref_buys = test_df[(test_df['ref_prev'] == 0) & (test_df['Current_Trend'] == 1)]
        # Ref Satım (1 -> 0)
        ref_sells = test_df[(test_df['ref_prev'] == 1) & (test_df['Current_Trend'] == 0)]
        
        # --- B. MODEL SİNYALLERİ (Tahmin) ---
        preds = predict_model(model, data=test_df, verbose=False)
        preds['pred_prev'] = preds['prediction_label'].shift(1)
        
        # Model Alım (0 -> 1)
        model_buys = preds[(preds['pred_prev'] == 0) & (preds['prediction_label'] == 1)]
        # Model Satım (1 -> 0)
        model_sells = preds[(preds['pred_prev'] == 1) & (preds['prediction_label'] == 0)]

        # --- RAPORLAMA ---
        report_lines.append(f"\n{'='*60}")
        report_lines.append(f"📊 HİSSE: {stock}")
        report_lines.append(f"{'='*60}")
        
        # 1. ALIM SİNYALLERİ KARŞILAŞTIRMASI
        report_lines.append("\n🟢 --- ALIM (BUY) SİNYALLERİ KARŞILAŞTIRMASI ---")
        report_lines.append(f"{ 'GERÇEK (Current_Trend)':<25} | { 'MODEL TAHMİNİ':<25} | { 'FARK (Gün)':<15}")
        report_lines.append("-" * 70)

        # Gerçek Alım Sinyallerini Dön
        for idx, row in ref_buys.iterrows():
            ref_date = row['DATE']
            
            # Bu tarihe en yakın Model Alım sinyalini bul (±7 gün içinde)
            # Modelin amacı erken uyarmak olduğu için önce geçmişe (son 7 gün), sonra geleceğe bakarız.
            closest_model_signal = None
            min_diff = float('inf')
            
            for _, m_row in model_buys.iterrows():
                m_date = m_row['DATE']
                diff = (ref_date - m_date).days # Pozitifse Model ERKEN davranmış
                
                if abs(diff) <= 7: # 7 gün tolerans
                    if abs(diff) < abs(min_diff):
                        min_diff = diff
                        closest_model_signal = m_date

            ref_str = ref_date.strftime('%Y-%m-%d')
            
            if closest_model_signal:
                model_str = closest_model_signal.strftime('%Y-%m-%d')
                status = ""
                if min_diff > 0: status = f"🚀 {min_diff} gün ÖNCE"
                elif min_diff < 0: status = f"🐢 {abs(min_diff)} gün SONRA"
                else: status = "⚡ AYNI GÜN"
                
                report_lines.append(f"{ref_str:<25} | {model_str:<25} | {status}")
            else:
                report_lines.append(f"{ref_str:<25} | {'(Sinyal Yok)':<25} | ❌ KAÇIRDI")

        # 2. SATIM SİNYALLERİ KARŞILAŞTIRMASI
        report_lines.append("\n🔻 --- SATIM (SELL) SİNYALLERİ KARŞILAŞTIRMASI ---")
        report_lines.append(f"{ 'GERÇEK (Current_Trend)':<25} | { 'MODEL TAHMİNİ':<25} | { 'FARK (Gün)':<15}")
        report_lines.append("-" * 70)

        for idx, row in ref_sells.iterrows():
            ref_date = row['DATE']
            
            closest_model_signal = None
            min_diff = float('inf')
            
            for _, m_row in model_sells.iterrows():
                m_date = m_row['DATE']
                diff = (ref_date - m_date).days 
                
                if abs(diff) <= 7:
                    if abs(diff) < abs(min_diff):
                        min_diff = diff
                        closest_model_signal = m_date

            ref_str = ref_date.strftime('%Y-%m-%d')
            
            if closest_model_signal:
                model_str = closest_model_signal.strftime('%Y-%m-%d')
                status = ""
                if min_diff > 0: status = f"🚀 {min_diff} gün ÖNCE"
                elif min_diff < 0: status = f"🐢 {abs(min_diff)} gün SONRA"
                else: status = "⚡ AYNI GÜN"
                
                report_lines.append(f"{ref_str:<25} | {model_str:<25} | {status}")
            else:
                report_lines.append(f"{ref_str:<25} | {'(Sinyal Yok)':<25} | ❌ KAÇIRDI")

    # Dosyaya Kaydet
    report_path = Path('reports/comparison_report.txt')
    report_path.parent.mkdir(exist_ok=True)
    with report_path.open('w', encoding='utf-8') as f:
        f.write("\n".join(report_lines))
        
    print("\n✅ Karşılaştırma raporu oluşturuldu: reports/comparison_report.txt")
    print("\n--- ÖRNEK ÇIKTI (İLK 15 SATIR) ---")
    print("\n".join(report_lines[:15]))

if __name__ == "__main__":
    compare_model_vs_reality()
