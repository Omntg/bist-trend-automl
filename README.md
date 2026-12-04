# BIST Trend Tahmini ve AutoML

Bu proje, BIST hisselerinde **üç işlem seansı sonraki trend durumunu** tahmin eden sınıflandırıcıları karşılaştırır. Araştırma sorusu şu: Model, kural tabanlı trend değişimi oluşmadan önce yön değişimini işaretleyebiliyor mu?

Modelin hedefi, gelecekteki fiyat seviyesinden ziyade teknik kuralların ürettiği ikili trend durumudur. Günlük tahminler bir seri halinde incelenir. Bu serideki yön değişimleri AL veya SAT işareti olarak raporlanır.

**Teknolojiler** · Python, pandas, NumPy, PyCaret, scikit-learn, Matplotlib ve openpyxl

## Ne tahmin ediliyor?

Her satır bir hisse ve işlem seansıdır. O satırdaki göstergeler ve geçmiş değerler girdiyi, üç işlem seansı sonraki kural tabanlı trend durumu hedefi oluşturur. **Üç seans modelin tahmin ufkudur.** Rapor ise modelin yön değiştirdiği tarih ile referansın yön değiştirdiği tarihi karşılaştırır. Bu fark her olayda değişebilir.

| İş | Ne zaman çalışır? | Ürettiği çıktı |
| :--- | :--- | :--- |
| Öznitelik hazırla | Ham fiyat tablosu güncellendiğinde | Hisse ve tarih bazında eğitim tablosu |
| Modeli seç ve eğit | Eğitim betiği çalıştırıldığında | Kaydedilmiş sınıflandırıcı ve model değerlendirme grafikleri |
| Tahminleri karşılaştır | Rapor betikleri çalıştırıldığında | Hisse başına sinyal grafikleri ve tarih farkı raporu |

## Veri ve model akışı

```mermaid
flowchart LR
    A["Hisse bazında fiyat verisi"] --> B["Teknik göstergeler ve gecikmeler"]
    B --> C["Üç seans ileri trend etiketi"]
    C --> D["PyCaret · seçim ve eğitim"]
    D --> E["Hisse bazında tahmin serisi"]
    E --> F["Sinyal tarihi ve referans karşılaştırması"]
```

| Aşama | Nasıl çalışıyor? |
| :--- | :--- |
| **Öznitelik üretimi** | [generate_ml_features.py](generate_ml_features.py) her hisseyi tarihe göre sıralar. FINH, KAMA, BlueLine, HHLL, OVT, LRB ve ZLMA göstergelerinden öznitelikler ve bir ila üç seans gecikmeli değerler üretir. |
| **Etiket oluşturma** | Kural seti AL veya SAT koşulları oluştuğunda `Current_Trend` durumunu değiştirir. Koşullar sağlanmadığında önceki durum korunur. `TARGET_3D`, bu referans durumun üç işlem satırı sonrasındaki değeridir. |
| **Model karşılaştırması** | [autoML.py](autoML.py) veriyi tarihe göre sıralar, karıştırmadan %80’ini eğitim bölümüne ayırır ve üç katlı zaman sıralı çapraz doğrulamayla modelleri F1 skoruna göre seçer. `Current_Trend` ve `_PriceAbove` alanları eğitim girdilerinden çıkarılır. |
| **Sinyal raporu** | [visualize_model.py](visualize_model.py) modelin sınıf geçişlerini fiyat grafiğinde gösterir. [compare_signals.py](compare_signals.py) aynı yöndeki en yakın referans ve model sinyallerini ±7 takvim günlük aralıkta tarih farkıyla karşılaştırır. |

## Kayıtlı sonuçlar

[![ASELS fiyat serisi ve modelin ürettiği yön değişimi işaretleri](reports/Prediction_ASELS.png)](reports/Prediction_ASELS.png)

[Kayıtlı karşılaştırma raporunda](reports/comparison_report.txt) ASELS için 6 Kasım 2025 tarihli referans SAT geçişine karşılık model 4 Kasım’da SAT’a dönmüş. Aynı rapor, eşleşme bulunmayan geçişleri de listeliyor.

[Karışıklık matrisi](Confusion%20Matrix.png) · [Öznitelik önem grafiği](Feature%20Importance.png) · [Sinyal dökümü](reports/signal_report.txt)

**Sonuçların kapsamı.** Raporlama, tüm kullanılabilir veriyle yeniden eğitilen kayıtlı modeli tarihsel satırlarda çalıştırır. Ayrıca HHLL özniteliği, pivotu sonraki barlarla doğrulayıp pivot tarihine işler. Bu nedenle buradaki tarih farkları tarihsel karşılaştırmadır. Canlı tahmin performansını ölçmek için öznitelikleri yalnız o anda bilinen verilerle üretmek ve modeli eğitim dışında tutulan bir dönem üzerinde değerlendirmek gerekir.

## Yerel çalıştırma

Depoda [öznitelik tablosu](ml_filtre_verileri.xlsx) ve kayıtlı `fintech_best_model.pkl` yer alır. Modellerin eğitildiği ortamla uyumlu bir PyCaret ve scikit-learn kurulumu kullanarak repo kökünden çalıştırın.

```bash
python -m pip install -r requirements.txt matplotlib
python visualize_model.py
python compare_signals.py
```

Grafikler ve sinyal raporları `reports/` dizinine yazılır. Hazır öznitelik tablosuyla yeniden eğitim için `python autoML.py` çalıştırın. Öznitelikleri sıfırdan üretmek için betiğin beklediği `hisse_verileri_2y.xlsx` ham veri dosyasını hazırlayıp `python generate_ml_features.py` komutunu kullanın.
