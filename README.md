# Desktop Pet 🐾 - Mascote Virtual de Tela

Um aplicativo de mascote virtual premium para Windows desenvolvido em **Python** e **PyQt6**. O mascote flutua de forma interativa sobre as janelas, respondendo à física gravitacional, arremessos inerciais com o mouse e exibindo mensagens e diálogos dinâmicos que o seguem na tela.

---

## 🎨 Funcionalidades de Destaque

*   **Janela de Transparência Nativa (Overlay):** Renderização totalmente livre de bordas (`FramelessWindowHint`) e com transparência nativa perfeita (`WA_TranslucentBackground`), permitindo que o mascote caminhe por cima de qualquer software aberto.
*   **Física Realista (Queda & Quique):** Gravidade linear com aceleração e limite de velocidade terminal. Se o pet for arrastado e solto no ar, ele entra em queda livre e quica de forma realista ao atingir o solo virtual (limite da tela/barra de tarefas).
*   **Arremesso Inercial (Physics Throw):** Ao arrastar o mascote rapidamente com o mouse e soltá-lo, ele herda a velocidade de movimento como velocidade física vetorial, caindo de forma curvilínea e parabólica.
*   **Balão de Diálogos Flutuante (`SpeechBubble`):** Um sistema de balão de falas móvel com estética moderna de *Glassmorphism Dark* (fundo translúcido escuro, bordas arredondadas e detalhes em tom laranja âmbar) que acompanha os movimentos do pet de forma sutil na tela.
*   **Mensagens e Reações Contextuais:** Reage verbalmente a interações como ser arrastado, ser arremessado, colidir no chão, ser alimentado (🐟), brincar (🧸) ou mandar dormir (💤), além de emitir pequenas frases ociosas aleatórias a cada 20 segundos.
*   **Animações Procedimentais Orgânicas (Squash & Stretch):** Aplicação de transformações de escala e rotação matriciais baseadas em física e ondas trigonométricas senoidais, conferindo um visual vivo e orgânico sem necessidade de sprites manuais excessivos:
    *   *Idle:* Respiração suave com leve achatamento.
    *   *Walking:* Oscilação lateral ritmada e inclinação do corpo na direção do movimento.
    *   *Sleeping:* Diminuição de escala e pulso cíclico de opacidade (simulando ronco).
    *   *Dragged:* Esticamento vertical e rotação pendular inercial.
    *   *Falling:* Esticamento proporcional ao vetor de velocidade e impacto imediato ao tocar o chão.
*   **Iniciar com o Windows (Auto-start):** Integração com o Windows Registry (`winreg`) via menu de clique direito. Grava dinamicamente a ativação/desativação no registro de inicialização de usuário para rodar de forma oculta via `pyw.exe` (sem abrir console de prompt de comando).
*   **System Tray (Bandeja do Sistema):** Ícone silencioso na barra de tarefas que permite recuperar o mascote caso ele saia da tela física (ex: ao mudar a resolução de vídeo) e fechamento seguro do aplicativo.

---

## 📂 Estrutura Modular do Projeto

```
desktop_pet_app/
│
├── assets/                  # Assets gráficos do projeto
│   └── cat_sprite.png       # Sprite do pet (Chroma-key automático via código)
│
├── src/
│   ├── __init__.py
│   ├── config.py            # Variáveis físicas, escalas, tempos e probabilidades
│   ├── pet_state.py         # Máquina de estados comportamentais finitos (FSM)
│   ├── pet_widget.py        # Janela PyQt6, desenho procedural, física e mouse events
│   ├── speech_bubble.py     # Widget geométrico personalizado para o balão de fala
│   ├── startup.py           # Gerenciador de inicialização do Windows Registry (winreg)
│   └── tray_icon.py         # Ícone de gerenciamento oculto (System Tray)
│
├── README.md                # Instruções e documentação do projeto
├── requirements.txt         # Dependências externas do projeto
└── run.py                   # Ponto de entrada e inicialização principal
```

---

## 🛠️ Pré-requisitos & Instalação

O aplicativo foi projetado para rodar no **Windows 10/11** com **Python 3.10 ou superior**.

1.  **Clonar ou navegar até o diretório do projeto:**
    ```powershell
    cd C:\Users\aluno\.gemini\antigravity-ide\scratch\desktop_pet_app
    ```

2.  **Instalar dependências:**
    Certifique-se de que possui o interpretador do Python no PATH e instale o **PyQt6**:
    ```powershell
    py -m pip install -r requirements.txt
    ```

---

## 🚀 Como Executar

Para iniciar o mascote virtual de tela:
```powershell
py run.py
```
*(Se preferir rodar de forma oculta em background sem manter um terminal PowerShell aberto, dê um duplo clique no script ou execute `pyw run.py`)*.

---

## 🎮 Controles e Interação

*   **Botão Esquerdo do Mouse (Arrastar):** Segure e mova o mouse para carregar o mascote. Solte-o para vê-lo cair ou arremesse-o deslizando rapidamente.
*   **Botão Direito do Mouse (Menu):** Abre o menu de opções do pet:
    *   `Alimentar 🐟`: Dá um peixinho ao pet, fazendo-o dar um salto de alegria.
    *   `Brincar 🧸`: Acorda o pet e o faz correr alegremente de um lado para o outro.
    *   `Dormir 💤`: O coloca no modo de sono (encolhido e piscando levemente).
    *   `Iniciar com o Windows ⚙️`: Ativa/desativa a inicialização automática do pet ao ligar o computador.
    *   `Fechar Mascote 🚪`: Encerra o aplicativo.
*   **Bandeja do Sistema (Ícone ao lado do Relógio):**
    *   `Recuperar Mascote 🏠`: Útil caso altere a resolução da tela ou use múltiplos monitores e o pet saia dos limites visuais. Re-centraliza o mascote na base da tela principal.
    *   `Sair por completo 🚪`: Fecha totalmente a aplicação.

---

## 🛡️ Notas de Desenvolvimento Sênior

*   **Chroma-Key Dinâmico por Código:** O código carrega o sprite em formato `ARGB32` e analisa pixel a pixel na inicialização, convertendo qualquer tom de fundo branco (`Luminância > 240`) para transparência absoluta (`RGBA: 0,0,0,0`). Isso evita bordas de compressão esbranquiçadas e permite mudar de mascote facilmente apenas substituindo o arquivo PNG.
*   **Sem Bloqueio de Eventos (Event-driven):** Todas as animações procedimentais, físicas e transições de comportamento utilizam temporizadores assíncronos (`QTimer`), prevenindo o travamento da thread principal de pintura e mantendo o consumo de CPU em níveis mínimos (menos de 1% de uso de thread única).
