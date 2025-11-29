"""
Módulo de controle do cursor do mouse.
RF05 — Mapear o movimento do dedo indicador ao cursor do mouse.
RF06 — Cliques (pinça → clique simples, pinça dupla → clique duplo, etc.)
"""

import numpy as np
from typing import Tuple, Optional
from dataclasses import dataclass
from collections import deque
import time

# Import lazy do pyautogui para evitar erros de inicialização X11
_pyautogui = None

def _get_pyautogui():
    """Obtém pyautogui de forma lazy."""
    global _pyautogui
    if _pyautogui is None:
        import pyautogui
        pyautogui.FAILSAFE = False
        _pyautogui = pyautogui
    return _pyautogui


@dataclass
class SmoothingConfig:
    """Configuração do filtro de suavização."""
    enabled: bool = True
    window_size: int = 5  # Número de frames para média móvel
    responsiveness: float = 0.3  # 0.0 = muito suave, 1.0 = sem suavização


class PositionSmoother:
    """Filtro de suavização para posição do cursor."""
    
    def __init__(self, config: SmoothingConfig = None):
        """
        Inicializa o suavizador.
        
        Args:
            config: Configuração de suavização
        """
        self.config = config or SmoothingConfig()
        self.history_x: deque = deque(maxlen=self.config.window_size)
        self.history_y: deque = deque(maxlen=self.config.window_size)
        self.last_x: Optional[float] = None
        self.last_y: Optional[float] = None
        
    def smooth(self, x: float, y: float) -> Tuple[float, float]:
        """
        Aplica suavização à posição.
        
        Args:
            x: Coordenada X
            y: Coordenada Y
            
        Returns:
            Posição suavizada (x, y)
        """
        if not self.config.enabled:
            return x, y
            
        self.history_x.append(x)
        self.history_y.append(y)
        
        # Média móvel
        avg_x = np.mean(self.history_x)
        avg_y = np.mean(self.history_y)
        
        # Interpolação com última posição para responsividade
        if self.last_x is not None:
            smooth_x = self.last_x + (avg_x - self.last_x) * self.config.responsiveness
            smooth_y = self.last_y + (avg_y - self.last_y) * self.config.responsiveness
        else:
            smooth_x, smooth_y = avg_x, avg_y
            
        self.last_x = smooth_x
        self.last_y = smooth_y
        
        return smooth_x, smooth_y
    
    def reset(self) -> None:
        """Reseta o histórico de suavização."""
        self.history_x.clear()
        self.history_y.clear()
        self.last_x = None
        self.last_y = None


class CursorController:
    """Controla o cursor do mouse baseado em gestos."""
    
    def __init__(
        self,
        frame_width: int = 640,
        frame_height: int = 480,
        smoothing_config: SmoothingConfig = None,
        dead_zone: float = 0.1,
        cursor_speed: float = 1.5
    ):
        """
        Inicializa o controlador do cursor.
        
        Args:
            frame_width: Largura do frame da webcam
            frame_height: Altura do frame da webcam
            smoothing_config: Configuração de suavização
            dead_zone: Zona morta nas bordas (0.0 a 0.5)
            cursor_speed: Multiplicador de velocidade do cursor
        """
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.dead_zone = dead_zone
        self.cursor_speed = cursor_speed
        
        # Obter tamanho da tela (lazy load)
        pyautogui = _get_pyautogui()
        self.screen_width, self.screen_height = pyautogui.size()
        
        # Suavização
        self.smoother = PositionSmoother(smoothing_config)
        
        # Estado do clique
        self.is_clicking = False
        self.click_start_time: Optional[float] = None
        self.last_click_time: float = 0
        self.double_click_threshold: float = 0.3  # segundos
        self.hold_click_threshold: float = 0.5  # segundos para clique segurado
        
    def _map_to_screen(self, norm_x: float, norm_y: float) -> Tuple[int, int]:
        """
        Mapeia coordenadas normalizadas para coordenadas da tela.
        
        Args:
            norm_x: Coordenada X normalizada (0.0 a 1.0)
            norm_y: Coordenada Y normalizada (0.0 a 1.0)
            
        Returns:
            Coordenadas da tela (x, y)
        """
        # Aplicar dead zone
        x = (norm_x - self.dead_zone) / (1 - 2 * self.dead_zone)
        y = (norm_y - self.dead_zone) / (1 - 2 * self.dead_zone)
        
        # Clampar valores
        x = max(0, min(1, x))
        y = max(0, min(1, y))
        
        # Aplicar velocidade do cursor (expansão do range)
        center_x, center_y = 0.5, 0.5
        x = center_x + (x - center_x) * self.cursor_speed
        y = center_y + (y - center_y) * self.cursor_speed
        
        # Clampar novamente
        x = max(0, min(1, x))
        y = max(0, min(1, y))
        
        # Mapear para tela
        screen_x = int(x * self.screen_width)
        screen_y = int(y * self.screen_height)
        
        return screen_x, screen_y
    
    def move_cursor(self, norm_x: float, norm_y: float) -> Tuple[int, int]:
        """
        Move o cursor para a posição baseada nas coordenadas normalizadas.
        
        Args:
            norm_x: Coordenada X normalizada do dedo (0.0 a 1.0)
            norm_y: Coordenada Y normalizada do dedo (0.0 a 1.0)
            
        Returns:
            Posição final do cursor (x, y)
        """
        # Aplicar suavização
        smooth_x, smooth_y = self.smoother.smooth(norm_x, norm_y)
        
        # Mapear para tela
        screen_x, screen_y = self._map_to_screen(smooth_x, smooth_y)
        
        # Mover cursor
        _get_pyautogui().moveTo(screen_x, screen_y, _pause=False)
        
        return screen_x, screen_y
    
    def handle_pinch(self, is_pinching: bool) -> str:
        """
        Gerencia cliques baseado no estado de pinça.
        
        Args:
            is_pinching: Se está fazendo pinça
            
        Returns:
            Tipo de ação: "none", "click", "double_click", "hold_start", "hold_end"
        """
        current_time = time.time()
        action = "none"
        
        if is_pinching and not self.is_clicking:
            # Início da pinça
            self.is_clicking = True
            self.click_start_time = current_time
            
            # Verificar se é clique duplo
            if current_time - self.last_click_time < self.double_click_threshold:
                _get_pyautogui().doubleClick(_pause=False)
                action = "double_click"
                self.last_click_time = 0  # Reset para evitar triplo clique
            else:
                # Aguardar para ver se é clique normal ou segurado
                _get_pyautogui().mouseDown(_pause=False)
                action = "hold_start"
                
        elif not is_pinching and self.is_clicking:
            # Fim da pinça
            self.is_clicking = False
            hold_duration = current_time - (self.click_start_time or current_time)
            
            if hold_duration < self.hold_click_threshold:
                # Foi um clique simples
                _get_pyautogui().mouseUp(_pause=False)
                self.last_click_time = current_time
                action = "click"
            else:
                # Foi um clique segurado
                _get_pyautogui().mouseUp(_pause=False)
                action = "hold_end"
                
            self.click_start_time = None
            
        return action
    
    def click(self) -> None:
        """Executa um clique simples."""
        _get_pyautogui().click(_pause=False)
        
    def double_click(self) -> None:
        """Executa um clique duplo."""
        _get_pyautogui().doubleClick(_pause=False)
        
    def right_click(self) -> None:
        """Executa um clique direito."""
        _get_pyautogui().rightClick(_pause=False)
    
    def reset(self) -> None:
        """Reseta o estado do controlador."""
        self.smoother.reset()
        self.is_clicking = False
        self.click_start_time = None
        
        # Garantir que o mouse está liberado
        try:
            _get_pyautogui().mouseUp(_pause=False)
        except:
            pass
    
    def update_frame_size(self, width: int, height: int) -> None:
        """Atualiza o tamanho do frame."""
        self.frame_width = width
        self.frame_height = height
