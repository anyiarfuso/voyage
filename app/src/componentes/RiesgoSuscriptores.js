import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { riesgoSuscriptores } from "../api";
import { colores, fuentes } from "../tema";
import AyudaPantalla from "./AyudaPantalla";

const MOSTAZA = colores.mostaza;
const VERDE = colores.verde;
const COLOR_NIVEL = { Alto: colores.bordo, Medio: MOSTAZA, Bajo: VERDE };

function textoVence(dias) {
  if (dias === 0) return "vence hoy";
  return dias === 1 ? "vence mañana" : `vence en ${dias} días`;
}

function Cifra({ valor, texto, color }) {
  return (
    <View style={estilos.cifra}>
      <View style={estilos.filaCifra}>
        <View style={[estilos.punto, { backgroundColor: color }]} />
        <Text style={estilos.textoCifra}>{texto}</Text>
      </View>
      <Text style={estilos.valorCifra}>{valor}</Text>
    </View>
  );
}

export default function RiesgoSuscriptores({ token, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState("");
  const [verCanceladas, setVerCanceladas] = useState(false);

  useEffect(() => {
    riesgoSuscriptores(token)
      .then(setDatos)
      .catch((e) => {
        if (e.codigo === "sesion") onSesionVencida(e.mensaje);
        else setError(e.mensaje);
      });
  }, []);

  return (
    <View style={estilos.tarjeta}>
      <View style={estilos.cabecera}>
        <View style={{ flexShrink: 1 }}>
          <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
            <Text style={estilos.titulo} accessibilityRole="header">Suscriptores en riesgo</Text>
            <AyudaPantalla tema="riesgo" />
          </View>
          <Text style={estilos.detalle}>Probabilidad de que un suscriptor Premium no renueve, según cómo usa Voyage</Text>
        </View>
        <View style={estilos.insignia}>
          <Feather name="cpu" size={12} color={colores.bordo} />
          <Text style={estilos.textoInsignia}>Machine learning</Text>
        </View>
      </View>

      {!datos && !error && <ActivityIndicator color={colores.bordo} style={{ marginVertical: 24 }} />}
      {!!error && <Text style={[estilos.detalle, { marginTop: 14 }]}>{error}</Text>}

      {!!datos && !datos.listo && (
        <View style={estilos.aviso}>
          <Feather name="database" size={16} color={colores.textoSuave} />
          <Text style={[estilos.detalle, { flex: 1, marginTop: 0 }]}>
            Para entrenar el modelo hacen falta al menos {datos.minimo} suscripciones vencidas, con casos que renovaron y casos que no (hay {datos.entrenadas}).
          </Text>
        </View>
      )}

      {!!datos && (
        <View style={estilos.cifras}>
          {datos.listo && <Cifra valor={datos.resumen.alto} texto="Riesgo alto" color={colores.bordo} />}
          {datos.listo && <Cifra valor={datos.resumen.medio} texto="Riesgo medio" color={MOSTAZA} />}
          {datos.listo && <Cifra valor={datos.resumen.bajo} texto="Riesgo bajo" color={VERDE} />}
          <Pressable accessibilityRole="button" style={estilos.cifra} disabled={!datos.canceladas.length} onPress={() => setVerCanceladas(!verCanceladas)}>
            <View style={estilos.filaCifra}>
              <Feather name="x-circle" size={12} color={colores.textoSuave} />
              <Text style={estilos.textoCifra}>Ya cancelaron</Text>
              {!!datos.canceladas.length && <Feather name={verCanceladas ? "chevron-up" : "chevron-down"} size={14} color={colores.textoSuave} />}
            </View>
            <Text style={estilos.valorCifra}>{datos.resumen.cancelaron}</Text>
          </Pressable>
        </View>
      )}

      {!!datos && verCanceladas && datos.canceladas.map((c) => (
        <View key={c.nombre} style={estilos.cancelada}>
          <Text style={estilos.nombre}>{c.nombre}</Text>
          <Text style={estilos.detalle}>{c.plan} · {textoVence(c.vence_en)} · canceló la renovación</Text>
        </View>
      ))}

      {!!datos?.listo && (
        <>
          {datos.suscriptores.length ? datos.suscriptores.map((s) => (
            <View key={s.nombre} style={estilos.fila}>
              <View style={{ flex: 1 }}>
                <Text style={estilos.nombre}>{s.nombre}</Text>
                <Text style={estilos.detalle}>{s.plan} · {textoVence(s.vence_en)}</Text>
                {!!s.motivos.length && (
                  <View style={estilos.motivos}>
                    {s.motivos.map((m) => (
                      <View key={m} style={estilos.motivo}><Text style={estilos.textoMotivo}>{m}</Text></View>
                    ))}
                  </View>
                )}
              </View>
              <View style={estilos.columnaRiesgo}>
                <Text style={[estilos.porcentaje, { color: COLOR_NIVEL[s.nivel] }]}>{s.probabilidad}%</Text>
                <View style={estilos.pista}>
                  <View style={[estilos.relleno, { width: `${s.probabilidad}%`, backgroundColor: COLOR_NIVEL[s.nivel] }]} />
                </View>
                <Text style={estilos.textoNivel}>Riesgo {s.nivel.toLowerCase()}</Text>
              </View>
            </View>
          )) : (
            <Text style={[estilos.detalle, { marginTop: 14 }]}>Ningún suscriptor activo tiene riesgo medio o alto. ¡Bien!</Text>
          )}

          <View style={estilos.modelo}>
            <Text style={estilos.subtitulo}>Lo que más influye</Text>
            <View style={estilos.motivos}>
              {datos.factores.map((f) => (
                <View key={f.factor} style={estilos.factor}>
                  <Feather name={f.efecto === "Aumenta el riesgo" ? "arrow-up-right" : "arrow-down-right"} size={12}
                    color={f.efecto === "Aumenta el riesgo" ? colores.bordo : VERDE} />
                  <Text style={estilos.textoMotivo}>{f.factor}</Text>
                </View>
              ))}
            </View>
            <Text style={estilos.nota}>
              Regresión logística entrenada con {datos.entrenadas} suscripciones vencidas
              {datos.precision !== null ? ` · acierta el ${datos.precision}% de los casos (validación cruzada)` : ""}
              {` · históricamente no renueva el ${datos.tasa_abandono}%`}
            </Text>
          </View>
        </>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  tarjeta: { padding: 20, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginBottom: 14 },
  cabecera: { flexDirection: "row", justifyContent: "space-between", alignItems: "flex-start", gap: 12 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  subtitulo: { fontFamily: fuentes.negrita, fontSize: 13.5, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 4 },
  insignia: { flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  textoInsignia: { fontFamily: fuentes.negrita, fontSize: 11.5, color: colores.bordo },
  aviso: { flexDirection: "row", alignItems: "center", gap: 10, padding: 14, borderRadius: 12, backgroundColor: colores.fondo, marginTop: 14 },
  cifras: { flexDirection: "row", flexWrap: "wrap", gap: 10, marginTop: 16 },
  cifra: { flexGrow: 1, flexBasis: 140, padding: 14, borderRadius: 12, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  filaCifra: { flexDirection: "row", alignItems: "center", gap: 6 },
  punto: { width: 9, height: 9, borderRadius: 5 },
  textoCifra: { flex: 1, fontFamily: fuentes.negrita, fontSize: 12.5, color: colores.textoSuave },
  valorCifra: { fontFamily: fuentes.titulo, fontSize: 26, color: colores.texto, marginTop: 6 },
  cancelada: { paddingVertical: 10, paddingHorizontal: 14, marginTop: 8, borderRadius: 12, backgroundColor: colores.fondo, borderLeftWidth: 3, borderLeftColor: colores.textoClaro },
  fila: { flexDirection: "row", alignItems: "center", gap: 16, paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: colores.borde },
  nombre: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  motivos: { flexDirection: "row", flexWrap: "wrap", gap: 6, marginTop: 8 },
  motivo: { paddingHorizontal: 8, paddingVertical: 3, borderRadius: 10, backgroundColor: colores.segmento },
  factor: { flexDirection: "row", alignItems: "center", gap: 4, paddingHorizontal: 8, paddingVertical: 3, borderRadius: 10, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  textoMotivo: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.texto },
  columnaRiesgo: { width: 110, alignItems: "flex-end" },
  porcentaje: { fontFamily: fuentes.titulo, fontSize: 24 },
  pista: { width: "100%", height: 6, borderRadius: 3, backgroundColor: colores.segmento, marginTop: 4, overflow: "hidden" },
  relleno: { height: 6, borderRadius: 3 },
  textoNivel: { fontFamily: fuentes.normal, fontSize: 11.5, color: colores.textoSuave, marginTop: 4 },
  modelo: { marginTop: 16, padding: 14, borderRadius: 12, backgroundColor: colores.fondo },
  nota: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginTop: 10 },
});