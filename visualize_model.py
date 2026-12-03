import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pycaret.classification import load_model, predict_model
import os

def visualize_multiple_stocks():
    os.makedirs('reports', exist_ok=True)
    print("="*60)
    print("📊 TOPLU MODEL TAHMİN VE SİNYAL ANALİZİ")
    print("="*60)

    # 1. Model ve Veri Yükleme
    print("📂 Model ve Veri yükleniyor...")
    try:
        model = load_model('fintech_best_model')
        df = pd.read_excel('ml_filtre_verileri.xlsx')
    except Exception as e:
        print(f"❌ Hata: {e}")
        return

    # 2. En çok verisi olan ilk 5 hisseyi seç
    top_stocks = df['CODE'].value_counts().index[:5].tolist()
    print(f"📈 Analiz Edilecek Hisseler: {top_stocks}")
    
    # Rapor metnini biriktireceğimiz liste
    full_report = []

    for stock in top_stocks:
        print(f"\n👉 İşleniyor: {stock}...")
        
        try:
            # 3. Veriyi Hazırla
            stock_df = df[df['CODE'] == stock].copy()
            stock_df = stock_df.sort_values('DATE')
            
            if len(stock_df) < 100:
                continue

            # TEST SETİNİ AYIR (Son %20)
            test_size = int(len(stock_df) * 0.20)
            test_df = stock_df.tail(test_size).copy()
            
            # Tahmin Yap
            predictions = predict_model(model, data=test_df, verbose=False)
            
            # -------------------------------------------------------
            # SİNYAL GEÇİŞLERİNİ TESPİT ET (0->1 ve 1->0)
            # -------------------------------------------------------
            # Bir önceki günün tahminini al
            predictions['prev_label'] = predictions['prediction_label'].shift(1)
            
            # Değişimleri filtrele
            # 0 -> 1 (ALIM)
            buy_signals = predictions[(predictions['prev_label'] == 0) & (predictions['prediction_label'] == 1)]
            
            # 1 -> 0 (SATIM)
            sell_signals = predictions[(predictions['prev_label'] == 1) & (predictions['prediction_label'] == 0)]
            
            # Rapor Başlığı
            full_report.append(f"\n{'='*40}")
            full_report.append(f"📢 SİNYAL GEÇİŞLERİ: {stock}")
            full_report.append(f"{' ='*40}")
            
            # Tüm sinyalleri birleştirip tarihe göre sırala
            all_signals = pd.concat([buy_signals, sell_signals]).sort_values('DATE')
            
            if all_signals.empty:
                full_report.append("   (Bu test döneminde trend değişimi olmadı)")
            else:
                for _, row in all_signals.iterrows():
                    date_str = row['DATE'].strftime('%Y-%m-%d')
                    price = row['CLOSING_TL']
                    
                    if row['prediction_label'] == 1:
                        # 0'dan 1'e geçiş
                        full_report.append(f"   🟢 {date_str}: ALIM BAŞLADI (0 -> 1) | Fiyat: {price:.2f} TL")
                    else:
                        # 1'den 0'a geçiş
                        full_report.append(f"   🔻 {date_str}: SATIM BAŞLADI (1 -> 0) | Fiyat: {price:.2f} TL")
            
            # -------------------------------------------------------
            # GRAFİK ÇİZİMİ (Aynı kalacak)
            # -------------------------------------------------------
            plt.figure(figsize=(18, 8))
            plt.plot(predictions['DATE'], predictions['CLOSING_TL'], 
                     label='Kapanış Fiyatı', color='gray', alpha=0.6, linewidth=1.5)

            # Sadece geçiş noktalarını vurgulamak daha temiz olabilir ama 
            # orijinal istek tüm "beklentileri" görmek olduğu için tüm noktaları basıyoruz.
            
            # Yükseliş (1)
            buys = predictions[predictions['prediction_label'] == 1]
            plt.scatter(buys['DATE'], buys['CLOSING_TL'], 
                        color='green', marker='^', s=40, label='Yükseliş Beklentisi', zorder=5)

            # Düşüş (0)
            sells = predictions[predictions['prediction_label'] == 0]
            plt.scatter(sells['DATE'], sells['CLOSING_TL'], 
                        color='red', marker='v', s=40, label='Düşüş Beklentisi', zorder=5)

            plt.title(f"{stock} - Model Sinyalleri\n(Yeşil: Alım Bölgesi, Kırmızı: Satım Bölgesi)", fontsize=14)
            plt.xlabel('Tarih')
            plt.ylabel('Fiyat (TL)')
            plt.legend(loc='best')
            plt.grid(True, alpha=0.3)
            plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
            plt.gca().xaxis.set_major_locator(mdates.MonthLocator(interval=2))
            plt.gcf().autofmt_xdate()

            filename = os.path.join('reports', f'Prediction_{stock}.png')
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"   ✅ Grafik: {filename}")
            plt.close()
            
        except Exception as e:
            print(f"   ❌ Hata: {e}")

    # Raporu dosyaya kaydet
    with open(os.path.join('reports', 'signal_report.txt'), 'w', encoding='utf-8') as f:
        f.write("\n".join(full_report))
    
    print("\n" + "="*60)
    print(f"📄 Detaylı sinyal raporu kaydedildi: reports/signal_report.txt")
    print("="*60)
    
    # Raporun özetini ekrana bas
    print("\n--- RAPOR ÖZETİ (İLK 20 SATIR) ---")
    print("\n".join(full_report[:20]))

if __name__ == "__main__":
    visualize_multiple_stocks()
