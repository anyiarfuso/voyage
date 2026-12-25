import { useState } from "react";
import { Platform, Pressable, ScrollView, Share, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { iniciales } from "./Perfil";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes } from "../tema";

const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];

function aFecha(iso) {
  const [anio, mes, dia] = iso.split("-").map(Number);
  return new Date(anio, mes - 1, dia);
}

function cantidadDeDias(inicio, fin) {
  return Math.round((aFecha(fin) - aFecha(inicio)) / (24 * 60 * 60 * 1000)) + 1;
}

function fechaLarga(iso) {
  const fecha = aFecha(iso);
  return `${fecha.getDate()} de ${MESES[fecha.getMonth()]}`;
}

export default function InvitarPersonas({ grupo, onVolver, textoVolver, onGastos, onGenerar }) {
  const [presupuesto, setPresupuesto] = useState("Medio");
  const dias = cantidadDeDias(grupo.fecha_inicio, grupo.fecha_fin);
  const detalle = [grupo.descripcion, `${grupo.nombre_ciudad}`, `${dias} ${dias === 1 ? "día" : "días"}`].filter(Boolean).join(" · ");

  async function copiar() {
    try {
      if (Platform.OS === "web" && navigator.clipboard) {
        await navigator.clipboard.writeText(grupo.codigo_invitacion);
        avisarExito("Código copiado", grupo.codigo_invitacion);
      } else {
        await Share.share({ message: grupo.codigo_invitacion });
      }
    } catch {
      avisar("Copiar", "No se pudo copiar el código");
    }
  }

  async function compartir() {
    try {
      if (Platform.OS === "web" && !navigator.share) {
        await navigator.clipboard.writeText(grupo.mensaje_invitacion);
        avisarExito("Mensaje copiado", "Este navegador no permite compartir: pegalo donde quieras.");
        return;
      }
      await Share.share({ message: grupo.mensaje_invitacion, title: grupo.nombre_grupo });
    } catch {
      return;
    }
  }

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido}>
        <View style={estilos.encabezado}>
          <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
            <Feather name="chevron-left" size={22} color={colores.texto} />
          </Pressable>
          <View>
            <Text style={estilos.titulo} accessibilityRole="header">Invitar personas</Text>
            <Text style={estilos.subtitulo}>{grupo.nombre_grupo}</Text>
          </View>
        </View>

        <View style={estilos.tarjetaGrupo}>
          <Feather name="map" size={22} color={colores.sobreBordo} />
          <Text style={estilos.nombreGrupo}>{grupo.nombre_grupo}</Text>
          <Text style={estilos.detalleGrupo}>{detalle}</Text>
        </View>

        <View style={estilos.tarjetaCodigo}>
          <Text style={estilos.etiquetaCodigo}>Código de invitación</Text>
          <Text style={estilos.codigo} selectable>{grupo.codigo_invitacion}</Text>
          <View style={estilos.chips}>
            <Pressable accessibilityRole="button" style={estilos.chip} onPress={copiar}>
              <Feather name="copy" size={15} color={colores.bordo} />
              <Text style={estilos.textoChip}>Copiar</Text>
            </Pressable>
            <Pressable accessibilityRole="button" style={estilos.chip} onPress={compartir}>
              <Feather name="share-2" size={15} color={colores.bordo} />
              <Text style={estilos.textoChip}>Compartir</Text>
            </Pressable>
          </View>
        </View>

        {!!onGenerar && (
          <View style={estilos.tarjetaItinerario}>
            <Text style={estilos.tituloSeccion}>Itinerario del viaje</Text>
            {grupo.soy_creador ? (
              <>
                <Text style={estilos.textoItinerario}>Todavía no tiene itinerario. Elegí el presupuesto y la IA lo arma con tus preferencias.</Text>
                <View style={estilos.chips}>
                  {["Bajo", "Medio", "Alto"].map((opcion) => (
                    <Pressable accessibilityRole="button" key={opcion} style={[estilos.chip, presupuesto === opcion && estilos.chipActivo]} onPress={() => setPresupuesto(opcion)}>
                      <Text style={[estilos.textoChip, presupuesto === opcion && { color: colores.sobreBordo }]}>{opcion}</Text>
                    </Pressable>
                  ))}
                </View>
                <Pressable accessibilityRole="button" style={[estilos.botonPrimario, { marginTop: 14 }]} onPress={() => onGenerar(presupuesto)}>
                  <Text style={estilos.textoBotonPrimario}>Generar itinerario</Text>
                </Pressable>
              </>
            ) : (
              <Text style={estilos.textoItinerario}>Todavía no tiene itinerario. Lo genera quien creó el viaje.</Text>
            )}
          </View>
        )}
        <View style={estilos.filaEntre}>
          <Text style={estilos.tituloSeccion}>Integrantes</Text>
          <Text style={estilos.cantidad}>
            {grupo.integrantes.length} {grupo.integrantes.length === 1 ? "integrante" : "integrantes"}
          </Text>
        </View>
        {grupo.integrantes.map((integrante) => (
          <View key={integrante.nombre_completo} style={estilos.integrante}>
            <View style={estilos.avatar}>
              <Text style={estilos.textoAvatar}>{iniciales(integrante.nombre_completo)}</Text>
            </View>
            <View style={{ flex: 1 }}>
              <Text style={estilos.nombreIntegrante}>{integrante.nombre_completo}</Text>
              {integrante.es_creador && <Text style={estilos.rol}>Creó el viaje</Text>}
            </View>
          </View>
        ))}
        {!!onGastos && (
          <Pressable accessibilityRole="button" style={estilos.gastos} onPress={onGastos}>
            <Feather name="dollar-sign" size={18} color={colores.bordo} />
            <Text style={estilos.textoGastos}>Gastos del grupo</Text>
            <Feather name="chevron-right" size={20} color={colores.textoSuave} />
          </Pressable>
        )}
        <View style={estilos.aviso}>
          <Feather name="info" size={16} color={colores.textoSuave} />
          <Text style={estilos.textoAviso}>
            El código vale hasta el {fechaLarga(grupo.vigente_hasta)}, fin del viaje. Sin límite de integrantes.
          </Text>
        </View>
      </ScrollView>

      <View style={estilos.pie}>
        <Pressable accessibilityRole="button" style={estilos.botonPrimario} onPress={onVolver}>
          <Text style={estilos.textoBotonPrimario}>{textoVolver || "Volver al viaje"}</Text>
        </Pressable>
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  gastos: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 14, marginBottom: 14, borderRadius: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  textoGastos: { flex: 1, fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  contenido: { paddingHorizontal: 24, paddingTop: 12, paddingBottom: 24 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 22 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  tarjetaGrupo: { height: 120, borderRadius: 20, padding: 18, justifyContent: "flex-end", backgroundColor: colores.bordo, marginBottom: 16 },
  nombreGrupo: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.sobreBordo, marginTop: 8 },
  detalleGrupo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.sobreBordo, opacity: 0.85, marginTop: 2 },
  tarjetaCodigo: {
    alignItems: "center", padding: 18, borderRadius: 20, marginBottom: 22,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  etiquetaCodigo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  codigo: { fontFamily: fuentes.titulo, fontSize: 28, letterSpacing: 2, color: colores.texto, marginVertical: 12 },
  chips: { flexDirection: "row", gap: 10, alignSelf: "stretch" },
  chip: {
    flex: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, height: 34,
    borderRadius: 17, borderWidth: 1, borderColor: colores.bordo,
  },
  textoChip: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.bordo },
  chipActivo: { backgroundColor: colores.bordo },
  tarjetaItinerario: { padding: 18, borderRadius: 20, marginBottom: 22, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  textoItinerario: { fontFamily: fuentes.normal, fontSize: 13, lineHeight: 19, color: colores.textoSuave, marginTop: 4, marginBottom: 12 },
  filaEntre: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: 10 },
  tituloSeccion: { fontFamily: fuentes.titulo, fontSize: 18, color: colores.texto },
  cantidad: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  integrante: { flexDirection: "row", alignItems: "center", gap: 14, paddingVertical: 8 },
  avatar: { width: 40, height: 40, borderRadius: 20, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  textoAvatar: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
  nombreIntegrante: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  rol: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave, marginTop: 2 },
  aviso: {
    flexDirection: "row", gap: 10, marginTop: 18, padding: 14, borderRadius: 14,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  textoAviso: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, lineHeight: 19, color: colores.textoSuave },
  pie: { paddingHorizontal: 24, paddingBottom: 28, paddingTop: 8 },
  botonPrimario: { height: 50, borderRadius: 25, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoBotonPrimario: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
});