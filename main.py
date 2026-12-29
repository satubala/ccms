# -*- coding: utf-8 -*-
"""CCMS Ultimate 5.2.0 — GitHub release updater and itemized fee receipts."""
import os, sys, sqlite3, shutil, urllib.parse, urllib.request, urllib.error, subprocess, html, csv, zipfile, hashlib, secrets, hmac, json, re, traceback, logging, xml.etree.ElementTree as ET
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import date, datetime
import cloud_backup
import google_identity
import persistent_session
from PySide6.QtCore import Qt, QUrl, QTimer, QPropertyAnimation, QEasingCurve, QVariantAnimation, QSize, QPointF, QThread, Signal
from PySide6.QtGui import QFont, QTextDocument, QDesktopServices, QPixmap, QIcon, QPainter, QColor, QPen
from PySide6.QtPrintSupport import QPrinter, QPrintDialog, QPrintPreviewDialog
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout, QStackedWidget, QTableWidget, QTableWidgetItem, QHeaderView,
    QLineEdit, QComboBox, QCompleter, QDialog, QFormLayout, QDoubleSpinBox, QTextEdit, QMessageBox, QFileDialog,
    QDateEdit, QAbstractItemView, QScrollArea, QGraphicsOpacityEffect, QInputDialog, QTextBrowser, QCheckBox
)

APP_NAME = 'Coaching Center Management Software'
APP_SHORT = 'CCMS'
APP_VERSION = '5.2.0'
ASSET_DIR = Path(__file__).resolve().parent / 'assets'
LOGO_PATH = ASSET_DIR / 'ccms_logo.png'
PUBLISHER = 'Satu Kumar Bala'
APP_DIR = Path(os.getenv('APPDATA', str(Path.home()))) / 'CCMS'
APP_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DIR / 'ccms.db'
BACKUP_DIR = APP_DIR / 'backups'
LOG_DIR = APP_DIR / 'logs'
LOG_PATH = LOG_DIR / 'ccms.log'
PHOTO_DIR = APP_DIR / 'student_photos'
RECEIPT_DIR = APP_DIR / 'receipts'
BACKUP_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
PHOTO_DIR.mkdir(parents=True, exist_ok=True)
RECEIPT_DIR.mkdir(parents=True, exist_ok=True)

# Rotating diagnostics stay in the per-user application-data directory.
logger = logging.getLogger('ccms')
logger.setLevel(logging.INFO)
if not logger.handlers:
    _file_handler = RotatingFileHandler(LOG_PATH, maxBytes=2_000_000, backupCount=5, encoding='utf-8')
    _file_handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'))
    logger.addHandler(_file_handler)

MONTH_RE = re.compile(r'^\d{4}-(0[1-9]|1[0-2])$')

SCHEMA = '''
CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY AUTOINCREMENT, student_code TEXT UNIQUE, name TEXT NOT NULL, class_name TEXT DEFAULT '', shift TEXT DEFAULT '', batch TEXT DEFAULT '', roll TEXT DEFAULT '', guardian TEXT DEFAULT '', phone TEXT DEFAULT '', whatsapp TEXT DEFAULT '', monthly_fee REAL NOT NULL DEFAULT 0, address TEXT DEFAULT '', photo_path TEXT DEFAULT '', active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, deleted_at TEXT DEFAULT NULL, deleted_student_code TEXT DEFAULT NULL);
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY AUTOINCREMENT, receipt_no TEXT UNIQUE, student_id INTEGER NOT NULL, fee_type TEXT NOT NULL, fee_month TEXT DEFAULT '', amount REAL NOT NULL, payment_date TEXT NOT NULL, method TEXT DEFAULT 'নগদ', note TEXT DEFAULT '', deleted_at TEXT DEFAULT NULL, FOREIGN KEY(student_id) REFERENCES students(id));
CREATE TABLE IF NOT EXISTS payment_allocations(id INTEGER PRIMARY KEY AUTOINCREMENT,payment_id INTEGER NOT NULL,fee_month TEXT NOT NULL,amount REAL NOT NULL CHECK(amount>0),FOREIGN KEY(payment_id) REFERENCES payments(id) ON DELETE CASCADE,UNIQUE(payment_id,fee_month));
CREATE TABLE IF NOT EXISTS payment_items(id INTEGER PRIMARY KEY AUTOINCREMENT,payment_id INTEGER NOT NULL,fee_type TEXT NOT NULL,fee_month TEXT DEFAULT '',amount REAL NOT NULL CHECK(amount>0),FOREIGN KEY(payment_id) REFERENCES payments(id) ON DELETE CASCADE);
CREATE INDEX IF NOT EXISTS idx_payment_items_payment ON payment_items(payment_id);
CREATE TABLE IF NOT EXISTS attendance(id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER NOT NULL, attendance_date TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'উপস্থিত', note TEXT DEFAULT '', created_at TEXT NOT NULL, UNIQUE(student_id,attendance_date), FOREIGN KEY(student_id) REFERENCES students(id));
CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance(attendance_date);
CREATE INDEX IF NOT EXISTS idx_students_active_deleted ON students(active,deleted_at);
CREATE INDEX IF NOT EXISTS idx_students_name ON students(name);
CREATE INDEX IF NOT EXISTS idx_students_phone ON students(phone);
CREATE INDEX IF NOT EXISTS idx_payments_date_deleted ON payments(payment_date,deleted_at);
CREATE INDEX IF NOT EXISTS idx_payments_student_deleted ON payments(student_id,deleted_at);
CREATE INDEX IF NOT EXISTS idx_payments_month_type ON payments(fee_month,fee_type);
CREATE INDEX IF NOT EXISTS idx_allocations_month ON payment_allocations(fee_month);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
CREATE TABLE IF NOT EXISTS schema_migrations(version TEXT PRIMARY KEY, applied_at TEXT NOT NULL, description TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit_events(id INTEGER PRIMARY KEY AUTOINCREMENT,event_type TEXT NOT NULL,details TEXT DEFAULT '',created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_events(created_at);
'''

THEME_PALETTES = {
    'light': {
        'app_bg': '#eef2f6',
        'surface': '#f8fafc',
        'surface_alt': '#eef2f6',
        'surface_elevated': '#ffffff',
        'border': '#cbd5e1',
        'border_strong': '#94a3b8',
        'grid': '#e2e8f0',
        'text': '#0f172a',
        'text_muted': '#1e293b',
        'text_subtle': '#475569',
        'text_faint': '#64748b',
        'accent': '#0f766e',
        'accent_hover': '#115e59',
        'accent_soft': '#ccfbf1',
        'sidebar_bg': '#ffffff',
        'sidebar_border': '#e2e8f0',
        'sidebar_hover': '#f1f5f9',
        'sidebar_text': '#475569',
        'sidebar_text_active': '#0f766e',
        'sidebar_active_bg': 'rgba(15, 118, 110, 0.12)',
        'sidebar_active_border': 'rgba(15, 118, 110, 0.35)',
        'sidebar_brand': '#0f172a',
        'sidebar_sub': '#64748b',
        'sidebar_logo_bg': '#f0fdfa',
        'sidebar_logo_border': '#99f6e4',
        'sidebar_accent': '#0f766e',
        'sidebar_icon': '#64748b',
        'header_bg': '#e2e8f0',
        'scrollbar': '#94a3b8',
    },
    'dark': {
        'app_bg': '#0b1120',
        'surface': '#111827',
        'surface_alt': '#0f172a',
        'surface_elevated': '#1e293b',
        'border': '#334155',
        'border_strong': '#475569',
        'grid': '#1e293b',
        'text': '#f1f5f9',
        'text_muted': '#e2e8f0',
        'text_subtle': '#94a3b8',
        'text_faint': '#64748b',
        'accent': '#14b8a6',
        'accent_hover': '#0d9488',
        'accent_soft': '#134e4a',
        'sidebar_bg': '#070b14',
        'sidebar_border': '#161f33',
        'sidebar_hover': '#161f33',
        'sidebar_text': '#94a3b8',
        'sidebar_text_active': '#ffffff',
        'sidebar_active_bg': 'rgba(20, 184, 166, 0.16)',
        'sidebar_active_border': 'rgba(45, 212, 191, 0.35)',
        'sidebar_brand': '#f8fafc',
        'sidebar_sub': '#64748b',
        'sidebar_logo_bg': 'rgba(255, 255, 255, 0.06)',
        'sidebar_logo_border': 'rgba(255, 255, 255, 0.12)',
        'sidebar_accent': '#5eead4',
        'sidebar_icon': '#9ca3af',
        'header_bg': '#1e293b',
        'scrollbar': '#475569',
    },
}

NAV_KEYS = [
    'dashboard', 'students', 'payment', 'transactions',
    'dues', 'recycle', 'settings', 'attendance'
]

NAV_LABELS = [
    'ড্যাশবোর্ড', 'শিক্ষার্থী', 'ফি জমা', 'লেনদেন ও রসিদ',
    'বকেয়া', 'রিসাইকেল বিন', 'ব্যাকআপ ও সেটিংস', 'উপস্থিতি'
]

def make_nav_icon(key, color='#64748b', size=18):
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    pen = QPen(QColor(color), 1.8)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)

    if key == 'dashboard':
        p.drawRoundedRect(2, 2, 6, 6, 1.5, 1.5)
        p.drawRoundedRect(10, 2, 6, 6, 1.5, 1.5)
        p.drawRoundedRect(2, 10, 6, 6, 1.5, 1.5)
        p.drawRoundedRect(10, 10, 6, 6, 1.5, 1.5)
    elif key == 'students':
        p.drawEllipse(5, 2.5, 8, 6.5)
        p.drawArc(2.5, 10, 13, 8, 0, 180 * 16)
    elif key == 'payment':
        p.drawRoundedRect(2, 4, 14, 10.5, 2, 2)
        p.drawLine(2, 7.5, 16, 7.5)
        p.drawLine(11.5, 11, 14, 11)
    elif key == 'transactions':
        p.drawRoundedRect(3, 2, 12, 14, 1.5, 1.5)
        p.drawLine(6, 6, 12, 6)
        p.drawLine(6, 9.5, 12, 9.5)
        p.drawLine(6, 13, 10, 13)
    elif key == 'dues':
        p.drawEllipse(2.5, 2.5, 13, 13)
        p.drawLine(9, 5.5, 9, 9.5)
        p.drawLine(9, 9.5, 12, 11)
    elif key == 'recycle':
        p.drawPolygon([
            QPointF(9, 2.5), QPointF(15, 13.5), QPointF(3, 13.5)
        ])
    elif key == 'settings':
        p.drawEllipse(5.5, 5.5, 7, 7)
        for angle in range(0, 360, 60):
            p.save()
            p.translate(9, 9)
            p.rotate(angle)
            p.drawLine(0, -8.2, 0, -6.2)
            p.restore()
    elif key == 'attendance':
        p.drawRoundedRect(2.5, 2.5, 13, 13, 2.5, 2.5)
        p.drawLine(5.8, 9.3, 8.1, 11.6)
        p.drawLine(8.1, 11.6, 12.6, 6.8)
    p.end()
    return QIcon(pix)

def connect():
    c = sqlite3.connect(DB_PATH, timeout=20)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA foreign_keys=ON')
    c.execute('PRAGMA busy_timeout=20000')
    c.execute('PRAGMA synchronous=NORMAL')
    c.execute('PRAGMA temp_store=MEMORY')
    return c

def init_db():
    with connect() as c:
        c.execute('PRAGMA journal_mode=WAL')
        c.executescript(SCHEMA)
        c.execute("INSERT INTO payment_items(payment_id,fee_type,fee_month,amount) "
                  "SELECT p.id,p.fee_type,p.fee_month,p.amount FROM payments p "
                  "WHERE NOT EXISTS (SELECT 1 FROM payment_items i WHERE i.payment_id=p.id)")
        for table in ('students', 'payments'):
            cols = {r['name'] for r in c.execute(f'PRAGMA table_info({table})')}
            if 'deleted_at' not in cols:
                c.execute(f'ALTER TABLE {table} ADD COLUMN deleted_at TEXT DEFAULT NULL')
            if table == 'students' and 'photo_path' not in cols:
                c.execute("ALTER TABLE students ADD COLUMN photo_path TEXT DEFAULT ''")
        student_cols = {r['name'] for r in c.execute('PRAGMA table_info(students)')}
        if 'deleted_student_code' not in student_cols:
            c.execute("ALTER TABLE students ADD COLUMN deleted_student_code TEXT DEFAULT NULL")
        # Separate parent names for clearer student identification; existing guardian data is preserved.
        if 'father_name' not in student_cols:
            c.execute("ALTER TABLE students ADD COLUMN father_name TEXT DEFAULT ''")
        if 'mother_name' not in student_cols:
            c.execute("ALTER TABLE students ADD COLUMN mother_name TEXT DEFAULT ''")
        if 'shift' not in student_cols:
            c.execute("ALTER TABLE students ADD COLUMN shift TEXT DEFAULT ''")
        c.execute("INSERT OR IGNORE INTO schema_migrations(version,applied_at,description) VALUES(?,?,?)",
                  ('5.1.8', datetime.now().isoformat(timespec='seconds'), 'Add student shift, itemized fee records and two-copy receipts; preserve existing data'))
        c.execute("UPDATE students SET deleted_student_code=student_code, student_code=NULL WHERE deleted_at IS NOT NULL AND student_code IS NOT NULL AND deleted_student_code IS NULL")
        c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('center_name',?)", ('আপনার কোচিং সেন্টারের নাম',))
        c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('head_name','')")
        c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('established_year','')")
        c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('center_address','')")
        c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('center_phone','')")
        c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('center_logo_path','')")
        c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('theme_mode','system')")
        # Queue a cloud backup after meaningful data changes. Cloud bookkeeping
        # settings are excluded so backup-status writes cannot trigger an endless loop.
        for table in ('students', 'payments', 'payment_allocations', 'payment_items', 'attendance'):
            for operation in ('INSERT', 'UPDATE', 'DELETE'):
                trigger = f"ccms_cloud_dirty_{table}_{operation.lower()}"
                c.execute(f"""
                    CREATE TRIGGER IF NOT EXISTS {trigger}
                    AFTER {operation} ON {table}
                    BEGIN
                        INSERT INTO settings(key,value) VALUES('cloud_backup_dirty','1')
                        ON CONFLICT(key) DO UPDATE SET value='1';
                        INSERT INTO settings(key,value) VALUES('cloud_backup_dirty_at',datetime('now','localtime'))
                        ON CONFLICT(key) DO UPDATE SET value=excluded.value;
                    END
                """)
        for operation in ('INSERT', 'UPDATE', 'DELETE'):
            trigger = f"ccms_cloud_dirty_settings_{operation.lower()}"
            condition = (
                "NEW.key NOT LIKE 'cloud_backup_%'" if operation == 'INSERT'
                else "OLD.key NOT LIKE 'cloud_backup_%'" if operation == 'DELETE'
                else "NEW.key NOT LIKE 'cloud_backup_%' OR OLD.key NOT LIKE 'cloud_backup_%'"
            )
            c.execute(f"""
                CREATE TRIGGER IF NOT EXISTS {trigger}
                AFTER {operation} ON settings
                WHEN {condition}
                BEGIN
                    INSERT INTO settings(key,value) VALUES('cloud_backup_dirty','1')
                    ON CONFLICT(key) DO UPDATE SET value='1';
                    INSERT INTO settings(key,value) VALUES('cloud_backup_dirty_at',datetime('now','localtime'))
                    ON CONFLICT(key) DO UPDATE SET value=excluded.value;
                END
            """)
        c.execute("INSERT INTO settings(key,value) VALUES('app_version',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (APP_VERSION,))
        c.execute(
            "INSERT OR IGNORE INTO schema_migrations(version,applied_at,description) VALUES(?,?,?)",
            (APP_VERSION, datetime.now().isoformat(timespec='seconds'),
             'CCMS 5.0.0 baseline: migration ledger and system diagnostics')
        )

def detect_system_theme():
    app = QApplication.instance()
    if app is not None:
        hints = app.styleHints()
        color_scheme = getattr(hints, 'colorScheme', None)
        if callable(color_scheme):
            scheme = color_scheme()
            name = getattr(scheme, 'name', '').lower()
            if 'dark' in name:
                return 'dark'
            if 'light' in name:
                return 'light'
        palette = app.palette()
        window_color = palette.color(palette.ColorRole.Window)
        if window_color.lightness() < 128:
            return 'dark'
    return 'light'

def resolve_theme_name(mode):
    if mode in ('light', 'dark'):
        return mode
    return detect_system_theme()

def load_theme_mode():
    try:
        with connect() as c:
            row = c.execute("SELECT value FROM settings WHERE key='theme_mode'").fetchone()
            if row and row['value'] in ('light', 'dark', 'system'):
                return row['value']
    except sqlite3.Error:
        pass
    return 'system'

def build_qss(theme_name):
    p = THEME_PALETTES[theme_name]
    return f'''
        * {{ font-family: "Nirmala UI", "Segoe UI"; font-size: 10pt; }}
        QMainWindow, QWidget#centralwidget {{ background: {p['app_bg']}; color: {p['text']}; }}
        QDialog, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {p['app_bg']}; color: {p['text_muted']}; }}
        QWidget {{ color: {p['text_muted']}; }}
        QLabel#fieldLabel {{ font-weight: 600; color: {p['text_muted']}; background: transparent; }}
        #sidebar {{ background-color: {p['sidebar_bg']}; border-right: 1px solid {p['sidebar_border']}; }}
        #sidebar QWidget {{ background-color: transparent; }}
        #sidebar QLabel#brand {{ background-color: transparent; }}
        QFrame#sidebarDivider {{ background-color: {p['sidebar_border']}; max-height: 1px; min-height: 1px; border: 0; }}
        QLabel#navSection {{ color: {p['sidebar_sub']}; font-size: 7.5pt; font-weight: 700; letter-spacing: 1.2px; padding: 2px 10px 4px 10px; background: transparent; }}
        QLabel#brandLogo {{ background-color: {p['sidebar_logo_bg']}; border: 1px solid {p['sidebar_logo_border']}; border-radius: 12px; padding: 4px; color: {p['sidebar_accent']}; font-size: 15pt; font-weight: 800; }}
        #brand {{ color: {p['sidebar_brand']}; font-size: 16pt; font-weight: 800; letter-spacing: 0.6px; padding: 0; }}
        QPushButton#nav {{ background: transparent; color: {p['sidebar_text']}; text-align: left; border: 1px solid transparent; border-radius: 11px; padding: 9px 12px; min-height: 38px; font-size: 9.8pt; font-weight: 600; }}
        QPushButton#nav:hover {{ background: {p['sidebar_hover']}; color: {p['sidebar_brand']}; }}
        QPushButton#nav:checked {{ background-color: {p['sidebar_active_bg']}; color: {p['sidebar_text_active']}; border: 1px solid {p['sidebar_active_border']}; }}
        QPushButton#nav:!checked {{ background-color: transparent; color: {p['sidebar_text']}; }}
        QPushButton {{ background: {p['surface']}; color: {p['text_muted']}; border: 1px solid {p['border']}; border-radius: 9px; padding: 6px 12px; min-height: 34px; font-weight: 700; }}
        QPushButton:hover {{ background: {p['surface_elevated']}; border-color: {p['border_strong']}; }}
        QPushButton:pressed {{ background: {p['border']}; }}
        QPushButton#primary {{ background: {p['accent']}; color: #ffffff; border: 1px solid {p['accent']}; min-height: 34px; }}
        QPushButton#primary:hover {{ background: {p['accent_hover']}; border-color: {p['accent_hover']}; }}
        QPushButton#themeToggle, QPushButton#winBtn {{ background: {p['surface']}; color: {p['text']}; border: 1px solid {p['border']}; border-radius: 9px; padding: 6px 12px; min-height: 30px; font-weight: 700; }}
        QPushButton#themeToggle:hover, QPushButton#winBtn:hover {{ border-color: {p['accent']}; }}
        QPushButton#winBtn {{ padding: 4px 0; min-width: 34px; max-width: 34px; }}
        QPushButton#logoutBtn {{ padding: 4px 12px; min-width: 76px; max-width: 88px; }}
        QPushButton#winClose:hover {{ background: #dc2626; color: #ffffff; border-color: #dc2626; }}
        #date {{ color: {p['text_muted']}; background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 9px; padding: 7px 13px; font-weight: 600; }}
        QStackedWidget#content {{ background: transparent; border: 0; }}
        QTableWidget {{ min-height: 170px; }}
        QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox {{ min-height: 26px; }}
        QLabel#pageHeading {{ background: transparent; color: {p['text']}; font-size: 20pt; font-weight: 800; padding: 0 0 2px 0; }}
        QLabel#pageSubheading {{ background: transparent; color: {p['text_subtle']}; font-size: 9.5pt; padding-bottom: 5px; }}
        QFrame#metricCard, QFrame#premiumMetricCard, QFrame#chartPanel {{ background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 15px; }}
        QLabel#metricTitle {{ color: {p['text_subtle']}; font-size: 9.5pt; font-weight: 700; background: transparent; }}
        QLabel#premiumMetricValue {{ color: {p['text']}; font-size: 22pt; font-weight: 800; background: transparent; }}
        QLabel#metricSubtitle {{ color: {p['text_faint']}; font-size: 8.5pt; background: transparent; }}
        QLabel#chartTitle {{ color: {p['text']}; font-size: 11.5pt; font-weight: 800; background: transparent; }}
        QLabel#chartSubtitle {{ color: {p['text_subtle']}; font-size: 8.5pt; background: transparent; }}
        QScrollArea#dashboardScroll, QWidget#dashboardBody {{ background: transparent; }}
        QTableWidget {{ background: {p['surface']}; alternate-background-color: {p['surface_alt']}; border: 1px solid {p['border']}; border-radius: 12px; gridline-color: {p['grid']}; selection-background-color: {p['accent_soft']}; selection-color: {p['text']}; padding: 4px; outline: 0; }}
        QTableWidget::item {{ padding: 8px 7px; border-bottom: 1px solid {p['grid']}; }}
        QTableWidget::item:selected {{ background: {p['accent_soft']}; color: {p['text']}; }}
        QHeaderView::section {{ background: {p['header_bg']}; color: {p['text_muted']}; border: 0; border-bottom: 1px solid {p['border']}; padding: 11px 8px; font-weight: 700; }}
        QLineEdit, QComboBox, QDoubleSpinBox, QDateEdit, QTextEdit {{ background: {p['surface']}; color: {p['text']}; border: 1px solid {p['border']}; border-radius: 9px; padding: 8px 10px; selection-background-color: {p['accent']}; }}
        QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus, QDateEdit:focus, QTextEdit:focus {{ border: 1px solid {p['accent']}; background: {p['surface_elevated']}; }}
        QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{ background: {p['header_bg']}; border: 0; width: 20px; }}
        QAbstractSpinBox::up-button:hover, QAbstractSpinBox::down-button:hover {{ background: {p['border']}; }}
        QComboBox QAbstractItemView {{ background: {p['surface_elevated']}; selection-background-color: {p['accent_soft']}; color: {p['text']}; border: 1px solid {p['border']}; }}
        QDialog QLabel {{ color: {p['text_muted']}; }}
        QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
        QScrollBar::handle:vertical {{ background: {p['scrollbar']}; border-radius: 5px; min-height: 28px; }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    '''

def apply_app_theme(app, mode='system'):
    active = resolve_theme_name(mode)
    app.setProperty('ccms_theme_mode', mode)
    app.setProperty('ccms_active_theme', active)
    app.setStyleSheet(build_qss(active))

def create_verified_backup(destination):
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    source = connect()
    target = None
    try:
        target = sqlite3.connect(destination)
        source.backup(target)
        result = target.execute('PRAGMA quick_check').fetchone()[0]
        if result != 'ok':
            raise sqlite3.DatabaseError(f'Backup integrity check failed: {result}')
    finally:
        if target is not None:
            target.close()
        source.close()
    return destination

def automatic_backup():
    today = date.today().strftime('%Y%m%d')
    destination = BACKUP_DIR / f'CCMS_Auto_{today}.db'
    if not destination.exists():
        create_verified_backup(destination)
        with connect() as c:
            c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)', ('AUTO_BACKUP', destination.name, datetime.now().isoformat(timespec='seconds')))
    backups = sorted(BACKUP_DIR.glob('CCMS_Auto_*.db'), key=lambda x: x.stat().st_mtime, reverse=True)
    for old in backups[14:]:
        try:
            old.unlink()
        except OSError:
            pass

def verify_database_file(path):
    db = sqlite3.connect(f'file:{Path(path).resolve().as_posix()}?mode=ro', uri=True)
    try:
        result = db.execute('PRAGMA quick_check').fetchone()[0]
        if result != 'ok':
            raise sqlite3.DatabaseError(result)
        return result
    finally:
        db.close()

def money(v):
    return f'{float(v or 0):,.0f}'

def amount_in_words_bengali(value):
    ones = ['শূন্য', 'এক', 'দুই', 'তিন', 'চার', 'পাঁচ', 'ছয়', 'সাত', 'আট', 'নয়',
            'দশ', 'এগারো', 'বারো', 'তেরো', 'চৌদ্দ', 'পনেরো', 'ষোলো', 'সতেরো', 'আঠারো', 'উনিশ']
    tens = {2: 'বিশ', 3: 'ত্রিশ', 4: 'চল্লিশ', 5: 'পঞ্চাশ', 6: 'ষাট', 7: 'সত্তর', 8: 'আশি', 9: 'নব্বই'}

    def under_hundred(n):
        if n < 20:
            return ones[n]
        return tens[n // 10] + ((' ' + ones[n % 10]) if n % 10 else '')

    def under_thousand(n):
        if n < 100:
            return under_hundred(n)
        return ones[n // 100] + 'শ' + ((' ' + under_hundred(n % 100)) if n % 100 else '')

    n = max(0, int(round(float(value or 0))))
    if n == 0:
        return 'শূন্য টাকা মাত্র'
    parts = []
    for divisor, label in ((10000000, 'কোটি'), (100000, 'লক্ষ'), (1000, 'হাজার')):
        chunk, n = divmod(n, divisor)
        if chunk:
            parts.append(under_thousand(chunk) + ' ' + label)
    if n:
        parts.append(under_thousand(n))
    return ' '.join(parts) + ' টাকা মাত্র'

def resolve_photo(path):
    if not path:
        return None
    p = Path(path)
    if p.is_absolute() and p.exists():
        return p
    candidate = PHOTO_DIR / p.name
    return candidate if candidate.exists() else None

def info(parent, title, msg):
    QMessageBox.information(parent, title, msg)

def ask(parent, title, msg):
    return QMessageBox.question(parent, title, msg) == QMessageBox.Yes

class AnimatedMetricCard(QFrame):
    def __init__(self, title, value, subtitle, accent='#0f766e', prefix='', suffix='', parent=None):
        super().__init__(parent)
        self.target = float(value or 0)
        self.prefix = prefix
        self.suffix = suffix
        self.setObjectName('premiumMetricCard')
        self.setMinimumHeight(124)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 14, 18, 14)
        lay.setSpacing(4)
        top = QHBoxLayout()
        self.title = QLabel(title)
        self.title.setObjectName('metricTitle')
        dot = QLabel('●')
        dot.setStyleSheet(f'color:{accent};font-size:14pt;background:transparent')
        top.addWidget(self.title)
        top.addStretch()
        top.addWidget(dot)
        lay.addLayout(top)
        self.value_label = QLabel(prefix + '0' + suffix)
        self.value_label.setObjectName('premiumMetricValue')
        lay.addWidget(self.value_label)
        self.sub = QLabel(subtitle)
        self.sub.setObjectName('metricSubtitle')
        lay.addWidget(self.sub)
        lay.addStretch()
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)
        self.effect.setOpacity(0.0)
        self.fade = QPropertyAnimation(self.effect, b'opacity', self)
        self.fade.setDuration(450)
        self.fade.setStartValue(0.0)
        self.fade.setEndValue(1.0)
        self.fade.setEasingCurve(QEasingCurve.OutCubic)
        self.fade.start()
        self.counter = QVariantAnimation(self)
        self.counter.setDuration(750)
        self.counter.setStartValue(0.0)
        self.counter.setEndValue(self.target)
        self.counter.setEasingCurve(QEasingCurve.OutCubic)
        self.counter.valueChanged.connect(self.update_value)
        self.counter.start()

    def update_value(self, v):
        n = float(v)
        shown = f'{n:,.0f}' if abs(n) >= 1 else f'{n:.0f}'
        self.value_label.setText(self.prefix + shown + self.suffix)

class DashboardBarChart(QWidget):
    def __init__(self, labels, values, theme_name='light', parent=None):
        super().__init__(parent)
        self.labels = labels
        self.values = [float(x or 0) for x in values]
        self.theme_name = theme_name if theme_name in THEME_PALETTES else 'light'
        self.setMinimumHeight(210)
        self.setMinimumWidth(240)

    def set_theme(self, theme_name):
        if theme_name in THEME_PALETTES:
            self.theme_name = theme_name
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        pal = THEME_PALETTES[self.theme_name]
        r = self.rect().adjusted(18, 12, -14, -28)
        p.setPen(QPen(QColor(pal['grid']), 1))
        maxv = max(max(self.values or [0]), 1)
        for k in range(4):
            y = r.top() + k * r.height() / 3
            p.drawLine(int(r.left()), int(y), int(r.right()), int(y))
        n = max(1, len(self.values))
        slot = r.width() / n
        bw = min(34, slot * 0.56)
        for i, v in enumerate(self.values):
            h = (r.height() - 12) * v / maxv
            x = r.left() + i * slot + (slot - bw) / 2
            y = r.bottom() - h
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(pal['accent']))
            p.drawRoundedRect(int(x), int(y), int(bw), int(h), 6, 6)
            p.setPen(QColor(pal['text_subtle']))
            p.setFont(QFont('Nirmala UI', 8))
            p.drawText(int(x - slot * 0.18), int(r.bottom() + 18), int(slot * 1.36), 18, Qt.AlignHCenter, str(self.labels[i]))
        p.end()

class DashboardDonutChart(QWidget):
    def __init__(self, labels, values, theme_name='light', parent=None):
        super().__init__(parent)
        self.labels = labels
        self.values = [float(x or 0) for x in values]
        self.theme_name = theme_name if theme_name in THEME_PALETTES else 'light'
        self.setMinimumHeight(210)
        self.setMinimumWidth(260)

    def set_theme(self, theme_name):
        if theme_name in THEME_PALETTES:
            self.theme_name = theme_name
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        pal = THEME_PALETTES[self.theme_name]
        total = sum(self.values)
        colors = ['#0f766e', '#0284c7', '#d97706', '#e11d48', '#64748b']
        size = max(56, min(136, self.height() - 28, max(56, self.width() // 2 - 28)))
        x = 16
        y = max(8, (self.height() - size) // 2)
        rect = self.rect().adjusted(x, y, -(self.width() - x - size), -(self.height() - y - size))
        start = 90 * 16
        if total:
            for i, v in enumerate(self.values):
                span = int(v / total * 360 * 16)
                p.setPen(QPen(QColor(pal['surface']), 2))
                p.setBrush(QColor(colors[i % len(colors)]))
                p.drawPie(rect, start, -span)
                start -= span
        else:
            p.setPen(QPen(QColor(pal['grid']), 12))
            p.drawArc(rect, 0, 360 * 16)
        lx = x + size + 18
        ly = max(24, y + 12)
        for i, (lab, val) in enumerate(zip(self.labels, self.values)):
            row_y = ly + i * 28
            if row_y + 14 > self.height():
                break
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(colors[i % len(colors)]))
            p.drawEllipse(lx, row_y, 9, 9)
            p.setPen(QColor(pal['text_subtle']))
            p.setFont(QFont('Nirmala UI', 8))
            p.drawText(lx + 16, row_y + 9, f'{lab}  ·  {val:,.0f}৳')
        if not total:
            p.setPen(QColor(pal['text_faint']))
            p.drawText(rect, Qt.AlignCenter, 'তথ্য নেই')
        p.end()

class StudentDialog(QDialog):
    def __init__(self, parent, record=None, columns=2):
        super().__init__(parent)
        self.setWindowTitle('শিক্ষার্থী তথ্য')
        cols = max(2, min(3, int(columns)))
        self.resize(780 if cols == 2 else 980, 560)
        self.setMinimumSize(600, 440)
        self.record = record

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        body = QWidget()
        body_lay = QVBoxLayout(body)
        body_lay.setContentsMargins(2, 2, 6, 6)
        body_lay.setSpacing(12)

        photo_row = QHBoxLayout()
        self.photo_path = ''
        self.photo_preview = QLabel('ছবি নেই')
        self.photo_preview.setFixedSize(104, 108)
        self.photo_preview.setAlignment(Qt.AlignCenter)
        self.photo_preview.setObjectName('metricCard')
        photo_btn = QPushButton('ছবি নির্বাচন')
        photo_btn.clicked.connect(self.choose_photo)
        photo_row.addWidget(self.photo_preview)
        photo_row.addWidget(photo_btn)
        photo_row.addStretch()
        body_lay.addLayout(photo_row)

        self.name = QLineEdit()
        self.code = QLineEdit()
        self.cls = QLineEdit()
        self.shift = QLineEdit()
        self.batch = QLineEdit()
        self.roll = QLineEdit()
        self.guardian = QLineEdit()
        self.father_name = QLineEdit()
        self.mother_name = QLineEdit()
        self.phone = QLineEdit()
        self.wa = QLineEdit()
        self.fee = QDoubleSpinBox()
        self.fee.setMaximum(10000000)
        self.fee.setSuffix(' টাকা')
        self.address = QTextEdit()
        self.address.setMaximumHeight(64)

        fields = [
            ('শিক্ষার্থীর নাম *', self.name),
            ('আইডি / কোড', self.code),
            ('শ্রেণি', self.cls),
            ('শিফট', self.shift),
            ('ব্যাচ', self.batch),
            ('রোল', self.roll),
            ('অভিভাবকের নাম', self.guardian),
            ('বাবার নাম', self.father_name),
            ('মায়ের নাম', self.mother_name),
            ('মোবাইল', self.phone),
            ('WhatsApp নম্বর', self.wa),
            ('মাসিক বেতন', self.fee),
        ]

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)
        for idx, (label, widget) in enumerate(fields):
            r, c = divmod(idx, cols)
            cell = QVBoxLayout()
            cell.setSpacing(4)
            lbl = QLabel(label)
            lbl.setObjectName('fieldLabel')
            cell.addWidget(lbl)
            cell.addWidget(widget)
            grid.addLayout(cell, r, c)

        addr_row = (len(fields) + cols - 1) // cols
        addr_box = QVBoxLayout()
        addr_box.setSpacing(4)
        addr_lbl = QLabel('ঠিকানা')
        addr_lbl.setObjectName('fieldLabel')
        addr_box.addWidget(addr_lbl)
        addr_box.addWidget(self.address)
        grid.addLayout(addr_box, addr_row, 0, 1, cols)

        body_lay.addLayout(grid)
        body_lay.addStretch()
        scroll.setWidget(body)
        root.addWidget(scroll, 1)

        if record:
            for w, k in [
                (self.name, 'name'), (self.code, 'student_code'), (self.cls, 'class_name'),
                (self.shift, 'shift'), (self.batch, 'batch'), (self.roll, 'roll'), (self.guardian, 'guardian'),
                (self.father_name, 'father_name'), (self.mother_name, 'mother_name'),
                (self.phone, 'phone'), (self.wa, 'whatsapp'), (self.address, 'address')
            ]:
                if hasattr(w, 'setText'):
                    w.setText(str(record[k] or ''))
                else:
                    w.setPlainText(str(record[k] or ''))
            self.fee.setValue(float(record['monthly_fee'] or 0))
            self.photo_path = record['photo_path'] or ''
            self.show_photo()

        footer = QHBoxLayout()
        footer.addStretch()
        cancel = QPushButton('বাতিল')
        save = QPushButton('সংরক্ষণ করুন')
        save.setObjectName('primary')
        cancel.clicked.connect(self.reject)
        save.clicked.connect(self.accept)
        footer.addWidget(cancel)
        footer.addWidget(save)
        root.addLayout(footer)

    def choose_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, 'শিক্ষার্থীর ছবি নির্বাচন', '', 'Images (*.png *.jpg *.jpeg *.bmp *.webp)')
        if path:
            try:
                ext = Path(path).suffix.lower()
                dest = PHOTO_DIR / f'student_{datetime.now():%Y%m%d%H%M%S%f}{ext}'
                shutil.copy2(path, dest)
                self.photo_path = dest.name
                self.show_photo()
            except Exception as e:
                info(self, 'ছবি লোড ব্যর্থ', str(e))

    def show_photo(self):
        photo = resolve_photo(self.photo_path)
        if photo:
            self.photo_preview.setPixmap(QPixmap(str(photo)).scaled(self.photo_preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.photo_preview.setText('ছবি নেই')

    def values(self):
        return (
            self.code.text().strip() or None, self.name.text().strip(), self.cls.text().strip(),
            self.shift.text().strip(), self.batch.text().strip(), self.roll.text().strip(), self.guardian.text().strip(),
            self.father_name.text().strip(), self.mother_name.text().strip(),
            self.phone.text().strip(), self.wa.text().strip(), self.fee.value(),
            self.address.toPlainText().strip(), self.photo_path
        )

    def accept(self):
        if not self.name.text().strip():
            info(self, 'তথ্য প্রয়োজন', 'শিক্ষার্থীর নাম লিখুন।')
            return
        super().accept()

class PaymentDialog(QDialog):
    FEE_CATEGORIES = ['ভর্তি ফি', 'মাসিক বেতন', 'বকেয়া', 'পরীক্ষার ফি', 'অন্যান্য ফি']

    def __init__(self, parent, students, selected_student=None, month=None, preset_amount=None):
        super().__init__(parent)
        self.setWindowTitle('একাধিক খাতে ফি জমা নিন')
        self.resize(900, 650)
        self.setMinimumSize(780, 600)
        root = QVBoxLayout(self)
        form = QFormLayout()
        self.student = QComboBox()
        self.student.setEditable(True)
        self.student.setInsertPolicy(QComboBox.NoInsert)
        self.student.setMaxVisibleItems(12)
        # Start with an empty selector; do not show a redundant prompt item.
        for st in students:
            display = (
                f"{st['name']} | শ্রেণি: {st['class_name'] or '—'} | শিফট: {st['shift'] or '—'} | "
                f"ব্যাচ: {st['batch'] or '—'} | রোল: {st['roll'] or '—'} | "
                f"পিতা: {st['father_name'] or st['guardian'] or '—'} | মাতা: {st['mother_name'] or '—'} | "
                f"মোবাইল: {st['phone'] or '—'} | ID: {st['student_code'] or st['id']}"
            )
            self.student.addItem(display, st['id'])
        completer = QCompleter(self.student.model(), self.student)
        completer.setCaseSensitivity(Qt.CaseInsensitive)
        completer.setFilterMode(Qt.MatchContains)
        completer.setCompletionMode(QCompleter.PopupCompletion)
        self.student.setCompleter(completer)
        self.student.setCurrentIndex(-1)
        self.student.lineEdit().clear()
        self.student.lineEdit().setPlaceholderText('')
        form.addRow('শিক্ষার্থী', self.student)
        root.addLayout(form)

        root.addWidget(QLabel('যে যে খাতে টাকা নেওয়া হচ্ছে, শুধু সেই খাতের পরিমাণ লিখুন।'))
        self.items_table = QTableWidget(len(self.FEE_CATEGORIES), 3)
        self.items_table.setHorizontalHeaderLabels(['ফি-এর খাত', 'মাস (প্রযোজ্য হলে)', 'পরিমাণ (৳)'])
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.verticalHeader().setDefaultSectionSize(56)
        self.items_table.verticalHeader().setMinimumSectionSize(56)
        self.items_table.setAlternatingRowColors(True)
        self.items_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.items_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.items_table.setWordWrap(False)
        self.items_table.horizontalHeader().setMinimumHeight(46)
        self.items_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.items_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self.items_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self.items_table.setColumnWidth(1, 180)
        self.items_table.setColumnWidth(2, 190)
        self.items_table.setMinimumHeight(330)
        self.month_inputs = {}
        self.amount_inputs = {}
        default_month = month or date.today().strftime('%Y-%m')
        for row, category in enumerate(self.FEE_CATEGORIES):
            self.items_table.setItem(row, 0, QTableWidgetItem(category))
            month_input = QLineEdit(default_month if category == 'মাসিক বেতন' else '')
            month_input.setPlaceholderText('YYYY-MM')
            month_input.setFixedSize(160, 40)
            amount_input = QDoubleSpinBox()
            amount_input.setMaximum(10000000)
            amount_input.setDecimals(0)
            amount_input.setSuffix(' টাকা')
            amount_input.setMinimumWidth(165)
            amount_input.setMaximumWidth(180)
            amount_input.setFixedHeight(40)
            self.items_table.setCellWidget(row, 1, month_input)
            self.items_table.setCellWidget(row, 2, amount_input)
            self.items_table.setRowHeight(row, 56)
            self.month_inputs[category] = month_input
            self.amount_inputs[category] = amount_input
        root.addWidget(self.items_table, 1)

        if selected_student is not None:
            idx = self.student.findData(selected_student)
            if idx >= 0:
                self.student.setCurrentIndex(idx)
            chosen = next((x for x in students if x['id'] == selected_student), None)
            if chosen:
                self.amount_inputs['মাসিক বেতন'].setValue(
                    float(preset_amount if preset_amount is not None else (chosen['monthly_fee'] or 0))
                )
        self.when = QDateEdit()
        self.when.setCalendarPopup(True)
        self.when.setDate(date.today())
        self.method = QComboBox()
        self.method.addItems(['নগদ', 'বিকাশ', 'নগদ (মোবাইল)', 'রকেট', 'ব্যাংক', 'অন্যান্য'])
        self.note = QLineEdit()
        self.note.setPlaceholderText('প্রয়োজনে অতিরিক্ত তথ্য')
        bottom = QFormLayout()
        bottom.addRow('তারিখ', self.when)
        bottom.addRow('পরিশোধ পদ্ধতি', self.method)
        bottom.addRow('নোট', self.note)
        root.addLayout(bottom)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton('বাতিল')
        save = QPushButton('জমা নিশ্চিত')
        save.setObjectName('primary')
        cancel.clicked.connect(self.reject)
        save.clicked.connect(self.accept)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        root.addLayout(buttons)

    def items(self):
        result = []
        for category in self.FEE_CATEGORIES:
            amount = self.amount_inputs[category].value()
            if amount <= 0:
                continue
            fee_month = self.month_inputs[category].text().strip()
            result.append({'fee_type': category, 'fee_month': fee_month, 'amount': amount})
        return result

    def accept(self):
        if not self.student.currentData():
            info(self, 'তথ্য প্রয়োজন', 'একজন শিক্ষার্থী নির্বাচন করুন।')
            return
        items = self.items()
        if not items:
            info(self, 'তথ্য প্রয়োজন', 'কমপক্ষে একটি ফি খাতে টাকার পরিমাণ লিখুন।')
            return
        for item in items:
            if item['fee_month'] and not MONTH_RE.match(item['fee_month']):
                info(self, 'ভুল মাস', f"{item['fee_type']} খাতের মাস YYYY-MM ফরম্যাটে লিখুন।")
                return
            if item['fee_type'] == 'মাসিক বেতন' and not item['fee_month']:
                info(self, 'তথ্য প্রয়োজন', 'মাসিক বেতনের জন্য মাস নির্বাচন করুন।')
                return
        super().accept()

class StudentProfileDialog(QDialog):
    def __init__(self, parent, student):
        super().__init__(parent)
        self.setWindowTitle('শিক্ষার্থীর প্রোফাইল')
        self.resize(760, 650)
        self.setMinimumSize(620, 520)
        root = QVBoxLayout(self)
        head = QHBoxLayout()
        photo = QLabel()
        photo.setFixedSize(132, 150)
        photo.setAlignment(Qt.AlignCenter)
        photo.setObjectName('metricCard')
        image = resolve_photo(student['photo_path'])
        if image:
            pix = QPixmap(str(image))
            if not pix.isNull():
                photo.setPixmap(pix.scaled(photo.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
            else:
                photo.setText('ছবি পাওয়া যায়নি')
        else:
            photo.setText('ছবি নেই')
        head.addWidget(photo)
        info_col = QVBoxLayout()
        name = QLabel(str(student['name'] or '—'))
        name.setObjectName('pageHeading')
        info_col.addWidget(name)
        info_col.addWidget(QLabel(f"শিক্ষার্থী আইডি: {student['student_code'] or student['id']}"))
        info_col.addWidget(QLabel(f"শ্রেণি: {student['class_name'] or '—'}    শিফট: {student['shift'] or '—'}    ব্যাচ: {student['batch'] or '—'}    রোল: {student['roll'] or '—'}"))
        info_col.addWidget(QLabel('অবস্থা: সক্রিয়' if student['active'] else 'অবস্থা: নিষ্ক্রিয়'))
        info_col.addStretch()
        head.addLayout(info_col, 1)
        root.addLayout(head)
        details = QGridLayout()
        details.setHorizontalSpacing(22)
        details.setVerticalSpacing(12)
        fields = [
            ('অভিভাবকের নাম', student['guardian']), ('মোবাইল নম্বর', student['phone']),
            ('WhatsApp', student['whatsapp']), ('মাসিক বেতন', f"৳ {money(student['monthly_fee'])}"),
            ('ঠিকানা', student['address']), ('ভর্তির তারিখ', str(student['created_at'] or '')[:10])
        ]
        for i, (label, value) in enumerate(fields):
            cell = QVBoxLayout()
            l = QLabel(label)
            l.setObjectName('metricSubtitle')
            v = QLabel(str(value or '—'))
            v.setWordWrap(True)
            v.setObjectName('fieldLabel')
            cell.addWidget(l)
            cell.addWidget(v)
            details.addLayout(cell, i // 2, i % 2)
        root.addWidget(QLabel('ব্যক্তিগত তথ্য'))
        root.addLayout(details)
        root.addWidget(QLabel('সাম্প্রতিক ফি জমার ইতিহাস'))
        history = QTableWidget(0, 5)
        history.setHorizontalHeaderLabels(['রসিদ', 'ফি-এর ধরন', 'মাস', 'তারিখ', 'পরিমাণ'])
        history.setEditTriggers(QAbstractItemView.NoEditTriggers)
        history.setSelectionBehavior(QAbstractItemView.SelectRows)
        history.verticalHeader().setVisible(False)
        history.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        with connect() as c:
            payments = c.execute("select receipt_no,fee_type,fee_month,payment_date,amount from payments where student_id=? and deleted_at is null order by id desc limit 10", (student['id'],)).fetchall()
        history.setRowCount(len(payments))
        for row, pay in enumerate(payments):
            for col, key in enumerate(('receipt_no', 'fee_type', 'fee_month', 'payment_date', 'amount')):
                val = f"৳ {money(pay[key])}" if key == 'amount' else str(pay[key] or '—')
                history.setItem(row, col, QTableWidgetItem(val))
        root.addWidget(history, 1)
        close = QPushButton('বন্ধ করুন')
        close.clicked.connect(self.accept)
        close.setObjectName('primary')
        root.addWidget(close, 0, Qt.AlignRight)

class AdminAuthDialog(QDialog):
    """Google-only administrator authentication; no local password fallback."""
    LEGACY_KEYS = (
        'admin_username', 'admin_password_salt', 'admin_password_hash',
        'recovery_key_salt', 'recovery_key_hash',
        'usb_recovery_salt', 'usb_recovery_hash',
    )

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('CCMS — Google Admin Sign-In')
        self.setMinimumWidth(440)
        self.authenticated = False
        layout = QVBoxLayout(self)
        title = QLabel('CCMS Admin')
        title.setAlignment(Qt.AlignCenter)
        title.setObjectName('pageHeading')
        layout.addWidget(title)
        self.message = QLabel('CCMS ব্যবহার করতে আপনার অনুমোদিত Google Account দিয়ে Sign in করুন।')
        self.message.setWordWrap(True)
        layout.addWidget(self.message)
        self.login_btn = QPushButton('Sign in with Google')
        self.login_btn.setObjectName('primary')
        self.login_btn.clicked.connect(self.sign_in_google)
        layout.addWidget(self.login_btn)
        self.cloud_restore_btn = QPushButton('Google Drive থেকে পুরোনো ডেটা Restore')
        self.cloud_restore_btn.clicked.connect(self.restore_from_google_drive)
        layout.addWidget(self.cloud_restore_btn)
        self.cancel_btn = QPushButton('বন্ধ করুন')
        self.cancel_btn.clicked.connect(self.reject)
        layout.addWidget(self.cancel_btn)

    def _settings(self):
        with connect() as c:
            return {r['key']: r['value'] for r in c.execute('SELECT key,value FROM settings')}

    def _has_business_data(self):
        with connect() as c:
            for table in ('students', 'payments', 'attendance'):
                if c.execute(f'SELECT 1 FROM {table} LIMIT 1').fetchone():
                    return True
        return False
    def _verify_legacy_admin_once(self, settings):
        if not settings.get('admin_password_hash'):
            return not self._has_business_data()
        username, ok = QInputDialog.getText(self, 'একবারের Migration যাচাই', 'পুরোনো Admin Username লিখুন:')
        if not ok:
            return False
        password, ok = QInputDialog.getText(self, 'একবারের Migration যাচাই', 'পুরোনো Admin Password লিখুন:', QLineEdit.Password)
        if not ok:
            return False
        valid = (
            username.strip() == settings.get('admin_username')
            and _verify_legacy_password(password, settings.get('admin_password_salt', ''), settings.get('admin_password_hash', ''))
        )
        if not valid:
            info(self, 'Migration ব্যর্থ', 'পুরোনো Admin তথ্য সঠিক নয়। Google Account bind করা হয়নি।')
        return valid

    def sign_in_google(self):
        self.login_btn.setEnabled(False)
        self.cloud_restore_btn.setEnabled(False)
        self.message.setText('Google Sign-In চলছে…')
        try:
            settings = self._settings()
            identity = google_identity.authenticate_google_account()
            bound_sub = settings.get('google_admin_sub', '')
            if bound_sub:
                if not secrets.compare_digest(bound_sub, identity['sub']):
                    raise PermissionError('এই Google Account CCMS Admin হিসেবে অনুমোদিত নয়।')
            else:
                if not self._verify_legacy_admin_once(settings):
                    raise PermissionError('পুরোনো Admin যাচাই হয়নি; কোনো Google Account যুক্ত করা হয়নি।')
                with connect() as c:
                    c.execute('BEGIN IMMEDIATE')
                    current = {r['key']: r['value'] for r in c.execute(
                        "SELECT key,value FROM settings WHERE key IN ('google_admin_sub','admin_password_hash')"
                    )}
                    if current.get('google_admin_sub'):
                        if not secrets.compare_digest(current['google_admin_sub'], identity['sub']):
                            raise PermissionError('অন্য Google Account ইতিমধ্যে Admin হিসেবে যুক্ত হয়েছে।')
                    else:
                        if current.get('admin_password_hash') and not settings.get('admin_password_hash'):
                            raise PermissionError('Admin migration state পরিবর্তিত হয়েছে; আবার চেষ্টা করুন।')
                        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('google_admin_sub',?)", (identity['sub'],))
                        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('google_admin_email',?)", (identity['email'],))
                        for key in self.LEGACY_KEYS:
                            c.execute('DELETE FROM settings WHERE key=?', (key,))
                        c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                                  ('GOOGLE_ADMIN_LINKED', identity['email'], datetime.now().isoformat(timespec='seconds')))
                for legacy_file in ('CCMS_Recovery_Key.txt', 'CCMS_USB_Recovery.json'):
                    try:
                        (APP_DIR / legacy_file).unlink(missing_ok=True)
                    except OSError:
                        logger.warning('Could not remove legacy recovery file: %s', legacy_file)
            with connect() as c:
                c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('google_admin_email',?)", (identity['email'],))
                c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                          ('GOOGLE_ADMIN_LOGIN', identity['email'], datetime.now().isoformat(timespec='seconds')))
            persistent_session.save_session(identity['sub'], identity['email'])
            self.authenticated = True
            self.accept()
        except Exception as exc:
            logger.warning('Google admin sign-in failed: %s', exc)
            info(self, 'Google Sign-In ব্যর্থ', str(exc))
            self.message.setText('অনুমোদিত Google Account দিয়ে আবার চেষ্টা করুন।')
        finally:
            self.login_btn.setEnabled(True)
            self.cloud_restore_btn.setEnabled(True)

    def restore_from_google_drive(self):
        if not ask(self, 'Google Drive Restore', 'এই কম্পিউটারের বর্তমান CCMS database Google Drive backup দিয়ে প্রতিস্থাপিত হবে। Continue করবেন?'):
            return
        archive_path = None
        try:
            email = cloud_backup.connect_google_drive()
            archive_path = cloud_backup.download_latest_backup()
            cloud_backup.restore_backup_archive(archive_path, DB_PATH, PHOTO_DIR, verify_database_file, RECEIPT_DIR)
            init_db()
            info(self, 'Restore সম্পন্ন', f'{email} account থেকে CCMS data Restore হয়েছে। অ্যাপ আবার চালু করে Google Admin Account দিয়ে Sign in করুন।')
            self.reject()
        except Exception as exc:
            info(self, 'Google Drive Restore ব্যর্থ', str(exc))
        finally:
            if archive_path:
                Path(archive_path).unlink(missing_ok=True)

class CloudBackupWorker(QThread):
    completed = Signal(bool, str)

    def run(self):
        try:
            result = cloud_backup.upload_latest_backup(DB_PATH, PHOTO_DIR, RECEIPT_DIR)
            self.completed.emit(True, result.get('modifiedTime', 'Backup uploaded'))
        except Exception as exc:
            self.completed.emit(False, str(exc))



class GitHubReleaseWorker(QThread):
    finished_data = Signal(object)
    failed = Signal(str)

    def __init__(self, mode='check', download_url='', expected_digest='', parent=None):
        super().__init__(parent)
        self.mode = mode
        self.download_url = download_url
        self.expected_digest = expected_digest

    def _save_release_cache(self, cache_path, result):
        """Persist release metadata atomically; cache failures must not block updates."""
        temporary_cache = cache_path.with_suffix('.tmp')
        try:
            temporary_cache.write_text(json.dumps(result, ensure_ascii=False), encoding='utf-8')
            os.replace(temporary_cache, cache_path)
        except OSError:
            try:
                temporary_cache.unlink(missing_ok=True)
            except OSError:
                pass
            logger.warning('Could not save GitHub release cache', exc_info=True)

    def _read_release_cache(self, cache_path):
        try:
            cached = json.loads(cache_path.read_text(encoding='utf-8'))
            if cached.get('mode') == 'check' and cached.get('tag'):
                cached['cached'] = True
                return cached
        except (OSError, ValueError, AttributeError, TypeError):
            pass
        return None

    def _fetch_atom_release(self):
        """Read GitHub's public Releases Atom feed without consuming REST API quota."""
        request = urllib.request.Request(
            'https://github.com/satubala/ccms/releases.atom',
            headers={'User-Agent': 'CCMS-Updater', 'Accept': 'application/atom+xml'},
        )
        with urllib.request.urlopen(request, timeout=15) as response:
            payload = response.read(2 * 1024 * 1024 + 1)
        if len(payload) > 2 * 1024 * 1024:
            raise ValueError('GitHub Release feed অস্বাভাবিক বড়; নিরাপত্তার জন্য পরীক্ষা বন্ধ করা হয়েছে।')
        root = ET.fromstring(payload)
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        entry = root.find('atom:entry', ns)
        if entry is None:
            raise ValueError('GitHub Release feed-এ কোনো প্রকাশিত Release পাওয়া যায়নি।')
        title = (entry.findtext('atom:title', default='', namespaces=ns) or '').strip()
        entry_id = (entry.findtext('atom:id', default='', namespaces=ns) or '').strip()
        link = entry.find('atom:link[@rel="alternate"]', ns)
        html_url = link.get('href', '') if link is not None else ''
        if not html_url.startswith('https://github.com/satubala/ccms/releases/tag/'):
            html_url = 'https://github.com/satubala/ccms/releases'
        candidates = [title, entry_id.rsplit('/', 1)[-1]]
        tag = ''
        for candidate in candidates:
            match = re.search(r'v?(\d+(?:\.\d+){1,3})', candidate)
            if match:
                tag = match.group(1)
                break
        if not tag:
            raise ValueError('GitHub Release feed থেকে ভার্সন নম্বর শনাক্ত করা যায়নি।')
        return {
            'mode': 'check', 'tag': tag, 'name': title or f'CCMS {tag}',
            'body': '', 'url': '', 'digest': '', 'html_url': html_url,
            'cached': False, 'source': 'atom',
        }

    def run(self):
        cache_path = APP_DIR / 'latest_release_cache.json'
        try:
            if self.mode == 'check':
                retry_state_path = APP_DIR / 'github_api_retry.json'
                # After a quota response, avoid hammering the REST endpoint on every
                # application start. Use the public Atom feed during the cooldown.
                try:
                    retry_state = json.loads(retry_state_path.read_text(encoding='utf-8'))
                    retry_after = float(retry_state.get('retry_after', 0))
                except (OSError, ValueError, TypeError, AttributeError):
                    retry_after = 0
                if datetime.now().timestamp() < retry_after:
                    try:
                        result = self._fetch_atom_release()
                        self._save_release_cache(cache_path, result)
                        self.finished_data.emit(result)
                        return
                    except Exception as feed_exc:
                        logger.warning('GitHub Atom feed unavailable during API cooldown: %s', feed_exc)
                        cached = self._read_release_cache(cache_path)
                        if cached:
                            self.finished_data.emit(cached)
                        else:
                            self.failed.emit(
                                'GitHub API সাময়িকভাবে বিরতিতে আছে। বিকল্প Release feed পাওয়া যায়নি। '
                                'কিছুক্ষণ পর আবার চেষ্টা করুন।'
                            )
                        return
                request = urllib.request.Request(
                    'https://api.github.com/repos/satubala/ccms/releases/latest',
                    headers={
                        'Accept': 'application/vnd.github+json',
                        'User-Agent': 'CCMS-Updater',
                        'X-GitHub-Api-Version': '2022-11-28',
                    }
                )
                with urllib.request.urlopen(request, timeout=15) as response:
                    release = json.loads(response.read().decode('utf-8'))
                assets = release.get('assets') or []
                installer = next((a for a in assets if a.get('name') == 'CCMS_Setup.exe'), None)
                result = {
                    'mode': 'check',
                    'tag': str(release.get('tag_name') or '').lstrip('v'),
                    'name': release.get('name') or release.get('tag_name') or 'CCMS Release',
                    'body': release.get('body') or '',
                    'url': installer.get('browser_download_url') if installer else '',
                    'digest': installer.get('digest') if installer else '',
                    'html_url': release.get('html_url') or 'https://github.com/satubala/ccms/releases',
                    'cached': False,
                }
                self._save_release_cache(cache_path, result)
                self.finished_data.emit(result)
                return

            if self.mode == 'download':
                if not self.download_url.startswith('https://github.com/satubala/ccms/releases/download/'):
                    raise ValueError('অনুমোদিত GitHub Release URL নয়।')
                request = urllib.request.Request(self.download_url, headers={'User-Agent': 'CCMS-Updater'})
                target_dir = APP_DIR / 'updates'
                target_dir.mkdir(parents=True, exist_ok=True)
                target = target_dir / 'CCMS_Setup.exe'
                digest = hashlib.sha256()
                with urllib.request.urlopen(request, timeout=60) as response, open(target, 'wb') as output:
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        output.write(chunk)
                        digest.update(chunk)
                actual = digest.hexdigest()
                expected = self.expected_digest.replace('sha256:', '').strip().lower()
                if not expected or len(expected) != 64 or actual.lower() != expected:
                    try:
                        target.unlink()
                    except OSError:
                        pass
                    raise ValueError('GitHub Release asset-এর SHA-256 digest পাওয়া যায়নি বা মেলেনি। নিরাপত্তার জন্য ইনস্টলার চালানো হয়নি।')
                self.finished_data.emit({'mode': 'download', 'path': str(target)})
        except urllib.error.HTTPError as exc:
            if self.mode == 'check' and exc.code in (403, 429):
                # The REST API's anonymous quota can be exhausted. Back off for an
                # hour and use GitHub's public Atom feed during that period.
                try:
                    retry_state_path = APP_DIR / 'github_api_retry.json'
                    retry_state_path.write_text(
                        json.dumps({'retry_after': datetime.now().timestamp() + 3600}),
                        encoding='utf-8',
                    )
                except OSError:
                    logger.warning('Could not save GitHub API retry state', exc_info=True)
                try:
                    result = self._fetch_atom_release()
                    self._save_release_cache(cache_path, result)
                    self.finished_data.emit(result)
                    return
                except Exception as feed_exc:
                    logger.warning('GitHub Atom fallback failed: %s', feed_exc)
                cached = self._read_release_cache(cache_path)
                if cached:
                    self.finished_data.emit(cached)
                    return
                reset = exc.headers.get('X-RateLimit-Reset', '') if exc.headers else ''
                reset_message = ''
                if str(reset).isdigit():
                    reset_time = datetime.fromtimestamp(int(reset)).strftime('%Y-%m-%d %H:%M:%S')
                    reset_message = '\nআবার চেষ্টা করা যাবে: ' + reset_time
                self.failed.emit(
                    'GitHub API-এর অনুরোধসীমা শেষ হয়েছে এবং বিকল্প Release feed-ও পাওয়া যায়নি।\n'
                    'ইন্টারনেট সংযোগ বা GitHub-এর অবস্থা পরীক্ষা করে পরে আবার চেষ্টা করুন।'
                    + reset_message
                )
                return
            self.failed.emit(f'GitHub HTTP Error {exc.code}: {exc.reason}')
        except Exception as exc:
            if self.mode == 'check':
                cached = self._read_release_cache(cache_path)
                if cached:
                    logger.warning('Using cached GitHub release after update check failure: %s', exc)
                    self.finished_data.emit(cached)
                    return
            self.failed.emit(str(exc))

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._force_fullscreen = False
        self._minimizing = False
        self._cloud_backup_worker = None
        self._release_worker = None
        self._latest_release_info = None
        self._cloud_backup_timer = QTimer(self)
        self._cloud_backup_timer.setInterval(15000)
        self._cloud_backup_timer.timeout.connect(self.process_cloud_backup)
        self._cloud_backup_timer.start()
        self.setWindowTitle(f'{APP_SHORT} — Coaching Center')
        self.resize(1280, 820)
        self.setMinimumSize(760, 540)
        self.theme_mode = load_theme_mode()
        if LOGO_PATH.exists():
            self.setWindowIcon(QIcon(str(LOGO_PATH)))
        root = QWidget()
        root.setObjectName('centralwidget')
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        side = QFrame()
        side.setObjectName('sidebar')
        side.setMinimumWidth(72)
        side.setMaximumWidth(272)
        self.sidebar = side
        sv = QVBoxLayout(side)
        sv.setContentsMargins(12, 18, 12, 18)
        sv.setSpacing(4)

        brand_wrap = QWidget()
        brand_row = QHBoxLayout(brand_wrap)
        brand_row.setContentsMargins(4, 4, 4, 8)
        brand_row.setSpacing(10)
        brand_icon = QLabel()
        brand_icon.setObjectName('brandLogo')
        brand_icon.setFixedSize(42, 42)
        brand_icon.setAlignment(Qt.AlignCenter)
        if LOGO_PATH.exists():
            brand_icon.setPixmap(QPixmap(str(LOGO_PATH)).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            brand_icon.setText('✦')
        brand_text_col = QVBoxLayout()
        brand_text_col.setContentsMargins(0, 0, 0, 0)
        brand_text_col.setSpacing(0)
        brand = QLabel('CCMS')
        brand.setObjectName('brand')
        brand_text_col.addWidget(brand)
        brand_row.addWidget(brand_icon)
        brand_row.addLayout(brand_text_col)
        brand_row.addStretch(1)
        self.brand = brand
        self.brand_icon = brand_icon
        self.brand_wrap = brand_wrap
        self.brand_row = brand_row
        sv.addWidget(brand_wrap)

        divider = QFrame()
        divider.setObjectName('sidebarDivider')
        sv.addWidget(divider)
        sv.addSpacing(10)

        self.nav_section = QLabel('MENU')
        self.nav_section.setObjectName('navSection')
        sv.addWidget(self.nav_section)

        self.stack = QStackedWidget()
        self.pages = []
        self.student_search_timer = QTimer(self)
        self.student_search_timer.setSingleShot(True)
        self.student_search_timer.setInterval(220)
        self.student_search_timer.timeout.connect(self.load_students)

        nav_fns = [
            self.dashboard, self.students_page, self.payment_page, self.transactions_page,
            self.dues_page, self.recycle_page, self.settings_page, self.attendance_page
        ]
        self.nav_buttons = []
        for i, (key, txt, fn) in enumerate(zip(NAV_KEYS, NAV_LABELS, nav_fns)):
            b = QPushButton(f'  {txt}')
            b.setObjectName('nav')
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setIconSize(QSize(18, 18))
            b.clicked.connect(lambda checked=False, j=i, f=fn: self.navigate(j, f))
            sv.addWidget(b)
            if i == 0:
                b.setChecked(True)
            self.nav_buttons.append(b)
        sv.addStretch()

        main = QWidget()
        mv = QVBoxLayout(main)
        self.main_layout = mv
        mv.setContentsMargins(24, 18, 24, 20)
        mv.setSpacing(14)
        top = QHBoxLayout()
        top.setSpacing(8)
        top.addStretch()
        self.theme_btn = QPushButton()
        self.theme_btn.setObjectName('themeToggle')
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.clicked.connect(self.toggle_theme_quick)
        top.addWidget(self.theme_btn)
        self.logout_btn = QPushButton('Logout')
        self.logout_btn.setObjectName('logoutBtn')
        self.logout_btn.setToolTip('Google Admin session থেকে Logout')
        self.logout_btn.clicked.connect(self.logout)
        top.addWidget(self.logout_btn)
        self.today = QLabel(date.today().strftime('%d %B %Y'))
        self.today.setObjectName('date')
        top.addWidget(self.today)

        self.min_btn = QPushButton('—')
        self.min_btn.setObjectName('winBtn')
        self.min_btn.setToolTip('Minimize')
        self.min_btn.setCursor(Qt.PointingHandCursor)
        self.min_btn.clicked.connect(self.minimize_app)
        top.addWidget(self.min_btn)

        self.fs_btn = QPushButton('⛶')
        self.fs_btn.setObjectName('winBtn')
        self.fs_btn.setToolTip('Toggle Fullscreen (F11)')
        self.fs_btn.setCursor(Qt.PointingHandCursor)
        self.fs_btn.clicked.connect(self.toggle_fullscreen)
        top.addWidget(self.fs_btn)

        self.close_btn = QPushButton('✕')
        self.close_btn.setObjectName('winClose')
        self.close_btn.setProperty('class', 'winBtn')
        self.close_btn.setObjectName('winBtn')
        self.close_btn.setToolTip('Close')
        self.close_btn.setCursor(Qt.PointingHandCursor)
        self.close_btn.setStyleSheet('QPushButton#winBtn:hover { background: #dc2626; color: #ffffff; border-color: #dc2626; }')
        self.close_btn.clicked.connect(self.close)
        top.addWidget(self.close_btn)

        mv.addLayout(top)
        self.stack.setObjectName('content')
        mv.addWidget(self.stack)
        outer.addWidget(side)
        outer.addWidget(main, 1)

        for _ in range(8):
            page = QWidget()
            self.pages.append(page)
            self.stack.addWidget(page)
        self.dashboard()
        self.set_theme(self.theme_mode, persist=False)
        self.update_responsive()
        QTimer.singleShot(2500, self.maybe_auto_check_updates)

    def logout(self):
        if not ask(self, 'Logout', 'এই কম্পিউটারে সংরক্ষিত Google Admin session মুছে ফেলা হবে। পরেরবার চালু করতে অনলাইনে Google Sign-In করতে হবে। Logout করবেন?'):
            return
        try:
            persistent_session.clear_session()
            with connect() as c:
                c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                          ('GOOGLE_ADMIN_LOGOUT', 'Persistent Google Admin session cleared', datetime.now().isoformat(timespec='seconds')))
            info(self, 'Logout সম্পন্ন', 'আপনি Logout করেছেন। পরেরবার Google Account দিয়ে Sign in করতে হবে।')
            self.close()
        except Exception as exc:
            info(self, 'Logout ব্যর্থ', str(exc))

    def minimize_app(self):
        self._minimizing = True
        self.showMinimized()

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self._force_fullscreen = False
            self.showMaximized()
        else:
            self._force_fullscreen = True
            self.showFullScreen()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_F11:
            self.toggle_fullscreen()
            return
        super().keyPressEvent(event)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == event.Type.WindowStateChange:
            if self.isMinimized():
                self._minimizing = True
                return
            if self._minimizing:
                self._minimizing = False
                if getattr(self, '_force_fullscreen', False) and not self.isFullScreen():
                    QTimer.singleShot(0, self.showFullScreen)
                return
            if getattr(self, '_force_fullscreen', False) and not self.isFullScreen():
                QTimer.singleShot(0, self.showFullScreen)

    def sync_nav_icons(self, active_index=None):
        if active_index is None:
            active_index = self.stack.currentIndex()
        pal = THEME_PALETTES[self.current_active_theme()]
        for i, (b, key) in enumerate(zip(self.nav_buttons, NAV_KEYS)):
            color = pal['sidebar_accent'] if i == active_index else pal['sidebar_icon']
            b.setIcon(make_nav_icon(key, color=color, size=18))

    def current_active_theme(self):
        return resolve_theme_name(getattr(self, 'theme_mode', 'system'))

    def toggle_theme_quick(self):
        next_mode = 'light' if self.current_active_theme() == 'dark' else 'dark'
        self.set_theme(next_mode)

    def set_theme(self, mode, persist=True):
        if mode not in ('light', 'dark', 'system'):
            mode = 'system'
        self.theme_mode = mode
        app = QApplication.instance()
        if app is not None:
            apply_app_theme(app, mode)
        if persist:
            with connect() as c:
                c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('theme_mode',?)", (mode,))
        active = self.current_active_theme()
        self.theme_btn.setText('☀️' if active == 'dark' else '🌙')
        self.theme_btn.setFixedWidth(48)
        self.theme_btn.setToolTip('লাইট মোডে যেতে ক্লিক করুন' if active == 'dark' else 'ডার্ক মোডে যেতে ক্লিক করুন')
        if hasattr(self, 'theme_combo'):
            idx = self.theme_combo.findData(mode)
            if idx >= 0 and self.theme_combo.currentIndex() != idx:
                self.theme_combo.blockSignals(True)
                self.theme_combo.setCurrentIndex(idx)
                self.theme_combo.blockSignals(False)
        self.sync_nav_icons()
        for chart in self.findChildren(DashboardBarChart):
            chart.set_theme(active)
        for chart in self.findChildren(DashboardDonutChart):
            chart.set_theme(active)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_responsive()

    def update_responsive(self):
        if not hasattr(self, 'sidebar'):
            return
        width = self.width()
        compact = width < 1080
        narrow = width < 840
        self.sidebar.setFixedWidth(74 if compact else 258)
        if hasattr(self, 'main_layout'):
            if narrow:
                margins, spacing = (10, 12, 10, 14), 10
            elif compact:
                margins, spacing = (16, 16, 16, 18), 12
            else:
                margins, spacing = (24, 18, 24, 20), 14
            self.main_layout.setContentsMargins(*margins)
            self.main_layout.setSpacing(spacing)
        if hasattr(self, 'brand'):
            self.brand.setVisible(not compact)
            self.brand_row.setContentsMargins(6 if compact else 4, 4, 6 if compact else 4, 8)
            self.brand_row.setAlignment(Qt.AlignHCenter if compact else Qt.AlignLeft)
        if hasattr(self, 'nav_section'):
            self.nav_section.setVisible(not compact)
        if hasattr(self, 'nav_buttons'):
            for b, label in zip(self.nav_buttons, NAV_LABELS):
                b.setText('' if compact else f'  {label}')
                b.setToolTip(label if compact else '')

    def navigate(self, index, fn):
        self.stack.setCurrentIndex(index)
        for i, b in enumerate(self.nav_buttons):
            b.setChecked(i == index)
        self.sync_nav_icons(index)
        fn()

    def page_head(self, page, title, sub=''):
        l = page.layout()
        head = QVBoxLayout()
        h = QLabel(title)
        h.setObjectName('pageHeading')
        head.addWidget(h)
        s = QLabel(sub)
        s.setObjectName('pageSubheading')
        head.addWidget(s)
        l.addLayout(head)

    def table(self, headers):
        t = QTableWidget(0, len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        t.verticalHeader().setVisible(False)
        t.verticalHeader().setDefaultSectionSize(34)
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        t.setAlternatingRowColors(True)
        t.setWordWrap(False)
        t.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)
        t.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        t.setShowGrid(False)
        t.setSortingEnabled(False)
        return t

    def fill_table(self, t, rows, keys):
        t.setRowCount(len(rows))
        for i, r in enumerate(rows):
            for j, k in enumerate(keys):
                t.setItem(i, j, QTableWidgetItem(str(r[k] if r[k] is not None else '')))

    def dashboard(self):
        p = self.pages[0]
        self.reset(p)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setObjectName('dashboardScroll')
        body = QWidget()
        body.setObjectName('dashboardBody')
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 2, 8, 10)
        lay.setSpacing(14)
        with connect() as c:
            center_row = c.execute("SELECT value FROM settings WHERE key='center_name'").fetchone()
        center_title = (center_row['value'] or '').strip() if center_row else ''
        dashboard_title = f'{center_title} — ড্যাশবোর্ড' if center_title else 'ড্যাশবোর্ড'
        self.page_head(body, dashboard_title, 'আপনার কোচিং সেন্টারের আর্থিক ও শিক্ষার্থী কার্যক্রমের এক নজরের চিত্র')
        today = date.today()
        month_key = today.strftime('%Y-%m')
        with connect() as c:
            active = c.execute('select count(*) from students where deleted_at is null and active=1').fetchone()[0]
            inactive = c.execute('select count(*) from students where deleted_at is null and active=0').fetchone()[0]
            attendance_today = c.execute("select count(*) from attendance where attendance_date=? and status='উপস্থিত'", (today.isoformat(),)).fetchone()[0]
            total = c.execute('select coalesce(sum(amount),0) from payments where deleted_at is null').fetchone()[0]
            today_total = c.execute('select coalesce(sum(amount),0) from payments where deleted_at is null and payment_date=?', (today.isoformat(),)).fetchone()[0]
            recent = c.execute('select p.receipt_no,s.name,p.fee_type,p.amount,p.payment_date from payments p join students s on s.id=p.student_id where p.deleted_at is null order by p.id desc limit 6').fetchall()
            types = c.execute("select fee_type,coalesce(sum(amount),0) total from payments where deleted_at is null and substr(payment_date,1,7)=? group by fee_type order by total desc", (month_key,)).fetchall()
            month_keys = []
            for offset in range(5, -1, -1):
                yy, mm = today.year, today.month - offset
                while mm <= 0:
                    mm += 12
                    yy -= 1
                month_keys.append((f'{yy:04d}-{mm:02d}', f'{mm:02d}/{str(yy)[2:]}'))
            first_month = month_keys[0][0]
            trend_rows = c.execute(
                "select substr(payment_date,1,7) month_key,coalesce(sum(amount),0) total "
                "from payments where deleted_at is null and payment_date>=? "
                "group by substr(payment_date,1,7)", (first_month + '-01',)
            ).fetchall()
            trend_map = {r['month_key']: r['total'] for r in trend_rows}
            monthly = [(label, trend_map.get(key, 0)) for key, label in month_keys]
            due_rows = c.execute(
                "select s.id,s.monthly_fee,coalesce((select sum(a.amount) from payment_allocations a join payments p on p.id=a.payment_id where p.student_id=s.id and p.deleted_at is null and a.fee_month=?),0) + coalesce((select sum(p.amount) from payments p where p.student_id=s.id and p.deleted_at is null and p.fee_type='মাসিক বেতন' and (p.fee_month=? or (p.fee_month='' and substr(p.payment_date,1,7)=?)) and not exists (select 1 from payment_allocations a where a.payment_id=p.id)),0) paid "
                "from students s where s.active=1 and s.deleted_at is null and s.monthly_fee>0", (month_key, month_key, month_key)
            ).fetchall()
            due_total = sum(max(0, float(r['monthly_fee'] or 0) - float(r['paid'] or 0)) for r in due_rows)
        cards = QGridLayout()
        cards.setSpacing(12)
        metrics = [
            ('সক্রিয় শিক্ষার্থী', active, 'বর্তমানে নিবন্ধিত', '#0f766e', '', ''),
            ('সর্বমোট আদায়', total, 'সকল সম্পন্ন লেনদেন', '#0284c7', '৳ ', ''),
            ('আজকের আদায়', today_total, 'আজকের সংগ্রহ', '#d97706', '৳ ', ''),
            ('চলতি মাসের বকেয়া', due_total, 'মাসিক ফি-এর আনুমানিক বকেয়া', '#e11d48', '৳ ', ''),
            ('আজ উপস্থিত', attendance_today, 'উপস্থিতি রেকর্ড অনুযায়ী', '#475569', '', '')
        ]
        for i, (title, value, sub, color, prefix, suffix) in enumerate(metrics):
            cards.addWidget(AnimatedMetricCard(title, value, sub, color, prefix, suffix), i // 2, i % 2)
        lay.addLayout(cards)
        chartrow = QGridLayout()
        chartrow.setSpacing(12)
        def panel(title, subtitle, widget):
            box = QFrame()
            box.setObjectName('chartPanel')
            v = QVBoxLayout(box)
            v.setContentsMargins(16, 14, 16, 12)
            h = QLabel(title)
            h.setObjectName('chartTitle')
            st = QLabel(subtitle)
            st.setObjectName('chartSubtitle')
            v.addWidget(h)
            v.addWidget(st)
            v.addWidget(widget, 1)
            return box
        active_theme = self.current_active_theme()
        bar = DashboardBarChart([x[0] for x in monthly], [x[1] for x in monthly], theme_name=active_theme)
        donut = DashboardDonutChart([r['fee_type'] for r in types], [r['total'] for r in types], theme_name=active_theme)
        chartrow.addWidget(panel('আয়ের প্রবণতা', 'গত ৬ মাসের ফি আদায়ের তুলনা', bar), 0, 0)
        chartrow.addWidget(panel('ফি-এর ধরন অনুযায়ী আয়', 'চলতি মাসের আদায়ের বিভাজন', donut), 0, 1)
        lay.addLayout(chartrow)
        headrow = QHBoxLayout()
        recent_title = QLabel('সাম্প্রতিক লেনদেন')
        recent_title.setObjectName('chartTitle')
        headrow.addWidget(recent_title)
        headrow.addStretch()
        headrow.addWidget(QLabel(f'নিষ্ক্রিয় শিক্ষার্থী: {inactive} জন'))
        lay.addLayout(headrow)
        t = self.table(['রসিদ নম্বর', 'শিক্ষার্থী', 'ফি-এর ধরন', 'পরিমাণ (৳)', 'তারিখ'])
        self.fill_table(t, recent, ['receipt_no', 'name', 'fee_type', 'amount', 'payment_date'])
        t.setMaximumHeight(250)
        lay.addWidget(t)
        actions = QHBoxLayout()
        for label, fn in [('＋ নতুন শিক্ষার্থী', self.add_student), ('৳ ফি জমা নিন', self.collect_payment), ('⇩ ব্যাকআপ নিন', self.backup_db)]:
            b = QPushButton(label)
            b.setObjectName('primary')
            b.clicked.connect(fn)
            actions.addWidget(b)
        actions.addStretch()
        lay.addLayout(actions)
        scroll.setWidget(body)
        p.layout().addWidget(scroll)

    def reset(self, p):
        old = p.layout()
        if old:
            while old.count():
                it = old.takeAt(0)
                w = it.widget()
                if w:
                    w.deleteLater()
            QWidget().setLayout(old)
        p.setLayout(QVBoxLayout())
        p.layout().setContentsMargins(2, 2, 2, 2)
        p.layout().setSpacing(12)

    def students_page(self):
        p = self.pages[1]
        self.reset(p)
        self.page_head(p, 'শিক্ষার্থী ব্যবস্থাপনা', 'শিক্ষার্থীর তথ্য যোগ, খোঁজ, সম্পাদনা ও সংরক্ষণ')
        bar = QHBoxLayout()
        self.student_search = QLineEdit()
        self.student_search.setPlaceholderText('নাম, আইডি, শ্রেণি, শিফট, ব্যাচ, রোল বা মোবাইল দিয়ে খুঁজুন...')
        self.student_search.textChanged.connect(self.schedule_student_search)
        bar.addWidget(self.student_search, 1)
        for txt, fn, primary in [
            ('＋ নতুন শিক্ষার্থী', self.add_student, True),
            ('▣ প্রোফাইল দেখুন', self.view_student_profile, False),
            ('✎ সম্পাদনা', self.edit_student, False),
            ('♲ মুছে ফেলুন', self.delete_student, False)
        ]:
            b = QPushButton(txt)
            b.setObjectName('primary' if primary else '')
            b.clicked.connect(fn)
            bar.addWidget(b)
        p.layout().addLayout(bar)
        self.stable = self.table(['ডাটাবেস আইডি', 'শিক্ষার্থী কোড', 'নাম', 'শ্রেণি', 'শিফট', 'ব্যাচ', 'রোল', 'বাবার নাম', 'মায়ের নাম', 'মোবাইল', 'মাসিক বেতন'])
        self.stable.setColumnHidden(0, True)
        p.layout().addWidget(self.stable)
        self.stable.cellDoubleClicked.connect(lambda row, col: self.view_student_profile())
        self.stable.setToolTip('প্রোফাইল দেখতে শিক্ষার্থীর সারিতে ডাবল-ক্লিক করুন')
        self.load_students()

    def schedule_student_search(self, *_):
        if hasattr(self, 'student_search_timer'):
            self.student_search_timer.start()
        else:
            self.load_students()

    def load_students(self):
        q = getattr(self, 'student_search', None)
        term = q.text().strip() if q else ''
        with connect() as c:
            rows = c.execute(
                "select * from students where deleted_at is null and active=1 and (name like ? or coalesce(student_code,'') like ? or class_name like ? or phone like ? or coalesce(roll,'') like ? or coalesce(father_name,'') like ? or coalesce(mother_name,'') like ? or coalesce(guardian,'') like ? or coalesce(shift,'') like ? or coalesce(batch,'') like ?) order by class_name COLLATE NOCASE, shift COLLATE NOCASE, batch COLLATE NOCASE, CASE WHEN trim(coalesce(roll,''))<>'' AND trim(roll) NOT GLOB '*[^0-9]*' THEN 0 ELSE 1 END, CAST(NULLIF(trim(roll),'') AS INTEGER), roll COLLATE NOCASE, name COLLATE NOCASE",
                tuple([f'%{term}%'] * 10)
            ).fetchall()
        self.fill_table(self.stable, rows, ['id', 'student_code', 'name', 'class_name', 'shift', 'batch', 'roll', 'father_name', 'mother_name', 'phone', 'monthly_fee'])

    def selected_id(self, t):
        rows = t.selectionModel().selectedRows()
        if not rows:
            return None
        return t.item(rows[0].row(), 0).text()

    def student_dialog_columns(self):
        return 3 if self.width() >= 1220 else 2

    def add_student(self):
        d = StudentDialog(self, columns=self.student_dialog_columns())
        if d.exec():
            vals = d.values()
            try:
                with connect() as c:
                    cur = c.execute(
                        'insert into students(student_code,name,class_name,shift,batch,roll,guardian,father_name,mother_name,phone,whatsapp,monthly_fee,address,photo_path,created_at) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                        (*vals, datetime.now().isoformat(timespec='seconds'))
                    )
                    c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                              ('STUDENT_ADDED', f'শিক্ষার্থী: {vals[1]} (ID: {cur.lastrowid})', datetime.now().isoformat(timespec='seconds')))
                self.load_students()
                self.dashboard()
            except sqlite3.IntegrityError:
                info(self, 'সমস্যা', 'এই শিক্ষার্থী আইডি আগে ব্যবহার করা হয়েছে।')

    def view_student_profile(self):
        sid = self.selected_id(self.stable)
        if not sid:
            info(self, 'নির্বাচন করুন', 'প্রোফাইল দেখতে তালিকা থেকে একজন শিক্ষার্থী নির্বাচন করুন।')
            return
        with connect() as c:
            student = c.execute('select * from students where id=?', (sid,)).fetchone()
        if student:
            StudentProfileDialog(self, student).exec()

    def edit_student(self):
        sid = self.selected_id(self.stable)
        if not sid:
            info(self, 'নির্বাচন করুন', 'সম্পাদনার জন্য একজন শিক্ষার্থী নির্বাচন করুন।')
            return
        with connect() as c:
            r = c.execute('select * from students where id=?', (sid,)).fetchone()
        d = StudentDialog(self, r, columns=self.student_dialog_columns())
        if d.exec():
            try:
                vals = d.values()
                with connect() as c:
                    c.execute(
                        'update students set student_code=?,name=?,class_name=?,shift=?,batch=?,roll=?,guardian=?,father_name=?,mother_name=?,phone=?,whatsapp=?,monthly_fee=?,address=?,photo_path=? where id=?',
                        (*vals, sid)
                    )
                    c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                              ('STUDENT_UPDATED', f'শিক্ষার্থী: {vals[1]} (ID: {sid})', datetime.now().isoformat(timespec='seconds')))
                self.load_students()
            except sqlite3.IntegrityError:
                info(self, 'সমস্যা', 'এই আইডি অন্য শিক্ষার্থীর আছে।')

    def delete_student(self):
        sid = self.selected_id(self.stable)
        if sid and ask(self, 'নিশ্চিত করুন', 'শিক্ষার্থীকে রিসাইকেল বিনে পাঠাবেন?'):
            with connect() as c:
                name = c.execute('select name from students where id=?', (sid,)).fetchone()
                c.execute('update students set deleted_student_code=student_code, student_code=NULL, deleted_at=? where id=?',
                          (datetime.now().isoformat(timespec='seconds'), sid))
                c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                          ('STUDENT_RECYCLED', f'শিক্ষার্থী: {name[0] if name else sid} (ID: {sid})', datetime.now().isoformat(timespec='seconds')))
            self.load_students()

    def payment_page(self):
        p = self.pages[2]
        self.reset(p)
        self.page_head(p, 'ফি সংগ্রহ', 'শিক্ষার্থীর পেমেন্ট গ্রহণ করে রসিদ তৈরি করুন')
        card = QFrame()
        card.setObjectName('metricCard')
        v = QVBoxLayout(card)
        v.setContentsMargins(20, 18, 20, 18)
        v.setSpacing(10)
        v.addWidget(QLabel('নতুন পেমেন্ট'))
        v.addWidget(QLabel('একজন শিক্ষার্থীর জন্য একবারে একাধিক খাতে—ভর্তি ফি, মাসিক বেতন, বকেয়া, পরীক্ষার ফি ও অন্যান্য ফি—জমা নিন।'))
        b = QPushButton('＋ নতুন ফি জমা নিন')
        b.setObjectName('primary')
        b.setMaximumWidth(220)
        b.clicked.connect(self.collect_payment)
        v.addWidget(b, 0, Qt.AlignLeft)
        p.layout().addWidget(card)
        p.layout().addStretch()

    def collect_payment(self, selected_student=None, month=None, preset_amount=None):
        with connect() as c:
            students = c.execute(
                "select * from students where deleted_at is null and active=1 order by class_name COLLATE NOCASE,shift COLLATE NOCASE,batch COLLATE NOCASE,CASE WHEN trim(coalesce(roll,''))<>'' AND trim(roll) NOT GLOB '*[^0-9]*' THEN 0 ELSE 1 END,CAST(NULLIF(trim(roll),'') AS INTEGER),roll COLLATE NOCASE,name COLLATE NOCASE"
            ).fetchall()
        if not students:
            info(self, 'শিক্ষার্থী নেই', 'ফি জমা নেওয়ার আগে শিক্ষার্থী যোগ করুন।')
            return
        d = PaymentDialog(self, students, selected_student, month, preset_amount)
        if d.exec():
            sid = d.student.currentData()
            dt = d.when.date().toString('yyyy-MM-dd')
            items = d.items()
            total = sum(item['amount'] for item in items)
            method = d.method.currentText()
            note = d.note.text().strip()
            kind = items[0]['fee_type'] if len(items) == 1 else 'একাধিক ফি'
            fee_month = items[0]['fee_month'] if len(items) == 1 else ''
            try:
                with connect() as c:
                    seq = c.execute('select coalesce(max(id),0)+1 from payments').fetchone()[0]
                    receipt = f"রসিদ-{dt[:7]}-{seq:04d}"
                    cur = c.execute(
                        'insert into payments(receipt_no,student_id,fee_type,fee_month,amount,payment_date,method,note) values(?,?,?,?,?,?,?,?)',
                        (receipt, sid, kind, fee_month, total, dt, method, note)
                    )
                    payment_id = cur.lastrowid
                    for item in items:
                        c.execute(
                            'insert into payment_items(payment_id,fee_type,fee_month,amount) values(?,?,?,?)',
                            (payment_id, item['fee_type'], item['fee_month'], item['amount'])
                        )
                        if item['fee_type'] in ('মাসিক বেতন', 'বকেয়া') and item['fee_month']:
                            c.execute(
                                'insert into payment_allocations(payment_id,fee_month,amount) values(?,?,?) '
                                'on conflict(payment_id,fee_month) do update set amount=amount+excluded.amount',
                                (payment_id, item['fee_month'], item['amount'])
                            )
                    c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                              ('PAYMENT_RECEIVED', f'{receipt} | {money(total)} টাকা | {len(items)}টি ফি খাত | Student ID: {sid}', datetime.now().isoformat(timespec='seconds')))
            except sqlite3.IntegrityError as e:
                info(self, 'সমস্যা', f'রসিদ তৈরি করা যায়নি: {e}')
                return
            info(self, 'সফল', f'ফি জমা হয়েছে। রসিদ নম্বর: {receipt}')
            self.receipt_by_no(receipt)
            self.dashboard()
            self.transactions_page()

    def transactions_page(self):
        p = self.pages[3]
        self.reset(p)
        self.page_head(p, 'লেনদেন ও রসিদ', 'পেমেন্ট হিস্ট্রি, রসিদ প্রিভিউ, প্রিন্ট এবং WhatsApp শেয়ার')
        bar = QHBoxLayout()
        self.trans_search = QLineEdit()
        self.trans_search.setPlaceholderText('রসিদ / শিক্ষার্থীর নাম দিয়ে খুঁজুন')
        self.trans_search.textChanged.connect(self.load_transactions)
        bar.addWidget(self.trans_search, 1)
        for txt, fn in [
            ('প্রিন্ট প্রিভিউ', self.preview_selected_receipt),
            ('রসিদ প্রিন্ট', self.print_selected_receipt),
            ('WhatsApp', self.whatsapp_selected),
            ('রিসাইকেল বিনে', self.delete_payment)
        ]:
            b = QPushButton(txt)
            b.clicked.connect(fn)
            bar.addWidget(b)
        p.layout().addLayout(bar)
        self.ttable = self.table(['রসিদ', 'শিক্ষার্থী', 'ফি', 'মাস', 'টাকা', 'তারিখ', 'পদ্ধতি'])
        p.layout().addWidget(self.ttable)
        self.ttable.cellDoubleClicked.connect(lambda *_: self.preview_selected_receipt())
        self.load_transactions()

    def load_transactions(self):
        q = getattr(self, 'trans_search', None)
        term = q.text().strip() if q else ''
        with connect() as c:
            rows = c.execute(
                "select p.*,s.name from payments p join students s on s.id=p.student_id where p.deleted_at is null and (p.receipt_no like ? or s.name like ?) order by p.id desc",
                (f'%{term}%', f'%{term}%')
            ).fetchall()
        self.fill_table(self.ttable, rows, ['receipt_no', 'name', 'fee_type', 'fee_month', 'amount', 'payment_date', 'method'])

    def selected_payment(self):
        rid = self.selected_id(self.ttable)
        if not rid:
            return None
        with connect() as c:
            return c.execute(
                'select p.*,s.name,s.phone,s.whatsapp,s.student_code,s.guardian,s.class_name,s.shift,s.batch,s.roll from payments p join students s on s.id=p.student_id where p.receipt_no=? and p.deleted_at is null',
                (rid,)
            ).fetchone()

    def receipt_html(self, r):
        with connect() as c:
            cfg = {x['key']: x['value'] for x in c.execute(
                "select key,value from settings where key in "
                "('center_name','head_name','established_year','center_address','center_phone','center_logo_path')"
            ).fetchall()}
            items = c.execute(
                'select fee_type,fee_month,amount from payment_items where payment_id=? order by id',
                (r['id'],)
            ).fetchall()

        def safe(value, fallback='—'):
            return html.escape(str(value or fallback).strip())

        if not items:
            items = [{'fee_type': r['fee_type'], 'fee_month': r['fee_month'], 'amount': r['amount']}]
        center = safe(cfg.get('center_name'), 'CCMS')
        head = safe(cfg.get('head_name'), '')
        established = safe(cfg.get('established_year'), '')
        address = safe(cfg.get('center_address'), '')
        center_phone = safe(cfg.get('center_phone'), '')
        student = safe(r['name'])
        student_code = safe(r['student_code'])
        class_name = safe(r['class_name'])
        shift = safe(r['shift'])
        batch = safe(r['batch'])
        roll = safe(r['roll'])
        receipt_no = safe(r['receipt_no'])
        payment_date = safe(r['payment_date'])
        method = safe(r['method'])
        phone = safe(r['phone'], '')
        note = safe(r['note'], '')
        total = sum(float(x['amount'] or 0) for x in items)

        logo_html = ''
        logo_path = Path(str(cfg.get('center_logo_path') or '')).expanduser()
        if logo_path.is_file():
            logo_url = html.escape(QUrl.fromLocalFile(str(logo_path.resolve())).toString(), quote=True)
            logo_html = f'<img src="{logo_url}" width="46" height="46" style="object-fit:contain;">'

        identity = []
        if established:
            identity.append(f'<span>প্রতিষ্ঠিত: {established}</span>')
        if address:
            identity.append(f'<span>ঠিকানা: {address}</span>')
        if center_phone:
            identity.append(f'<span>যোগাযোগ: {center_phone}</span>')
        identity_html = ' &nbsp; | &nbsp; '.join(identity)
        item_rows = ''.join(
            '<tr><td>' + safe(item['fee_type']) + '</td><td>' +
            safe(item['fee_month'], '—') + '</td><td class="amount">৳ ' +
            money(item['amount']) + '</td></tr>'
            for item in items
        )
        phone_text = f'মোবাইল: {phone} &nbsp; | &nbsp; ' if phone else ''
        student_line = (
            f'<b>শিক্ষার্থী:</b> {student} &nbsp; <b>ID:</b> {student_code} &nbsp; '
            f'<b>শ্রেণি:</b> {class_name} &nbsp; <b>শিফট:</b> {shift} &nbsp; '
            f'<b>ব্যাচ:</b> {batch} &nbsp; <b>রোল:</b> {roll}'
        )
        head_line = f'{head} — ' if head else ''

        def copy_html(copy_title):
            # Use HTML tables for the header and signatures because Qt's
            # QTextDocument printer does not reliably support CSS flexbox.
            header_logo = (
                f'<td class="logo-cell" width="15%">{logo_html}</td>' if logo_html else '<td class="logo-cell" width="15%"></td>'
            )
            header_spacer = '<td class="logo-spacer" width="15%"></td>'
            return (
                '<section class="copy">'
                '<table class="brandtable" width="100%"><tr>' + header_logo +
                f'<td class="brandcell" width="70%"><div class="brand">{center}</div>'
                f'<div class="identity">{identity_html}</div></td>' +
                header_spacer +
                '</tr></table>'
                f'<div class="copytitle">ফি জমার রসিদ — {copy_title}</div>'
                f'<div class="meta"><b>রসিদ:</b> {receipt_no} &nbsp; <b>তারিখ:</b> {payment_date} &nbsp; <b>পদ্ধতি:</b> {method}</div>'
                f'<div class="student">{student_line}<br>{phone_text}</div>'
                '<table class="fee" width="100%"><thead><tr><th width="46%">ফি-এর খাত</th><th width="27%">মাস</th><th class="amount" width="27%">পরিমাণ</th></tr></thead>'
                f'<tbody>{item_rows}</tbody></table>'
                f'<div class="total">সর্বমোট: ৳ {money(total)}</div>'
                + '<div class="paid-wrap"><div class="paid-seal">PAID</div></div>'
                + f'<div class="words">কথায়: {amount_in_words_bengali(total)}</div>'
                + (f'<div class="note">নোট: {note}</div>' if note else '')
                + '<table class="signrow" width="100%"><tr>'
                + '<td class="signcell">অভিভাবকের স্বাক্ষর</td>'
                + '<td class="signcell">গ্রহণকারীর স্বাক্ষর</td>'
                + '</tr></table>'
                + '</section>'
            )

        return (
            '<html><head><meta charset="utf-8"><meta name="color-scheme" content="light"><style>'
            '@page{size:A4 portrait;margin:8mm;}'
            'html,body{font-family:"Nirmala UI","Arial";color:#172033 !important;background-color:#ffffff !important;'
            'color-scheme:light;font-size:8.5pt;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact;}'
            'body *{color-scheme:light;}'
            'table,thead,tbody,tr,th,td,section,div,span{background-color:transparent;}'
            '.meta{background-color:#f1f5f9 !important;color:#172033 !important;}'
            '.fee th{background-color:#e8f3f2 !important;color:#14545a !important;}'
            '.note{background-color:#f8fafc !important;color:#172033 !important;}'
            '.copy{background-color:#ffffff !important;color:#172033 !important;}'
            '.copy{height:128mm;box-sizing:border-box;border:1px solid #aebbc7;border-radius:7px;'
            'padding:7mm 8mm;margin:0 0 5mm 0;page-break-inside:avoid;overflow:hidden;}'
            '.brandtable{width:100%;table-layout:fixed;border-collapse:collapse;border-bottom:2px solid #0f766e;margin-bottom:4px;}'
            '.logo-cell{width:15%;text-align:left;vertical-align:middle;padding:0 9px 5px 0;}'
            '.logo-spacer{width:15%;vertical-align:middle;padding:0;}'
            '.brandcell{width:70%;text-align:center;vertical-align:middle;padding:0 4px 5px 0;}'
            '.brand{font-size:16pt;font-weight:800;color:#123b46;text-align:center;}'
            '.identity{font-size:7.5pt;color:#475569;margin-top:2px;text-align:center;}'
            '.copytitle{text-align:center;font-size:11pt;font-weight:800;color:#0f766e;margin:7px 0;}'
            '.meta{background:#f1f5f9;padding:6px 8px;border-radius:4px;margin-bottom:7px;}'
            '.student{padding:6px 7px;border:1px solid #dbe3ea;line-height:1.7;margin-bottom:7px;}'
            '.fee{width:100%;border-collapse:collapse;table-layout:fixed;margin-top:5px;}'
            '.fee th,.fee td{border:1px solid #cbd5e1;padding:5px 7px;text-align:left;}'
            '.fee th{background:#e8f3f2;color:#14545a;}'
            '.amount{text-align:right!important;white-space:nowrap;}'
            '.total{text-align:right;font-size:12pt;font-weight:800;color:#0f625d;margin-top:7px;}'
            '.paid-wrap{width:100%;text-align:center;margin:9px 0 4px 0;}'
            '.paid-seal{display:inline-block;width:23mm;height:23mm;line-height:23mm;text-align:center;vertical-align:middle;'
            'border:2px solid #0f766e;border-radius:50%;color:#0f766e;font-size:13pt;font-weight:900;letter-spacing:1.5px;'
            'background-color:#ffffff;}'
            '.words{text-align:right;font-size:8pt;color:#334155;margin-top:2px;}'
            '.note{font-size:8pt;margin-top:5px;padding:5px;background:#f8fafc;}'
            '.signrow{width:100%;border-collapse:separate;border-spacing:18px 0;margin-top:22px;}'
            '.signcell{width:50%;text-align:center;border-top:1px solid #64748b;padding-top:5px;font-size:8pt;vertical-align:top;}'
            '.head{font-size:7pt;font-weight:600;margin-bottom:2px;}'
            '.cutline{border-top:1px dashed #64748b;margin:0 0 5mm 0;text-align:center;color:#64748b;font-size:7pt;}'
            '</style></head><body>'
            + copy_html('শিক্ষার্থী / অভিভাবকের কপি')
            + '<div class="cutline">এখান থেকে কেটে আলাদা করুন</div>'
            + copy_html('অফিস কপি')
            + '</body></html>'
        )

    def save_receipt_pdf(self, r):
        RECEIPT_DIR.mkdir(parents=True, exist_ok=True)
        path = RECEIPT_DIR / f"receipt_{int(r['id'])}.pdf"
        doc = QTextDocument()
        doc.setHtml(self.receipt_html(r))
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(str(path))
        doc.print_(printer)
        if not path.is_file() or path.stat().st_size <= 0:
            raise OSError('PDF রসিদ তৈরি করা যায়নি।')
        return path

    def preview_html(self, html_content, title='প্রিন্ট প্রিভিউ'):
        printer = QPrinter(QPrinter.HighResolution)
        dlg = QPrintPreviewDialog(printer, self)
        dlg.setWindowTitle(title)
        dlg.resize(920, 700)
        # Keep the preview paper and rendered receipt independent of the app theme.
        dlg.setStyleSheet("QPrintPreviewDialog { background: #f0f0f0; color: #202020; }")

        def _paint(target_printer):
            doc = QTextDocument()
            doc.setDefaultFont(QFont("Nirmala UI", 9))
            doc.setHtml(html_content)
            doc.print_(target_printer)

        dlg.paintRequested.connect(_paint)
        dlg.exec()

    def preview_receipt(self, r):
        self.preview_html(self.receipt_html(r), f"রসিদ প্রিভিউ — {r['receipt_no']}")

    def preview_selected_receipt(self):
        r = self.selected_payment()
        if r:
            self.preview_receipt(r)
        else:
            info(self, 'নির্বাচন করুন', 'একটি লেনদেন নির্বাচন করুন।')

    def receipt_by_no(self, no):
        with connect() as c:
            r = c.execute(
                'select p.*,s.name,s.student_code,s.phone,s.whatsapp,s.guardian,s.class_name,s.shift,s.batch,s.roll from payments p join students s on s.id=p.student_id where p.receipt_no=? and p.deleted_at is null',
                (no,)
            ).fetchone()
        if r:
            dlg = QDialog(self)
            dlg.setWindowTitle('রসিদ')
            dlg.resize(720, 600)
            lay = QVBoxLayout(dlg)
            view = QTextBrowser()
            view.setStyleSheet("QTextBrowser { background: #ffffff; color: #172033; selection-background-color: #cbd5e1; }")
            view.setHtml(self.receipt_html(r))
            lay.addWidget(view)
            try:
                pdf_path = self.save_receipt_pdf(r)
                pdf_row = QHBoxLayout()
                pdf_row.addWidget(QLabel(f'PDF সংরক্ষিত: {pdf_path}'), 1)
                open_pdf = QPushButton('PDF খুলুন')
                open_pdf.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(pdf_path))))
                pdf_row.addWidget(open_pdf)
                lay.addLayout(pdf_row)
            except Exception as exc:
                logger.exception('Could not auto-save receipt PDF')
                info(self, 'PDF তৈরি হয়নি', str(exc))
            row = QHBoxLayout()
            pv = QPushButton('প্রিন্ট প্রিভিউ')
            pv.clicked.connect(lambda: self.preview_receipt(r))
            pr = QPushButton('প্রিন্ট')
            pr.clicked.connect(lambda: self.print_receipt(r))
            wa = QPushButton('WhatsApp')
            wa.clicked.connect(lambda: self.send_whatsapp(r))
            row.addWidget(pv)
            row.addWidget(pr)
            row.addWidget(wa)
            lay.addLayout(row)
            dlg.exec()

    def print_receipt(self, r):
        printer = QPrinter(QPrinter.HighResolution)
        dlg = QPrintDialog(printer, self)
        if dlg.exec():
            doc = QTextDocument()
            doc.setHtml(self.receipt_html(r))
            doc.print_(printer)

    def print_selected_receipt(self):
        r = self.selected_payment()
        if r:
            self.print_receipt(r)
        else:
            info(self, 'নির্বাচন করুন', 'একটি লেনদেন নির্বাচন করুন।')

    def send_whatsapp(self, r):
        raw = (r['whatsapp'] or r['phone'] or '').strip()
        phone = ''.join(ch for ch in raw if ch.isdigit())
        if phone.startswith('00880'):
            phone = phone[2:]
        elif phone.startswith('0'):
            phone = '88' + phone
        elif phone.startswith('1') and len(phone) == 10:
            phone = '880' + phone
        with connect() as c:
            cfg = {x['key']: x['value'] for x in c.execute("select key,value from settings where key in ('center_name','head_name')").fetchall()}
            fee_items = c.execute('select fee_type,fee_month,amount from payment_items where payment_id=? order by id', (r['id'],)).fetchall()
        center = cfg.get('center_name') or APP_NAME
        head = cfg.get('head_name') or ''
        if phone and not (phone.startswith('8801') and len(phone) == 13):
            info(self, 'ভুল WhatsApp নম্বর', 'শিক্ষার্থীর ১১ সংখ্যার বাংলাদেশি মোবাইল নম্বর দিন।')
            return
        fee_type = (r['fee_type'] or 'ফি').strip()
        signatory = head.strip() if head.strip() else 'প্রতিষ্ঠান প্রধান'
        msg = (
            f"সম্মানিত অভিভাবক,\n\n"
            f"আপনার সন্তানের {fee_type} সফলভাবে গ্রহণ করা হয়েছে। পেমেন্টের বিবরণ নিচে দেওয়া হলো—\n\n"
            f"*পেমেন্টের বিবরণ*\n"
            f"• রসিদ নম্বর: {r['receipt_no']}\n"
            f"• শিক্ষার্থীর নাম: {r['name']}\n"
            f"• ফি-এর ধরন: {fee_type}\n"
            + (''.join(f"  - {item['fee_type']} ({item['fee_month'] or '—'}): ৳ {money(item['amount'])}\n" for item in fee_items) if fee_items else '')
            + f"• জমাকৃত পরিমাণ: ৳ {money(r['amount'])}\n"
            f"• জমার তারিখ: {r['payment_date']}\n\n"
            f"অনুগ্রহ করে ভবিষ্যৎ প্রয়োজনে রসিদ নম্বরটি সংরক্ষণ করুন। পেমেন্ট-সংক্রান্ত কোনো তথ্যের জন্য প্রতিষ্ঠানের সঙ্গে যোগাযোগ করতে পারেন।\n\n"
            f"আপনার সহযোগিতার জন্য ধন্যবাদ।\n\n"
            f"{signatory}\n"
            f"- {center}"
        )
        query = urllib.parse.urlencode({'text': msg}, quote_via=urllib.parse.quote)
        url = ('https://wa.me/' + phone + '?' + query) if phone else ('https://web.whatsapp.com/send?' + query)
        opened = QDesktopServices.openUrl(QUrl(url))
        if not opened and sys.platform.startswith('win'):
            try:
                os.startfile(url)
                opened = True
            except OSError:
                opened = False
        if opened:
            info(self, 'WhatsApp', 'WhatsApp অথবা আপনার ডিফল্ট ব্রাউজারে চ্যাট খোলার অনুরোধ পাঠানো হয়েছে। বার্তা পাঠাতে WhatsApp-এ Send চাপুন।')
        else:
            info(self, 'WhatsApp খুলছে না', 'Windows-এ ডিফল্ট ব্রাউজার সেট করা আছে কি না দেখুন। প্রয়োজনে https://wa.me খুলে WhatsApp চালু করুন।')

    def whatsapp_selected(self):
        r = self.selected_payment()
        if r:
            self.send_whatsapp(r)
        else:
            info(self, 'নির্বাচন করুন', 'একটি লেনদেন নির্বাচন করুন।')

    def delete_payment(self):
        r = self.selected_payment()
        if r and ask(self, 'নিশ্চিত করুন', 'এই লেনদেন রিসাইকেল বিনে পাঠাবেন?'):
            now = datetime.now().isoformat(timespec='seconds')
            with connect() as c:
                c.execute('update payments set deleted_at=? where receipt_no=?', (now, r['receipt_no']))
                c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                          ('PAYMENT_RECYCLED', f"{r['receipt_no']} | {money(r['amount'])} টাকা", now))
            self.load_transactions()

    def dues_page(self):
        p = self.pages[4]
        self.reset(p)
        self.page_head(p, 'বকেয়া ব্যবস্থাপনা', 'মাসিক বেতনের বকেয়া হিসাব দেখুন এবং এখান থেকেই ফি গ্রহণ করুন')
        month = QLineEdit(date.today().strftime('%Y-%m'))
        month.setPlaceholderText('YYYY-MM')
        b = QPushButton('হিসাব দেখুন')
        pay = QPushButton('নির্বাচিত শিক্ষার্থীর ফি নিন')
        pay.setObjectName('primary')
        bar = QHBoxLayout()
        bar.addWidget(QLabel('মাস'))
        bar.addWidget(month)
        bar.addWidget(b)
        bar.addStretch()
        bar.addWidget(pay)
        p.layout().addLayout(bar)
        t = self.table(['ডাটাবেস আইডি', 'শিক্ষার্থী আইডি', 'শিক্ষার্থী', 'শ্রেণি', 'শিফট', 'ব্যাচ', 'মাসিক বেতন', 'এই মাসে জমা', 'সম্ভাব্য বকেয়া'])
        t.setColumnHidden(0, True)
        p.layout().addWidget(t)
        summary = QLabel('')
        summary.setObjectName('chartSubtitle')
        p.layout().addWidget(summary)

        def load():
            m = month.text().strip()
            if not MONTH_RE.match(m):
                info(self, 'ভুল মাস', 'মাস YYYY-MM ফরম্যাটে লিখুন।')
                return
            with connect() as c:
                ss = c.execute("select * from students where active=1 and deleted_at is null and monthly_fee>0 order by class_name COLLATE NOCASE,shift COLLATE NOCASE,batch COLLATE NOCASE,CASE WHEN trim(coalesce(roll,''))<>'' AND trim(roll) NOT GLOB '*[^0-9]*' THEN 0 ELSE 1 END,CAST(NULLIF(trim(roll),'') AS INTEGER),roll COLLATE NOCASE,name COLLATE NOCASE").fetchall()
                data = []
                for st in ss:
                    paid = c.execute(
                        "select coalesce(sum(a.amount),0) + coalesce((select sum(p2.amount) from payments p2 where p2.student_id=? and p2.deleted_at is null and p2.fee_type='মাসিক বেতন' and p2.fee_month='' and substr(p2.payment_date,1,7)=?),0) from payment_allocations a join payments p on p.id=a.payment_id where p.student_id=? and p.deleted_at is null and a.fee_month=?",
                        (st['id'], m, st['id'], m)
                    ).fetchone()[0]
                    due = max(0, float(st['monthly_fee']) - float(paid))
                    data.append((st['id'], st['student_code'] or st['id'], st['name'], st['class_name'], st['shift'], st['batch'], money(st['monthly_fee']), money(paid), money(due), due))
            t.setRowCount(len(data))
            total_due = 0
            owing = 0
            for i, row in enumerate(data):
                for j, val in enumerate(row[:9]):
                    t.setItem(i, j, QTableWidgetItem(str(val)))
                total_due += row[9]
                if row[9] > 0:
                    owing += 1
            summary.setText(f'{m} মাসের মোট সম্ভাব্য বকেয়া: ৳ {money(total_due)}  •  বকেয়া শিক্ষার্থী: {owing} জন')

        def take_payment():
            rows = t.selectionModel().selectedRows()
            if not rows:
                info(self, 'নির্বাচন করুন', 'ফি নেওয়ার জন্য তালিকা থেকে একজন শিক্ষার্থী নির্বাচন করুন।')
                return
            row = rows[0].row()
            sid = int(t.item(row, 0).text())
            due_text = t.item(row, 8).text().replace(',', '')
            try:
                due_amount = float(due_text)
            except ValueError:
                due_amount = 0
            if due_amount <= 0:
                info(self, 'বকেয়া নেই', 'নির্বাচিত শিক্ষার্থীর এই মাসে কোনো বকেয়া নেই।')
                return
            self.collect_payment(sid, month.text().strip(), due_amount)
            load()

        b.clicked.connect(load)
        pay.clicked.connect(take_payment)
        t.doubleClicked.connect(lambda *_: take_payment())
        load()

    def attendance_page(self):
        p = self.pages[7]
        self.reset(p)
        self.page_head(p, 'উপস্থিতি ব্যবস্থাপনা', 'তারিখ অনুযায়ী উপস্থিতি নিন এবং মাসভিত্তিক রিপোর্ট দেখুন')
        top = QHBoxLayout()
        self.att_date = QDateEdit()
        self.att_date.setCalendarPopup(True)
        self.att_date.setDate(date.today())
        loadb = QPushButton('তালিকা দেখুন')
        saveb = QPushButton('উপস্থিতি সংরক্ষণ')
        saveb.setObjectName('primary')
        top.addWidget(QLabel('তারিখ'))
        top.addWidget(self.att_date)
        top.addWidget(loadb)
        top.addStretch()
        top.addWidget(saveb)
        p.layout().addLayout(top)
        self.att_table = self.table(['ডাটাবেস আইডি', 'শিক্ষার্থী কোড', 'শিক্ষার্থীর নাম', 'শ্রেণি', 'শিফট', 'ব্যাচ', 'উপস্থিতির অবস্থা'])
        self.att_table.setColumnHidden(0, True)
        p.layout().addWidget(self.att_table, 1)
        report_head = QLabel('মাসিক উপস্থিতির সারাংশ')
        report_head.setObjectName('chartTitle')
        p.layout().addWidget(report_head)
        report_row = QHBoxLayout()
        self.att_month = QLineEdit(date.today().strftime('%Y-%m'))
        self.att_month.setPlaceholderText('YYYY-MM')
        reportb = QPushButton('রিপোর্ট দেখুন')
        self.att_summary = QLabel('')
        self.att_summary.setObjectName('chartSubtitle')
        report_row.addWidget(QLabel('মাস'))
        report_row.addWidget(self.att_month)
        report_row.addWidget(reportb)
        report_row.addWidget(self.att_summary, 1)
        p.layout().addLayout(report_row)
        self.att_report = self.table(['শিক্ষার্থী', 'শ্রেণি', 'শিফট', 'ব্যাচ', 'উপস্থিত', 'অনুপস্থিত', 'ছুটি'])
        p.layout().addWidget(self.att_report)

        def load_day():
            day = self.att_date.date().toString('yyyy-MM-dd')
            with connect() as c:
                rows = c.execute(
                    "select s.id,s.student_code,s.name,s.class_name,s.shift,s.batch,a.status from students s left join attendance a on a.student_id=s.id and a.attendance_date=? where s.deleted_at is null and s.active=1 order by s.class_name COLLATE NOCASE,s.shift COLLATE NOCASE,s.batch COLLATE NOCASE,CASE WHEN trim(coalesce(s.roll,''))<>'' AND trim(s.roll) NOT GLOB '*[^0-9]*' THEN 0 ELSE 1 END,CAST(NULLIF(trim(s.roll),'') AS INTEGER),s.roll COLLATE NOCASE,s.name COLLATE NOCASE",
                    (day,)
                ).fetchall()
            self.att_table.setRowCount(len(rows))
            self.att_status_widgets = []
            for i, r in enumerate(rows):
                for j, key in enumerate(('id', 'student_code', 'name', 'class_name', 'shift', 'batch')):
                    self.att_table.setItem(i, j, QTableWidgetItem(str(r[key] or '')))
                combo = QComboBox()
                combo.addItems(['উপস্থিত', 'অনুপস্থিত', 'ছুটি'])
                combo.setCurrentText(r['status'] or 'উপস্থিত')
                self.att_table.setCellWidget(i, 6, combo)
                self.att_status_widgets.append((r['id'], combo))

        def save_day():
            day = self.att_date.date().toString('yyyy-MM-dd')
            now = datetime.now().isoformat(timespec='seconds')
            if not self.att_status_widgets:
                info(self, 'তথ্য নেই', 'প্রথমে শিক্ষার্থীর তালিকা দেখুন।')
                return
            with connect() as c:
                for sid, combo in self.att_status_widgets:
                    c.execute(
                        'insert into attendance(student_id,attendance_date,status,created_at) values(?,?,?,?) on conflict(student_id,attendance_date) do update set status=excluded.status,created_at=excluded.created_at',
                        (sid, day, combo.currentText(), now)
                    )
                c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                          ('ATTENDANCE_SAVED', f'{day} তারিখে {len(self.att_status_widgets)} জনের উপস্থিতি সংরক্ষণ', now))
            info(self, 'সংরক্ষণ সম্পন্ন', f'{day} তারিখের {len(self.att_status_widgets)} জন শিক্ষার্থীর উপস্থিতি সংরক্ষণ হয়েছে।')
            load_report()

        def load_report():
            m = self.att_month.text().strip()
            if not MONTH_RE.match(m):
                info(self, 'ভুল মাস', 'মাস YYYY-MM ফরম্যাটে লিখুন।')
                return
            with connect() as c:
                rows = c.execute(
                    "select s.name,s.class_name,s.shift,s.batch,sum(case when a.status='উপস্থিত' then 1 else 0 end) present,sum(case when a.status='অনুপস্থিত' then 1 else 0 end) absent,sum(case when a.status='ছুটি' then 1 else 0 end) leave_count "
                    "from students s left join attendance a on a.student_id=s.id and substr(a.attendance_date,1,7)=? where s.deleted_at is null and s.active=1 group by s.id order by s.class_name COLLATE NOCASE,s.shift COLLATE NOCASE,s.batch COLLATE NOCASE,CASE WHEN trim(coalesce(s.roll,''))<>'' AND trim(s.roll) NOT GLOB '*[^0-9]*' THEN 0 ELSE 1 END,CAST(NULLIF(trim(s.roll),'') AS INTEGER),s.roll COLLATE NOCASE,s.name COLLATE NOCASE",
                    (m,)
                ).fetchall()
            self.fill_table(self.att_report, rows, ['name', 'class_name', 'shift', 'batch', 'present', 'absent', 'leave_count'])
            totals = [sum(int(r[k] or 0) for r in rows) for k in ('present', 'absent', 'leave_count')]
            self.att_summary.setText(f'উপস্থিত {totals[0]}  •  অনুপস্থিত {totals[1]}  •  ছুটি {totals[2]}')

        loadb.clicked.connect(load_day)
        saveb.clicked.connect(save_day)
        reportb.clicked.connect(load_report)
        self.att_date.dateChanged.connect(lambda *_: load_day())
        load_day()
        load_report()

    def recycle_page(self):
        p = self.pages[5]
        self.reset(p)
        self.page_head(p, 'রিসাইকেল বিন', 'মুছে ফেলা শিক্ষার্থী ও লেনদেন পুনরুদ্ধার করুন')
        tabs = QHBoxLayout()
        self.recycle_type = QComboBox()
        self.recycle_type.addItems(['শিক্ষার্থী', 'লেনদেন'])
        reloadb = QPushButton('তালিকা দেখুন')
        restore = QPushButton('পুনরুদ্ধার')
        permanent = QPushButton('স্থায়ীভাবে মুছুন')
        tabs.addWidget(self.recycle_type)
        tabs.addWidget(reloadb)
        tabs.addWidget(restore)
        tabs.addWidget(permanent)
        tabs.addStretch()
        p.layout().addLayout(tabs)
        self.rtable = self.table(['রেকর্ড আইডি', 'নাম / রসিদ', 'বিবরণ', 'মুছে ফেলার সময়'])
        p.layout().addWidget(self.rtable)

        def load():
            with connect() as c:
                if self.recycle_type.currentIndex() == 0:
                    rows = c.execute('select id,name,class_name,deleted_at from students where deleted_at is not null').fetchall()
                else:
                    rows = c.execute('select id,receipt_no,fee_type,deleted_at from payments where deleted_at is not null').fetchall()
            self.fill_table(self.rtable, rows, ['id', 'name' if self.recycle_type.currentIndex() == 0 else 'receipt_no', 'class_name' if self.recycle_type.currentIndex() == 0 else 'fee_type', 'deleted_at'])

        def restore_fn():
            rid = self.selected_id(self.rtable)
            if not rid:
                return
            table = 'students' if self.recycle_type.currentIndex() == 0 else 'payments'
            try:
                with connect() as c:
                    if table == 'students':
                        c.execute('update students set student_code=deleted_student_code, deleted_student_code=NULL, deleted_at=NULL where id=?', (rid,))
                    else:
                        c.execute('update payments set deleted_at=NULL where id=?', (rid,))
                load()
            except sqlite3.IntegrityError:
                info(self, 'পুনরুদ্ধার সম্ভব নয়', 'এই শিক্ষার্থী আইডি ইতোমধ্যে অন্য একজন সক্রিয় শিক্ষার্থী ব্যবহার করছেন। আগে নতুন শিক্ষার্থীর আইডি পরিবর্তন করুন।')

        def delete_fn():
            rid = self.selected_id(self.rtable)
            if not rid:
                info(self, 'নির্বাচন করুন', 'স্থায়ীভাবে মুছতে রিসাইকেল বিন থেকে একটি রেকর্ড নির্বাচন করুন।')
                return
            is_student = self.recycle_type.currentIndex() == 0
            prompt = 'এই শিক্ষার্থী, তার সব লেনদেন ও উপস্থিতির তথ্য স্থায়ীভাবে মুছে যাবে।' if is_student else 'এই লেনদেন স্থায়ীভাবে মুছে যাবে।'
            if not ask(self, 'স্থায়ীভাবে মুছুন', prompt + ' এটি আর ফেরত আনা যাবে না। চালিয়ে যাবেন?'):
                return
            try:
                with connect() as c:
                    if is_student:
                        photo = c.execute('select photo_path from students where id=?', (rid,)).fetchone()
                        c.execute('delete from payment_allocations where payment_id in (select id from payments where student_id=?)', (rid,))
                        c.execute('delete from payments where student_id=?', (rid,))
                        c.execute('delete from attendance where student_id=?', (rid,))
                        c.execute('delete from students where id=?', (rid,))
                        if photo and photo['photo_path']:
                            photo_file = resolve_photo(photo['photo_path'])
                            if photo_file and photo_file.exists():
                                refs = c.execute('select count(*) from students where photo_path=?', (photo['photo_path'],)).fetchone()[0]
                                if refs == 0:
                                    try:
                                        photo_file.unlink()
                                    except OSError:
                                        pass
                    else:
                        c.execute('delete from payment_allocations where payment_id=?', (rid,))
                        c.execute('delete from payments where id=?', (rid,))
                load()
                info(self, 'মুছে ফেলা হয়েছে', 'নির্বাচিত রেকর্ড স্থায়ীভাবে মুছে ফেলা হয়েছে।')
            except sqlite3.IntegrityError as e:
                info(self, 'মুছে ফেলা যায়নি', 'সম্পর্কিত ডেটা থাকার কারণে রেকর্ডটি মুছে ফেলা যায়নি: ' + str(e))
            except Exception as e:
                info(self, 'সমস্যা', str(e))

        reloadb.clicked.connect(load)
        restore.clicked.connect(restore_fn)
        permanent.clicked.connect(delete_fn)
        self.recycle_type.currentIndexChanged.connect(load)
        load()

    def settings_page(self):
        p = self.pages[6]
        self.reset(p)
        self.page_head(p, 'ব্যাকআপ ও সেটিংস', 'প্রতিষ্ঠানের পরিচিতি, ডেটা এক্সপোর্ট ও নিরাপদ ব্যাকআপ')
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setObjectName('dashboardScroll')
        body = QWidget()
        body.setObjectName('dashboardBody')
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 2, 8, 12)
        lay.setSpacing(14)

        with connect() as c:
            cfg = {r['key']: r['value'] for r in c.execute(
                "select key,value from settings where key in "
                "('center_name','head_name','established_year','center_address','center_phone','center_logo_path')"
            ).fetchall()}
        form_card = QFrame()
        form_card.setObjectName('metricCard')
        form_lay = QVBoxLayout(form_card)
        form_lay.setContentsMargins(16, 14, 16, 14)
        form_lay.setSpacing(10)
        form = QFormLayout()
        edit = QLineEdit(cfg.get('center_name', ''))
        head = QLineEdit(cfg.get('head_name', ''))
        established = QLineEdit(cfg.get('established_year', ''))
        established.setPlaceholderText('যেমন: ২০১৮')
        address = QLineEdit(cfg.get('center_address', ''))
        address.setPlaceholderText('কোচিংয়ের ঠিকানা / এলাকা')
        center_phone = QLineEdit(cfg.get('center_phone', ''))
        center_phone.setPlaceholderText('যোগাযোগের নম্বর')
        logo_path = QLineEdit(cfg.get('center_logo_path', ''))
        logo_path.setReadOnly(True)
        logo_row = QHBoxLayout()
        logo_row.addWidget(logo_path, 1)
        logo_pick = QPushButton('লোগো নির্বাচন')
        logo_pick.clicked.connect(lambda: self.choose_center_logo(logo_path))
        logo_row.addWidget(logo_pick)
        form.addRow('কোচিং/প্রতিষ্ঠানের নাম', edit)
        form.addRow('প্রতিষ্ঠান প্রধানের নাম', head)
        form.addRow('প্রতিষ্ঠার সাল', established)
        form.addRow('কোচিংয়ের ঠিকানা', address)
        form.addRow('যোগাযোগের নম্বর', center_phone)
        form.addRow('কোচিংয়ের লোগো', logo_row)
        update_auto = QCheckBox('অ্যাপ চালুর সময় GitHub Release থেকে আপডেট খুঁজবে')
        with connect() as c:
            update_row = c.execute("SELECT value FROM settings WHERE key='auto_check_updates'").fetchone()
        update_auto.setChecked((update_row['value'] if update_row else '1') == '1')
        update_auto.stateChanged.connect(lambda state: self.save_update_preference(state == Qt.Checked))
        form.addRow('সফটওয়্যার আপডেট', update_auto)
        update_row_box = QHBoxLayout()
        update_button = QPushButton('আপডেট চেক করুন')
        update_button.clicked.connect(self.check_for_updates)
        update_row_box.addWidget(update_button)
        update_row_box.addStretch(1)
        update_status = QLabel(f'বর্তমান ভার্সন: {APP_VERSION}')
        update_status.setObjectName('chartSubtitle')
        update_row_box.addWidget(update_status)
        form.addRow('আপডেট অবস্থা', update_row_box)
        form_lay.addLayout(form)
        save = QPushButton('পরিচিতি সংরক্ষণ')
        save.setObjectName('primary')
        save.setMaximumWidth(200)
        save.clicked.connect(lambda: self.save_identity(edit.text(), head.text(), established.text(), address.text(), center_phone.text(), logo_path.text()))
        form_lay.addWidget(save, 0, Qt.AlignLeft)
        lay.addWidget(form_card)

        io_card = QFrame()
        io_card.setObjectName('metricCard')
        io_lay = QVBoxLayout(io_card)
        io_lay.setContentsMargins(16, 14, 16, 14)
        io_lay.setSpacing(10)
        sec_title = QLabel('ব্যাকআপ ও Export')
        sec_title.setObjectName('chartTitle')
        io_lay.addWidget(sec_title)
        with connect() as c:
            cloud_cfg = {r['key']: r['value'] for r in c.execute(
                "SELECT key,value FROM settings WHERE key IN ('cloud_backup_email','cloud_backup_last_sync','cloud_backup_last_error')"
            )}
        cloud_email = cloud_cfg.get('cloud_backup_email') or 'Not connected'
        cloud_last = cloud_cfg.get('cloud_backup_last_sync') or 'No successful cloud backup yet'
        cloud_error = cloud_cfg.get('cloud_backup_last_error') or ''
        cloud_status = QLabel(f'Google Drive: {cloud_email}\\nLast successful backup: {cloud_last}' + (f'\\nLast error: {cloud_error}' if cloud_error else ''))
        cloud_status.setWordWrap(True)
        cloud_status.setObjectName('chartSubtitle')
        io_lay.addWidget(cloud_status)
        privacy_note = QLabel('নোট: Recovery Key ছাড়া Restore সুবিধার জন্য Drive backup client-side encrypted নয়। Google account ও Drive access নিরাপদ রাখুন এবং 2-Step Verification চালু রাখুন।')
        privacy_note.setWordWrap(True)
        privacy_note.setObjectName('chartSubtitle')
        io_lay.addWidget(privacy_note)
        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(10)
        actions = [
            ('Google Drive Connect', self.connect_google_drive),
            ('Google Drive Backup Now', self.backup_now),
            ('Google Drive Restore', self.restore_from_google_drive),
            ('Google Drive Disconnect', self.disconnect_google_drive),
            ('সম্পূর্ণ ZIP ব্যাকআপ', self.backup_full),
            ('SQLite DB', self.backup_db),
            ('ZIP Restore', self.restore_full),
            ('Excel Export', lambda: self.export_data('xlsx')),
            ('CSV Export', lambda: self.export_data('csv')),
            ('PDF রিপোর্ট', lambda: self.export_data('pdf')),
            ('Integrity Check', self.verify_database),
            ('ব্যাকআপ ফোল্ডার', self.open_backup_folder),
            ('Activity History', self.show_activity_history),
            ('System Health', self.show_system_health),
        ]
        for i, (label, fn) in enumerate(actions):
            b = QPushButton(label)
            b.clicked.connect(fn)
            grid.addWidget(b, i // 3, i % 3)
        io_lay.addLayout(grid)
        restore = QPushButton('⇧  SQLite ব্যাকআপ Restore')
        restore.setMaximumWidth(260)
        restore.clicked.connect(self.restore_db)
        io_lay.addWidget(restore, 0, Qt.AlignLeft)
        db_label = QLabel(f'ডেটাবেস অবস্থান: {DB_PATH}')
        db_label.setWordWrap(True)
        db_label.setObjectName('chartSubtitle')
        io_lay.addWidget(db_label)
        lay.addWidget(io_card)
        lay.addStretch()

        scroll.setWidget(body)
        p.layout().addWidget(scroll)


    def save_update_preference(self, enabled):
        with connect() as c:
            c.execute("INSERT INTO settings(key,value) VALUES('auto_check_updates',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                      ('1' if enabled else '0',))

    def maybe_auto_check_updates(self):
        with connect() as c:
            row = c.execute("SELECT value FROM settings WHERE key='auto_check_updates'").fetchone()
        if not row or row['value'] == '1':
            self.check_for_updates(silent=True)

    def check_for_updates(self, silent=False):
        if self._release_worker and self._release_worker.isRunning():
            return
        self._update_check_silent = silent
        self._release_worker = GitHubReleaseWorker('check', parent=self)
        self._release_worker.finished_data.connect(self.handle_update_result)
        self._release_worker.failed.connect(lambda message: self.handle_update_error(message, silent))
        self._release_worker.start()

    def handle_update_error(self, message, silent=False):
        if not silent:
            QMessageBox.warning(self, 'আপডেট পরীক্ষা ব্যর্থ', 'GitHub Release পরীক্ষা করা যায়নি। ইন্টারনেট সংযোগ পরীক্ষা করুন।\\n\\n' + message)

    def handle_update_result(self, result):
        if result.get('mode') != 'check':
            return
        self._latest_release_info = result
        if result.get('cached') and not getattr(self, '_update_check_silent', False):
            QMessageBox.information(
                self, 'GitHub সাময়িকভাবে সীমাবদ্ধ',
                'GitHub API সীমাবদ্ধতার কারণে বিকল্প feed বা সংরক্ষিত Release তথ্য দেখানো হচ্ছে।\n'
                'এটি নতুন Release প্রকাশের পরপরই আপডেট নাও হতে পারে।'
            )
        latest = result.get('tag', '')
        if not latest:
            if not getattr(self, '_update_check_silent', False):
                QMessageBox.information(self, 'আপডেট', 'GitHub-এ কোনো প্রকাশিত ভার্সন পাওয়া যায়নি।')
            return
        def version_tuple(value):
            try:
                return tuple(int(part) for part in re.findall(r'\d+', value)[:4])
            except Exception:
                return (0,)
        if version_tuple(latest) <= version_tuple(APP_VERSION):
            if not getattr(self, '_update_check_silent', False):
                QMessageBox.information(self, 'আপডেট', f'আপনার CCMS সর্বশেষ ভার্সন ({APP_VERSION}) ব্যবহার করছে।')
            return
        details = (result.get('body') or '').strip()
        message = f'নতুন CCMS ভার্সন পাওয়া গেছে: {latest}\nবর্তমান ভার্সন: {APP_VERSION}\n\n{details[:2500]}\n\nআপডেট ডাউনলোড করবেন?'
        if not result.get('url') or not result.get('digest'):
            message += '\n\nনিরাপদ স্বয়ংক্রিয় ইনস্টলের জন্য Release asset-এর SHA-256 digest প্রকাশ করা নেই। GitHub Release পেজ খুলে ম্যানুয়ালি ডাউনলোড করুন।'
            answer = QMessageBox.question(self, 'নতুন আপডেট পাওয়া গেছে', message, QMessageBox.Yes | QMessageBox.No)
            if answer == QMessageBox.Yes:
                QDesktopServices.openUrl(QUrl(result.get('html_url') or 'https://github.com/satubala/ccms/releases'))
            return
        answer = QMessageBox.question(self, 'নতুন আপডেট পাওয়া গেছে', message, QMessageBox.Yes | QMessageBox.No)
        if answer == QMessageBox.Yes:
            self.download_update(result)

    def download_update(self, release):
        if self._release_worker and self._release_worker.isRunning():
            return
        self._release_worker = GitHubReleaseWorker('download', release['url'], release['digest'], self)
        self._release_worker.finished_data.connect(self.handle_update_download)
        self._release_worker.failed.connect(lambda message: QMessageBox.warning(self, 'আপডেট ডাউনলোড ব্যর্থ', message))
        self._release_worker.start()

    def handle_update_download(self, result):
        if result.get('mode') != 'download':
            return
        path = result.get('path', '')
        answer = QMessageBox.question(
            self, 'ডাউনলোড সম্পন্ন',
            'ইনস্টলারের SHA-256 যাচাই সফল হয়েছে। CCMS বন্ধ করে নতুন ভার্সন ইনস্টলার চালু করবেন?',
            QMessageBox.Yes | QMessageBox.No
        )
        if answer == QMessageBox.Yes:
            try:
                if sys.platform == 'win32':
                    os.startfile(path)
                else:
                    QDesktopServices.openUrl(QUrl.fromLocalFile(path))
                self.close()
            except Exception as exc:
                QMessageBox.warning(self, 'ইনস্টলার চালু হয়নি', str(exc))

    def show_activity_history(self):
        dlg = QDialog(self)
        dlg.setWindowTitle('Activity History')
        dlg.resize(760, 480)
        layout = QVBoxLayout(dlg)
        title = QLabel('সাম্প্রতিক কার্যক্রম')
        title.setObjectName('pageHeading')
        layout.addWidget(title)
        table = QTableWidget(0, 3)
        table.setHorizontalHeaderLabels(['কার্যক্রম', 'বিস্তারিত', 'সময়'])
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setAlternatingRowColors(True)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        with connect() as c:
            rows = c.execute('SELECT event_type,details,created_at FROM audit_events ORDER BY id DESC LIMIT 500').fetchall()
        table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                table.setItem(i, j, QTableWidgetItem(str(value or '')))
        layout.addWidget(table)
        foot = QLabel('সর্বশেষ ৫০০টি রেকর্ড দেখানো হচ্ছে।')
        foot.setObjectName('chartSubtitle')
        layout.addWidget(foot)
        close = QPushButton('বন্ধ করুন')
        close.clicked.connect(dlg.accept)
        layout.addWidget(close, 0, Qt.AlignRight)
        dlg.exec()

    def show_system_health(self):
        """Display read-only diagnostics for the local CCMS installation."""
        dlg = QDialog(self)
        dlg.setWindowTitle('CCMS System Health')
        dlg.resize(760, 600)
        layout = QVBoxLayout(dlg)

        title = QLabel('সিস্টেম স্বাস্থ্য পরীক্ষা')
        title.setObjectName('pageHeading')
        layout.addWidget(title)

        checks = []
        status = 'OK'
        try:
            with connect() as c:
                integrity_rows = c.execute('PRAGMA integrity_check').fetchall()
                integrity = [str(row[0]) for row in integrity_rows]
                fk_issues = c.execute('PRAGMA foreign_key_check').fetchall()
                table_names = ('students', 'payments', 'attendance', 'audit_events')
                counts = {}
                for table in table_names:
                    counts[table] = c.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
                migration_count = c.execute('SELECT COUNT(*) FROM schema_migrations').fetchone()[0]
            integrity_ok = integrity == ['ok']
            checks.append(('Database integrity', 'PASS' if integrity_ok else 'FAIL: ' + '; '.join(integrity)))
            checks.append(('Foreign-key consistency', 'PASS' if not fk_issues else f'WARN: {len(fk_issues)} issue(s)'))
            checks.append(('Migration ledger', f'{migration_count} release record(s)'))
            if not integrity_ok or fk_issues:
                status = 'ATTENTION REQUIRED'
        except Exception as exc:
            counts = {}
            checks.append(('Database diagnostics', 'FAIL: ' + str(exc)))
            status = 'ATTENTION REQUIRED'

        try:
            usage = shutil.disk_usage(APP_DIR)
            free_gb = usage.free / (1024 ** 3)
            checks.append(('Free disk space', f'{free_gb:.2f} GB'))
            if free_gb < 1:
                status = 'ATTENTION REQUIRED'
        except OSError as exc:
            checks.append(('Disk space', 'Unavailable: ' + str(exc)))

        backups = sorted(BACKUP_DIR.glob('*.db'), key=lambda item: item.stat().st_mtime, reverse=True)
        if backups:
            latest = backups[0]
            checks.append(('Latest database backup', f'{latest.name} — {datetime.fromtimestamp(latest.stat().st_mtime):%Y-%m-%d %H:%M}'))
        else:
            checks.append(('Latest database backup', 'Not found'))

        checks.extend([
            ('Application version', APP_VERSION),
            ('Database location', str(DB_PATH)),
            ('Log location', str(LOG_PATH)),
        ])

        report = [f'Overall status: {status}', '', 'CHECK RESULTS']
        report.extend(f'{name}: {value}' for name, value in checks)
        if counts:
            report.extend(['', 'RECORD COUNTS'])
            report.extend(f'{name}: {value:,}' for name, value in counts.items())
        report.extend(['', 'Note: This diagnostic is read-only. It does not repair or modify records.'])

        viewer = QTextBrowser()
        viewer.setPlainText('\n'.join(report))
        viewer.setOpenExternalLinks(False)
        layout.addWidget(viewer)

        buttons = QHBoxLayout()
        refresh = QPushButton('পুনরায় পরীক্ষা')
        refresh.clicked.connect(lambda: (dlg.accept(), self.show_system_health()))
        close = QPushButton('বন্ধ করুন')
        close.clicked.connect(dlg.accept)
        buttons.addWidget(refresh)
        buttons.addStretch()
        buttons.addWidget(close)
        layout.addLayout(buttons)
        dlg.exec()

    def choose_center_logo(self, target):
        path, _ = QFileDialog.getOpenFileName(
            self, 'কোচিংয়ের লোগো নির্বাচন করুন', '',
            'Image Files (*.png *.jpg *.jpeg *.bmp *.webp)'
        )
        if path:
            target.setText(path)

    def save_identity(self, name, head, established_year='', address='', phone='', logo_path=''):
        if not name.strip():
            info(self, 'তথ্য প্রয়োজন', 'প্রতিষ্ঠানের নাম লিখুন।')
            return

        stored_logo = ''
        if logo_path.strip():
            source_logo = Path(logo_path.strip()).expanduser()
            if not source_logo.is_file() or source_logo.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.bmp', '.webp'):
                info(self, 'লোগো ফাইল সঠিক নয়', 'PNG, JPG, JPEG, BMP অথবা WEBP ছবি নির্বাচন করুন।')
                return
            stored_logo = str(APP_DIR / ('center_logo' + source_logo.suffix.lower()))
            try:
                if source_logo.resolve() != Path(stored_logo).resolve():
                    shutil.copy2(source_logo, stored_logo)
            except OSError as exc:
                info(self, 'লোগো সংরক্ষণ ব্যর্থ', str(exc))
                return

        values = {
            'center_name': name.strip(),
            'head_name': head.strip(),
            'established_year': established_year.strip(),
            'center_address': address.strip(),
            'center_phone': phone.strip(),
            'center_logo_path': stored_logo,
        }
        with connect() as c:
            for key, value in values.items():
                c.execute("insert or replace into settings(key,value) values(?,?)", (key, value))
        self.setWindowTitle(f'{APP_NAME} ({APP_SHORT}) — {name.strip()}')
        info(self, 'সফল', 'কোচিংয়ের পরিচিতি ও রশিদের তথ্য সংরক্ষণ করা হয়েছে।')
        self.settings_page()

    def connect_google_drive(self):
        try:
            email = cloud_backup.connect_google_drive()
            with connect() as c:
                c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_email',?)", (email,))
                c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_dirty','1')")
                c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_dirty_at',?)", (datetime.now().isoformat(timespec='seconds'),))
            info(self, 'Google Drive Connected', f'{email} account যুক্ত হয়েছে। প্রথম backup তৈরি ও upload হবে।')
            self.settings_page()
        except Exception as exc:
            info(self, 'Google Drive Connection ব্যর্থ', str(exc))

    def disconnect_google_drive(self):
        if not ask(self, 'Google Drive Disconnect', 'এই কম্পিউটার থেকে Google Drive token সরানো হবে। স্থানীয় CCMS data অক্ষত থাকবে। Continue করবেন?'):
            return
        cloud_backup.disconnect_google_drive()
        with connect() as c:
            c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_email','')")
        info(self, 'Disconnected', 'Google Drive account disconnect হয়েছে। স্থানীয় data মুছে ফেলা হয়নি।')
        self.settings_page()

    def backup_now(self):
        if not cloud_backup.has_saved_credentials():
            info(self, 'Google Drive যুক্ত নয়', 'প্রথমে Google Drive Connect করুন।')
            return
        with connect() as c:
            c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_dirty','1')")
            c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_dirty_at',?)", (datetime.now().isoformat(timespec='seconds'),))
        self.start_cloud_backup()

    def process_cloud_backup(self):
        if self._cloud_backup_worker is not None and self._cloud_backup_worker.isRunning():
            return
        if not cloud_backup.has_saved_credentials():
            return
        try:
            with connect() as c:
                rows = {r['key']: r['value'] for r in c.execute(
                    "SELECT key,value FROM settings WHERE key IN ('cloud_backup_dirty','cloud_backup_dirty_at')"
                )}
            if rows.get('cloud_backup_dirty') != '1':
                return
            changed_at = rows.get('cloud_backup_dirty_at', '')
            try:
                changed = datetime.fromisoformat(changed_at)
                if (datetime.now() - changed).total_seconds() < 8:
                    return
            except (TypeError, ValueError):
                pass
            self.start_cloud_backup()
        except Exception:
            logger.exception('Could not inspect Google Drive backup queue')

    def start_cloud_backup(self):
        if self._cloud_backup_worker is not None and self._cloud_backup_worker.isRunning():
            return
        try:
            with connect() as c:
                c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_dirty','0')")
            self._cloud_backup_worker = CloudBackupWorker()
            self._cloud_backup_worker.completed.connect(self._cloud_backup_finished)
            self._cloud_backup_worker.start()
        except Exception:
            logger.exception('Could not start Google Drive backup')
            with connect() as c:
                c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_dirty','1')")

    def _cloud_backup_finished(self, success, detail):
        self._cloud_backup_worker = None
        try:
            with connect() as c:
                if success:
                    c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_last_sync',?)", (datetime.now().isoformat(timespec='seconds'),))
                    c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_last_error','')")
                else:
                    c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_dirty','1')")
                    c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cloud_backup_last_error',?)", (detail[:500],))
            if success:
                logger.info('Google Drive backup completed: %s', detail)
            else:
                logger.warning('Google Drive backup failed: %s', detail)
        except Exception:
            logger.exception('Could not save Google Drive backup status')

    def restore_from_google_drive(self):
        if not ask(self, 'Google Drive Restore', 'বর্তমান ডেটাবেস Google Drive-এর backup দিয়ে প্রতিস্থাপিত হবে। আগে স্থানীয় safety backup তৈরি হবে। Continue করবেন?'):
            return
        archive_path = None
        try:
            if not cloud_backup.has_saved_credentials():
                cloud_backup.connect_google_drive()
            archive_path = cloud_backup.download_latest_backup()
            cloud_backup.restore_backup_archive(archive_path, DB_PATH, PHOTO_DIR, verify_database_file, RECEIPT_DIR)
            init_db()
            self.set_theme(load_theme_mode(), persist=False)
            self.dashboard()
            info(self, 'Restore সম্পন্ন', 'Google Drive থেকে CCMS data Restore হয়েছে। অ্যাপ বন্ধ করে আবার চালু করুন।')
        except Exception as exc:
            info(self, 'Google Drive Restore ব্যর্থ', str(exc))
        finally:
            if archive_path:
                Path(archive_path).unlink(missing_ok=True)

    def closeEvent(self, event):
        self._cloud_backup_timer.stop()
        worker = self._cloud_backup_worker
        if worker is not None and worker.isRunning():
            # Avoid destroying a live QThread during an in-progress Drive upload.
            if not worker.wait(60000):
                info(self, 'Backup চলছে', 'Google Drive backup এখনও চলছে। Upload শেষ হলে আবার CCMS বন্ধ করুন।')
                event.ignore()
                self._cloud_backup_timer.start()
                return
        super().closeEvent(event)

    def backup_full(self):
        path, _ = QFileDialog.getSaveFileName(self, 'সম্পূর্ণ ব্যাকআপ সংরক্ষণ', f'CCMS_Full_Backup_{date.today():%Y%m%d}.zip', 'ZIP Backup (*.zip)')
        if not path:
            return
        snapshot = APP_DIR / 'full_backup_snapshot.db'
        try:
            create_verified_backup(snapshot)
            with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
                z.write(snapshot, 'database/ccms.db')
                if PHOTO_DIR.exists():
                    for f in PHOTO_DIR.rglob('*'):
                        if f.is_file():
                            z.write(f, 'student_photos/' + f.relative_to(PHOTO_DIR).as_posix())
                if RECEIPT_DIR.exists():
                    for f in RECEIPT_DIR.rglob('*'):
                        if f.is_file():
                            z.write(f, 'receipts/' + f.relative_to(RECEIPT_DIR).as_posix())
            snapshot.unlink(missing_ok=True)
            with connect() as c:
                c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                          ('FULL_BACKUP', Path(path).name, datetime.now().isoformat(timespec='seconds')))
            info(self, 'সম্পন্ন', 'ডেটাবেসের verified snapshot ও শিক্ষার্থীর ছবিসহ সম্পূর্ণ ব্যাকআপ তৈরি হয়েছে।')
        except Exception as e:
            snapshot.unlink(missing_ok=True)
            info(self, 'ব্যর্থ', str(e))

    def restore_full(self):
        path, _ = QFileDialog.getOpenFileName(self, 'সম্পূর্ণ ZIP ব্যাকআপ নির্বাচন', '', 'ZIP Backup (*.zip)')
        if not path or not ask(self, 'সতর্কতা', 'বর্তমান ডেটাবেসের ব্যাকআপ নিয়ে ZIP থেকে ডেটা Restore করবেন?'):
            return
        tmp = APP_DIR / 'restore_check.db'
        try:
            with zipfile.ZipFile(path, 'r') as z:
                if 'database/ccms.db' not in set(z.namelist()):
                    raise ValueError('ZIP-এ database/ccms.db পাওয়া যায়নি।')
                for member in z.infolist():
                    rel = Path(member.filename)
                    if rel.is_absolute() or '..' in rel.parts:
                        raise ValueError('ZIP-এ অনিরাপদ ফাইল পাথ পাওয়া গেছে।')
                    if member.file_size > 500 * 1024 * 1024:
                        raise ValueError('ZIP-এর কোনো ফাইল অনুমোদিত 500 MB সীমা অতিক্রম করেছে।')
                with z.open('database/ccms.db') as src, open(tmp, 'wb') as dst:
                    shutil.copyfileobj(src, dst)
            if verify_database_file(tmp) != 'ok':
                raise ValueError('ব্যাকআপ ডেটাবেসটি সঠিক নয়।')
            shutil.copy2(DB_PATH, APP_DIR / f'pre_restore_{datetime.now():%Y%m%d_%H%M%S}.db')
            shutil.copy2(tmp, DB_PATH)
            tmp.unlink(missing_ok=True)
            with zipfile.ZipFile(path, 'r') as z:
                for name in z.namelist():
                    if name.startswith('student_photos/') and not name.endswith('/'):
                        rel = Path(name).relative_to('student_photos')
                        if '..' in rel.parts:
                            continue
                        dest = PHOTO_DIR / rel
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        with z.open(name) as src, open(dest, 'wb') as dst:
                            shutil.copyfileobj(src, dst)
                    elif name.startswith('receipts/') and not name.endswith('/'):
                        rel = Path(name).relative_to('receipts')
                        if '..' in rel.parts:
                            continue
                        dest = RECEIPT_DIR / rel
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        with z.open(name) as src, open(dest, 'wb') as dst:
                            shutil.copyfileobj(src, dst)
            init_db()
            self.set_theme(load_theme_mode(), persist=False)
            self.dashboard()
            info(self, 'Restore সম্পন্ন', 'সম্পূর্ণ ব্যাকআপ Restore হয়েছে। অ্যাপ বন্ধ করে আবার চালু করুন।')
        except Exception as e:
            tmp.unlink(missing_ok=True)
            info(self, 'Restore ব্যর্থ', str(e))

    def export_data(self, kind):
        ext = {'xlsx': 'Excel (*.xlsx)', 'csv': 'CSV (*.csv)', 'pdf': 'PDF (*.pdf)'}[kind]
        path, _ = QFileDialog.getSaveFileName(self, 'ডেটা Export', f'CCMS_Export_{date.today():%Y%m%d}.{kind}', ext)
        if not path:
            return
        try:
            with connect() as c:
                students = c.execute("select student_code,name,class_name,shift,batch,roll,guardian,phone,whatsapp,monthly_fee,address,created_at from students where deleted_at is null order by class_name COLLATE NOCASE,shift COLLATE NOCASE,batch COLLATE NOCASE,CASE WHEN trim(coalesce(roll,''))<>'' AND trim(roll) NOT GLOB '*[^0-9]*' THEN 0 ELSE 1 END,CAST(NULLIF(trim(roll,'')) AS INTEGER),roll COLLATE NOCASE,name COLLATE NOCASE").fetchall()
                payments = c.execute('select p.receipt_no,s.name,p.fee_type,p.fee_month,p.amount,p.payment_date,p.method,p.note from payments p join students s on s.id=p.student_id where p.deleted_at is null order by p.id desc').fetchall()
            if kind == 'csv':
                with open(path, 'w', newline='', encoding='utf-8-sig') as f:
                    w = csv.writer(f)
                    w.writerow(['শিক্ষার্থী'])
                    w.writerow(['কোড', 'নাম', 'শ্রেণি', 'শিফট', 'ব্যাচ', 'রোল', 'অভিভাবক', 'মোবাইল', 'WhatsApp', 'মাসিক বেতন', 'ঠিকানা', 'তৈরির সময়'])
                    w.writerows([tuple(r) for r in students])
                    w.writerow([])
                    w.writerow(['লেনদেন'])
                    w.writerow(['রসিদ', 'শিক্ষার্থী', 'ফি', 'মাস', 'টাকা', 'তারিখ', 'পদ্ধতি', 'নোট'])
                    w.writerows([tuple(r) for r in payments])
            elif kind == 'xlsx':
                try:
                    from openpyxl import Workbook
                except ImportError:
                    info(self, 'লাইব্রেরি নেই', 'Excel Export-এর জন্য openpyxl ইনস্টল করুন: pip install openpyxl')
                    return
                wb = Workbook()
                ws = wb.active
                ws.title = 'শিক্ষার্থী'
                ws.append(['কোড', 'নাম', 'শ্রেণি', 'শিফট', 'ব্যাচ', 'রোল', 'অভিভাবক', 'মোবাইল', 'WhatsApp', 'মাসিক বেতন', 'ঠিকানা', 'তৈরির সময়'])
                for r in students:
                    ws.append(list(r))
                wp = wb.create_sheet('লেনদেন')
                wp.append(['রসিদ', 'শিক্ষার্থী', 'ফি', 'মাস', 'টাকা', 'তারিখ', 'পদ্ধতি', 'নোট'])
                for r in payments:
                    wp.append(list(r))
                wb.save(path)
            else:
                doc = QTextDocument()
                parts = ['<h1>CCMS — ডেটা রিপোর্ট</h1><h2>শিক্ষার্থী</h2><table border="1" cellspacing="0" cellpadding="4"><tr><th>কোড</th><th>নাম</th><th>শ্রেণি</th><th>শিফট</th><th>ব্যাচ</th><th>রোল</th><th>মোবাইল</th><th>মাসিক বেতন</th></tr>']
                for r in students:
                    parts.append('<tr>' + ''.join('<td>' + html.escape(str(v or '')) + '</td>' for v in [r['student_code'], r['name'], r['class_name'], r['shift'], r['batch'], r['roll'], r['phone'], money(r['monthly_fee'])]) + '</tr>')
                parts.append('</table><h2>লেনদেন</h2><table border="1" cellspacing="0" cellpadding="4"><tr><th>রসিদ</th><th>শিক্ষার্থী</th><th>ফি</th><th>টাকা</th><th>তারিখ</th></tr>')
                for r in payments:
                    parts.append('<tr>' + ''.join('<td>' + html.escape(str(v or '')) + '</td>' for v in [r['receipt_no'], r['name'], r['fee_type'], money(r['amount']), r['payment_date']]) + '</tr>')
                parts.append('</table>')
                doc.setHtml(''.join(parts))
                printer = QPrinter(QPrinter.HighResolution)
                printer.setOutputFormat(QPrinter.PdfFormat)
                printer.setOutputFileName(path)
                doc.print_(printer)
            info(self, 'Export সম্পন্ন', f'ফাইল সংরক্ষণ হয়েছে:\n{path}')
        except Exception as e:
            info(self, 'Export ব্যর্থ', str(e))

    def verify_database(self):
        try:
            result = verify_database_file(DB_PATH)
            with connect() as c:
                c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                          ('DB_INTEGRITY_CHECK', result, datetime.now().isoformat(timespec='seconds')))
            info(self, 'Integrity Check সফল', 'ডেটাবেস পরীক্ষা সম্পন্ন: ' + result)
        except Exception as e:
            info(self, 'Integrity Check ব্যর্থ', str(e))

    def open_backup_folder(self):
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(BACKUP_DIR)))

    def backup_db(self):
        path, _ = QFileDialog.getSaveFileName(self, 'ব্যাকআপ সংরক্ষণ', f'CCMS_Backup_{date.today():%Y%m%d}.db', 'SQLite Database (*.db)')
        if path:
            try:
                create_verified_backup(path)
                with connect() as c:
                    c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                              ('MANUAL_BACKUP', Path(path).name, datetime.now().isoformat(timespec='seconds')))
                info(self, 'ব্যাকআপ সম্পন্ন', 'ডেটাবেস ব্যাকআপ তৈরি ও যাচাই সফল হয়েছে।')
            except Exception as e:
                info(self, 'ব্যর্থ', str(e))

    def restore_db(self):
        path, _ = QFileDialog.getOpenFileName(self, 'ব্যাকআপ নির্বাচন', '', 'SQLite Database (*.db)')
        if path and ask(self, 'সতর্কতা', 'বর্তমান ডেটাবেসের আগে একটি স্বয়ংক্রিয় ব্যাকআপ তৈরি হবে। Restore করবেন?'):
            try:
                if verify_database_file(path) != 'ok':
                    raise ValueError('নির্বাচিত ব্যাকআপ ডেটাবেসটি সঠিক নয়।')
                # Stage and validate the incoming database before replacing the live file.
                stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                safety_copy = APP_DIR / f'pre_restore_{stamp}.db'
                staged = APP_DIR / f'restore_staged_{stamp}.db'
                create_verified_backup(safety_copy)
                shutil.copy2(path, staged)
                if verify_database_file(staged) != 'ok':
                    raise sqlite3.DatabaseError('Staged restore database failed integrity check.')
                # Ensure SQLite has no open connection to the live database before atomic replace.
                with connect() as c:
                    c.execute('PRAGMA wal_checkpoint(TRUNCATE)')
                os.replace(staged, DB_PATH)
                try:
                    init_db()
                except Exception:
                    os.replace(safety_copy, DB_PATH)
                    raise
                logger.info('Database restored from %s; safety copy: %s', Path(path).name, safety_copy.name)
                with connect() as c:
                    c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                              ('DATABASE_RESTORE', Path(path).name, datetime.now().isoformat(timespec='seconds')))
                self.set_theme(load_theme_mode(), persist=False)
                self.dashboard()
                info(self, 'সম্পন্ন', 'ব্যাকআপ Restore হয়েছে। অ্যাপ বন্ধ করে আবার চালু করুন।')
            except Exception as e:
                info(self, 'ব্যর্থ', str(e))

def _verify_legacy_password(password, salt_hex, digest_hex):
    try:
        digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), bytes.fromhex(salt_hex), 310000).hex()
        return hmac.compare_digest(digest, digest_hex)
    except Exception:
        return False

def main():
    app = QApplication(sys.argv)
    logger.info('Starting CCMS %s', APP_VERSION)
    app.setApplicationName('CCMS')
    app.setApplicationVersion(APP_VERSION)
    app.setFont(QFont('Nirmala UI', 10))
    init_db()
    apply_app_theme(app, load_theme_mode())
    if LOGO_PATH.exists():
        app.setWindowIcon(QIcon(str(LOGO_PATH)))
    session = persistent_session.load_session()
    session_valid = False
    if session:
        with connect() as c:
            row = c.execute("SELECT value FROM settings WHERE key='google_admin_sub'").fetchone()
        bound_sub = row['value'] if row else ''
        session_valid = bool(bound_sub and secrets.compare_digest(bound_sub, session.get('sub', '')))
        if session_valid:
            with connect() as c:
                c.execute('INSERT INTO audit_events(event_type,details,created_at) VALUES(?,?,?)',
                          ('GOOGLE_ADMIN_SESSION_RESUMED', session.get('email', ''), datetime.now().isoformat(timespec='seconds')))
        else:
            persistent_session.clear_session()
    if not session_valid:
        auth = AdminAuthDialog()
        if auth.exec() != QDialog.Accepted or not auth.authenticated:
            sys.exit(0)
    try:
        automatic_backup()
        w = MainWindow()
        w._force_fullscreen = True
        w.showFullScreen()
        sys.exit(app.exec())
    except SystemExit:
        raise
    except Exception:
        err = traceback.format_exc()
        logger.exception('Fatal application error')
        print(err, file=sys.stderr)
        QMessageBox.critical(None, 'Startup Error', err)
        sys.exit(1)

if __name__ == '__main__':
    main()