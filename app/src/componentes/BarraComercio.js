import { StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { iniciales } from "../pantallas/Perfil";
import { colores, fuentes } from "../tema";

const PASOS = ["Tu local", "Datos y plan", "Revisión"];

export default function BarraComercio({ nombre, paso }) {
  return (
    <View>
      <View style={estilos.barra}>
        <View style={estilos.marca}>
          <Text style={estilos.voyage}>Voyage</Text>
          <Text style={estilos.paraComercios}>para comercios</Text>
        </View>
        <View style={estilos.usuario}>
          <View style={estilos.avatar}>
            <Text style={estilos.textoAvatar}>{iniciales(nombre)}</Text>
          </View>
          <Text style={estilos.nombre}>{(nombre || "").split(" ")[0]}</Text>
        </View>
      </View>

      <View style={estilos.pasos}>
        {PASOS.map((titulo, i) => {
          const numero = i + 1;
          const hecho = numero < paso;
          const actual = numero === paso;
          return (
            <View key={titulo} style={[estilos.filaPaso, i > 0 && { flex: 1 }]}>
              {i > 0 && <View style={[estilos.linea, numero <= paso && estilos.lineaHecha]} />}
              <View style={estilos.paso}>
                <View style={[estilos.circulo, (hecho || actual) && estilos.circuloActivo]}>
                  {hecho ? (
                    <Feather name="check" size={14} color={colores.sobreBordo} />
                  ) : (
                    <Text style={[estilos.numero, actual && estilos.numeroActivo]}>{numero}</Text>
                  )}
                </View>
                <Text style={[estilos.tituloPaso, (hecho || actual) && estilos.tituloPasoActivo]} accessibilityRole="header">{titulo}</Text>
              </View>
            </View>
          );
        })}
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  barra: {
    height: 73, paddingHorizontal: 16, flexDirection: "row", alignItems: "center", justifyContent: "space-between",
    backgroundColor: colores.tarjeta, borderBottomWidth: 1, borderBottomColor: colores.borde,
  },
  marca: { flexDirection: "row", alignItems: "baseline", gap: 14 },
  voyage: { fontFamily: fuentes.titulo, fontSize: 26, color: colores.bordo },
  paraComercios: { fontFamily: fuentes.normal, fontSize: 14, color: colores.textoSuave },
  usuario: { flexDirection: "row", alignItems: "center", gap: 10 },
  avatar: {
    width: 34, height: 34, borderRadius: 17, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoAvatar: { fontFamily: fuentes.negrita, fontSize: 13, color: colores.sobreBordo },
  nombre: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.texto },
  pasos: { flexDirection: "row", alignSelf: "center", width: "100%", maxWidth: 460, marginTop: 30, marginBottom: 32, paddingHorizontal: 16 },
  filaPaso: { flexDirection: "row", alignItems: "flex-start" },
  linea: { flex: 1, height: 2, backgroundColor: colores.borde, marginTop: 15, marginHorizontal: -34 },
  lineaHecha: { backgroundColor: colores.bordo },
  paso: { alignItems: "center", width: 100, gap: 8, zIndex: 1 },
  circulo: {
    width: 32, height: 32, borderRadius: 16, borderWidth: 2, borderColor: colores.borde,
    backgroundColor: colores.fondo, alignItems: "center", justifyContent: "center",
  },
  circuloActivo: { backgroundColor: colores.bordo, borderColor: colores.bordo },
  numero: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.textoSuave },
  numeroActivo: { color: colores.sobreBordo },
  tituloPaso: { fontFamily: fuentes.normal, fontSize: 13, color: colores.textoSuave },
  tituloPasoActivo: { fontFamily: fuentes.negrita, color: colores.texto },
});