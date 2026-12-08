#!/usr/bin/env python3
"""
ForensicWave — GUI Audio Forensic Analyzer (PyQt6)
Standalone use.
"""

import os
import sys
import logging
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QTextEdit, QProgressBar,
    QTabWidget, QGroupBox, QComboBox, QCheckBox, QMessageBox,
    QStatusBar, QSplitter, QFrame,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QPalette

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from core.audio_engine import AudioEngine
from core.speech_engine import SpeechEngine
from core.keyword_engine import KeywordEngine
from core.context_engine import ContextEngine
from core.ai_engine import AIEngine
from core.report_engine import ReportEngine

log = logging.getLogger("forensicwave.gui")

CONFIG_PATH = BASE_DIR / "config.json"
DEFAULT_CONFIG = {
    "nvidia": {
        "enabled": True,
        "api_key": "",
        "base_url": "https://integrate.api.nvidia.com/v1",
        "model": "nvidia/nemotron-3-super-120b-a12b",
        "timeout": 90, "max_tokens": 2000, "temperature": 0.3,
    },
    "speech": {"primary_engine": "google", "fallback_engine": "sphinx",
               "default_language": "auto",
               "supported_languages": ["auto", "english", "hindi", "gujarati"]},
    "report": {"output_dir": str(BASE_DIR / "reports"),
               "default_format": "pdf"},
    "audio": {"target_sample_rate": 16000, "max_duration_seconds": 3600},
}


def load_config():
    import json
    if not CONFIG_PATH.exists():
        with open(CONFIG_PATH, "w") as f:
            json.dump(DEFAULT_CONFIG, f, indent=4)
        return DEFAULT_CONFIG
    with open(CONFIG_PATH) as f:
        cfg = json.load(f)
    for section, defaults in DEFAULT_CONFIG.items():
        cfg.setdefault(section, {})
        for k, v in defaults.items():
            cfg[section].setdefault(k, v)
    return cfg


# ═════════════════════════════════════════════════════════════════════════
#  WORKER THREAD
# ═════════════════════════════════════════════════════════════════════════
class AnalysisWorker(QThread):
    progress = pyqtSignal(int, str)
    finished_ok = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, path, language, use_ai, cfg):
        super().__init__()
        self.path = path
        self.language = language
        self.use_ai = use_ai
        self.cfg = cfg

    def run(self):
        try:
            self.progress.emit(5, "Initializing...")
            audio = AudioEngine(target_sr=self.cfg["audio"]["target_sample_rate"])
            self.progress.emit(15, "Analyzing audio...")
            audio_results = audio.analyze(self.path)
            audio_results.pop("_raw_data", None)
            audio_results.pop("_sample_rate", None)

            results = dict(audio_results)

            self.progress.emit(35, "Transcribing speech...")
            speech = SpeechEngine(
                default_language=self.cfg["speech"]["default_language"],
                fallback_engine=self.cfg["speech"]["fallback_engine"],
            )
            transcript = speech.transcribe(self.path, self.language)
            results["transcription"] = transcript

            self.progress.emit(55, "Detecting keywords...")
            kw = KeywordEngine()
            lang = transcript.get("language", "english")
            keywords = kw.detect(transcript.get("text", ""), lang)
            results["keywords"] = keywords
            results["keyword_stats"] = kw.statistics(keywords)

            self.progress.emit(70, "Scoring context...")
            ctx = ContextEngine()
            results["context"] = ctx.analyze(transcript.get("text", ""), lang)

            if self.use_ai:
                self.progress.emit(80, "Querying NVIDIA NIM...")
                ai = AIEngine(self.cfg)
                results["ai"] = ai.analyze(results)
            else:
                results["ai"] = {"available": False, "analysis": "AI skipped",
                                 "model": None, "reasoning": "", "processing_time": 0.0}

            self.progress.emit(100, "Done")
            self.finished_ok.emit(results)
        except Exception as e:
            log.exception("analysis failed")
            self.failed.emit(str(e))


# ═════════════════════════════════════════════════════════════════════════
#  MAIN WINDOW
# ═════════════════════════════════════════════════════════════════════════
DARK_QSS = """
QMainWindow, QWidget { background-color: #0f1019; color: #e4e4f0; }
QTabWidget::pane { border: 1px solid #2a2a3d; }
QTabBar::tab {
    background: #1a1a26; color: #8f8fb0; padding: 8px 18px;
    border: 1px solid #2a2a3d;
}
QTabBar::tab:selected { background: #232342; color: #a78bfa; }
QGroupBox {
    border: 1px solid #2a2a3d; border-radius: 6px;
    margin-top: 8px; padding-top: 12px;
}
QGroupBox::title { color: #a78bfa; left: 12px; padding: 0 6px; }
QPushButton {
    background: #232342; color: #e4e4f0;
    border: 1px solid #3a3a5c; border-radius: 4px;
    padding: 8px 14px; font-weight: 500;
}
QPushButton:hover { background: #2d2d52; border-color: #a78bfa; }
QPushButton:disabled { background: #1a1a26; color: #555; }
QPushButton#primary { background: #7c3aed; border-color: #7c3aed; }
QPushButton#primary:hover { background: #8b5cf6; }
QTextEdit, QComboBox {
    background: #1a1a26; color: #e4e4f0;
    border: 1px solid #2a2a3d; border-radius: 4px; padding: 6px;
}
QComboBox::drop-down { border: none; }
QProgressBar {
    background: #1a1a26; border: 1px solid #2a2a3d; border-radius: 4px;
    text-align: center; color: #e4e4f0;
}
QProgressBar::chunk { background: #7c3aed; border-radius: 3px; }
QLabel#title { font-size: 20px; font-weight: bold; color: #a78bfa; }
QLabel#status { color: #8f8fb0; }
"""


class MainWindow(QMainWindow):
    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg
        self.current_file = None
        self.results = None
        self.worker = None

        self.setWindowTitle("ForensicWave — Audio Forensic Analyzer v1.0")
        self.setGeometry(100, 100, 1200, 800)
        self.setStyleSheet(DARK_QSS)

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)

        # ── Sidebar ──────────────────────────────────────────────────────
        sidebar = QFrame()
        sidebar.setFixedWidth(320)
        sl = QVBoxLayout(sidebar)

        title = QLabel("🌊 ForensicWave")
        title.setObjectName("title")
        sl.addWidget(title)
        subtitle = QLabel("Audio Forensic Analyzer v1.0")
        subtitle.setObjectName("status")
        sl.addWidget(subtitle)
        sl.addSpacing(14)

        # File input
        file_group = QGroupBox("Audio Input")
        fl = QVBoxLayout(file_group)
        self.btn_open = QPushButton("📁 Open Audio File")
        self.btn_open.clicked.connect(self.pick_file)
        fl.addWidget(self.btn_open)
        self.lbl_file = QLabel("No file selected")
        self.lbl_file.setWordWrap(True)
        self.lbl_file.setObjectName("status")
        fl.addWidget(self.lbl_file)
        sl.addWidget(file_group)

        # Options
        opt_group = QGroupBox("Analysis Options")
        ol = QVBoxLayout(opt_group)
        self.cmb_lang = QComboBox()
        self.cmb_lang.addItems(["auto", "english", "hindi", "gujarati"])
        ol.addWidget(QLabel("Language:"))
        ol.addWidget(self.cmb_lang)
        self.chk_ai = QCheckBox("Use NVIDIA AI analysis")
        self.chk_ai.setChecked(cfg["nvidia"]["enabled"])
        ol.addWidget(self.chk_ai)
        sl.addWidget(opt_group)

        # Action
        self.btn_run = QPushButton("🔍 Run Analysis")
        self.btn_run.setObjectName("primary")
        self.btn_run.setEnabled(False)
        self.btn_run.clicked.connect(self.run_analysis)
        sl.addWidget(self.btn_run)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        sl.addWidget(self.progress)
        self.lbl_progress = QLabel("Idle")
        self.lbl_progress.setObjectName("status")
        sl.addWidget(self.lbl_progress)

        sl.addSpacing(10)

        # Report
        rep_group = QGroupBox("Reports")
        rl = QVBoxLayout(rep_group)
        self.btn_report = QPushButton("📄 Generate Report")
        self.btn_report.setEnabled(False)
        self.btn_report.clicked.connect(self.generate_report)
        rl.addWidget(self.btn_report)
        sl.addWidget(rep_group)

        sl.addStretch()
        root.addWidget(sidebar, 1)

        # ── Content area ─────────────────────────────────────────────────
        self.tabs = QTabWidget()
        self.tab_overview = self._make_tab()
        self.tab_audio = self._make_tab()
        self.tab_transcript = self._make_tab()
        self.tab_keywords = self._make_tab()
        self.tab_context = self._make_tab()
        self.tab_ai = self._make_tab()

        self.tabs.addTab(self.tab_overview, "Overview")
        self.tabs.addTab(self.tab_audio, "Audio")
        self.tabs.addTab(self.tab_transcript, "Transcript")
        self.tabs.addTab(self.tab_keywords, "Keywords")
        self.tabs.addTab(self.tab_context, "Context")
        self.tabs.addTab(self.tab_ai, "AI Analysis")
        root.addWidget(self.tabs, 4)

        # ── Status bar ───────────────────────────────────────────────────
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Ready")

    @staticmethod
    def _make_tab():
        w = QWidget()
        l = QVBoxLayout(w)
        te = QTextEdit()
        te.setReadOnly(True)
        te.setFont(QFont("Consolas", 10))
        l.addWidget(te)
        return w

    @staticmethod
    def _tab_text(tab: QWidget) -> QTextEdit:
        return tab.findChild(QTextEdit)

    # ── Actions ──────────────────────────────────────────────────────────
    def pick_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Audio File",
            os.path.expanduser("~"),
            "Audio Files (*.wav *.mp3 *.aac *.flac *.ogg *.m4a *.opus);;All Files (*)",
        )
        if not path:
            return
        self.current_file = path
        self.lbl_file.setText(os.path.basename(path))
        self.btn_run.setEnabled(True)
        self.status.showMessage(f"Loaded: {os.path.basename(path)}")

    def run_analysis(self):
        if not self.current_file:
            return
        self.btn_run.setEnabled(False)
        self.btn_report.setEnabled(False)
        self.progress.setValue(0)
        self._clear_tabs()

        language = self.cmb_lang.currentText()
        use_ai = self.chk_ai.isChecked()

        self.worker = AnalysisWorker(self.current_file, language, use_ai, self.cfg)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished_ok.connect(self._on_done)
        self.worker.failed.connect(self._on_fail)
        self.worker.start()

    def _clear_tabs(self):
        for tab in (self.tab_overview, self.tab_audio, self.tab_transcript,
                    self.tab_keywords, self.tab_context, self.tab_ai):
            self._tab_text(tab).clear()

    def _on_progress(self, val, msg):
        self.progress.setValue(val)
        self.lbl_progress.setText(msg)
        self.status.showMessage(msg)

    def _on_done(self, results):
        self.results = results
        self.progress.setValue(100)
        self.lbl_progress.setText("Complete")
        self.btn_run.setEnabled(True)
        self.btn_report.setEnabled(True)
        self.status.showMessage("Analysis complete")
        self._populate_tabs(results)

    def _on_fail(self, reason):
        self.progress.setValue(0)
        self.lbl_progress.setText("Failed")
        self.btn_run.setEnabled(True)
        self.status.showMessage("Analysis failed")
        QMessageBox.critical(self, "Analysis Failed", reason)

    # ── Tab population ───────────────────────────────────────────────────
    def _populate_tabs(self, r):
        meta = r.get("metadata", {})
        noise = r.get("noise", {})
        tx = r.get("transcription", {})
        kws = r.get("keywords", [])
        kstats = r.get("keyword_stats", {})
        ctx = r.get("context", {})
        ai = r.get("ai", {})
        anomalies = r.get("anomalies", [])
        events = r.get("background_events", [])

        # Overview
        overview = []
        overview.append("FORENSICWAVE ANALYSIS v1.0")
        overview.append("=" * 60)
        overview.append("")
        overview.append(f"File         : {meta.get('filename', 'unknown')}")
        overview.append(f"Path         : {meta.get('filepath', 'unknown')}")
        overview.append(f"Duration     : {meta.get('duration', 0):.2f} seconds")
        overview.append(f"Format       : {meta.get('format', '?')} | "
                        f"{meta.get('sample_rate', 0)} Hz | {meta.get('file_size_human', '?')}")
        overview.append(f"Quality      : {r.get('quality', 'unknown')}")
        overview.append("")
        overview.append(f"Language     : {tx.get('language', '?').title()}")
        overview.append(f"STT method   : {tx.get('method', 'none')} "
                        f"(confidence {tx.get('confidence', 0):.2f})")
        overview.append(f"Keywords     : {len(kws)} detected")
        overview.append(f"Context      : {ctx.get('context_level', 'LOW')} "
                        f"(score {ctx.get('context_score', 0):.2f})")
        overview.append(f"Anomalies    : {len(anomalies)}")
        overview.append(f"Events       : {len(events)}")
        overview.append(f"AI analysis  : {'available' if ai.get('available') else 'unavailable'}")
        self._tab_text(self.tab_overview).setPlainText("\n".join(overview))

        # Audio
        audio = []
        audio.append("TECHNICAL AUDIO ANALYSIS")
        audio.append("=" * 60)
        audio.append("")
        audio.append("Signal characteristics:")
        for k, v in [
            ("SNR", f"{noise.get('snr_estimate_db', 0):.2f} dB"),
            ("Noise floor", f"{noise.get('noise_floor_db', 0):.2f} dB"),
            ("Dynamic range", f"{noise.get('dynamic_range_db', 0):.2f} dB"),
            ("Speech ratio", f"{noise.get('speech_ratio', 0):.2%}"),
            ("Spectral centroid", f"{noise.get('avg_spectral_centroid', 0):.0f} Hz"),
            ("Spectral bandwidth", f"{noise.get('avg_spectral_bandwidth', 0):.0f} Hz"),
            ("Zero-crossing rate", f"{noise.get('avg_zero_crossing_rate', 0):.4f}"),
        ]:
            audio.append(f"  {k:<22}: {v}")
        audio.append("")
        audio.append(f"ANOMALIES ({len(anomalies)})")
        audio.append("-" * 60)
        if anomalies:
            for a in anomalies[:30]:
                audio.append(f"  [{a['time']:>7.2f}s] {a['type']:<45} conf {a['confidence']:.2f}")
        else:
            audio.append("  none")
        audio.append("")
        audio.append(f"BACKGROUND EVENTS ({len(events)})")
        audio.append("-" * 60)
        if events:
            for e in events[:30]:
                audio.append(f"  [{e['time']:>7.2f}s] {e['type']:<45} conf {e['confidence']:.2f}")
        else:
            audio.append("  none")
        self._tab_text(self.tab_audio).setPlainText("\n".join(audio))

        # Transcript
        t = tx.get("text") or "(no speech detected)"
        header = (f"Language: {tx.get('language', '?').title()}\n"
                  f"Method:   {tx.get('method', 'none')}\n"
                  f"Confidence: {tx.get('confidence', 0):.2f}\n"
                  f"{'─' * 60}\n\n")
        self._tab_text(self.tab_transcript).setPlainText(header + t)

        # Keywords
        kw_lines = []
        kw_lines.append(f"CRIME KEYWORD ANALYSIS — {len(kws)} detections")
        kw_lines.append("=" * 60)
        if kstats.get("by_severity"):
            kw_lines.append("By severity: " + ", ".join(
                f"{v} {k}" for k, v in kstats["by_severity"].items()))
        if kstats.get("by_category"):
            kw_lines.append("By category: " + ", ".join(
                f"{v} {k}" for k, v in kstats["by_category"].items()))
        kw_lines.append("")
        if kws:
            for k in kws:
                kw_lines.append(f"[{k['severity']:<8}] {k['keyword']:<25} "
                                f"({k['category']})")
                kw_lines.append(f"           context: {k['context']}")
        else:
            kw_lines.append("No crime-related keywords detected.")
        self._tab_text(self.tab_keywords).setPlainText("\n".join(kw_lines))

        # Context
        c_lines = []
        c_lines.append("CONTEXT ANALYSIS")
        c_lines.append("=" * 60)
        c_lines.append(f"Context level: {ctx.get('context_level', 'LOW')}")
        c_lines.append(f"Context score: {ctx.get('context_score', 0):.2f}")
        c_lines.append("")
        for label, key in [
            ("Planning indicators", "planning_indicators"),
            ("Temporal indicators", "temporal_indicators"),
            ("Location indicators", "location_indicators"),
            ("Threat indicators", "threat_indicators"),
        ]:
            items = ctx.get(key, [])
            c_lines.append(f"{label}:")
            if items:
                for it in items:
                    c_lines.append(f"  • {it}")
            else:
                c_lines.append("  —")
            c_lines.append("")
        self._tab_text(self.tab_context).setPlainText("\n".join(c_lines))

        # AI
        if ai.get("available"):
            ai_text = (f"Model: {ai.get('model')}\n"
                       f"Latency: {ai.get('processing_time', 0):.2f}s\n"
                       f"{'─' * 60}\n\n"
                       f"{ai.get('analysis', '')}")
        else:
            ai_text = f"AI analysis unavailable: {ai.get('analysis', 'unknown')}"
        self._tab_text(self.tab_ai).setPlainText(ai_text)

    # ── Report ───────────────────────────────────────────────────────────
    def generate_report(self):
        if not self.results:
            return
        try:
            gen = ReportEngine(self.cfg["report"]["output_dir"])
            pdf = gen.generate_pdf(self.results)
            docx = gen.generate_docx(self.results)
            QMessageBox.information(self, "Reports Generated",
                                    f"PDF:  {pdf}\n\nDOCX: {docx}")
            self.status.showMessage(f"Reports saved to {self.cfg['report']['output_dir']}")
        except Exception as e:
            QMessageBox.critical(self, "Report Failed", str(e))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ForensicWave")
    app.setStyle("Fusion")

    cfg = load_config()
    w = MainWindow(cfg)
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()