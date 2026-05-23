# Bilgisayar Grafikleri Dönem Sonu Projesi Teknik Raporu

**1. Proje Başlığı ve Öğrenci Bilgileri**
Proje Başlığı: Etkileşimli 3B Liman / İskele Sahnesi

**2. Sahne Teması**
Öğrenci numaramın son hanesi kuralına uygun olarak "Liman / İskele" teması seçilmiştir. Sahnede bir iskele (dock), deniz kenarında bulunan bir gemi (ship) ve iskelenin üzerinde yer alan bir martı (seagull) bulunmaktadır.

**3. Sahnede Bulunan Nesneler**
Sahnede tek bir gelişmiş `.obj` dosyası içerisinde farklı materyallerle (kaplamalarla) ayrılmış 4 temel yapı bulunmaktadır:
- **İskele (Scaffolding)**: Ahşap/metal iskele yapısı (`iskelelow` dokusu).
- **Zemin (Ground)**: İskelenin oturduğu kara parçası (`yer` dokusu).
- **Deniz (Sea)**: Su yüzeyi (`deniz` dokusu).
- **Kayık (Boat)**: İskelede bağlı duran küçük kayık (`kayıklow` dokusu).

**4. Kullanılan Grafik Programlama Kavramları**
Projede bilgisayar grafiklerinin temel taşları olan dönüşüm matrisleri (Model, View, Projection) uygulanmıştır.
- **Model Matrisi**: Ekranda görünen devasa sahnenin (zemin, deniz, iskele ve kayık) merkezini otomatik olarak (Bounding Box ile) hesaplayıp koordinat sisteminin orijinine (0,0,0) taşır ve `Translate`, `Rotate`, `Scale` dönüşümleriyle yerleştirir.
- **View Matrisi**: Kameranın konumunu ve nereye baktığını belirler.
- **Projection Matrisi**: Perspektif görünüm oluşturarak uzaktaki nesnelerin daha küçük görünmesini sağlar.
- **Multi-Material / Multi-Mesh**: `.obj` dosyası okunurken `usemtl` etiketlerine göre üçgen yüzeyler ayrıştırılmış, her bir parça için bellekte ayrı bir Vertex Array Object (VAO) ve doku (Texture) atanmıştır. Böylece tek bir objede deniz, kayık ve zemin farklı dokularla çizilebilmiştir.

**5. Shader Yapısının Açıklaması**
- **Vertex Shader (`basic.vert`)**: Sahnedeki her bir noktanın (vertex) ekran üzerindeki konumunu `Projection * View * Model * Position` işlemi ile hesaplar. Işıklandırma için gerekli olan Normal vektörlerini ve Texture (Kaplama) koordinatlarını Fragment Shader'a gönderir.
- **Fragment Shader (`basic.frag`)**: Ekrana çizilecek her bir pikselin nihai rengini belirler. Kaplamadan rengi alır ve üzerine Ambient (ortam), Diffuse (yüzey) ve Specular (parlama) ışık modellerini uygulayarak gerçekçi bir görüntü oluşturur.

**6. Kamera Sisteminin Açıklaması**
Kamera sistemi `camera.py` içerisinde özel bir sınıf olarak yazılmıştır. Fare (mouse) hareketleri kameranın bakış yönünü (Yaw ve Pitch açıları ile) hesaplar ve bu açılardan `Front` (İleri), `Right` (Sağ) ve `Up` (Yukarı) vektörleri elde edilir. Klavye (W/A/S/D) ile bu vektörler üzerinde ileri-geri veya sağa-sola hareket sağlanır. Kameranın görünüm (View) matrisi `glm.lookAt` fonksiyonuyla bu vektörler kullanılarak hesaplanır.

**7. Texture Kullanımının Açıklaması**
`texture_loader.py` dosyasında, Python'ın Pillow (PIL) kütüphanesi yardımıyla `.png` formatındaki görseller RAM'e yüklenir. Yüklenen piksel verileri OpenGL'e aktarılarak (`glTexImage2D`) 2 boyutlu kaplamalar (Texture) oluşturulur. Shader içerisinde bu kaplama bilgisi (`texture1`) ve `.obj` dosyasından okunan UV koordinatları eşleştirilerek nesnenin renklendirilmesi sağlanır.

**8. Işıklandırma Modelinin Açıklaması**
Projede istenen şartlara uygun olarak bir **Directional Light (Yönlü Işık)** kullanılmıştır. Bu ışık türünün belirli bir pozisyonu yoktur, güneşte olduğu gibi tüm sahneye tek bir yönden paralel ışınlar gönderir. 
Fragment shader'da:
- **Ambient**: Sahnenin her yerini hafifçe aydınlatır (zifiri karanlığı önler).
- **Diffuse**: Işınların yüzeye çarpma açısına göre hesaplanan (Normal vektörü ile Işık vektörü arasındaki Dot product) ana aydınlanmadır.
- **Specular**: Yüzeydeki parlaklık/yansıma (Phong modeli) etkisidir. Kameranın bakış açısına göre hesaplanır.

**9. Kullanıcı Etkileşimleri**
- **Kamera Hareketi**: W/A/S/D ile konum değiştirme ve fare ile serbest bakış.
- **Işık Yönü Değiştirme**: Yön tuşları ile güneşin yönü değiştirilebilir. Bu, istenen "Zorunlu Etkileşim Türü" (Directional Light yön değişimi) kuralını karşılamaktadır.
- **Wireframe Açma/Kapama**: `F` tuşu ile nesnelerin poligon yapısı (çizgi halinde) görülebilir.
- **Işık Kapatma/Açma**: `L` tuşu ile ışıklandırma hesaplaması devre dışı bırakılabilir.
- **Animasyon (Nesne Döndürme)**: `T` tuşuna basılı tutulduğunda devasa sahne (iskele ve zemin) kendi ekseninde döner.

**10. Karşılaşılan Sorunlar ve Çözümler**
- **Çoklu Materyal (Multi-Material) Desteği**: Standart bir OBJ yükleyici tek bir OBJ dosyasını tek bir kaplama (texture) ile çizer. Projede kullanılan iskele modeli ise deniz, kayık, zemin ve iskele olmak üzere 4 farklı parça/kaplama içeriyordu. Bu sorunu çözmek için `obj_loader.py` baştan yazılarak `.mtl` dosyasını ayrıştıran ve modeli materyallerine göre alt parçalara bölen (Multi-Mesh) bir mimari geliştirilmiştir.
- **Modelin Ekrana Oturmaması**: Sahnede yer alan objenin koordinatları orijinden çok uzakta olduğu için ilk başta ekranda görünmüyordu. Buna çözüm olarak, yüklenen tüm vertex koordinatları incelenerek modelin merkez noktası (Bounding Box Center) matematiksel olarak bulunmuş ve model otomatik olarak orijine (`0,0,0`) kaydırılmıştır.
- **Obj formatındaki yüzeylerin (faces) üçgen olmaması**: `.obj` içerisindeki yüzeyler çokgen olabiliyordu, bu yüzden `obj_loader.py` içinde Triangle Fan yöntemiyle yüzeyler üçgenlere (triangulation) parçalanarak OpenGL'e uyumlu hale getirildi.

**11. Yapay Zeka Kullanımı Beyanı**

Bu projede yapay zeka aracı **kullandım**.

Kullandıysam:
- **Hangi araçları kullandım?**: Google Gemini / Antigravity AI Asistanı.
- **Hangi kısımlarda yardım aldım?**: Python - OpenGL proje mimarisinin (main, camera, obj_loader vs.) modüler kurulmasında, Shader (GSLS) kodlarının yazımında ve özellikle OBJ dosyasından çoklu materyal okuyup pikselleri (Texture) kaplama (Multi-Material Rendering) işleminde destek aldım.
- **Üretilen kodları doğrudan mı kullandım, yoksa değiştirerek mi kullandım?**: Temel render döngüsü asistan ile ortaklaşa şekillendirildi. Modelin ekrana sığmaması ve materyallerin siyah çıkması gibi hataları tespit edip asistanı `mtl` dosya referanslarını ve konum matrisini düzeltmesi için yönlendirdim.
- **Projede tamamen kendim geliştirdiğim kısımlar nelerdir?**: Projenin konsept tasarımı, kullanılacak olan modelin ve 4 farklı yüksek çözünürlüklü kaplamanın (zemin, kayık, deniz, iskele) bulunup projeye entegre edilmesi, gerekli etkileşim tuşlarının planlaması ve sahne gereksinimlerinin kontrolünü bizzat ben yaptım.
