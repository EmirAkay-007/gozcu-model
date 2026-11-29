"""Gözcü algı hattının eğitimde ve kartta ORTAK kullanılan parçaları.

Bu paketteki fonksiyonlar hem kırpıntı veri seti üretiminde hem de UNO Q üzerindeki
çıkarımda birebir aynı şekilde çağrılır. Eğitim ile çalışma zamanı arasındaki ön işleme
farkı (train/serve skew) küçük hedeflerde doğruluğu sessizce düşürür; tek kod yolu bunu önler.
"""
