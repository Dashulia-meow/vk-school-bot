import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.utils import get_random_id
import logging
import time

# ---------- НАСТРОЙКИ (замените на свои) ----------
TOKEN = 'vk1.a.PYRPBISUeAX1TcSD7DhFv1pqrumTRe2JUvXy6IeIOQ-GZ9qbLiZJXEyAqmthAWMgEs_qL8_N1u3MDoo_dPGCOwuJEnhgNUoNtQs1fm5rb0XVXXo8rhC0xMa80pP13H8udqd7SJ-y5fLKgZl8IDU39B1_eJXmLY-ItMcNrsn7ySm-yCuqp8PCRKhUAo5ylErqgtkFGaW3fhHVN5oI17D2yg'      # токен из настроек группы
GROUP_ID = 238276740                 # ID группы (положительное число)

# Вложения с фотографиями (замените после загрузки своих картинок)
PHOTOS = {
    'bell_40': 'https://t3.ftcdn.net/jpg/09/93/89/22/360_F_993892268_4J7hQGXfdBUWjKoOJAiiHGkFPOZFd432.jpg',   # звонки, 40 минут
    'bell_25': 'https://yastatic.net/naydex/yandex-search/TrSIr7280/969bdbhoE5y5/hrK6TJUt3D19qaDS-mOH3pjjUIZq9xrJHv26HX7WmWYOdzh9bLXcSUlccsT9GYTvjnu6GIvSdr9qjrUZmeIOimLTKJ5T3x5fu7sSUGixN8po40GTHmZq3j1Q',   # звонки, 25 минут
    'bus_40':  'https://fotobus.msk.ru/photo/28/92/95/2892958.jpg',   # автобусы, 40 минут
    'bus_25':  'https://fotobus.msk.ru/photo/28/19/58/2819585.jpg',   # автобусы, 25 минут
    'mon':     'https://i.pinimg.com/originals/0c/24/c1/0c24c174746707471458a0e4258f1342.jpg',   # уроки, понедельник
    'tue':     'https://i.pinimg.com/736x/71/c4/7d/71c47d85c31f9a310fd2b78c8b6af8ba.jpg',   # вторник
    'wed':     'https://i.pinimg.com/736x/c3/0e/ca/c30eca91647f2fa3a6f04274f1fdef10.jpg',   # среда
    'thu':     'https://i.pinimg.com/736x/e0/eb/b9/e0ebb91d31e2cc77b1ffce21449f7aa8.jpg',   # четверг
    'fri':     'https://i.pinimg.com/originals/f6/be/89/f6be89eb3951e8055d2a1b752bbdfb1b.png'
}

# Логирование
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Инициализация VK API
vk_session = vk_api.VkApi(token=TOKEN, api_version='5.131')
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, group_id=GROUP_ID)

# ---------- КЛАВИАТУРЫ ----------
def get_main_keyboard():
    keyboard = VkKeyboard(inline=True)
    keyboard.add_button('Расписание звонков', color=VkKeyboardColor.POSITIVE,
                        payload={'action': 'bell_menu'})
    keyboard.add_line()
    keyboard.add_button('Расписание автобусов', color=VkKeyboardColor.PRIMARY,
                        payload={'action': 'bus_menu'})
    keyboard.add_line()
    keyboard.add_button('Расписание уроков', color=VkKeyboardColor.NEGATIVE,
                        payload={'action': 'lessons_menu'})
    return keyboard.get_keyboard()

def get_bell_keyboard():
    keyboard = VkKeyboard(inline=True)
    keyboard.add_button('40 минут', color=VkKeyboardColor.PRIMARY, payload={'photo': 'bell_40'})
    keyboard.add_button('25 минут', color=VkKeyboardColor.PRIMARY, payload={'photo': 'bell_25'})
    keyboard.add_line()
    keyboard.add_button('Назад', color=VkKeyboardColor.SECONDARY, payload={'action': 'back_to_main'})
    return keyboard.get_keyboard()

def get_bus_keyboard():
    keyboard = VkKeyboard(inline=True)
    keyboard.add_button('40 минут', color=VkKeyboardColor.POSITIVE, payload={'photo': 'bus_40'})
    keyboard.add_button('25 минут', color=VkKeyboardColor.POSITIVE, payload={'photo': 'bus_25'})
    keyboard.add_line()
    keyboard.add_button('Назад', color=VkKeyboardColor.SECONDARY, payload={'action': 'back_to_main'})
    return keyboard.get_keyboard()

def get_lessons_keyboard():
    keyboard = VkKeyboard(inline=True)
    keyboard.add_button('Понедельник', color=VkKeyboardColor.PRIMARY, payload={'photo': 'mon'})
    keyboard.add_button('Вторник', color=VkKeyboardColor.PRIMARY, payload={'photo': 'tue'})
    keyboard.add_button('Среда', color=VkKeyboardColor.PRIMARY, payload={'photo': 'wed'})
    keyboard.add_line()
    keyboard.add_button('Четверг', color=VkKeyboardColor.PRIMARY, payload={'photo': 'thu'})
    keyboard.add_button('Пятница', color=VkKeyboardColor.PRIMARY, payload={'photo': 'fri'})
    keyboard.add_line()
    keyboard.add_button('Назад', color=VkKeyboardColor.SECONDARY, payload={'action': 'back_to_main'})
    return keyboard.get_keyboard()

# ---------- ФУНКЦИИ ----------
def send_main_menu(peer_id, text="Выберите раздел:"):
    vk.messages.send(
        peer_id=peer_id,
        message=text,
        random_id=get_random_id(),
        keyboard=get_main_keyboard()
    )

def handle_callback(event):
    payload = event.object.payload
    peer_id = event.object.peer_id
    conversation_message_id = event.object.conversation_message_id

    # Переход в подменю
    if 'action' in payload:
        action = payload['action']
        if action == 'bell_menu':
            vk.messages.edit(
                peer_id=peer_id,
                conversation_message_id=conversation_message_id,
                message='Выберите длительность звонка:',
                keyboard=get_bell_keyboard()
            )
        elif action == 'bus_menu':
            vk.messages.edit(
                peer_id=peer_id,
                conversation_message_id=conversation_message_id,
                message='Выберите длительность автобусного рейса:',
                keyboard=get_bus_keyboard()
            )
        elif action == 'lessons_menu':
            vk.messages.edit(
                peer_id=peer_id,
                conversation_message_id=conversation_message_id,
                message='Выберите день недели:',
                keyboard=get_lessons_keyboard()
            )
        elif action == 'back_to_main':
            vk.messages.edit(
                peer_id=peer_id,
                conversation_message_id=conversation_message_id,
                message='Выберите раздел:',
                keyboard=get_main_keyboard()
            )
        return

    # Отправка фото по нажатию
    if 'photo' in payload:
        photo_code = payload['photo']
        attachment = PHOTOS.get(photo_code)
        if attachment:
            vk.messages.send(
                peer_id=peer_id,
                message='',
                random_id=get_random_id(),
                attachment=attachment
            )
        else:
            vk.messages.send(
                peer_id=peer_id,
                message='Извините, фотография не найдена.',
                random_id=get_random_id()
            )

# ---------- ОСНОВНОЙ ЦИКЛ ----------
def main():
    logger.info("Бот запущен и ожидает события...")
    while True:
        try:
            for event in longpoll.listen():
                # Текстовые команды
                if event.type == VkBotEventType.MESSAGE_NEW:
                    msg = event.object.message
                    peer_id = msg['peer_id']
                    text = msg.get('text', '').lower()
                    from_id = msg.get('from_id', 0)

                    if from_id == -GROUP_ID:  # игнорируем свои сообщения
                        continue

                    if text in ['начать', 'меню', '/start', 'привет']:
                        send_main_menu(peer_id, "Привет! Выберите нужный раздел:")

                # Нажатия на inline-кнопки
                elif event.type == VkBotEventType.MESSAGE_EVENT:
                    handle_callback(event)

        except Exception as e:
            logger.error(f"Критическая ошибка: {e}", exc_info=True)
            time.sleep(5)  # пауза перед переподключением

if __name__ == '__main__':
    main()