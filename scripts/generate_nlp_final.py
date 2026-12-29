"""Build the NLP final course from the 20 questions in NLP_2026-soru-havuzu.pdf (units 3-12).

Text markup: `code`, **bold**, and newlines. Everything else is HTML-escaped.
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src" / "data"
COURSE_ID = "mesut_nlp_final"
COURSE_NAME = "mesut hocanın nlp 1. dönem final"
SELF_GRADE = ["Bildim", "Bilemedim"]


def html(text):
    text = escape(text.strip(), quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return text.replace("\n", "<br>")


def test(title, source, why, question, options, correct, explanation):
    return dict(title=title, kind="Çoktan seçmeli (tek doğru)", source=source, why=why,
                question=question, options=options, correct="ABCD".index(correct),
                explanation=explanation)


def open_ended(title, kind, source, why, question, explanation):
    # Self-graded: the learner reveals the answer, then picks "Bildim" or "Bilemedim".
    return dict(title=title, kind=kind, source=source, why=why, question=question,
                type="open", options=SELF_GRADE, correct=0, explanation=explanation)


UNITS = [
    (3, "Önceden eğitilmiş bir modelin ince ayarı", [
        test("Adam ve AdamW arasındaki temel fark", "Bölüm Soruları, Soru 12",
             "Optimizasyon algoritmalarının iç işleyişine dair API ezberiyle cevaplanamayan bir ayrım ister.",
             "Adam ve AdamW optimize edicileri arasındaki temel fark nedir?",
             ["AdamW farklı bir öğrenme oranı (learning rate) planlayıcısı kullanır.",
              "AdamW, ayrıştırılmış ağırlık azaltma (decoupled weight decay) düzenlemesini (regularization) içerir.",
              "AdamW yalnızca transformer modelleriyle çalışır.",
              "AdamW, Adam'dan daha az bellek gerektirir."], "B",
             """AdamW'deki "W", "Weight Decay" (ağırlık azaltma) anlamına gelir. Normal Adam algoritması, ağırlık güncellemeleri sırasında weight decay'i gradyanla karıştırır. AdamW bu düzenleme işlemini matematiksel olarak ayırarak (decoupled) overfitting'i daha başarılı biçimde engeller."""),
        test("Eğitim döngüsündeki işlem sırası", "Bölüm Soruları, Soru 13",
             "`optimizer.step()`, `lr_scheduler.step()` ve `zero_grad()` çağrılarının yeri sık karıştırılır; seçenekler birbirine çok yakın.",
             "Bir eğitim döngüsünde (training loop) işlemlerin doğru sırası nedir?",
             ["İleri yayılım (Forward pass) → Geri yayılım (Backward pass) → Optimizer adımı → Gradyanları sıfırlama (Zero gradients)",
              "İleri yayılım → Geri yayılım → Optimizer adımı → Scheduler adımı → Gradyanları sıfırlama",
              "Gradyanları sıfırlama → İleri yayılım → Optimizer adımı → Geri yayılım",
              "İleri yayılım → Gradyanları sıfırlama → Geri yayılım → Optimizer adımı"], "B",
             """PyTorch ile döngü yazarken sıralama kritiktir:
1. Modeli veriden geçirip hatayı buluruz (forward).
2. Hatayı geriye yayarız (`loss.backward()`).
3. Optimizer ağırlıkları günceller (`optimizer.step()`).
4. Scheduler öğrenme oranını ayarlar (`lr_scheduler.step()`).
5. Bir sonraki adıma temiz başlamak için gradyanları sıfırlarız (`optimizer.zero_grad()`)."""),
    ]),
    (4, "Modellerin ve tokenizer'ların paylaşılması", [
        test("upload_file yerine Git-LFS zorunluluğu", "Bizim Sorularımız, Soru 2",
             "`huggingface_hub` API'sinin sayısal sınırını ve arka plandaki aktarım mekanizmasını bilmeyi gerektirir.",
             "`huggingface_hub` kütüphanesindeki `upload_file` fonksiyonu yerine Git-LFS kullanılmasını zorunlu kılan temel teknik kısıtlama nedir?",
             ["`upload_file` fonksiyonunun 5 GB'den büyük dosyaları desteklememesi.",
              "`upload_file` yönteminin yalnızca metin (`.txt` / `.json`) dosyalarını yükleyebilmesi.",
              "`upload_file` ile yüklenen depoların özel (private) yapılamaması.",
              "`upload_file` fonksiyonunun yalnızca PyTorch tensörlerini kabul etmesi."], "A",
             "`upload_file` HTTP POST istekleriyle çalışır ve yerel ortamda Git kurulumu gerektirmez; ancak 5 GB üzerindeki dosyaları işleyemez. Büyük model ağırlıkları (büyük `.bin` veya `.safetensors` dosyaları) için Git-LFS kullanımı zorunludur."),
        test("Model kartındaki YAML frontmatter", "Bizim Sorularımız, Soru 3",
             "Hub'ın arama filtreleri ve canlı çıkarım aracının hangi dosyadaki hangi alandan beslendiğini ayırt etmeyi gerektirir.",
             "Bir modelin Hugging Face Hub üzerinde dil/görev filtrelerinde doğru indekslenmesini ve web sayfasındaki canlı test aracının (Hosted Inference API) otomatik açılmasını sağlayan yapı hangisidir?",
             ["`config.json` dosyasındaki model mimari parametreleri.",
              "`README.md` (Model Kartı) dosyasının en başındaki YAML frontmatter meta veri bloğu.",
              "Model ağırlık dosyasının uzantısı (`.safetensors` veya `.bin`).",
              "`tokenizer_config.json` dosyasındaki özel token haritaları."], "B",
             "Model kartının başındaki `---` ile ayrılan YAML meta verileri (`language: tr`, `pipeline_tag: text-classification` vb.), Hub arama filtrelerini ve tarayıcıdaki canlı çıkarım widget'ını doğrudan yönetir."),
    ]),
    (5, "Datasets kütüphanesi", [
        open_ended("return_overflowing_tokens ile sütun uyuşmazlığı", "Açık uçlu",
             "Bizim Sorularımız, 5.3 bölümü, Soru 8",
             "Hatanın nedenini veri kümesi satır sayısı ile eski/yeni sütunlar arasındaki ilişkiye dayandırmayı ve iki farklı çözümü açıklamayı gerektirir.",
             "Uzun metinleri `return_overflowing_tokens=True` ile birden fazla parçaya bölen bir fonksiyonu `map()` ile uyguladığınızda sütun uzunlukları uyuşmadığı için hata alıyorsunuz. Bu hata neden oluşur ve nasıl çözülür?",
             "Fonksiyon bir örnekten birden fazla satır ürettiği için yeni sütunların satır sayısı eski sütunlarınkiyle uyuşmaz. En yaygın çözüm, `map()` çağrısında `remove_columns=dataset.column_names` ile eski sütunları kaldırmaktır. Alternatif olarak eski sütunlar, yeni satır sayısına uyacak şekilde çoğaltılabilir."),
        open_ended("Streaming modda shuffle nasıl çalışır?", "Açık uçlu",
             "Bizim Sorularımız, 5.4 bölümü, Soru 11",
             "Bellek eşlemeli tam karıştırma ile akış (streaming) modundaki tampon tabanlı yaklaşık karıştırmayı birbirinden ayırmayı gerektirir.",
             "Akış (streaming) modunda yüklenen bir `IterableDataset` üzerinde `shuffle(buffer_size=10_000, seed=42)` çağrıldığında karıştırma nasıl yapılır?",
             "Veri setinin tamamı indirilip karıştırılmaz. Örnekler 10.000 elemanlık bir tampona (buffer) alınır ve sıradaki örnek bu tampondan rastgele seçilir. Yani karıştırma yaklaşık (yerel) olarak yapılır; tampon büyüdükçe karıştırma kalitesi artar."),
    ]),
    (6, "Tokenizers kütüphanesi", [
        test("BPE ve WordPiece: birleştirme puanı ve kodlama", "Bizim Sorularımız, Soru 2",
             "İki algoritmanın hem eğitim (merge) hem kodlama (encoding) davranışını birlikte karşılaştırmayı gerektirir; seçeneklerde bilinçli olarak yer değiştirilmiş ifadeler var.",
             "Byte-Pair Encoding (BPE) ve WordPiece algoritmaları arasındaki birleştirme (merge) puanı ve metin kodlama (encoding) farkı hakkında aşağıdakilerden hangisi doğrudur?",
             ["BPE en yüksek puana sahip çifti birleştirirken, WordPiece yalnızca en sık görülen (frekansı en yüksek) çifti birleştirir.",
              "WordPiece, çiftin frekansını tek tek parçaların frekans çarpımına bölerek nadir parçalara öncelik veren bir skor formülü kullanır; kodlama yaparken ise sözlüğün başından başlayan en uzun alt kelimeyi (longest subword) seçer.",
              "BPE kodlama yaparken sözlükteki en uzun alt kelimeyi seçer; WordPiece ise öğrendiği birleştirme kurallarını sırayla uygular.",
              "BPE bilinmeyen karakterlerde tüm kelimeyi `[UNK]` yaparken, WordPiece kelimeyi karakterlerine bölüp yalnızca bilinmeyen karakteri `[UNK]` yapar."], "B",
             """BPE en sık görülen çifti birleştirirken WordPiece
`frekans(çift) / (frekans(eleman1) × frekans(eleman2))`
formülüyle, tek başına nadir olan parçaları içeren çiftlere öncelik verir. Ayrıca kodlama aşamasında BPE öğrendiği birleştirme kurallarını sırayla uygularken WordPiece, sözlüğün başından başlayarak orada yer alan en uzun alt kelimeyi seçerek ilerler."""),
        test("Unigram algoritmasının çalışma yönü ve kayıp mantığı", "Bizim Sorularımız, Soru 3",
             """Unigram'ın "büyük sözlükten budama" yönünü, kayıp (loss) hesabını ve Viterbi ile kodlama aşamasını birlikte kavramayı gerektirir.""",
             "Unigram tokenizasyon algoritmasını BPE ve WordPiece algoritmalarından ayıran temel yönlü eğitim stratejisi nedir?",
             ["Unigram, tek karakterlik küçük bir sözlükle başlayıp en sık geçen alt kelimeleri ekleyerek büyür.",
              "Unigram, büyük bir aday sözlükle başlar ve derlem üzerindeki toplam kaybı (loss) en az artıran / kayba katkısı en düşük olan belirteçleri belirli oranlarda (%10–20) budayarak/çıkararak hedeflenen sözlük boyutuna ulaşır.",
              "Unigram, eğitim sırasında herhangi bir kayıp (loss) hesabı yapmaz, yalnızca kelime frekanslarına bakar.",
              "Unigram, metinleri tokenize ederken en uzun alt kelime kuralını kullanır ve Viterbi algoritmasına ihtiyaç duymaz."], "B",
             """BPE ve WordPiece küçük sözlükle başlayıp birleştirme kuralları eklerken Unigram tam tersi yönde çalışır: Büyük bir kelime dağarcığıyla başlar ve her adımda derlem üzerindeki kaybı en az artıran ("daha az ihtiyaç duyulan") belirteçleri çıkararak ilerler. Metinleri bölerken ise Viterbi algoritması ile en yüksek olasılıklı segmentasyonu bulur."""),
    ]),
    (7, "Klasik NLP görevleri", [
        open_ended("-100 yerine O sınıfı vermek", "Hata yorumlama / açık uçlu", "Ekip sınavı, Q10",
             "`-100` yok sayılan hedef ile gerçek bir sınıf kimliği olan `0` arasındaki farkı; kayıp hesabına katılan hedef sayısını sayarak açıklamayı gerektirir.",
             """Temsili bir token sınıflandırma örneğinde loss `CrossEntropyLoss(ignore_index=-100)` ile hesaplanıyor. Beş konumlu hedef dizisi `[-100, 1, -100, 2, -100]` olsun. İlk ve son konum özel tokenlara aittir; ortadaki `-100` ise etiket verilmeyen bir alt kelime konumudur. Bu örneğin sınıf sözlüğünde `O` sınıfının kimliği `0`'dır.
Yalnız ilk ve son hedef yanlışlıkla `0` yapılıyor: `[0, 1, -100, 2, 0]`. Loss hesabına katılan hedef sayısı neden 2'den 4'e çıkar?
Hata nedir, neden olur, en küçük düzeltme ve yeniden test nedir?""",
             """`-100` uygun loss hesabında yok sayılan hedeftir; `0` ise bu örnekte gerçek `O` sınıfıdır. İki özel konum da hedefe katıldığı için loss hesabına giren hedef sayısı 2'den 4'e çıkar.
**En küçük düzeltme:** Özel konumları yeniden `-100` yapmak ve aynı hedeflerle hedef sayısını ve hizalamayı yeniden kontrol etmek.
**Not:** `O` sınıfının kimliği her veri sözlüğünde `0` olmak zorunda değildir. Bu soru bir `attention_mask` testi veya ölçülmüş bir loss artışı değildir."""),
        open_ended("MLM değerlendirmesinde maske neden sabitlenir?", "Hata yorumlama / açık uçlu (üç alt soru)",
             "Ekip sınavı, Q12",
             "Aynı model ağırlıklarıyla bile hedef konumlar değiştiğinde ölçümün değişebileceğini görüp doğrulama maskelemesini sabitleme çözümünü ve yeniden test kontrolünü açıklamayı gerektirir.",
             """Aynı MLM modelinin ağırlıkları değiştirilmeden, aynı doğrulama metinleri iki kez değerlendiriliyor. Model `eval()` modunda; gradyan ve optimizer adımı yok. Ancak doğrulamada `DataCollatorForLanguageModeling` her seferinde farklı konumlar seçip dinamik maskeleme yapıyor. İki değerlendirmede loss ve perplexity farklı çıkıyor.
1. Bu fark neden tek başına modelin kötüleştiğini göstermez?
2. Eğitimde dinamik maskelemeyi korurken doğrulama karşılaştırmasını nasıl daha tutarlı yaparsın?
3. Düzeltme sonrası aynı girdide neyi kontrol edersin? `input_ids`, `labels` ve maskelenmek üzere seçilen hedef konumlarını düşün.""",
             """1. Model aynı olsa da değerlendirilen hedef konumları değiştiği için aynı tahmin problemi ölçülmemiştir; bu yüzden fark tek başına kötüleşme göstergesi değildir.
2. Doğrulama verisine maskelemeyi bir kez uygulayıp oluşan `input_ids`, `attention_mask` ve `labels` alanlarını saklarsın; değerlendirmede yeniden maskelemeyen bir collator (örneğin `default_data_collator`) kullanırsın. Eğitimde dinamik maskeleme devam edebilir.
3. Tekrar değerlendirmede aynı bozulmuş girdilerin ve hedeflerin kullanıldığını; seçilen konumların özgün token kimliklerini hedeflediğini, diğer hedeflerin `-100` ile dışlandığını kontrol edersin.
Bu düzeltme yalnız değişen maskeden kaynaklanan karşılaştırma sorununu giderir. Farklı donanım veya çekirdeklerin bit düzeyinde aynı sonucu vereceği ya da modelin genellemesinin kanıtlandığı söylenmez."""),
    ]),
    (8, "Yardım isteme ve hata ayıklama", [
        open_ended("Forumda paylaşılması gereken bilgiler", "Açık uçlu", "Özgün Sorular ve Cevapları, Soru 2",
             "İyi bir hata raporunun bileşenlerini (başlık, açıklama, kod, tam hata mesajı, minimal tekrarlanabilir örnek) eksiksiz sıralamayı gerektirir.",
             "Hugging Face forumlarında bir modelin eğitimi sırasında karşılaştığınız hatayla ilgili yardım isterken hangi bilgileri paylaşmalısınız?",
             "Sorunu açıklayan bir başlık, hatanın ne zaman oluştuğunu belirten bir açıklama, ilgili kod parçaları ve hata mesajının tamamı paylaşılmalıdır. Kod düzenli biçimde yazılmalı ve mümkünse hatanın tekrar oluşturulmasını sağlayan küçük bir örnek verilmelidir. Böylece diğer kullanıcılar sorunu daha kolay anlayıp çözüm önerebilir."),
        open_ended("Ham metin nedeniyle input_ids hatası", "Açık uçlu", "Özgün Sorular ve Cevapları, Soru 3",
             "Hata mesajındaki eksik alanı (`input_ids`) veri hazırlama aşamasındaki eksik tokenizasyonla ilişkilendirmeyi gerektirir.",
             "Bir Transformer modelini eğitirken `input_ids` hatası alıyorsunuz ve eğitim verilerinizin hâlâ ham metinlerden oluştuğunu fark ediyorsunuz. Bu sorunun nedeni ne olabilir ve nasıl çözülür?",
             "Sorunun nedeni, ham metinlerin modelin beklediği sayısal token kimliklerine dönüştürülmemiş olması olabilir. Veriler uygun tokenizer kullanılarak işlenmeli ve `input_ids` gibi modelin beklediği girdiler oluşturulmalıdır. Ardından veri kümesinin doğru biçimde hazırlandığı kontrol edilmelidir."),
    ]),
    (9, "Demo oluşturma ve paylaşma", [
        open_ended("Gradio'da oturum durumu (state) ve kısıtı", "Açık uçlu",
             "RotaNLP Takımının Özgün Soruları, Soru 3",
             "Fonksiyon imzası, dönüş değeri ve arayüz bileşenleri olmak üzere üç ayrı adımı; ayrıca durumun kullanıcılar arasında paylaşılmadığı kısıtını birlikte açıklamayı gerektirir.",
             "Gradio demolarında (örneğin bir sohbet botu uygulamasında) sayfa yüklemesi içindeki birden fazla kullanıcı gönderiminde verilerin kalıcı olmasını (hafızada tutulmasını) sağlamak için fonksiyon tasarımı ve arayüz tanımlamasında hangi adımların atılması gerekmektedir? Oturum durumunun kullanıcılar arası veri paylaşımı açısından kısıtı nedir?",
             """1. Fonksiyona arayüzün durumunu temsil eden ek bir parametre (geçmiş/state) eklenmelidir.
2. Fonksiyonun sonunda güncellenmiş durum değeri ek bir dönüş değeri olarak geri döndürülmelidir.
3. Arayüz tanımında giriş ve çıkış bileşeni olarak `state` (durum) eklenmelidir.
**Kısıt:** Oturum durumu (state), modelinizin farklı kullanıcıları arasında veri paylaşımını sağlamaz; yalnızca o anki bireysel oturumun verilerini korur."""),
        open_ended("""gr.Audio bileşeninde type="numpy\"""", "Açık uçlu",
             "RotaNLP Takımının Özgün Soruları, Soru 4",
             "Gradio'nun ses verisini fonksiyona hangi veri yapısıyla ilettiğini ve fonksiyonun hangi biçimde çıktı döndürmesi gerektiğini bilmeyi gerektirir.",
             """Ses işleme fonksiyonu (örneğin sesi tersine çeviren bir uygulama) yazarken `gr.Audio` bileşeninin `type` parametresinin `"numpy"` olarak ayarlanması, fonksiyona iletilen verinin yapısını nasıl değiştirir ve fonksiyonun bu veriyi işleyebilmesi için hangi biçimde bir çıktı/demet döndürmesi gerekir?""",
             """`type="numpy"` olarak ayarlandığında ses verisi fonksiyona (örnekleme hızı, veri) yani `(sr, veri)` biçiminde bir NumPy dizisi demeti (tuple) olarak iletilir.
Fonksiyonun bu veriyi işleyip oynatılabilir bir ses çıktısı verebilmesi için yine aynı formatta, yani örnekleme hızı ve NumPy veri dizisini içeren `(sr, ters_cevrilmis_ses)` biçiminde bir demet döndürmesi gerekir."""),
    ]),
    (10, "Yüksek kaliteli veri kümeleri derlemek", [
        test("Argilla'da token sınıflandırma sorusu türü", "Soru 2",
             "Argilla'nın soru (`Question`) türlerini ve hangi türün metin içindeki aralıkları (span) etiketlemek için kullanıldığını ayırt etmeyi gerektirir.",
             """Argilla'da kelime işaretleme (token classification) görevi için kullanılması gereken en uygun soru ("Question") türü hangisidir?""",
             ["`LabelQuestion`", "`TextQuestion`", "`RatingQuestion`", "`SpanQuestion`"], "D",
             "Kelime işaretlemede metnin belirli aralıkları (token'lar) etiketlendiği için aralık seçimine izin veren `SpanQuestion` kullanılmalıdır."),
        test("Argilla veri setini Hub'a aktarma sırası", "Soru 3",
             "Argilla'dan Hugging Face Hub'a aktarımda kullanılan metot adlarını ve birbirini izleyen dönüştürme sırasını bilmeyi gerektirir.",
             "Etiketlemesi tamamlanan bir Argilla veri setini Hugging Face Hub'a yüklemek (export) için hangi metotlar sırasıyla kullanılmalıdır?",
             ["Önce `to_datasets()`, sonra `to_hub()`", "Önce `to_hub()`, sonra `to_datasets()`",
              "Önce `push_to_hub()`, sonra `save_to_disk()`", "Önce `export_data()`, sonra `upload_hub()`"], "A",
             "Önce Argilla veri seti `to_datasets()` ile Hugging Face `Dataset` nesnesine dönüştürülür, ardından `to_hub()` (veya ilgili Hub'a aktarım metodu) ile yüklenir."),
    ]),
    (11, "Büyük dil modellerinin ince ayarlanması", [
        open_ended("LoRA parametre hesabı ve mimari avantajı", "Açık uçlu (hesaplama + yorum)",
             "Özgün Mimari Soruları, Soru 1",
             "Tam ince ayar ile LoRA parametre sayılarını hesaplayıp oranı yorumlamayı; ayrıca bellek, dondurulmuş temel model ve birleştirme (`merge_and_unload`) avantajlarını açıklamayı gerektirir.",
             "LoRA yönteminde önceden eğitilmiş bir ağırlık matrisi `W ∈ ℝ^(d×k)` dondurulur ve güncelleme `ΔW = BA` biçiminde iki küçük matrisin çarpımı olarak öğrenilir (`B ∈ ℝ^(d×r)`, `A ∈ ℝ^(r×k)`, `r ≪ min(d,k)`). `d = k = 4096` ve `r = 8` için tam ince ayar ile LoRA arasındaki eğitilebilir parametre sayısını karşılaştırın ve bu yaklaşımın mimari avantajını açıklayın.",
             """Tam ince ayarda bu tek matris için 4096 × 4096 = 16.777.216 parametre güncellenirken, LoRA'da yalnızca r(d+k) = 8 × 8192 = 65.536 parametre eğitilir. Bu, orijinal sayının yaklaşık %0,39'una denk gelir.
**Parametre hesabı:** Tam ince ayar d × k parametre gerektirir. LoRA ise ΔW'yi B ve A olarak ayrıştırdığı için d × r + r × k = r(d+k) parametre eğitir. Rank r küçük tutulduğu sürece azalma çok büyüktür.
**Mimari avantaj:** Temel model ağırlıkları dondurulduğu için yalnızca adaptör parametreleri (ve bunlara ait optimizer durumları) GPU belleğinde tutulur; taban model daha düşük hassasiyette yüklenebilir (QLoRA). Bu da büyük modellerin tüketici sınıfı GPU'larda ince ayarlanmasına imkân tanır.
**Çıkarım gecikmesi:** Eğitim sonrasında W′ = W + ΔW işlemiyle adaptör ağırlıkları temel modele birleştirilebilir (`merge_and_unload()`). Böylece çıkarım sırasında ek gecikme oluşmaz. Birleştirilmemiş adaptörler ise `load_adapter()` / `set_adapter()` ile görevler arasında kolayca değiştirilebilir."""),
        open_ended("SFT'de aşırı öğrenme (overfitting)", "Açık uçlu", "Özgün Mimari Soruları, Soru 2",
             "Kayıp eğrilerindeki örüntüyü teşhis edip alınacak önlemleri sıralamayı; ayrıca yalnızca kayıp değerine bakmanın neden yetersiz olduğunu nitel değerlendirmeyle gerekçelendirmeyi gerektirir.",
             "Bir SFT eğitimi sırasında eğitim kaybı sürekli azalırken doğrulama kaybı bir noktadan sonra artmaya başlamıştır. Bu durum neyi gösterir, hangi önlemler alınabilir ve yalnızca kayıp değerine bakmak neden yeterli değildir?",
             """Bu örüntü aşırı öğrenmenin (overfitting) klasik işaretidir: Model, genellenebilir örüntüler yerine eğitim örneklerini ezberlemeye başlamıştır.
**Önlemler:** Eğitim adımlarının azaltılması (`max_steps` veya `num_train_epochs` değerini düşürmek), veri setinin büyütülmesi ve veri kalitesi/çeşitliliğinin doğrulanması önerilir. LoRA kullanılıyorsa `lora_dropout` değeri düzenlileştirme için artırılabilir.
**Kayıp neden tek başına yetmez?** Kayıp iyi görünürken model istenmeyen davranışlar geliştirebilir; kayıp eğrisi şablon uyumu, biçimlendirme tutarlılığı veya alan bilgisinin korunması gibi sorunları göstermez.
**Nitel değerlendirme:** Modelin gerçek çıktıları düzenli olarak incelenmeli, ardından ayrılmış (held-out) test verisi ve benchmark'larla doğrulama yapılmalıdır.
**Teşhis ayrıntısı:** Sağlıklı eğitimde eğitim ve doğrulama kayıpları arasındaki fark küçüktür. Doğrulama kaybının eğitim kaybına göre belirgin biçimde daha yavaş azalması veya artması overfitting'e işaret eder. Aşırı düşük kayıp değerleri ezberleme (memorization) şüphesi doğurur; model yeni ve benzer örneklerde kötü performans gösterir, çıktılarda çeşitlilik azalır ve yanıtlar eğitim örneklerine aşırı benzer."""),
    ]),
    (12, "Akıl yürüten modeller inşa etmek", [
        open_ended("GRPO'da KL ıraksama cezası", "Açık uçlu", "Sunum Değerlendirme Soruları, Orta Soru",
             "KL cezasının referans modelle ilişkisini ve β katsayısının öğrenme hızı/kararlılık üzerindeki etkisini yorumlamayı gerektirir.",
             "GRPO'nun hedef fonksiyonunda yer alan KL ıraksama (KL divergence) cezasının görevi nedir?",
             """Eğitilen modelin, başlangıçtaki (referans) modelden çok fazla uzaklaşmasını engeller.
Böylece model yeni şeyler öğrenirken anlamsız cevaplar üretmeye başlamaz ve önceden bildiklerini unutmaz.
**Ek not:** Bu cezanın etkisi β katsayısıyla ayarlanır. β yüksek olursa model yavaş öğrenir; düşük olursa model kararsızlaşabilir."""),
        test("Tüm cevaplar doğruyken GRPO avantajı", "Sunum Değerlendirme Soruları, Zor Soru",
             "Avantajın mutlak değil grup içi göreceli bir ölçü olduğunu kavramayı; tüm ödüller eşitken (1 − 1 = 0) güncellemenin neden sıfırlandığını görmeyi gerektirir.",
             "GRPO ile eğitim sırasında bir soru için üretilen 8 cevabın hepsi doğru çıkmış ve hepsi aynı ödülü (1) almıştır. Bu durumda ne olur?",
             ["Tüm cevapların avantajı yüksek olur ve model bu cevapları güçlü şekilde pekiştirir.",
              "Tüm cevapların avantajı sıfır olur ve bu grup modelin güncellenmesine katkı sağlamaz.",
              "KL ıraksama cezası devreye girer ve model referans modele geri döner.",
              "Clip fonksiyonu olasılık oranını 1+ε değerine sabitler."], "B",
             "GRPO'da avantaj mutlak değil, göreceli bir ölçüdür ve ödülün grup ortalamasından farkıyla hesaplanır. Tüm ödüller 1 olduğunda ortalama da 1 olur; her cevap için (1 - 1) = 0 çıkar. Cevaplar arasında fark olmadığı için model hangisinin daha iyi olduğunu öğrenemez. Bu yüzden grup içindeki cevapların çeşitli olması önemlidir."),
    ]),
]


# Condensed versions of the open-ended PDF answers above, written for this site.
SHORT_ANSWERS = {
    "5.1": "Bir örnekten birden fazla satır çıkar, eski sütunların uzunluğu uymaz. Çözüm: `remove_columns=dataset.column_names` ile eski sütunları kaldırmak ya da onları yeni satır sayısına göre çoğaltmak.",
    "5.2": "Tüm veri karıştırılmaz: 10.000 örneklik tampondan rastgele seçilir. Karıştırma yaklaşıktır, tampon büyüdükçe iyileşir.",
    "7.1": "`-100` loss'ta yok sayılır, `0` ise gerçek `O` sınıfıdır; iki özel token da hesaba girdiği için sayı 2'den 4'e çıkar. Düzeltme: özel konumları yine `-100` yapıp hedef sayısını ve hizalamayı kontrol etmek.",
    "7.2": "1. Maskelenen konumlar değiştiği için aynı problem ölçülmemiştir; fark kötüleşmeyi göstermez.\n2. Doğrulama verisi bir kez maskelenip saklanır, yeniden maskelemeyen collator kullanılır; eğitimde dinamik maskeleme sürer.\n3. `input_ids`, `labels` ve hedef konumlarının aynı kaldığı, diğer hedeflerin `-100` olduğu kontrol edilir.",
    "8.1": "Açıklayıcı başlık, hatanın ne zaman oluştuğu, ilgili kod, hata mesajının tamamı ve mümkünse hatayı tekrar üreten küçük bir örnek.",
    "8.2": "Metinler token kimliklerine çevrilmemiştir. Veri uygun tokenizer'dan geçirilip `input_ids` oluşturulmalı, sonra veri kümesi kontrol edilmelidir.",
    "9.1": "Fonksiyona state parametresi eklenir, güncel state geri döndürülür, arayüzde giriş ve çıkışa `state` yazılır. Kısıt: state kullanıcılar arasında paylaşılmaz, yalnızca o oturuma aittir.",
    "9.2": "Ses fonksiyona `(sr, veri)` demeti olarak gelir: örnekleme hızı ve NumPy dizisi. Çıktı da aynı biçimde `(sr, yeni_veri)` olmalıdır.",
    "11.1": "Tam ince ayar: 4096 × 4096 = 16.777.216 parametre. LoRA: r(d+k) = 8 × 8192 = 65.536, yani yaklaşık %0,39'u. Avantaj: temel model donuk kaldığı için az bellek yeter; adaptör sonradan birleştirilirse çıkarımda ek gecikme olmaz.",
    "11.2": "Aşırı öğrenmeyi (overfitting) gösterir. Önlem: adım/epoch sayısını azaltmak, veriyi büyütüp çeşitlendirmek, `lora_dropout` değerini artırmak. Kayıp; biçim, şablon uyumu ve bilgi kaybı gibi sorunları göstermediği için gerçek çıktılar da incelenmelidir.",
    "12.1": "Modelin referans modelden fazla uzaklaşmasını engeller. Etkisini β ayarlar: yüksekse öğrenme yavaşlar, düşükse model kararsızlaşabilir.",
}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main():
    base = ROOT / COURSE_ID
    for unit_id, name, rows in UNITS:
        questions = []
        for number, row in enumerate(rows, 1):
            question = {"id": number, **row}
            for field in ("title", "why", "question", "explanation"):
                question[field] = html(row[field])
            if row.get("type") == "open":
                question["short"] = html(SHORT_ANSWERS[f"{unit_id}.{number}"])
            question["options"] = [html(option) for option in row["options"]]
            question["source"] = f"Soru {unit_id}.{number} · {row['source']}"
            questions.append(question)
        write(base / f"unit{unit_id}.json",
              dict(unitId=unit_id, unitName=f"{unit_id}. {name}", questions=questions))
    write(base / "units.json", dict(
        courseId=COURSE_ID, courseName=COURSE_NAME,
        specialModes=[dict(id="all", name="🎯 Tüm Havuz (20 Soru)", icon="🎯",
                           description="Ünite 3–12 karışık sırada: 9 test ve 11 açık uçlu soru")],
        units=[dict(id=unit_id, name=f"{unit_id}. {name}") for unit_id, name, _ in UNITS]))

    registry = json.loads((ROOT / "courses.json").read_text(encoding="utf-8"))
    registry["courses"] = [c for c in registry["courses"] if c["id"] != COURSE_ID] + [dict(
        id=COURSE_ID, name=COURSE_NAME, icon="🎯", color="#ea580c",
        description="NLP 2026 zor soru havuzu, ünite 3–12: 9 test ve 11 açık uçlu soru, açıklamalı cevaplar")]
    write(ROOT / "courses.json", registry)


if __name__ == "__main__":
    main()
