import os
import json
import time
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

@bot.message_handler(commands=['info'])
def info(message):
    username = message.from_user.username or "не задан"
    bot.reply_to(message, f"Ваш username: @{username}")

file = Path(__file__).with_name("homework.json")

with open(file, "r", encoding="utf-8") as data_file:
    homework_list = json.load(data_file)

user_steps = {}
user_entries = {}

def save_homework():
    with open(file, "w", encoding="utf-8") as data_file:
        json.dump(homework_list, data_file, ensure_ascii=False, indent=2)

print("Бот успешно запущен")
bot.infinity_polling(timeout=15, long_polling_timeout=3)