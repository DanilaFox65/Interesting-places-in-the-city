from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    app_env: str = 'development'
    debug: bool = True
    db_user: str
    db_password: str
    db_address: str
    db_name: str
    root_path: str = ''
    jwt_key: str
    jwt_algorithm: str
    access_token_expire: int
    refresh_token_expire: int

    aws_access_key_id: str  # Добавьте это поле
    aws_secret_access_key: str  # Добавьте это поле
    aws_bucket_name: str  # Добавьте это поле
    aws_region: str  # Добавьте это поле
    public_minio_url: str


    class Config:
        env_file = '.env'

    @property
    def database_url(self) -> str:
        return "postgresql://" + self.db_user + ":" + \
            self.db_password + "@" + \
            self.db_address + "/" + self.db_name

    def is_production(self) -> bool:
        return self.app_env == 'production'

    def async_database_url(self):
        return self.database_url.replace('postgresql', 'postgresql+asyncpg', 1)

