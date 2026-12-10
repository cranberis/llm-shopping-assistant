import os
import time
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

MAX_INPUT_LENGTH = 500


@dataclass(frozen=True)
class LLMResult:
    """Структура результата работы с LLM."""

    ok: bool
    message: str


class MockGigaChatClient:
    """Заглушка GigaChat API. Сценарий ответа управляется переменной MOCK_SCENARIO."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def generate(self, dish: str, people: int, format_type: str) -> str:
        scenario = os.getenv("MOCK_SCENARIO", "success")
        time.sleep(0.2)  # Имитация сетевой задержки

        if scenario == "auth_error":
            raise ConnectionRefusedError("401: Invalid API key")
        if scenario == "server_error":
            raise RuntimeError("500: Internal Server Error")
        if scenario == "timeout":
            raise TimeoutError("Request timed out")
        if scenario == "connection_error":
            raise ConnectionError("Network unreachable")
        if scenario == "empty_response":
            return ""
        if scenario == "invalid_response":
            return "ERROR: JSON_PARSE_FAIL"

        # Масштабирование продуктов в зависимости от количества человек
        multiplier = people / 2  # Базовый рецепт на 2 человек

        products = (
            f"1. Куриное филе - {500 * multiplier:.0f}г\n"
            f"2. Лук репчатый - {max(1, int(2 * multiplier))} шт\n"
            f"3. Морковь - {max(1, int(1 * multiplier))} шт\n"
            f"4. Специи - по вкусу"
        )
        steps = (
            (
                "\n\nШаги приготовления:\n"
                "1. Подготовить ингредиенты.\n"
                "2. Нарезать куриное филе.\n"
                "3. Обжарить лук до золотистого цвета.\n"
                "4. Добавить морковь.\n"
                "5. Добавить курицу и жарить до готовности.\n"
                "6. Добавить специи."
            )
            if format_type == "Список + шаги"
            else ""
        )

        return f"Список покупок для блюда '{dish}' на {people} чел.:\n{products}{steps}"


def handle_shopping_list(dish: str, people: str, format_type: str) -> LLMResult:
    """Основной обработчик запроса."""

    # Валидация ввода на стороне сервера
    cleaned_dish = (dish or "").strip()
    if not cleaned_dish:
        return LLMResult(ok=False, message="Напишите, что хотите приготовить.")

    if len(cleaned_dish) > MAX_INPUT_LENGTH:
        return LLMResult(
            ok=False, message="Слишком длинный текст — сократите или разбейте на части."
        )

    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        return LLMResult(ok=False, message="Не настроен доступ к сервису.")

    client = MockGigaChatClient(api_key)

    try:
        people_count = int(people)
        result = client.generate(cleaned_dish, people_count, format_type)

        if not result.strip():
            return LLMResult(
                ok=False,
                message="Пустой ответ модели. Попробуйте переформулировать вопрос.",
            )

        if "ERROR:" in result:
            return LLMResult(
                ok=False,
                message="Некорректный ответ модели. Попробуйте переформулировать вопрос.",
            )

        return LLMResult(ok=True, message=result)

    except ConnectionRefusedError:
        return LLMResult(ok=False, message="Не настроен доступ к сервису.")
    except RuntimeError:
        return LLMResult(
            ok=False, message="Сервис временно недоступен. Попробуйте позже."
        )
    except (TimeoutError, ConnectionError):
        return LLMResult(
            ok=False, message="Не удалось получить ответ. Попробуйте ещё раз."
        )
    except ValueError:
        return LLMResult(ok=False, message="Некорректное количество человек.")
    except Exception:
        return LLMResult(
            ok=False, message="Произошла непредвиденная ошибка. Попробуйте позже."
        )
