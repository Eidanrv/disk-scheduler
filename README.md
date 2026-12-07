# Disk Scheduler - Simulador web

## Requisitos
- Python 3.10 o superior
- Navegador moderno
- Conexión a internet para cargar Chart.js y las fuentes web (la aplicación y sus cálculos funcionan localmente)

## Instalación
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Abrir http://127.0.0.1:5000

## Notas de modelado
- Las peticiones se generan aleatoriamente con reemplazo, dentro de las pistas 0 a tracks-1.
- El tiempo total es costo de movimiento por tiempo entre pistas.
- La desviación estándar es poblacional y se calcula sobre los movimientos consecutivos, incluidos los desplazamientos a extremos y el retorno de C-SCAN.
- En SCAN y N-STEP, el cabezal llega al extremo físico antes de invertir cuando hay solicitudes al otro lado.
- En C-SCAN, el retorno entre extremos se contabiliza como movimiento.
- N-STEP congela lotes consecutivos de N solicitudes en orden de llegada y aplica SCAN a cada lote.
- Las complejidades mostradas describen las implementaciones incluidas.
