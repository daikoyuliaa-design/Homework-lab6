import logging
import os
from functools import wraps


class FileHandlerException(Exception):
    """Class for file handler exceptions."""
    pass


class FileNotFound(FileHandlerException):
    """Raised when file does not exist."""
    pass


class FileCorruptedError(FileHandlerException):
    """Raised when file is damaged or unreadable."""
    pass


LOG_FILENAME = "file_handler.log"
formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
    )
logger = logging.getLogger("FileHandlerLogger")


def setup_logger(mode):
    """Logging setting."""
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        if mode == "console":
            handler = logging.StreamHandler()
        elif mode == "file":
            handler = logging.FileHandler(LOG_FILENAME)
        else:
            raise ValueError(
                "Некоректний режим логування. Використовуйте 'console' або 'file'."
            )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


def logged(exception_class, mode):
    """Decorator for logging operations and catching given exception."""

    def decorator(func):
        current_logger = setup_logger(mode)

        @wraps(func)
        def wrapper(self, *args, **kwargs):
            try:
                result = func(self, *args, **kwargs)
                current_logger.info(
                    f"Успішна операція '{func.__name__}' з файлом '{self.filepath}'."
                )
                return result
            except exception_class as e:
                current_logger.error(
                    f"Помилка у методі '{func.__name__}' при роботі з файлом "
                    f"'{self.filepath}': {type(e).__name__} - {e}"
                )
                raise

        return wrapper

    return decorator


class FileHandler:
    """Class for basic text file operations."""

    @logged(FileNotFound, "file")
    def __init__(self, filename):
        self.filepath = filename
        if not os.path.exists(self.filepath):
            raise FileNotFound(f"Файл '{self.filepath}' не знайдено.")

    @logged(FileCorruptedError, "file")
    def read(self):
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            raise FileCorruptedError(f"Неможливо прочитати файл: {e}")

    @logged(FileCorruptedError, "file")
    def write(self, content):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                f.write(content)
        except Exception as e:
            raise FileCorruptedError(f"Неможливо записати у файл: {e}")

    @logged(FileCorruptedError, "file")
    def append(self, content):
        try:
            with open(self.filepath, "a", encoding="utf-8") as f:
                f.write(content)
        except Exception as e:
            raise FileCorruptedError(f"Неможливо дописати у файл: {e}")


def main():
    test_file = "test_file.txt"

    print("Підготовка: створення тестового файлу")
    if os.path.exists(test_file):
        os.remove(test_file)

    with open(test_file, "w", encoding="utf-8") as f:
        f.write("Рядок 1: Початковий вміст.\n")

    if os.path.exists(LOG_FILENAME):
        os.remove(LOG_FILENAME)
        print(f"Попередній лог-файл '{LOG_FILENAME}' видалено.")

    print("\nТест 1: Успішні операції")
    try:
        handler = FileHandler(test_file)
        print(f"Файл '{test_file}' успішно ініціалізовано.")

        content = handler.read()
        print("Прочитаний вміст:\n" + content.strip())

        handler.append("Рядок 2: Дописаний вміст.\n")
        print("Успішно дописано новий рядок.")

        content_new = handler.read()
        print("Вміст після дописування:\n" + content_new.strip())

        handler.write("Рядок 3: Повністю перезаписаний вміст.")
        print("Вміст успішно перезаписано.")

    except FileHandlerException as e:
        print(f"Виняток FileHandlerException: {type(e).__name__} - {e}")
    except Exception as e:
        print(f"Неочікуваний виняток: {e}")

    print("\nТест 2: Обробка винятку FileNotFoundError")
    non_existent_file = "non_existent_file.xyz"
    try:
        FileHandler(non_existent_file)
    except FileNotFound as e:
        print(f"Очікуваний виняток перехоплено: {type(e).__name__} - {e}")

    print("\nПеревірка лог-файлу ('file_handler.log')")
    if os.path.exists(LOG_FILENAME):
        with open(LOG_FILENAME, "r", encoding="utf-8") as f:
            print(f.read())
    else:
        print(f"Лог-файл '{LOG_FILENAME}' не знайдено.")

    if os.path.exists(test_file):
        os.remove(test_file)

    print("\nТестовий файл видалено. Робота завершена.")


if __name__ == "__main__":
    main()
