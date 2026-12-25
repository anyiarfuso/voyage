import { useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { colores, fuentes } from "../tema";

const PREGUNTAS = [
  {
    pregunta: "¿Cómo arma la IA mi itinerario?",
    respuesta: "Busca lugares que coinciden con tus preferencias y los ordena por día para que camines y gastes menos. Después podés mover o eliminar actividades.",
  },
  {
    pregunta: "¿Cómo invito gente a mi viaje?",
    respuesta: "Con el Plan Premium podés crear un viaje grupal e invitar a otras personas con un código de invitación. Las personas invitadas pueden unirse con el Plan Básico.",
  },
  {
    pregunta: "¿Cómo uso un cupón?",
    respuesta: "Elegí una promoción vigente de un comercio aliado y pedí el código de canje. Decíselo al comercio para que lo valide antes de que venza.",
  },
  {
    pregunta: "¿Qué incluye Voyage Premium?",
    respuesta: "Itinerarios sin límite de días, viajes grupales con votación de actividades y presupuesto compartido, y sin publicidad.",
  },
  {
    pregunta: "¿Cómo cancelo mi suscripción?",
    respuesta: "Desde tu perfil, en \"Gestionar suscripción\". Se cancela la renovación automática y no se realizan nuevos cobros.",
  },
];

export default function Ayuda({ onVolver, onEscribinos }) {
  const [abierta, setAbierta] = useState(0);

  return (
    <ScrollView contentContainerStyle={estilos.contenido}>
      <View style={estilos.encabezado}>
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <Text style={estilos.titulo} accessibilityRole="header">Ayuda</Text>
      </View>

      <Text style={estilos.subtitulo}>Preguntas frecuentes</Text>
      {PREGUNTAS.map((p, i) => {
        const estaAbierta = abierta === i;
        return (
          <Pressable accessibilityRole="button"
            key={p.pregunta}
            style={[estilos.pregunta, estaAbierta && estilos.preguntaAbierta]}
            onPress={() => setAbierta(estaAbierta ? null : i)}
          >
            <View style={estilos.filaPregunta}>
              <Text style={[estilos.textoPregunta, estaAbierta && { fontFamily: fuentes.negrita }]}>{p.pregunta}</Text>
              <Feather name={estaAbierta ? "chevron-down" : "chevron-right"} size={20} color={colores.textoSuave} />
            </View>
            {estaAbierta && <Text style={estilos.respuesta}>{p.respuesta}</Text>}
          </Pressable>
        );
      })}

      <View style={estilos.contacto}>
        <Text style={estilos.tituloContacto}>¿No encontraste tu respuesta?</Text>
        <Text style={estilos.textoContacto}>Te respondemos en menos de 24 horas.</Text>
        <Pressable accessibilityRole="button" style={estilos.botonContacto} onPress={onEscribinos}>
          <Feather name="mail" size={16} color={colores.bordo} />
          <Text style={estilos.textoBotonContacto}>Escribinos</Text>
        </Pressable>
      </View>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 24 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  subtitulo: { fontFamily: fuentes.titulo, fontSize: 18, color: colores.texto, marginBottom: 12 },
  pregunta: {
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde,
    borderRadius: 16, padding: 16, marginBottom: 10,
  },
  preguntaAbierta: { borderColor: colores.bordo },
  filaPregunta: { flexDirection: "row", alignItems: "center", gap: 10 },
  textoPregunta: { flex: 1, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto },
  respuesta: { fontFamily: fuentes.normal, fontSize: 14, lineHeight: 21, color: colores.textoSuave, marginTop: 10 },
  contacto: { backgroundColor: colores.bordo, borderRadius: 18, padding: 18, marginTop: 14 },
  tituloContacto: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.sobreBordo },
  textoContacto: { fontFamily: fuentes.normal, fontSize: 13, color: colores.sobreBordo, opacity: 0.8, marginTop: 4 },
  botonContacto: {
    flexDirection: "row", alignItems: "center", gap: 8, alignSelf: "flex-start",
    backgroundColor: colores.fondo, borderRadius: 20, paddingHorizontal: 18, paddingVertical: 10, marginTop: 14,
  },
  textoBotonContacto: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.bordo },
});