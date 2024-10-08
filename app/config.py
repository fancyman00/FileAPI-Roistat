import os

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

DOTENV = os.path.join(os.path.dirname(__file__), ".env")


class Settings(BaseSettings):
    ROISTAT_API_KEY: str
    ROISTAT_API_URL: str
    ROISTAT_PROJECT: str

    SQLITE_DATABASE_ENGINE: str
    SQLITE_DATABASE_PATH: str

    @computed_field
    @property
    def database_url(self) -> str:
        return f'{self.SQLITE_DATABASE_ENGINE}:///{self.SQLITE_DATABASE_PATH}'

    @computed_field
    @property
    def roistat_visit_url(self) -> str:
        return f'{self.ROISTAT_API_URL}/project/site/visit/list?project={self.ROISTAT_PROJECT}'

    @computed_field
    @property
    def roistat_deal_url(self) -> str:
        return f'{self.ROISTAT_API_URL}/project/integration/order/list?project={self.ROISTAT_PROJECT}'

    model_config = SettingsConfigDict(env_file=DOTENV)


settings = Settings()


def get_config():
    return settings
