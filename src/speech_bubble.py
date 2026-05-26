from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, QPoint, QRect
from PyQt6.QtGui import QPainter, QColor, QFont, QPen, QBrush, QPolygon

class SpeechBubble(QWidget):
    def __init__(self):
        super().__init__(None)  # Sem parent para poder flutuar de forma independente na tela
        
        # Configurar janela sem bordas, transparente, sempre no topo e oculta na barra de tarefas
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.SubWindow |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        
        self.text = ""
        self.opacity = 0.0
        self.bubble_width = 160
        self.bubble_height = 50
        self.arrow_height = 8
        
        # Timers de animação
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._animate)
        self.anim_state = 0  # 0=inativo, 1=fade_in, 2=exibindo, 3=fade_out
        
        self.show_duration = 5000  # Tempo em milissegundos para sumir
        self.show_timer = QTimer(self)
        self.show_timer.setSingleShot(True)
        self.show_timer.timeout.connect(self._start_fade_out)
        
        # Fonte elegante
        self.font = QFont("Segoe UI", 9, QFont.Weight.Medium)
        
    def show_message(self, text: str, pet_top_center: QPoint):
        self.text = text
        self.opacity = 0.0
        self.setWindowOpacity(0.0)
        
        # Calcular dimensões dinamicamente com base no tamanho do texto
        from PyQt6.QtGui import QFontMetrics
        metrics = QFontMetrics(self.font)
        text_rect = metrics.boundingRect(QRect(0, 0, 250, 150), Qt.AlignmentFlag.AlignCenter, self.text)
        
        padding_h = 24
        padding_v = 12
        self.bubble_width = max(130, text_rect.width() + padding_h * 2)
        self.bubble_height = text_rect.height() + padding_v * 2
        
        self.resize(self.bubble_width, self.bubble_height + self.arrow_height)
        
        # Posicionar acima e no centro do pet
        x = pet_top_center.x() - self.width() // 2
        y = pet_top_center.y() - self.height() - 4  # 4px de respiro
        self.move(x, y)
        
        self.show()
        
        # Iniciar animação de Fade-in
        self.anim_state = 1
        self.anim_timer.start(25)  # ~40 FPS
        
    def _animate(self):
        if self.anim_state == 1:  # Fade in
            self.opacity += 0.12
            if self.opacity >= 0.95:
                self.opacity = 0.95
                self.anim_state = 2
                self.anim_timer.stop()
                self.show_timer.start(self.show_duration)
            self.setWindowOpacity(self.opacity)
            
        elif self.anim_state == 3:  # Fade out
            self.opacity -= 0.1
            if self.opacity <= 0.0:
                self.opacity = 0.0
                self.anim_state = 0
                self.anim_timer.stop()
                self.close()
            self.setWindowOpacity(self.opacity)
            
    def _start_fade_out(self):
        self.anim_state = 3
        self.anim_timer.start(25)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Desenhar balão arredondado
        bubble_rect = QRect(0, 0, self.bubble_width, self.bubble_height)
        
        # Fundo cinza escuro translúcido moderno
        painter.setBrush(QBrush(QColor(26, 26, 32, 230)))
        
        # Borda sutil com tom laranja da marca
        painter.setPen(QPen(QColor(255, 120, 0, 160), 1.5))
        
        # Retângulo arredondado
        painter.drawRoundedRect(bubble_rect, 6.0, 6.0)
        
        # Desenhar pequena seta para baixo no centro do balão
        arrow_width = 12
        cx = self.bubble_width // 2
        cy = self.bubble_height
        
        points = [
            QPoint(cx - arrow_width // 2, cy - 1),
            QPoint(cx + arrow_width // 2, cy - 1),
            QPoint(cx, cy + self.arrow_height)
        ]
        
        # Pinta o triângulo
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(QPolygon(points))
        
        # Desenha a borda do triângulo
        painter.setPen(QPen(QColor(255, 120, 0, 160), 1.5))
        painter.drawLine(cx - arrow_width // 2, cy, cx, cy + self.arrow_height)
        painter.drawLine(cx + arrow_width // 2, cy, cx, cy + self.arrow_height)
        
        # Desenhar o texto centralizado
        painter.setFont(self.font)
        painter.setPen(QColor(240, 240, 245))
        painter.drawText(bubble_rect, Qt.AlignmentFlag.AlignCenter, self.text)
