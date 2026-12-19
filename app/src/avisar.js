import { Alert, Platform } from "react-native";




let mostrarAviso = null;

export function registrarAviso(funcion) {
  mostrarAviso = funcion;
}

function mostrar(tipo, titulo, mensaje) {
  if (mostrarAviso) {
    mostrarAviso({ tipo, titulo, mensaje, id: Date.now() });
  } else if (Platform.OS === "web") {
    window.alert(`${titulo}\n\n${mensaje}`);
  } else {
    Alert.alert(titulo, mensaje);
  }
}

export function avisar(titulo, mensaje) {
  mostrar("error", titulo, mensaje);
}

export function avisarExito(titulo, mensaje) {
  mostrar("exito", titulo, mensaje);
}

export function avisarInfo(titulo, mensaje) {
  mostrar("info", titulo, mensaje);
}