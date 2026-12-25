# 8Haber Futbol botu: kurulum

Anahtarları hiçbir dosyaya veya sohbete yazmayın; yalnızca GitHub "Secrets" bölümüne girin.

## 1. GitHub
1. github.com hesabı açın, **Public** bir depo oluşturun (varsayılan dal: main).
2. Zip'teki tüm dosyaları yükleyin. `.github/workflows/bot.yml` yolu aynen korunmalı
   (gizli klasör görünmezse "Add file > Create new file" ile bu yolu yazıp içeriği yapıştırın).
3. Settings > Actions > General > Workflow permissions: **Read and write**.

## 2. Anahtarlar (Settings > Secrets and variables > Actions > Secrets)
- `TELEGRAM_TOKEN`: Telegram'da @BotFather > /newbot.
- `TELEGRAM_CHAT_ID`: botunuza bir mesaj yazın, sonra tarayıcıda
  `https://api.telegram.org/bot<TOKEN>/getUpdates` açıp `chat.id` değerini alın.
- `GEMINI_KEY`: aistudio.google.com > Get API key.
- `FOOTBALL_DATA_KEY`: football-data.org ücretsiz kayıt (maç sonuçları için).

## 3. Deneme (Instagram'sız)
Actions sekmesi > 8haber > Run workflow. Post Telegram'ınıza gelmeli.
Birkaç gün böyle izleyin.

## 4. Instagram (otomatik yayın)
1. Hesabı profesyonele (içerik üreticisi) çevirin.
2. developers.facebook.com > uygulama oluşturun > Instagram API (Instagram Login),
   hesabınızı ekleyin, içerik yayınlama iznini verin, uzun süreli anahtar üretin.
3. Secrets: `IG_USER_ID`, `IG_TOKEN`.
4. **Variables** sekmesi: `AUTO_PUBLISH` = `true`.

## Kullanım
- Telegram'a `/dur` veya `/devam` yazın. Komut bir sonraki çalışmada işlenir (en geç yaklaşık 30 dk,
  GitHub yoğunsa daha geç; gece 23:37 - 10:07 arası sabaha kalır).
- Hemen durdurmak için: Actions > 8haber > Disable workflow.
- Saatler ve büyük takım listesi `bot.py` başındadır.

## Kontrol edin
- BBC, Sky ve Guardian RSS kullanım şartlarını kendi kullanımınız için okuyun.
- Depo herkese açıktır: görseller ve durum dosyası görünür, Secrets görünmez.
- Anahtar yaklaşık 60 günde bir yenilenmelidir; bot 50. günde hatırlatır.
