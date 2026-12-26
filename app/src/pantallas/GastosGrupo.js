import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import DetalleGasto from "../componentes/DetalleGasto";
import { resumenGastos } from "../api";
import { iniciales } from "./Perfil";
import { colores, fuentes, tono } from "../tema";

const DIAS = ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"];

export function pesos(valor) {
  return `$ ${Math.abs(Number(valor)).toLocaleString("es-AR", { maximumFractionDigits: 2 })}`;
}

function fechaGasto(iso) {
  const [anio, mes, dia] = iso.split("-").map(Number);
  const fecha = new Date(anio, mes - 1, dia);
  return `${DIAS[fecha.getDay()]} ${dia}/${mes}`;
}

function primerNombre(nombre) {
  return (nombre || "").split(" ")[0];
}

export default function GastosGrupo({ token, idGrupo, onVolver, onAgregar,onCuentas, onSesionVencida }) {
  const [filtro, setFiltro] = useState("Todos");
  const [resumen, setResumen] = useState(null);
  const [error, setError] = useState(null);
  const [elegido, setElegido] = useState(null);
  const [recarga, setRecarga] = useState(0);

  useEffect(() => {
    resumenGastos(idGrupo, filtro, token)
      .then((datos) => { setResumen(datos); setError(null); })
      .catch((e) => (e.codigo === "sesion" ? onSesionVencida(e.mensaje) : setError(e.mensaje)));
  }, [filtro, recarga]);

  const saldo = resumen ? Number(resumen.saldo) : 0;
  const textoSaldo = saldo > 0 ? "te deben" : saldo < 0 ? "debés" : "estás a mano";

  return (
    <View style={estilos.pantalla}>
      <ScrollView contentContainerStyle={estilos.contenido}>
        <View style={estilos.encabezado}>
          <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
            <Feather name="chevron-left" size={22} color={colores.texto} />
          </Pressable>
          <View style={{ flex: 1 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Gastos del grupo</Text>
            {resumen && <Text style={estilos.subtitulo}>{resumen.nombre_grupo}</Text>}
          </View>
        </View>

        {!resumen && !error && <ActivityIndicator style={{ margin: 32 }} color={colores.bordo} />}
        {!!error && (
          <View style={estilos.error}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={estilos.textoError}>{error}</Text>
          </View>
        )}

        {resumen && (
          <>
            <View style={estilos.totales}>
              <View style={estilos.total}>
                <Text style={estilos.etiquetaTotal}>TOTAL GASTADO</Text>
                <Text style={estilos.montoTotal}>{pesos(resumen.total_gastado)}</Text>
                <Text style={estilos.porPersona}>{pesos(resumen.gasto_por_persona)} por persona</Text>
              </View>
              <View style={estilos.saldo}>
                <Text style={estilos.etiquetaSaldo}>Tu saldo</Text>
                <Text style={[estilos.montoSaldo, saldo < 0 && { color: colores.error }]}>
                  {saldo > 0 ? "+ " : saldo < 0 ? "– " : ""}{pesos(saldo)}
                </Text>
                <Text style={estilos.textoSaldo}>{textoSaldo}</Text>
              </View>
            </View>

            <View style={estilos.filaEntre}>
              <Text style={estilos.tituloSeccion}>Últimos gastos</Text>
              <View style={estilos.segmento}>
                {["Todos", "Míos"].map((f) => (
                  <Pressable accessibilityRole="button" key={f} style={[estilos.opcionSegmento, filtro === f && estilos.segmentoActivo]} onPress={() => setFiltro(f)}>
                    <Text style={[estilos.textoSegmento, filtro === f && { color: colores.sobreBordo }]}>{f}</Text>
                  </Pressable>
                ))}
              </View>
            </View>

            {resumen.gastos.length === 0 && (
              <Text style={estilos.vacio}>
                {filtro === "Míos" ? "No participás en ningún gasto todavía." : "Todavía no hay gastos cargados."}
              </Text>
            )}
            {resumen.gastos.map((g) => (
                <Pressable accessibilityRole="button" key={g.id_gasto} style={[estilos.gasto, g.estado === "Anulado" && { opacity: 0.6 }]} onPress={() => setElegido(g.id_gasto)}>
                <View style={estilos.avatar}>
                  <Text style={estilos.textoAvatar}>{iniciales(g.pagador)}</Text>
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={[estilos.descripcion, g.estado === "Anulado" && estilos.tachado]} numberOfLines={1}>{g.descripcion}</Text>
                  <Text style={estilos.detalle}>
                    Pagó {primerNombre(g.pagador)} · {fechaGasto(g.fecha)} · entre {g.cantidad_participantes}
                  </Text>
                </View>
                <View style={{ alignItems: "flex-end" }}>
                  <Text style={[estilos.monto, g.estado === "Anulado" && estilos.tachado]}>{pesos(g.monto)}</Text>
                  <Text style={estilos.categoria}>{g.estado === "Anulado" ? "Anulado" : g.categoria}</Text>
                </View>
              </Pressable>
            ))}

            <Pressable accessibilityRole="button"
              style={estilos.deudas}
              onPress={onCuentas}
            >
              <Feather name="repeat" size={18} color={colores.bordo} />
              <Text style={estilos.textoDeudas}>Ver quién le debe a quién</Text>
              <Feather name="chevron-right" size={20} color={colores.textoSuave} />
            </Pressable>
          </>
        )}
      </ScrollView>
        <DetalleGasto
        idGrupo={idGrupo}
        idGasto={elegido}
        token={token}
        onCerrar={() => setElegido(null)}
        onAnulado={() => { setElegido(null); setRecarga((n) => n + 1); }}
        onSesionVencida={onSesionVencida}
      />
      {resumen && (
        <View style={estilos.pie}>
          <Pressable accessibilityRole="button" style={estilos.botonPrimario} onPress={onAgregar}>
            <Feather name="plus" size={18} color={colores.sobreBordo} />
            <Text style={estilos.textoPrimario}>Agregar gasto</Text>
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
  totales: { flexDirection: "row", gap: 10, marginBottom: 24 },
  total: { flex: 1.3, padding: 16, borderRadius: 18, backgroundColor: colores.bordo },
  etiquetaTotal: { fontFamily: fuentes.negrita, fontSize: 10.5, letterSpacing: 1, color: tono("#d8c3aa") },
  montoTotal: { fontFamily: fuentes.titulo, fontSize: 24, color: colores.sobreBordo, marginTop: 6 },
  porPersona: { fontFamily: fuentes.normal, fontSize: 12, color: tono("#d8c3aa"), marginTop: 4 },
  saldo: { flex: 1, padding: 16, borderRadius: 18, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  etiquetaSaldo: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  montoSaldo: { fontFamily: fuentes.titulo, fontSize: 19, color: tono("#3f6646"), marginTop: 8 },
  textoSaldo: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 4 },
  filaEntre: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 12 },
  tituloSeccion: { fontFamily: fuentes.titulo, fontSize: 17, color: colores.texto },
  segmento: { flexDirection: "row", padding: 3, borderRadius: 16, backgroundColor: colores.segmento },
  opcionSegmento: { paddingHorizontal: 14, paddingVertical: 6, borderRadius: 13 },
  segmentoActivo: { backgroundColor: colores.bordo },
  textoSegmento: { fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.texto },
  vacio: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave, textAlign: "center", paddingVertical: 20 },
  gasto: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 12, marginBottom: 8, borderRadius: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
  },
  avatar: { width: 38, height: 38, borderRadius: 19, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  textoAvatar: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo },
  descripcion: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 2 },
  monto: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  tachado: { textDecorationLine: "line-through", color: colores.textoSuave },
  categoria: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.textoSuave, marginTop: 2 },
  deudas: {
    flexDirection: "row", alignItems: "center", gap: 12, padding: 16, marginTop: 10, borderRadius: 16,
    borderWidth: 1.5, borderColor: colores.bordo,
  },
  textoDeudas: { flex: 1, fontFamily: fuentes.negrita, fontSize: 14.5, color: colores.bordo },
  error: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderRadius: 14, backgroundColor: tono("#f5d9cf") },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  pie: { paddingHorizontal: 24, paddingTop: 14, paddingBottom: 28, borderTopWidth: 1, borderTopColor: colores.borde },
  botonPrimario: {
    flexDirection: "row", gap: 8, height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 15.5, color: colores.sobreBordo },
});