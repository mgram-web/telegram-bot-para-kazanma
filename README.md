<p align="center">
  <a href="https://mgram.biz/tr?utm_source=github&utm_medium=telegram-bot-para-kazanma&utm_campaign=tr&utm_content=banner"><img src="assets/banner.png" alt="Telegram botundan para kazanma" width="100%"></a>
</p>

<p align="center">
  <a href="https://github.com/mgram-web/telegram-bot-para-kazanma/actions/workflows/ci.yml"><img alt="tests" src="https://github.com/mgram-web/telegram-bot-para-kazanma/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-f2c94c?labelColor=111111">
  <img alt="aiogram 3" src="https://img.shields.io/badge/aiogram-3.x-f2c94c?labelColor=111111">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-f2c94c?labelColor=111111"></a>
  <a href="https://t.me/mgram?start=gh_t_tr_badge"><img alt="@mgram" src="https://img.shields.io/badge/Telegram-@mgram-f2c94c?labelColor=111111&logo=telegram&logoColor=white"></a>
</p>

# Telegram botundan para kazanma

**Telegram botunuzu gelir kaynağına dönüştüren hazır şablon — tek bir Python dosyasında.**

Bu depo Telegram botunuzu [MGRAM](https://mgram.biz/tr?utm_source=github&utm_medium=telegram-bot-para-kazanma&utm_campaign=tr&utm_content=lead) reklam ağına bağlar. Bot cevap vermeden önce **sponsor görevleri** gösterir (kanala katıl, botu başlat) — bu zorunlu aboneliktir; faydalı bir cevaptan sonra kısa bir **Reply Ad** gösterir. **Her yerleşimden %70** sizindir, ödemeler USDT ile: sponsor görevleri bot onaylandıktan hemen sonra çalışır (10 canlı kullanıcıdan itibaren), Reply Ads ise 50 kullanıcıdan itibaren çalışır. MGRAM yanıt vermezse veya görev yoksa kullanıcı devam eder — botunuz asla bozulmaz.

**Kod yazmıyor musunuz?** Botunuzu token'ıyla @mgram'a bağlayın, gerisini MGRAM yapar: reklamverenleri bulur, reklamları denetler ve botun kullanıcılarına gösterir. Kod yazmazsınız, botta hiçbir şeyi değiştirmezsiniz: [nasıl çalışır](https://mgram.biz/tr/kod-yazmadan-telegram-bot-para-kazanma?utm_source=github&utm_medium=telegram-bot-para-kazanma&utm_campaign=tr&utm_content=nocode).

## İçindekiler

| | |
|---|---|
| [`mgram_gate.py`](mgram_gate.py) | Tüm entegrasyon: API istemcisi, aiogram 3 kapısı, «Kontrol et» butonu, Reply Ads |
| [`bot.py`](bot.py) | Çalışan bir bot: tek satırda kapı, cevaptan sonra reklam |
| [`tests/`](tests/) | İstemci ve kapı testleri — her push'ta çalışır |
| [`.env.example`](.env.example) | Gereken iki anahtar |

## Nasıl çalışır

| Adım | Kullanıcının gördüğü | API isteği |
|:---:|---|---|
| 1 | Botunuza yazar | — |
| 2 | Sponsor butonları ve «Kontrol et» | `POST /tasks` |
| 3 | «Kontrol et»e basar — erişim açılır | `POST /tasks/check` |
| 4 | Botunuzun cevabı | — |
| 5 | Botunuzdan kısa bir reklam | `POST /reply-ads/show` |

API adım adım nasıl çalışır (İngilizce): [Telegram bot monetization API](https://mgram.biz/en/blog/telegram-bot-monetization-api?utm_source=github&utm_medium=telegram-bot-para-kazanma&utm_campaign=tr&utm_content=apiguide).

## Hızlı başlangıç

1. Botunuzu [@mgram](https://t.me/mgram?start=add_token-gh_t_tr) üzerinden bağlayın — @BotFather'dan token gönderin (mesaj hemen silinir).
2. @mgram'da: **My resources** → botunuz → **Tasks API for your bot users ›** → **API key and docs ›** — anahtarı kopyalayın.
3. Çalıştırın:

```bash
git clone https://github.com/mgram-web/telegram-bot-para-kazanma
cd telegram-bot-para-kazanma
pip install -r requirements.txt
BOT_TOKEN=123:ABC MGRAM_API_KEY=your_key python bot.py
```

```python
from mgram_gate import MgramClient, MgramGate

gate = MgramGate(MgramClient(MGRAM_API_KEY))
gate.setup(dp)               # cevaptan önce sponsor görevleri
...
await gate.show_ad(message)  # faydalı cevaptan sonra reklam
```

## Ne kadar kazanırsınız

| Format | Bot büyüklüğü | Size ödenen |
|---|---|---|
| Sponsor görevleri | 10 canlı kullanıcıdan, onaydan hemen sonra | Telegram'ın onayladığı her abonelik veya başlatma için |
| Reply Ads (@mgram'da açılır) | 50 kullanıcıdan | teslim edilen her 1.000 gösterim için |
| Toplu mesaj (@mgram'da ayarlanır) | 50 kullanıcıdan | teslim edilen her mesaj için |

Güncel ücretler: [mgram.biz/tr/telegram-bot-para-kazanma](https://mgram.biz/tr/telegram-bot-para-kazanma?utm_source=github&utm_medium=telegram-bot-para-kazanma&utm_campaign=tr&utm_content=rates). Çiftlik hesaplar ve tekrarlar asla ödenmez. Bugün kampanyaların çoğu Rusça konuşan reklamverenlerden gelir.

## Ayarlar

| Parametre | Varsayılan | Anlamı |
|---|---|---|
| `skip_ttl` | 600 | geçen kullanıcının tekrar kontrol edilmeyeceği saniye |
| `skip_commands` | `("/help",)` | kapıdan hiç geçmeyen komutlar |
| `texts` | `TEXTS` | pencere metinleri, botunuzun dilinde |

## Sık sorulanlar

<details><summary><b>Botumu bozar mı?</b></summary>

Hayır. MGRAM API'sindeki her hata veya gecikme «kullanıcıyı geçir» demektir.

</details>
<details><summary><b>Token'ım güvende mi?</b></summary>

Token'lı mesaj hemen silinir ve token'ı @BotFather'da istediğiniz zaman yenileyebilirsiniz. API anahtarı yalnızca sunucunuzda durur.

</details>
<details><summary><b>Parayı nasıl alırım?</b></summary>

CryptoBot'a veya TON ağında USDT olarak, belge gerekmez.

</details>
<details><summary><b>Büyük bir bot gerekir mi?</b></summary>

Hayır. Onay için en az 10 canlı kullanıcı gerekir; sponsor görevleri onaydan hemen sonra çalışır, Reply Ads ve toplu mesajlar 50 kullanıcıdan itibaren başlar.

</details>

## Diğer dillerde

[English](https://github.com/mgram-web/telegram-bot-monetization) &nbsp;·&nbsp; [Русский](https://github.com/mgram-web/monetizaciya-telegram-bota) &nbsp;·&nbsp; [Español](https://github.com/mgram-web/monetizar-bot-telegram) &nbsp;·&nbsp; [Português](https://github.com/mgram-web/ganhar-dinheiro-bot-telegram) &nbsp;·&nbsp; [Bahasa Indonesia](https://github.com/mgram-web/monetisasi-bot-telegram)

## İletişim

| | |
|---|---|
| Bot | [@mgram](https://t.me/mgram?start=gh_t_tr_contacts) |
| Destek | [support@mgram.biz](mailto:support@mgram.biz) |
| Site | [mgram.biz](https://mgram.biz/tr?utm_source=github&utm_medium=telegram-bot-para-kazanma&utm_campaign=tr&utm_content=contacts) |
| API referansı | [api.mgram.biz](https://api.mgram.biz/?utm_source=github&utm_medium=telegram-bot-para-kazanma&utm_campaign=tr&utm_content=contacts) · [OpenAPI](https://mgram.biz/openapi.json) |
| Python SDK | [mgram-sdk](https://github.com/mgram-web/mgram-sdk) |
| Telegram | [@mgram_channel](https://t.me/mgram_channel) · [@mgram_chat](https://t.me/mgram_chat) |

<sub>MIT © MGRAM</sub>
