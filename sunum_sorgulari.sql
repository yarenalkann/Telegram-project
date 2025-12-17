# SİSTEMİN İZLEME LİSTESİ

SELECT
    gm.group_id,
    g.title AS grup_adi,
    g.category AS kategori,
    g.priority AS oncelik_seviyesi
FROM
    group_monitoring AS gm
JOIN
    groups AS g ON gm.group_id = g.group_id;



# CANLI MESAJ AKIŞI
# Sistemin anlık olarak veri topladığını kanıtlamak.
SELECT
    m.timestamp AS mesaj_zamani,
    COALESce(u.first_name, g.title) AS gonderen,
    m.message_text AS mesaj_icerigi,
    m.message_type AS mesaj_turu,
    g.title AS grup_adi
FROM
    messages AS m
LEFT JOIN
    users AS u ON m.sender_id = u.user_id
LEFT JOIN
    groups AS g ON m.group_id = g.group_id
ORDER BY
    m.timestamp DESC
LIMIT 10;



# ANLIK ANALİZ (Son 1 Saatin En Aktif Kullanıcıları)
SELECT
    u.first_name,
    u.usernames,
    COUNT(m.message_id) AS mesaj_sayisi
FROM
    messages AS m
JOIN
    users AS u ON m.sender_id = u.user_id
WHERE
    m.timestamp >= NOW() - INTERVAL '48 hour'
GROUP BY
    u.user_id, u.first_name, u.usernames
ORDER BY
    mesaj_sayisi DESC
LIMIT 10;



#  KULLANICI TAKİBİ (Profil Değişim Geçmişi)
# Sistemin bir kullanıcının zaman içindeki profil değişikliklerini nasıl kayfdettiğini göstermek
SELECT
    recorded_at AS degisiklik_zamani,
    first_name,
    username,
    photo_id
FROM
    user_profile_history
WHERE
    user_id = 8205976286
ORDER BY
    recorded_at DESC;




# Sistemin metin dışı verileri (medya) de analiz edebildiğini göstermek

SELECT
    u.first_name,
    COUNT(m.message_id) AS medya_sayisi
FROM
    messages AS m
JOIN
    users AS u ON m.sender_id = u.user_id
WHERE
    m.message_type IN ('photo', 'video', 'document')
GROUP BY
    u.user_id, u.first_name
ORDER BY
    medya_sayisi DESC
LIMIT 10;



-- Bu komutu her bir hesabınız için ayrı ayrı çalıştırın
INSERT INTO accounts (phone_number, api_id, api_hash, session_string, status)
VALUES ('+90...', 1234567, 'apihash', 'sessionstring', 'active');



-- ====================================================================
--  Bir Kullanıcının Tüm Kullanıcı Adı Geçmişini Gösterme
-- Amaç: `users` tablosundaki `usernames` dizisinin (TEXT[]) çalıştığını
-- ve bir kullanıcının eski kullanıcı adlarının nasıl saklandığını göstermek.
-- ====================================================================
SELECT
    user_id,
    first_name,
    usernames AS kullanici_adi_gecmisi
FROM
    users
WHERE
    user_id = 8205976286;


-- ====================================================================
--  Belirli Bir Grubun Tüm Üyelerini Listeleme
--Yeni eklediğimiz `fetch_members.py` aracının, bir grubun
-- tüm üye listesini başarıyla veritabanına kaydettiğini kanıtlamak.
-- ====================================================================

SELECT
    u.user_id,
    u.first_name,
    u.last_name,
    u.usernames AS kullanici_adi_gecmisi
FROM
    users AS u
JOIN
    group_members AS gm ON u.user_id = gm.user_id
WHERE
    gm.group_id = -100123456789;



-- ====================================================================
--  Belirli Bir Kullanıcının Hangi Gruplara Üye Olduğunu Listeleme
-- group_members tablosunun, kullanıcılar ve gruplar arasındaki
-- ilişkiyi nasıl kaydettiğini ve bu verinin nasıl kullanılabileceğini göstermek.
-- ====================================================================

SELECT
    g.group_id,
    g.title AS grup_adi,
    g.category
FROM
    groups AS g
JOIN
    group_members AS gm ON g.group_id = gm.group_id
WHERE
    gm.user_id = 8205976286;




-- Bir Kullanıcının Profil Fotoğrafı Değişim Anlarını Gösterme
--  Sistemin, bir kullanıcının profil fotoğrafı değişikliklerini
-- anlık olarak nasıl tespit ettiğini ve bu "değişim olaylarını" nasıl
-- listeleyebildiğini göstermek.
--  Bu sorgu, sadece fotoğrafın değiştiği anları listeler.
-- ====================================================================

WITH photo_changes AS (
  SELECT
    recorded_at,
    first_name,
    photo_id,
    LAG(photo_id) OVER (PARTITION BY user_id ORDER BY recorded_at) AS previous_photo_id
  FROM
    user_profile_history
  WHERE
    user_id = 8205976286
)
SELECT
  recorded_at AS degisiklik_zamani,
  first_name AS o_anki_adi,
  previous_photo_id AS eski_fotograf_id,
  photo_id AS yeni_fotograf_id
FROM
  photo_changes
WHERE
  photo_id IS DISTINCT FROM previous_photo_id
ORDER BY
  recorded_at DESC;


-- Bu sorgu, belirli bir gruptaki tüm üyelerin bilgilerini listeler.

SELECT
    u.user_id,
    u.first_name,
    u.last_name,
    u.usernames,
    gm.joined_at AS tespit_edilme_zamani
FROM
    users AS u
JOIN
    group_members AS gm ON u.user_id = gm.user_id
WHERE
    gm.group_id = -4891012630;



SELECT * FROM messages ORDER BY timestamp DESC LIMIT 1;
-----------------------------------------------------------------------------------------------------
-----------------------------------------------------------------------------------------------------

-- Bu dosya, sunum sırasında canlı demo yapmak için kullanabileceğiniz
-- en önemli ve etkileyici SQL sorgularını içerir.
-- Her bir sorguyu buradan tek tek kopyalayıp pgAdmin'deki
-- Query Tool'a yapıştırarak çalıştırmanız önerilir.

-- ====================================================================
-- SORGULAMA 1: İzleme Listesindeki Grupları Gösterme
-- Amaç: Sistemin hangi grupları aktif olarak izlediğini ve
-- bu gruplara atanmış kategorileri/öncelikleri göstermek.
-- ====================================================================
SELECT
    gm.group_id,
    g.title AS grup_adi,
    g.category AS kategori,
    gm.account_id,
    g.priority AS oncelik_seviyesi
FROM
    group_monitoring AS gm
JOIN
    groups AS g ON gm.group_id = g.group_id;


-- ====================================================================
-- SORGULAMA 2: Bir Grubun Üye Listesini Çekme
-- Amaç: `fetch_members.py` aracının, bir grubun tüm üye listesini
-- başarıyla veritabanına kaydettiğini kanıtlamak.
-- ====================================================================
-- Not: -100123456789 kısmını, `fetch_members.py` ile taradığınız
-- grubun kendi ID'si ile değiştirin.
SELECT
    u.user_id,
    u.first_name,
    u.last_name,
    u.usernames AS kullanici_adi_gecmisi
FROM
    users AS u
JOIN
    group_members AS gm ON u.user_id = gm.user_id
WHERE
    gm.group_id = -100123456789;


-- ====================================================================
-- SORGULAMA 3: Bir Kullanıcının Hangi Gruplara Üye Olduğunu Gösterme
-- Amaç: `group_members` tablosunun, kullanıcılar ve gruplar arasındaki
-- ilişkiyi nasıl başarılı bir şekilde kaydettiğini göstermek.
-- ====================================================================
-- Not: 8205976286 kısmını, test ettiğiniz bir kullanıcının
-- kendi ID'si ile değiştirin.
SELECT
    g.title AS uye_oldugu_grup,
    g.group_id
FROM
    groups AS g
JOIN
    group_members AS gm ON g.group_id = gm.group_id
WHERE
    gm.user_id = 8205976286;


-- ====================================================================
-- SORGULAMA 4: En Son 10 Mesajı, Tüm Detaylarıyla Gösterme
-- Amaç: Projenin ana veri toplama yeteneğini, canlı mesaj akışını
-- ve farklı gönderici türlerini (kullanıcı/kanal) nasıl yönettiğini göstermek.
-- ====================================================================
SELECT
    m.timestamp AS mesaj_zamani,
    g.title AS grup_adi,
    COALESCE(u.first_name, g.title) AS gonderen_adi,
    m.message_text AS mesaj_icerigi
FROM
    messages AS m
LEFT JOIN
    users AS u ON m.sender_id = u.user_id
LEFT JOIN
    groups AS g ON m.group_id = g.group_id
ORDER BY
    m.timestamp DESC
LIMIT 10;


-- ====================================================================
-- SORGULAMA 5: Son 1 Saatin En Aktif Kullanıcıları (Anlık Analiz)
-- Amaç: Projenin sadece veri toplamakla kalmayıp, anlık analizler de
-- yapabildiğini ve "grubun nabzını" tutabildiğini göstermek.
-- ====================================================================
SELECT
    u.first_name,
    u.usernames,
    COUNT(m.message_id) AS mesaj_sayisi
FROM
    messages AS m
JOIN
    users AS u ON m.sender_id = u.user_id
WHERE
    m.timestamp >= NOW() - INTERVAL '1 hour'
GROUP BY
    u.user_id, u.first_name, u.usernames
ORDER BY
    mesaj_sayisi DESC
LIMIT 10;


-- ====================================================================
-- SORGULAMA 6: Bir Kullanıcının Profil Değişim Geçmişini Gösterme
-- Amaç: Profil fotoğrafı ve kullanıcı adı değişikliklerinin nasıl
-- geçmişe dönük olarak takip edildiğini kanıtlamak.
-- ====================================================================
-- Not: 8205976286 kısmını, test ettiğiniz bir kullanıcının
-- kendi ID'si ile değiştirin.
SELECT
    uph.recorded_at AS degisiklik_zamani,
    uph.first_name,
    uph.username,
    uph.photo_id,
    LAG(uph.photo_id) OVER (ORDER BY uph.recorded_at) AS onceki_photo_id
FROM
    user_profile_history AS uph
WHERE
    uph.user_id = 8205976286
ORDER BY
    uph.recorded_at DESC;
