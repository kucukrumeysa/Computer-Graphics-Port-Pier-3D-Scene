#version 330 core
// Yukarıdaki satır OpenGL 3.3 versiyonunu kullandığımızı belirtir

// --- Çıktı ---
out vec4 FragColor; // Monitörde göreceğimiz o minicik 1 pikselin nihai rengi (Kırmızı, Yeşil, Mavi, Saydamlık)

// --- Girdiler (Vertex Shader'dan gelen veriler) ---
in vec2 TexCoord; // Resmin 2 boyutlu koordinatı
in vec3 Normal;   // Yüzeyin baktığı yön (Işık çarpışması için çok önemli)
in vec3 FragPos;  // Şu an boyadığımız pikselin dünyadaki 3 boyutlu konumu

// --- Python'dan (main.py) gelen değişkenler ---
uniform sampler2D texture1; // Yüklü olan resim/kaplama (Texture)
uniform vec3 lightDir;      // Güneş ışığının geliş yönü (Klavyeden oklarla değişen değer)
uniform vec3 viewPos;       // Kameramızın (Gözümüzün) uzaydaki konumu
uniform vec3 lightColor;    // Işığın rengi (Beyaz)
uniform bool lightOn;       // L tuşuna basılıp basılmadığı durumu (Işık Açık/Kapalı)

void main()
{
    // 1. Kaplamadaki Rengi Oku: 
    // "texture" fonksiyonu resmi alır ve bu piksele düşen rengini bulur.
    vec4 texColor = texture(texture1, TexCoord);
    
    // Eğer L tuşuyla ışıklar kapatıldıysa:
    // Sadece resmin kendi rengini ekrana ver ve ışık hesabını (aşağıyı) atla (return)
    if (!lightOn) {
        FragColor = texColor;
        return;
    }

    // --- IŞIKLANDIRMA HESABI (Phong Aydınlatma Modeli) ---

    // 2. Ambient (Ortam Işığı):
    // Zifiri karanlık olmaması için her yere çok hafif (%30) bir ışık vuruyormuş gibi yapıyoruz.
    float ambientStrength = 0.3;
    vec3 ambient = ambientStrength * lightColor;
  	
    // 3. Diffuse (Dağılan Işık - Yüzey aydınlanması):
    // Işık tam dik vuruyorsa (güneşe dönükse) çok aydınlık, açılı vuruyorsa karanlık olur.
    // "dot" çarpımı ile iki vektör arasındaki açıyı buluyoruz.
    vec3 norm = normalize(Normal);
    vec3 lightDirNorm = normalize(-lightDir);  
    float diff = max(dot(norm, lightDirNorm), 0.0);
    vec3 diffuse = diff * lightColor;
    
    // 4. Specular (Yansıma - Parlama):
    // Güneş ışığı suya veya tahtaya çarpıp doğrudan kameraya/gözümüze geliyorsa bir parlama (parlak beyaz nokta) oluşturur.
    float specularStrength = 0.5; // Parlamanın şiddeti
    vec3 viewDir = normalize(viewPos - FragPos); // Gözümüzden cisme giden vektör
    vec3 reflectDir = reflect(-lightDirNorm, norm); // Işığın çarpıp sektiği yön
    // "pow" fonksiyonu ile o yansıma lekesini küçültüyoruz (32 değeri yansımanın büyüklüğüdür)
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), 32);
    vec3 specular = specularStrength * spec * lightColor;  
        
    // 5. Nihai Rengi Birleştir:
    // Ortam ışığı + Yüzey ışığı + Parlama = Toplam Aydınlık
    // Bunu resmin kendi rengiyle (texColor) çarpıyoruz.
    vec3 result = (ambient + diffuse + specular) * texColor.rgb;
    
    // Sonucu ekrana basıyoruz! (Saydamlığı/Alpha değerini resmin orijinalinden alıyoruz)
    FragColor = vec4(result, texColor.a);
}
