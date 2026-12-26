import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import AyudaPantalla from "../componentes/AyudaPantalla";
import MarcoAdmin from "../componentes/MarcoAdmin";
import { actividadSospechosa } from "../api";
import { avisar } from "../avisar";
import { useMedidas } from "../medidas";
import { colores, fuentes } from "../tema";

const PERIODOS = [{ clave: "24h", texto: "Últimas 24 h" }, { clave: "7d", texto: "Últimos 7 días" }];
const COLOR = { Alta: colores.error, Media: colores.mostaza };

function Alerta({ a }) {
  const [abierta, setAbierta] = useState(false);
  const color = COLOR[a.gravedad];
  return (
    <View style={[estilos.alerta, { borderLeftColor: color }]}>
      <View style={estilos.fila}>
        <View style={estilos.icono}>
          <Feather name={a.gravedad === "Alta" ? "alert-octagon" : "alert-triangle"} size={17} color={color} />
        </View>
        <View style={{ flex: 1 }}>
          <View style={estilos.filaTitulo}>
            <Text style={estilos.tituloAlerta}>{a.titulo}</Text>
            <View style={[estilos.gravedad, { borderColor: color }]}>
              <Text style={[estilos.textoGravedad, { color }]}>Prioridad {a.gravedad.toLowerCase()}</Text>
            </View>
          </View>
          <Text style={estilos.detalle}>{a.detalle}</Text>
          <Text style={estilos.consejo}>{a.consejo}</Text>
          <View style={estilos.filaPie}>
            <Text style={estilos.cuando}>Última vez: {a.cuando}</Text>
            <Pressable accessibilityRole="button" style={estilos.ver} onPress={() => setAbierta(!abierta)}>
              <Text style={estilos.textoVer}>{abierta ? "Ocultar detalle" : "Ver detalle"}</Text>
              <Feather name={abierta ? "chevron-up" : "chevron-down"} size={14} color={colores.bordo} />
            </Pressable>
          </View>
          {abierta && (
            <View style={estilos.evidencia}>
              {a.evidencia.map((e) => (
                <View key={e} style={estilos.filaEvidencia}>
                  <View style={estilos.vineta} />
                  <Text style={estilos.textoEvidencia}>{e}</Text>
                </View>
              ))}
              {a.mas > 0 && <Text style={estilos.cuando}>y {a.mas} más</Text>}
            </View>
          )}
        </View>
      </View>
    </View>
  );
}

export default function ActividadSospechosa({ token, nombre, pendientes, onIr, onSesionVencida }) {
  const [periodo, setPeriodo] = useState("24h");
  const [datos, setDatos] = useState(null);
  const { celular } = useMedidas();

  useEffect(() => {
    setDatos(null);
    actividadSospechosa(periodo, token)
      .then(setDatos)
      .catch((e) => {
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else avisar("Actividad sospechosa", e.mensaje);
      });
  }, [periodo, token]);

  return (
    <MarcoAdmin nombre={nombre} actual="Actividad sospechosa" pendientes={pendientes} token={token} onSesionVencida={onSesionVencida} onIr={onIr}>
      <View style={[estilos.cabecera, celular && { flexDirection: "column", alignItems: "flex-start", gap: 12 }]}>
        <View style={{ flexShrink: 1 }}>
          <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Actividad sospechosa</Text>
            <AyudaPantalla tema="sospechosas" />
          </View>
          <Text style={estilos.subtitulo}>{datos ? `Revisado el ${datos.revisado} · se revisa sola todos los días` : " "}</Text>
        </View>
        <View style={estilos.selector}>
          {PERIODOS.map((p) => (
            <Pressable key={p.clave} accessibilityRole="button" accessibilityState={{ selected: periodo === p.clave }}
              style={[estilos.opcion, periodo === p.clave && estilos.opcionActiva]} onPress={() => setPeriodo(p.clave)}>
              <Text style={[estilos.textoOpcion, periodo === p.clave && estilos.textoOpcionActiva]}>{p.texto}</Text>
            </Pressable>
          ))}
        </View>
      </View>

      {!datos ? (
        <ActivityIndicator color={colores.bordo} style={{ marginTop: 60 }} />
      ) : (
        <>
          <View style={[estilos.cifras, celular && { flexDirection: "column" }]}>
            {[
              [datos.resumen.total, "Alertas", "bell", colores.textoSuave],
              [datos.resumen.altas, "De prioridad alta", "alert-octagon", colores.error],
              [datos.resumen.medias, "De prioridad media", "alert-triangle", colores.mostaza],
            ].map(([valor, texto, icono, color]) => (
              <View key={texto} style={[estilos.tarjeta, estilos.cifra]}>
                <View style={estilos.filaEntre}>
                  <Text style={estilos.tituloIndicador}>{texto}</Text>
                  <Feather name={icono} size={16} color={color} />
                </View>
                <Text style={estilos.valor}>{valor}</Text>
              </View>
            ))}
          </View>

          {datos.alertas.length === 0 ? (
            <View style={[estilos.tarjeta, estilos.vacio]}>
              <Feather name="shield" size={28} color={colores.verde} />
              <Text style={estilos.tituloVacio}>No se detectó nada raro</Text>
              <Text style={estilos.detalle}>Revisamos cuentas nuevas, canjes, intentos de inicio de sesión y reportes de {datos.ventana}.</Text>
            </View>
          ) : (
            datos.alertas.map((a) => <Alerta key={a.clave} a={a} />)
          )}

          <View style={estilos.nota}>
            <Feather name="info" size={14} color={colores.textoSuave} />
            <Text style={[estilos.detalle, { flex: 1, marginTop: 0 }]}>
              Son señales para revisar, no pruebas: la pantalla no suspende ni bloquea a nadie. Las direcciones IP se muestran incompletas.
            </Text>
          </View>
        </>
      )}
    </MarcoAdmin>
  );
}

const estilos = StyleSheet.create({
  cabecera: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 20, gap: 16, flexWrap: "wrap" },
  titulo: { fontFamily: fuentes.titulo, fontSize: 32, color: colores.texto },
  subtitulo: { fontFamily: fuentes.normal, fontSize: 15, color: colores.textoSuave, marginTop: 4 },
  selector: { flexDirection: "row", gap: 4, padding: 4, borderRadius: 14, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  opcion: { paddingHorizontal: 14, height: 38, borderRadius: 10, alignItems: "center", justifyContent: "center" },
  opcionActiva: { backgroundColor: colores.bordo },
  textoOpcion: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto },
  textoOpcionActiva: { color: colores.sobreBordo },
  cifras: { flexDirection: "row", flexWrap: "wrap", gap: 14 },
  tarjeta: { padding: 20, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 14 },
  cifra: { flexGrow: 1, flexBasis: 200 },
  filaEntre: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 10 },
  tituloIndicador: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.textoSuave },
  valor: { fontFamily: fuentes.titulo, fontSize: 30, color: colores.texto, marginTop: 8 },
  vacio: { alignItems: "center", gap: 8, paddingVertical: 36 },
  tituloVacio: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  alerta: { padding: 18, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderLeftWidth: 5, marginBottom: 12 },
  fila: { flexDirection: "row", gap: 14, alignItems: "flex-start" },
  icono: { width: 34, height: 34, borderRadius: 10, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  filaTitulo: { flexDirection: "row", alignItems: "center", gap: 10, flexWrap: "wrap" },
  tituloAlerta: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  gravedad: { paddingHorizontal: 8, paddingVertical: 2, borderRadius: 10, borderWidth: 1 },
  textoGravedad: { fontFamily: fuentes.negrita, fontSize: 11 },
  detalle: { fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto, marginTop: 6, lineHeight: 19 },
  consejo: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 6, lineHeight: 18 },
  filaPie: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginTop: 10, gap: 10, flexWrap: "wrap" },
  cuando: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  ver: { flexDirection: "row", alignItems: "center", gap: 4 },
  textoVer: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.bordo },
  evidencia: { marginTop: 8, padding: 12, borderRadius: 12, backgroundColor: colores.fondo, gap: 6 },
  filaEvidencia: { flexDirection: "row", alignItems: "center", gap: 8 },
  vineta: { width: 6, height: 6, borderRadius: 3, backgroundColor: colores.textoClaro },
  textoEvidencia: { flex: 1, fontFamily: fuentes.normal, fontSize: 13, color: colores.texto },
  nota: { flexDirection: "row", gap: 8, alignItems: "flex-start", marginTop: 6 },
});