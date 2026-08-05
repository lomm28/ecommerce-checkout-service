from src.core import settings


class ItemsLocalStorage:
    def __init__(self):
        self.items = {}
        self._load_items_from_env()

    def _load_items_from_env(self):
        self.items = {
            item.strip(): {"is_available": False, "added_to_cart": False}
            for item in settings.RAW_WEBSITE_ITEMS.split(",")
            if item.strip()
        }

    def get_items(self):
        return self.items.items()

    def add_item(self, item_id: str):
        if item_id in self.items:
            self.items[item_id] = {"is_available": True, "added_to_cart": True}

    def mark_as_available(self, item_id: str):
        if item_id in self.items:
            self.items[item_id]["is_available"] = True

    def get_item(self, item_id: str) -> bool:
        return self.items.get(item_id)

    def remove_item(self, item_id: str):
        if item_id in self.items:
            del self.items[item_id]

    def has_available_items(self) -> bool:
        return any(
            not item["added_to_cart"] and item["is_available"]
            for item in self.items.values()
        )
