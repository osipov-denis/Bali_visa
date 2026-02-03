-- АКТУАЛЬНОСТЬ: Текущая разработка
-- МОДУЛЬ: Telegram Bot v1.0
--
-- ИСТОРИЯ ИЗМЕНЕНИЙ:
-- 03.02.2026 - Создана схема БД для Telegram бота (users, participants, visas, documents, events, localization)

-- ============================================
-- EXTENSIONS
-- ============================================
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- USERS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    telegram_id BIGINT UNIQUE NOT NULL,
    language VARCHAR(2) NOT NULL DEFAULT 'en',  -- 'ru' или 'en'
    notifications_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_telegram_id ON users(telegram_id);

-- ============================================
-- PARTICIPANTS TABLE (участники группы)
-- ============================================
CREATE TABLE IF NOT EXISTS participants (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Паспортные данные (из OCR)
    name VARCHAR(100) NOT NULL,
    surname VARCHAR(100) NOT NULL,
    passport_number VARCHAR(20) NOT NULL,
    date_of_birth DATE,
    nationality VARCHAR(3),  -- ISO 3166-1 alpha-3
    passport_expiry_date DATE,

    -- E-Visa credentials (зашифрованы)
    evisa_email VARCHAR(255),
    evisa_password_encrypted TEXT,  -- Fernet encryption

    -- Metadata
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,  -- Основной участник (владелец аккаунта)
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),

    UNIQUE(user_id, passport_number)
);

CREATE INDEX idx_participants_user_id ON participants(user_id);
CREATE INDEX idx_participants_passport_number ON participants(passport_number);

-- ============================================
-- VISAS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS visas (
    id SERIAL PRIMARY KEY,
    participant_id INTEGER NOT NULL REFERENCES participants(id) ON DELETE CASCADE,

    -- Visa данные
    visa_type VARCHAR(10) NOT NULL,  -- B211A, B211B, etc.
    visa_id VARCHAR(50) NOT NULL,
    application_id VARCHAR(50),

    -- Даты
    arrival_date DATE NOT NULL,
    expiration_date DATE NOT NULL,

    -- Статус
    status VARCHAR(20) NOT NULL,  -- TERBIT, PENDING, EXPIRED, etc.
    is_archived BOOLEAN NOT NULL DEFAULT FALSE,

    -- Tracking
    last_checked_at TIMESTAMP WITH TIME ZONE,
    tracking_enabled BOOLEAN NOT NULL DEFAULT TRUE,

    -- Metadata
    raw_data JSONB,  -- Полные данные от e-Visa портала
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),

    UNIQUE(visa_id, participant_id)
);

CREATE INDEX idx_visas_participant_id ON visas(participant_id);
CREATE INDEX idx_visas_expiration_date ON visas(expiration_date);
CREATE INDEX idx_visas_is_archived ON visas(is_archived);
CREATE INDEX idx_visas_status ON visas(status);

-- ============================================
-- DOCUMENTS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    participant_id INTEGER NOT NULL REFERENCES participants(id) ON DELETE CASCADE,

    -- Тип документа
    document_type VARCHAR(50) NOT NULL,  -- passport, visa, photo, etc.

    -- Файл
    file_id VARCHAR(255) NOT NULL,  -- Telegram file_id
    file_url TEXT,  -- URL если храним вне Telegram
    file_name VARCHAR(255),
    file_size INTEGER,  -- bytes

    -- Metadata
    uploaded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_documents_participant_id ON documents(participant_id);
CREATE INDEX idx_documents_type ON documents(document_type);

-- ============================================
-- EVENTS TABLE (audit log)
-- ============================================
CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,

    -- Тип события
    event_type VARCHAR(50) NOT NULL,  -- onboarding_started, visa_checked, notification_sent, etc.

    -- Данные события
    event_data JSONB,  -- Произвольные данные

    -- Metadata
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_events_user_id ON events(user_id);
CREATE INDEX idx_events_type ON events(event_type);
CREATE INDEX idx_events_created_at ON events(created_at);

-- ============================================
-- LOCALIZATION TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS localization (
    key VARCHAR(100) NOT NULL,
    lang VARCHAR(2) NOT NULL,  -- 'ru' или 'en'
    text TEXT NOT NULL,

    PRIMARY KEY (key, lang)
);

CREATE INDEX idx_localization_lang ON localization(lang);

-- ============================================
-- INITIAL LOCALIZATION DATA (MVP - 50+ phrases)
-- ============================================

-- Онбординг
INSERT INTO localization (key, lang, text) VALUES
('onboarding.welcome.title', 'ru', '👋 Добро пожаловать в Bali Visa Assistant!'),
('onboarding.welcome.title', 'en', '👋 Welcome to Bali Visa Assistant!'),
('onboarding.welcome.description', 'ru', 'Я помогу вам отслеживать статус визы в Индонезию. Давайте начнем!'),
('onboarding.welcome.description', 'en', 'I will help you track your Indonesia visa status. Let''s get started!'),
('onboarding.language.question', 'ru', 'Выберите язык / Choose language:'),
('onboarding.language.question', 'en', 'Choose your language:'),
('onboarding.passport.request', 'ru', '📸 Загрузите фото вашего паспорта (разворот с личными данными)'),
('onboarding.passport.request', 'en', '📸 Upload a photo of your passport (page with personal details)'),
('onboarding.passport.processing', 'ru', '🔄 Читаем документ...'),
('onboarding.passport.processing', 'en', '🔄 Reading document...'),
('onboarding.passport.confirm', 'ru', 'Проверьте данные из паспорта:'),
('onboarding.passport.confirm', 'en', 'Please verify passport details:'),
('onboarding.credentials.email', 'ru', '📧 Введите email от e-Visa аккаунта:'),
('onboarding.credentials.email', 'en', '📧 Enter your e-Visa account email:'),
('onboarding.credentials.password', 'ru', '🔐 Введите пароль от e-Visa аккаунта:'),
('onboarding.credentials.password', 'en', '🔐 Enter your e-Visa account password:'),
('onboarding.first_check', 'ru', '🔍 Проверяем вашу визу...'),
('onboarding.first_check', 'en', '🔍 Checking your visa...'),
('onboarding.complete', 'ru', '✅ Онбординг завершен! Добро пожаловать!'),
('onboarding.complete', 'en', '✅ Onboarding complete! Welcome!');

-- Кнопки
INSERT INTO localization (key, lang, text) VALUES
('button.back', 'ru', '◀️ Назад'),
('button.back', 'en', '◀️ Back'),
('button.main_menu', 'ru', '🏠 Главное меню'),
('button.main_menu', 'en', '🏠 Main Menu'),
('button.confirm', 'ru', '✅ Подтвердить'),
('button.confirm', 'en', '✅ Confirm'),
('button.edit', 'ru', '✏️ Редактировать'),
('button.edit', 'en', '✏️ Edit'),
('button.cancel', 'ru', '❌ Отмена'),
('button.cancel', 'en', '❌ Cancel'),
('button.russian', 'ru', '🇷🇺 Русский'),
('button.russian', 'en', '🇷🇺 Russian'),
('button.english', 'ru', '🇬🇧 English'),
('button.english', 'en', '🇬🇧 English');

-- Главное меню
INSERT INTO localization (key, lang, text) VALUES
('menu.main.title', 'ru', '🏠 ГЛАВНОЕ МЕНЮ'),
('menu.main.title', 'en', '🏠 MAIN MENU'),
('menu.main.my_visas', 'ru', '📄 Мои визы'),
('menu.main.my_visas', 'en', '📄 My Visas'),
('menu.main.settings', 'ru', '⚙️ Настройки'),
('menu.main.settings', 'en', '⚙️ Settings'),
('menu.main.renew_urgent', 'ru', '🚨 Продлить визу'),
('menu.main.renew_urgent', 'en', '🚨 Renew Visa');

-- Визы
INSERT INTO localization (key, lang, text) VALUES
('visa.list.title', 'ru', '📄 МОИ ВИЗЫ'),
('visa.list.title', 'en', '📄 MY VISAS'),
('visa.list.active', 'ru', '✅ Активные'),
('visa.list.active', 'en', '✅ Active'),
('visa.list.archived', 'ru', '📦 Архив'),
('visa.list.archived', 'en', '📦 Archive'),
('visa.list.empty', 'ru', 'У вас пока нет виз'),
('visa.list.empty', 'en', 'You don''t have any visas yet'),
('visa.details.title', 'ru', '📋 ДЕТАЛИ ВИЗЫ'),
('visa.details.title', 'en', '📋 VISA DETAILS'),
('visa.details.arrival', 'ru', 'Дата въезда:'),
('visa.details.arrival', 'en', 'Arrival date:'),
('visa.details.expiration', 'ru', 'Дата истечения:'),
('visa.details.expiration', 'en', 'Expiration date:'),
('visa.details.days_left', 'ru', 'Дней осталось:'),
('visa.details.days_left', 'en', 'Days left:'),
('visa.details.status', 'ru', 'Статус:'),
('visa.details.status', 'en', 'Status:'),
('visa.archive', 'ru', '📦 Архивировать'),
('visa.archive', 'en', '📦 Archive'),
('visa.unarchive', 'ru', '✅ Возобновить отслеживание'),
('visa.unarchive', 'en', '✅ Resume Tracking'),
('visa.refresh', 'ru', '🔄 Обновить'),
('visa.refresh', 'en', '🔄 Refresh');

-- Настройки
INSERT INTO localization (key, lang, text) VALUES
('settings.title', 'ru', '⚙️ НАСТРОЙКИ'),
('settings.title', 'en', '⚙️ SETTINGS'),
('settings.language', 'ru', '🌐 Язык'),
('settings.language', 'en', '🌐 Language'),
('settings.notifications', 'ru', '🔔 Уведомления'),
('settings.notifications', 'en', '🔔 Notifications'),
('settings.notifications.enabled', 'ru', '✅ Включены'),
('settings.notifications.enabled', 'en', '✅ Enabled'),
('settings.notifications.disabled', 'ru', '❌ Отключены'),
('settings.notifications.disabled', 'en', '❌ Disabled'),
('settings.help', 'ru', '❓ Помощь'),
('settings.help', 'en', '❓ Help'),
('settings.privacy', 'ru', '🔒 Политика конфиденциальности'),
('settings.privacy', 'en', '🔒 Privacy Policy'),
('settings.delete_data', 'ru', '🗑️ Удалить все мои данные'),
('settings.delete_data', 'en', '🗑️ Delete All My Data');

-- Ошибки
INSERT INTO localization (key, lang, text) VALUES
('error.generic', 'ru', '❌ Произошла ошибка. Попробуйте позже.'),
('error.generic', 'en', '❌ An error occurred. Please try again later.'),
('error.ocr_timeout', 'ru', '⏱️ Время обработки паспорта истекло. Попробуйте еще раз.'),
('error.ocr_timeout', 'en', '⏱️ Passport processing timed out. Please try again.'),
('error.invalid_passport', 'ru', '❌ Не удалось распознать паспорт. Загрузите четкое фото.'),
('error.invalid_passport', 'en', '❌ Could not recognize passport. Please upload a clear photo.'),
('error.network', 'ru', '🌐 Проблема с подключением. Проверьте интернет.'),
('error.network', 'en', '🌐 Connection issue. Please check your internet.');

-- ============================================
-- TRIGGERS (auto-update updated_at)
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_participants_updated_at BEFORE UPDATE ON participants
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_visas_updated_at BEFORE UPDATE ON visas
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
