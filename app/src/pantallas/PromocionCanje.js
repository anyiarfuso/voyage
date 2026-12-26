import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { detallePromocion, emitirCodigoCanje } from "../api";
import { avisarInfo } from "../avisar";
import { colores, fuentes, tono } from "../tema";

function fechaLarga(iso) {
  const [anio, mes, dia] = iso.split("-");
  return `${dia}/${mes}/${anio}`;
}

function faltaPara(vencimiento) {
  const minutos = Math.max(0, Math.floor((new Date(vencimiento) - new Date()) / 60000));
  return `${Math.floor(minutos / 60)} h ${minutos % 60} min`;
}

export default function PromocionCanje({ token, promocion, enItinerario, onVolver, onSesionVencida, onReportar }) {
  const [detalle, setDetalle] = useState(null);
  const [codigo, setCodigo] = useState(null);
  const [error, setError] = useState(null);
  const [pidiendo, setPidiendo] = useState(false);
  const [, setReloj] = useState(0);

  useEffect(() => {
    detallePromocion(promocion.cuit, promocion.id_promocion, token)
      .then((datos) => {
        setDetalle(datos);
        setCodigo(datos.codigo_pendiente);
      })
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e.mensaje)));
    const intervalo = setInterval(() => setReloj((n) => n + 1), 30000);
    return () => clearInterval(intervalo);
  }, []);

  async function pedirCodigo() {
    setError(null);
    setPidiendo(true);
    try {
      const respuesta = await emitirCodigoCanje(promocion.cuit, promocion.id_promocion, token);
      setCodigo(respuesta);
      if (respuesta.ya_existia) {
        avisarInfo(respuesta.mensaje, "Te mostramos el mismo código.");
      }
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      setError(e.mensaje);
    }
    setPidiendo(false);
  }

  const condiciones = detalle ? [
    detalle.descripcion,
    detalle.compra_minima ? `Compra mínima de $ ${Number(detalle.compra_minima).toLocaleString("es-AR")}.` : null,
    detalle.dias_validos.length ? `Válido los días: ${detalle.dias_validos.join(", ")}.` : null,
  ].filter(Boolean) : [];

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido}>
        <View style={estilos.portada}>
          <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
            <Feather name="chevron-left" size={22} color={colores.texto} />
          </Pressable>
          <Text style={estilos.beneficioGrande}>{detalle ? detalle.beneficio : promocion.beneficio}</Text>
        </View>

        {!detalle && !error && <ActivityIndicator style={{ margin: 32 }} color={colores.bordo} />}

        {detalle && (
          <View style={estilos.cuerpo}>
            <Text style={estilos.etiqueta}>COMERCIO ALIADO</Text>
            <Text style={estilos.titulo} accessibilityRole="header">{detalle.titulo_promo}</Text>
            <Text style={estilos.local}>{[detalle.nombre_local, detalle.direccion].filter(Boolean).join(" · ")}</Text>
            {condiciones.map((c) => <Text key={c} style={estilos.condicion}>{c}</Text>)}

            <View style={estilos.datos}>
              <View style={estilos.dato}>
                <Text style={estilos.etiquetaDato}>Vence</Text>
                <Text style={estilos.valorDato}>{fechaLarga(detalle.fecha_fin)}</Text>
              </View>
              {!!enItinerario && (
                <View style={estilos.dato}>
                  <Text style={estilos.etiquetaDato}>En tu itinerario</Text>
                  <Text style={estilos.valorDato}>{enItinerario}</Text>
                </View>
              )}
            </View>

            {codigo ? (
              <View style={estilos.cupon}>
                <Text style={estilos.etiquetaCupon}>Tu código de descuento</Text>
                <Text style={estilos.codigo} selectable>{codigo.codigo_temporal}</Text>
                <Text style={estilos.ayudaCupon}>Mostralo en caja antes de pagar</Text>
                <View style={estilos.vence}>
                  <Feather name="clock" size={14} color={colores.textoSuave} />
                  <Text style={estilos.textoVence}>Vence en {faltaPara(codigo.vencimiento)}</Text>
                </View>
              </View>
            ) : null}

            {!!error && (
              <View style={estilos.error}>
                <Feather name="alert-triangle" size={18} color={colores.error} />
                <Text style={estilos.textoError}>{error}</Text>
              </View>
            )}

            <Pressable accessibilityRole="button" style={estilos.reportar} onPress={onReportar}>
              <Text style={estilos.textoReportar}>Reportar un problema con esta promoción</Text>
            </Pressable>
          </View>
        )}
      </ScrollView>

      {detalle && (
        <View style={estilos.pie}>
          {codigo ? (
            <Pressable accessibilityRole="button" style={estilos.botonContorno} onPress={onVolver}>
              <Text style={estilos.textoContorno}>Listo</Text>
            </Pressable>
          ) : (
            <Pressable accessibilityRole="button" style={[estilos.botonPrimario, pidiendo && { opacity: 0.7 }]} onPress={pedirCodigo} disabled={pidiendo || !detalle.vigente}>
              {pidiendo ? <ActivityIndicator color={colores.sobreBordo} /> : <Text style={estilos.textoPrimario}>Obtener código</Text>}
            </Pressable>
          )}
        </View>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { paddingBottom: 24 },
  portada: { height: 190, backgroundColor: colores.bordo, padding: 16, justifyContent: "space-between" },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  beneficioGrande: { fontFamily: fuentes.titulo, fontSize: 44, color: colores.sobreBordo, alignSelf: "flex-end" },
  cuerpo: { paddingHorizontal: 24, paddingTop: 20 },
  etiqueta: { fontFamily: fuentes.negrita, fontSize: 11, letterSpacing: 1, color: colores.bordo },
  titulo: { fontFamily: fuentes.titulo, fontSize: 24, color: colores.texto, marginTop: 6 },
  local: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.textoSuave, marginTop: 4, marginBottom: 12 },
  condicion: { fontFamily: fuentes.normal, fontSize: 14, lineHeight: 20, color: colores.texto, marginBottom: 4 },
  datos: { flexDirection: "row", gap: 10, marginTop: 14, marginBottom: 18 },
  dato: { flex: 1, padding: 12, borderRadius: 14, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  etiquetaDato: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  valorDato: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto, marginTop: 4 },
  cupon: {
    alignItems: "center", padding: 22, borderRadius: 20, marginBottom: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1.5, borderStyle: "dashed", borderColor: colores.bordo,
  },
  etiquetaCupon: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  codigo: { fontFamily: fuentes.titulo, fontSize: 34, letterSpacing: 2, color: colores.bordo, marginVertical: 8 },
  ayudaCupon: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto },
  vence: { flexDirection: "row", alignItems: "center", gap: 6, marginTop: 10 },
  textoVence: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave },
  error: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderRadius: 14, backgroundColor: tono("#f5d9cf"), marginBottom: 16 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  reportar: { alignItems: "center", paddingVertical: 8 },
  textoReportar: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.bordo, textDecorationLine: "underline" },
  pie: { paddingHorizontal: 24, paddingTop: 14, paddingBottom: 28, borderTopWidth: 1, borderTopColor: colores.borde },
  botonPrimario: { height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
  botonContorno: { height: 52, borderRadius: 26, borderWidth: 1.5, borderColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoContorno: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.bordo },
});