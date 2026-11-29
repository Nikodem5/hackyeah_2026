from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_ASSETS_PATH = Path(__file__).resolve().parents[3] / "assets"
DEFAULT_INNOVATIONS_PATH = DEFAULT_ASSETS_PATH / "innowacje-spoleczne" / "innowacje.json"
DEFAULT_OBSERWATOR_PATH = DEFAULT_ASSETS_PATH / "obserwator" / "observations.csv"
DEFAULT_CACHE_PATH = Path(__file__).resolve().parents[2] / ".cache"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "hackyeah-api"
    debug: bool = False
    # true = przy starcie wczytaj przykładowe dane demo do pustej bazy (scripts/demo_data.py).
    demo_data: bool = False
    database_url: str
    cors_origins: list[str] = []

    llm_api_key: str | None = None
    # Profil dostawcy w adapterze Responses API: `deepseek`, `openai` albo `kimi`.
    llm_provider: str = "deepseek"
    # DeepSeek przez SDK openai (Responses API).
    llm_base_url: str = "https://api.deepseek.com"
    llm_model: str = "deepseek-flash"
    llm_reasoning_effort: str | None = "low"
    # false = czat odpowiada 503 bez wołania modelu.
    chat_enabled: bool = True
    innovations_path: Path = DEFAULT_INNOVATIONS_PATH
    # Raporty, publikacje, Mapa Wyzwań i Obserwator (Zasobnik wiedzy, zadanie 0003).
    assets_path: Path = DEFAULT_ASSETS_PATH
    obserwator_path: Path = DEFAULT_OBSERWATOR_PATH
    # Szukanie po znaczeniu w Zasobniku: lokalny model, wektory i model w `cache_path`.
    semantic_search: bool = True
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    cache_path: Path = DEFAULT_CACHE_PATH

    # Panel administratora. Pusty token = panel wyłączony.
    admin_token: str | None = None
    # true = przewodnik loguje się do panelu sam (POST /demo/admin-session zwraca ADMIN_TOKEN).
    # Każdy, kto otworzy aplikację, ma wtedy dostęp do panelu: tylko na stacku demo.
    demo_tour_enabled: bool = False
    sla_hours: int = 48
    ai_timeout_seconds: float = 45.0
    max_upload_mb: int = 10
    email_backend: str = "log"
    email_from: str = "panel@splot.local"
    admin_notify_email: str | None = None
    public_base_url: str = "http://localhost:8080"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
