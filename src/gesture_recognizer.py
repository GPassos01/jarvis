"""
Módulo de reconhecimento de gestos.
RF04 — Reconhecer gestos básicos: mão aberta, punho, pinça, indicador estendido, etc.
"""

import numpy as np
from enum import Enum, auto
from typing import Optional, List, Tuple
from dataclasses import dataclass

from .hand_detector import HandLandmarks, HandLandmarkIndex


class GestureType(Enum):
    """Tipos de gestos reconhecidos."""
    NONE = auto()
    OPEN_HAND = auto()      # Mão aberta
    FIST = auto()           # Punho fechado
    PINCH = auto()          # Pinça (polegar + indicador)
    POINTING = auto()       # Indicador estendido
    PEACE = auto()          # Paz (indicador + médio)
    THUMBS_UP = auto()      # Joinha
    OK = auto()             # OK (polegar + indicador formando círculo)


@dataclass
class GestureResult:
    """Resultado do reconhecimento de gesto."""
    gesture: GestureType
    confidence: float
    pinch_distance: float = 0.0  # Distância entre polegar e indicador
    hand: Optional[HandLandmarks] = None


class GestureRecognizer:
    """Reconhece gestos a partir dos landmarks da mão."""
    
    def __init__(self, pinch_threshold: float = 0.05):
        """
        Inicializa o reconhecedor de gestos.
        
        Args:
            pinch_threshold: Distância máxima para considerar pinça
        """
        self.pinch_threshold = pinch_threshold
        
    def _calculate_distance(
        self,
        p1: Tuple[float, float, float],
        p2: Tuple[float, float, float]
    ) -> float:
        """Calcula a distância euclidiana entre dois pontos."""
        return np.sqrt(
            (p1[0] - p2[0]) ** 2 +
            (p1[1] - p2[1]) ** 2 +
            (p1[2] - p2[2]) ** 2
        )
    
    def _is_finger_extended(
        self,
        hand: HandLandmarks,
        finger_tip: int,
        finger_pip: int,
        finger_mcp: int
    ) -> bool:
        """
        Verifica se um dedo está estendido.
        
        Compara a posição Y do tip com o PIP.
        Para o polegar, usa comparação X.
        """
        tip = hand.landmarks[finger_tip]
        pip = hand.landmarks[finger_pip]
        mcp = hand.landmarks[finger_mcp]
        
        # Para dedos normais: tip está acima (Y menor) que PIP
        # Considerando que Y cresce para baixo
        return tip[1] < pip[1]
    
    def _is_thumb_extended(self, hand: HandLandmarks) -> bool:
        """Verifica se o polegar está estendido."""
        thumb_tip = hand.landmarks[HandLandmarkIndex.THUMB_TIP]
        thumb_ip = hand.landmarks[HandLandmarkIndex.THUMB_IP]
        thumb_mcp = hand.landmarks[HandLandmarkIndex.THUMB_MCP]
        
        # Polegar estendido: tip está mais longe do centro da mão que MCP
        # Simplificado: verifica se tip está mais à esquerda/direita que IP
        if hand.handedness == "Right":
            return thumb_tip[0] < thumb_ip[0]
        else:
            return thumb_tip[0] > thumb_ip[0]
    
    def _get_extended_fingers(self, hand: HandLandmarks) -> List[bool]:
        """
        Retorna lista indicando quais dedos estão estendidos.
        
        Returns:
            Lista [polegar, indicador, médio, anelar, mindinho]
        """
        extended = []
        
        # Polegar
        extended.append(self._is_thumb_extended(hand))
        
        # Indicador
        extended.append(self._is_finger_extended(
            hand,
            HandLandmarkIndex.INDEX_TIP,
            HandLandmarkIndex.INDEX_PIP,
            HandLandmarkIndex.INDEX_MCP
        ))
        
        # Médio
        extended.append(self._is_finger_extended(
            hand,
            HandLandmarkIndex.MIDDLE_TIP,
            HandLandmarkIndex.MIDDLE_PIP,
            HandLandmarkIndex.MIDDLE_MCP
        ))
        
        # Anelar
        extended.append(self._is_finger_extended(
            hand,
            HandLandmarkIndex.RING_TIP,
            HandLandmarkIndex.RING_PIP,
            HandLandmarkIndex.RING_MCP
        ))
        
        # Mindinho
        extended.append(self._is_finger_extended(
            hand,
            HandLandmarkIndex.PINKY_TIP,
            HandLandmarkIndex.PINKY_PIP,
            HandLandmarkIndex.PINKY_MCP
        ))
        
        return extended
    
    def _get_pinch_distance(self, hand: HandLandmarks) -> float:
        """Calcula a distância entre polegar e indicador."""
        thumb_tip = hand.landmarks[HandLandmarkIndex.THUMB_TIP]
        index_tip = hand.landmarks[HandLandmarkIndex.INDEX_TIP]
        return self._calculate_distance(thumb_tip, index_tip)
    
    def recognize(self, hand: HandLandmarks) -> GestureResult:
        """
        Reconhece o gesto de uma mão.
        
        Args:
            hand: Landmarks da mão
            
        Returns:
            Resultado do reconhecimento
        """
        extended = self._get_extended_fingers(hand)
        pinch_distance = self._get_pinch_distance(hand)
        
        # Verificar pinça primeiro (polegar e indicador próximos)
        if pinch_distance < self.pinch_threshold:
            return GestureResult(
                gesture=GestureType.PINCH,
                confidence=1.0 - (pinch_distance / self.pinch_threshold),
                pinch_distance=pinch_distance,
                hand=hand
            )
        
        # Contar dedos estendidos
        count = sum(extended)
        
        # Mão aberta (todos os dedos estendidos)
        if count >= 4:
            return GestureResult(
                gesture=GestureType.OPEN_HAND,
                confidence=0.9,
                pinch_distance=pinch_distance,
                hand=hand
            )
        
        # Punho fechado (nenhum ou um dedo estendido)
        if count <= 1 and not extended[1]:  # Indicador não estendido
            return GestureResult(
                gesture=GestureType.FIST,
                confidence=0.9,
                pinch_distance=pinch_distance,
                hand=hand
            )
        
        # Indicador apontando (só indicador estendido)
        if extended[1] and not extended[2] and not extended[3] and not extended[4]:
            return GestureResult(
                gesture=GestureType.POINTING,
                confidence=0.9,
                pinch_distance=pinch_distance,
                hand=hand
            )
        
        # Paz (indicador e médio estendidos)
        if extended[1] and extended[2] and not extended[3] and not extended[4]:
            return GestureResult(
                gesture=GestureType.PEACE,
                confidence=0.85,
                pinch_distance=pinch_distance,
                hand=hand
            )
        
        # Joinha (só polegar estendido)
        if extended[0] and not extended[1] and not extended[2] and not extended[3] and not extended[4]:
            return GestureResult(
                gesture=GestureType.THUMBS_UP,
                confidence=0.85,
                pinch_distance=pinch_distance,
                hand=hand
            )
        
        # Nenhum gesto específico reconhecido
        return GestureResult(
            gesture=GestureType.NONE,
            confidence=0.0,
            pinch_distance=pinch_distance,
            hand=hand
        )
    
    def is_pinching(self, hand: HandLandmarks) -> Tuple[bool, float]:
        """
        Verifica rapidamente se está fazendo pinça.
        
        Returns:
            Tupla (está_pinçando, distância)
        """
        distance = self._get_pinch_distance(hand)
        return distance < self.pinch_threshold, distance
