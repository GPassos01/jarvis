# Jarvis - Sistema de Navegação por Gestos

Sistema de controle do computador através de gestos capturados pela webcam.

## 🎯 Fase 1 - MVP

Funcionalidades implementadas:
- ✅ Captura de vídeo da webcam em tempo real
- ✅ Detecção de mão usando MediaPipe
- ✅ Controle do cursor com o dedo indicador
- ✅ Clique simples com gesto de pinça
- ✅ Clique duplo com pinça rápida dupla
- ✅ Clique segurado com pinça sustentada
- ✅ Filtro de suavização para movimento fluido

## 📋 Requisitos

- Python 3.8+
- Webcam funcional
- Sistema operacional: Linux, Windows ou macOS

## 🚀 Instalação

1. Clone o repositório ou navegue até a pasta do projeto:
```bash
cd /home/steps/projetos/pessoais/jarvis
```

2. Crie um ambiente virtual (recomendado):
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# ou
venv\Scripts\activate  # Windows
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

## 🎮 Como Usar

### Executar o sistema:
```bash
python run.py
```

### Opções de linha de comando:
```bash
python run.py --help

# Usar câmera específica
python run.py -c 1

# Modo debug (mostra informações na tela)
python run.py -d

# Sem preview (roda em background)
python run.py --no-preview
```

### Controles:
- **Mover cursor**: Mova o dedo indicador no campo de visão da câmera
- **Clique simples**: Faça gesto de pinça (aproxime polegar e indicador)
- **Clique duplo**: Faça pinça duas vezes rapidamente
- **Clique segurado**: Mantenha a pinça por mais de 0.5 segundos

### Teclas de atalho:
- `Q` - Sair do programa
- `D` - Ativar/desativar modo debug
- `P` - Pausar/retomar controle do cursor

## 📁 Estrutura do Projeto

```
jarvis/
├── README.md
├── requirements.txt
├── requisitos.md
├── run.py
└── src/
    ├── __init__.py
    ├── capture.py          # Captura de vídeo da webcam
    ├── cursor_controller.py # Controle do cursor e cliques
    ├── gesture_recognizer.py # Reconhecimento de gestos
    ├── hand_detector.py     # Detecção de mãos (MediaPipe)
    └── main.py              # Aplicação principal
```

## 🔧 Configuração

O sistema possui configurações padrão otimizadas, mas você pode ajustar:

- **Sensibilidade da pinça**: Altere `pinch_threshold` em `GestureRecognizer`
- **Suavização do cursor**: Ajuste `SmoothingConfig` em `CursorController`
- **Velocidade do cursor**: Modifique `cursor_speed` em `CursorController`
- **Zona morta**: Configure `dead_zone` para ignorar bordas da captura

## 🐛 Solução de Problemas

### Webcam não detectada
- Verifique se a webcam está conectada
- Tente um índice de câmera diferente: `python run.py -c 1`

### Cursor muito lento/rápido
- Ajuste `cursor_speed` no arquivo `cursor_controller.py`
- Modifique a suavização em `SmoothingConfig`

### Cliques não funcionam
- Certifique-se de fazer o gesto de pinça corretamente
- Ajuste `pinch_threshold` para um valor menor se necessário

### Alto uso de CPU
- Reduza a resolução da webcam
- Diminua o FPS alvo

## 📝 Próximas Fases

- **Fase 2**: Modos (cursor, scroll)
- **Fase 3**: Suporte a duas mãos (zoom, rotação)
- **Fase 4**: Atalhos de teclado personalizados
- **Fase 5**: Interface gráfica de configuração
- **Fase 6**: Otimização e empacotamento

## 📄 Licença

Projeto pessoal - Uso livre
