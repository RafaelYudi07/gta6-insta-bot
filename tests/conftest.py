import pytest

from gta6bot.config import Settings


@pytest.fixture
def settings(tmp_path):
    return Settings(
        _env_file=None,
        database_path=str(tmp_path / "test.db"),
        cards_dir=str(tmp_path / "cards"),
        ig_user_id="999",
        meta_app_secret="segredo",
        webhook_verify_token="token-teste",
    )
