import random
import time
from enum import Enum, auto

class PetState(Enum):
    IDLE = auto()
    WALK_LEFT = auto()
    WALK_RIGHT = auto()
    SLEEP = auto()
    DRAGGED = auto()
    FALLING = auto()

class PetStateManager:
    def __init__(self, config):
        self.config = config
        self.current_state = PetState.IDLE
        self.state_start_time = time.time()
        self.state_duration = self._get_random_duration("IDLE")
        
    def _get_random_duration(self, state_name):
        min_d, max_d = self.config.STATE_DURATIONS.get(state_name, (3, 8))
        return random.uniform(min_d, max_d)
        
    def change_state(self, new_state):
        if self.current_state == new_state:
            return
            
        self.current_state = new_state
        self.state_start_time = time.time()
        
        # Define duração aleatória baseada no novo estado
        state_name = new_state.name
        if "WALK" in state_name:
            self.state_duration = self._get_random_duration("WALK")
        else:
            self.state_duration = self._get_random_duration(state_name)
            
    def update(self):
        # Estados forçados (como arrastar ou cair) não transicionam por tempo
        if self.current_state in [PetState.DRAGGED, PetState.FALLING]:
            return
            
        elapsed = time.time() - self.state_start_time
        if elapsed >= self.state_duration:
            self._transition_automatically()
            
    def _transition_automatically(self):
        probs = self.config.PROBABILITIES
        
        if self.current_state == PetState.IDLE:
            r = random.random()
            if r < probs["IDLE_TO_WALK"]:
                # Escolhe caminhar para a esquerda ou direita
                new_state = random.choice([PetState.WALK_LEFT, PetState.WALK_RIGHT])
                self.change_state(new_state)
            elif r < (probs["IDLE_TO_WALK"] + probs["IDLE_TO_SLEEP"]):
                self.change_state(PetState.SLEEP)
            else:
                # Mantém idle, mas redefine o tempo
                self.change_state(PetState.IDLE)
                
        elif self.current_state in [PetState.WALK_LEFT, PetState.WALK_RIGHT]:
            r = random.random()
            if r < probs["WALK_TO_IDLE"]:
                self.change_state(PetState.IDLE)
            else:
                # Muda de direção de caminhada ou continua andando
                new_state = random.choice([PetState.WALK_LEFT, PetState.WALK_RIGHT])
                self.change_state(new_state)
                
        elif self.current_state == PetState.SLEEP:
            r = random.random()
            if r < probs["SLEEP_TO_IDLE"]:
                self.change_state(PetState.IDLE)
            else:
                self.change_state(PetState.SLEEP)
