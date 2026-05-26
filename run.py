import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon

# Adiciona o diretório atual ao path para garantir importações relativas limpas
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src import config
from src.pet_state import PetStateManager
from src.pet_widget import PetWidget
from src.tray_icon import PetTrayIcon

def main():
    # Inicializa o aplicativo Qt
    app = QApplication(sys.argv)
    
    # Evita que o app feche se a janela principal for ocultada ou se não houver janelas visíveis
    app.setQuitOnLastWindowClosed(False)
    
    # Inicializa o gerenciador de estados comportamentais
    state_manager = PetStateManager(config)
    
    # Inicializa a janela/widget flutuante do Pet
    pet = PetWidget(state_manager)
    pet.show()
    
    # Inicializa e exibe o ícone na System Tray
    tray = PetTrayIcon(config.SPRITE_PATH, pet)
    tray.show()
    
    # Inicia o loop de eventos principal do Qt
    print("Mascote virtual iniciado com sucesso! Pressione botão direito para opções ou feche pela bandeja do sistema.")
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
