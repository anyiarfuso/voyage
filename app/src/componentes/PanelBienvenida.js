import { createElement } from "react";
import { Platform, StyleSheet, Text, View } from "react-native";

import { colores, fuentes } from "../tema";

const DIBUJO = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 380"><defs><clipPath id="c"><circle cx="210" cy="190" r="186"/></clipPath></defs><circle cx="210" cy="190" r="186" fill="#5f2427"/><g clip-path="url(#c)"><circle cx="292" cy="205" r="50" fill="#e2d5b5" opacity="0.9"/><g fill="#efe6d2" opacity="0.22"><rect x="80" y="80" width="90" height="26" rx="13"/><rect x="100" y="66" width="44" height="30" rx="15"/><rect x="300" y="150" width="96" height="24" rx="12"/><rect x="322" y="136" width="44" height="28" rx="14"/></g><path d="M0 300 L90 190 L150 255 L220 160 L320 280 L420 210 L420 380 L0 380 Z" fill="#e2d5b5" opacity="0.28"/><path d="M0 320 L70 260 L130 300 L200 240 L280 310 L360 265 L420 300 L420 380 L0 380 Z" fill="#e2d5b5" opacity="0.45"/><path d="M0 345 Q110 300 220 335 T420 325 L420 380 L0 380 Z" fill="#e2d5b5" opacity="0.85"/><path d="M112 300 C150 240 190 250 225 205 S292 132 316 104" fill="none" stroke="#efe6d2" stroke-width="2.5" stroke-dasharray="2 9" stroke-linecap="round"/><g><animateMotion dur="7s" repeatCount="indefinite" rotate="auto" path="M112 300 C150 240 190 250 225 205 S292 132 316 104"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.12;0.85;1" dur="7s" repeatCount="indefinite"/><path d="M-18 0 L14 -2 Q22 0 14 2 L-18 0 Z" fill="#efe6d2"/><path d="M-2 -1 L-12 -16 L-6 -16 L8 -1 Z" fill="#efe6d2"/><path d="M-2 1 L-12 16 L-6 16 L8 1 Z" fill="#efe6d2"/><path d="M-16 0 L-22 -7 L-18 -7 L-12 0 Z" fill="#efe6d2"/><path d="M-16 0 L-22 7 L-18 7 L-12 0 Z" fill="#efe6d2"/></g><circle cx="108" cy="312" r="6" fill="none" stroke="#efe6d2" stroke-width="2"><animate attributeName="r" values="4;20" dur="2.4s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.7;0" dur="2.4s" repeatCount="indefinite"/></circle><g transform="translate(108 286)"><path d="M0 28 C-14 10 -18 2 -18 -6 A18 18 0 0 1 18 -6 C18 2 14 10 0 28 Z" fill="#efe6d2"/><circle cx="0" cy="-6" r="7" fill="#4e1a1c"/></g><g transform="translate(160 140)"><animateTransform attributeName="transform" type="translate" additive="sum" values="0 0;0 -10;0 0" dur="4s" repeatCount="indefinite"/><path d="M0 -40 C24 -40 34 -20 34 -4 C34 14 16 26 8 34 L-8 34 C-16 26 -34 14 -34 -4 C-34 -20 -24 -40 0 -40 Z" fill="#efe6d2" opacity="0.95"/><path d="M0 -40 C10 -40 14 -20 14 -4 C14 14 6 26 4 34 L-4 34 C-6 26 -14 14 -14 -4 C-14 -20 -10 -40 0 -40 Z" fill="#cdbb98"/><line x1="-7" y1="34" x2="-6" y2="46" stroke="#efe6d2" stroke-width="1.5"/><line x1="7" y1="34" x2="6" y2="46" stroke="#efe6d2" stroke-width="1.5"/><rect x="-8" y="46" width="16" height="11" rx="2" fill="#efe6d2"/></g></g><circle cx="210" cy="190" r="186" fill="none" stroke="#e2d5b5" stroke-opacity="0.35" stroke-width="2"/></svg>`;

export default function PanelBienvenida() {
  return (
    <View style={estilos.panel}>
      <Text style={estilos.voyage}>Voyage</Text>
      <View style={estilos.centro}>
        {Platform.OS === "web" && createElement("img", {
          src: `data:image/svg+xml;utf8,${encodeURIComponent(DIBUJO)}`,
          alt: "",
          style: { width: "100%", maxWidth: 420, height: "auto" },
        })}
        <Text style={estilos.lema}>Sistema de planificación de viajes</Text>
      </View>
      <View />
    </View>
  );
}

const estilos = StyleSheet.create({
  panel: { width: "46%", maxWidth: 680, backgroundColor: colores.bordo, paddingHorizontal: 40, paddingVertical: 36, justifyContent: "space-between" },
  voyage: { fontFamily: fuentes.titulo, fontSize: 30, color: colores.sobreBordo },
  centro: { alignItems: "center", gap: 28 },
  lema: { fontFamily: fuentes.titulo, fontSize: 22, color: colores.sobreBordo, textAlign: "center" },
});