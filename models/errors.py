from dataclasses import dataclass
from enum import Enum

from .service_list import Services


class ErrorCode(Enum):
    INVALID_URL = "E001"          # Ссылка неправильная или неподдерживаемая
    LARGE_FILE = "E002"           # Файл слишком большой для отправки
    DOWNLOAD_CANCELLED = "E003"   # Загрузка отменена пользователем
    NOT_FOUND = "E004"            # Ничего не найдено (пост удален или ошибка метаданных)
    NOT_ALLOWED = "E005"          # Отключено/запрещено в настройках чата
    INTERNAL_ERROR = "E006"       # Ошибка на стороне сервера / скачивания
    AGE_RESTRICTED = "E007"       # Возрастные ограничения (18+)
    PRIVATE_CONTENT = "E008"      # Приватный контент (закрыт автором)
    REGION_RESTRICTED = "E009"    # Ограничено по региону (geoblock)
    SEND_ERROR = "E010"           # Ошибка отправки медиа в Telegram
    AUTH_EXPIRED = "E011"         # Сгорели куки/аккаунты сервиса — нужна замена админом
    NOT_SUPPORTED = "E012"        # Ссылка распознана, но этот тип контента не поддерживается
    RATE_LIMITED = "E013"         # Сервис просит подождать (лимиты)
    QUEUE_FULL = "E014"           # Слишком много ссылок ждут в самом боте
    TRACK_NOT_FOUND = "E015"      # Трек есть в сервисе, но запись для скачивания не нашлась
    LOGIN_REQUIRED = "E016"       # Сервис показывает это только вошедшим в аккаунт
    NSFW_SPONSOR_ONLY = "E017"    # 18+ присылаем только спонсорам
    NSFW_DISABLED = "E018"        # 18+ выключено в настройках чата
    PREVIEW_ONLY = "PREVIEW_ONLY" # Скачалось только превью (30 сек)


@dataclass
class BotError(Exception):
    code: ErrorCode  # For example: "E001"
    url: str | None = None # Media URL
    service: Services | None = None # Service name
    message: str | None = None  # Message for Owner
    critical: bool = False # Send to owner?
    is_logged: bool = False # Need to be logged?
    send_user_message: bool = True # Send error message to user?

    def __str__(self):
        return f"[{self.code.value}] {self.message or 'No message'}" + (f" (URL: {self.url})" if self.url else "")
