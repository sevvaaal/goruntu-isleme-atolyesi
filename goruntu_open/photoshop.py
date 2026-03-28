"""
photoshop.py — PyQt5 Görüntü İşleme Arayüzü
==============================================
01-06 dosyalarındaki algoritmaları interaktif PyQt5 arayüzüyle sunar:
  • 01 — Görüntü Yükleme + Histogram
  • 02 — Örnekleme (Sampling)
  • 03 — Kuantalama (Quantization)
  • 04 — Renk Uzayları (RGB / Gri / HSV / Lab)
  • 05 — Histogram Eşitleme + CLAHE
  • 06 — Gaussian Blur + Median Blur + Gürültü
"""

import sys
import os
import cv2
import numpy as np
from PyQt5.QtCore import Qt, QSize, pyqtSignal, QThread, QTimer, QRect, QPoint

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton,
    QSlider, QComboBox, QFileDialog, QHBoxLayout, QVBoxLayout,
    QGroupBox, QSplitter, QScrollArea, QStatusBar, QSizePolicy,
    QSpinBox, QDoubleSpinBox, QCheckBox, QTabWidget, QGridLayout,
    QFrame, QToolBar, QAction, QMessageBox
)
from PyQt5.QtCore import Qt, QSize, pyqtSignal, QThread, QTimer
from PyQt5.QtGui import (
    QImage, QPixmap, QPalette, QColor, QFont, QIcon,
    QPainter, QPen, QBrush, QLinearGradient
)

# ─── Renk Paleti (Koyu Tema) ──────────────────────────────────────────────────
DARK_BG      = "#1a1a2e"
PANEL_BG     = "#16213e"
CARD_BG      = "#0f3460"
ACCENT       = "#e94560"
ACCENT2      = "#4fc3f7"
ACCENT3      = "#a5d6a7"
TEXT_PRIMARY = "#e0e0e0"
TEXT_DIM     = "#8899aa"
SLIDER_TRACK = "#2a2a4a"
SLIDER_HANDLE= "#e94560"

STYLESHEET = f"""
QMainWindow, QWidget {{
    background-color: {DARK_BG};
    color: {TEXT_PRIMARY};
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}}
QTabWidget::pane {{
    border: 1px solid #2a3a5e;
    background: {PANEL_BG};
    border-radius: 6px;
}}
QTabBar::tab {{
    background: #0d1127;
    color: {TEXT_DIM};
    padding: 8px 18px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    min-width: 100px;
    font-weight: bold;
}}
QTabBar::tab:selected {{
    background: {CARD_BG};
    color: {ACCENT2};
    border-bottom: 2px solid {ACCENT2};
}}
QTabBar::tab:hover {{
    background: #1a2a4a;
    color: {TEXT_PRIMARY};
}}
QGroupBox {{
    border: 1px solid #2a3a5e;
    border-radius: 8px;
    margin-top: 14px;
    padding: 10px;
    background: {PANEL_BG};
    font-weight: bold;
    color: {ACCENT2};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: {ACCENT2};
    font-size: 13px;
}}
QPushButton {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {ACCENT}, stop:1 #c0392b);
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-weight: bold;
    font-size: 13px;
}}
QPushButton:hover {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #ff6b7a, stop:1 {ACCENT});
}}
QPushButton:pressed {{
    background: #9b1c2e;
}}
QPushButton#btn_secondary {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {CARD_BG}, stop:1 #1a3a6e);
    color: {ACCENT2};
    border: 1px solid {ACCENT2};
}}
QPushButton#btn_secondary:hover {{
    background: #1a4a8e;
}}
QPushButton#btn_green {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #2e7d32, stop:1 #388e3c);
    color: white;
}}
QPushButton#btn_green:hover {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #4caf50, stop:1 #2e7d32);
}}
QSlider::groove:horizontal {{
    height: 6px;
    background: {SLIDER_TRACK};
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: {SLIDER_HANDLE};
    border: 2px solid white;
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}}
QSlider::sub-page:horizontal {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {ACCENT2}, stop:1 {ACCENT});
    border-radius: 3px;
}}
QComboBox {{
    background: {CARD_BG};
    border: 1px solid #2a4a7f;
    border-radius: 5px;
    padding: 5px 10px;
    color: {TEXT_PRIMARY};
    min-width: 140px;
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background: {CARD_BG};
    color: {TEXT_PRIMARY};
    selection-background-color: {ACCENT};
    border: 1px solid #2a4a7f;
}}
QSpinBox, QDoubleSpinBox {{
    background: {CARD_BG};
    border: 1px solid #2a4a7f;
    border-radius: 5px;
    padding: 4px 8px;
    color: {TEXT_PRIMARY};
}}
QLabel#value_label {{
    color: {ACCENT};
    font-weight: bold;
    font-size: 14px;
    min-width: 50px;
}}
QLabel#section_title {{
    color: {ACCENT2};
    font-weight: bold;
    font-size: 14px;
    padding: 4px 0;
}}
QCheckBox {{
    color: {TEXT_PRIMARY};
    spacing: 8px;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 2px solid #2a4a7f;
    background: {CARD_BG};
}}
QCheckBox::indicator:checked {{
    background: {ACCENT};
    border-color: {ACCENT};
}}
QScrollBar:vertical {{
    background: {DARK_BG};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: #3a4a6a;
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background: {ACCENT2};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QStatusBar {{
    background: {PANEL_BG};
    color: {TEXT_DIM};
    border-top: 1px solid #2a3a5e;
}}
QSplitter::handle {{
    background: #2a3a5e;
    width: 3px;
}}
QFrame#divider {{
    background: #2a3a5e;
    max-height: 1px;
}}
"""

# ─── Yardımcı: numpy → QPixmap ───────────────────────────────────────────────

def numpy_to_qpixmap(img: np.ndarray) -> QPixmap:
    """NumPy BGR/Gray görüntüyü QPixmap'e dönüştürür."""
    if img is None:
        return QPixmap()
    if len(img.shape) == 2:
        # Grayscale
        h, w = img.shape
        q = QImage(img.data, w, h, w, QImage.Format_Grayscale8)
    else:
        h, w, ch = img.shape
        if ch == 3:
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            q = QImage(rgb.data, w, h, w * 3, QImage.Format_RGB888)
        else:
            q = QImage(img.data, w, h, w * ch, QImage.Format_RGB888)
    return QPixmap.fromImage(q.copy())


def psnr(orig: np.ndarray, proc: np.ndarray) -> float:
    """Peak Signal-to-Noise Ratio hesaplar."""
    orig_f = orig.astype(np.float32)
    proc_f = proc.astype(np.float32)
    if orig_f.shape != proc_f.shape:
        proc_f = cv2.resize(proc_f, (orig_f.shape[1], orig_f.shape[0]))
    mse = np.mean((orig_f - proc_f) ** 2)
    if mse < 1e-10:
        return float('inf')
    return 20 * np.log10(255.0 / np.sqrt(mse))


# ─── Görüntü Görüntüleyici ────────────────────────────────────────────────────

class ImageViewer(QLabel):
    """Zoom + pan destekli görüntü görüntüleyici. Dikdörtgen seçim ve kalem modu."""

    pixel_clicked = pyqtSignal(int, int)   # Görüntü koordinatı (x, y)

    def __init__(self, placeholder="Görüntü Yükleyin", parent=None):
        super().__init__(parent)
        self._pixmap_orig = None
        self._scale = 1.0
        self.placeholder = placeholder
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(300, 300)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet(f"""
            QLabel {{
                background: #0d1127;
                border: 2px dashed #2a3a5e;
                border-radius: 10px;
                color: {TEXT_DIM};
                font-size: 15px;
            }}
        """)
        self.setText(f"🖼  {placeholder}")
        self.info_text = ""

        # ── Dikdörtgen seçim ──
        self.selection_start = None
        self.selection_end = None
        self.is_selecting = False
        self.current_roi = None   # (x1, y1, x2, y2) görüntü koordinatları

        # ── Kalem modu ──
        self.pen_mode = False          # True → kalem, False → dikdörtgen seçim
        self.pen_mask = None           # np.uint8 görüntüyle aynı boyut
        self.pen_radius = 15           # görüntü piksel cinsinden fırça yarıçapı
        self._is_drawing = False
        self._last_pen_pos = None

    # ── Kalem modu yardımcıları ───────────────────────────────────────────────

    def set_pen_mode(self, enabled: bool):
        self.pen_mode = enabled
        self._is_drawing = False
        self._last_pen_pos = None
        self.setCursor(Qt.CrossCursor if enabled else Qt.ArrowCursor)
        self.update()

    def set_pen_radius(self, r: int):
        self.pen_radius = max(1, r)

    def clear_pen_mask(self):
        self.pen_mask = None
        self.update()

    def _ensure_pen_mask(self):
        """Kalem maskesi yoksa sıfır dolu oluştur."""
        if self._pixmap_orig is None:
            return
        h, w = self._pixmap_orig.height(), self._pixmap_orig.width()
        if self.pen_mask is None or self.pen_mask.shape != (h, w):
            self.pen_mask = np.zeros((h, w), dtype=np.uint8)

    # ── Görüntü ayarla ───────────────────────────────────────────────────────

    def set_image(self, img: np.ndarray, preserve_roi: bool = False):
        if img is None:
            self._pixmap_orig = None
            self.pen_mask = None
            self.setText(f"🖼  {self.placeholder}")
            self.current_roi = None
            return
        new_pm = numpy_to_qpixmap(img)
        # Boyut değişince ROI ve kalem maskesini sıfırla
        size_changed = (
            self._pixmap_orig is None
            or new_pm.width()  != self._pixmap_orig.width()
            or new_pm.height() != self._pixmap_orig.height()
        )
        if size_changed or not preserve_roi:
            self.current_roi = None
            self.pen_mask = None
        self._pixmap_orig = new_pm
        self.setStyleSheet(f"""
            QLabel {{
                background: #0d1127;
                border: 2px solid #2a3a5e;
                border-radius: 10px;
            }}
        """)
        self._refresh()

    # ── Koordinat dönüşümü ────────────────────────────────────────────────────

    def _map_to_image(self, pos):
        if self._pixmap_orig is None or self.pixmap() is None:
            return None
        pm = self.pixmap()
        pm_w, pm_h = pm.width(), pm.height()
        dx = (self.width()  - pm_w) // 2
        dy = (self.height() - pm_h) // 2
        px, py = pos.x() - dx, pos.y() - dy
        if px < 0 or py < 0 or px >= pm_w or py >= pm_h:
            return None
        orig_w = self._pixmap_orig.width()
        orig_h = self._pixmap_orig.height()
        return int(px * orig_w / pm_w), int(py * orig_h / pm_h)

    # ── Fare olayları ─────────────────────────────────────────────────────────

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton or not self._pixmap_orig:
            return
        pos = self._map_to_image(event.pos())
        if pos is None:
            return

        self.pixel_clicked.emit(pos[0], pos[1])   # her tıklamada sinyal yay

        if self.pen_mode:
            self._is_drawing = True
            self._last_pen_pos = pos
            self._ensure_pen_mask()
            cv2.circle(self.pen_mask, pos, self.pen_radius, 255, -1)
            self.update()
        else:
            self.selection_start = pos
            self.selection_end   = pos
            self.is_selecting    = True
            self.update()

    def mouseMoveEvent(self, event):
        if self.pen_mode:
            if self._is_drawing and (event.buttons() & Qt.LeftButton):
                pos = self._map_to_image(event.pos())
                if pos:
                    self._ensure_pen_mask()
                    if self._last_pen_pos:
                        cv2.line(self.pen_mask, self._last_pen_pos, pos,
                                 255, self.pen_radius * 2)
                    cv2.circle(self.pen_mask, pos, self.pen_radius, 255, -1)
                    self._last_pen_pos = pos
                    self.update()
        else:
            if self.is_selecting:
                pos = self._map_to_image(event.pos())
                if pos:
                    self.selection_end = pos
                    self.update()

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        if self.pen_mode:
            self._is_drawing    = False
            self._last_pen_pos  = None
        else:
            if self.is_selecting:
                pos = self._map_to_image(event.pos())
                if pos:
                    self.selection_end = pos
                x1, y1 = self.selection_start
                x2, y2 = self.selection_end
                self.current_roi  = (min(x1,x2), min(y1,y2), max(x1,x2), max(y1,y2))
                self.is_selecting = False
                self.update()

    # ── Çizim ─────────────────────────────────────────────────────────────────

    def paintEvent(self, event):
        super().paintEvent(event)
        if self._pixmap_orig is None or self.pixmap() is None:
            return

        pm      = self.pixmap()
        pm_w    = pm.width()
        pm_h    = pm.height()
        orig_w  = self._pixmap_orig.width()
        orig_h  = self._pixmap_orig.height()
        dx      = (self.width()  - pm_w) // 2
        dy      = (self.height() - pm_h) // 2

        painter = QPainter(self)

        # Kalem maskesi katmanı
        if self.pen_mask is not None and self.pen_mask.any():
            scaled = cv2.resize(self.pen_mask, (pm_w, pm_h),
                                interpolation=cv2.INTER_NEAREST)
            rgba = np.zeros((pm_h, pm_w, 4), dtype=np.uint8)
            rgba[scaled > 0] = [239, 69, 80, 130]   # ACCENT kırmızı, yarı saydam
            q = QImage(rgba.data, pm_w, pm_h, pm_w * 4,
                       QImage.Format_RGBA8888).copy()
            painter.drawImage(dx, dy, q)

        # Dikdörtgen seçim
        if not self.pen_mode and (self.is_selecting or self.current_roi):
            pen = QPen(QColor(ACCENT2), 2, Qt.DashLine)
            painter.setPen(pen)
            if self.is_selecting:
                r1, r2 = self.selection_start, self.selection_end
            else:
                r1 = (self.current_roi[0], self.current_roi[1])
                r2 = (self.current_roi[2], self.current_roi[3])
            ax = int(r1[0] * pm_w / orig_w) + dx
            ay = int(r1[1] * pm_h / orig_h) + dy
            bx = int(r2[0] * pm_w / orig_w) + dx
            by = int(r2[1] * pm_h / orig_h) + dy
            rect = QRect(QPoint(ax, ay), QPoint(bx, by))
            painter.drawRect(rect)
            painter.fillRect(rect, QColor(79, 195, 247, 40))

    # ── Yenile ───────────────────────────────────────────────────────────────

    def _refresh(self):
        if self._pixmap_orig is None:
            return
        scaled = self._pixmap_orig.scaled(
            self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.setPixmap(scaled)

    def resizeEvent(self, event):
        self._refresh()
        super().resizeEvent(event)


# ─── Slider + Etiket Bileşeni ─────────────────────────────────────────────────

class LabeledSlider(QWidget):
    valueChanged = pyqtSignal(int)

    def __init__(self, label: str, min_v: int, max_v: int,
                 default: int, step: int = 1, parent=None):
        super().__init__(parent)
        self.step = step
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(4)

        # Başlık + değer
        row = QHBoxLayout()
        lbl = QLabel(label)
        lbl.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 12px;")
        self.val_lbl = QLabel(str(default))
        self.val_lbl.setObjectName("value_label")
        self.val_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        row.addWidget(lbl)
        row.addStretch()
        row.addWidget(self.val_lbl)
        layout.addLayout(row)

        # Slider
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(min_v)
        self.slider.setMaximum(max_v)
        self.slider.setValue(default)
        self.slider.setSingleStep(step)
        self.slider.setPageStep(step * 5)
        self.slider.valueChanged.connect(self._on_change)
        layout.addWidget(self.slider)

        # Min/Max etiketleri
        minmax = QHBoxLayout()
        ml = QLabel(str(min_v))
        ml.setStyleSheet(f"color: {TEXT_DIM}; font-size: 10px;")
        mr = QLabel(str(max_v))
        mr.setStyleSheet(f"color: {TEXT_DIM}; font-size: 10px;")
        mr.setAlignment(Qt.AlignRight)
        minmax.addWidget(ml)
        minmax.addStretch()
        minmax.addWidget(mr)
        layout.addLayout(minmax)

    def _on_change(self, v):
        self.val_lbl.setText(str(v))
        self.valueChanged.emit(v)

    def value(self):
        return self.slider.value()

    def setValue(self, v):
        self.slider.setValue(v)


# ─── Webcam İş Parçacığı ─────────────────────────────────────────────────────

class WebcamThread(QThread):
    """Arka planda kamera karelerini yakalar ve sinyal yayar."""
    frame_ready    = pyqtSignal(np.ndarray)
    error_occurred = pyqtSignal(str)

    def __init__(self, cam_index: int = 0, parent=None):
        super().__init__(parent)
        self._running  = False
        self.cam_index = cam_index

    def run(self):
        # Windows'ta DSHOW arka ucu daha hızlı açılır
        cap = cv2.VideoCapture(self.cam_index, cv2.CAP_DSHOW)
        if not cap.isOpened():
            cap = cv2.VideoCapture(self.cam_index)
        if not cap.isOpened():
            self.error_occurred.emit(f"Kamera {self.cam_index} açılamadı.")
            return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cap.set(cv2.CAP_PROP_FPS, 30)
        self._running = True
        while self._running:
            ret, frame = cap.read()
            if ret:
                self.frame_ready.emit(frame.copy())
            self.msleep(30)   # ~30 fps
        cap.release()

    def stop(self):
        self._running = False
        self.wait(3000)


# ─── Ana Pencere ──────────────────────────────────────────────────────────────

class PhotoshopApp(QMainWindow):

    def __init__(self):
        super().__init__()
        self.original_img  = None   # Orijinal BGR görüntü
        self.processed_img = None   # İşlenmiş BGR görüntü
        self.noisy_img     = None   # Gürültülü sürüm (06 için)
        self.frozen_img    = None   # Dondurulmuş webcam karesi

        # ── Görünmezlik Pelerini ───────────────────────────────────────────────
        self.cloak_bg            = None   # Arka plan karesi
        self.cloak_hsv_samples   = []     # Örneklenen HSV pikseller (çoklu tıklama)
        self.cloak_sampling_mode = False  # Renk örnekleme bekleniyor mu

        # ── Canlı Kamera ───────────────────────────────────────────────────────
        self.live_mode     = False
        self.webcam_thread = None
        self._fps_tick     = 0      # FPS ölçümü için kare sayacı
        self._fps_timer    = None   # QTimer — FPS güncelleme
        self._fps_count    = 0      # son aralıktaki kare sayısı

        self.setWindowTitle("🎨  Görüntü İşleme Stüdyosu  —  PyQt5")
        self.setMinimumSize(1300, 800)
        self.resize(1500, 900)
        self.setStyleSheet(STYLESHEET)

        self._build_ui()
        self._connect_signals()
        # Viewer oluştuktan sonra kalem modunu başlat
        self.viewer_original.set_pen_mode(True)
        self.status("Görüntü yüklemek için 'Aç' düğmesine tıklayın veya dosyayı sürükleyin.")

    # ── UI Kurulumu ───────────────────────────────────────────────────────────

    def _build_ui(self):
        # Araç çubuğu
        toolbar = QToolBar("Araç Çubuğu")
        toolbar.setIconSize(QSize(20, 20))
        toolbar.setMovable(False)
        toolbar.setStyleSheet(f"""
            QToolBar {{
                background: {PANEL_BG};
                border-bottom: 1px solid #2a3a5e;
                padding: 4px 8px;
                spacing: 6px;
            }}
        """)
        self.addToolBar(toolbar)

        self.btn_open = QPushButton("📂  Görüntü Aç")
        self.btn_open.setFixedHeight(36)
        self.btn_save = QPushButton("💾  Kaydet")
        self.btn_save.setFixedHeight(36)
        self.btn_save.setObjectName("btn_green")
        self.btn_reset = QPushButton("🔄  Sıfırla")
        self.btn_reset.setFixedHeight(36)
        self.btn_reset.setObjectName("btn_secondary")

        # Kamera butonu
        self.btn_camera = QPushButton("📷  Kamera Başlat")
        self.btn_camera.setFixedHeight(36)
        self.btn_camera.setObjectName("btn_secondary")
        self.btn_camera.setCheckable(True)
        self.btn_camera.setMinimumWidth(155)

        # FPS etiketi
        self.lbl_fps = QLabel("")
        self.lbl_fps.setStyleSheet(
            f"color: {ACCENT3}; font-weight: bold; font-size: 12px; padding: 0 8px;"
        )

        # Görüntü bilgi etiketi
        self.lbl_info = QLabel("  —  görüntü yüklenmedi  —")
        self.lbl_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 12px; padding: 0 16px;")

        toolbar.addWidget(self.btn_open)
        toolbar.addWidget(self.btn_save)
        toolbar.addWidget(self.btn_reset)
        toolbar.addSeparator()
        toolbar.addWidget(self.btn_camera)
        toolbar.addWidget(self.lbl_fps)
        toolbar.addSeparator()
        toolbar.addWidget(self.lbl_info)

        # Ana düzen
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)

        # ── Sol: Kontrol Paneli ───────────────────────────────────────────────
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFixedWidth(340)
        left_scroll.setStyleSheet(f"background: {DARK_BG}; border: none;")
        left_content = QWidget()
        left_layout = QVBoxLayout(left_content)
        left_layout.setContentsMargins(4, 4, 4, 4)
        left_layout.setSpacing(8)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)

        # Tab 1: Örnekleme + Kuantalama
        tab1 = QWidget()
        t1 = QVBoxLayout(tab1)
        t1.setSpacing(10)
        t1.addWidget(self._build_group_sampling())
        t1.addWidget(self._build_group_quantization())
        t1.addStretch()
        self.tabs.addTab(tab1, "📐 Temel")

        # Tab 2: Renk Uzayları
        tab2 = QWidget()
        t2 = QVBoxLayout(tab2)
        t2.setSpacing(10)
        t2.addWidget(self._build_group_colorspace())
        t2.addStretch()
        self.tabs.addTab(tab2, "🎨 Renk")

        # Tab 3: İyileştirme
        tab3 = QWidget()
        t3 = QVBoxLayout(tab3)
        t3.setSpacing(10)
        t3.addWidget(self._build_group_enhancement())
        t3.addStretch()
        self.tabs.addTab(tab3, "✨ İyileştirme")

        # Tab 4: Filtreleme
        tab4 = QWidget()
        t4 = QVBoxLayout(tab4)
        t4.setSpacing(10)
        t4.addWidget(self._build_group_blur())
        t4.addWidget(self._build_group_noise())
        t4.addStretch()
        self.tabs.addTab(tab4, "🌀 Filtre")

        # Tab 5: Morfoloji
        tab5 = QWidget()
        t5 = QVBoxLayout(tab5)
        t5.setSpacing(10)
        t5.addWidget(self._build_group_morphology())
        t5.addStretch()
        self.tabs.addTab(tab5, "🔷 Morfoloji")

        # Tab 6: Düzenle
        tab6 = QWidget()
        t6 = QVBoxLayout(tab6)
        t6.setSpacing(10)
        t6.addWidget(self._build_group_editing())
        t6.addStretch()
        self.tabs.addTab(tab6, "✂️ Düzenle")

        # Tab 7: Görünmezlik Pelerini
        tab7 = QWidget()
        t7 = QVBoxLayout(tab7)
        t7.setSpacing(10)
        t7.addWidget(self._build_group_cloak())
        t7.addStretch()
        self.tabs.addTab(tab7, "🧙 Pelerin")

        left_layout.addWidget(self.tabs)
        left_scroll.setWidget(left_content)
        main_layout.addWidget(left_scroll)

        # ── Sağ: Görüntü Alanı ───────────────────────────────────────────────
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(6)

        # Görüntü başlık bar
        view_header = QHBoxLayout()
        lbl_orig = QLabel("⬛ Orijinal")
        lbl_orig.setStyleSheet(f"color: {ACCENT2}; font-weight: bold; font-size: 14px; padding: 4px 8px;")
        lbl_proc = QLabel("⬜ Sonuç")
        lbl_proc.setStyleSheet(f"color: {ACCENT}; font-weight: bold; font-size: 14px; padding: 4px 8px;")
        self.lbl_psnr = QLabel("")
        self.lbl_psnr.setStyleSheet(f"color: {ACCENT3}; font-weight: bold; font-size: 13px;")
        self.lbl_psnr.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        view_header.addWidget(lbl_orig)
        view_header.addStretch()
        view_header.addWidget(self.lbl_psnr)
        view_header.addStretch()
        view_header.addWidget(lbl_proc)
        right_layout.addLayout(view_header)

        # Görüntü karşılaştırma
        img_splitter = QSplitter(Qt.Horizontal)
        img_splitter.setHandleWidth(4)
        self.viewer_original  = ImageViewer("Orijinal Görüntü")
        self.viewer_processed = ImageViewer("İşlenmiş Sonuç")
        img_splitter.addWidget(self.viewer_original)
        img_splitter.addWidget(self.viewer_processed)
        img_splitter.setSizes([600, 600])
        right_layout.addWidget(img_splitter)

        # Histogram alanı
        self.lbl_histogram = ImageViewer("Histogram Görünümü")
        self.lbl_histogram.setFixedHeight(140)
        right_layout.addWidget(self.lbl_histogram)

        main_layout.addWidget(right)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

    # ── Grup: Örnekleme (02) ──────────────────────────────────────────────────

    def _build_group_sampling(self):
        g = QGroupBox("📐 Örnekleme (Sampling)  —  02")
        layout = QVBoxLayout(g)
        layout.setSpacing(8)

        self.sld_sample_factor = LabeledSlider(
            "Alt-örnekleme faktörü (1/N)", 1, 16, 1
        )
        layout.addWidget(self.sld_sample_factor)

        interp_row = QHBoxLayout()
        interp_row.addWidget(QLabel("Büyütme yöntemi:"))
        self.cmb_interp = QComboBox()
        self.cmb_interp.addItems([
            "NEAREST (piksel)", "BILINEAR (çift doğrusal)",
            "BICUBIC (çift kübik)", "LANCZOS (en kaliteli)"
        ])
        self.cmb_interp.setCurrentIndex(0)
        interp_row.addWidget(self.cmb_interp)
        layout.addLayout(interp_row)

        self.lbl_sampling_info = QLabel("Faktör: 1  →  Değişiklik yok")
        self.lbl_sampling_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        layout.addWidget(self.lbl_sampling_info)

        btn = QPushButton("▶  Örnekleme Uygula")
        btn.clicked.connect(self.apply_sampling)
        layout.addWidget(btn)
        return g

    # ── Grup: Kuantalama (03) ─────────────────────────────────────────────────

    def _build_group_quantization(self):
        g = QGroupBox("🎛  Kuantalama (Quantization)  —  03")
        layout = QVBoxLayout(g)
        layout.setSpacing(8)

        self.sld_bits = LabeledSlider("Bit derinliği", 1, 8, 8)
        layout.addWidget(self.sld_bits)

        self.lbl_quant_info = QLabel("8-bit  →  256 renk seviyesi  |  Adım: 1")
        self.lbl_quant_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        layout.addWidget(self.lbl_quant_info)

        btn = QPushButton("▶  Kuantalama Uygula")
        btn.clicked.connect(self.apply_quantization)
        layout.addWidget(btn)
        return g

    # ── Grup: Renk Uzayları (04) ──────────────────────────────────────────────

    def _build_group_colorspace(self):
        g = QGroupBox("🎨 Renk Uzayı Görüntüleme  —  04")
        layout = QVBoxLayout(g)
        layout.setSpacing(8)

        lbl1 = QLabel("Renk Uzayı:")
        lbl1.setStyleSheet(f"color: {TEXT_DIM};")
        self.cmb_colorspace = QComboBox()
        self.cmb_colorspace.addItems([
            "RGB (Orijinal)", "Gri Ton (Grayscale)",
            "HSV — H (Renk Tonu)", "HSV — S (Doygunluk)", "HSV — V (Parlaklık)",
            "Lab — L* (Aydınlık)", "Lab — a* (Yeşil↔Kırmızı)", "Lab — b* (Mavi↔Sarı)",
            "RGB — R Kanalı", "RGB — G Kanalı", "RGB — B Kanalı",
        ])
        layout.addWidget(lbl1)
        layout.addWidget(self.cmb_colorspace)

        info_txt = (
            "HSV: Hue-Saturation-Value\n"
            "Lab: algıya uyumlu renk uzayı\n"
            "Her kanal ayrı görüntülenir."
        )
        lbl_info = QLabel(info_txt)
        lbl_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        layout.addWidget(lbl_info)

        btn = QPushButton("▶  Renk Uzayı Uygula")
        btn.clicked.connect(self.apply_colorspace)
        layout.addWidget(btn)
        return g

    # ── Grup: İyileştirme (05) ────────────────────────────────────────────────

    def _build_group_enhancement(self):
        g = QGroupBox("✨ Kontrast İyileştirme  —  05")
        layout = QVBoxLayout(g)
        layout.setSpacing(8)

        lbl = QLabel("Yöntem:")
        lbl.setStyleSheet(f"color: {TEXT_DIM};")
        self.cmb_enhance = QComboBox()
        self.cmb_enhance.addItems([
            "Histogram Eşitleme (Global)",
            "CLAHE (Adaptif)",
        ])
        layout.addWidget(lbl)
        layout.addWidget(self.cmb_enhance)

        # CLAHE parametreleri
        self.sld_clahe_clip = LabeledSlider(
            "CLAHE Clip Limit (×10)", 10, 80, 20
        )
        layout.addWidget(self.sld_clahe_clip)

        tile_row = QHBoxLayout()
        tile_row.addWidget(QLabel("Döşeme Boyutu:"))
        self.spn_tile = QSpinBox()
        self.spn_tile.setRange(2, 32)
        self.spn_tile.setValue(8)
        self.spn_tile.setSingleStep(2)
        tile_row.addWidget(self.spn_tile)
        layout.addLayout(tile_row)

        clahe_info = QLabel("Clip Limit arttıkça kontrast güçlenir;\naşırı artırma gürültüyü de yükseltir.")
        clahe_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        layout.addWidget(clahe_info)

        btn = QPushButton("▶  İyileştirme Uygula")
        btn.clicked.connect(self.apply_enhancement)
        layout.addWidget(btn)
        return g

    # ── Grup: Bulanıklaştırma (06) ────────────────────────────────────────────

    def _build_group_blur(self):
        g = QGroupBox("🌀 Restorasyon Filtreleri  —  06")
        layout = QVBoxLayout(g)
        layout.setSpacing(8)

        lbl = QLabel("Filtre:")
        lbl.setStyleSheet(f"color: {TEXT_DIM};")
        self.cmb_blur = QComboBox()
        self.cmb_blur.addItems([
            "Gaussian Blur", "Median Blur",
            "Gaussian + Bulanık karşılaştır",
        ])
        layout.addWidget(lbl)
        layout.addWidget(self.cmb_blur)

        self.sld_kernel = LabeledSlider(
            "Çekirdek boyutu (tek sayı)", 1, 51, 5, step=2
        )
        layout.addWidget(self.sld_kernel)

        kernel_info = QLabel(
            "Gaussian: Gauss ağırlıklı ortalama\n"
            "Median:   Tuz-biber gürültüsüne daha iyi"
        )
        kernel_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        layout.addWidget(kernel_info)

        btn = QPushButton("▶  Filtre Uygula")
        btn.clicked.connect(self.apply_blur)
        layout.addWidget(btn)
        return g

    # ── Grup: Morfolojik İşlemler (07) ───────────────────────────────────────

    def _build_group_morphology(self):
        g = QGroupBox("🔷 Morfolojik İşlemler  —  07")
        layout = QVBoxLayout(g)
        layout.setSpacing(8)

        # İşlem türü
        lbl_op = QLabel("İşlem:")
        lbl_op.setStyleSheet(f"color: {TEXT_DIM};")
        self.cmb_morph_op = QComboBox()
        self.cmb_morph_op.addItems([
            "Erosion  (Aşındırma)",
            "Dilation  (Genişletme)",
            "Opening  (Açma — Erosion→Dilation)",
            "Closing  (Kapama — Dilation→Erosion)",
            "Gradient  (Dilation − Erosion)",
            "Top Hat  (Orijinal − Opening)",
            "Black Hat  (Closing − Orijinal)",
        ])
        layout.addWidget(lbl_op)
        layout.addWidget(self.cmb_morph_op)

        # Çekirdek tipi
        lbl_shape = QLabel("Çekirdek şekli:")
        lbl_shape.setStyleSheet(f"color: {TEXT_DIM};")
        self.cmb_morph_shape = QComboBox()
        self.cmb_morph_shape.addItems([
            "Dikdörtgen (RECT)",
            "Elips (ELLIPSE)",
            "Çapraz (CROSS)",
        ])
        layout.addWidget(lbl_shape)
        layout.addWidget(self.cmb_morph_shape)

        # Çekirdek boyutu
        self.sld_morph_kernel = LabeledSlider(
            "Çekirdek boyutu (tek sayı)", 1, 31, 5, step=2
        )
        layout.addWidget(self.sld_morph_kernel)

        # Otsu eşikleme
        self.chk_morph_otsu = QCheckBox("Giriş görüntüsüne Otsu eşikleme uygula")
        self.chk_morph_otsu.setChecked(True)
        layout.addWidget(self.chk_morph_otsu)

        morph_info = QLabel(
            "Erosion: küçük beyaz nesneleri yok eder\n"
            "Dilation: beyaz bölgeleri büyütür\n"
            "Opening: ince bağlantıları keser\n"
            "Closing: küçük delikleri doldurur"
        )
        morph_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        layout.addWidget(morph_info)

        btn = QPushButton("▶  Morfoloji Uygula")
        btn.clicked.connect(self.apply_morphology)
        layout.addWidget(btn)
        return g

    # ── Grup: Düzenleme ───────────────────────────────────────────────────────

    # ── Grup: Görünmezlik Pelerini ────────────────────────────────────────────

    def _build_group_cloak(self):
        g = QGroupBox("🧙 Görünmezlik Pelerini")
        layout = QVBoxLayout(g)
        layout.setSpacing(8)

        info = QLabel(
            "1. Kamerayı başlatın\n"
            "2. Çerçeveden çıkın → 'Arka Planı Kaydet'\n"
            "3. Montu giyip girin → 'Örneklemeyi Başlat'\n"
            "4. Montun gölge / orta / parlak kısımlarına\n"
            "   3-5 kez tıklayın → 'Örneklemeyi Durdur'"
        )
        info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        layout.addWidget(info)

        self.btn_cloak_bg = QPushButton("📷  Arka Planı Kaydet")
        self.btn_cloak_bg.setObjectName("btn_secondary")
        self.btn_cloak_bg.clicked.connect(self.save_cloak_bg)
        layout.addWidget(self.btn_cloak_bg)

        self.lbl_cloak_bg_status = QLabel("⚠  Arka plan henüz kaydedilmedi.")
        self.lbl_cloak_bg_status.setStyleSheet(f"color: {ACCENT}; font-size: 11px;")
        layout.addWidget(self.lbl_cloak_bg_status)

        d = QFrame(); d.setObjectName("divider"); layout.addWidget(d)

        # ── Renk Örnekleme ───────────────────────────────────────────────────
        t1 = QLabel("Renk Örnekleme  (Çoklu Tıklama)")
        t1.setObjectName("section_title"); layout.addWidget(t1)

        self.sld_cloak_sample_r = LabeledSlider("Örnekleme yarıçapı (px)", 5, 80, 35)
        layout.addWidget(self.sld_cloak_sample_r)

        self.btn_cloak_sample = QPushButton("🎯  Örneklemeyi Başlat")
        self.btn_cloak_sample.setObjectName("btn_secondary")
        self.btn_cloak_sample.setCheckable(True)
        self.btn_cloak_sample.clicked.connect(self.toggle_cloak_sample)
        layout.addWidget(self.btn_cloak_sample)

        self.lbl_cloak_color = QLabel("⚠  Henüz örnek alınmadı.")
        self.lbl_cloak_color.setStyleSheet(f"color: {ACCENT}; font-size: 11px;")
        layout.addWidget(self.lbl_cloak_color)

        self.btn_cloak_clear = QPushButton("🗑  Örnekleri Temizle")
        self.btn_cloak_clear.setObjectName("btn_secondary")
        self.btn_cloak_clear.clicked.connect(self.clear_cloak_samples)
        layout.addWidget(self.btn_cloak_clear)

        d2 = QFrame(); d2.setObjectName("divider"); layout.addWidget(d2)

        # ── HSV Renk Toleransı ───────────────────────────────────────────────
        t2 = QLabel("HSV Toleransı  (%5–%95 percentile + ek)")
        t2.setObjectName("section_title"); layout.addWidget(t2)

        self.sld_cloak_h_tol = LabeledSlider("Renk (H) ek ±",        0, 30,  8)
        self.sld_cloak_s_tol = LabeledSlider("Doygunluk (S) ek",      0, 80, 30)
        self.sld_cloak_v_tol = LabeledSlider("Parlaklık (V) ek",      0, 80, 40)
        self.sld_cloak_fg_thresh = LabeledSlider("Ön plan fark eşiği", 5, 60, 18)
        layout.addWidget(self.sld_cloak_h_tol)
        layout.addWidget(self.sld_cloak_s_tol)
        layout.addWidget(self.sld_cloak_v_tol)
        layout.addWidget(self.sld_cloak_fg_thresh)

        d3 = QFrame(); d3.setObjectName("divider"); layout.addWidget(d3)

        # ── Sobel Kenar Tespiti ──────────────────────────────────────────────
        t3 = QLabel("🔬 Sobel Kenar Tespiti")
        t3.setObjectName("section_title"); layout.addWidget(t3)

        sobel_info = QLabel(
            "Arka plan farkı üzerinde X+Y gradyanı hesaplar.\n"
            "Mont sınırlarını piksel düzeyinde tespit eder."
        )
        sobel_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 10px;")
        layout.addWidget(sobel_info)

        row_sk = QHBoxLayout()
        row_sk.addWidget(QLabel("Kernel:"))
        self.cmb_sobel_k = QComboBox()
        self.cmb_sobel_k.addItems(["3", "5", "7"])
        self.cmb_sobel_k.setCurrentIndex(0)
        row_sk.addWidget(self.cmb_sobel_k)
        layout.addLayout(row_sk)

        self.sld_sobel_thresh = LabeledSlider("Sobel büyüklük eşiği", 5, 150, 30)
        layout.addWidget(self.sld_sobel_thresh)

        d4 = QFrame(); d4.setObjectName("divider"); layout.addWidget(d4)

        # ── Canny Kenar Tespiti ──────────────────────────────────────────────
        t4 = QLabel("🔬 Canny Kenar Tespiti")
        t4.setObjectName("section_title"); layout.addWidget(t4)

        canny_info = QLabel(
            "Çift eşikli histerezis filtresiyle temiz, ince\n"
            "kenarlar üretir — kontur kapatma için kullanılır."
        )
        canny_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 10px;")
        layout.addWidget(canny_info)

        self.sld_canny_lo = LabeledSlider("Canny alt eşik (T1)", 5,  150,  30)
        self.sld_canny_hi = LabeledSlider("Canny üst eşik (T2)", 20, 300, 100)
        layout.addWidget(self.sld_canny_lo)
        layout.addWidget(self.sld_canny_hi)

        d5 = QFrame(); d5.setObjectName("divider"); layout.addWidget(d5)

        # ── Kontur Filtreleme ────────────────────────────────────────────────
        t5 = QLabel("Kontur Filtreleme")
        t5.setObjectName("section_title"); layout.addWidget(t5)

        self.sld_cloak_min_area  = LabeledSlider("Min. kontur alanı (px²)",  100, 8000, 800)
        self.sld_cloak_color_ratio = LabeledSlider("Min. renk oranı (%)",     5,   80,   25)
        layout.addWidget(self.sld_cloak_min_area)
        layout.addWidget(self.sld_cloak_color_ratio)

        d6 = QFrame(); d6.setObjectName("divider"); layout.addWidget(d6)

        # ── Morfoloji Pipeline ────────────────────────────────────────────────
        t6 = QLabel("Morfoloji Pipeline")
        t6.setObjectName("section_title"); layout.addWidget(t6)

        morph_info = QLabel(
            "Erosion  → izole piksel gürültüsünü yok eder\n"
            "Opening  → ince saçakları / spekkelleri temizler\n"
            "Closing  → pelerin içi delikleri doldurur\n"
            "Dilation → kenarları genişletir"
        )
        morph_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 10px;")
        layout.addWidget(morph_info)

        self.sld_cloak_kernel = LabeledSlider("Çekirdek boyutu", 3, 21, 7, step=2)
        self.sld_cloak_erode  = LabeledSlider("Erosion tekrarı",  0, 5, 1)
        self.sld_cloak_open   = LabeledSlider("Opening tekrarı",  0, 5, 2)
        self.sld_cloak_close  = LabeledSlider("Closing tekrarı",  0, 5, 3)
        self.sld_cloak_dilate = LabeledSlider("Dilation tekrarı", 0, 5, 3)
        layout.addWidget(self.sld_cloak_kernel)
        layout.addWidget(self.sld_cloak_erode)
        layout.addWidget(self.sld_cloak_open)
        layout.addWidget(self.sld_cloak_close)
        layout.addWidget(self.sld_cloak_dilate)

        d7 = QFrame(); d7.setObjectName("divider"); layout.addWidget(d7)
        self.sld_cloak_blur = LabeledSlider("Kenar Yumuşatma (Gaussian)", 1, 31, 9, step=2)
        layout.addWidget(self.sld_cloak_blur)

        return g

    def _build_group_editing(self):
        g = QGroupBox("✂️ Alan Düzenleme && Kırpma")
        layout = QVBoxLayout(g)
        layout.setSpacing(8)

        # ── Mod seçimi ──────────────────────────────────────────────────────
        mode_row = QHBoxLayout()
        self.btn_mode_pen  = QPushButton("✏️  Kalem")
        self.btn_mode_rect = QPushButton("▭  Dikdörtgen")
        for b in (self.btn_mode_pen, self.btn_mode_rect):
            b.setCheckable(True)
            b.setObjectName("btn_secondary")
            b.setFixedHeight(30)
        self.btn_mode_pen.setChecked(True)   # varsayılan: kalem
        self.btn_mode_pen.clicked.connect(lambda: self._set_edit_mode("pen"))
        self.btn_mode_rect.clicked.connect(lambda: self._set_edit_mode("rect"))
        mode_row.addWidget(self.btn_mode_pen)
        mode_row.addWidget(self.btn_mode_rect)
        layout.addLayout(mode_row)

        # ── Fırça boyutu (kalem modunda görünür) ────────────────────────────
        self.sld_brush = LabeledSlider("Fırça boyutu", 2, 60, 15)
        layout.addWidget(self.sld_brush)

        self.btn_clear_mask = QPushButton("🗑  Maskeyi Temizle")
        self.btn_clear_mask.setObjectName("btn_secondary")
        layout.addWidget(self.btn_clear_mask)

        divider = QFrame()
        divider.setObjectName("divider")
        layout.addWidget(divider)

        # ── Webcam dondurma ──────────────────────────────────────────────────
        self.btn_freeze = QPushButton("📸  Kareyi Dondur")
        self.btn_freeze.setObjectName("btn_secondary")
        self.btn_freeze.setCheckable(True)
        self.btn_freeze.clicked.connect(self.toggle_freeze)
        layout.addWidget(self.btn_freeze)

        self.lbl_freeze_hint = QLabel("")
        self.lbl_freeze_hint.setStyleSheet(
            f"color: {ACCENT3}; font-size: 10px; font-style: italic;"
        )
        layout.addWidget(self.lbl_freeze_hint)

        divider2 = QFrame()
        divider2.setObjectName("divider")
        layout.addWidget(divider2)

        # ── İşlem butonları ──────────────────────────────────────────────────
        self.btn_crop = QPushButton("✂️  Seçili Alanı Kırp  (Dikdörtgen)")
        self.btn_crop.setObjectName("btn_secondary")
        self.btn_crop.clicked.connect(self.apply_crop)
        layout.addWidget(self.btn_crop)

        self.btn_delete = QPushButton("🧹  Kalem Alanını Sil  (Hist. Eşit.)")
        self.btn_delete.clicked.connect(self.apply_delete)
        layout.addWidget(self.btn_delete)

        del_info = QLabel(
            "Silme: çizilen bölgeyi inpaint ile doldurur\n"
            "ve çevre histogramına CDF eşitlemesi yapar."
        )
        del_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 10px; font-style: italic;")
        layout.addWidget(del_info)

        return g

    def _set_edit_mode(self, mode: str):
        is_pen = (mode == "pen")
        self.btn_mode_pen.setChecked(is_pen)
        self.btn_mode_rect.setChecked(not is_pen)
        self.sld_brush.setVisible(is_pen)
        self.btn_clear_mask.setVisible(is_pen)
        self.viewer_original.set_pen_mode(is_pen)

    # ── Grup: Gürültü ─────────────────────────────────────────────────────────

    def _build_group_noise(self):
        g = QGroupBox("📶 Yapay Gürültü Ekle")
        layout = QVBoxLayout(g)
        layout.setSpacing(8)

        lbl = QLabel("Gürültü türü:")
        lbl.setStyleSheet(f"color: {TEXT_DIM};")
        self.cmb_noise = QComboBox()
        self.cmb_noise.addItems([
            "Gaussian Gürültü",
            "Tuz-Biber Gürültüsü",
        ])
        layout.addWidget(lbl)
        layout.addWidget(self.cmb_noise)

        self.sld_noise_strength = LabeledSlider(
            "Gürültü şiddeti", 1, 80, 20
        )
        layout.addWidget(self.sld_noise_strength)

        noise_info = QLabel(
            "Gürültü ekleyerek filtrelerin\n"
            "etkisini karşılaştırabilirsiniz."
        )
        noise_info.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        layout.addWidget(noise_info)

        btn = QPushButton("▶  Gürültü Ekle")
        btn.clicked.connect(self.apply_noise)
        layout.addWidget(btn)
        return g

    # ── Webcam Dondurma ───────────────────────────────────────────────────────

    def toggle_freeze(self, checked: bool):
        if checked:
            if self.original_img is None:
                self.btn_freeze.setChecked(False)
                return
            self.frozen_img = self.original_img.copy()
            self.btn_freeze.setText("▶  Devam Et")
            self.lbl_freeze_hint.setText("❄  Donduruldu — alan seçip işlem yapabilirsiniz.")
            self.status("Kare donduruldu. Alan seçip Kırp veya Sil uygulayın.")
        else:
            self.frozen_img = None
            self.btn_freeze.setText("📸  Kareyi Dondur")
            self.lbl_freeze_hint.setText("")
            self.status("Canlı yayın devam ediyor.")

    # ── Görünmezlik Pelerini Metodları ───────────────────────────────────────

    def save_cloak_bg(self):
        """Mevcut kareyi arka plan olarak kaydeder."""
        if self.original_img is None:
            QMessageBox.warning(self, "Uyarı", "Kamerayı başlatın ve çerçeveden çıkın, sonra kaydedin.")
            return
        self.cloak_bg = self.original_img.copy()
        self.lbl_cloak_bg_status.setText("✅  Arka plan kaydedildi.")
        self.lbl_cloak_bg_status.setStyleSheet(f"color: {ACCENT3}; font-size: 11px;")
        self.status("Arka plan kaydedildi. Montu giyip 'Rengi Örnekle'ye tıklayın.")

    def toggle_cloak_sample(self, checked: bool):
        """Renk örnekleme modunu açıp kapar."""
        self.cloak_sampling_mode = checked
        if checked:
            self.btn_cloak_sample.setText("⏹  Örneklemeyi Durdur")
            self.viewer_original.setCursor(Qt.CrossCursor)
            self.status("Montun farklı bölgelerine (gölge, orta, parlak) tıklayın.")
        else:
            self.btn_cloak_sample.setText("🎯  Örneklemeyi Başlat")
            self.viewer_original.setCursor(Qt.ArrowCursor)
            n = len(self.cloak_hsv_samples)
            self.status(f"Örnekleme tamamlandı — {n} piksel örneklendi.")

    def clear_cloak_samples(self):
        """Tüm renk örneklerini sıfırlar."""
        self.cloak_hsv_samples = []
        self.lbl_cloak_color.setText("⚠  Henüz örnek alınmadı.")
        self.lbl_cloak_color.setStyleSheet(f"color: {ACCENT}; font-size: 11px;")
        self.status("Örnekler temizlendi.")

    def _on_cloak_pixel_clicked(self, x: int, y: int):
        """Tıklanan nokta etrafındaki bölgeyi örnekler — çoklu tıklama destekli."""
        if not self.cloak_sampling_mode or self.original_img is None:
            return

        h_img, w_img = self.original_img.shape[:2]
        r = self.sld_cloak_sample_r.value()

        # Bölge sınırları
        y1 = max(0, y - r);  y2 = min(h_img, y + r)
        x1 = max(0, x - r);  x2 = min(w_img, x + r)

        hsv_frame = cv2.cvtColor(self.original_img, cv2.COLOR_BGR2HSV)
        patch = hsv_frame[y1:y2, x1:x2].reshape(-1, 3)  # (N, 3)

        # Aykırı değerleri atmak için S ve V'ye göre filtrele (çok düşük S = gri/siyah)
        s_vals = patch[:, 1].astype(int)
        valid  = s_vals > 15   # minimum doygunluk — griye kaçan pikselleri ele
        patch  = patch[valid]

        if patch.shape[0] == 0:
            self.status("Bölgede yeterli renkli piksel bulunamadı, başka yere tıklayın.")
            return

        self.cloak_hsv_samples.extend(patch.tolist())
        n = len(self.cloak_hsv_samples)

        # Anlık istatistik göster
        arr   = np.array(self.cloak_hsv_samples)
        h_med = int(np.median(arr[:, 0]))
        s_med = int(np.median(arr[:, 1]))
        v_med = int(np.median(arr[:, 2]))
        self.lbl_cloak_color.setText(
            f"✅  {n} piksel  |  H≈{h_med}  S≈{s_med}  V≈{v_med}"
        )
        self.lbl_cloak_color.setStyleSheet(f"color: {ACCENT3}; font-size: 11px;")
        self.status(f"Örnek eklendi: {patch.shape[0]} piksel — toplam {n}")

    def _apply_cloak(self, frame: np.ndarray) -> np.ndarray:
        """
        Sobel + Canny Kontur Segmentasyonu ile Pelerin Efekti.

        Pipeline:
          1.  Arka plan farkı (absdiff)
          2.  Sobel  → gradyan büyüklüğü → kenar haritası
          3.  Canny  → histerezis kenar tespiti
          4.  OR(Sobel, Canny) → birleşik kenar haritası
          5.  Kenar kapatma (morph close) → kapalı konturlar
          6.  findContours → tüm bölge sınırlarını bul
          7.  HSV percentile renk maskesi
          8.  Kontur filtresi: alan >= min_area ve renk_oranı >= min_ratio
          9.  Seçili konturları doldur → ham pelerin maskesi
          10. Morfoloji (Erosion → Opening → Closing → Dilation)
          11. Gaussian blur → alfa geçiş yumuşatma
          12. Alpha blend (maske=255 → arka plan, 0 → kamera)
        """
        bg = self.cloak_bg
        if bg.shape != frame.shape:
            bg = cv2.resize(bg, (frame.shape[1], frame.shape[0]))

        # ── 1. Arka plan farkı ────────────────────────────────────────────────
        diff      = cv2.absdiff(frame, bg)
        diff_gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)

        # Ön plan maskesi (kaba): fark eşiğinin üzerindeki pikseller
        fg_thresh = self.sld_cloak_fg_thresh.value()
        _, fg_mask = cv2.threshold(diff_gray, fg_thresh, 255, cv2.THRESH_BINARY)

        # ── 2. Sobel kenar tespiti (arka plan farkı üzerinde) ─────────────────
        sobel_k = int(self.cmb_sobel_k.currentText())   # 3, 5 veya 7
        f32     = diff_gray.astype(np.float32)
        sx      = cv2.Sobel(f32, cv2.CV_32F, 1, 0, ksize=sobel_k)
        sy      = cv2.Sobel(f32, cv2.CV_32F, 0, 1, ksize=sobel_k)
        sobel_mag = np.sqrt(sx ** 2 + sy ** 2)
        sobel_norm = cv2.normalize(sobel_mag, None, 0, 255,
                                   cv2.NORM_MINMAX).astype(np.uint8)
        _, sobel_edge = cv2.threshold(sobel_norm,
                                      self.sld_sobel_thresh.value(),
                                      255, cv2.THRESH_BINARY)

        # ── 3. Canny kenar tespiti (arka plan farkı üzerinde) ─────────────────
        canny_lo   = self.sld_canny_lo.value()
        canny_hi   = self.sld_canny_hi.value()
        canny_edge = cv2.Canny(diff_gray, canny_lo, canny_hi)

        # ── 4. Sobel + Canny birleştir ────────────────────────────────────────
        edge_map = cv2.bitwise_or(sobel_edge, canny_edge)

        # ── 5. Kenar konturlarını kapat ───────────────────────────────────────
        # Küçük boşlukları kapat → kapalı kapalı bölgeler oluşsun
        k3     = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        closed = cv2.morphologyEx(edge_map, cv2.MORPH_CLOSE, k3, iterations=3)
        # Kenar bölgesiyle ön plan maskesini birleştir
        closed = cv2.bitwise_or(closed, fg_mask)

        # ── 6. Konturları bul ─────────────────────────────────────────────────
        contours, _ = cv2.findContours(closed,
                                       cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)

        # ── 7. HSV renk maskesi (percentile tabanlı) ──────────────────────────
        arr   = np.array(self.cloak_hsv_samples, dtype=np.float32)
        h_arr, s_arr, v_arr = arr[:, 0], arr[:, 1], arr[:, 2]

        h_e = self.sld_cloak_h_tol.value()
        s_e = self.sld_cloak_s_tol.value()
        v_e = self.sld_cloak_v_tol.value()

        h_lo = int(np.percentile(h_arr,  5)) - h_e
        h_hi = int(np.percentile(h_arr, 95)) + h_e
        s_lo = max(0, int(np.percentile(s_arr,  5)) - s_e)
        v_lo = max(0, int(np.percentile(v_arr,  5)) - v_e)

        hsv    = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower  = np.array([max(0,   h_lo), s_lo, v_lo], np.uint8)
        upper  = np.array([min(179, h_hi), 255,  255 ], np.uint8)
        color_mask = cv2.inRange(hsv, lower, upper)

        if h_lo < 0:
            l2 = np.array([180 + h_lo, s_lo, v_lo], np.uint8)
            color_mask = cv2.bitwise_or(color_mask,
                         cv2.inRange(hsv, l2, np.array([179, 255, 255], np.uint8)))
        elif h_hi > 179:
            u2 = np.array([h_hi - 180, 255, 255], np.uint8)
            color_mask = cv2.bitwise_or(color_mask,
                         cv2.inRange(hsv, np.array([0, s_lo, v_lo], np.uint8), u2))

        # ── 8-9. Kontur filtresi ve doldurma ──────────────────────────────────
        min_area  = self.sld_cloak_min_area.value()
        min_ratio = self.sld_cloak_color_ratio.value() / 100.0
        h_img, w_img = frame.shape[:2]
        cloak_mask   = np.zeros((h_img, w_img), dtype=np.uint8)

        for cnt in contours:
            if cv2.contourArea(cnt) < min_area:
                continue                          # çok küçük → atla

            # Konturu geçici doldur
            tmp = np.zeros((h_img, w_img), dtype=np.uint8)
            cv2.drawContours(tmp, [cnt], -1, 255, cv2.FILLED)

            # İçindeki piksellerin kaçı mont rengiyle eşleşiyor?
            pixels_in = tmp > 0
            total     = int(pixels_in.sum())
            if total == 0:
                continue
            color_hit = int(np.logical_and(color_mask > 0, pixels_in).sum())
            if color_hit / total >= min_ratio:
                cloak_mask = cv2.bitwise_or(cloak_mask, tmp)

        # ── 10. Morfoloji pipeline ────────────────────────────────────────────
        ks     = self.sld_cloak_kernel.value()
        ks     = ks if ks % 2 == 1 else ks + 1
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ks, ks))

        erode_it = self.sld_cloak_erode.value()
        if erode_it > 0:
            cloak_mask = cv2.erode(cloak_mask, kernel, iterations=erode_it)

        open_it = self.sld_cloak_open.value()
        if open_it > 0:
            cloak_mask = cv2.morphologyEx(cloak_mask, cv2.MORPH_OPEN,
                                          kernel, iterations=open_it)

        close_it = self.sld_cloak_close.value()
        if close_it > 0:
            cloak_mask = cv2.morphologyEx(cloak_mask, cv2.MORPH_CLOSE,
                                          kernel, iterations=close_it)

        dilate_it = self.sld_cloak_dilate.value()
        if dilate_it > 0:
            cloak_mask = cv2.dilate(cloak_mask, kernel, iterations=dilate_it)

        # ── 11. Gaussian blur ─────────────────────────────────────────────────
        blur_k = self.sld_cloak_blur.value()
        if blur_k > 1:
            blur_k = blur_k if blur_k % 2 == 1 else blur_k + 1
            cloak_mask = cv2.GaussianBlur(cloak_mask, (blur_k, blur_k), 0)

        # ── 12. Alpha harmanlama ──────────────────────────────────────────────
        alpha  = cloak_mask.astype(np.float32) / 255.0
        alpha3 = np.stack([alpha, alpha, alpha], axis=2)
        result = (bg.astype(np.float32)    * alpha3
                + frame.astype(np.float32) * (1.0 - alpha3))
        return result.astype(np.uint8)

    # ── Sinyal Bağlantıları ───────────────────────────────────────────────────

    def _connect_signals(self):
        self.btn_open.clicked.connect(self.open_image)
        self.btn_save.clicked.connect(self.save_image)
        self.btn_reset.clicked.connect(self.reset_image)
        self.btn_camera.clicked.connect(self.toggle_camera)

        # Bit slider güncelle
        self.sld_bits.valueChanged.connect(self._update_quant_info)
        self.sld_sample_factor.valueChanged.connect(self._update_sample_info)

        # Düzenleme paneli — viewer_original burada hazır
        self.sld_brush.valueChanged.connect(
            lambda v: self.viewer_original.set_pen_radius(v)
        )
        self.btn_clear_mask.clicked.connect(self.viewer_original.clear_pen_mask)

        # Pelerin — piksel örnekleme
        self.viewer_original.pixel_clicked.connect(self._on_cloak_pixel_clicked)

    # ── Durum Güncellemeleri ──────────────────────────────────────────────────

    def _update_quant_info(self, bits):
        levels = 2 ** bits
        step = 256 // levels
        self.lbl_quant_info.setText(
            f"{bits}-bit  →  {levels} renk seviyesi  |  Adım: {step}"
        )

    def _update_sample_info(self, factor):
        if self.original_img is not None:
            h, w = self.original_img.shape[:2]
            if factor == 1:
                self.lbl_sampling_info.setText("Faktör: 1  →  Değişiklik yok")
            else:
                self.lbl_sampling_info.setText(
                    f"Faktör: 1/{factor}  →  {w//factor}×{h//factor}  → {w}×{h}"
                )
        else:
            self.lbl_sampling_info.setText(f"Faktör: 1/{factor}")

    # ── Dosya İşlemleri ───────────────────────────────────────────────────────

    def open_image(self):
        self._stop_camera()          # Kamera açıksa kapat
        path, _ = QFileDialog.getOpenFileName(
            self, "Görüntü Aç", "",
            "Görüntüler (*.jpg *.jpeg *.png *.bmp *.tiff *.tif *.webp)"
        )
        if not path:
            return
        img = cv2.imread(path)
        if img is None:
            QMessageBox.warning(self, "Hata", f"Görüntü yüklenemedi:\n{path}")
            return
        self.original_img  = img
        self.processed_img = img.copy()
        self.noisy_img     = None
        self._display_images()
        h, w, ch = img.shape if len(img.shape) == 3 else (*img.shape, 1)
        self.lbl_info.setText(
            f"  {os.path.basename(path)}  |  {w}×{h}  |  {ch} kanal  |  {img.dtype}"
        )
        self._update_sample_info(self.sld_sample_factor.value())
        self.status(f"Görüntü yüklendi: {path}")

    def save_image(self):
        if self.processed_img is None:
            self.status("Kaydedilecek görüntü yok.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Görüntüyü Kaydet", "sonuc.png",
            "PNG (*.png);;JPEG (*.jpg);;BMP (*.bmp)"
        )
        if not path:
            return
        cv2.imwrite(path, self.processed_img)
        self.status(f"Kaydedildi: {path}")

    def reset_image(self):
        if self.original_img is None:
            return
        self.processed_img = self.original_img.copy()
        self.noisy_img     = None
        self._display_images()
        self.lbl_psnr.setText("")
        self.status("Sıfırlandı — orijinal görüntü geri yüklendi.")

    # ── Görüntü Gösterimi ─────────────────────────────────────────────────────

    def _display_images(self):
        self.viewer_original.set_image(self.original_img)
        self.viewer_processed.set_image(self.processed_img)
        self._draw_histogram()
        if self.original_img is not None and self.processed_img is not None:
            try:
                orig_g = cv2.cvtColor(self.original_img,  cv2.COLOR_BGR2GRAY) \
                         if len(self.original_img.shape) == 3 else self.original_img
                proc_g = cv2.cvtColor(self.processed_img, cv2.COLOR_BGR2GRAY) \
                         if len(self.processed_img.shape) == 3 else self.processed_img
                p = psnr(orig_g, proc_g)
                if np.isinf(p):
                    self.lbl_psnr.setText("PSNR: ∞ (Aynı)")
                else:
                    self.lbl_psnr.setText(f"PSNR: {p:.2f} dB")
            except Exception:
                self.lbl_psnr.setText("")

    def _draw_histogram(self):
        """RGB kanal histogramını küçük panele çizer."""
        img = self.processed_img if self.processed_img is not None else self.original_img
        if img is None:
            return

        ph = 140
        pw = max(self.lbl_histogram.width(), 600)

        # Çizim yüzeyi
        canvas = np.zeros((ph, pw, 3), dtype=np.uint8)
        canvas[:] = [13, 17, 39]  # #0d1127

        if len(img.shape) == 2:
            channels = [(img, (200, 200, 200))]
        else:
            b, g, r = cv2.split(img)
            channels = [(b, (66, 165, 245)), (g, (102, 187, 106)), (r, (239, 83, 80))]

        for ch, color in channels:
            hist = cv2.calcHist([ch], [0], None, [256], [0, 256]).flatten()
            max_h = hist.max()
            if max_h == 0:
                continue
            for x in range(256):
                bar_h = int((hist[x] / max_h) * (ph - 20))
                x_pos = int(x / 256 * pw)
                cv2.line(canvas, (x_pos, ph - 10), (x_pos, ph - 10 - bar_h),
                         color, max(1, pw // 260))

        # Başlık
        cv2.putText(canvas, "Piksel Yogunluk Histogrami",
                    (10, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 170, 200), 1)

        # Efsane
        for i, (label, color) in enumerate([
            ("B", (66, 165, 245)), ("G", (102, 187, 106)), ("R", (239, 83, 80))
        ]):
            x_pos = pw - 80 + i * 25
            cv2.circle(canvas, (x_pos, 12), 5, color, -1)
            cv2.putText(canvas, label, (x_pos - 3, 26),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.35, color, 1)

        pix = numpy_to_qpixmap(canvas)
        self.lbl_histogram.setPixmap(pix)

    # ── Algoritma Uygulamaları ────────────────────────────────────────────────

    def _check_image(self) -> bool:
        if self.original_img is None:
            QMessageBox.information(self, "Bilgi", "Lütfen önce bir görüntü yükleyin.")
            return False
        return True

    # 02 — Örnekleme
    def apply_sampling(self):
        if not self._check_image():
            return
        factor = self.sld_sample_factor.value()
        interp_map = {
            0: cv2.INTER_NEAREST,
            1: cv2.INTER_LINEAR,
            2: cv2.INTER_CUBIC,
            3: cv2.INTER_LANCZOS4,
        }
        interp = interp_map[self.cmb_interp.currentIndex()]
        interp_names = ["NEAREST", "BILINEAR", "BICUBIC", "LANCZOS"]
        h, w = self.original_img.shape[:2]

        if factor == 1:
            self.processed_img = self.original_img.copy()
            self.status("Faktör 1 — değişiklik yok.")
        else:
            small = cv2.resize(self.original_img, (w // factor, h // factor),
                               interpolation=cv2.INTER_NEAREST)
            big   = cv2.resize(small, (w, h), interpolation=interp)
            self.processed_img = big
            self.status(
                f"Örnekleme: 1/{factor}  →  {w//factor}×{h//factor}  → {w}×{h}"
                f"  |  Büyütme: {interp_names[self.cmb_interp.currentIndex()]}"
            )
        self._display_images()

    # 03 — Kuantalama
    def apply_quantization(self):
        if not self._check_image():
            return
        bits = self.sld_bits.value()
        levels = 2 ** bits
        step   = 256 // levels

        if len(self.original_img.shape) == 3:
            quant = (self.original_img // step) * step
        else:
            quant = (self.original_img // step) * step

        self.processed_img = quant.astype(np.uint8)
        self.status(
            f"Kuantalama: {bits}-bit  |  {levels} renk seviyesi  |  Adım: {step}"
        )
        self._display_images()

    # 04 — Renk Uzayları
    def apply_colorspace(self):
        if not self._check_image():
            return
        idx = self.cmb_colorspace.currentIndex()
        img = self.original_img

        channel_maps = {
            0: ("RGB (Orijinal)",         lambda i: i),
            1: ("Gri Ton",                lambda i: cv2.cvtColor(i, cv2.COLOR_BGR2GRAY)),
            2: ("HSV — H (Renk Tonu)",    lambda i: cv2.cvtColor(i, cv2.COLOR_BGR2HSV)[:, :, 0]),
            3: ("HSV — S (Doygunluk)",    lambda i: cv2.cvtColor(i, cv2.COLOR_BGR2HSV)[:, :, 1]),
            4: ("HSV — V (Parlaklık)",    lambda i: cv2.cvtColor(i, cv2.COLOR_BGR2HSV)[:, :, 2]),
            5: ("Lab — L* (Aydınlık)",    lambda i: cv2.cvtColor(i, cv2.COLOR_BGR2Lab)[:, :, 0]),
            6: ("Lab — a* (Yeşil↔Kırmızı)", lambda i: cv2.cvtColor(i, cv2.COLOR_BGR2Lab)[:, :, 1]),
            7: ("Lab — b* (Mavi↔Sarı)",   lambda i: cv2.cvtColor(i, cv2.COLOR_BGR2Lab)[:, :, 2]),
            8: ("RGB — R Kanalı",         lambda i: cv2.split(cv2.cvtColor(i, cv2.COLOR_BGR2RGB))[0]),
            9: ("RGB — G Kanalı",         lambda i: cv2.split(cv2.cvtColor(i, cv2.COLOR_BGR2RGB))[1]),
            10:("RGB — B Kanalı",         lambda i: cv2.split(i)[0]),
        }

        name, func = channel_maps[idx]
        result = func(img)
        # Tek kanallı sonuçları BGR'ye çevir (gösterim için)
        if len(result.shape) == 2:
            result = cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)
        self.processed_img = result
        self.status(f"Renk uzayı: {name}")
        self._display_images()

    # 05 — İyileştirme
    def apply_enhancement(self):
        if not self._check_image():
            return
        method = self.cmb_enhance.currentIndex()

        # Griye çevir → işle → BGR'ye geri dön
        gray = cv2.cvtColor(self.original_img, cv2.COLOR_BGR2GRAY)

        if method == 0:
            # Histogram Eşitleme (Global)
            eq = cv2.equalizeHist(gray)
            self.processed_img = cv2.cvtColor(eq, cv2.COLOR_GRAY2BGR)
            self.status("Histogram Eşitleme (Global) uygulandı.")

        else:
            # CLAHE
            clip  = self.sld_clahe_clip.value() / 10.0
            tile  = self.spn_tile.value()
            clahe = cv2.createCLAHE(clipLimit=clip, tileGridSize=(tile, tile))
            eq    = clahe.apply(gray)
            self.processed_img = cv2.cvtColor(eq, cv2.COLOR_GRAY2BGR)
            self.status(
                f"CLAHE uygulandı  |  clipLimit={clip:.1f}  |  döşeme={tile}×{tile}"
            )
        self._display_images()

    # 06 — Filtreler
    def apply_blur(self):
        if not self._check_image():
            return
        method = self.cmb_blur.currentIndex()
        k = self.sld_kernel.value()
        if k % 2 == 0:
            k += 1  # Çift ise tek yap

        # Kaynak görüntü: gürültülü varsa onu kullan
        src = self.noisy_img if self.noisy_img is not None else self.original_img

        if method == 0:
            result = cv2.GaussianBlur(src, (k, k), 0)
            self.processed_img = result
            self.status(f"Gaussian Blur  |  çekirdek: {k}×{k}")

        elif method == 1:
            result = cv2.medianBlur(src, k)
            self.processed_img = result
            self.status(f"Median Blur  |  çekirdek: {k}×{k}")

        else:
            # Yan yana karşılaştırma: Gaussian vs Median
            gauss  = cv2.GaussianBlur(src, (k, k), 0)
            median = cv2.medianBlur(src, k)
            # Yan yana koy
            h = min(gauss.shape[0], median.shape[0])
            side = np.hstack([
                cv2.resize(gauss,  (gauss.shape[1],  h)),
                cv2.resize(median, (median.shape[1], h))
            ])
            self.processed_img = side
            self.status(
                f"Gaussian vs Median karşılaştırma  |  çekirdek: {k}×{k}"
            )

        self._display_images()

    # 07 — Morfolojik İşlemler
    def apply_morphology(self):
        if not self._check_image():
            return

        k = self.sld_morph_kernel.value()
        if k % 2 == 0:
            k += 1  # Çift ise tek yap

        shape_map = {
            0: cv2.MORPH_RECT,
            1: cv2.MORPH_ELLIPSE,
            2: cv2.MORPH_CROSS,
        }
        shape_names = ["RECT", "ELLIPSE", "CROSS"]
        kernel_shape = shape_map[self.cmb_morph_shape.currentIndex()]
        kernel = cv2.getStructuringElement(kernel_shape, (k, k))

        # Giriş hazırla
        gray = cv2.cvtColor(self.original_img, cv2.COLOR_BGR2GRAY)
        if self.chk_morph_otsu.isChecked():
            _, src = cv2.threshold(gray, 0, 255,
                                   cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            otsu_note = "  (Otsu eşikli)"
        else:
            src = gray
            otsu_note = ""

        op_idx = self.cmb_morph_op.currentIndex()
        op_map = [
            ("Erosion",   lambda s, kk: cv2.erode(s, kk)),
            ("Dilation",  lambda s, kk: cv2.dilate(s, kk)),
            ("Opening",   lambda s, kk: cv2.morphologyEx(s, cv2.MORPH_OPEN,     kk)),
            ("Closing",   lambda s, kk: cv2.morphologyEx(s, cv2.MORPH_CLOSE,    kk)),
            ("Gradient",  lambda s, kk: cv2.morphologyEx(s, cv2.MORPH_GRADIENT, kk)),
            ("Top Hat",   lambda s, kk: cv2.morphologyEx(s, cv2.MORPH_TOPHAT,   kk)),
            ("Black Hat", lambda s, kk: cv2.morphologyEx(s, cv2.MORPH_BLACKHAT, kk)),
        ]
        op_name, op_func = op_map[op_idx]
        result = op_func(src, kernel)

        # Sonucu BGR'ye çevir (gösterim için)
        self.processed_img = cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)
        self.status(
            f"Morfoloji: {op_name}{otsu_note}  |  Çekirdek: {k}×{k}  "
            f"({shape_names[self.cmb_morph_shape.currentIndex()]})"
        )
        self._display_images()

    # Düzenleme: Kırpma
    def apply_crop(self):
        if not self._check_image():
            return
        roi = self.viewer_original.current_roi
        if roi is None:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce 'Orijinal' görüntü üzerinde bir alan seçin.")
            return

        x1, y1, x2, y2 = roi
        if x2 - x1 < 2 or y2 - y1 < 2:
            return

        # Webcam modunda dondurulmuş kareyi kullan
        src = self.frozen_img if self.frozen_img is not None else self.original_img
        cropped = src[y1:y2, x1:x2].copy()

        # Webcam modunu durdur, sabit görüntüye geç
        if self.live_mode:
            self._stop_camera()

        self.original_img = cropped
        self.processed_img = cropped.copy()
        self.frozen_img = None
        self.btn_freeze.setChecked(False)
        self.btn_freeze.setText("📸  Kareyi Dondur")
        self.lbl_freeze_hint.setText("")
        self.viewer_original.current_roi = None

        h, w = cropped.shape[:2]
        self.lbl_info.setText(f"  Kırpıldı  |  {w}×{h}  |  {cropped.dtype}")
        self.status(f"Görüntü kırpıldı: {w}×{h}")
        self._display_images()

    # Düzenleme: Silme (kalem maskesi + CDF Histogram Matching)
    def apply_delete(self):
        if not self._check_image():
            return

        # Kalem maskesini al
        pen_mask = self.viewer_original.pen_mask
        if pen_mask is None or not pen_mask.any():
            QMessageBox.warning(
                self, "Uyarı",
                "Lütfen önce 'Kalem' moduyla silinecek bölgeyi boyayın."
            )
            return

        # Webcam modunda dondurulmuş kareyi kullan
        src_img = self.frozen_img if self.frozen_img is not None else self.original_img

        # Webcam modunu durdur, sabit görüntüye geç
        if self.live_mode:
            self._stop_camera()
            self.original_img = src_img.copy()

        try:
            # BGR'ye zorla (grayscale gelirse dönüştür)
            if len(src_img.shape) == 2:
                src_img = cv2.cvtColor(src_img, cv2.COLOR_GRAY2BGR)

            h_orig, w_orig = src_img.shape[:2]

            # Maskeyi görüntü boyutuna eşitle
            mask = cv2.resize(pen_mask, (w_orig, h_orig),
                              interpolation=cv2.INTER_NEAREST)
            mask = (mask > 0).astype(np.uint8) * 255

            # 1. Inpaint ile kaba dolgu
            inpainted = cv2.inpaint(src_img, mask, 5, cv2.INPAINT_TELEA)

            # 2. Çevre halkasını belirle (25 piksel dışarı)
            border_size = 25
            kk = np.ones((border_size * 2, border_size * 2), np.uint8)
            mask_dilated = cv2.dilate(mask, kk)
            border_mask  = cv2.subtract(mask_dilated, mask)

            filled_bool = mask > 0

            # 3. Her kanal için CDF tabanlı histogram eşitleme
            result   = inpainted.copy()
            channels = list(cv2.split(result))
            src_chs  = cv2.split(src_img)

            for c in range(3):
                ch = channels[c]
                surround_px = src_chs[c][border_mask > 0].flatten()
                filled_px   = ch[filled_bool].flatten()
                if surround_px.size == 0 or filled_px.size == 0:
                    continue

                surr_cdf = np.cumsum(
                    np.histogram(surround_px, 256, (0, 256))[0].astype(np.float64)
                )
                surr_cdf /= (surr_cdf[-1] + 1e-10)

                fill_cdf = np.cumsum(
                    np.histogram(filled_px, 256, (0, 256))[0].astype(np.float64)
                )
                fill_cdf /= (fill_cdf[-1] + 1e-10)

                lut = np.zeros(256, dtype=np.uint8)
                j = 0
                for i in range(256):
                    while j < 255 and surr_cdf[j] < fill_cdf[i]:
                        j += 1
                    lut[i] = j

                mapped = cv2.LUT(ch, lut)
                ch_out = ch.copy()
                ch_out[filled_bool] = mapped[filled_bool]
                channels[c] = ch_out

            result = cv2.merge(channels)

            self.processed_img = result
            # Kalem maskesini temizle
            self.viewer_original.clear_pen_mask()
            self.status("Kalem bölgesi silindi; CDF histogram eşitlemesi uygulandı.")
            self._display_images()

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Silme işlemi başarısız:\n{e}")

    # Gürültü ekle
    def apply_noise(self):
        if not self._check_image():
            return
        strength = self.sld_noise_strength.value()
        noise_type = self.cmb_noise.currentIndex()
        img = self.original_img.astype(np.float32)

        if noise_type == 0:
            # Gaussian gürültü
            rng = np.random.default_rng(42)
            noise = rng.normal(0, strength, img.shape).astype(np.float32)
            noisy = np.clip(img + noise, 0, 255).astype(np.uint8)
            self.noisy_img = noisy
            self.processed_img = noisy
            self.status(f"Gaussian gürültü eklendi  |  σ={strength}")

        else:
            # Tuz-Biber
            noisy  = self.original_img.copy()
            total  = noisy.size
            n_salt = int(total * strength / 200)
            rng    = np.random.default_rng(42)
            coords = [rng.integers(0, noisy.shape[i], n_salt) for i in range(2)]
            noisy[coords[0], coords[1]] = 255
            coords = [rng.integers(0, noisy.shape[i], n_salt) for i in range(2)]
            noisy[coords[0], coords[1]] = 0
            self.noisy_img = noisy
            self.processed_img = noisy
            self.status(f"Tuz-Biber gürültüsü eklendi  |  yoğunluk={strength}")

        self._display_images()

    # ── Canlı Kamera ──────────────────────────────────────────────────────────

    def toggle_camera(self, checked: bool):
        """Kamerayı başlatır veya durdurur."""
        if checked:
            self._start_camera()
        else:
            self._stop_camera()

    def _start_camera(self):
        self.live_mode      = True
        self.original_img   = None
        self.processed_img  = None
        self.noisy_img      = None

        self.webcam_thread  = WebcamThread(cam_index=0, parent=self)
        self.webcam_thread.frame_ready.connect(
            self._on_webcam_frame, Qt.QueuedConnection
        )
        self.webcam_thread.error_occurred.connect(self._on_webcam_error)
        self.webcam_thread.start()

        # FPS sayacı timer
        self._fps_count = 0
        self._fps_timer = QTimer(self)
        self._fps_timer.timeout.connect(self._update_fps_label)
        self._fps_timer.start(1000)  # her saniye güncelle

        # Buton görünümünü güncelle
        self.btn_camera.setText("🔴  Kamera Durdur")
        self.btn_camera.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #b71c1c, stop:1 {ACCENT});"
            f"color: white; border: none; border-radius: 6px;"
            f"padding: 8px 18px; font-weight: bold; font-size: 13px;"
        )
        self.btn_open.setEnabled(False)
        self.lbl_info.setText("  📷  Canlı kamera  —  Tab seçerek filtre uygulayın")
        self.status("Kamera başlatıldı. Filtre sekmesini seçip slider'ları bırakın.")

    def _stop_camera(self):
        self.live_mode = False
        if self.webcam_thread is not None:
            self.webcam_thread.stop()
            self.webcam_thread = None
        if self._fps_timer is not None:
            self._fps_timer.stop()
            self._fps_timer = None
        self.lbl_fps.setText("")

        # Buton görünümünü sıfırla
        self.btn_camera.setText("📷  Kamera Başlat")
        self.btn_camera.setStyleSheet("")   # STYLESHEET'e dön
        self.btn_camera.setChecked(False)
        self.btn_open.setEnabled(True)
        self.lbl_info.setText("  —  görüntü yüklenmedi  —")
        # Dondurma durumunu sıfırla
        self.frozen_img = None
        self.btn_freeze.setChecked(False)
        self.btn_freeze.setText("📸  Kareyi Dondur")
        self.lbl_freeze_hint.setText("")
        self.viewer_original.set_image(None)
        self.viewer_processed.set_image(None)
        self.status("Kamera durduruldu.")

    def _on_webcam_frame(self, frame: np.ndarray):
        """Her yeni kamera karesinde çağrılır."""
        if not self.live_mode:
            return
        self.original_img = frame
        self._fps_count  += 1
        self._apply_live_processing()

    def _on_webcam_error(self, msg: str):
        self._stop_camera()
        QMessageBox.warning(self, "Kamera Hatası", msg)

    def _update_fps_label(self):
        self.lbl_fps.setText(f"⚡ {self._fps_count} fps")
        self._fps_count = 0

    def _apply_live_processing(self):
        """
        Aktif sekmenin mevcut UI ayarlarını kamera karesine uygular.
        Tüm işlemler ana thread'de (sinyal-slot ile) çalışır.
        """
        src = self.original_img
        if src is None:
            return

        try:
            tab = self.tabs.currentIndex()

            # ── Tab 0: Temel (Örnekleme + Kuantalama) ────────────────────────
            if tab == 0:
                result = src.copy()
                factor = self.sld_sample_factor.value()
                if factor > 1:
                    h, w   = result.shape[:2]
                    nw, nh = max(1, w // factor), max(1, h // factor)
                    imap   = {0: cv2.INTER_NEAREST, 1: cv2.INTER_LINEAR,
                              2: cv2.INTER_CUBIC,   3: cv2.INTER_LANCZOS4}
                    interp = imap[self.cmb_interp.currentIndex()]
                    small  = cv2.resize(result, (nw, nh),
                                        interpolation=cv2.INTER_NEAREST)
                    result = cv2.resize(small, (w, h), interpolation=interp)
                bits = self.sld_bits.value()
                if bits < 8:
                    step   = 256 // (2 ** bits)
                    result = ((result // step) * step).astype(np.uint8)
                self.processed_img = result

            # ── Tab 1: Renk Uzayı ────────────────────────────────────────────
            elif tab == 1:
                idx = self.cmb_colorspace.currentIndex()
                def _g2b(ch):
                    return cv2.cvtColor(ch, cv2.COLOR_GRAY2BGR)
                dispatch = {
                    0:  lambda i: i,
                    1:  lambda i: _g2b(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY)),
                    2:  lambda i: _g2b(cv2.cvtColor(i, cv2.COLOR_BGR2HSV)[:, :, 0]),
                    3:  lambda i: _g2b(cv2.cvtColor(i, cv2.COLOR_BGR2HSV)[:, :, 1]),
                    4:  lambda i: _g2b(cv2.cvtColor(i, cv2.COLOR_BGR2HSV)[:, :, 2]),
                    5:  lambda i: _g2b(cv2.cvtColor(i, cv2.COLOR_BGR2Lab)[:, :, 0]),
                    6:  lambda i: _g2b(cv2.cvtColor(i, cv2.COLOR_BGR2Lab)[:, :, 1]),
                    7:  lambda i: _g2b(cv2.cvtColor(i, cv2.COLOR_BGR2Lab)[:, :, 2]),
                    8:  lambda i: _g2b(cv2.split(cv2.cvtColor(i, cv2.COLOR_BGR2RGB))[0]),
                    9:  lambda i: _g2b(cv2.split(cv2.cvtColor(i, cv2.COLOR_BGR2RGB))[1]),
                    10: lambda i: _g2b(cv2.split(i)[0]),
                }
                self.processed_img = dispatch.get(idx, lambda i: i)(src)

            # ── Tab 2: İyileştirme ────────────────────────────────────────────
            elif tab == 2:
                gray   = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
                method = self.cmb_enhance.currentIndex()
                if method == 0:
                    eq = cv2.equalizeHist(gray)
                else:
                    clip  = self.sld_clahe_clip.value() / 10.0
                    tile  = self.spn_tile.value()
                    clahe = cv2.createCLAHE(
                        clipLimit=clip, tileGridSize=(tile, tile)
                    )
                    eq = clahe.apply(gray)
                self.processed_img = cv2.cvtColor(eq, cv2.COLOR_GRAY2BGR)

            # ── Tab 3: Filtre ────────────────────────────────────────────────
            elif tab == 3:
                method = self.cmb_blur.currentIndex()
                k      = self.sld_kernel.value()
                if k % 2 == 0:
                    k += 1
                if method == 0:
                    self.processed_img = cv2.GaussianBlur(src, (k, k), 0)
                elif method == 1:
                    self.processed_img = cv2.medianBlur(src, k)
                else:
                    gauss  = cv2.GaussianBlur(src, (k, k), 0)
                    median = cv2.medianBlur(src, k)
                    self.processed_img = np.hstack([gauss, median])

            # ── Tab 4: Morfoloji ─────────────────────────────────────────────
            elif tab == 4:
                k = self.sld_morph_kernel.value()
                if k % 2 == 0:
                    k += 1
                smap   = {0: cv2.MORPH_RECT,
                          1: cv2.MORPH_ELLIPSE,
                          2: cv2.MORPH_CROSS}
                kernel = cv2.getStructuringElement(
                    smap[self.cmb_morph_shape.currentIndex()], (k, k)
                )
                gray = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
                if self.chk_morph_otsu.isChecked():
                    _, proc_src = cv2.threshold(
                        gray, 0, 255,
                        cv2.THRESH_BINARY + cv2.THRESH_OTSU
                    )
                else:
                    proc_src = gray
                op_idx = self.cmb_morph_op.currentIndex()
                if   op_idx == 0: res = cv2.erode(proc_src, kernel)
                elif op_idx == 1: res = cv2.dilate(proc_src, kernel)
                elif op_idx == 2: res = cv2.morphologyEx(proc_src, cv2.MORPH_OPEN,     kernel)
                elif op_idx == 3: res = cv2.morphologyEx(proc_src, cv2.MORPH_CLOSE,    kernel)
                elif op_idx == 4: res = cv2.morphologyEx(proc_src, cv2.MORPH_GRADIENT, kernel)
                elif op_idx == 5: res = cv2.morphologyEx(proc_src, cv2.MORPH_TOPHAT,   kernel)
                else:             res = cv2.morphologyEx(proc_src, cv2.MORPH_BLACKHAT,  kernel)
                self.processed_img = cv2.cvtColor(res, cv2.COLOR_GRAY2BGR)

            # ── Tab 6: Görünmezlik Pelerini ──────────────────────────────────
            elif tab == 6:
                if self.cloak_bg is not None and len(self.cloak_hsv_samples) > 0:
                    self.processed_img = self._apply_cloak(src)
                else:
                    self.processed_img = src.copy()

            # Sekme dışı → orijinali göster
            else:
                self.processed_img = src.copy()

        except Exception:
            self.processed_img = src.copy()

        # Görüntüleri güncelle (histogram her 5. karede)
        # Dondurulmuş moddayken orijinal viewer'ı güncelleme (ROI korunur)
        if self.frozen_img is None:
            self.viewer_original.set_image(self.original_img)
        else:
            self.viewer_original.set_image(self.frozen_img, preserve_roi=True)
        self.viewer_processed.set_image(self.processed_img)
        if self._fps_count % 5 == 0:
            self._draw_histogram()

    # ── Yardımcı ──────────────────────────────────────────────────────────────

    def status(self, msg: str):
        self.status_bar.showMessage(f"  {msg}")

    def closeEvent(self, event):
        """Pencere kapanırken kamera thread'ini temizle."""
        self._stop_camera()
        super().closeEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Histogram genişliği güncellenince yeniden çiz
        QTimer.singleShot(50, self._draw_histogram)


# ─── Giriş Noktası ───────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Uygulama geneli koyu palet
    palette = QPalette()
    palette.setColor(QPalette.Window,          QColor(26, 26, 46))
    palette.setColor(QPalette.WindowText,      QColor(224, 224, 224))
    palette.setColor(QPalette.Base,            QColor(15, 52, 96))
    palette.setColor(QPalette.AlternateBase,   QColor(22, 33, 62))
    palette.setColor(QPalette.ToolTipBase,     QColor(255, 255, 255))
    palette.setColor(QPalette.ToolTipText,     QColor(0, 0, 0))
    palette.setColor(QPalette.Text,            QColor(224, 224, 224))
    palette.setColor(QPalette.Button,          QColor(22, 33, 62))
    palette.setColor(QPalette.ButtonText,      QColor(224, 224, 224))
    palette.setColor(QPalette.BrightText,      QColor(233, 69, 96))
    palette.setColor(QPalette.Link,            QColor(79, 195, 247))
    palette.setColor(QPalette.Highlight,       QColor(233, 69, 96))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    app.setPalette(palette)

    window = PhotoshopApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
