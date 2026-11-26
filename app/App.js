import { useState } from "react";
import { ActivityIndicator, View } from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import { StatusBar } from "expo-status-bar";
import { useFonts, Lora_700Bold } from "@expo-google-fonts/lora";
import { Inter_400Regular, Inter_700Bold } from "@expo-google-fonts/inter";

import NuevoViaje from "./src/pantallas/NuevoViaje";
import Generando from "./src/pantallas/Generando";
import Itinerario from "./src/pantallas/Itinerario";
import { confirmarPropuesta, generarPropuesta } from "./src/api";
import { rangoDeFechas } from "./src/formato";
import { colores } from "./src/tema";
import { avisar } from "./src/avisar";

// IUGeneracion del DSD: las pantallas del CUU01 y el paso de una a otra
export default function App() {
  const [fuentesListas] = useFonts({ Lora_700Bold, Inter_400Regular, Inter_700Bold });
  const [pantalla, setPantalla] = useState("nuevo");   // "nuevo" | "generando" | "itinerario"
  const [viaje, setViaje] = useState(null);            // ciudad, fechas y presupuesto elegidos
  const [propuesta, setPropuesta] = useState(null);    // propuesta-itinerario que devuelve el backend
  const [errorCU, setErrorCU] = useState(null);        // {codigo, mensaje, opciones} de un flujo alternativo
  const [confirmando, setConfirmando] = useState(false);
  const [confirmado, setConfirmado] = useState(false);

  // pasos 1 y 2: ingresarDatosViaje -> generarPropuesta
  async function alGenerar(solicitud, nombreCiudad) {
    setViaje({
      ciudad: nombreCiudad,
      fechas: rangoDeFechas(solicitud.fecha_inicio, solicitud.fecha_fin),
      presupuesto: solicitud.presupuesto_maximo,
    });
    setErrorCU(null);
    setPantalla("generando");
    try {
      setPropuesta(await generarPropuesta(solicitud));
      setConfirmado(false);
      setPantalla("itinerario");
    } catch (error) {
      setErrorCU(error);          // 1.a, 1.b, 1.c, 2.a.2...: se muestra en el formulario
      setPantalla("nuevo");
    }
  }

  // paso 3: confirmarPropuesta -> confirmarItinerario
  async function alConfirmar() {
    setConfirmando(true);
    try {
      await confirmarPropuesta(propuesta.id_propuesta);
      setConfirmado(true);
    } catch (error) {
      avisar("No se pudo confirmar", error.mensaje || String(error));
    }
    setConfirmando(false);
  }

  if (!fuentesListas) {
    return (
      <View style={{ flex: 1, backgroundColor: colores.fondo, justifyContent: "center" }}>
        <ActivityIndicator color={colores.bordo} />
      </View>
    );
  }

  const fondo = pantalla === "generando" ? colores.bordo : colores.fondo;

  return (
    <SafeAreaProvider>
      <SafeAreaView style={{ flex: 1, backgroundColor: fondo }}>
        <StatusBar style={pantalla === "generando" ? "light" : "dark"} />

        {/* el formulario queda siempre montado (oculto) para no perder lo que se cargó */}
        <View style={{ flex: 1, display: pantalla === "nuevo" ? "flex" : "none" }}>
          <NuevoViaje onGenerar={alGenerar} errorCasoDeUso={errorCU} onCerrarError={() => setErrorCU(null)} />
        </View>

        {pantalla === "generando" && <Generando ciudad={viaje.ciudad} fechas={viaje.fechas} />}

        {pantalla === "itinerario" && (
          <Itinerario
            propuesta={propuesta}
            viaje={viaje}
            confirmado={confirmado}
            confirmando={confirmando}
            onConfirmar={alConfirmar}
            onEditar={() => setPantalla("nuevo")}
            onTerminar={() => setPantalla("nuevo")}
          />
        )}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}