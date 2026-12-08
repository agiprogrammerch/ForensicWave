# Contributing to ForensicWave

Thank you for your interest in contributing! ForensicWave is a forensic audio analysis tool, and we welcome contributions that improve accuracy, usability, and reliability.

## Getting Started

### Development Setup

```bash
# Fork and clone
git clone https://github.com/your-username/ForensicWave.git
cd ForensicWave

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install in development mode
pip install -r requirements.txt
pip install -e .  # if setup.py/pyproject.toml exists

# Run tests
python -m pytest tests/ -v
```

### Code Style

- **Python 3.10+** (type hints encouraged)
- **Black** formatting: `black .`
- **Ruff** linting: `ruff check .`
- **MyPy** type checking: `mypy core/`

Run all checks:
```bash
black . && ruff check . && mypy core/
```

## Contribution Types

### Bug Reports
- Use the GitHub issue template
- Include: OS, Python version, steps to reproduce, expected vs actual behavior
- Attach sample audio (if non-sensitive) or describe audio characteristics

### Feature Requests
- Describe the use case and expected behavior
- Consider forensic validity — will this hold up in analysis?
- Discuss before implementing large features

### Code Contributions

#### Core Engines (`core/`)
- **audio_engine.py** — DSP, anomaly detection, event classification
- **speech_engine.py** — STT backends, language detection
- **keyword_engine.py** — Keyword databases, regex patterns, severity
- **context_engine.py** — Context indicators, scoring algorithms
- **ai_engine.py** — NVIDIA NIM integration, prompt engineering
- **report_engine.py** — PDF/DOCX generation, formatting

**Guidelines:**
- Pure functions where possible; minimize side effects
- Comprehensive docstrings for public methods
- Add unit tests for new detection logic
- Keep dependencies minimal (stdlib + requirements.txt)

#### CLI (`forensicwave.py`)
- Maintain backward compatibility with existing flags
- Follow existing ANSI color conventions (from `core.utils`)
- Keep interactive menu UX consistent

#### GUI (`forensicwave_gui.py`)
- PyQt6 with Fusion style
- Dark theme (DARK_QSS) — maintain color consistency
- Thread all long operations via `QThread`
- Update status bar for user feedback

### Documentation
- Update `README.md` for user-facing changes
- Update docstrings for API changes
- Add examples for new features

## Testing

### Unit Tests
```bash
python -m pytest tests/ -v --cov=core
```

### Integration Tests
```bash
# Test with sample audio files
python forensicwave.py -f tests/samples/sample.wav --no-ai
```

### Manual Testing Checklist
- [ ] CLI interactive menu works
- [ ] CLI single-file analysis works
- [ ] All language options (auto, english, hindi, gujarati)
- [ ] AI analysis (with valid NVIDIA key)
- [ ] PDF report generation
- [ ] DOCX report generation
- [ ] GUI file picker, analysis, tabs, report button
- [ ] Config persistence (settings survive restart)

## Pull Request Process

1. **Branch:** `feature/short-description` or `fix/short-description`
2. **Commits:** Atomic, descriptive messages (`fix: handle empty transcript in keyword engine`)
3. **PR Description:** Link issue, describe changes, include test results
4. **Review:** At least one maintainer approval required
5. **CI:** All checks must pass (lint, type, tests)

## Forensic Validity Guidelines

This tool produces **automated assessments** for **authorized investigators**. Contributions must:

- **Never** claim certainty — use "indicates", "suggests", "detected"
- **Always** cite evidence (timestamps, keywords, confidence scores)
- **Clearly** separate DSP facts from AI interpretations
- **Document** limitations in code comments and report output

## Adding Keywords / Languages

### New Keywords
1. Add to `KEYWORDS` dict in `keyword_engine.py` under appropriate language/category
2. Assign severity in `SEVERITY` dict (CRITICAL/HIGH/MEDIUM/LOW)
3. Test with `KeywordEngine().detect("test text", "language")`

### New Languages
1. Add language code to `LANGUAGE_CODES` in `speech_engine.py`
2. Add keyword categories in `keyword_engine.py`
3. Add context patterns in `context_engine.py`
4. Update `supported_languages` in config default
5. Add tests

## Dependency Updates

- Only update `requirements.txt` minimum versions
- Test thoroughly — audio libraries (librosa, pydub) can have breaking changes
- Document any behavioral changes in PR

## Code of Conduct

All contributors must follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## License

By contributing, you agree that your contributions will be licensed under the MIT License (see [LICENSE](LICENSE)).