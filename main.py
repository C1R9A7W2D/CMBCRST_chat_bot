import telebot
import requests
import jsons
from Class_ModelResponse import ModelResponse

API_TOKEN = '8199688522:AAGiXwmdtu86vne6ieqcTznpHMJ7jaS-6tk'
bot = telebot.TeleBot(API_TOKEN)
context = dict()

# Команды
@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "Привет! Я ваш Telegram бот.\n"
        "Доступные команды:\n"
        "/start - вывод всех доступных команд\n"
        "/model - выводит название используемой языковой модели\n"
        "/clear - очищает контекст беседы. После очистки вы начнётё диалог заново, не ссылаясь на предыдущие сообщения. \n"
        "Отправьте любое сообщение, и я отвечу с помощью LLM модели."
    )
    bot.reply_to(message, welcome_text)


@bot.message_handler(commands=['model'])
def send_model_name(message):
    # Отправляем запрос к LM Studio для получения информации о модели
    response = requests.get('http://localhost:1234/v1/models')

    if response.status_code == 200:
        model_info = response.json()
        model_name = model_info['data'][0]['id']
        bot.reply_to(message, f"Используемая модель: {model_name}")
    else:
        bot.reply_to(message, 'Не удалось получить информацию о модели.')

@bot.message_handler(commands=['clear'])
def clear_context(message):
    id = message.from_user.id
    user_first_name = message.from_user.first_name
    user_last_name = message.from_user.last_name
    user_username = message.from_user.username

    context[id] = []

    bot.reply_to(message, f"Очищен контекст беседы с пользователем {user_username if user_username else user_first_name}{'' if user_username else ' '}{user_last_name if not user_username else ''}.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_query = {
            "role": "user",
            "content": message.text
    }
    
    id = message.from_user.id

    if not id in context:
        context[id] = []
    current_context = context[id]
    current_context += [user_query]
    
    request = {
        "messages": []
  }
    
    for i in range(len(current_context)):
        mes = current_context[i]
        request["messages"] += {
            "role": mes["role"],
            "content": mes["content"]
        },

        print(mes["role"])
        print(mes["content"])
    
    response = requests.post(
        'http://localhost:1234/v1/chat/completions',
        json=request
    )

    if response.status_code == 200:
        model_response :ModelResponse = jsons.loads(response.text, ModelResponse)
        bot.reply_to(message, model_response.choices[0].message.content)
        bot_query = {
            "role": "assistant",
            "content": model_response.choices[0].message.content
        }
        current_context += [bot_query]

    else:
        bot.reply_to(message, 'Произошла ошибка при обращении к модели.')
    
# Запуск бота
if __name__ == '__main__':
    bot.polling(none_stop=True)