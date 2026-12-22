import requests

URL = "https://api.open-meteo.com/v1/forecast"


class ApiClima:

    def pronostico(self, latitud, longitud, zona_horaria, desde, hasta):
        respuesta = requests.get(
            URL,
            params={
                "latitude": float(latitud),
                "longitude": float(longitud),
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "hourly": "temperature_2m,precipitation_probability,weather_code",
                "timezone": zona_horaria,
                "start_date": desde.isoformat(),
                "end_date": hasta.isoformat(),
            },
            timeout=15,
        )
        respuesta.raise_for_status()
        datos = respuesta.json()
        diario = datos["daily"]
        por_hora = datos.get("hourly", {})
        horas = {}
        for momento, temperatura, lluvia, codigo in zip(
                por_hora.get("time", []), por_hora.get("temperature_2m", []),
                por_hora.get("precipitation_probability", []), por_hora.get("weather_code", [])):
            horas.setdefault(momento[:10], []).append(
                {"hora": int(momento[11:13]), "temperatura": temperatura, "lluvia": lluvia, "codigo": codigo})
        return [
            {"fecha": fecha, "codigo": codigo, "maxima": maxima, "minima": minima, "lluvia": lluvia,
             "horas": horas.get(fecha, [])}
            for fecha, codigo, maxima, minima, lluvia in zip(
                diario["time"], diario["weather_code"], diario["temperature_2m_max"],
                diario["temperature_2m_min"], diario["precipitation_probability_max"])
        ]