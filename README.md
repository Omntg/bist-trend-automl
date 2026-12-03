# PYMU · Hisse Trendi Tahmini ve AutoML

| Başlık | Açıklama |
| --- | --- |
| **Projenin amacı** | BIST verilerinden üç işlem günü sonraki kural tabanlı trend sınıfını tahmin eden modelleri karşılaştırmak. |
| **Ne yapar?** | Göstergeleri hesaplar, F1 skoruyla model seçer ve tahminlerden çıkan yön değişimlerini referans sinyallerle karşılaştırır. |
| **Kullanılan teknolojiler** | Python, pandas, NumPy, PyCaret, scikit-learn, Matplotlib, openpyxl |

## Mimari

Ham fiyat tablosu → teknik göstergeler ve gecikmeli öznitelikler → PyCaret model karşılaştırması ve eğitim → hisse bazında grafik ve metin raporları. Eğitim ve raporlama ayrı betiklerle çalışır.

## Nasıl çalışıyor?

1. [generate_ml_features.py](generate_ml_features.py), her hisseyi tarihe göre sıralar. FINH, KAMA, BlueLine, HHLL, OVT, LRB ve ZLMA temelli özniteliklerin yanı sıra bir, iki ve üç dönem gecikmeli değerleri hesaplar.
2. Aynı betik, kural tabanlı mevcut trendi üç satır ileriye bakarak `TARGET_3D` etiketi olarak atar. Böylece tahmin hedefi gelecekteki trend sınıfıdır.
3. [autoML.py](autoML.py), karıştırmasız %80 eğitim bölümü ve zaman sıralı çapraz doğrulama kullanır. Modelleri F1 skoruyla karşılaştırıp seçileni ayarlar. `Current_Trend` gibi hedefe yakın bazı kolonlar model girdisi dışında tutulur.
4. [visualize_model.py](visualize_model.py) modelin yön değişimlerini fiyat grafiğine işler. [compare_signals.py](compare_signals.py) ise bu değişimlerin kural tabanlı referansa göre zamanlamasını raporlar.

## Depodaki çıktılar

- [Karışıklık matrisi](Confusion%20Matrix.png) ve [öznitelik önem grafiği](Feature%20Importance.png)
- [ASELS tahmin grafiği](reports/Prediction_ASELS.png) ve [sinyal raporu](reports/signal_report.txt)
- [Referans sinyallerle karşılaştırma](reports/comparison_report.txt)

Grafikte fiyat serisi üzerinde modelin sınıf değiştirdiği noktalar işaretlenir. Yukarıdaki karşılaştırma raporu bu noktaların kural tabanlı referansa göre zamanlamasını gösterir.

![ASELS fiyat serisi üzerinde modelin tahmin ettiği yön değişimleri](reports/Prediction_ASELS.png)

## Klasör yapısı

Eğitim, öznitelik üretimi ve raporlama betikleri kök dizindedir. Hisse bazlı grafikler ve metin raporları `reports/` dizinine yazılır.

## Yerel çalıştırma

Depoda [öznitelik tablosu](ml_filtre_verileri.xlsx) ve kaydedilmiş `fintech_best_model.pkl` bulunduğu için önce raporlama akışını inceleyebilirsiniz. Modeli yüklerken eğitildiği ortamla uyumlu PyCaret ve scikit-learn sürümleri gerekir.

```bash
python -m pip install -r requirements.txt matplotlib
python visualize_model.py
python compare_signals.py
```

Modeli yeniden eğitmek için `python autoML.py` çalıştırın. Öznitelikleri ham veriden yeniden üretmek için betiğin beklediği `hisse_verileri_2y.xlsx` dosyasını hazırlayıp `python generate_ml_features.py` çalıştırın.

Raporlar kaydedilmiş nihai modelin tarihsel sinyallerini inceler. Eğitim betiği nihai modeli tüm kullanılabilir veriyle yeniden eğitir. Bağımsız performans ölçümü için eğitim dışında bırakılmış ayrı bir dönem gerekir.
