"""Menu structure and localization for bot."""

from typing import List, Dict
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


class MenuButton:
    """Represents a single menu button."""

    def __init__(self, id: str, label_en: str, label_ru: str, label_id: str):
        self.id = id
        self.labels = {
            'en': label_en,
            'ru': label_ru,
            'id': label_id
        }

    def get_label(self, language: str = 'en') -> str:
        """Get localized label for button."""
        return self.labels.get(language, self.labels['en'])

    def to_dict(self) -> Dict:
        """Convert button to dictionary representation."""
        return {
            'id': self.id,
            'label': self.get_label('en'),  # Default to English for dict
            'labels': self.labels
        }


class MainMenu:
    """Main menu structure."""

    def __init__(self):
        self.buttons = [
            MenuButton('my_visas', '📄 My Visas', '📄 Мои визы', '📄 Visa Saya'),
            MenuButton('documents', '📁 Documents', '📁 Документы', '📁 Dokumen'),
            MenuButton('group', '👥 Group', '👥 Группа', '👥 Grup'),
            MenuButton('settings', '⚙️ Settings', '⚙️ Настройки', '⚙️ Pengaturan'),
        ]

    def get_buttons(self) -> List[Dict]:
        """Get list of button dictionaries."""
        return [btn.to_dict() for btn in self.buttons]

    def get_keyboard(self, language: str = 'en') -> InlineKeyboardMarkup:
        """Generate inline keyboard for main menu."""
        buttons = []
        for btn in self.buttons:
            buttons.append([InlineKeyboardButton(
                text=btn.get_label(language),
                callback_data=f"menu_{btn.id}"
            )])

        return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_menu_text(menu_name: str, language: str = 'en') -> str:
    """Get localized menu text."""

    texts = {
        'main': {
            'en': "🏠 **Main Menu**\n\nChoose an option:",
            'ru': "🏠 **Главное меню**\n\nВыберите опцию:",
            'id': "🏠 **Menu Utama**\n\nPilih opsi:"
        }
    }

    # Get text for menu name, default to English if language not found
    menu_texts = texts.get(menu_name, {})
    return menu_texts.get(language, menu_texts.get('en', ''))
