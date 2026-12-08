# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability in ForensicWave, please report it responsibly:

1. **Do not** create a public GitHub issue for the vulnerability.
2. Email the details to **security@agiprogrammerch.dev** (or open a private GitHub Security Advisory).
3. Include:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

We will acknowledge receipt within 48 hours and provide a timeline for remediation.

## Security Considerations

### Data Handling
- **Audio files** are processed locally; no audio data leaves your machine unless you enable NVIDIA AI analysis.
- **Transcripts** are sent to NVIDIA NIM only when AI analysis is explicitly enabled and an API key is configured.
- **Reports** are saved locally to your configured output directory.

### Network Communication
- Google Speech-to-Text uses the free web endpoint (no API key required).
- NVIDIA NIM uses HTTPS to `integrate.api.nvidia.com/v1` when enabled.
- No telemetry, analytics, or background network calls.

### Configuration Security
- The `config.json` file stores your NVIDIA API key in plaintext.
- **Recommendation:** Restrict file permissions: `chmod 600 config.json`
- Never commit `config.json` with a real API key to version control.

### Dependencies
- All dependencies are pinned to minimum versions in `requirements.txt`.
- Run `pip audit` periodically to check for known vulnerabilities.

### Forensic Integrity
- This tool is designed for **authorized forensic analysis only**.
- Results are automated assessments — **always verify with a qualified forensic analyst** before using as evidence.
- The tool does not guarantee accuracy; false positives/negatives are possible.

## Disclosure Timeline

1. **Day 0:** Vulnerability reported privately
2. **Day 1-2:** Acknowledgment and initial assessment
3. **Day 7:** Preliminary fix or mitigation available
4. **Day 30:** Coordinated public disclosure (if fixed)
5. **Extended:** If fix requires more time, we negotiate in good faith

## Contact

- **Security Email:** security@agiprogrammerch.dev
- **GitHub:** [agiprogrammerch](https://github.com/agiprogrammerch)