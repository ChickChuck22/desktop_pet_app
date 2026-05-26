import sys
import math
import random
from PyQt6.QtCore import Qt, QTimer, QPoint, QRect
from PyQt6.QtGui import QPainter, QPixmap, QImage, QColor, QGuiApplication, QCursor, QAction
from PyQt6.QtWidgets import QWidget, QMenu

from src.config import PET_SIZE, UPDATE_SPEED, WALK_SPEED, GRAVITY, BOUNCE_COEFF, TERMINAL_VELOCITY, SPRITE_PATH
from src.pet_state import PetState, PetStateManager
from src.startup import is_startup_enabled, set_startup
from src.speech_bubble import SpeechBubble

class PetWidget(QWidget):
    def __init__(self, state_manager):
        super().__init__()
        self.state_manager = state_manager
        
        # Configurar janela transparente e sem bordas que fica sempre no topo
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.SubWindow
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setMouseTracking(True)
        
        # Inicializar balão de fala moderno
        self.bubble = SpeechBubble()
        
        # Carregar e preparar sprite
        self.raw_sprite = self._load_and_clean_sprite(SPRITE_PATH)
        self.sprite = self.raw_sprite.scaled(
            PET_SIZE, PET_SIZE, 
            Qt.AspectRatioMode.KeepAspectRatio, 
            Qt.TransformationMode.SmoothTransformation
        )
        
        # Variáveis físicas
        self.x_vel = 0.0
        self.y_vel = 0.0
        self.is_falling = False
        
        # Variáveis de arrasto
        self.drag_position = QPoint()
        self.last_mouse_pos = QPoint()
        self.mouse_speed = QPoint()
        self.has_said_drag_msg = False
        
        # Variáveis de animação procedimental
        self.animation_tick = 0.0
        
        # Posicionar o pet na parte inferior central da tela
        self.screen_geometry = QGuiApplication.primaryScreen().availableGeometry()
        init_x = self.screen_geometry.left() + (self.screen_geometry.width() - PET_SIZE) // 2
        init_y = self.screen_geometry.top() + self.screen_geometry.height() - PET_SIZE
        self.setGeometry(init_x, init_y, PET_SIZE, PET_SIZE)
        
        # Timers
        self.physics_timer = QTimer(self)
        self.physics_timer.timeout.connect(self._game_loop)
        self.physics_timer.start(UPDATE_SPEED)
        
        # Timer para mensagens aleatórias (a cada 20 segundos)
        self.msg_timer = QTimer(self)
        self.msg_timer.timeout.connect(self._trigger_random_message)
        self.msg_timer.start(20000)
        
        # Menu de contexto estilizado
        self._init_context_menu()
        
        # Saudação inicial do pet
        QTimer.singleShot(1500, lambda: self.say("Olá, Humano! Fico feliz em te ver! 😊"))

    def say(self, text: str):
        """Faz o pet falar exibindo o balão flutuante acima da cabeça dele"""
        top_center = QPoint(self.x() + self.width() // 2, self.y())
        self.bubble.show_message(text, top_center)

    def _update_bubble_position(self):
        """Move o balão junto com o pet caso o balão esteja visível"""
        if self.bubble.isVisible():
            x = self.x() + self.width() // 2 - self.bubble.width() // 2
            y = self.y() - self.bubble.height() - 4
            self.bubble.move(x, y)

    def _load_and_clean_sprite(self, path):
        """Carrega o sprite e converte pixels quase brancos em transparentes (Chroma-key avançado)"""
        image = QImage(path)
        if image.isNull():
            # Fallback se o sprite não for encontrado: cria um quadrado laranja bonitinho
            fallback = QImage(256, 256, QImage.Format.Format_ARGB32)
            fallback.fill(QColor(255, 120, 0, 255))
            return QPixmap.fromImage(fallback)
            
        image = image.convertToFormat(QImage.Format.Format_ARGB32)
        
        # Percorre os pixels e aplica máscara em tons muito claros
        for y in range(image.height()):
            for x in range(image.width()):
                color = image.pixelColor(x, y)
                if color.red() > 240 and color.green() > 240 and color.blue() > 240:
                    image.setPixelColor(x, y, QColor(0, 0, 0, 0))
                    
        return QPixmap.fromImage(image)

    def _init_context_menu(self):
        """Inicializa um menu de contexto com design moderno"""
        self.menu = QMenu(self)
        self.menu.setStyleSheet("""
            QMenu {
                background-color: #1e1e24;
                color: #e2e2e7;
                border: 1px solid #3a3a42;
                border-radius: 8px;
                padding: 5px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #ff7800;
                color: #ffffff;
            }
            QMenu::item:checked {
                color: #ff7800;
                font-weight: bold;
            }
            QMenu::separator {
                height: 1px;
                background-color: #3a3a42;
                margin: 4px 10px;
            }
        """)
        
        # Ações de Interação
        feed_action = QAction("Alimentar 🐟", self)
        feed_action.triggered.connect(self._action_feed)
        self.menu.addAction(feed_action)
        
        play_action = QAction("Brincar 🧸", self)
        play_action.triggered.connect(self._action_play)
        self.menu.addAction(play_action)
        
        sleep_action = QAction("Dormir 💤", self)
        sleep_action.triggered.connect(self._action_sleep)
        self.menu.addAction(sleep_action)
        
        self.menu.addSeparator()
        
        # Ação de Auto-inicialização (Windows Startup)
        self.startup_action = QAction("Iniciar com o Windows ⚙️", self)
        self.startup_action.setCheckable(True)
        self.startup_action.setChecked(is_startup_enabled())
        self.startup_action.triggered.connect(self._toggle_startup)
        self.menu.addAction(self.startup_action)
        
        self.menu.addSeparator()
        
        exit_action = QAction("Fechar Mascote 🚪", self)
        exit_action.triggered.connect(self.close)
        self.menu.addAction(exit_action)

    def _toggle_startup(self, checked):
        """Ativa/Desativa o início automático com o Windows"""
        success = set_startup(checked)
        if success:
            if checked:
                self.say("Eba! Vou acordar com o Windows! 🚀")
            else:
                self.say("Ok, da próxima eu espero seu chamado. 🐾")
        else:
            self.say("Ops! Não consegui configurar o registro. 😿")
            # Reverte estado do checkbox
            self.startup_action.setChecked(not checked)

    def _action_feed(self):
        self.state_manager.change_state(PetState.IDLE)
        self.y_vel = -6.0  # Pequeno pulinho
        self.is_falling = True
        self.state_manager.change_state(PetState.FALLING)
        self.say("Huum! Adoro peixinho! 🐟😋")
        
    def _action_play(self):
        self.state_manager.change_state(random.choice([PetState.WALK_LEFT, PetState.WALK_RIGHT]))
        self.say("Correr é muito divertido! 🧸💨")
        
    def _action_sleep(self):
        self.state_manager.change_state(PetState.SLEEP)
        self.say("Zzz... Não me acorde à toa... 💤")

    def _trigger_random_message(self):
        """Dispara uma fala engraçada ou fofa de forma aleatória se o pet estiver livre"""
        if self.state_manager.current_state in [PetState.IDLE, PetState.WALK_LEFT, PetState.WALK_RIGHT]:
            phrases = [
                "Humano, você trabalha demais! 💻",
                "Me dá um peixinho? 🐟",
                "Cafuné por favor? 🥺",
                "Tudo bem por aí? 😊",
                "Que dia lindo! ☀️",
                "Amo este desktop! 🖥️",
                "Olha pra mim! 🐾",
                "O que faremos agora? 🧸",
                "Estou rondando seu monitor... 👀",
                "Você é meu humano favorito! ❤️"
            ]
            self.say(random.choice(phrases))

    # --- CONTROLES DE MOUSE (DRAG & DROP) ---
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.state_manager.change_state(PetState.DRAGGED)
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.last_mouse_pos = event.globalPosition().toPoint()
            self.x_vel = 0.0
            self.y_vel = 0.0
            self.has_said_drag_msg = False
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            # Garante que o checkbox de inicialização esteja atualizado antes de mostrar o menu
            self.startup_action.setChecked(is_startup_enabled())
            self.menu.exec(QCursor.pos())
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            current_pos = event.globalPosition().toPoint()
            
            # Calcular velocidade instantânea do mouse (para arremesso)
            self.mouse_speed = current_pos - self.last_mouse_pos
            self.last_mouse_pos = current_pos
            
            # Mover a janela
            self.move(current_pos - self.drag_position)
            
            # Fala uma vez ao ser arrastado
            if not self.has_said_drag_msg:
                self.say("Ei! Me solta! 😾")
                self.has_said_drag_msg = True
                
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # Ao soltar o mouse, o pet entra em queda livre e herda a velocidade do arremesso
            self.state_manager.change_state(PetState.FALLING)
            self.is_falling = True
            
            # Limitar a velocidade de arremesso para suavidade
            self.x_vel = max(-10.0, min(10.0, self.mouse_speed.x() * 0.5))
            self.y_vel = max(-15.0, min(10.0, self.mouse_speed.y() * 0.5))
            
            # Se for arremessado rápido, reclama/comemora
            if abs(self.x_vel) > 3.0 or abs(self.y_vel) > 3.0:
                self.say("Uoooou! Socorro! 🚀🙀")
                
            event.accept()

    # --- LOOP DE FÍSICA E COMPORTAMENTO ---
    
    def _game_loop(self):
        # Atualiza a geometria da tela caso o usuário mude a resolução
        self.screen_geometry = QGuiApplication.primaryScreen().availableGeometry()
        
        # Atualiza a máquina de estados
        self.state_manager.update()
        
        # Aplica a física
        self._apply_physics()
        
        # Aplica movimentação lateral
        self._apply_movement()
        
        # Move o balão de falas junto com o pet
        self._update_bubble_position()
        
        # Avança a animação
        self.animation_tick += 0.15
        
        # Força o redesenho da tela (paintEvent)
        self.update()

    def _apply_physics(self):
        current_state = self.state_manager.current_state
        
        if current_state == PetState.DRAGGED:
            self.is_falling = False
            return
            
        # Limite inferior da tela (chão físico, considerando tamanho do pet)
        ground_y = self.screen_geometry.top() + self.screen_geometry.height() - PET_SIZE
        
        # Se estiver acima do chão, entra no estado de queda
        if self.y() < ground_y:
            if not self.is_falling:
                self.is_falling = True
                self.state_manager.change_state(PetState.FALLING)
        
        if self.is_falling:
            # Gravidade
            self.y_vel = min(TERMINAL_VELOCITY, self.y_vel + GRAVITY)
            
            # Atualizar posição
            new_x = self.x() + int(self.x_vel)
            new_y = self.y() + int(self.y_vel)
            
            # Limitar bordas laterais durante a queda
            min_x = self.screen_geometry.left()
            max_x = self.screen_geometry.left() + self.screen_geometry.width() - PET_SIZE
            if new_x < min_x:
                new_x = min_x
                self.x_vel = -self.x_vel * 0.5
            elif new_x > max_x:
                new_x = max_x
                self.x_vel = -self.x_vel * 0.5
                
            # Colisão com o chão
            if new_y >= ground_y:
                new_y = ground_y
                
                # Se a velocidade de queda for relevante, quica!
                if abs(self.y_vel) > 2.0:
                    self.y_vel = self.y_vel * BOUNCE_COEFF
                    self.x_vel *= 0.6  # Atrito com o chão ao quicar
                    # Pequeno miado/reação ao quicar
                    self.say("Ouch! 🐾")
                else:
                    # Parou no chão
                    self.y_vel = 0.0
                    self.x_vel = 0.0
                    self.is_falling = False
                    self.state_manager.change_state(PetState.IDLE)
            
            self.move(new_x, new_y)

    def _apply_movement(self):
        current_state = self.state_manager.current_state
        
        if current_state in [PetState.DRAGGED, PetState.FALLING, PetState.SLEEP]:
            return
            
        ground_y = self.screen_geometry.top() + self.screen_geometry.height() - PET_SIZE
        
        # Garantir que o pet está no chão se não estiver caindo
        if self.y() != ground_y and not self.is_falling:
            self.move(self.x(), ground_y)
            
        dx = 0
        if current_state == PetState.WALK_LEFT:
            dx = -WALK_SPEED
        elif current_state == PetState.WALK_RIGHT:
            dx = WALK_SPEED
            
        if dx != 0:
            new_x = self.x() + dx
            
            # Colisão com as bordas da tela: dá meia volta inteligente
            min_x = self.screen_geometry.left()
            max_x = self.screen_geometry.left() + self.screen_geometry.width() - PET_SIZE
            
            if new_x < min_x:
                new_x = min_x
                self.state_manager.change_state(PetState.WALK_RIGHT)
            elif new_x > max_x:
                new_x = max_x
                self.state_manager.change_state(PetState.WALK_LEFT)
                
            self.move(new_x, self.y())

    # --- PINTURA E ANIMAÇÕES PROCEDIMENTAIS ---
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        state = self.state_manager.current_state
        
        # Fator de escala base (Squash & Stretch)
        scale_x = 1.0
        scale_y = 1.0
        rotate_angle = 0.0
        opacity = 1.0
        
        # Calcular animação baseada no estado
        if state == PetState.IDLE:
            # Respiração sutil
            scale_y = 1.0 + 0.04 * math.sin(self.animation_tick)
            scale_x = 1.0 - 0.02 * math.sin(self.animation_tick)
            
        elif state in [PetState.WALK_LEFT, PetState.WALK_RIGHT]:
            # Balanço ao caminhar
            scale_y = 1.0 + 0.06 * abs(math.sin(self.animation_tick * 2))
            scale_x = 1.0 - 0.04 * abs(math.sin(self.animation_tick * 2))
            # Leve inclinação na direção do movimento (com compensação da orientação original)
            tilt = 3.0 if state == PetState.WALK_RIGHT else -3.0
            rotate_angle = tilt * math.sin(self.animation_tick)
            
        elif state == PetState.SLEEP:
            # Respiração lenta e encolhido
            scale_y = 0.9 + 0.03 * math.sin(self.animation_tick * 0.5)
            scale_x = 0.95 - 0.02 * math.sin(self.animation_tick * 0.5)
            opacity = 0.85 + 0.15 * math.sin(self.animation_tick * 0.5)
            
        elif state == PetState.DRAGGED:
            scale_y = 1.15
            scale_x = 0.85
            rotate_angle = max(-15.0, min(15.0, self.mouse_speed.x() * 1.5))
            
        elif state == PetState.FALLING:
            vel_magnitude = math.sqrt(self.x_vel**2 + self.y_vel**2)
            stretch = min(0.25, vel_magnitude * 0.02)
            scale_y = 1.0 + stretch
            scale_x = 1.0 - stretch
            if abs(self.x_vel) > 0.5:
                rotate_angle = math.degrees(math.atan2(self.y_vel, self.x_vel)) - 90
                
        # Preparar transformação do pintor
        painter.setOpacity(opacity)
        
        # Mover o ponto de origem para o centro inferior do pet (para rotação orgânica baseada no solo)
        center_x = PET_SIZE / 2
        center_y = PET_SIZE
        
        painter.translate(center_x, center_y)
        
        # CORREÇÃO DE FLIP X:
        # Por padrão, nosso sprite de pixel art olha para a ESQUERDA.
        # Portanto, se estiver andando para a DIREITA (ou caindo/arremessado para a direita),
        # devemos aplicar o flip horizontal (scale(-1, 1)).
        if state == PetState.WALK_RIGHT or (state == PetState.FALLING and self.x_vel > 0):
            painter.scale(-1, 1)
            
        painter.scale(scale_x, scale_y)
        if rotate_angle != 0.0:
            painter.rotate(rotate_angle)
            
        # Desenhar o sprite centralizado acima da origem
        draw_rect = QRect(int(-PET_SIZE / 2), int(-PET_SIZE), PET_SIZE, PET_SIZE)
        painter.drawPixmap(draw_rect, self.sprite)

    def closeEvent(self, event):
        # Fecha o balão de fala junto com o pet para evitar que ele fique órfão
        self.bubble.close()
        event.accept()
