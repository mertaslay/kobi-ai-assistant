# KOBİ AI Asistanı

## Proje Tanımı

KOBİ AI Asistanı, küçük ve orta ölçekli işletmelerin sipariş, stok ve kargo süreçlerini daha hızlı, izlenebilir ve otomatik hale getirmek için geliştirilmiş yapay zeka destekli bir web uygulamasıdır.

Proje; müşteri sorularını yanıtlamayı, sipariş durumlarını göstermeyi, kritik stok uyarıları üretmeyi ve yeni sipariş oluşturma aksiyonunu simüle etmeyi amaçlar.

## Problem

KOBİ'ler sipariş, stok ve kargo süreçlerini çoğunlukla manuel yöntemlerle takip etmektedir. Bu durum zaman kaybına, insan hatalarına ve müşteri memnuniyetsizliğine neden olabilmektedir.

## Çözüm

Bu uygulama sayesinde kullanıcılar doğal dilde soru sorabilir:

- 128 numaralı siparişim nerede?
- Domates stokta var mı?
- Bana yönetici özeti ver
- Domates için sipariş oluştur

Sistem gelen soruya göre ilgili verileri analiz eder ve kullanıcıya anlamlı cevap üretir.

## Özellikler

- Sipariş durumu sorgulama
- Stok kontrolü
- Kritik stok uyarısı
- Yönetici özeti
- Yeni sipariş oluşturma simülasyonu
- Dashboard kartları
- JSON veri katmanı
- Gemini API entegrasyonu
- API hata durumunda yerel fallback mekanizması

## Yapay Zeka Yaklaşımı

Projede Gemini API entegrasyonu yapılmıştır. Kullanıcı sorusu ve işletme verileri modele gönderilerek doğal dilde cevap üretilmesi hedeflenmiştir.

API kota veya erişim problemi oluşması durumunda sistem yerel karar mekanizması ile çalışmaya devam eder. Bu yapı, gerçek operasyon senaryolarında kesintisiz hizmet sağlamak için tasarlanmıştır.

## Kullanılan Teknolojiler

- Python
- FastAPI
- HTML
- CSS
- JavaScript
- Gemini API
- JSON

## Sistem Mimarisi

Kullanıcı  
→ Web Arayüzü  
→ FastAPI Backend  
→ Veri Katmanı / Gemini API  
→ Yanıt / Aksiyon

## Kurulum

Projeyi klonladıktan sonra gerekli paketleri yükleyin:

```bash
pip install -r requirements.txt
```
