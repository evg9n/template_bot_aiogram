from os import path, listdir, getenv
from dotenv import load_dotenv


class Constants:
    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._initialized = True
        # определение пути к директории текущего файла
        current_dir = path.dirname(path.abspath(__file__))
        # определение пути к директории файлов переменных окруженний
        path_env = path.join(current_dir, 'env')

        # Обходим все файлы *.env и записываем переменные
        try:
            for env in listdir(path_env):
                if env.endswith('.env'):
                    load_dotenv(path.join(path_env, env))
        except FileNotFoundError:
            pass

        self.BOT_TOKEN_TELEGRAM = getenv("BOT_TOKEN_TELEGRAM")
        assert self.BOT_TOKEN_TELEGRAM, "Отсутствует BOT_TOKEN_TELEGRAM"

        self.DATABASE_URL_POSTGRESQL = getenv("DATABASE_URL_POSTGRESQL")
        assert self.DATABASE_URL_POSTGRESQL, "Отсутствует DATABASE_URL_POSTGRESQL"

        self.ADMIN_IDS_TELEGRAM = [int(id) for id in getenv("ADMIN_IDS_TELEGRAM", "").split(",") if id]
        self.TIMEZONE = getenv("TIMEZONE", "Europe/Moscow")
        self.SCHEDULER_CHECK_INTERVAL_SECOND = int(getenv("SCHEDULER_CHECK_INTERVAL_SECOND", "60"))

    def __setattr__(self, name, value):
        if name in self.__dict__:
            raise AttributeError('Constants are not changeable!')
        else:
            super().__setattr__(name, value)


constants = Constants()