import os
import json
import time
import threading
import telebot
from pathlib import Path
from datetime import datetime
from telebot import apihelper

apihelper.proxy = {
    "https": "socks5h://127.0.0.1:10808"
}

BOT_TOKEN = ("9086336958:AAGefavkT4-VRuti0TebR7v6D6RSwHZ62Ys")

bot = telebot.TeleBot(BOT_TOKEN)

file = Path(__file__).with_name("homework.json")

with open(file, "r", encoding="utf-8") as data_file:
    homework_list = json.load(data_file)

user_steps = {}
user_entries = {}

def save_homework():
    with open(file, "w", encoding="utf-8") as data_file:
        json.dump(homework_list, data_file, ensure_ascii=False, indent=2)

@bot.message_handler(commands=["start", "info"])
def start_message(message):
    bot.send_message(
        chat_id=message.chat.id,
        text=(
            "Бот готов к работе!\n\n"
            "Этот бот предназначен для тех, у кого нет мозгов делать заметки "
            "и вместо этого просят сделать бота, лол.\n"
            "Ниже есть команды!\n"
            "// Команды //\n"
            "/добавить ИЛИ /add — добавить домашку\n"
            "/показать ИЛИ /list — показать список домашки\n"
            "/отмена ИЛИ /cancel — отменить действие\n\n"
            "/update — посмотреть все обновления бота в подробностях\n"
            "P.S. https://t.me/dart1k_YT — тому, кому можно писать баг-репорты "
            "или предлагать идеи.\n"
            "Я слушаю и готов послушать любые <u>нормальные</u> идеи.\n\n"
            "P.S.S. Да, у меня есть свой YouTube-канал — напиши "
            "'дартик' в группе, и получишь ссылку.\n"
            "Я действительно постарался на славу сделать для вас!"
        ),
        parse_mode="HTML"
    )

@bot.message_handler(
    func=lambda message: message.text
    and message.text.strip().lower() in {
        "пинг", "понг", "ping", "pong", "важный", "дартик"
    }
)
def text_replies(message):
    text = message.text.strip().lower()

    replies = {
        "пинг": "⚡️ понг :) ⚡️",
        "понг": "⚡️ пинг :) ⚡️",
        "ping": "⚡️ pong :) ⚡️",
        "pong": "⚡️ ping :) ⚡️",
        "важный": "Хрен бумажный 🥰🥰🥰",
        "дартик": "https://www.youtube.com/@DartVader1161"
    }

    bot.reply_to(message, replies[text])


@bot.message_handler(commands=["update"])
def update_message(message):
    bot.send_message(
        message.chat.id,
        "Версия: 0.9.7\n"
        "Это логи и обновления бота\n\n"
        "Этот текст может занимать довольно много текста, поэтому я буду прошу Вас отнестись с небольшой осторожностью."
        "так как это всё таки группа, а это сообщение может занимать довольно много места, спасибо за мини-дисклеймер!\n\n"
        "// ИСПРАВЛЕНИЯ ОШИБОК //\n"
        # "• Исправлена ошибка с неправильным отображением даты сдачи \n"
        # "• Исправлена ошибка с неправильным отображением имени пользователя при добавлении домашки\n"
        # "• Исправлена ошибка с вводом даты, тепереь можно писать так: 1.1 15:00 ---> станет 01.01 15:00\n"
        # "• Исправлена ошибка, связанная с отображением списка домашки\n"
        # "• Исправлена ошибка, связанная с подключение к интернету\n\n"
        # "• Исправлена ошибка, когда уведомление могло не прийти вообще\n\n"
        "• Данные на 28.12.2026\n"
        "другие логи я просто скрыл, но могу их показать в любой момент, если кто-то попросит\n\n"
        "• Добавлен дизайн для красоты\n"
        "• Увеличена скорость бота\n"
        "• Теперь можно добавлять несколько пользователей для напоминания о домашке\n"
        "• Изначально было indent, теперь используется json.dumps()\n"
        "// ДОБАВЛЕНИЯ НА БУДУЩЕЕ //\n"
        "• Добавить возможность удаления домашки\n"
        "• Добавить возможность редактирования домашки\n"
        "• Дополнительно уведомлять за несколько часов отдельным тегом\n"
        "• Управление своей собственным номером группы\n"
    )


@bot.message_handler(commands=["добавить", "add"])
def add_homework(message):
    key = (message.chat.id, message.from_user.id)
    user_steps[key] = "subject"
    user_entries[key] = {}

    bot.send_message(message.chat.id, "Напиши предмет:")


@bot.message_handler(commands=["отмена", "cancel"])
def cancel_homework(message):
    key = (message.chat.id, message.from_user.id)

    if key in user_steps:
        user_steps.pop(key, None)
        user_entries.pop(key, None)
        bot.send_message(message.chat.id, "❌ Добавление отменено.")
    else:
        bot.send_message(message.chat.id, "Сейчас нечего отменять.")


@bot.message_handler(commands=["показать", "show", "домашка", "дз", "list", "лист"])
def show_homework(message):
    chat_id = str(message.chat.id)
    entries = homework_list.get(chat_id, [])

    if not entries:
        bot.send_message(
            message.chat.id,
            "Список домашки сейчас пуст. 😢\n"
            "Вы его можете заполнить командой <a>/добавить</a>.",parse_mode="HTML")
        return

    response = "Список домашки:\n\n"

    for number, entry in enumerate(entries, start=1):
        try:
            deadline = datetime.fromisoformat(entry["deadline"])
            deadline_text = deadline.strftime("%d.%m %H:%M")
        except (KeyError, ValueError):
            deadline = None
            deadline_text = "не указан"

        username = entry.get("username")
        added_by = (
            f"@{username}"
            if username and username != "Юзернейма нет!"
            else entry.get("user", "???"))

        any_people = entry.get("any_people", [])
        if isinstance(any_people, str):
            any_people = [any_people] if any_people else []

        any_people_meow = (
            ", ".join(f"@{username}" for username in any_people)
            if any_people else "не отмечено")

        item = (
            f"{number}) Предмет: {entry['subject']}\n"
            f"❓Что задали: {entry['homework']}\n"
            f"⏱️Срок сдачи: {deadline_text}\n"
            f"📌Кого еще пингануть: {any_people_meow}\n"
            f"➕Добавил: {added_by}\n\n")

        if deadline and deadline < datetime.now():
            item = f"<s>{item}</s>"

        response += item

    bot.send_message(message.chat.id, response, parse_mode="HTML")


@bot.message_handler(func=lambda message: bool(message.text))
def homework_step(message):
    key = (message.chat.id, message.from_user.id)

    if key not in user_steps:
        return

    text = message.text.strip().lower()

    if not text:
        bot.send_message(message.chat.id, "Ответ пустой. Попробуй ещё раз.")
        return

    step = user_steps[key]

    if step == "subject":
        user_entries[key]["subject"] = text
        user_steps[key] = "homework"
        bot.send_message(message.chat.id, "❓Что задали?")
        return

    if step == "homework":
        user_entries[key]["homework"] = text
        user_steps[key] = "any_people"
        bot.send_message(
            message.chat.id,
            "➕ Кого ещё отметить? Напиши @dart1k_YT, @dart1k_YT и т.д. через запятую.\n"
            "Если никого - напиши скип/нет.")
        return

    if step == "any_people":
        raw = message.text.strip()

        if raw.lower() in {"скип", "skip", "нет"}:
            user_entries[key]["any_people"] = []
        else:
            user_entries[key]["any_people"] = [
                name.strip().lstrip("@")
                for name in raw.split(",")
                if name.strip()]

        user_steps[key] = "deadline"
        bot.send_message(message.chat.id,
            "⏱️ Укажи срок в формате ДД.ММ ЧЧ:ММ\n"
            "Например: 01.10 15:20")
        return

    if step == "deadline":
        try:
            now = datetime.now()
            deadline = datetime.strptime(text, "%d.%m %H:%M").replace(year=now.year)

            if deadline <= now:
                deadline = deadline.replace(year=now.year + 1)

        except ValueError:
            bot.send_message(message.chat.id,
            "⏱️ Введи срок в формате ДД.ММ ЧЧ:ММ, например 01.10 15:20.\n")
            return

        user_entries[key]["deadline"] = deadline.isoformat()
        user_entries[key]["user"] = message.from_user.full_name
        user_entries[key]["user_id"] = message.from_user.id
        user_entries[key]["username"] = (message.from_user.username or "Юзернейм не задан")

        chat_id = str(message.chat.id)
        homework_list.setdefault(chat_id, []).append(user_entries[key])
        save_homework()

        user_entries.pop(key, None)
        user_steps.pop(key, None)

        bot.send_message(message.chat.id,
            "Запись добавлена ✅\n"
            "Посмотреть список: /показать ИЛИ /list\n")


def reminder_loop():
    while True:
        now = datetime.now()
        changed = False

        for chat_id, entries in homework_list.items():
            for entry in entries:
                username = entry.get("username")
                mention = (
                    f"@{username}"
                    if username and username != "Юзернейм не задан"
                    else "пользователь"
                )

                try:
                    deadline = datetime.fromisoformat(entry["deadline"])
                except (KeyError, ValueError):
                    continue

                hours_left = (deadline - now).total_seconds() / 3600

                for hours in (48, 24, 12, 6):
                    flag = f"reminded_{hours}h"

                    if 0 < hours_left <= hours and not entry.get(flag):
                        user_id = entry.get("user_id")
                        if not user_id:
                            continue

                        any_people = entry.get("any_people", [])
                        if isinstance(any_people, str):
                            any_people = [any_people] if any_people else []

                        extra_text = (
                            " и " + ", ".join(f"@{name}" for name in any_people)
                            if any_people
                            else ""
                        )

                        try:
                            bot.send_message(
                                int(chat_id),
                                f"🔥Напоминаю для <b>Вас</b>, {mention}{extra_text}, "
                                f"что до конца срока сдачи по предмету "
                                f"'{entry['subject']}' осталось около <u>{hours}</u> часов.\n"
                                f"🔥 Домашка: {entry['homework']} 🔥",parse_mode="HTML"
                            )
                            entry[flag] = True
                            changed = True
                        except Exception as error:
                            print(f"Не удалось отправить напоминание: {error}")

        if changed:
            save_homework()
        time.sleep(60)


threading.Thread(target=reminder_loop, daemon=True).start()

print("Бот запущен и готов к работе!")
bot.infinity_polling(none_stop=True)

# ❓
# ⏱️
# 📌
# ➕
# JSON.stringify()