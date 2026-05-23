from OpenGL.GL import *
from OpenGL.GL import shaders
import OpenGL.GL.shaders

# Ekran Kartındaki (GPU) programlarımızı (Vertex ve Fragment Shader) derleyip hazırlayan sınıf
class Shader:
    def __init__(self, vertex_file, fragment_file):
        # 1. Aşama: .vert (Vertex Shader) dosyasını normal bir metin dosyası gibi okuyoruz
        with open(vertex_file, 'r', encoding='utf-8') as f:
            vertex_src = f.read()
            
        # 2. Aşama: .frag (Fragment Shader) dosyasını normal bir metin dosyası gibi okuyoruz
        with open(fragment_file, 'r', encoding='utf-8') as f:
            fragment_src = f.read()

        try:
            # 3. Aşama: Okuduğumuz metinleri ekran kartının C diline benzeyen derleyicisine (compiler) veriyoruz
            vertex_shader = shaders.compileShader(vertex_src, GL_VERTEX_SHADER)
            fragment_shader = shaders.compileShader(fragment_src, GL_FRAGMENT_SHADER)
            
            # 4. Aşama: İki shader kodunu birleştirip (link) tek bir "Ekran Kartı Programı" oluşturuyoruz
            self.ID = shaders.compileProgram(vertex_shader, fragment_shader)
        except Exception as e:
            # Kodlarda (GLSL içinde) söz dizimi hatası varsa burası çalışır
            print("Shader Compilation Error:", e)
            self.ID = None

    # Bu Shader programını aktif hale getir ("Şimdi bu renk formülünü kullanarak çiz!" komutu)
    def use(self):
        if self.ID:
            glUseProgram(self.ID)

    # Aşağıdaki fonksiyonlar, Python'dan ekran kartındaki GLSL kodunun içine veri/değişken yollamak içindir
    
    # Tam sayı (integer) yollamak için
    def set_int(self, name, value):
        glUniform1i(glGetUniformLocation(self.ID, name), value)

    # Ondalıklı sayı (float) yollamak için
    def set_float(self, name, value):
        glUniform1f(glGetUniformLocation(self.ID, name), value)

    # 3'lü vektör (Örn: Işık yönü x, y, z) yollamak için
    def set_vec3(self, name, v1, v2, v3):
        glUniform3f(glGetUniformLocation(self.ID, name), v1, v2, v3)
        
    # 4x4 Matris (Örn: Model, View, Projection) yollamak için
    def set_mat4(self, name, mat):
        import glm
        # GLM matrisini ekran kartının belleğine tek boyutlu dizi olarak yolluyoruz
        glUniformMatrix4fv(glGetUniformLocation(self.ID, name), 1, GL_FALSE, glm.value_ptr(mat))

    # True/False (Boolean) değer yollamak için (Ekran kartında bool'lar 1 ve 0 olarak çalışır)
    def set_bool(self, name, value):
        glUniform1i(glGetUniformLocation(self.ID, name), 1 if value else 0)
