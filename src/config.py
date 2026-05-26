import os

# Caminhos de arquivos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SPRITE_PATH = os.path.join(ASSETS_DIR, "cat_sprite.png")

# Configurações do Pet
PET_SIZE = 128            # Tamanho do pet em pixels (quadrado)
ANIMATION_SPEED = 200     # Milissegundos por frame
UPDATE_SPEED = 50         # Milissegundos para o loop de física/movimentação (20 FPS)
WALK_SPEED = 3            # Pixels por frame de movimentação

# Parâmetros de Comportamento (Probabilidades de transição por segundo)
STATE_DURATIONS = {
    "IDLE": (3, 8),       # (Mínimo, Máximo) segundos
    "WALK": (4, 10),
    "SLEEP": (8, 20),
}

PROBABILITIES = {
    "IDLE_TO_WALK": 0.6,
    "IDLE_TO_SLEEP": 0.2,
    "WALK_TO_IDLE": 0.8,
    "SLEEP_TO_IDLE": 1.0,
}

# Configurações de Física
GRAVITY = 0.8             # Aceleração da gravidade (pixels/frame^2)
BOUNCE_COEFF = -0.4       # Coeficiente de restituição (elasticidade ao bater no chão)
TERMINAL_VELOCITY = 15.0  # Velocidade máxima de queda
