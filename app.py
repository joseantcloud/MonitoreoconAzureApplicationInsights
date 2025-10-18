from flask import Flask, render_template

from opencensus.ext.azure.log_exporter import AzureLogHandler
from opencensus.ext.azure.trace_exporter import AzureExporter
from opencensus.trace import config_integration
from opencensus.trace.samplers import ProbabilitySampler
from opencensus.trace.tracer import Tracer

from opencensus.ext.flask.flask_middleware import FlaskMiddleware
from opencensus.trace import config_integration

import logging
import random
import time


### PASO 2
### CREAR APPLICACION FLASK

app = Flask(__name__)

INSTRUMENTATION_KEY = "91886ee5-ec1c-4ce6-a69a-f5cf3350feff"


# activar integracion con librerias de python 
config_integration.trace_integrations(["logging", "requests"])

# crear logger basico para registro de eventos
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


# configurar handler de envio 
logger.addHandler(AzureLogHandler(
    connection_string=f"InstrumentationKey={INSTRUMENTATION_KEY}"
))


# middleware que intercepta cada solicitud http
middleware = FlaskMiddleware(
    app,
    exporter=AzureExporter(
        connection_string=f"InstrumentationKey={INSTRUMENTATION_KEY}"
    ),
)



# rutas auxiliares de simulacion
# -> estas funciones sirven para generar eventos que seran registrados

def simulate_latency():
    delay = random.uniform(0.2, 1.0)
    time.sleep(delay)
    return delay


def simulate_database_query():
    logger.info("Consulta simulada a la DB ejecutada correctamente")
    return {"result":"OK", "rows": random.randint(10, 100)}

def simulate_error():
    try:
        1/0
    except ZeroDivisionError:
        logger.exception("Error detectado: division por cero")


# rutas principales de FLASK
@app.route("/")
def index():
    logger.info("Index cargado correctamente")
    return render_template("index.html")

# traces
@app.route("/trace")
def trace_event():
    logger.info("Trace ejecutado correctamente")
    return "Trace enviado en App insights"


# latency
@app.route("/latency")
def latency_event():
    delay = simulate_latency()
    logger.warning(f"operacion completa sobre latencia en Azure")
    return f"Simulación completada en {delay:.2f} segundos registrada en Azure"

# error
@app.route("/error")
def error_event():
    simulate_error()
    return "Error simulado---> en app insights"

# db query
@app.route("/dbquery")
def db_query_event():
    data = simulate_database_query()
    return f"Consulta completa en Azure --> filas afectada : {data['rows']}"






### INICIAR SERVER FLASK
if __name__ == "__main__":
    app.run(debug=True, port=5001)