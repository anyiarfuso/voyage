import { useEffect, useState } from "react";
import { ActivityIndicator, Linking, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { cuentasDelViaje, marcarPago } from "../api";
import { avisar, avisarExito } from "../avisar";
import { pesos } from "./GastosGrupo";
import { iniciales } from "./Perfil";
import { colores, fuentes, tono } from "../tema";

function primerNombre(nombre) {
  return (nombre || "").split(" ")[0];
}

export default function CuentasViaje({ token, idGrupo, onVolver, onSesionVencida }) {
  const [cuentas, setCuentas] = useState(null);
  const [error, setError] = useState(null);
  const [marcando, setMarcando] = useState(null);

  useEffect(() => {
    cuentasDelViaje(idGrupo, token)
      .then(setCuentas)
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e.mensaje)));
  }, []);

  async function marcar(pago) {
    setMarcando(pago.id_liquidacion);
    try {
      setCuentas(await marcarPago(idGrupo, pago.id_liquidacion, token));
      avisarExito("Pago registrado", `${primerNombre(pago.deudor)} te pagó ${pesos(pago.monto)}`);
    } catch (e) {
      if (e.codigo === "sesion") {
        onSesionVencida(e.mensaje);
        return;
      }
      avisar("Marcar pago", e.mensaje);
    }
    setMarcando(null);
  }

  function recordar() {
    const lineas = cuentas.pagos
      .filter((p) => p.estado === "Pendiente")
      .map((p) => `- ${primerNombre(p.deudor)} le debe ${pesos(p.monto)} a ${primerNombre(p.acreedor)}`);
    const mensaje = [`Cuentas de "${cuentas.nombre_grupo}" en Voyage:`, ...lineas].join("\n");
    Linking.openURL(`https://wa.me/?text=${encodeURIComponent(mensaje)}`);
  }

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido}>
        <View style={estilos.encabezado}>
          <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
            <Feather name="chevron-left" size={22} color={colores.texto} />
          </Pressable>
          <View style={{ flex: 1 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Cuentas del viaje</Text>
            {cuentas && <Text style={estilos.subtitulo}>{cuentas.nombre_grupo}</Text>}
          </View>
        </View>

        {!cuentas && !error && <ActivityIndicator style={{ margin: 32 }} color={colores.bordo} />}
        {!!error && (
          <View style={estilos.error}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={estilos.textoError}>{error}</Text>
          </View>
        )}

        {cuentas && (
          <>
            {cuentas.a_mano && (
              <View style={estilos.aMano}>
                <Feather name="check-circle" size={20} color={tono("#3f6646")} />
                <Text style={estilos.textoAMano}>{cuentas.mensaje}</Text>
              </View>
            )}

            <Text style={estilos.tituloSeccion}>Balance de cada uno</Text>
            <View style={estilos.tarjeta}>
              {cuentas.integrantes.map((i, indice) => {
                const balance = Number(i.balance);
                return (
                  <View key={i.id_usuario} style={[estilos.fila, indice > 0 && estilos.separador]}>
                    <View style={[estilos.avatar, i.es_vos && estilos.avatarVos]}>
                      <Text style={[estilos.textoAvatar, i.es_vos && { color: colores.sobreBordo }]}>{iniciales(i.nombre_completo)}</Text>
                    </View>
                    <View style={{ flex: 1 }}>
                      <Text style={estilos.nombre}>{primerNombre(i.nombre_completo)}{i.es_vos ? " (vos)" : ""}</Text>
                      <Text style={estilos.detalle}>Pagó {pesos(i.total_pagado)}</Text>
                    </View>
                    <Text style={[estilos.balance, balance < 0 && { color: colores.error }, balance === 0 && { color: colores.textoSuave }]}>
                      {balance > 0 ? "+ " : balance < 0 ? "– " : ""}{pesos(balance)}
                    </Text>
                  </View>
                );
              })}
            </View>

            {cuentas.pagos.length > 0 && (
              <>
                <View style={estilos.filaEntre}>
                  <Text style={estilos.tituloSeccion}>Para quedar a mano</Text>
                  <Text style={estilos.cantidad}>
                    {cuentas.pagos.length} {cuentas.pagos.length === 1 ? "pago" : "pagos"}
                  </Text>
                </View>
                {cuentas.pagos.map((p) => (
                  <View key={p.id_liquidacion} style={estilos.pago}>
                    <View style={estilos.pareja}>
                      <View style={estilos.avatarChico}><Text style={estilos.textoAvatarChico}>{iniciales(p.deudor)}</Text></View>
                      <View style={[estilos.avatarChico, estilos.solapado]}><Text style={[estilos.textoAvatarChico, { color: colores.sobreBordo }]}>{iniciales(p.acreedor)}</Text></View>
                    </View>
                    <View style={{ flex: 1 }}>
                      <Text style={estilos.textoPago}>{primerNombre(p.deudor)} le debe a {primerNombre(p.acreedor)}</Text>
                      <Text style={estilos.montoPago}>{pesos(p.monto)}</Text>
                    </View>
                    {p.estado === "Pagado" ? (
                      <View style={estilos.pagado}>
                        <Feather name="check" size={14} color={tono("#3f6646")} />
                        <Text style={estilos.textoPagado}>Pagado</Text>
                      </View>
                    ) : p.puedo_marcar ? (
                      <Pressable accessibilityRole="button" style={estilos.botonMarcar} onPress={() => marcar(p)} disabled={marcando !== null}>
                        {marcando === p.id_liquidacion
                          ? <ActivityIndicator size="small" color={colores.sobreBordo} />
                          : <Text style={estilos.textoMarcar}>Marcar pago</Text>}
                      </Pressable>
                    ) : (
                      <Text style={estilos.pendiente}>Pendiente</Text>
                    )}
                  </View>
                ))}
              </>
            )}
          </>
        )}
      </ScrollView>

      {cuentas && cuentas.pendientes > 0 && (
        <View style={estilos.pie}>
          <Pressable accessibilityRole="button" style={estilos.botonWhatsApp} onPress={recordar}>
            <Feather name="message-circle" size={18} color={colores.bordo} />
            <Text style={estilos.textoWhatsApp}>Recordarles por WhatsApp</Text>
          </Pressable>
        </View>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { paddingHorizontal: 24, paddingTop: 20, paddingBottom: 24 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 20 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave },
  aMano: { flexDirection: "row", alignItems: "center", gap: 10, padding: 14, borderRadius: 14, backgroundColor: tono("#dce8d3"), marginBottom: 18 },
  textoAMano: { fontFamily: fuentes.negrita, fontSize: 14.5, color: tono("#3f6646") },
  tituloSeccion: { fontFamily: fuentes.titulo, fontSize: 17, color: colores.texto, marginBottom: 10 },
  tarjeta: { backgroundColor: colores.tarjeta, borderRadius: 18, borderWidth: 1, borderColor: colores.borde, paddingHorizontal: 14, marginBottom: 24 },
  fila: { flexDirection: "row", alignItems: "center", gap: 12, paddingVertical: 12 },
  separador: { borderTopWidth: 1, borderTopColor: colores.borde },
  avatar: { width: 38, height: 38, borderRadius: 19, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  avatarVos: { backgroundColor: colores.bordo },
  textoAvatar: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo },
  nombre: { fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 2 },
  balance: { fontFamily: fuentes.negrita, fontSize: 15, color: tono("#3f6646") },
  filaEntre: { flexDirection: "row", alignItems: "baseline", justifyContent: "space-between" },
  cantidad: { fontFamily: fuentes.normal, fontSize: 12.5, color: colores.textoSuave },
  pago: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 14, marginBottom: 8, borderRadius: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  pareja: { flexDirection: "row", width: 52 },
  avatarChico: {
    width: 30, height: 30, borderRadius: 15, backgroundColor: colores.segmento, borderWidth: 2, borderColor: colores.tarjeta,
    alignItems: "center", justifyContent: "center",
  },
  solapado: { marginLeft: -8, backgroundColor: colores.bordo },
  textoAvatarChico: { fontFamily: fuentes.negrita, fontSize: 10.5, color: colores.bordo },
  textoPago: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  montoPago: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.texto, marginTop: 2 },
  botonMarcar: { height: 34, minWidth: 104, paddingHorizontal: 12, borderRadius: 17, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center" },
  textoMarcar: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.sobreBordo },
  pagado: { flexDirection: "row", alignItems: "center", gap: 4, paddingHorizontal: 10, paddingVertical: 6, borderRadius: 14, backgroundColor: tono("#dce8d3") },
  textoPagado: { fontFamily: fuentes.negrita, fontSize: 12.5, color: tono("#3f6646") },
  pendiente: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.textoSuave },
  error: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderRadius: 14, backgroundColor: tono("#f5d9cf") },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  pie: { paddingHorizontal: 24, paddingTop: 14, paddingBottom: 28, borderTopWidth: 1, borderTopColor: colores.borde },
  botonWhatsApp: {
    flexDirection: "row", gap: 8, height: 52, borderRadius: 26, borderWidth: 1.5, borderColor: colores.bordo,
    alignItems: "center", justifyContent: "center",
  },
  textoWhatsApp: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.bordo },
});