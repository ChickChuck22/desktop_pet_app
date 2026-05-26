from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu

class PetTrayIcon(QSystemTrayIcon):
    def __init__(self, sprite_path, pet_widget, parent=None):
        # Carregar ícone do sprite
        icon = QIcon(sprite_path)
        super().__init__(icon, parent)
        
        self.pet_widget = pet_widget
        self.setToolTip("Mascote Virtual de Tela 🐾")
        
        # Criar menu de contexto do tray
        self._init_menu()
        
    def _init_menu(self):
        menu = QMenu()
        
        # Estilizar menu do tray (dark mode moderno)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1e1e24;
                color: #e2e2e7;
                border: 1px solid #3a3a42;
                border-radius: 4px;
                padding: 4px;
            }
            QMenu::item {
                padding: 4px 16px;
                border-radius: 2px;
            }
            QMenu::item:selected {
                background-color: #ff7800;
                color: #ffffff;
            }
        """)
        
        # Ação para re-centralizar o pet se ele sumir da tela
        reset_action = QAction("Recuperar Mascote 🏠", self)
        reset_action.triggered.connect(self._reset_pet_position)
        menu.addAction(reset_action)
        
        menu.addSeparator()
        
        # Ação para fechar
        exit_action = QAction("Sair por completo 🚪", self)
        exit_action.triggered.connect(self._exit_app)
        menu.addAction(exit_action)
        
        self.setContextMenu(menu)
        
    def _reset_pet_position(self):
        geom = self.pet_widget.screen_geometry
        center_x = geom.left() + (geom.width() - self.pet_widget.width()) // 2
        center_y = geom.top() + geom.height() - self.pet_widget.height()
        
        self.pet_widget.move(center_x, center_y)
        self.pet_widget.x_vel = 0
        self.pet_widget.y_vel = 0
        self.pet_widget.is_falling = False
        self.pet_widget.state_manager.change_state(self.pet_widget.state_manager.current_state)
        self.pet_widget.show()
        self.pet_widget.raise_()
        self.pet_widget.activateWindow()

    def _exit_app(self):
        self.hide()
        self.pet_widget.close()
        # Garante a saída total do loop de eventos Qt
        from PyQt6.QtWidgets import QApplication
        QApplication.quit()
