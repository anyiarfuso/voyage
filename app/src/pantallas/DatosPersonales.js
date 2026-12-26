import { useEffect, useState } from "react";
import { ActivityIndicator, Image, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import * as ImagePicker from "expo-image-picker";
import { eliminarFoto, modificarDatosPersonales, obtenerDatosPersonales, subirFoto, urlFoto } from "../api";
import { avisar,avisarExito  } from "../avisar";
import { colores, fuentes, tono } from "../tema";
import HojaInferior from "../componentes/HojaInferior";
import { iniciales } from "./Perfil";

function Campo({ etiqueta, icono, valor, onCambiar, ...resto }) {
  return (
    <View style={{ flex: 1 }}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <View style={estilos.campo}>
        {icono && <Feather name={icono} size={18} color={colores.textoSuave} />}
        <TextInput accessibilityLabel={etiqueta} style={estilos.entrada} value={valor} onChangeText={onCambiar} {...resto} />
      </View>
    </View>
  );
}
function OpcionFoto({ icono, texto, onPress, peligro }) {
  const color = peligro ? colores.error : colores.texto;
  return (
    <Pressable accessibilityRole="button" style={estilos.opcionFoto} onPress={onPress}>
      <Feather name={icono} size={18} color={color} />
      <Text style={[estilos.textoOpcionFoto, { color }]}>{texto}</Text>
    </Pressable>
  );
}
export default function DatosPersonales({ token, onVolver, onCambiarContrasenia, onEliminarCuenta }) {
  const [cargado, setCargado] = useState(false);
  const [nombre, setNombre] = useState("");
  const [apellido, setApellido] = useState("");
  const [mail, setMail] = useState("");
  const [dni, setDni] = useState("");
  const [telefono, setTelefono] = useState("");
  const [emergencia, setEmergencia] = useState("");
  const [foto, setFoto] = useState(null);
  const [fotoNueva, setFotoNueva] = useState(null);
  const [quitarFoto, setQuitarFoto] = useState(false);
  const [opcionesFoto, setOpcionesFoto] = useState(false);
  const [viendoFoto, setViendoFoto] = useState(false);
  const [error, setError] = useState(null);
  const [guardando, setGuardando] = useState(false);

  const fotoVisible = fotoNueva ? fotoNueva.uri : quitarFoto ? null : urlFoto(foto);

  function mostrar(datos) {
    const partes = datos.nombre_completo.split(" ");
    setNombre(partes[0]);
    setApellido(partes.slice(1).join(" "));
    setMail(datos.mail);
    setDni(datos.dni || "");
    setTelefono(datos.telefono || "");
        setEmergencia(datos.telefono_emergencia || "");
    setFoto(datos.foto_perfil);
    setFotoNueva(null);
    setQuitarFoto(false);
  }

  async function elegirFoto(desdeCamara) {
    setOpcionesFoto(false);
    const permiso = desdeCamara
      ? await ImagePicker.requestCameraPermissionsAsync()
      : await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permiso.granted) {
      avisar("Foto de perfil", "Necesitamos permiso para acceder a tus fotos.");
      return;
    }
    const opciones = { mediaTypes: ["images"], allowsEditing: true, aspect: [1, 1], quality: 0.7 };
    const resultado = desdeCamara
      ? await ImagePicker.launchCameraAsync(opciones)
      : await ImagePicker.launchImageLibraryAsync(opciones);
    if (!resultado.canceled) {
      setFotoNueva(resultado.assets[0]);
      setQuitarFoto(false);
    }
  }

  function borrarFoto() {
    setOpcionesFoto(false);
    setFotoNueva(null);
    setQuitarFoto(true);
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
      if (fotoNueva) {
        await subirFoto(fotoNueva, token);
      } else if (quitarFoto) {
        await eliminarFoto(token);
      }
      const respuesta = await modificarDatosPersonales({
        nombre_completo: `${nombre.trim()} ${apellido.trim()}`.trim(),
        mail,
        dni,
        telefono,
        telefono_emergencia: emergencia,
      }, token);
      mostrar(respuesta.datos_personales);
      avisarExito(respuesta.mensaje, "");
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
        <Pressable accessibilityRole="button" accessibilityLabel="Volver" style={estilos.botonRedondo} onPress={onVolver}>
          <Feather name="chevron-left" size={22} color={colores.texto} />
        </Pressable>
        <Text style={estilos.titulo} accessibilityRole="header">Datos personales</Text>
      </View>

        <Pressable accessibilityRole="button" style={estilos.avatar} onPress={() => setOpcionesFoto(true)}>
        {fotoVisible ? (
          <Image source={{ uri: fotoVisible }} style={estilos.imagenAvatar} />
        ) : (
          <Text style={estilos.textoAvatar}>{iniciales(`${nombre} ${apellido}`)}</Text>
        )}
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

      <Pressable accessibilityRole="button" style={estilos.opcion} onPress={onCambiarContrasenia}>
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

      <Pressable accessibilityRole="button" style={[estilos.botonPrimario, guardando && { opacity: 0.7 }]} onPress={guardar} disabled={guardando}>
        {guardando ? (
          <ActivityIndicator color={colores.sobreBordo} />
        ) : (
          <Text style={estilos.textoPrimario}>Guardar cambios</Text>
        )}
      </Pressable>

      <Pressable accessibilityRole="button" style={estilos.eliminar} onPress={onEliminarCuenta}>
        <Text style={estilos.textoEliminar}>Eliminar mi cuenta</Text>
      </Pressable>
      <HojaInferior visible={opcionesFoto} onCerrar={() => setOpcionesFoto(false)}>
        <Text style={estilos.tituloHoja}>Foto de perfil</Text>
        {fotoVisible && (
          <OpcionFoto icono="eye" texto="Ver foto actual" onPress={() => { setOpcionesFoto(false); setViendoFoto(true); }} />
        )}
        <OpcionFoto icono="plus" texto="Sacar una foto" onPress={() => elegirFoto(true)} />
        <OpcionFoto icono="copy" texto="Elegir de la galería" onPress={() => elegirFoto(false)} />
        {fotoVisible && <OpcionFoto icono="trash-2" texto="Eliminar foto" peligro onPress={borrarFoto} />}
        <Pressable accessibilityRole="button" style={estilos.cancelar} onPress={() => setOpcionesFoto(false)}>
          <Text style={estilos.textoCancelar}>Cancelar</Text>
        </Pressable>
      </HojaInferior>

      <HojaInferior visible={viendoFoto} onCerrar={() => setViendoFoto(false)}>
        {fotoVisible && <Image source={{ uri: fotoVisible }} style={estilos.fotoGrande} />}
        <Pressable accessibilityRole="button" style={estilos.cancelar} onPress={() => setViendoFoto(false)}>
          <Text style={estilos.textoCancelar}>Cerrar</Text>
        </Pressable>
      </HojaInferior>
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
  imagenAvatar: { width: 88, height: 88, borderRadius: 44 },
  tituloHoja: { fontFamily: fuentes.titulo, fontSize: 20, color: colores.texto, marginBottom: 14 },
  opcionFoto: {
    flexDirection: "row", alignItems: "center", gap: 12, height: 50, paddingHorizontal: 16, marginBottom: 10,
    backgroundColor: colores.tarjeta, borderWidth: 1, borderColor: colores.borde, borderRadius: 14,
  },
  textoOpcionFoto: { fontFamily: fuentes.normal, fontSize: 15 },
  cancelar: { alignItems: "center", marginTop: 8 },
  textoCancelar: { fontFamily: fuentes.negrita, fontSize: 14, color: colores.textoSuave },
  fotoGrande: { width: "100%", aspectRatio: 1, borderRadius: 20, marginBottom: 16 },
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
  error: { backgroundColor: tono("#f5d9cf"), borderRadius: 14, padding: 14, marginBottom: 20, gap: 8 },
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