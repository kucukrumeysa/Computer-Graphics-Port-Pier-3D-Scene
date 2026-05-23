from OpenGL.GL import *
import glm
from obj_loader import load_obj
from texture_loader import load_texture
import ctypes
import numpy as np

# Bu sınıf, sahneye koyduğumuz 3 Boyutlu nesneleri (Gemi, İskele vb.) temsil eder
class SceneObject:
    def __init__(self, obj_path):
        # 1. Aşama: .obj dosyasını okuyan kodumuzu çağırıp içindeki tüm materyalleri ve noktaları alıyoruz
        self.meshes = load_obj(obj_path)
        self.sub_meshes = [] # Objenin içindeki alt parçaları (kayık, deniz gibi) tutacak liste
        
        all_positions = []
        
        # 2. Aşama: Objedeki her bir farklı materyal (örn: ahşap kısmı, metal kısmı) için dön
        for mtl, mesh_info in self.meshes.items():
            vertices = mesh_info['data']
            if len(vertices) == 0: continue # Boşsa atla
            
            # Tüm köşe koordinatlarını (x,y,z) alıp bir listede topluyoruz (merkezi bulmak için lazım olacak)
            positions = vertices.reshape(-1, 8)[:, :3]
            all_positions.append(positions)
            
            # Ekran kartı hafızasında bu parça için özel bir kimlik (VAO ve VBO) oluşturuyoruz
            vao = glGenVertexArrays(1)
            vbo = glGenBuffers(1)
            
            glBindVertexArray(vao)
            glBindBuffer(GL_ARRAY_BUFFER, vbo)
            
            # Okuduğumuz nokta verilerini (vertices) ekran kartının (GPU) belleğine kopyalıyoruz
            glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
            
            # Ekran kartına diyoruz ki: "Verilerin ilk 3 sayısı Köşe Noktalarının X,Y,Z koordinatlarıdır"
            glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 8 * vertices.itemsize, ctypes.c_void_p(0))
            glEnableVertexAttribArray(0)
            
            # Ekran kartına diyoruz ki: "Sonraki 2 sayı, resmin/dokunun (Texture) X ve Y koordinatlarıdır"
            glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, 8 * vertices.itemsize, ctypes.c_void_p(3 * vertices.itemsize))
            glEnableVertexAttribArray(1)
            
            # Ekran kartına diyoruz ki: "Son 3 sayı da Normal vektörleridir (Işık ve gölge hesaplamak için gerekli yön okları)"
            glVertexAttribPointer(2, 3, GL_FLOAT, GL_FALSE, 8 * vertices.itemsize, ctypes.c_void_p(5 * vertices.itemsize))
            glEnableVertexAttribArray(2)
            
            glBindVertexArray(0)
            
            # 3. Aşama: Eğer bu parçanın bir resmi/kaplaması (Texture) varsa, o resmi yükle
            tex_id = None
            if mesh_info['texture']:
                tex_id = load_texture(mesh_info['texture'])
                
            # Parçayı listemize kaydediyoruz
            self.sub_meshes.append({
                'vao': vao,
                'vertex_count': len(vertices) // 8, # Toplam çizilecek nokta (vertex) sayısı
                'texture': tex_id
            })
            
        # 4. Aşama: "Otomatik Merkezleme" Algoritması (Bounding Box Center)
        # Obje çok sağda veya çok solda çizilmiş olabilir. Ekrana tam ortalamak için 
        # en uç noktalarını bulup matematiksel merkezini hesaplıyoruz.
        if all_positions:
            all_pos_np = np.vstack(all_positions)
            min_v = all_pos_np.min(axis=0) # Objede en dipteki x,y,z noktası
            max_v = all_pos_np.max(axis=0) # Objede en uçtaki x,y,z noktası
            center = (min_v + max_v) / 2.0 # İkisinin tam ortası (objenin ağırlık merkezi)
            self.center_offset = glm.vec3(-center[0], -center[1], -center[2]) # Objeyi geri orijine çekmek için ters yönde hareket
        else:
            self.center_offset = glm.vec3(0.0)

        # Başlangıç konumu, dönüş açısı ve boyut büyüklüğü
        self.position = glm.vec3(0.0, 0.0, 0.0)
        self.rotation = glm.vec3(0.0, 0.0, 0.0)
        self.scale = glm.vec3(1.0, 1.0, 1.0)
        
    # Model Matrisini Hesaplayan Fonksiyon (Translation * Rotation * Scale)
    def get_model_matrix(self):
        model = glm.mat4(1.0) # Etkisiz (Birim) matris ile başla
        model = glm.translate(model, self.position) # Objeyi sahnede istenilen kordinata taşı
        model = glm.rotate(model, glm.radians(self.rotation.x), glm.vec3(1.0, 0.0, 0.0)) # X ekseninde döndür
        model = glm.rotate(model, glm.radians(self.rotation.y), glm.vec3(0.0, 1.0, 0.0)) # Y ekseninde döndür
        model = glm.rotate(model, glm.radians(self.rotation.z), glm.vec3(0.0, 0.0, 1.0)) # Z ekseninde döndür
        model = glm.scale(model, self.scale) # Boyutunu büyüt veya küçült
        model = glm.translate(model, self.center_offset) # Objeyi kendi merkezine oturt
        return model

    # Objeyi Ekrana Çizen Fonksiyon
    def draw(self, shader):
        # Hesapladığımız Model matrisini ekran kartına yolluyoruz
        shader.set_mat4("model", self.get_model_matrix())
        
        # Objenin içindeki her bir alt parça (deniz, kayık vb.) için teker teker dön:
        for sub_mesh in self.sub_meshes:
            # Eğer parçanın kendi kaplaması (Texture) varsa ekran kartına o kaplamayı kullanmasını söyle
            if sub_mesh['texture']:
                glActiveTexture(GL_TEXTURE0)
                glBindTexture(GL_TEXTURE_2D, sub_mesh['texture'])
                shader.set_int("texture1", 0)
                
            # Parçayı çizmesi için ekran kartına talimat veriyoruz (Üçgenler halinde çiz)
            glBindVertexArray(sub_mesh['vao'])
            glDrawArrays(GL_TRIANGLES, 0, sub_mesh['vertex_count'])
            glBindVertexArray(0)
