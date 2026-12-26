import { Platform } from "react-native";

export const paletas = {
  claro: {
    fondo: "#e2d5b5",       
    tarjeta: "#efe6d2",      
    segmento: "#e9dcc2",     
    borde: "#d3c2a0",
    pista: "#cdbb98",        
    bordo: "#4e1a1c",        
    texto: "#2a1314",
    textoSuave: "#5e4b40",
    textoClaro: "#6b5848",
    sobreBordo: "#e2d5b5",   
    error: "#a3302f",
    mostaza: "#8f5d0c",
    verde: "#4a6536",
    marca: "#4e1a1c",
    sobreMarca: "#e2d5b5",
  },
  oscuro: {
    fondo: "#262524",
    tarjeta: "#323130",
    segmento: "#2c2b2a",
    borde: "#474543",
    pista: "#575450",
    bordo: "#e2d5b5",
    texto: "#eeeae3",
    textoSuave: "#bdb6ab",
    textoClaro: "#a8a196",
    sobreBordo: "#4e1a1c",
    error: "#f0897d",
    mostaza: "#e2b25e",
    verde: "#a7c48d",
    marca: "#4e1a1c",
    sobreMarca: "#e2d5b5",
  },
};
const WEB = Platform.OS === "web";

export const colores = WEB
  ? Object.fromEntries(Object.keys(paletas.claro).map((nombre) => [nombre, `var(--v-${nombre})`]))
  : { ...paletas.claro };
  
  export const fuentes = {
    titulo: "Lora_700Bold",
    normal: "Inter_400Regular",
    negrita: "Inter_700Bold",
  };
const tonos = new Set();

function completo(hex) {
  const h = hex.replace("#", "").toLowerCase();
  return h.length === 3 ? h.split("").map((c) => c + c).join("") : h;
}

function aHsl(h) {
  const [r, g, b] = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const l = (max + min) / 2;
  if (max === min) return [0, 0, l];
  const d = max - min;
  const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  const t = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [t / 6, s, l];
}

function aHex(t, s, l) {
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const p = 2 * l - q;
  const canal = (x) => {
    const u = x < 0 ? x + 1 : x > 1 ? x - 1 : x;
    const v = u < 1 / 6 ? p + (q - p) * 6 * u : u < 1 / 2 ? q : u < 2 / 3 ? p + (q - p) * (2 / 3 - u) * 6 : p;
    return Math.round(v * 255).toString(16).padStart(2, "0");
  };
  return `#${canal(t + 1 / 3)}${canal(t)}${canal(t - 1 / 3)}`;
}

export function versionOscura(hex) {
  const [t, s, l] = aHsl(completo(hex));
  if (l >= 0.55) {
    return aHex(t, s * 0.35, Math.min(0.3, Math.max(0.1, 0.145 + (l - 0.8) * 0.56)));
  }
  return aHex(t, s * 0.75, Math.min(0.94, 0.92 - l * 0.5));
}

function escribirTonos() {
  if (typeof document === "undefined") return;
  let estilo = document.getElementById("voyage-tonos");
  if (!estilo) {
    estilo = document.createElement("style");
    estilo.id = "voyage-tonos";
    document.head.appendChild(estilo);
  }
  estilo.textContent = `:root[data-tema="oscuro"]{${[...tonos].map((h) => `--t-${h}:${versionOscura(h)};`).join("")}}`;
}

export function tono(hex) {
  if (!WEB) return hex;
  const h = completo(hex);
  if (!tonos.has(h)) {
    tonos.add(h);
    escribirTonos();
  }
  return `var(--t-${h}, #${h})`;
}  