import glm

# Bu sınıf 3B dünyada gezinen sanal kameramızı (gözümüzü) temsil eder.
class Camera:
    # Kamera ilk oluşturulduğunda nerede duracağını, nereye bakacağını belirliyoruz
    def __init__(self, position=glm.vec3(0.0, 5.0, 20.0), up=glm.vec3(0.0, 1.0, 0.0), yaw=-90.0, pitch=0.0):
        self.Position = position # Kameranın x, y, z koordinatları
        self.Front = glm.vec3(0.0, 0.0, -1.0) # Kameranın burnunun baktığı yön (başlangıçta ileri yani -z yönü)
        self.Up = up # Kameranın üst yönü (genelde gökyüzü olan y eksenidir)
        self.Right = glm.vec3(1.0, 0.0, 0.0) # Kameranın sağı
        self.WorldUp = up # Dünyanın üst ekseni
        
        self.Yaw = yaw # Sağa-Sola bakış açımız (Başımızı sağa sola çevirmemiz)
        self.Pitch = pitch # Yukarı-Aşağı bakış açımız (Başımızı sallamamız)
        
        self.MovementSpeed = 10.0 # W/A/S/D ile yürüme hızımız
        self.MouseSensitivity = 0.1 # Farenin (mouse) hassasiyeti
        self.Zoom = 45.0 # Görüş açımız (FOV)
        
        # Matematiksel olarak yön vektörlerini hesaplayan fonksiyonu çağır
        self.update_camera_vectors()

    # Ekran kartına göndereceğimiz "Görünüm Matrisini" (View Matrix) hesaplayan fonksiyon
    def get_view_matrix(self):
        # lookAt fonksiyonu kameranın Nereden (Position), Nereye (Position + Front) baktığını hesaplar
        return glm.lookAt(self.Position, self.Position + self.Front, self.Up)

    # Klavyeden W,A,S,D tuşlarına basıldığında kameranın uzaydaki pozisyonunu güncelleyen fonksiyon
    def process_keyboard(self, direction, delta_time):
        velocity = self.MovementSpeed * delta_time # Hız ile geçen zamanı çarpıyoruz ki oyun kasarsa hareket yavaşlamasın
        
        if direction == "FORWARD":  # İleri git (W)
            self.Position += self.Front * velocity
        if direction == "BACKWARD": # Geri git (S)
            self.Position -= self.Front * velocity
        if direction == "LEFT":     # Sola git (A)
            self.Position -= self.Right * velocity
        if direction == "RIGHT":    # Sağa git (D)
            self.Position += self.Right * velocity
        if direction == "UP":       # Yukarı çık (Boşluk)
            self.Position += self.Up * velocity
        if direction == "DOWN":     # Aşağı in (Shift)
            self.Position -= self.Up * velocity

    # Fare hareket ettirildiğinde kameranın bakış açılarını (Yaw, Pitch) güncelleyen fonksiyon
    def process_mouse_movement(self, xoffset, yoffset, constrain_pitch=True):
        xoffset *= self.MouseSensitivity # Farenin X hareketini hassasiyetle çarp
        yoffset *= self.MouseSensitivity # Farenin Y hareketini hassasiyetle çarp

        self.Yaw += xoffset # Sağa sola bakış açısını güncelle
        self.Pitch += yoffset # Yukarı aşağı bakış açısını güncelle

        # Boynumuz kırılamayacağı için yukarı ve aşağı bakma sınırını 89 derece ile sınırlıyoruz
        if constrain_pitch:
            if self.Pitch > 89.0:
                self.Pitch = 89.0
            if self.Pitch < -89.0:
                self.Pitch = -89.0

        # Açılar değiştiği için kameranın baktığı yönü (Front, Right, Up) yeniden hesapla
        self.update_camera_vectors()

    # Açıları (Yaw ve Pitch) kullanarak kameranın İleri (Front), Sağ (Right) ve Yukarı (Up) yön oklarını matematiksel olarak hesaplayan fonksiyon
    def update_camera_vectors(self):
        front = glm.vec3()
        # Trigonometri (Sinüs ve Kosinüs) kullanılarak 3 boyutlu bir küre üzerinde yön hesaplanıyor
        front.x = glm.cos(glm.radians(self.Yaw)) * glm.cos(glm.radians(self.Pitch))
        front.y = glm.sin(glm.radians(self.Pitch))
        front.z = glm.sin(glm.radians(self.Yaw)) * glm.cos(glm.radians(self.Pitch))
        
        self.Front = glm.normalize(front) # Vektörün uzunluğunu 1'e eşitliyoruz (Normalize)
        
        # Kameranın Sağ yönünü bulmak için, İleri yönü ile Dünyanın Üst yönünü vektörel çarpıyoruz (Cross Product)
        self.Right = glm.normalize(glm.cross(self.Front, self.WorldUp))
        # Kameranın kendi üst yönünü bulmak için Sağ yönü ile İleri yönünü çarpıyoruz
        self.Up = glm.normalize(glm.cross(self.Right, self.Front))
