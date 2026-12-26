import { useEffect, useState } from "react";
import { Platform } from "react-native";

import { paletas } from "./tema";

const CLAVE = "voyage-tema";
const OPCIONES = ["claro", "oscuro", "automatico"];
const oyentes = new Set();
let preferencia = "claro";
let tema = "claro";
let consulta = null;

function enWeb() {
  return Platform.OS === "web" && typeof document !== "undefined";
}

function leer() {
  try {
    const valor = window.localStorage.getItem(CLAVE);
    return OPCIONES.includes(valor) ? valor : "claro";
  } catch {
    return "claro";
  }
}

function variables(paleta) {
  return Object.entries(paleta).map(([nombre, valor]) => `--v-${nombre}:${valor};`).join("");
}

function aplicar() {
  tema = preferencia === "automatico" ? (consulta && consulta.matches ? "oscuro" : "claro") : preferencia;
  document.documentElement.dataset.tema = tema;
  oyentes.forEach((avisar) => avisar());
}

export function prepararTema() {
  if (!enWeb()) return;
  if (!document.getElementById("voyage-tema")) {
    const estilo = document.createElement("style");
    estilo.id = "voyage-tema";
    estilo.textContent = `
:root { ${variables(paletas.claro)} color-scheme: light; }
:root[data-tema="oscuro"] { ${variables(paletas.oscuro)} color-scheme: dark; }
html, body { background-color: var(--v-fondo); }
:root[data-tema="oscuro"] .voyage-mapa .leaflet-tile-pane { filter: invert(1) hue-rotate(180deg) brightness(0.85) contrast(0.9) sepia(0.15); }
`;
    document.head.appendChild(estilo);
  }
  if (window.matchMedia) {
    consulta = window.matchMedia("(prefers-color-scheme: dark)");
    consulta.addEventListener?.("change", () => preferencia === "automatico" && aplicar());
  }
  preferencia = leer();
  aplicar();
}

export function cambiarTema(opcion) {
  if (!OPCIONES.includes(opcion) || !enWeb()) return;
  preferencia = opcion;
  try {
    window.localStorage.setItem(CLAVE, opcion);
  } catch {
    preferencia = opcion;
  }
  aplicar();
}

export function paletaActual() {
  return paletas[tema];
}

export function useTema() {
  const [, setVersion] = useState(0);
  useEffect(() => {
    const avisar = () => setVersion((v) => v + 1);
    oyentes.add(avisar);
    return () => oyentes.delete(avisar);
  }, []);
  return { preferencia, tema, cambiar: cambiarTema };
}