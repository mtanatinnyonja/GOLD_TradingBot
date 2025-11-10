# Contributing to GOLD Trading Bot

🎉 Thank you for your interest in contributing to the GOLD Trading Bot project!

## 🤝 How to Contribute

### 🐛 Reporting Bugs

1. **Check existing issues** first to avoid duplicates
2. **Use the bug report template**
3. **Include relevant information**:
   - Python version
   - MT5 version
   - Operating system
   - Error messages/logs
   - Steps to reproduce

### 💡 Suggesting Features

1. **Check if the feature already exists**
2. **Use the feature request template**
3. **Explain the use case** and benefits
4. **Consider backward compatibility**

### 🔧 Code Contributions

#### Prerequisites
- Python 3.8+
- Git knowledge
- Understanding of trading concepts
- Familiarity with machine learning

#### Development Setup

```bash
# 1. Fork the repository
# 2. Clone your fork
git clone https://github.com/YOUR_USERNAME/GOLD_TradingBot.git
cd GOLD_TradingBot

# 3. Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# 4. Install dependencies
pip install -r requirements.txt

# 5. Install development dependencies
pip install pytest black flake8 mypy

# 6. Create a feature branch
git checkout -b feature/your-feature-name
```

#### Code Standards

**Python Style:**
```python
# Use Black formatter
black .

# Use flake8 for linting
flake8 .

# Use mypy for type checking
mypy .
```

**Documentation:**
- Add docstrings to all functions
- Use type hints
- Update README if needed
- Add unit tests for new features

**Commit Messages:**
```
feat: add new risk management strategy
fix: resolve MT5 connection timeout issue
docs: update installation guide
test: add unit tests for backtester
```

#### Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_ml_model.py

# Run with coverage
pytest --cov=src
```

### 📝 Pull Request Process

1. **Update documentation** if needed
2. **Add/update tests** for your changes
3. **Ensure all tests pass**
4. **Update CHANGELOG.md**
5. **Create pull request** with clear description

#### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] Added new tests
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes
```

## 🎯 Areas for Contribution

### High Priority
- [ ] **Additional ML models** (LSTM, Transformer)
- [ ] **More brokers** (cTrader, TradingView)
- [ ] **Mobile notifications** (Telegram, Discord)
- [ ] **Web dashboard** (Flask/FastAPI)
- [ ] **Cloud deployment** (Docker, AWS)

### Medium Priority
- [ ] **More indicators** (Ichimoku, Fibonacci)
- [ ] **Portfolio optimization**
- [ ] **Multi-timeframe analysis**
- [ ] **Sentiment analysis** integration
- [ ] **Options trading** support

### Low Priority
- [ ] **GUI interface**
- [ ] **Mobile app**
- [ ] **Social trading** features
- [ ] **Paper trading** simulator

## 💻 Technical Guidelines

### Module Structure
```python
"""
Module docstring explaining purpose
"""

import standard_library
import third_party
import local_modules


class YourClass:
    """Class docstring"""
    
    def __init__(self, param: Type) -> None:
        """Initialize with type hints"""
        self.param = param
    
    def your_method(self, arg: Type) -> ReturnType:
        """Method with clear docstring"""
        # Implementation
        return result
```

### Error Handling
```python
try:
    risky_operation()
except SpecificException as e:
    logger.error(f"Specific error occurred: {e}")
    # Handle gracefully
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    # Log and re-raise if needed
    raise
```

### Logging
```python
import logging

logger = logging.getLogger(__name__)

# Use appropriate log levels
logger.debug("Detailed debug information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error occurred")
logger.critical("Critical error")
```

## 🚀 Release Process

### Version Numbers
- **Major** (x.0.0): Breaking changes
- **Minor** (0.x.0): New features, backward compatible
- **Patch** (0.0.x): Bug fixes

### Creating a Release
1. Update version in `__init__.py`
2. Update `CHANGELOG.md`
3. Create git tag: `git tag v1.2.3`
4. Push tag: `git push origin v1.2.3`
5. Create GitHub release with notes

## 🏆 Recognition

Contributors will be:
- Added to `CONTRIBUTORS.md`
- Mentioned in release notes
- Credited in documentation

## 📞 Getting Help

- **Discord**: [Join our community](#)
- **Email**: support@goldtradingbot.com
- **Issues**: Use GitHub Issues for bugs/features

## 📄 Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Follow professional standards

Thank you for contributing! 🙏

---

*This project follows the [Contributor Covenant](https://www.contributor-covenant.org/) code of conduct.*