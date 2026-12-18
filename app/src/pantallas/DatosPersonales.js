import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";

import { modificarDatosPersonales, obtenerDatosPersonales } from "../api";
import { avisar } from "../avisar";
import { colores, fuentes } from "../tema";
import { iniciales } from "./Perfil";

function Campo({ etiqueta, icono, valor, onCambiar, ...resto }) {
  return (
    <View style={{ flex: 1 }}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <View style={estilos.campo}>
        {icono && <Feather name={icono} size={18} color={colores.textoSuave} />}
        <TextInput style={estilos.entrada} value={valor} onChangeText={onCambiar} {...resto} />
      </View>
    </View>
  );
}

export default function DatosPersonales({ token, onVolver, onCambiarContrasenia }) {
  const [cargado, setCargado] = useState(false);
  const [nombre, setNombre] = useState("");
  const [apellido, setApellido] = useState("");
  const [mail, setMail] = useState("");
  const [dni, setDni] = useState("");
  const [telefono, setTelefono] = useState("");
  const [emergencia, setEmergencia] = useState("");
  const [error, setError] = useState(null);
  const [guardando, setGuardando] = useState(false);

  function mostrar(datos) {
    const partes = datos.nombre_completo.split(" ");
    setNombre(partes[0]);
    setApellido(partes.slice(1).join(" "));
    setMail(datos.mail);
    setDni(datos.dni || "");
    setTelefono(datos.telefono || "");
    setEmergencia(datos.telefono_emergencia || "");
  }

  useEffect(() => {
    obtenerDatosPersonales(token)
      .then((datos) => {
        mostrar(datos);
        setCargado(true);
      })
      .catch((e) => avisar("Datos personales", e.mensaje));
  }, [token]);

  async function guardar() {
    setError(null);
    setGuardando(true);
    try {
      const respuesta = await modificarDatosPersonales({
        nombre_completo: `${nombre.trim()} ${apellido.trim()}`.trim(),
        mail,
        dni,
        telefono,
        telefono_emergencia: emergencia,
      }, token);
      mostrar(respuesta.datos_personales);
      avisar(respuesta.mensaje, "");
    } catch (e) {
      setError(e);
    }
    setGuardando(false);
  }

  if (!cargado) {
    return (
      <View style={{ flex: 1, justifyContent: "center" }}>
        <ActivityIndicator color={colores.bordo} />
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={estilos.contenido} keyboardShouldPersistTaps="handled">
      <View style={estilos.encabezado}>
        <Pressable style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <Text style={estilos.titulo}>Datos personales</Text>
      </View>

      <Pressable
        style={estilos.avatar}
        onPress={() => avisar("Foto de perfil", "Cambiar la foto todavía no está programado.")}
      >
        <Text style={estilos.textoAvatar}>{iniciales(`${nombre} ${apellido}`)}</Text>
        <View style={estilos.mas}>
          <Feather name="plus" size={14} color={colores.sobreBordo} />
        </View>
      </Pressable>

      <View style={estilos.fila}>
        <Campo etiqueta="Nombre" valor={nombre} onCambiar={setNombre} maxLength={50} />
        <Campo etiqueta="Apellido" valor={apellido} onCambiar={setApellido} maxLength={49} />
      </View>
      <Campo
        etiqueta="Correo electrónico"
        icono="mail"
        valor={mail}
        onCambiar={setMail}
        keyboardType="email-address"
        autoCapitalize="none"
        autoCorrect={false}
        maxLength={100}
      />
      <View style={estilos.fila}>
        <Campo etiqueta="DNI" valor={dni} onCambiar={setDni} keyboardType="number-pad" maxLength={15} />
        <Campo etiqueta="Teléfono" valor={telefono} onCambiar={setTelefono} keyboardType="phone-pad" maxLength={30} />
      </View>
      <Campo
        etiqueta="Contacto de emergencia"
        icono="phone"
        valor={emergencia}
        onCambiar={setEmergencia}
        keyboardType="phone-pad"
        maxLength={30}
      />

      <Pressable style={estilos.opcion} onPress={onCambiarContrasenia}>
        <Feather name="lock" size={18} color={colores.bordo} />
        <Text style={estilos.textoOpcion}>Cambiar contraseña</Text>
        <Feather name="chevron-right" size={20} color={colores.textoSuave} />
      </Pressable>

      {error && (
        <View style={estilos.error}>
          <View style={estilos.filaError}>
            <Feather name="alert-triangle" size={18} color={colores.error} />
            <Text style={estilos.textoError}>{error.mensaje}</Text>
          </View>
          {error.opciones && (
            <Text style={estilos.detalleError}>Revisá: {error.opciones.join(", ")}</Text>
          )}
        </View>
      )}

      <Pressable style={[estilos.botonPrimario, guardando && { opacity: 0.7 }]} onPress={guardar} disabled={guardando}>
        {guardando ? (
          <ActivityIndicator color={colores.sobreBordo} />
        ) : (
          <Text style={estilos.textoPrimario}>Guardar cambios</Text>
        )}
      </Pressable>

      <Pressable
        style={estilos.eliminar}
        onPress={() => avisar("Eliminar mi cuenta", "Es otro caso de uso y todavía no está programado.")}
      >
        <Text style={estilos.textoEliminar}>Eliminar mi cuenta</Text>
      </Pressable>
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  contenido: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 20, paddingBottom: 32 },
  encabezado: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 20 },
  botonRedondo: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colores.tarjeta,
    borderWidth: 1, borderColor: colores.borde, alignItems: "center", justifyContent: "center",
  },
  titulo: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto },
  avatar: {
    width: 92, height: 92, borderRadius: 46, backgroundColor: colores.tarjeta, alignSelf: "center",
    borderWidth: 2, borderColor: colores.borde, alignItems: "center", justifyContent: "center", marginBottom: 20,
  },
  textoAvatar: { fontFamily: fuentes.titulo, fontSize: 30, color: colores.texto },
  mas: {
    position: "absolute", right: 0, bottom: 0, width: 28, height: 28, borderRadius: 14,
    backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  fila: { flexDirection: "row", gap: 14 },
  etiqueta: { fontFamily: fuentes.normal, fontSize: 12, color: colores.textoSuave, marginBottom: 6 },
  campo: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14, marginBottom: 14,
  },
  entrada: { flex: 1, minWidth: 0, fontFamily: fuentes.normal, fontSize: 15, color: colores.texto, outlineStyle: "none" },
  opcion: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 54, paddingHorizontal: 16, marginTop: 6, marginBottom: 20,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  textoOpcion: { flex: 1, fontFamily: fuentes.negrita, fontSize: 15, color: colores.texto },
  error: { backgroundColor: "#f5d9cf", borderRadius: 14, padding: 14, marginBottom: 20, gap: 8 },
  filaError: { flexDirection: "row", alignItems: "center", gap: 12 },
  textoError: { flex: 1, fontFamily: fuentes.normal, fontSize: 14, color: colores.error },
  detalleError: { fontFamily: fuentes.normal, fontSize: 13, color: colores.texto, marginLeft: 30 },
  botonPrimario: {
    height: 52, borderRadius: 26, backgroundColor: colores.bordo, alignItems: "center", justifyContent: "center",
  },
  textoPrimario: { fontFamily: fuentes.negrita, fontSize: 16, color: colores.sobreBordo },
  eliminar: { alignItems: "center", marginTop: 18 },
  textoEliminar: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.error },
});