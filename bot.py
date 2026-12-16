import asyncio
import logging
import os
from io import BytesIO
from PIL import Image
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import BufferedInputFile

# BotFather'dan olingan tokenni shu yerga qo'ying
TOKEN = "9256166798:AAEiwJl1u_nHF3GF4-OOPzmn0S0rRbMvlco"

dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        "Assalomu alaykum! Menga rasm yuboring, men uni PDF formatiga o'tkazib beraman."
    )


@dp.message(F.photo)
async def handle_photo(message: types.Message, bot: Bot):
    wait_msg = await message.answer("Rasm PDF formatiga o'tkazilmoqda...")
    try:
        # Eng yuqori sifatli rasmni tanlash
        photo = message.photo[-1]
        file_info = await bot.get_file(photo.file_id)

        # Rasmni xotiraga yuklab olish
        photo_bytes = BytesIO()
        await bot.download_file(file_info.file_path, destination=photo_bytes)
        photo_bytes.seek(0)

        # Pillow orqali rasmni ochish va RGB formatga o'tkazish
        image = Image.open(photo_bytes)
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")

        # PDF faylni xotirada yaratish
        pdf_bytes = BytesIO()
        image.save(pdf_bytes, format="PDF", resolution=100.0)
        pdf_bytes.seek(0)

        # Foydalanuvchiga PDF hujjatni yuborish
        pdf_file = BufferedInputFile(pdf_bytes.read(), filename="rasm.pdf")
        await message.answer_document(
            document=pdf_file,
            caption="Mana sizning PDF faylingiz!"
        )
    except Exception as e:
        logging.error(f"Xatolik yuz berdi: {e}")
        await message.answer("Kechirasiz, rasmni PDF ga o'tkazishda xatolik yuz berdi.")
    finally:
        await wait_msg.delete()


@dp.message(F.document)
async def handle_document_image(message: types.Message, bot: Bot):
    # Agar foydalanuvchi rasmni fayl (hujjat) ko'rinishida yuborsa
    if message.document.mime_type and message.document.mime_type.startswith("image/"):
        wait_msg = await message.answer("Rasm fayli PDF formatiga o'tkazilmoqda...")
        try:
            file_info = await bot.get_file(message.document.file_id)
            photo_bytes = BytesIO()
            await bot.download_file(file_info.file_path, destination=photo_bytes)
            photo_bytes.seek(0)

            image = Image.open(photo_bytes)
            if image.mode in ("RGBA", "P"):
                image = image.convert("RGB")

            pdf_bytes = BytesIO()
            image.save(pdf_bytes, format="PDF", resolution=100.0)
            pdf_bytes.seek(0)

            original_name = os.path.splitext(message.document.file_name or "rasm")[0]
            pdf_file = BufferedInputFile(pdf_bytes.read(), filename=f"{original_name}.pdf")
            await message.answer_document(
                document=pdf_file,
                caption="Mana sizning PDF faylingiz!"
            )
        except Exception as e:
            logging.error(f"Xatolik yuz berdi: {e}")
            await message.answer("Faylni PDF ga o'tkazishda xatolik yuz berdi.")
        finally:
            await wait_msg.delete()
    else:
        await message.answer("Iltimos, menga faqat rasm yuboring.")


async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
