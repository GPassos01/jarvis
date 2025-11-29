# Sistema de Navegação no PC por Gestos na Webcam

## 1. Visão Geral do Sistema

Um sistema que permite controlar ações do computador através de gestos capturados pela webcam. Utiliza visão computacional para detectar mãos, interpretar gestos e convertê-los em comandos como mover o cursor, clicar, rolar a página e acionar atalhos.

---

## 2. Requisitos Funcionais (RF)

### **RF01 — Captura de Imagem**

Capturar vídeo da webcam em tempo real (mínimo 15 FPS).

### **RF02 — Detecção de Mãos**

Identificar uma ou duas mãos simultaneamente.

### **RF03 — Landmarks**

Extrair 21 landmarks por mão.

### **RF04 — Classificação de Gestos**

Reconhecer gestos básicos: mão aberta, punho, pinça, indicador estendido, etc.

### **RF05 — Controle do Cursor**

Mapear o movimento do dedo indicador ao cursor do mouse.

### **RF06 — Cliques**

* Pinça → clique simples
* Pinça rápida dupla → clique duplo
* Pinça sustentada → clique segurado
* Gesto alternativo → clique direito

### **RF07 — Scroll**

Scroll vertical/horizontal baseado em gestos.

### **RF08 — Gestos com Duas Mãos**

* Zoom in/out
* Rotação
* Ativação de modos

### **RF09 — Atalhos de Teclado**

Mapear gestos para atalhos como: Ctrl+C, Ctrl+V, Alt+Tab, etc.

### **RF10 — Sistema de Modos**

* Modo cursor
* Modo scroll
* Modo zoom
* Modo atalhos

### **RF11 — Calibração**

Configurar sensibilidade, área útil, velocidade do cursor/scroll.

### **RF12 — Configurações Persistentes**

Salvar preferências em arquivo JSON.

### **RF13 — Execução em Background**

Permitir rodar minimizado.

### **RF14 — Gesto de Ativação/Desativação**

Ex.: gesto "OK" para ligar/desligar.

---

## 3. Requisitos Não Funcionais (RNF)

### **RNF01 — Desempenho**

* Latência máxima de 80 ms
* FPS alvo: 30

### **RNF02 — Compatibilidade**

Windows 10/11, Linux e macOS (opcional).

### **RNF03 — Usabilidade**

Gestos naturais e confortáveis.

### **RNF04 — Robustez**

Tolerância a iluminação ruim e ruído visual.

### **RNF05 — Privacidade**

Processamento totalmente local.

### **RNF06 — Modularidade**

Arquitetura escalável.

### **RNF07 — Baixo Consumo**

Uso de CPU ≤ 20%.

---

## 4. Arquitetura do Sistema

```
Webcam → Captura (OpenCV)
       → Hand Tracking (MediaPipe)
       → Gesture Recognition Layer
       → Action Manager (mouse/teclado)
       → GUI/Config
```

**Componentes:**

* Captura de vídeo
* Detecção de mãos
* Reconhecimento de gestos
* Sistema de modos
* Executor de ações
* Interface de configuração

---

## 5. Fluxo de Funcionamento

1. Sistema inicia e captura webcam.
2. Detecta mãos e landmarks.
3. Classifica gestos.
4. Verifica modo ativo.
5. Interpreta gestos segundo o modo.
6. Converte em ações do mouse/teclado.
7. Loop contínuo.

---

## 6. Casos de Uso

### **UC01 — Mover Cursor**

Indicador controla o cursor.

### **UC02 — Clicar**

Pinça representa clique.

### **UC03 — Scroll**

Mão esquerda aberta ativa scroll; mão direita move.

### **UC04 — Zoom com Duas Mãos**

Aproximação/afastamento das mãos altera zoom.

### **UC05 — Atalhos**

Gestos personalizados acionam atalhos.

### **UC06 — Pausar/Ativar Sistema**

Gesto "OK" liga/desliga.

---

## 7. Plano de Desenvolvimento

### **Fase 1 — MVP**

* Captura webcam
* Detecção de mão
* Cursor básico
* Clique
* Filtro de suavização

### **Fase 2 — Modos**

* Modo cursor
* Modo scroll

### **Fase 3 — Duas Mãos**

* Zoom
* Rotação

### **Fase 4 — Atalhos**

* Mapeamento de gestos
* Arquivo de configuração

### **Fase 5 — GUI**

* Janela de ajuste
* Calibração

### **Fase 6 — Versão Final**

* Otimização
* Empacotamento

---

## 8. Riscos e Mitigações

| Risco            | Mitigação                        |
| ---------------- | -------------------------------- |
| Iluminação ruim  | Calibração + filtros             |
| Latência alta    | Otimizar pipeline, uso de GPU    |
| Falsos positivos | Confirmação por múltiplos frames |
| Webcam fraca     | Reduzir resolução                |

---

## 9. Versões Futuras

* Gestos personalizados com modelo treinado
* Controle 3D (Blender)
* Combinação gesto + voz
* Versão AR/VR

---
