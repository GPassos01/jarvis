"""
Módulo de captura de vídeo da webcam.
RF01 — Captura de Imagem em tempo real (mínimo 15 FPS).
"""

import cv2
from typing import Optional, Tuple
import numpy as np


class VideoCapture:
    """Gerencia a captura de vídeo da webcam."""
    
    def __init__(self, camera_index: int = 0, width: int = 640, height: int = 480, fps: int = 30):
        """
        Inicializa a captura de vídeo.
        
        Args:
            camera_index: Índice da câmera (0 para webcam padrão)
            width: Largura do frame
            height: Altura do frame
            fps: Frames por segundo alvo
        """
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.fps = fps
        self.cap: Optional[cv2.VideoCapture] = None
        
    def start(self) -> bool:
        """
        Inicia a captura de vídeo.
        
        Returns:
            True se iniciou com sucesso, False caso contrário
        """
        self.cap = cv2.VideoCapture(self.camera_index)
        
        if not self.cap.isOpened():
            return False
            
        # Configurar resolução e FPS
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        
        return True
    
    def read(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Lê um frame da webcam.
        
        Returns:
            Tupla (sucesso, frame)
        """
        if self.cap is None:
            return False, None
            
        success, frame = self.cap.read()
        
        if success:
            # Espelhar o frame horizontalmente para movimento natural
            frame = cv2.flip(frame, 1)
            
        return success, frame
    
    def get_frame_size(self) -> Tuple[int, int]:
        """
        Retorna o tamanho do frame.
        
        Returns:
            Tupla (largura, altura)
        """
        if self.cap is None:
            return self.width, self.height
            
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return width, height
    
    def get_fps(self) -> float:
        """
        Retorna o FPS atual da captura.
        
        Returns:
            FPS atual
        """
        if self.cap is None:
            return 0.0
        return self.cap.get(cv2.CAP_PROP_FPS)
    
    def stop(self) -> None:
        """Para a captura de vídeo e libera recursos."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
    
    def is_opened(self) -> bool:
        """
        Verifica se a captura está ativa.
        
        Returns:
            True se a captura está ativa
        """
        return self.cap is not None and self.cap.isOpened()
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
        return False
