import os

# Las pruebas exigen login aunque el .env local tenga activado el modo demo.
os.environ["DEMO_WITHOUT_LOGIN"] = "0"
