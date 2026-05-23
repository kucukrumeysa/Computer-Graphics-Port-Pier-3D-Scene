# Bilgisayar Grafikleri : Liman / İskele 3B Sahne

Bu proje Python ve PyOpenGL kullanılarak geliştirilmiş etkileşimli bir 3B sahnedir.
Projede istenen Liman/İskele teması uygulanmış olup, 3 farklı nesne (Gemi, İskele ve Martı) sahneye yerleştirilmiştir.

## Önizleme

![Liman / İskele Proje Önizlemesi](preview.png)

`preview.png` dosyasını proje köküne ekleyin ya da kendi ekran görüntünüzün yolunu buraya yazın.

## Gereksinimler

Projeyi çalıştırmak için Python 3.x yüklü olmalıdır. Aşağıdaki komutla gerekli kütüphaneleri kurabilirsiniz:

```bash
pip install -r requirements.txt
```

## Çalıştırma

Terminal veya komut istemcisinde proje dizinine giderek şu komutu çalıştırın:

```bash
python main.py
```

## Kontroller ve Etkileşimler

- **W / A / S / D**: Kamerayı ileri, geri, sola ve sağa hareket ettirir.
- **Fare (Mouse)**: Kameranın bakış yönünü (serbest bakış) değiştirir.
- **Space / Sol Shift**: Kamerayı yukarı ve aşağı hareket ettirir.
- **Yön Tuşları (Yukarı/Aşağı/Sağ/Sol)**: Güneş ışığının (Directional Light) yönünü değiştirir.
- **F**: Tel kafes (Wireframe) görünümünü açar/kapatır.
- **L**: Işıklandırmayı açar/kapatır.
- **T (Basılı Tut)**: Gemiyi olduğu yerde döndürür.
- **ESC**: Uygulamadan çıkar.

## Proje Yapısı

- `main.py`: Pygame pencere yönetimi ve ana döngü.
- `camera.py`: View matrisi ve kamera hareketi.
- `shader.py`: Shader derleme ve bağlama işlemleri.
- `scene_object.py`: 3B nesnelerin transformasyonları ve çizimi.
- `obj_loader.py`: `.obj` formatındaki modellerin yüklenmesi.
- `texture_loader.py`: Kaplamaların (texture) yüklenmesi.
- `shaders/`: Vertex ve Fragment shader dosyaları.
- `models/`: 3B nesneler (.obj).
- `textures/`: Kaplamalar (.png).
