"""Tests for menu structure and localization."""

import pytest
from src.telegram.menus import MainMenu, get_menu_text


def test_main_menu_has_correct_buttons():
    """Test main menu has all required buttons."""
    menu = MainMenu()
    buttons = menu.get_buttons()

    assert len(buttons) == 4
    button_labels = [b['label'] for b in buttons]
    assert '📄 My Visas' in button_labels
    assert '📁 Documents' in button_labels
    assert '👥 Group' in button_labels
    assert '⚙️ Settings' in button_labels


def test_menu_text_localization():
    """Test menu text supports localization."""
    text_en = get_menu_text('main', 'en')
    text_ru = get_menu_text('main', 'ru')

    assert 'Main Menu' in text_en
    assert 'Главное меню' in text_ru


def test_menu_button_localization():
    """Test menu buttons support all languages."""
    menu = MainMenu()
    buttons = menu.get_buttons()

    # Test English labels
    labels_en = [b['label'] for b in buttons]
    assert '📄 My Visas' in labels_en
    assert '📁 Documents' in labels_en
    assert '👥 Group' in labels_en
    assert '⚙️ Settings' in labels_en

    # Test Russian labels (access via button object)
    visa_button = next(b for b in buttons if b['id'] == 'my_visas')
    assert visa_button['labels']['en'] == '📄 My Visas'
    assert visa_button['labels']['ru'] == '📄 Мои визы'
    assert visa_button['labels']['id'] == '📄 Visa Saya'


def test_menu_default_language():
    """Test menu defaults to English for unknown language."""
    text_fr = get_menu_text('main', 'fr')  # French not supported
    text_en = get_menu_text('main', 'en')

    # Should fallback to English
    assert 'Main Menu' in text_fr
    assert text_fr == text_en


def test_menu_keyboard_generation():
    """Test inline keyboard generation for menu."""
    from aiogram.types import InlineKeyboardMarkup

    menu = MainMenu()
    keyboard_en = menu.get_keyboard('en')
    keyboard_ru = menu.get_keyboard('ru')

    assert isinstance(keyboard_en, InlineKeyboardMarkup)
    assert isinstance(keyboard_ru, InlineKeyboardMarkup)

    # Check keyboard has 4 buttons
    assert len(keyboard_en.inline_keyboard) == 4
    assert len(keyboard_ru.inline_keyboard) == 4

    # Check callback data format
    callback_data = [btn[0].callback_data for btn in keyboard_en.inline_keyboard]
    assert 'menu_my_visas' in callback_data
    assert 'menu_documents' in callback_data
    assert 'menu_group' in callback_data
    assert 'menu_settings' in callback_data
