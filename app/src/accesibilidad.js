import { Platform } from "react-native";
import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";

import { colores } from "./tema";

const ESTILO = `
:focus-visible { outline: 3px solid ${colores.bordo} !important; outline-offset: 2px; border-radius: 8px; }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; scroll-behavior: auto !important; }
}
`;

export function prepararAccesibilidad() {
  for (const Icono of [Feather, MaterialCommunityIcons]) {
    Icono.defaultProps = { ...(Icono.defaultProps || {}), "aria-hidden": true, accessible: false, importantForAccessibility: "no" };
  }
  if (Platform.OS !== "web" || typeof document === "undefined") return;
  document.documentElement.lang = "es";
  if (document.getElementById("voyage-accesibilidad")) return;
  const estilo = document.createElement("style");
  estilo.id = "voyage-accesibilidad";
  estilo.textContent = ESTILO;
  document.head.appendChild(estilo);
}