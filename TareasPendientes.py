import time
import datetime
import json
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

os.environ['WDM_LOG_LEVEL'] = '0'  # Si usas webdriver-manager

fechaActual = datetime.date.today()
mesActual= fechaActual.month
print(mesActual)
# --- Meses ---
meses = {
    1:"enero",
    2: "febrero",
    3: "marzo",
    4: "abril",
    5: "mayo",
    6: "junio",
    7: "julio",
    8: "agosto",
    9: "septiembre",
    10: "octubre",
    11: "noviembre",
    12: "diciembre",
}
print("Mes a texto: ", meses[mesActual])
# --- Configuración ---
diaActual = datetime.date.today().day
url_nexus = "https://deimos.dgi.uanl.mx/cgi-bin/wspd_cgi.sh/login.htm"
correo = "victor.balderasf@uanl.edu.mx"
matricula = "2202491"
contraseñaUsuario = "HmC4$LnY5R@"
chromedriver_path = "./chromedriver.exe"

# --- Opciones de Chrome Headless ---
options = Options()
#options.add_argument("--headless=new")
options.add_argument("--start-maximized")

service = Service(chromedriver_path)
driver = webdriver.Chrome(service=service, options=options)
wait = WebDriverWait(driver, 50)

# --- Abrir página de login ---
driver.get(url_nexus)

# --- Login ---
cuenta = wait.until(EC.presence_of_element_located((By.NAME, "HTMLUsuCve")))
cuenta.send_keys(matricula, Keys.ARROW_DOWN)

contraseña = driver.find_element(By.NAME, "HTMLPassword")
contraseña.send_keys(contraseñaUsuario)
contraseña.send_keys(Keys.RETURN)

# --- Click en Nexus usando JS ---
print(f"[{fechaActual}] Entrando a Nexus")
nexus_link = wait.until(EC.presence_of_element_located((By.XPATH, "//a[@onmouseover=\"muestra('nexus')\"]")))
driver.execute_script("arguments[0].scrollIntoView(true);", nexus_link)
driver.execute_script("arguments[0].click();", nexus_link)

# --- Ingresar a Nexus ---
print(f"[{fechaActual}] Completado ")
btn_nexus = wait.until(EC.presence_of_element_located((By.NAME, "btnNexus")))
driver.execute_script("arguments[0].click();", btn_nexus)

# --- Ventanas ---
print(f"[{fechaActual}] Dirigiendonos a la ventana 1")
ventanas = driver.window_handles
driver.switch_to.window(ventanas[0])

# --- Abrir SIASE ---
print(f"[{fechaActual}] Abriendo SIASE ")
siase_link = wait.until(EC.presence_of_element_located((By.XPATH, "//a[@onmouseover=\"muestra('siase')\"]")))
driver.execute_script("arguments[0].click();", siase_link)

siase_link2 = wait.until(EC.presence_of_element_located((By.XPATH, "//p[contains(text(), 'ESCUELA PREPARATORIA NO. 17 - TÉCNICO EN SISTEMAS COMPUTACIONALES')]")))
driver.execute_script("arguments[0].click();", siase_link2)

driver.switch_to.window(driver.window_handles[-1])

# --- Volver a ventana Nexus ---
print(f"[{fechaActual}] Volviendo a Nexus ")
driver.switch_to.window(driver.window_handles[1])

# --- Abrir calendario ---
print(f"[{fechaActual}] Abriendo calendario de actividades...")
calendarioNexus = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "fa-calendar")))
driver.execute_script("arguments[0].click();", calendarioNexus)

# --- Seleccionar pestaña Próximas ---
print(f"[{fechaActual}] Seleccionando pestaña Próximas...")
proximasTareas = wait.until(
    EC.element_to_be_clickable(
        (By.XPATH, "//div[contains(@class,'w-100') and normalize-space(text())='Próximas']/..")
    )
)
driver.execute_script("arguments[0].click();", proximasTareas)

# --- Esperar a que carguen las actividades ---
print(f"[{fechaActual}] Verificando si hay tareas el día {diaActual}...")
actividades = wait.until(
    EC.presence_of_all_elements_located((By.XPATH, "//mat-card[contains(@class, 'nx-actividad')]"))
)

data = []

# --- Obtener día actual desde Nexus ---
tareaDia = wait.until(
    EC.presence_of_element_located(
        (By.XPATH, f"//div[contains(@class,'font-size-50') and normalize-space(text())='{diaActual}']")
    )
)
"""
<div _ngcontent-c28="" class="font-size-18 line-height-initial absolute bottom-0 w-100 text-center pb-1 bold-500">Agosto</div>
"""
tareaMes = wait.until(
    EC.presence_of_element_located(
        (By.XPATH, f"//div[contains(@class,'font-size-18') and normalize-space(text())='{meses[mesActual]}']")
    )
)

mes = tareaMes.text.strip()
# --- Obtener el mes actual de NExus ---

# Convertimos a entero el día mostrado en Nexus
dia_nexus = int(tareaDia.text.strip())

# --- Iterar actividades ---
for actividad in actividades:
    try:
        titulo = actividad.find_element(By.XPATH, ".//div[contains(@class,'primary')]").text.strip()
        subtitulo = actividad.find_element(By.XPATH, ".//div[contains(@class,'text-ellipsis')]").text.strip()
        valor = actividad.find_element(By.XPATH, ".//td[normalize-space()='Valor:']/following-sibling::td").text.strip()
        entrega = actividad.find_element(By.XPATH, ".//td[normalize-space()='Entrega:']/following-sibling::td").text.strip()

        # print(f"Dia actual: {diaActual}, dia en Nexus: {dia_nexus} -> {diaActual == dia_nexus}")

        if dia_nexus == diaActual and meses[mesActual] == mes:
            data.append({
                "dia": dia_nexus,
                "titulo": titulo,
                "subtitulo": subtitulo,
                "valor": valor,
                "entrega": entrega
            })

    except Exception as e:
        print(f"[{fechaActual}] Error procesando actividad:", e)

# --- Mostrar resultado y guardar en JSON ---
if data:
    print(f"[{fechaActual}]  Tenemos tareas pendientes:")
    for d in data:
        print(d)
    with open("actividades.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
else:
    print(f"[{fechaActual}]  No hay tareas pendientes hoy")

time.sleep(999999999)  # para ver el navegador antes de cerrarlo
driver.quit()
