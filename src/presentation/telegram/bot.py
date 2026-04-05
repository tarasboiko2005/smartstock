from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandObject, Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from src.infrastructure.config import settings
from src.infrastructure.database import AsyncSessionLocal
from src.infrastructure.persistence.repositories import (
    SqlAlchemyUserRepository, 
    SqlAlchemyProductRepository, 
    SqlAlchemySaleRepository
)
from src.application.users.use_cases import LinkTelegramChatByOTPUseCase
from src.application.inventory.use_cases import (
    ProcessUnstructuredMessageUseCase, 
    SmartImportUseCase
)
from src.infrastructure.ai.gemini_service import GeminiParserService
from src.infrastructure.parsers.universal_parser import UniversalParser


bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def start_handler(message: types.Message, command: CommandObject):
    otp = command.args
    if not otp:
        await message.answer("Please provide the connection code from the website: <code>/start 123456</code>", parse_mode="HTML")
        return

    async with AsyncSessionLocal() as session:
        user_repo = SqlAlchemyUserRepository(session)
        use_case = LinkTelegramChatByOTPUseCase(user_repo)
        
        success = await use_case.execute(otp, message.chat.id)
        await session.commit()
    
    if success:
        await message.answer(f"✅ <b>Success!</b> Your Telegram account is now linked. You can now send me messages like 'Sold 2 coffees' to update your inventory.")
    else:
        await message.answer(f"❌ <b>Invalid or expired code.</b> Please generate a new code on the website.")


@dp.message(F.text & ~F.text.startswith("/"))
async def handle_unstructured_report(message: types.Message):
    """
    Handle natural language inventory reports.
    """
    async with AsyncSessionLocal() as session:
        user_repo = SqlAlchemyUserRepository(session)
        user = await user_repo.get_by_chat_id(message.chat.id)
        
        if not user:
            await message.answer("⚠️ Your account is not linked. Please use <code>/start [code]</code> first.", parse_mode="HTML")
            return

        # Initialize AI service and use case
        gemini_service = GeminiParserService()
        product_repo = SqlAlchemyProductRepository(session)
        sale_repo = SqlAlchemySaleRepository(session)
        
        use_case = ProcessUnstructuredMessageUseCase(product_repo, sale_repo, gemini_service)
        
        # Process the message
        results = await use_case.execute(message.text, user.id)
        await session.commit()

        if not results:
            await message.answer("🤖 I couldn't find any sales data in your message. Try something like 'Sold 5 apples'.")
            return

        # Format the response
        response_lines = ["🤖 <b>AI Inventory Update:</b>\n"]
        for res in results:
            if res["status"] == "success":
                response_lines.append(f"✅ {res['product_name']} ({res['sku']}): -{res['quantity']} шт.")
            elif res["status"] == "ignored":
                response_lines.append(f"❓ SKU '{res['sku']}' не знайдено.")
            else:
                response_lines.append(f"❌ Помилка для {res['sku']}: {res['message']}")
        
        await message.answer("\n".join(response_lines), parse_mode="HTML")


@dp.message(F.document)
async def handle_document_upload(message: types.Message):
    """
    Handle document uploads and ask for confirmation.
    """
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(
        text="✅ Так, імпортувати", 
        callback_data=f"confirm_import:{message.document.file_id}:{message.document.file_name}")
    )
    builder.row(types.InlineKeyboardButton(
        text="❌ Ні, скасувати", 
        callback_data="cancel_import")
    )
    
    await message.answer(
        f"📃 Я бачу файл <b>{message.document.file_name}</b>.\n"
        f"Імпортувати ці дані у вашу аналітику?",
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )


@dp.callback_query(F.data.startswith("confirm_import:"))
async def process_import_confirmation(callback: types.CallbackQuery):
    _, file_id, file_name = callback.data.split(":")
    
    await callback.message.edit_text(f"⏳ Обробка файлу <b>{file_name}</b>...", parse_mode="HTML")
    
    # Download file
    file = await bot.get_file(file_id)
    file_bytes = await bot.download_file(file.file_path)
    # Read BytesIO content
    content = file_bytes.read()

    async with AsyncSessionLocal() as session:
        user_repo = SqlAlchemyUserRepository(session)
        user = await user_repo.get_by_chat_id(callback.message.chat.id)
        
        if not user:
            await callback.message.answer("⚠️ Помилка: акаунт не прив'язаний.")
            return

        gemini_service = GeminiParserService()
        parser = UniversalParser(gemini_service)
        product_repo = SqlAlchemyProductRepository(session)
        sale_repo = SqlAlchemySaleRepository(session)
        
        use_case = SmartImportUseCase(product_repo, sale_repo, parser)
        results = await use_case.execute(content, file_name, user.id)
        await session.commit()

        if not results:
            await callback.message.edit_text("🤖 Не вдалося витягнути дані з файлу.")
            return

        response_lines = [f"✅ <b>Імпорт завершено!</b> ({file_name})\n"]
        for res in results:
            if res["status"] == "success":
                response_lines.append(f"🔹 {res['product_name']}: -{res['quantity']} шт.")
            elif res["status"] == "ignored":
                response_lines.append(f"❓ SKU '{res['sku']}' не знайдено.")
        
        await callback.message.edit_text("\n".join(response_lines), parse_mode="HTML")


@dp.callback_query(F.data == "cancel_import")
async def process_import_cancellation(callback: types.CallbackQuery):
    await callback.message.edit_text("❌ Імпорт скасовано.")


async def run_bot():
    """Run the bot in polling mode."""
    await dp.start_polling(bot)
