# ForensicWave v1.0

**Audio Forensic Analyzer** — A standalone CLI and GUI tool for forensic audio analysis using Google Speech-to-Text, multilingual crime keyword detection, context scoring, and optional NVIDIA Nemotron AI assessment.

---

## Features

- **Audio DSP Analysis** — Signal quality, SNR, spectral characteristics, anomaly detection, background event classification
- **Speech-to-Text** — Google Speech Recognition (free web endpoint) with Sphinx offline fallback
- **Multilingual Keyword Detection** — English, Hindi, Gujarati crime keyword databases with severity classification
- **Context Scoring** — Planning, temporal, location, and threat indicators for forensic significance
- **AI Assessment** — Optional NVIDIA NIM (Nemotron) integration for expert forensic analysis
- **Reports** — Professional PDF and DOCX reports with full evidence chain
- **CLI & GUI** — Interactive menu, command-line flags, and PyQt6 desktop application

---

## Quick Start

### Installation

```bash
# System dependencies (Ubuntu/Debian)
sudo apt-get update && sudo apt-get install -y \
    python3 python3-pip python3-venv \
    libsndfile1 ffmpeg portaudio19-dev

# Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configuration

On first run, `config.json` is created with defaults. Edit it to add your NVIDIA API key:

```json
{
  "nvidia": {
    "enabled": true,
    "api_key": "your-nvapi-key-here",
    "base_url": "https://integrate.api.nvidia.com/v1",
    "model": "nvidia/nemotron-3-super-120b-a12b"
  },
  "report": {
    "output_dir": "reports"
  }
}
```

Get a free API key from [NVIDIA NGC](https://integrate.api.nvidia.com/).

---

## Usage

### CLI (Command Line)

```bash
# Interactive menu
python3 forensicwave.py

# Analyze single file
python3 forensicwave.py -f audio.wav

# Force language, skip AI
python3 forensicwave.py -f audio.wav -l hindi --no-ai

# List past reports
python3 forensicwave.py --list

# Test NVIDIA connectivity
python3 forensicwave.py --test-ai

# Show version
python3 forensicwave.py -v
```

**CLI Options:**
| Flag | Description |
|------|-------------|
| `-f, --file` | Audio file to analyze |
| `-l, --language` | Language: `auto`, `english`, `hindi`, `gujarati` |
| `--no-ai` | Skip NVIDIA AI analysis |
| `--no-report` | Skip PDF/DOCX generation |
| `-o, --output` | Override report output directory |
| `--pdf-only` / `--docx-only` | Generate single format |
| `-i, --interactive` | Launch interactive menu |
| `--list` | List past reports |
| `--test-ai` | Test NVIDIA NIM connectivity |

### GUI (Desktop)

```bash
python3 forensicwave_gui.py
```

The GUI provides a dark-themed interface with file picker, real-time progress, tabbed results, and one-click report generation.

---

## Project Structure

```
ForensicWave/
├── forensicwave.py          # CLI entry point
├── forensicwave_gui.py      # PyQt6 GUI entry point
├── config.json              # Configuration (auto-generated)
├── requirements.txt         # Python dependencies
├── core/
│   ├── __init__.py
│   ├── utils.py             # Shared utilities (ANSI, formatters)
│   ├── audio_engine.py      # DSP, anomalies, background events
│   ├── speech_engine.py     # Google STT + Sphinx fallback
│   ├── keyword_engine.py    # Multilingual crime keywords
│   ├── context_engine.py    # Planning/temporal/location/threat scoring
│   ├── ai_engine.py         # NVIDIA NIM integration
│   └── report_engine.py     # PDF/DOCX report generation
└── reports/                 # Generated reports (default)
```

---

## Developer

- **Name:** Arush Shakya
- **GitHub:** [agiprogrammerch](https://github.com/agiprogrammerch)
- **Instagram:** [@agi_programmer](https://instagram.com/agi_programmer)

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

## Security

See [SECURITY.md](SECURITY.md) for vulnerability reporting and security considerations.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

---

## Code of Conduct

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).