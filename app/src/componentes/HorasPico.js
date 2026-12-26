import { StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import { useTema } from "../apariencia";
import { colores, fuentes, tono } from "../tema";

const ETIQUETAS = ["Mañ", "Med", "Tar", "Noc", "Mad"];

function color(valor, maximo, oscuro) {
  if (!valor) return colores.segmento;
  const intensidad = 0.2 + 0.8 * (valor / maximo);
  return oscuro ? `rgba(226, 213, 181, ${intensidad.toFixed(2)})` : `rgba(92, 26, 27, ${intensidad.toFixed(2)})`;
}

export default function HorasPico({ datos }) {
  const { tema } = useTema();

  const maximo = datos ? Math.max(1, ...datos.matriz.flat()) : 1;

  return (
    <View style={estilos.tarjeta}>
      <View style={estilos.cabecera}>
        <Text style={estilos.titulo} accessibilityRole="header">Horas pico</Text>
        <View style={estilos.insignia}>
          <Feather name="clock" size={12} color={colores.bordo} />
          <Text style={estilos.textoInsignia}>{datos?.total ?? 0} canjes</Text>
        </View>
      </View>

      {datos && (
        <>
          <Text style={estilos.ayuda}>
            {datos.pico
              ? `Tu mejor momento: ${datos.pico.dia.toLowerCase()} a la ${datos.pico.franja.split(" ")[0].toLowerCase()} (${datos.pico.cantidad} canjes)`
              : `Con al menos ${datos.minimo} canjes en el período vas a ver acá tus horarios más fuertes.`}
          </Text>
          <View style={estilos.grilla}>
            <View style={estilos.fila}>
              <Text style={estilos.dia} />
              {ETIQUETAS.map((e) => <Text key={e} style={estilos.encabezado}>{e}</Text>)}
            </View>
            {datos.matriz.map((fila, d) => (
              <View key={datos.dias[d]} style={estilos.fila}>
                <Text style={estilos.dia}>{datos.dias[d].slice(0, 3)}</Text>
                {fila.map((valor, f) => (
                  <View key={f} style={[estilos.celda, { backgroundColor: color(valor, maximo, tema === "oscuro") }]}>
                    {!!valor && <Text style={[estilos.numero, valor / maximo > 0.5 && { color: tono("#fff") }]}>{valor}</Text>}
                  </View>
                ))}
              </View>
            ))}
          </View>
          {!!datos.flojo && (
            <View style={estilos.sugerencia}>
              <Feather name="zap" size={15} color={colores.bordo} />
              <Text style={estilos.textoSugerencia}>
                Los {datos.flojo.dia.toLowerCase()} son tu día más flojo: probá una promo válida solo ese día para atraer más clientes.
              </Text>
            </View>
          )}
        </>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  tarjeta: { padding: 24, borderRadius: 20, backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde },
  cabecera: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 10 },
  titulo: { fontFamily: fuentes.titulo, fontSize: 19, color: colores.texto },
  insignia: { flexDirection: "row", alignItems: "center", gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, backgroundColor: colores.segmento, borderWidth: 1, borderColor: colores.borde },
  textoInsignia: { fontFamily: fuentes.negrita, fontSize: 11.5, color: colores.bordo },
  ayuda: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave, marginTop: 6 },
  grilla: { marginTop: 14, gap: 4 },
  fila: { flexDirection: "row", alignItems: "center", gap: 4 },
  dia: { width: 36, fontFamily: fuentes.negrita, fontSize: 12, color: colores.textoSuave },
  encabezado: { flex: 1, textAlign: "center", fontFamily: fuentes.negrita, fontSize: 11, color: colores.textoSuave },
  celda: { flex: 1, height: 28, borderRadius: 6, alignItems: "center", justifyContent: "center" },
  numero: { fontFamily: fuentes.negrita, fontSize: 11, color: colores.texto },
  sugerencia: { flexDirection: "row", gap: 10, marginTop: 16, padding: 14, borderRadius: 14, backgroundColor: colores.fondo, borderWidth: 1, borderColor: colores.borde },
  textoSugerencia: { flex: 1, fontFamily: fuentes.normal, fontSize: 13.5, color: colores.texto, lineHeight: 19 },
});