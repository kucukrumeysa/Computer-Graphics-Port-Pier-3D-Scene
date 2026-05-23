from OpenGL.GL import *
from PIL import Image

# Verilen bir .png dosyasını okuyup OpenGL ekran kartı hafızasına "Doku (Texture)" olarak yükleyen fonksiyon
def load_texture(path):
    try:
        # Resmi Pillow kütüphanesi ile açıyoruz
        image = Image.open(path)
        
        # OpenGL, resimlerin başlangıç noktasını (0,0) sol alt köşe olarak kabul eder,
        # Resim formatları ise genelde sol üst köşeyi baz alır. Bu yüzden resmi dikey eksende ters çeviriyoruz.
        image = image.transpose(Image.FLIP_TOP_BOTTOM)
        
        # Resmin renk verilerini (Kırmızı, Yeşil, Mavi, Saydamlık - RGBA) byte listesine çeviriyoruz
        img_data = image.convert("RGBA").tobytes()

        # Ekran kartından bu resim için yeni bir "kimlik" (ID) numarası talep ediyoruz
        tex_id = glGenTextures(1)
        
        # Bu ID'ye bağlan (Bundan sonraki ayarlar bu resme uygulanacak)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        
        # Kaplama Ayarları: Objenin boyutu resimden büyükse, resim bittikçe yanına tekrar etsin (GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT) # Yatayda tekrarla
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT) # Dikeyde tekrarla
        
        # Filtreleme Ayarları: Resim ekranda büyütülürse veya küçültülürse pikseller yumuşatılsın (GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR) # Küçülürken
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR) # Büyürken

        # Okuduğumuz byte verilerini ekran kartının belleğine gönderiyoruz
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, image.width, image.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        
        # MipMap oluştur (Uzaktaki nesneler için resmin otomatik küçültülmüş versiyonlarını yaratır ki oyun kasmasın)
        glGenerateMipmap(GL_TEXTURE_2D)
        
        return tex_id # Ekran kartındaki kimlik numarasını geri döndür (Örn: 1 numaralı doku)
        
    except Exception as e:
        # Eğer resim bulunamazsa veya okunamazsa ekrana hata mesajı yazdır
        print(f"Failed to load texture {path}: {e}")
        return None
