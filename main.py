import pygame
from pygame.locals import *
from OpenGL.GL import *
import glm

from shader import Shader
from camera import Camera
from scene_object import SceneObject

def main():
    # Pygame kütüphanesini başlatıyoruz (pencere oluşturmak için)
    pygame.init()
    
    # Pencere boyutunu 1024x768 piksel olarak belirliyoruz
    display = (1024, 768)
    
    # OpenGL özelliklerini destekleyen bir pencere açıyoruz
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL | RESIZABLE)
    pygame.display.set_caption("Liman / Iskele 3B Sahne")

    # Derinlik testini açıyoruz. Bu sayede öndeki nesneler arkadakileri kapatır, görüntü gerçekçi olur
    glEnable(GL_DEPTH_TEST)

    # Işık ve renk hesaplamalarını yapacak olan Shader programımızı yüklüyoruz
    shader = Shader("shaders/basic.vert", "shaders/basic.frag")
    
    # Sahnemize bakacağımız kamerayı (sanal gözümüzü) oluşturuyoruz ve başlangıç konumunu ayarlıyoruz
    camera = Camera(position=glm.vec3(0.0, 5.0, 30.0))

    # Yüklenecek olan 3 boyutlu modelimizi (iskele, deniz, kayık) bilgisayarın hafızasına alıyoruz
    print("Loading port scene...")
    port_scene = SceneObject("models/port.obj")
    
    # Modelimizin sahnede duracağı konumu ayarlıyoruz (Y ekseninde biraz aşağıya çekiyoruz)
    port_scene.position = glm.vec3(0.0, -2.0, 0.0)
    port_scene.scale = glm.vec3(1.0, 1.0, 1.0)
    
    # --- Işıklandırma Ayarları ---
    # Güneşin hangi yönden vuracağını belirliyoruz
    lightDir = glm.vec3(-0.2, -1.0, -0.3)
    # Işığın rengini belirliyoruz (1,1,1 = Beyaz ışık)
    lightColor = glm.vec3(1.0, 1.0, 1.0)
    # Işığın başlangıçta açık olmasını sağlıyoruz
    lightOn = True
    # Tel kafes görünümünün başlangıçta kapalı olmasını sağlıyoruz
    wireframe = False

    # Oyun döngüsünün hızını (FPS) ayarlamak için bir saat (clock) oluşturuyoruz
    clock = pygame.time.Clock()
    
    # Fare imlecini oyun penceresine hapsediyoruz ve görünmez yapıyoruz (FPS oyunlarındaki gibi)
    pygame.event.set_grab(True)
    pygame.mouse.set_visible(False)

    # Programın sürekli çalışmasını sağlayacak olan ana render döngüsünü başlatıyoruz
    running = True
    while running:
        # Saniyede 60 kare (60 FPS) hızında çalışmasını sağlıyoruz ve geçen süreyi hesaplıyoruz
        delta_time = clock.tick(60) / 1000.0

        # Klavyeden veya fareden gelen anlık hareketleri/tıklamaları dinliyoruz
        for event in pygame.event.get():
            # Çarpı (X) tuşuna basılırsa programı kapat
            if event.type == pygame.QUIT:
                running = False
            # Klavyede bir tuşa basılırsa:
            if event.type == KEYDOWN:
                # ESC tuşuna basılırsa programı kapat
                if event.key == K_ESCAPE:
                    running = False
                    
                # Etkileşim 1: F tuşuna basılırsa Tel Kafes (Wireframe) görünümünü aç/kapat
                if event.key == K_f:
                    wireframe = not wireframe
                    if wireframe:
                        glPolygonMode(GL_FRONT_AND_BACK, GL_LINE) # Sadece çizgileri çiz
                    else:
                        glPolygonMode(GL_FRONT_AND_BACK, GL_FILL) # İçi dolu normal çiz
                        
                # Etkileşim 2: L tuşuna basılırsa Işıkları aç/kapat
                if event.key == K_l:
                    lightOn = not lightOn

            # Fare hareket ettirilirse, kameranın bakış açısını (sağa/sola/yukarı/aşağı) güncelle
            if event.type == MOUSEMOTION:
                camera.process_mouse_movement(event.rel[0], -event.rel[1])

        # Basılı tutulan tuşları kontrol et (Kamerayı uzayda yürütmek için W/A/S/D)
        keys = pygame.key.get_pressed()
        if keys[K_w]: camera.process_keyboard("FORWARD", delta_time) # İleri git
        if keys[K_s]: camera.process_keyboard("BACKWARD", delta_time) # Geri git
        if keys[K_a]: camera.process_keyboard("LEFT", delta_time) # Sola git
        if keys[K_d]: camera.process_keyboard("RIGHT", delta_time) # Sağa git
        if keys[K_SPACE]: camera.process_keyboard("UP", delta_time) # Yukarı çık
        if keys[K_LSHIFT]: camera.process_keyboard("DOWN", delta_time) # Aşağı in
        
        # Etkileşim 3: Klavyedeki yön tuşları ile güneşin (ışığın) yönünü değiştir
        if keys[K_UP]: lightDir.z -= 1.0 * delta_time
        if keys[K_DOWN]: lightDir.z += 1.0 * delta_time
        if keys[K_LEFT]: lightDir.x -= 1.0 * delta_time
        if keys[K_RIGHT]: lightDir.x += 1.0 * delta_time
        
        # Etkileşim 4: T tuşuna basılı tutulduğunda bütün sahneyi kendi etrafında döndür (Rotasyon Animasyonu)
        if keys[K_t]: port_scene.rotation.y += 50.0 * delta_time

        # Ekranın arka plan rengini gökyüzü mavisine boya
        glClearColor(0.53, 0.81, 0.92, 1.0) 
        # Bir önceki kareden kalan eski çizimleri ve derinlik (Z-Buffer) verilerini temizle
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Çizim işlemine başlamadan önce Shader (Işık ve Renk) programımızı aktif et
        shader.use()
        
        # Kameranın şu an nerede olduğunu ve nereye baktığını (View/Görünüm Matrisi) ekran kartına yolla
        shader.set_mat4("view", camera.get_view_matrix())
        
        # Perspektif ayarını (uzaktaki nesnelerin daha küçük görünmesini) yap ve ekran kartına yolla
        projection = glm.perspective(glm.radians(camera.Zoom), display[0] / display[1], 0.1, 1000.0)
        shader.set_mat4("projection", projection)
        
        # Işığın yönünü, kameranın konumunu ve ışığın açık/kapalı olma durumunu hesaplanması için ekran kartına yolla
        shader.set_vec3("lightDir", lightDir.x, lightDir.y, lightDir.z)
        shader.set_vec3("viewPos", camera.Position.x, camera.Position.y, camera.Position.z)
        shader.set_vec3("lightColor", lightColor.x, lightColor.y, lightColor.z)
        shader.set_bool("lightOn", lightOn)

        # Modeli (İskele, kayık, deniz vb.) ekrana çizdirme işlemini başlat!
        port_scene.draw(shader)

        # Hazırladığımız bu yeni görüntüyü monitöre yansıt (çift tamponlama/double buffer ile ekran yırtılmasını önle)
        pygame.display.flip()

    # Döngü biterse (Çarpıya basılırsa veya ESC'ye basılırsa) programı tamamen kapat
    pygame.quit()

# Bu Python dosyası doğrudan çalıştırıldığında (import edilmediğinde) main() fonksiyonunu başlat
if __name__ == "__main__":
    main()
