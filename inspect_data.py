import pandas as pd

try:
    print("Dosya okunuyor...")
    df = pd.read_excel('ml_filtre_verileri.xlsx')
    
    print("\n" + "="*50)
    print(f"GENEL BİLGİ: {df.shape[0]} Satır, {df.shape[1]} Sütun")
    print("="*50)
    
    print("\nSÜTUN LİSTESİ:")
    print(df.columns.tolist())
    
    # SLOPE ANALİZİ
    print("\n" + "-"*30)
    print("SLOPE KOLONLARI ANALİZİ")
    print("-"*30)
    slope_cols = [c for c in df.columns if 'Slope' in c]
    for col in slope_cols:
        unique_vals = df[col].dropna().unique()
        n_unique = len(unique_vals)
        sample_vals = unique_vals[:5]
        is_binary = n_unique <= 2 and all(x in [0, 1] for x in unique_vals)
        
        print(f"\nKOLON: {col}")
        print(f"   Tip: {'🔴 BINARY (0/1)' if is_binary else '🟢 CONTINUOUS (Sürekli)'}")
        print(f"   Örnek Değerler: {sample_vals}")
        
    # PRICE ABOVE ANALİZİ
    print("\n" + "-"*30)
    print("PRICE ABOVE KOLONLARI ANALİZİ")
    print("-"*30)
    above_cols = [c for c in df.columns if 'PriceAbove' in c]
    for col in above_cols:
        unique_vals = df[col].dropna().unique()
        is_binary = len(unique_vals) <= 2 and all(x in [0, 1] for x in unique_vals)
        print(f"\nKOLON: {col}")
        print(f"   Tip: {'🔴 BINARY (0/1)' if is_binary else '🟢 CONTINUOUS (Sürekli)'}")
        print(f"   Örnek Değerler: {unique_vals[:5]}")

    # DISTANCE ANALİZİ
    print("\n" + "-"*30)
    print("DISTANCE KOLONLARI ANALİZİ")
    print("-"*30)
    dist_cols = [c for c in df.columns if 'Dist' in c]
    for col in dist_cols:
        print(f"\nKOLON: {col}")
        print(f"   Örnek Değerler: {df[col].dropna().head().values}")

except Exception as e:
    print(f"Hata oluştu: {e}")
