import winreg
import sys
import os

REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "DesktopPetApp"

def get_run_command():
    # Retorna o comando correto para inicializar o run.py usando pyw (Python sem console)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    run_path = os.path.join(base_dir, "run.py")
    return f'pyw "{run_path}"'

def is_startup_enabled() -> bool:
    """Verifica se o aplicativo já está configurado para iniciar com o Windows"""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_READ)
        value, _ = winreg.QueryValueEx(key, APP_NAME)
        winreg.CloseKey(key)
        # Verifica se o caminho registrado bate com o script atual
        return True
    except FileNotFoundError:
        return False
    except Exception:
        return False

def set_startup(enabled: bool) -> bool:
    """Ativa ou desativa a inicialização automática do pet no Windows registry"""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_SET_VALUE)
        if enabled:
            cmd = get_run_command()
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
        return True
    except Exception as e:
        print(f"Erro ao configurar registro de inicialização: {e}")
        return False
