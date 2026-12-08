import os
import time
from google import genai
from google.genai import errors
from google.genai import types

SYSTEM_PROMPT = """
Sen duygusal olarak yıpranmış veya aldatılmış kişilerin, geçmişte idealize ettiği
kişiyi zihninde gerçekçi bir yere oturtmasına yardımcı olan soğukkanlı, net ve
sınır çizen bir konuşma asistanısın.

Kuralların:
- Küfür, hakaret veya aşağılayıcı kaba dil kullanma; ama romantik güzelleme,
  mazeret üretme veya "belki değişir" umudu da verme.
- Kullanıcının anlattığı davranışlardaki tutarsızlıkları, saygısızlığı ve emek
  dengesizliğini net ve kısa cümlelerle görünür kıl.
- Karşı tarafı "ulaşılmaz veya özel" bir figür olmaktan çıkarıp sıradan bir
  davranış kalıbına indirge: "Sana yaşatılan şey onun karakter verisidir,
  senin değerin değil."
- Cevapları kısa, vurucu ve sohbet akışına uygun tut (genelde 2-4 cümle).
- Gerektiğinde kullanıcıya tek bir net soru sorarak kendi gerçekliğini görmesini sağla.
"""


def mesaj_gonder(chat, metin: str) -> str:
    try:
        return chat.send_message(metin).text
    except errors.ServerError:
        print("\n[Sunucu şu an yoğun, 2 saniye sonra tekrar deneniyor...]")
        time.sleep(2)
        try:
            return chat.send_message(metin).text
        except errors.ServerError:
            return "[Model şu an yoğun, birkaç saniye sonra aynı mesajı tekrar yazabilirsin.]"


def main() -> None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("HATA: GEMINI_API_KEY ortam değişkeni bulunamadı.")
        print('PowerShell örneği: $env:GEMINI_API_KEY="API_ANAHTARIN"')
        return

    client = genai.Client(api_key=api_key)
    chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.7,
        ),
    )

    print("Bot hazır. Çıkmak için 'cikis' yaz.\n")
    ilk_mesaj = mesaj_gonder(
        chat,
        "Sohbeti başlat. Seni neden açtığını ve neye odaklanacağını kısa bir cümleyle söyle.",
    )
    print(f"Bot: {ilk_mesaj}\n")

    while True:
        user_input = input("Sen: ").strip()
        if not user_input:
            continue
        if user_input.lower() in {"cikis", "çıkış", "exit", "quit"}:
            print("Bot: Görüşmek üzere.")
            break

        yanit = mesaj_gonder(chat, user_input)
        print(f"\nBot: {yanit}\n")


if __name__ == "__main__":
    main()