from pytest import MonkeyPatch, fixture

from src.core import settings
from src.services import ItemsLocalStorage


@fixture
def mock_env_vars(monkeypatch: MonkeyPatch):
    monkeypatch.setattr(settings, "RAW_WEBSITE_ITEMS", "item_1,item_2,item_3")


@fixture
def get_items_local_storage() -> ItemsLocalStorage:
    return ItemsLocalStorage()
