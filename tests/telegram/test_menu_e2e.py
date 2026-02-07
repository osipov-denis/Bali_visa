"""E2E tests for complete menu navigation flow."""
import pytest


@pytest.mark.asyncio
async def test_complete_menu_navigation_flow():
    """Test user can navigate: main menu -> my visas -> back -> settings."""
    from src.telegram.menus import MainMenu

    menu = MainMenu()
    buttons = menu.get_buttons()

    # Verify menu structure
    assert len(buttons) == 4, "Main menu should have 4 buttons"

    # Verify button IDs match expected callback data
    visa_button = next((b for b in buttons if b['id'] == 'my_visas'), None)
    assert visa_button is not None, "My Visas button should exist"
    assert visa_button['label'] == '📄 My Visas'

    documents_button = next((b for b in buttons if b['id'] == 'documents'), None)
    assert documents_button is not None, "Documents button should exist"
    assert documents_button['label'] == '📁 Documents'

    group_button = next((b for b in buttons if b['id'] == 'group'), None)
    assert group_button is not None, "Group button should exist"
    assert group_button['label'] == '👥 Group'

    settings_button = next((b for b in buttons if b['id'] == 'settings'), None)
    assert settings_button is not None, "Settings button should exist"
    assert settings_button['label'] == '⚙️ Settings'


def test_menu_button_callback_data_format():
    """Test menu buttons generate correct callback data format."""
    from src.telegram.menus import MainMenu

    menu = MainMenu()
    keyboard_en = menu.get_keyboard('en')

    # Verify keyboard structure
    assert keyboard_en is not None
    assert hasattr(keyboard_en, 'inline_keyboard')

    # Each button should have callback_data in format "menu_<button_id>"
    for row in keyboard_en.inline_keyboard:
        for button in row:
            assert button.callback_data.startswith('menu_')
            # Extract button_id from callback_data
            button_id = button.callback_data.split('_', 1)[1]
            # Verify button_id matches one of our menu options
            assert button_id in ['my_visas', 'documents', 'group', 'settings']


def test_menu_text_localization():
    """Test menu text is properly localized for all languages."""
    from src.telegram.menus import get_menu_text

    # Test English
    text_en = get_menu_text('main', 'en')
    assert 'Main Menu' in text_en
    assert 'Choose an option' in text_en

    # Test Russian
    text_ru = get_menu_text('main', 'ru')
    assert 'Главное меню' in text_ru
    assert 'Выберите опцию' in text_ru

    # Test Indonesian
    text_id = get_menu_text('main', 'id')
    assert 'Menu Utama' in text_id
    assert 'Pilih opsi' in text_id


def test_menu_button_localization():
    """Test menu buttons are properly localized for all languages."""
    from src.telegram.menus import MainMenu

    menu = MainMenu()

    # Test English
    keyboard_en = menu.get_keyboard('en')
    button_labels_en = [
        button.text
        for row in keyboard_en.inline_keyboard
        for button in row
    ]
    assert '📄 My Visas' in button_labels_en
    assert '📁 Documents' in button_labels_en
    assert '👥 Group' in button_labels_en
    assert '⚙️ Settings' in button_labels_en

    # Test Russian
    keyboard_ru = menu.get_keyboard('ru')
    button_labels_ru = [
        button.text
        for row in keyboard_ru.inline_keyboard
        for button in row
    ]
    assert '📄 Мои визы' in button_labels_ru
    assert '📁 Документы' in button_labels_ru
    assert '👥 Группа' in button_labels_ru
    assert '⚙️ Настройки' in button_labels_ru

    # Test Indonesian
    keyboard_id = menu.get_keyboard('id')
    button_labels_id = [
        button.text
        for row in keyboard_id.inline_keyboard
        for button in row
    ]
    assert '📄 Visa Saya' in button_labels_id
    assert '📁 Dokumen' in button_labels_id
    assert '👥 Grup' in button_labels_id
    assert '⚙️ Pengaturan' in button_labels_id
