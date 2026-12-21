# Simulador de Tráfico Inteligente

Simulación interactiva de tráfico urbano desarrollada en Python con Pygame. El sistema modela una red de calles como un grafo y aplica el algoritmo **A\*** con heurística Manhattan para calcular la ruta más corta entre un nodo de origen y destino, integrando costos dinámicos por congestión y semáforos.

## Características
- Algoritmo **A\*** dinámico con penalización por tráfico y semáforos en rojo.
- Evitación de colisiones entre vehículos y replanificación automática de rutas.
- Interfaz interactiva para elegir nodos de origen y destino.

## Instalación y uso
1. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Ejecuta el simulador:
   ```bash
   python main.py
   ```