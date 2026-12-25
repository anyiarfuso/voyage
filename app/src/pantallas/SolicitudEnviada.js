import { ScrollView, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import BarraComercio from "../componentes/BarraComercio";
import { colores, fuentes } from "../tema";

function hora(fecha) {
  return fecha.toLocaleTimeString("es-AR", { hour: "2-digit", minute: "2-digit", hour12: false });
}

function Etapa({ icono, activa, titulo, detalle, ultima }) {
  return (
    <View style={estilos.etapa}>
      <View style={estilos.columnaIcono}>
        <View style={[estilos.icono, activa && estilos.iconoActivo]}>
          <Feather name={icono} size={16} color={activa ? colores.sobreBordo : colores.textoSuave} />
        </View>
        {!ultima && <View style={estilos.linea} />}
      </View>
      <View style={estilos.textosEtapa}>
        <Text style={[estilos.tituloEtapa, !activa && { color: colores.textoSuave }]} accessibilityRole="header">{titulo}</Text>
        <Text style={estilos.detalleEtapa}>{detalle}</Text>
      </View>
    </View>
  );
}

export default function SolicitudEnviada({ nombre, local, respuesta, enviadaEn, onEntendido }) {
  const aprobado = respuesta.estado_pago === "Aprobado";

  return (
    <ScrollView contentContainerStyle={estilos.pagina}>
      <BarraComercio nombre={nombre} paso={3} />
      <View style={estilos.cuerpo}>
        <View style={[estilos.sello, !aprobado && estilos.selloPendiente]}>
          <Feather name={aprobado ? "check" : "clock"} size={34} color={aprobado ? colores.sobreBordo : colores.bordo} />
        </View>

        <Text style={estilos.titulo} accessibilityRole="header">{aprobado ? "Solicitud enviada" : "Pago pendiente"}</Text>
        <Text style={estilos.texto}>
          {aprobado
            ? `Recibimos tu pago. Un administrador de Vyntex va a revisar los datos de ${local.nombre}.`
            : respuesta.mensaje}
        </Text>

        <View style={estilos.tarjeta}>
          <Etapa
            icono={aprobado ? "check" : "clock"}
            activa={aprobado}
            titulo={aprobado ? "Pago aprobado por Mercado Pago" : "Pago pendiente de acreditación"}
            detalle={aprobado ? `Hoy, ${hora(enviadaEn)}` : "Mercado Pago todavía no lo confirmó"}
          />
          <Etapa icono="user-check" activa={false} titulo="Revisión del administrador" detalle="Suele tardar entre 24 y 48 horas" />
          <Etapa icono="layout" activa={false} titulo="Panel habilitado" detalle="Te avisamos por correo" ultima />
        </View>

        <Pressable accessibilityRole="button" style={estilos.botonPrimario} onPress={onEntendido}>
          <Text style={estilos.textoPrimario}>Entendido</Text>
        </Pressable>
      </View>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  pagina: { flexGrow: 1, backgroundColor: colores.fondo, paddingBottom: 48 },
  cuerpo: { alignItems: "center", paddingHorizontal: 24 },
  sello: {
    width: 76, height: 76, borderRadius: 38, backgroundColor: colores.bordo,
    alignItems: "center", justifyContent: "center", marginBottom: 20,
  },
  selloPendiente: { backgroundColor: colores.tarjeta, borderWidth: 2, borderColor: colores.bordo },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto, marginBottom: 10, textAlign: "center" },
  texto: {
    maxWidth: 380, fontFamily: fuentes.normal, fontSize: 15, lineHeight: 22, color: colores.textoSuave,
    textAlign: "center", marginBottom: 28,
  },
  tarjeta: {
    width: 400, maxWidth: "100%", padding: 24, marginBottom: 28, backgroundColor: colores.tarjeta,
    borderRadius: 20, borderWidth: 1, borderColor: colores.borde,
  },
  etapa: { flexDirection: "row", gap: 14 },
  columnaIcono: { alignItems: "center" },
  icono: {
    width: 32, height: 32, borderRadius: 16, borderWidth: 2, borderColor: colores.borde,
    backgroundColor: colores.fondo, alignItems: "center", justifyContent: "center",
  },
  iconoActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  linea: { width: 2, height: 22, backgroundColor: colores.borde, marginVertical: 4 },
  textosEtapa: { flex: 1, paddingTop: 4, paddingBottom: 14 },
  tituloEtapa: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  detalleEtapa: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 3 },
  botonPrimario: {
    width: 300, maxWidth: "100%", height: 46, borderRadius: 23, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.sobreBordo },
});