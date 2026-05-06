import os
from dotenv import load_dotenv, set_key

class ConfigManager:
    ENV_FILE = ".env"

    def __init__(self):
        if not os.path.exists(self.ENV_FILE):
            with open(self.ENV_FILE, "w") as f:
                f.write("")
        load_dotenv(self.ENV_FILE)

    def get_db_config(self):
        return {
            "host": os.getenv("DB_HOST", ""),
            "port": os.getenv("DB_PORT", "1521"),
            "service_name": os.getenv("DB_SERVICE_NAME", ""),
            "user": os.getenv("DB_USER", ""),
            "password": os.getenv("DB_PASSWORD", ""),
            "is_mock": os.getenv("DB_IS_MOCK", "true").lower() == "true"
        }

    def save_db_config(self, config):
        set_key(self.ENV_FILE, "DB_HOST", config.get("host", ""))
        set_key(self.ENV_FILE, "DB_PORT", config.get("port", "1521"))
        set_key(self.ENV_FILE, "DB_SERVICE_NAME", config.get("service_name", ""))
        set_key(self.ENV_FILE, "DB_USER", config.get("user", ""))
        set_key(self.ENV_FILE, "DB_PASSWORD", config.get("password", ""))
        set_key(self.ENV_FILE, "DB_IS_MOCK", "false")
        
        # 리로드
        load_dotenv(self.ENV_FILE, override=True)
