import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Загрузка переменных окружения из файла .env
load_dotenv()

# Ограничение на длину входного текста
MAX_INPUT_LENGTH = 500


@dataclass(frozen=True)
class LLMResult:
    """Структура результата работы с LLM."""

    ok: bool
    message: str


class MockGigaChatClient:
    """Заглушка GigaChat API для локального тестирования и демонстрации."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def generate(self, dish: str, people: int, format_type: str) -> str:
        """Имитация запроса к API. Поддерживает симуляцию ошибок через переменные окружения."""
        error_type = os.getenv("MOCK_ERROR_TYPE")

        if error_type == "4xx":
            raise RuntimeError("Authentication failed: invalid API key")
        if error_type == "5xx":
            raise RuntimeError("Internal Server Error")
        if error_type == "timeout":
            raise TimeoutError("Request timed out")

        # Формирование тестового ответа
        products = (
            "1. Куриное филе - 500г\n2. Лук репчатый - 2 шт\n3. Специи - по вкусу"
        )
        steps = (
            "\n\nШаги приготовления:\n1. Нарезать филе.\n2. Обжарить с луком.\n3. Добавить специи."
            if format_type == "Список + шаги"
            else ""
        )

        return f"Список покупок для блюда '{dish}' на {people} чел.:\n{products}{steps}"


def handle_shopping_list(dish: str, people: str, format_type: str) -> LLMResult:
    """Основной обработчик запроса. Валидирует ввод и вызывает API."""

    # 1. Валидация ввода на стороне клиента (до вызова API)
    cleaned_dish = (dish or "").strip()
    if not cleaned_dish:
        return LLMResult(ok=False, message="Напишите, что хотите приготовить.")

    if len(cleaned_dish) > MAX_INPUT_LENGTH:
        return LLMResult(
            ok=False, message="Слишком длинный текст — сократите или разбейте на части."
        )

    # 2. Проверка наличия ключа API
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        return LLMResult(ok=False, message="Не настроен доступ к сервису.")

    # 3. Вызов API (в данном случае мок-клиента)
    client = MockGigaChatClient(api_key)

    try:
        # Преобразуем people в int для передачи в клиент
        people_count = int(people)
        result = client.generate(cleaned_dish, people_count, format_type)

        if not result.strip():
            return LLMResult(
                ok=False,
                message="Пустой ответ модели. Попробуйте переформулировать вопрос.",
            )

        return LLMResult(ok=True, message=result)

    except (RuntimeError, TimeoutError):
        return LLMResult(
            ok=False, message="Не удалось получить ответ. Попробуйте ещё раз."
        )
    except ValueError:
        return LLMResult(ok=False, message="Некорректное количество человек.")
    except Exception:
        return LLMResult(
            ok=False, message="Произошла непредвиденная ошибка. Попробуйте позже."
        )
