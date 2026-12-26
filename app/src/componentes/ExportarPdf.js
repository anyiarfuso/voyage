import { createElement, useEffect, useState } from "react";
import { ActivityIndicator, Modal, Platform, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";

import HojaInferior from "./HojaInferior";
import { exportarPdf } from "../api";
import { avisar, avisarExito, avisarInfo } from "../avisar";
import { colores, fuentes, tono } from "../tema";

function nombreDeArchivo(titulo) {
  const limpio = (titulo || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  return `itinerario-${limpio || "voyage"}.pdf`;
}

export default function ExportarPdf({ visible, idItinerario, titulo, token, onCerrar, onSesionVencida }) {
  const [pdf, setPdf] = useState(null);
  const [premium, setPremium] = useState(null);
  const nombre = nombreDeArchivo(titulo);

  useEffect(() => {
    if (!visible) return;
    if (Platform.OS !== "web") {
      onCerrar();
      avisarInfo("Exportar PDF", "Por ahora la exportación funciona desde la versión web.");
      return;
    }
    let url = null;
    exportarPdf(idItinerario, token)
      .then((blob) => {
        url = URL.createObjectURL(blob);
        setPdf({ blob, url });
      })
      .catch((e) => {
        if (e.codigo === "1.a") {
          setPremium(e.mensaje);
          return;
        }
        onCerrar();
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else avisar("Exportar PDF", e.mensaje);
      });
    return () => {
      if (url) URL.revokeObjectURL(url);
      setPdf(null);
      setPremium(null);
    };
  }, [visible, idItinerario]);

  function descargar() {
    const enlace = document.createElement("a");
    enlace.href = pdf.url;
    enlace.download = nombre;
    document.body.appendChild(enlace);
    enlace.click();
    enlace.remove();
    avisarExito("PDF descargado", nombre);
  }

  async function compartir() {
    const archivo = new File([pdf.blob], nombre, { type: "application/pdf" });
    if (navigator.canShare && navigator.canShare({ files: [archivo] })) {
      try {
        await navigator.share({ files: [archivo], title: `Itinerario ${titulo}` });
      } catch {
        return;
      }
      return;
    }
    avisar("Compartir", "Este navegador no permite compartir archivos. Descargalo y compartilo desde tu dispositivo.");
  }

  function otroCasoDeUso(caso) {
    avisarInfo(caso, "Es otro caso de uso y todavía no está programado.");
  }

  return (
    <>
      <HojaInferior visible={visible && !!premium} onCerrar={onCerrar}>
        <View style={estilos.filaEntre}>
          <Text style={estilos.tituloHoja}>Exportar a PDF</Text>
          <View style={estilos.corona}>
            <MaterialCommunityIcons name="crown-outline" size={20} color={tono("#8a5a22")} />
          </View>
        </View>
        <Text style={estilos.textoHoja}>{premium}. Con Premium tenés tu itinerario sin conexión o impreso.</Text>
        <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { marginTop: 18 }]} onPress={() => otroCasoDeUso("La prueba gratuita")}>
          <MaterialCommunityIcons name="crown-outline" size={18} color={colores.sobreBordo} />
          <Text style={estilos.textoBotonPrimario}>Probar 7 días gratis</Text>
        </Pressable>
        <Pressable accessibilityRole="button" style={[estilos.botonContorno, { marginTop: 10 }]} onPress={() => otroCasoDeUso("Contratar el Plan Premium")}>
          <Text style={estilos.textoBotonContorno}>Ver planes</Text>
        </Pressable>
      </HojaInferior>

      <Modal visible={visible && !premium} animationType="slide" onRequestClose={onCerrar}>
        <View style={estilos.pantalla}>
          <View style={estilos.encabezado}>
            <Pressable accessibilityRole="button" accessibilityLabel="Cerrar" style={estilos.botonRedondo} onPress={onCerrar}>
              <Feather name="x" size={20} color={colores.texto} />
            </Pressable>
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={estilos.titulo} accessibilityRole="header">Vista previa</Text>
              <Text style={estilos.subtitulo}>{nombre}</Text>
            </View>
          </View>
          <View style={estilos.vista}>
            {pdf
              ? createElement("iframe", { src: pdf.url, title: "Vista previa del PDF", style: { border: 0, width: "100%", height: "100%" } })
              : <ActivityIndicator color={colores.bordo} style={{ marginTop: 80 }} />}
          </View>
          <View style={estilos.pie}>
            <Pressable accessibilityRole="button" style={[estilos.botonContorno, { flex: 1 }]} onPress={compartir} disabled={!pdf}>
              <Text style={estilos.textoBotonContorno}>Compartir</Text>
            </Pressable>
            <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { flex: 1 }, !pdf && { opacity: 0.5 }]} onPress={descargar} disabled={!pdf}>
              <Feather name="download" size={18} color={colores.sobreBordo} />
              <Text style={estilos.textoBotonPrimario}>Descargar</Text>
            </Pressable>
          </View>
        </View>
      </Modal>
    </>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo, width: "100%", maxWidth: 900, alignSelf: "center" },
  encabezado: { flexDirection: "row", alignItems: "center", paddingHorizontal: 20, paddingTop: 16, paddingBottom: 12 },
  botonRedondo: { width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: colores.borde },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  vista: { flex: 1, marginHorizontal: 20, borderRadius: 14, overflow: "hidden", borderWidth: 1, borderColor: colores.borde, backgroundColor: colores.tarjeta },
  pie: { flexDirection: "row", gap: 10, padding: 20 },
  botonPrimario: { height: 50, borderRadius: 25, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center", flexDirection: "row", gap: 8 },
  textoBotonPrimario: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
  botonContorno: { height: 50, borderRadius: 25, borderWidth: 1.5, borderColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoBotonContorno: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.bordo },
  filaEntre: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  tituloHoja: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto, marginBottom: 12 },
  textoHoja: { fontFamily: fuentes.normal, fontSize: 15, lineHeight: 22, color: colores.textoSuave },
  corona: { width: 40, height: 40, borderRadius: 20, backgroundColor: tono("#f1dfb9"), alignItems: "center", justifyContent: "center" },
});