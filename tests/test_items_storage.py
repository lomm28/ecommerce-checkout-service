from src.services import ItemsLocalStorage


def test_loading_items_from_env_file(
    mock_env_vars, get_items_local_storage: ItemsLocalStorage
):
    test_items = "item_1,item_2,item_3"

    expected_items = {
        item.strip(): {"is_available": False, "added_to_cart": False}
        for item in test_items.split(",")
    }
    assert get_items_local_storage.items == expected_items


def test_add_and_get_item(get_items_local_storage: ItemsLocalStorage):
    item_id = "item_1"

    get_items_local_storage.add_item(item_id)
    assert get_items_local_storage.get_item(item_id) == {
        "is_available": True,
        "added_to_cart": True,
    }


def test_make_item_available(mock_env_vars, get_items_local_storage: ItemsLocalStorage):
    item_id = "item_1"

    get_items_local_storage.mark_as_available(item_id)
    assert get_items_local_storage.get_item(item_id)["is_available"] is True
    assert get_items_local_storage.get_item(item_id)["added_to_cart"] is False


def test_make_non_existing_item_available(
    mock_env_vars, get_items_local_storage: ItemsLocalStorage
):
    non_existing_item_id = "item_4"

    get_items_local_storage.mark_as_available(non_existing_item_id)
    assert get_items_local_storage.get_item(non_existing_item_id) is None
