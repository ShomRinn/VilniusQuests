# VilniusQuests

A Python application for exploring and managing quests in Vilnius.

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository** (if using version control):
   ```bash
   git clone <repository-url>
   cd VilniusQuests
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   # Copy the example environment file
   cp env.example .env
   
   # Edit .env with your actual configuration values
   # (Use your preferred text editor)
   notepad .env  # Windows
   # or
   nano .env     # macOS/Linux
   ```

5. **Run the application**:
   ```bash
   python main.py
   ```

## 📁 Project Structure

```
VilniusQuests/
├── bot/                    # Bot-related code (if applicable)
├── main.py                 # Main application entry point
├── requirements.txt        # Production dependencies
├── requirements-dev.txt    # Development dependencies
├── env.example            # Environment variables template
├── .env                   # Your local environment variables (not tracked in git)
├── .gitignore            # Git ignore patterns
└── README.md             # This file
```

## ⚙️ Configuration

The application uses environment variables for configuration. Key variables include:

- `APP_NAME`: Application name (default: VilniusQuests)
- `APP_VERSION`: Application version (default: 1.0.0)
- `APP_DEBUG`: Debug mode (default: False)
- `APP_PORT`: Application port (default: 8000)
- `DATABASE_URL`: Database connection string
- `SECRET_KEY`: Secret key for encryption
- `API_KEY`: API key for external services

See `env.example` for a complete list of configuration options.

## 🛠️ Development

### Install Development Dependencies

```bash
pip install -r requirements-dev.txt
```

### Code Formatting and Linting

```bash
# Format code with black
black .

# Sort imports
isort .

# Lint with flake8
flake8 .

# Type checking with mypy
mypy .
```

### Testing

```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=.
```

### Pre-commit Hooks

Set up pre-commit hooks to automatically format and lint code:

```bash
pre-commit install
```

## 📝 Environment Variables

### Required Variables

- `SECRET_KEY`: A secure secret key for your application
- `DATABASE_URL`: Database connection string

### Optional Variables

- `APP_DEBUG`: Set to `True` for development
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `API_KEY`: External API key if needed

## 🗃️ Database

The application is configured to work with various databases:

- **SQLite** (default for development): `sqlite:///./vilniusquests.db`
- **PostgreSQL**: `postgresql://user:password@localhost:5432/dbname`
- **MySQL**: `mysql://user:password@localhost:3306/dbname`

Update the `DATABASE_URL` in your `.env` file accordingly.

## 🚀 Deployment

### Production Setup

1. Set `APP_DEBUG=False` in your `.env` file
2. Use a production-ready database (PostgreSQL recommended)
3. Set secure values for `SECRET_KEY` and other sensitive variables
4. Configure proper logging levels

### Docker (Optional)

Create a `Dockerfile` for containerized deployment:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "main.py"]
```

## 📚 Dependencies

### Core Dependencies

- `python-dotenv`: Environment variable management
- `requests`: HTTP library for API calls
- `fastapi`: Modern web framework (optional)
- `sqlalchemy`: Database ORM
- `pydantic`: Data validation

### Development Dependencies

- `pytest`: Testing framework
- `black`: Code formatter
- `flake8`: Linting
- `mypy`: Type checking

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Troubleshooting

### Common Issues

1. **Module not found errors**: Make sure your virtual environment is activated and dependencies are installed
2. **Permission errors**: Check file permissions and ensure you're running with appropriate privileges
3. **Database connection errors**: Verify your `DATABASE_URL` in the `.env` file

### Getting Help

- Check the logs in `app.log` for detailed error information
- Ensure all required environment variables are set
- Verify Python version compatibility (3.8+)

## 📞 Support

For questions or issues, please:
1. Check existing issues in the repository
2. Create a new issue with detailed information
3. Include relevant logs and environment details
