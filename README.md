# Bali Visa Auto-Extension Application

Automatic visa monitoring and extension system for Indonesia e-Visa portal.

## Setup

1. Install Python 3.11+

2. Install dependencies:
```bash
pip install -r requirements.txt
playwright install chromium
```

3. Configure credentials:
```bash
cp config/.env.example config/.env
```

Edit `config/.env` and add your e-Visa credentials.

4. Run the application:
```bash
python src/main.py
```

## Project Structure

```
Bali_visa/
├── PRD.md                    # Product Requirements Document
├── config/
│   ├── config.yaml           # Application configuration
│   ├── .env.example          # Environment variables template
│   └── .env                  # Your credentials (not in git)
├── src/
│   ├── __init__.py
│   ├── main.py               # Entry point
│   ├── auth.py               # Authentication module
│   ├── visa_checker.py       # Visa status checking
│   ├── visa_extender.py      # Visa extension
│   └── notifications.py      # Notifications
├── tests/
├── requirements.txt
└── README.md
```

## Configuration

Edit `config/config.yaml` to customize:
- Expiration threshold (default: 15 days)
- Browser settings
- Logging level

## Security

- Never commit your `.env` file
- Credentials are stored in environment variables
- Use `.env.example` as a template

## Development Status

Phase 1 (MVP):
- [x] Project setup
- [ ] Authentication implementation
- [ ] Visa status checking
- [ ] Extension process

## License

Private project for personal use.
