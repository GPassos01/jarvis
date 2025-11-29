"""
Jarvis - Sistema de Navegação no PC por Gestos na Webcam
Módulo principal - Fase 1 (MVP)

Funcionalidades:
- Captura webcam
- Detecção de mão
- Cursor básico
- Clique (pinça)
- Filtro de suavização
"""

import cv2
import sys
import time
from typing import Optional

from .capture import VideoCapture
from .hand_detector import HandDetector, HandLandmarkIndex
from .gesture_recognizer import GestureRecognizer, GestureType
from .cursor_controller import CursorController, SmoothingConfig


class JarvisApp:
    """Aplicação principal do Jarvis."""
    
    def __init__(
        self,
        camera_index: int = 0,
        show_preview: bool = True,
        debug_mode: bool = False
    ):
        """
        Inicializa a aplicação.
        
        Args:
            camera_index: Índice da câmera
            show_preview: Se deve mostrar preview da webcam
            debug_mode: Se deve mostrar informações de debug
        """
        self.show_preview = show_preview
        self.debug_mode = debug_mode
        self.running = False
        
        # Componentes
        self.capture = VideoCapture(camera_index=camera_index)
        self.hand_detector = HandDetector(max_hands=1)  # MVP: uma mão
        self.gesture_recognizer = GestureRecognizer(pinch_threshold=0.06)
        
        # Configuração de suavização
        smoothing_config = SmoothingConfig(
            enabled=True,
            window_size=5,
            responsiveness=0.4
        )
        
        self.cursor_controller: Optional[CursorController] = None
        self.smoothing_config = smoothing_config
        
        # Métricas
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0
        
        # Estado
        self.is_active = True  # Sistema ativo para controlar
        self.last_gesture: Optional[GestureType] = None
        
    def _update_fps(self) -> None:
        """Atualiza contador de FPS."""
        self.fps_counter += 1
        elapsed = time.time() - self.fps_start_time
        
        if elapsed >= 1.0:
            self.current_fps = self.fps_counter / elapsed
            self.fps_counter = 0
            self.fps_start_time = time.time()
    
    def _draw_debug_info(self, frame, gesture_result, action: str) -> None:
        """Desenha informações de debug no frame."""
        height, width = frame.shape[:2]
        
        # Background semi-transparente
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (300, 150), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
        
        # Informações
        y_offset = 30
        line_height = 25
        
        # FPS
        cv2.putText(
            frame, f"FPS: {self.current_fps:.1f}",
            (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2
        )
        y_offset += line_height
        
        # Status
        status = "ATIVO" if self.is_active else "INATIVO"
        color = (0, 255, 0) if self.is_active else (0, 0, 255)
        cv2.putText(
            frame, f"Status: {status}",
            (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2
        )
        y_offset += line_height
        
        # Gesto atual
        if gesture_result:
            cv2.putText(
                frame, f"Gesto: {gesture_result.gesture.name}",
                (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2
            )
            y_offset += line_height
            
            cv2.putText(
                frame, f"Dist. Pinca: {gesture_result.pinch_distance:.3f}",
                (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2
            )
            y_offset += line_height
        
        # Ação
        if action != "none":
            cv2.putText(
                frame, f"Acao: {action}",
                (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2
            )
        
        # Instruções
        cv2.putText(
            frame, "Q: Sair | D: Debug | P: Pausar",
            (20, height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1
        )
    
    def run(self) -> None:
        """Loop principal da aplicação."""
        print("=" * 50)
        print("JARVIS - Sistema de Navegação por Gestos")
        print("=" * 50)
        print("\nIniciando...")
        
        # Iniciar captura
        if not self.capture.start():
            print("ERRO: Não foi possível acessar a webcam!")
            return
            
        print(f"Webcam iniciada: {self.capture.get_frame_size()}")
        
        # Inicializar controlador do cursor
        width, height = self.capture.get_frame_size()
        self.cursor_controller = CursorController(
            frame_width=width,
            frame_height=height,
            smoothing_config=self.smoothing_config
        )
        
        print("\nControles:")
        print("  - Mova o dedo indicador para controlar o cursor")
        print("  - Faça pinça (polegar + indicador) para clicar")
        print("  - Pressione 'Q' para sair")
        print("  - Pressione 'D' para toggle debug")
        print("  - Pressione 'P' para pausar/retomar")
        print("-" * 50)
        
        self.running = True
        
        try:
            while self.running:
                # Capturar frame
                success, frame = self.capture.read()
                
                if not success:
                    print("Erro ao capturar frame")
                    continue
                
                # Atualizar FPS
                self._update_fps()
                
                gesture_result = None
                action = "none"
                
                # Detectar mãos
                hands = self.hand_detector.detect(frame)
                
                if hands and self.is_active:
                    hand = hands[0]  # Usar primeira mão
                    
                    # Reconhecer gesto
                    gesture_result = self.gesture_recognizer.recognize(hand)
                    
                    # Obter posição do indicador
                    index_tip = hand.landmarks[HandLandmarkIndex.INDEX_TIP]
                    
                    # Mover cursor (usando coordenadas normalizadas)
                    self.cursor_controller.move_cursor(index_tip[0], index_tip[1])
                    
                    # Verificar pinça para clique
                    is_pinching, _ = self.gesture_recognizer.is_pinching(hand)
                    action = self.cursor_controller.handle_pinch(is_pinching)
                    
                    # Desenhar landmarks
                    if self.show_preview:
                        frame = self.hand_detector.draw_landmarks(frame, hands)
                        
                        # Destacar ponta do indicador
                        index_px = hand.pixel_landmarks[HandLandmarkIndex.INDEX_TIP]
                        cv2.circle(frame, index_px, 15, (0, 255, 255), 3)
                        
                        # Indicador de pinça
                        if is_pinching:
                            thumb_px = hand.pixel_landmarks[HandLandmarkIndex.THUMB_TIP]
                            cv2.line(frame, index_px, thumb_px, (0, 255, 0), 3)
                            cv2.circle(frame, index_px, 20, (0, 255, 0), 3)
                
                # Mostrar preview
                if self.show_preview:
                    if self.debug_mode:
                        self._draw_debug_info(frame, gesture_result, action)
                    
                    cv2.imshow("Jarvis - Controle por Gestos", frame)
                
                # Processar teclas
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q') or key == ord('Q'):
                    print("\nEncerrando...")
                    self.running = False
                    
                elif key == ord('d') or key == ord('D'):
                    self.debug_mode = not self.debug_mode
                    print(f"Debug: {'ON' if self.debug_mode else 'OFF'}")
                    
                elif key == ord('p') or key == ord('P'):
                    self.is_active = not self.is_active
                    print(f"Sistema: {'ATIVO' if self.is_active else 'PAUSADO'}")
                    if not self.is_active:
                        self.cursor_controller.reset()
                        
        except KeyboardInterrupt:
            print("\nInterrompido pelo usuário")
            
        finally:
            self._cleanup()
    
    def _cleanup(self) -> None:
        """Libera recursos."""
        print("Liberando recursos...")
        
        self.capture.stop()
        self.hand_detector.close()
        cv2.destroyAllWindows()
        
        if self.cursor_controller:
            self.cursor_controller.reset()
            
        print("Finalizado!")


def main():
    """Função principal."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Jarvis - Controle por Gestos")
    parser.add_argument(
        "-c", "--camera",
        type=int,
        default=0,
        help="Índice da câmera (default: 0)"
    )
    parser.add_argument(
        "--no-preview",
        action="store_true",
        help="Desabilitar preview da webcam"
    )
    parser.add_argument(
        "-d", "--debug",
        action="store_true",
        help="Ativar modo debug"
    )
    
    args = parser.parse_args()
    
    app = JarvisApp(
        camera_index=args.camera,
        show_preview=not args.no_preview,
        debug_mode=args.debug
    )
    
    app.run()


if __name__ == "__main__":
    main()
