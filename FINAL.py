import requests
import sqlite3
import re 
from datetime import datetime

#1. Veritabanı Mimarisini Kur (SQL):
def init_db():
    conn = sqlite3.connect('btk_final.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS kayitlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            birim_adi TEXT,
            deger REAL,
            islem_tarihi TEXT
        )
    ''')
    conn.commit()
    return conn

#2. Canlı Veriyi Yakala (API):
#3. Veriyi Filtrele ve Temizle (JSON & RegEx):
def get_and_clean_data():
    url = "https://api.exchangerate-api.com/v4/latest/USD"
    try:
        response = requests.get(url)
        data = response.json()
        rates = data.get("rates", {})
        
        #istenen 3 kur: USD, EUR, GBP
        target_currencies = ["USD", "EUR", "GBP"]
        cleaned_data = []
        
        for currency in target_currencies:
            if currency in rates:
                raw_value = str(rates[currency])
                
                clean_value = re.sub(r'[^0-9.]', '', raw_value)
                cleaned_data.append((currency, float(clean_value)))
        
        return cleaned_data
    except Exception as e:
        print(f"Veri çekme hatası: {e}")
        return []

#4. Kalıcı Hale Getir (CRUD):
def save_to_db(conn, data):
    cursor = conn.cursor()
    #tarih: 2026-05-05
    current_time = "2026-05-05 09:56:00" 
    
    for birim, deger in data:
        cursor.execute('''
            INSERT INTO kayitlar (birim_adi, deger, islem_tarihi)
            VALUES (?, ?, ?)
        ''', (birim, deger, current_time))
    
    conn.commit()
    print(f"Veriler {current_time} tarihiyle başarıyla kaydedildi.")

#5. Sorgula ve Raporla (İleri Seviye SQL):
def report_data(conn):
    cursor = conn.cursor()
    
    #değeri 50'den büyük olanlar
    print("\n--- RAPOR 1: Değeri 50'den Büyük Olanlar ---")
    cursor.execute("SELECT * FROM kayitlar WHERE deger > 50")
    rows_large = cursor.fetchall()
    if not rows_large:
        print("50'den büyük değer bulunamadı.")
    for row in rows_large:
        print(row)
        
    #her bir kur için en yüksek değer
    print("\n--- RAPOR 2: Her Bir Kur İçin En Yüksek Değer ---")
    cursor.execute('''
        SELECT birim_adi, MAX(deger), islem_tarihi 
        FROM kayitlar 
        GROUP BY birim_adi
    ''')
    rows_max = cursor.fetchall()
    for row in rows_max:
        print(f"Birim: {row[0]}, En Yüksek: {row[1]}, Kayıt Tarihi: {row[2]}")

if __name__ == "__main__":
    #veritabanı bağlantısı
    connection = init_db()
    
    #API'den veri çekme ve temizleme
    currency_list = get_and_clean_data()
    
    if currency_list:
        #veritabanına yazma
        save_to_db(connection, currency_list)
        
        #SQL sorguları ile raporlama
        report_data(connection)
    
    connection.close()