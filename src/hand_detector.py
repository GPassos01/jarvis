"""
Módulo de detecção de mãos usando MediaPipe.
RF02 — Identificar uma ou duas mãos simultaneamente.
RF03 — Extrair 21 landmarks por mão.
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import Optional, List, Tuple, NamedTuple
from dataclasses import dataclass


@dataclass
class HandLandmarks:
    """Representa os landmarks de uma mão detectada."""
    landmarks: List[Tuple[float, float, float]]  # Lista de (x, y, z) normalizados
    pixel_landmarks: List[Tuple[int, int]]  # Lista de (x, y) em pixels
    handedness: str  # "Left" ou "Right"
    
    def get_landmark(self, index: int) -> Tuple[float, float, float]:
        """Retorna um landmark específico (normalizado)."""
        return self.landmarks[index]
    
    def get_pixel_landmark(self, index: int) -> Tuple[int, int]:
        """Retorna um landmark específico em pixels."""
        return self.pixel_landmarks[index]


class HandLandmarkIndex:
    """Índices dos landmarks da mão conforme MediaPipe."""
    WRIST = 0
    THUMB_CMC = 1
    THUMB_MCP = 2
    THUMB_IP = 3
    THUMB_TIP = 4
    INDEX_MCP = 5
    INDEX_PIP = 6
    INDEX_DIP = 7
    INDEX_TIP = 8
    MIDDLE_MCP = 9
    MIDDLE_PIP = 10
    MIDDLE_DIP = 11
    MIDDLE_TIP = 12
    RING_MCP = 13
    RING_PIP = 14
    RING_DIP = 15
    RING_TIP = 16
    PINKY_MCP = 17
    PINKY_PIP = 18
    PINKY_DIP = 19
    PINKY_TIP = 20


class HandDetector:
    """Detector de mãos usando MediaPipe Hands."""
    
    def __init__(
        self,
        max_hands: int = 2,
        detection_confidence: float = 0.7,
        tracking_confidence: float = 0.5
    ):
        """
        Inicializa o detector de mãos.
        
        Args:
            max_hands: Número máximo de mãos a detectar
            detection_confidence: Confiança mínima para detecção
            tracking_confidence: Confiança mínima para rastreamento
        """
        self.max_hands = max_hands
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        
    def detect(self, frame: np.ndarray) -> List[HandLandmarks]:
        """
        Detecta mãos no frame.
        
        Args:
            frame: Frame BGR do OpenCV
            
        Returns:
            Lista de HandLandmarks para cada mão detectada
        """
        # Converter BGR para RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Processar o frame
        results = self.hands.process(rgb_frame)
        
        detected_hands: List[HandLandmarks] = []
        
        if results.multi_hand_landmarks and results.multi_handedness:
            height, width, _ = frame.shape
            
            for hand_landmarks, handedness in zip(
                results.multi_hand_landmarks,
                results.multi_handedness
            ):
                # Extrair landmarks normalizados
                landmarks = []
                pixel_landmarks = []
                
                for lm in hand_landmarks.landmark:
                    landmarks.append((lm.x, lm.y, lm.z))
                    pixel_landmarks.append((
                        int(lm.x * width),
                        int(lm.y * height)
                    ))
                
                # Obter handedness (Left/Right)
                hand_label = handedness.classification[0].label
                
                detected_hands.append(HandLandmarks(
                    landmarks=landmarks,
                    pixel_landmarks=pixel_landmarks,
                    handedness=hand_label
                ))
        
        return detected_hands
    
    def draw_landmarks(
        self,
        frame: np.ndarray,
        hands: List[HandLandmarks],
        draw_connections: bool = True
    ) -> np.ndarray:
        """
        Desenha os landmarks das mãos no frame.
        
        Args:
            frame: Frame BGR do OpenCV
            hands: Lista de mãos detectadas
            draw_connections: Se True, desenha as conexões entre landmarks
            
        Returns:
            Frame com landmarks desenhados
        """
        output_frame = frame.copy()
        
        for hand in hands:
            # Desenhar cada landmark
            for idx, (px, py) in enumerate(hand.pixel_landmarks):
                # Cor diferente para ponta dos dedos
                if idx in [4, 8, 12, 16, 20]:  # Tips
                    color = (0, 255, 0)  # Verde
                    radius = 8
                else:
                    color = (255, 0, 0)  # Azul
                    radius = 5
                    
                cv2.circle(output_frame, (px, py), radius, color, -1)
            
            if draw_connections:
                # Desenhar conexões
                connections = self.mp_hands.HAND_CONNECTIONS
                for connection in connections:
                    start_idx, end_idx = connection
                    start_point = hand.pixel_landmarks[start_idx]
                    end_point = hand.pixel_landmarks[end_idx]
                    cv2.line(output_frame, start_point, end_point, (255, 255, 255), 2)
        
        return output_frame
    
    def close(self) -> None:
        """Libera recursos do detector."""
        self.hands.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
        return False
