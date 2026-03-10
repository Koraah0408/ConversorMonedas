# Conversor de Monedas

Aplicación web desarrollada en Python y Flask que permite convertir divisas en tiempo real utilizando la API pública de Frankfurter (sin necesidad de API keys). Además proporciona un historial visual del último mes de la conversión utilizando `matplotlib`.

## Requisitos Previos

Asegúrate de tener instalado [Python 3.8+](https://www.python.org/downloads/) o superior. 
Se recomienda utilizar un entorno virtual para instalar las dependencias.

## Instalación

1. Clona el repositorio o abre la carpeta del proyecto en tu terminal:
   ```bash
   cd ConversorMonedas
   ```

2. (Opcional) Crea y activa un entorno virtual:
   - **Windows:** 
     ```bash
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **Mac/Linux:** 
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. Instala las dependencias necesarias:
   ```bash
   pip install flask requests matplotlib
   ```

## Ejecución

Para iniciar el servidor, simplemente ejecuta el script principal:

```bash
python conversor.py
```

El servidor web iniciará localmente en el puerto 5000 y, además, **el navegador se abrirá automáticamente** dirigiéndose a `http://127.0.0.1:5000/`.

## Características Clave

* **Diseño Moderno "Glassmorphism"**: Interfaz oscura, animaciones y diseño intuitivo con diseño web responsivo.
* **Cargas Dinámicas**: No hay una lista de monedas escrita manualmente; en su lugar, se cargan de forma dinámica al abrir el sitio utilizando JavaScript.
* **Gráficos en Memoria**: Para evitar ensuciar el disco duro, los gráficos del historial de 30 días se generan temporalmente y se convierten a base 64 para incorporarlos en el HTML.
* **Manejo de Errores**: Páginas de error amigables para proteger el flujo del usuario ante interrupciones de conexión de la API.
