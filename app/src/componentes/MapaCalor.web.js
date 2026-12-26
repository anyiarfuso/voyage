import { createElement, useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { useTema, paletaActual } from "../apariencia";

import { colores } from "../tema";

window.L = L;
require("leaflet.heat");

const ESTILO = `
.voyage-mapa .leaflet-tile-pane { filter: sepia(0.35) saturate(0.85); }
.voyage-mapa .leaflet-tooltip { font-family: Inter_400Regular, sans-serif; font-size: 12px; color: ${colores.texto}; background: ${colores.tarjeta}; border: 1px solid ${colores.borde}; border-radius: 8px; box-shadow: 0 2px 8px rgba(60,30,20,0.15); }
.voyage-mapa .leaflet-tooltip b { font-family: Inter_700Bold, sans-serif; }
.voyage-mapa .leaflet-control-zoom a { color: ${colores.bordo}; background: ${colores.tarjeta}; }
`;

function escapar(texto) {
  return String(texto).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function plural(cantidad, uno, varios) {
  return `${cantidad} ${cantidad === 1 ? uno : varios}`;
}

function agregarEstilo() {
  if (document.getElementById("voyage-mapa-estilo")) return;
  const estilo = document.createElement("style");
  estilo.id = "voyage-mapa-estilo";
  estilo.textContent = ESTILO;
  document.head.appendChild(estilo);
}

export default function MapaCalor({ centro, puntos, comercios, oportunidades, capa, foco }) {
  const caja = useRef(null);
  const mapa = useRef(null);
  const grupo = useRef(null);
  const { tema } = useTema();

  useEffect(() => {
    agregarEstilo();
    const m = L.map(caja.current, { scrollWheelZoom: true }).setView([centro.lat, centro.lng], 14);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap",
      maxZoom: 19,
    }).addTo(m);
    grupo.current = L.layerGroup().addTo(m);
    mapa.current = m;
    const observador = new ResizeObserver(() => m.invalidateSize());
    observador.observe(caja.current);
    return () => {
      observador.disconnect();
      m.remove();
      mapa.current = null;
      grupo.current = null;
    };
  }, []);

  useEffect(() => {
    if (mapa.current) mapa.current.setView([centro.lat, centro.lng], 14);
  }, [centro.lat, centro.lng]);

  useEffect(() => {
    if (!grupo.current) return;
    grupo.current.clearLayers();
    const paleta = paletaActual();
    const gradiente = { 0.2: "#f0d58c", 0.45: paleta.mostaza, 0.75: tema === "oscuro" ? "#d9705f" : "#9b2c2c", 1: paleta.bordo };
    const peso = (p) => (capa === "canjes" ? p.canjes : capa === "actividades" ? p.actividades : p.actividades + p.canjes);
    const visibles = puntos.filter((p) => peso(p) > 0);
    const maximo = Math.max(1, ...visibles.map(peso));
    if (visibles.length) {
      L.heatLayer(visibles.map((p) => [p.lat, p.lng, Math.sqrt(peso(p) / maximo)]), {
        radius: 45, blur: 32, minOpacity: 0.45, max: 0.7, gradient: gradiente,
      }).addTo(grupo.current);
    }
    oportunidades.forEach((o) => {
      L.circle([o.lat, o.lng], { radius: 330, color: paleta.mostaza, weight: 2, dashArray: "6 6", fillColor: paleta.mostaza, fillOpacity: 0.06 })
        .bindTooltip(`<b>Oportunidad: ${escapar(o.nombre)}</b><br>${escapar(o.detalle)}`)
        .addTo(grupo.current);
    });
    visibles.forEach((p) => {
      L.circleMarker([p.lat, p.lng], { radius: 4, color: tema === "oscuro" ? paleta.fondo : paleta.bordo, weight: 1.5, fillColor: tema === "oscuro" ? paleta.bordo : "#ffffff", fillOpacity: 0.95 })
        .bindTooltip(`<b>${escapar(p.nombre)}</b><br>${plural(p.actividades, "visita", "visitas")} · ${plural(p.canjes, "canje", "canjes")}`)
        .addTo(grupo.current);
    });
    comercios.forEach((c) => {
      const icono = L.divIcon({
        className: "",
        iconSize: [18, 18],
        html: `<div style="width:14px;height:14px;border-radius:5px;background:${paleta.bordo};border:2px solid ${paleta.fondo};box-shadow:0 1px 4px rgba(0,0,0,0.35)"></div>`,
      });
      L.marker([c.lat, c.lng], { icon: icono }).bindTooltip(`<b>${escapar(c.nombre)}</b><br>Comercio aliado`).addTo(grupo.current);
    });
  }, [puntos, comercios, oportunidades, capa, tema]);

  useEffect(() => {
    if (foco && mapa.current) mapa.current.flyTo([foco.lat, foco.lng], 16, { duration: 0.8 });
  }, [foco]);

  return createElement("div", {
    ref: caja,
    className: "voyage-mapa",
    style: { width: "100%", height: "100%", borderRadius: 14, overflow: "hidden", background: colores.segmento },
  });
}