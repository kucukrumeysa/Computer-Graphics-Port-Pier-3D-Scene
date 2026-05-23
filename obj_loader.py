# .mtl (Material) Dosyasını Okuyan ve Ayrıştıran Fonksiyon
def load_mtl(filename):
    import os
    materials = {}
    current_mtl = None
    dir_name = os.path.dirname(filename) # Dosyanın bulunduğu klasörü al
    
    # .mtl dosyasını satır satır okumaya başlıyoruz
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('#'): continue # Yorum satırlarını (# ile başlayan) atla
            values = line.split() # Satırı kelimelere böl
            if not values: continue # Boş satırsa atla
            
            # Eğer satır "newmtl" kelimesi ile başlıyorsa yeni bir materyal tanımlanıyordur (örn: kayık dokusu)
            if values[0] == 'newmtl':
                current_mtl = values[1]
                materials[current_mtl] = {}
            # Eğer satır "map_Kd" kelimesi ile başlıyorsa, bu materyalin .png resim dosyasının yolunu bulmuşuzdur
            elif values[0] == 'map_Kd':
                tex_path = " ".join(values[1:]).replace("\\", "/") # Dosya yolundaki eğik çizgileri düzelt
                # .png dosyasının tam bilgisayar yolunu (path) hesapla ve kaydet
                materials[current_mtl]['map_Kd'] = os.path.normpath(os.path.join(dir_name, "..", tex_path))
    return materials

# .obj (3B Model) Dosyasını Okuyan ve OpenGL Formatına Çeviren Fonksiyon
def load_obj(filename):
    import os
    import numpy as np
    
    # Modelin içinden çıkacak verileri tutacağımız geçici listeler
    vertices = [] # Köşe noktaları (x, y, z)
    normals = [] # Işık için yüzeyin baktığı yön okları (x, y, z)
    texcoords = [] # Kaplamanın 2 boyutlu resim üzerindeki yeri (u, v)
    
    meshes = {} # Alt parçaları (kayık, deniz, vs.) tutacağımız sözlük
    current_mtl = "default"
    meshes[current_mtl] = []
    
    materials = {}
    dir_name = os.path.dirname(filename)
    
    # .obj dosyasını satır satır okumaya başla
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('#'): continue
            values = line.split()
            if not values: continue
            
            # mtllib: Bu objenin hangi .mtl dosyasını kullandığını söyler
            if values[0] == 'mtllib':
                mtl_filename = " ".join(values[1:])
                mtl_path = os.path.join(dir_name, mtl_filename)
                if os.path.exists(mtl_path):
                    materials = load_mtl(mtl_path) # Yukarıdaki fonksiyonu çağırıp materyalleri yükle
                else:
                    print(f"Warning: mtl file not found at {mtl_path}")
            
            # usemtl: Objeyi okurken şu andan itibaren şu materyale (örn: denize) geçiş yapıldığını belirtir
            elif values[0] == 'usemtl':
                current_mtl = values[1]
                if current_mtl not in meshes:
                    meshes[current_mtl] = []
            
            # v (Vertex): Modelin bir köşe noktasının x, y, z koordinatlarını listeye ekle
            elif values[0] == 'v':
                vertices.append([float(v) for v in values[1:4]])
            
            # vn (Vertex Normal): Noktanın dışa (ışığa) bakan yönünü listeye ekle
            elif values[0] == 'vn':
                normals.append([float(v) for v in values[1:4]])
            
            # vt (Vertex Texture): Kaplama (resim) koordinatlarını listeye ekle
            elif values[0] == 'vt':
                texcoords.append([float(v) for v in values[1:3]])
            
            # f (Face/Yüzey): Yüzeyi oluşturan köşeleri birleştirir.
            elif values[0] == 'f':
                face_vertices = values[1:]
                
                # Çokgen (4, 5 köşeli) yüzeyleri OpenGL'in anlayabilmesi için Üçgenlere bölen algoritma (Triangle Fan)
                for i in range(1, len(face_vertices) - 1):
                    indices = [face_vertices[0], face_vertices[i], face_vertices[i+1]]
                    
                    # Üçgenin her bir köşesi (nokta/resim/normal) için dön
                    for index in indices:
                        v_idx, t_idx, n_idx = -1, -1, -1
                        parts = index.split('/')
                        if len(parts) > 0 and parts[0]: v_idx = int(parts[0]) - 1 # Vertex no
                        if len(parts) > 1 and parts[1]: t_idx = int(parts[1]) - 1 # Texture no
                        if len(parts) > 2 and parts[2]: n_idx = int(parts[2]) - 1 # Normal no
                        
                        # Köşe noktası verisini bu parçanın listesine ekle
                        if v_idx >= 0 and v_idx < len(vertices):
                            meshes[current_mtl].extend(vertices[v_idx])
                        else:
                            meshes[current_mtl].extend([0.0, 0.0, 0.0])
                            
                        # Resim koordinatı verisini ekle
                        if t_idx >= 0 and t_idx < len(texcoords):
                            meshes[current_mtl].extend(texcoords[t_idx])
                        else:
                            meshes[current_mtl].extend([0.0, 0.0])
                            
                        # Normal (ışık yönü) verisini ekle
                        if n_idx >= 0 and n_idx < len(normals):
                            meshes[current_mtl].extend(normals[n_idx])
                        else:
                            meshes[current_mtl].extend([0.0, 1.0, 0.0])
                            
    # Elde ettiğimiz yüz binlerce sayıyı, ekran kartının çok hızlı işleyebileceği Numpy Numpy array (dizi) formatına çevir
    result_meshes = {}
    for mtl, data in meshes.items():
        if len(data) > 0:
            result_meshes[mtl] = {
                'data': np.array(data, dtype=np.float32),
                'texture': materials.get(mtl, {}).get('map_Kd', None) # Bu parçanın resim yolunu da ekle
            }
            
    return result_meshes
