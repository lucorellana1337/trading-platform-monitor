
# Trading Platform Monitor

Este proyecto es un monitor básico de precios de mercados financieros, diseñado como mini-proyecto para demostrar habilidades técnicas relevantes a una posición de Junior Trading Operations Engineer.

---

## 📌 Características
- Consulta de precios en tiempo real usando **yfinance**.
- Guarda los datos de precios en una base de datos SQLite (`database.db`).
- Genera logs de ejecución en consola y en archivo (`logs/monitor.log`).
- Sistema de alertas para detectar precios fuera de rangos definidos.
- Soporta ejecución única o en loop con intervalos programados.

---

## ⚙️ Instalación

1. Clonar repositorio:
```bash
git clone <URL_DEL_REPOSITORIO>
cd trading-platform-monitor
```

2. Crear entorno virtual:
```bash
python -m venv venv
```

3. Activar entorno virtual:
- En PowerShell:
```powershell
.\venv\Scripts\Activate.ps1

```
o
```powershell
.\venv\Scripts\activate.bat
```

4. Instalar dependencias:
```powershell
pip install -r requirements.txt
```

---

## 🚀 Uso

### Ejecutar una vez:
```powershell
python monitor.py --once
```

### Ejecutar en loop:
```powershell
python monitor.py --loop --interval 60
```
Donde `--interval` define segundos entre chequeos.

---

## 🛠 Tecnología usada
- Python 3.x
- [yfinance](https://pypi.org/project/yfinance/)
- [pandas](https://pypi.org/project/pandas/)
- [schedule](https://pypi.org/project/schedule/)
- SQLite

---

## 📂 Estructura del proyecto
```
trading-platform-monitor/
│── monitor.py
│── requirements.txt
│── README.md
│── .gitignore
│── logs/
│── database.db
│── venv/
```

---

## ⚠️ Notas
Este proyecto es un ejemplo educativo y no debe usarse como sistema de trading en producción.
