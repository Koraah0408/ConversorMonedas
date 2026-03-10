import os
import io
import base64
import datetime
import requests
import matplotlib
import matplotlib.pyplot as plt
import webbrowser
from threading import Timer
from flask import Flask, render_template, request, redirect, url_for

# Configurar matplotlib para no usar GUI (Backend Agg)
matplotlib.use('Agg')

app = Flask(__name__)

# URL Base de Frankfurter
API_BASE_URL = "https://api.frankfurter.app"

def open_browser():
    webbrowser.open_new('http://127.0.0.1:5000/')

@app.errorhandler(Exception)
def handle_error(e):
    # Error global fallback para mostrar la vista elegante
    return render_template("error.html", error_message=str(e)), 500

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/convert", methods=["POST"])
def convert():
    try:
        amount = request.form.get("amount", type=float)
        from_currency = request.form.get("from_currency")
        to_currency = request.form.get("to_currency")

        if not amount or not from_currency or not to_currency:
            raise ValueError("Todos los campos del formulario son obligatorios.")

        # 1. Petición para la conversión actual (latest)
        current_req = requests.get(f"{API_BASE_URL}/latest", params={"amount": amount, "from": from_currency, "to": to_currency}, timeout=10)
        current_req.raise_for_status()
        current_data = current_req.json()

        result_amount = current_data['rates'][to_currency]
        calc_date = current_data['date']
        
        # Calcular tasa unitaria
        unit_req = requests.get(f"{API_BASE_URL}/latest", params={"amount": 1, "from": from_currency, "to": to_currency}, timeout=10)
        unit_req.raise_for_status()
        unit_rate = unit_req.json()['rates'][to_currency]

        # 2. Petición para el historial de 30 días
        end_date = datetime.date.today()
        start_date = end_date - datetime.timedelta(days=30)
        
        hist_req = requests.get(f"{API_BASE_URL}/{start_date}..{end_date}", params={"from": from_currency, "to": to_currency}, timeout=10)
        hist_req.raise_for_status()
        hist_data = hist_req.json()

        rates = hist_data.get("rates", {})
        
        if not rates:
            raise ValueError(f"No hay datos históricos disponibles para el cruce {from_currency} a {to_currency}.")

        dates = sorted(rates.keys())
        values = [rates[d][to_currency] for d in dates]

        # Cálculos estadísticos
        min_val = min(values)
        max_val = max(values)
        mean_val = sum(values) / len(values)
        
        first_val = values[0]
        last_val = values[-1]
        abs_var = last_val - first_val
        pct_var = (abs_var / first_val) * 100 if first_val != 0 else 0

        # 3. Gráfico de Matplotlib
        # Estilo algo más profesional
        plt.style.use('bmh') # un estilo con grid por defecto
        fig, ax = plt.subplots(figsize=(10, 5))
        
        # Color del gráfico se ajusta para parecer moderno y coherente con el modo oscuro UI si se mostrase en fondo claro, pero pondremos fondonos claros.
        fig.patch.set_facecolor('#ffffff') 
        
        ax.plot(dates, values, color='#2563eb', linewidth=2.5, marker='o', markersize=4, label='Evolución Diaria')
        
        # Marcar min y max explícitamente y con colores vistosos
        min_idx = values.index(min_val)
        max_idx = values.index(max_val)
        
        ax.plot(dates[min_idx], min_val, color='red', marker='v', markersize=12, linestyle='None', label='Mínimo Histórico')
        ax.plot(dates[max_idx], max_val, color='green', marker='^', markersize=12, linestyle='None', label='Máximo Histórico')

        ax.set_title(f'Evolución de {from_currency} a {to_currency} (Últimos 30 días)', fontsize=14, fontweight='bold', color='#1e293b')
        ax.set_xlabel('Fecha', fontsize=12, color='#475569')
        ax.set_ylabel('Tasa de Cambio', fontsize=12, color='#475569')
        
        # Muestra menos fechas en X para evitar solapamiento
        n_ticks = len(dates) // 5 + 1
        ax.set_xticks(dates[::n_ticks])
        plt.xticks(rotation=45, ha='right')
        
        ax.grid(True, linestyle='--', alpha=0.6)
        ax.legend()
        plt.tight_layout()

        # Renderizar a Base64
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100)
        buf.seek(0)
        image_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        plt.close(fig) # Liberar memoria matplotlib

        stats = {
            "mean": round(mean_val, 4),
            "abs_var": round(abs_var, 4),
            "pct_var": round(pct_var, 2)
        }

        return render_template(
            "resultados.html", 
            amount=amount,
            from_currency=from_currency,
            to_currency=to_currency,
            # Aseguramos exactamente 2 decimales string formatting
            result_amount=f"{result_amount:.2f}",
            unit_rate=unit_rate,
            calc_date=calc_date,
            chart_img=image_base64,
            stats=stats
        )

    except requests.exceptions.RequestException as e:
        # Errores de red o de API (si la API de Frankfurter cae)
        return render_template("error.html", error_message="Fallo al conectar con la API de divisas Frankfurter. Verifique su conexión y asegúrese de que el servicio remoto esté operativo."), 500
    except ValueError as e:
        return render_template("error.html", error_message=str(e)), 500
    except Exception as e:
        return render_template("error.html", error_message=f"Ha ocurrido un error inesperado de la aplicación: {str(e)}"), 500

if __name__ == "__main__":
    # Abre servidor asincronamente
    Timer(1.25, open_browser).start()
    app.run(port=5000, debug=False)
