import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { hacerRespaldo, respaldos } from "../api";
import { avisar, avisarExito } from "../avisar";
import { colores, fuentes } from "../tema";

export default function RespaldoBase({ token, onSesionVencida }) {
  const [datos, setDatos] = useState(null);
  const [guardando, setGuardando] = useState(false);
  const [verificando, setVerificando] = useState(false);

  function fallo(e) {
    if (e.codigo === "sesion") onSesionVencida(e.mensaje);
    else avisar("Respaldo de la base", e.mensaje);
  }

  useEffect(() => {
    respaldos(token).then(setDatos).catch(fallo);
  }, [token]);

  function hacer() {
    setGuardando(true);
    hacerRespaldo(token)
      .then((d) => {
        setDatos(d);
        avisarExito("Respaldo guardado", `${d.tablas} tablas · ${d.filas.toLocaleString("es-AR")} filas`);
      })
      .catch(fallo)
      .finally(() => setGuardando(false));
  }
  function verificar() {
    setVerificando(true);
    respaldos(token)
      .then((d) => {
        setDatos(d);
        if (d.modificados) avisar("Verificación de respaldos", `${d.modificados} respaldo(s) no coinciden con su huella. No los uses para restaurar.`);
        else avisarExito("Respaldos verificados", "Todos coinciden con su huella SHA-256");
      })
      .catch(fallo)
      .finally(() => setVerificando(false));
  }
  const estado = !datos ? null : datos.al_dia ? { texto: "Al día", color: colores.verde } : { texto: datos.ultimo ? "Atrasado" : "Sin respaldos", color: colores.error };

  return (
    <View style={estilos.tarjeta}>
      <View style={estilos.fila}>
        <View style={estilos.icono}>
          <Feather name="database" size={18} color={colores.bordo} />
        </View>
        <View style={{ flex: 1 }}>
          <Text style={estilos.nombre}>Respaldo de la base de datos</Text>
          <Text style={estilos.detalle}>
            {!datos ? " " : datos.ultimo ? `Último: ${datos.ultimo.fecha} (${datos.ultimo.hace}) · ${datos.ultimo.tamanio}` : "Todavía no se guardó ningún respaldo"}
          </Text>
        </View>
        {estado && (
          <View style={[estilos.estado, { borderColor: estado.color }]}>
            <Text style={[estilos.textoEstado, { color: estado.color }]}>{estado.texto}</Text>
          </View>
        )}
      </View>

      {datos && datos.respaldos.length > 0 && (
        <View style={estilos.lista}>
          {datos.respaldos.map((r) => (
            <View key={r.archivo} style={[estilos.chip, r.integridad === "Modificado" && { borderColor: colores.error }]}
              accessibilityLabel={`Respaldo del ${r.fecha}, ${r.tamanio}, ${r.integridad}`}>
              <Feather name={r.integridad === "Íntegro" ? "shield" : r.integridad === "Modificado" ? "alert-triangle" : "help-circle"} size={12}
                color={r.integridad === "Íntegro" ? colores.verde : r.integridad === "Modificado" ? colores.error : colores.textoSuave} />
              <Text style={estilos.textoChip}>{r.fecha.slice(0, 5)} {r.fecha.slice(11)} · {r.tamanio}</Text>
            </View>
          ))}
        </View>
      )}

      <View style={[estilos.fila, { marginTop: 14, flexWrap: "wrap" }]}>
        <Text style={[estilos.detalle, { flex: 1, minWidth: 220, marginTop: 0 }]}>
          Se guarda uno por día de forma automática y se conservan los últimos {datos ? datos.conservados : 7} en {datos ? datos.carpeta : "backend/respaldos"}.
          Cada uno tiene una huella SHA-256 para comprobar que no se modificó ni se dañó.
        </Text>
        <Pressable accessibilityRole="button" style={[estilos.boton, (verificando || !datos?.respaldos.length) && { opacity: 0.6 }]}
          disabled={verificando || !datos?.respaldos.length} onPress={verificar}>
          {verificando ? <ActivityIndicator size="small" color={colores.bordo} /> : <Feather name="shield" size={16} color={colores.bordo} />}
          <Text style={estilos.textoBoton}>Verificar</Text>
        </Pressable>
        <Pressable accessibilityRole="button" style={[estilos.boton, (guardando || !datos) && { opacity: 0.6 }]} disabled={guardando || !datos} onPress={hacer}>
          {guardando ? <ActivityIndicator size="small" color={colores.bordo} /> : <Feather name="save" size={16} color={colores.bordo} />}
          <Text style={estilos.textoBoton}>Hacer respaldo ahora</Text>
        </Pressable>
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  tarjeta: { padding: 18, borderRadius: 16, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, marginTop: 14 },
  fila: { flexDirection: "row", alignItems: "center", gap: 12 },
  icono: { width: 36, height: 36, borderRadius: 10, backgroundColor: colores.segmento, alignItems: "center", justifyContent: "center" },
  nombre: { fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  detalle: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 2 },
  estado: { paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, borderWidth: 1.5 },
  textoEstado: { fontFamily: fuentes.negrita, fontSize: 12 },
  lista: { flexDirection: "row", flexWrap: "wrap", gap: 6, marginTop: 14 },
  chip: { flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 5, borderRadius: 10, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.fondo },  textoChip: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave },
  boton: { flexDirection: "row", alignItems: "center", gap: 8, height: 42, paddingHorizontal: 16, borderRadius: 12, borderWidth: 1.5, borderColor: colores.bordo, backgroundColor: colores.tarjeta },
  textoBoton: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
});