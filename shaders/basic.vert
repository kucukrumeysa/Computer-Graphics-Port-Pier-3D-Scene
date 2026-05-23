#version 330 core
// Yukarıdaki satır OpenGL 3.3 versiyonunu kullandığımızı belirtir

// --- Girdiler (Python'dan ekran kartına gelen veriler) ---
layout (location = 0) in vec3 aPos;      // 0 numaralı kanaldan Köşe Koordinatları (x,y,z) gelir
layout (location = 1) in vec2 aTexCoord; // 1 numaralı kanaldan Resim (Texture) Koordinatları (u,v) gelir
layout (location = 2) in vec3 aNormal;   // 2 numaralı kanaldan Yüzeyin Baktığı Yön (Normal) okları gelir

// --- Çıktılar (Buradan Fragment Shader'a gönderilecek veriler) ---
out vec2 TexCoord; // Resmi piksel boyayan koda gönderiyoruz
out vec3 Normal;   // Işık hesaplanması için yüzey yönünü gönderiyoruz
out vec3 FragPos;  // Dünyadaki asıl 3 boyutlu konumunu gönderiyoruz

// --- Matrisler (Python'daki glm hesaplamaları buraya gelir) ---
uniform mat4 model;      // Nesnenin konumu, dönüşü, boyutu
uniform mat4 view;       // Kameranın konumu ve nereye baktığı
uniform mat4 projection; // Perspektif (uzaktaki cisimlerin küçülmesi efekti)

void main()
{
    // 1. Köşenin 3B dünyadaki gerçek yerini hesapla (Model matrisi ile çarparak)
    FragPos = vec3(model * vec4(aPos, 1.0));
    
    // 2. Normal yönünü, nesne dönmüş olsa bile doğru kalması için ayarla
    Normal = mat3(transpose(inverse(model))) * aNormal;
    
    // 3. Resim koordinatlarını (Texture) doğrudan diğer koda ilet
    TexCoord = aTexCoord;
    
    // 4. Ekrana Çizim Formülü: Noktanın monitördeki (2 boyutlu) nihai yerini bul!
    // Sırasıyla: Önce nesneyi dünyada yerine koy, sonra kameraya göre yerini bul, sonra perspektif uygula.
    gl_Position = projection * view * vec4(FragPos, 1.0);
}
