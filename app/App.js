import { useEffect, useState } from "react";
import { ActivityIndicator, Platform, View } from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import { StatusBar } from "expo-status-bar";
import { useFonts, Lora_700Bold } from "@expo-google-fonts/lora";
import { Inter_400Regular, Inter_700Bold } from "@expo-google-fonts/inter";

import ActividadSospechosa from "./src/pantallas/ActividadSospechosa";
import RegistroAuditoria from "./src/pantallas/RegistroAuditoria";
import Mantenimiento from "./src/pantallas/Mantenimiento";
import FranjaMantenimiento from "./src/componentes/FranjaMantenimiento";
import Perfil from "./src/pantallas/Perfil";
import DatosPersonales from "./src/pantallas/DatosPersonales";
import CambiarContrasenia from "./src/pantallas/CambiarContrasenia";
import EliminarCuenta from "./src/pantallas/EliminarCuenta";
import IniciarSesion from "./src/pantallas/IniciarSesion";
import NuevoViaje from "./src/pantallas/NuevoViaje";
import PromocionesComercio from "./src/pantallas/PromocionesComercio";
import CanjesComercio from "./src/pantallas/CanjesComercio";
import BandejaNotificaciones from "./src/pantallas/BandejaNotificaciones";
import MisCupones from "./src/pantallas/MisCupones";
import ItinerarioCompartido from "./src/pantallas/ItinerarioCompartido";
import InvitarPersonas from "./src/pantallas/InvitarPersonas";
import RegistrarUsuario from "./src/pantallas/RegistrarUsuario";
import Generando from "./src/pantallas/Generando";
import Itinerario from "./src/pantallas/Itinerario";
import Preferencias from "./src/pantallas/Preferencias";
import RecuperarContrasenia from "./src/pantallas/RecuperarContrasenia";
import NuevaContrasenia from "./src/pantallas/NuevaContrasenia";
import Notificaciones from "./src/pantallas/Notificaciones";
import Ayuda from "./src/pantallas/Ayuda";
import ContactoSoporte from "./src/pantallas/ContactoSoporte";
import BuscarLocal from "./src/pantallas/BuscarLocal";
import AltaComercio from "./src/pantallas/AltaComercio";
import SolicitudEnviada from "./src/pantallas/SolicitudEnviada";
import SolicitudesAlta from "./src/pantallas/SolicitudesAlta";
import PanelAdmin from "./src/pantallas/PanelAdmin";
import DetalleSolicitud from "./src/pantallas/DetalleSolicitud";
import NuevaPromocion from "./src/pantallas/NuevaPromocion";
import MisViajes from "./src/pantallas/MisViajes";
import PanelComercio from "./src/pantallas/PanelComercio";
import MetricasComercio from "./src/pantallas/MetricasComercio";
import PromocionCanje from "./src/pantallas/PromocionCanje";
import ReportarPromocion from "./src/pantallas/ReportarPromocion";
import GastosGrupo from "./src/pantallas/GastosGrupo";
import AgregarGasto from "./src/pantallas/AgregarGasto";
import CuentasViaje from "./src/pantallas/CuentasViaje";
import ClimaViaje from "./src/pantallas/ClimaViaje";
import PantallaError from "./src/componentes/PantallaError";
import MapaActividad from "./src/pantallas/MapaActividad";
import CalidadDatos from "./src/pantallas/CalidadDatos";
import ServiciosExternos from "./src/pantallas/ServiciosExternos";


import { confirmarPropuesta, generarPropuesta, generarPropuestaGrupal, misViajes, noFuiYo, obtenerDatosPersonales, verificarCuenta, verItinerario, verViajeGrupal } from "./src/api";
import { rangoDeFechas } from "./src/formato";
import { colores } from "./src/tema";
import { prepararAccesibilidad } from "./src/accesibilidad";
import { useMedidas } from "./src/medidas";
import { avisar, avisarExito, avisarInfo } from "./src/avisar";
import { prepararTema } from "./src/apariencia";
import Aviso from "./src/componentes/Aviso";
import PanelBienvenida from "./src/componentes/PanelBienvenida";


prepararAccesibilidad();
prepararTema();

export default function App() {
  const { ancho } = useMedidas();
  const [fuentesListas] = useFonts({ Lora_700Bold, Inter_400Regular, Inter_700Bold });
  const [pantalla, setPantalla] = useState("login");   // "nuevo" | "generando" | "itinerario"
  const [sesion, setSesion] = useState(null);
  const [viaje, setViaje] = useState(null);            // ciudad, fechas y presupuesto elegidos
  const [propuesta, setPropuesta] = useState(null);    // propuesta-itinerario que devuelve el backend
  const [errorCU, setErrorCU] = useState(null);        // {codigo, mensaje, opciones} de un flujo alternativo
  const [confirmando, setConfirmando] = useState(false);
  const [confirmado, setConfirmado] = useState(false);
  const [idItinerario, setIdItinerario] = useState(null);
  const [codigoInvitacion, setCodigoInvitacion] = useState("");
  const [desdeViajes, setDesdeViajes] = useState(false);
  const [promocionElegida, setPromocionElegida] = useState(null);
  const [gastos, setGastos] = useState(null);
  const [tokenRecuperacion, setTokenRecuperacion] = useState(null);
  const [volverDePreferencias, setVolverDePreferencias] = useState("nuevo");
  const [grupoCreado, setGrupoCreado] = useState(null);
  const [volverInvitar, setVolverInvitar] = useState(null);
  const [compartido, setCompartido] = useState(null);
  const [climaDe, setClimaDe] = useState(null);
  const [nombreUsuario, setNombreUsuario] = useState("");
  const [formularioAlta, setFormularioAlta] = useState(null);
  const [altaEnviada, setAltaEnviada] = useState(null);
  const [solicitudElegida, setSolicitudElegida] = useState(null);
  const [pendientesAdmin, setPendientesAdmin] = useState(0);

      useEffect(() => {
    if (Platform.OS !== "web") {
      return;
    }
    const parametros = new URLSearchParams(window.location.search);
    const itinerarioCompartido = parametros.get("itinerario");
    if (itinerarioCompartido) {
      setCompartido({
        codigo: itinerarioCompartido.slice(0, 40),
        costos: parametros.get("costos") === "1",
        promociones: parametros.get("promociones") === "1",
      });
      setPantalla("compartido");
      return;
    }
    const unirse = parametros.get("unirse");
    if (unirse) {
      window.history.replaceState(null, "", "/");
      setCodigoInvitacion(unirse.slice(0, 20));
      return;
    }
    const alerta = parametros.get("no_fui_yo");
    if (alerta) {
      window.history.replaceState(null, "", "/");
      noFuiYo(alerta.slice(0, 100))
        .then((respuesta) => {
          avisarExito(respuesta.mensaje, respuesta.recomendacion);
          setPantalla("recuperar");
        })
        .catch((error) => avisar("Cerrar sesiones", error.mensaje));
      return;
    }
    const recuperar = parametros.get("recuperar");
    if (recuperar) {
      window.history.replaceState(null, "", "/");
      setTokenRecuperacion(recuperar);
      setPantalla("nuevaContrasenia");
      return;
    }
    const token = parametros.get("verificar");
    if (!token) {
      return;
    }
    window.history.replaceState(null, "", "/");
    verificarCuenta(token)
      .then((respuesta) => {
                avisarExito(respuesta.mensaje, "Ya podés iniciar sesión.");
      })
      .catch((error) => avisar("Verificación de cuenta", error.mensaje));
  }, []);
  function irComercio(destino) {
    setPantalla({ Panel: "comercioPanel", Promociones: "comercioPromociones", "Nueva promoción": "comercioPromocion", Canjes: "comercioCanjes", "Métricas": "comercioMetricas" }[destino]);
  }


  function volverAlLogin(mensaje) {
    setSesion(null);
    setPantalla("login");
    avisar("Sesión", mensaje);
  }

  function alIniciarSesion(datos) {
    if (datos.dispositivo_nuevo) {
      avisarInfo("Dispositivo nuevo", "Iniciaste sesión desde un dispositivo nuevo. Te enviamos un aviso a tu correo por seguridad.");
    }
    if (datos.pantalla === "planificacion") {
      setSesion(datos);
      setPantalla(codigoInvitacion ? "misViajes" : "nuevo");
      return;
    }
    if (datos.pantalla === "preferencias") {
      setVolverDePreferencias("nuevo");
      setSesion(datos);
      setPantalla("preferencias");
      return;
    }
    if (["registrar_comercio", "validacion_codigos", "panel_administracion"].includes(datos.pantalla)) {
      setSesion(datos);
      setNombreUsuario("");
      obtenerDatosPersonales(datos.token_sesion)
        .then((personales) => setNombreUsuario(personales.nombre_completo))
        .catch(() => {});
      setPantalla({ registrar_comercio: "comercioLocal", validacion_codigos: "comercioPanel", panel_administracion: "adminPanel" }[datos.pantalla]);
      return;
    }
    const pendientes = {
      preferencias: "La carga de preferencias",
      registrar_comercio: "El registro del comercio",
      validacion_codigos: "La validación de códigos",
      panel_administracion: "El panel de administración",
    };
    avisarInfo("Sesión iniciada", `${pendientes[datos.pantalla]} es otro caso de uso y todavía no está programado.`);
  }
  // pasos 1 y 2: ingresarDatosViaje -> generarPropuesta
  async function abrirViaje(v) {
    try {
      if (v.tiene_itinerario) {
        const guardado = await verItinerario(v.id_itinerario, sesion.token_sesion);
        setPropuesta({ id_propuesta: null, mensaje_error: null, puede_modificar: guardado.puede_modificar, puede_cancelar: guardado.puede_cancelar, estado: guardado.estado, es_grupal: guardado.es_grupal, dias: guardado.dias });
        setViaje({ ciudad: guardado.es_grupal ? guardado.nombre_grupo : guardado.ciudad, presupuesto: guardado.presupuesto_maximo || "-", tipo: guardado.es_grupal ? "Grupal" : "Individual" });
        setIdItinerario(v.id_itinerario);
        setGastos(v.id_grupo ? { idGrupo: v.id_grupo, volverA: "itinerario" } : null);
        setConfirmado(true);
        setPantalla("itinerario");
      } else {
        setGrupoCreado(await verViajeGrupal(v.id_grupo, sesion.token_sesion));
        setGastos({ idGrupo: v.id_grupo, volverA: "invitar" });
        setPantalla("invitar");
      }
      setDesdeViajes(true);
    } catch (e) {
      if (e.codigo === "sesion") {
        volverAlLogin(e.mensaje);
      } else {
        avisar("Mis viajes", e.mensaje);
      }
    }
  }
  async function abrirNotificacion(destino) {
    const [tipo, valor] = destino.split(":");
    if (tipo === "clima") {
      setClimaDe({ idItinerario: valor, volverA: pantalla });
      setPantalla("clima");
      return;
    }
    if (tipo !== "itinerario" && tipo !== "grupo") return;
    try {
      const viajes = await misViajes(sesion.token_sesion);
      const campo = tipo === "itinerario" ? "id_itinerario" : "id_grupo";
      const elegido = [...viajes.proximos, ...viajes.pasados].find((v) => String(v[campo]) === valor);
      if (elegido) {
        abrirViaje(elegido);
      } else {
        avisar("Notificaciones", "Ya no formás parte de ese viaje.");
      }
    } catch (e) {
      if (e.codigo === "sesion") {
        volverAlLogin(e.mensaje);
      } else {
        avisar("Notificaciones", e.mensaje);
      }
    }
  }
  function irAdmin(destino) {
    setPantalla({ Panel: "adminPanel", Solicitudes: "adminSolicitudes", "Mapa de actividad": "adminMapa", "Calidad de datos": "adminCalidad", "Servicios externos": "adminServicios", "Actividad sospechosa": "adminSospechosas", "Registro de auditoría": "adminAuditoria", Mantenimiento: "adminMantenimiento"  }[destino]);
  }

  async function abrirInvitacion() {
    try {
      setGrupoCreado(await verViajeGrupal(gastos.idGrupo, sesion.token_sesion));
      setVolverInvitar("itinerario");
      setPantalla("invitar");
    } catch (e) {
      if (e.codigo === "sesion") {
        volverAlLogin(e.mensaje);
      } else {
        avisar("Viaje grupal", e.mensaje);
      }
    }
  }

  async function alGenerarGrupal(presupuesto) {
    const grupo = grupoCreado;
    setViaje({ ciudad: grupo.nombre_grupo, fechas: rangoDeFechas(grupo.fecha_inicio, grupo.fecha_fin), presupuesto, tipo: "Grupal" });
    setGastos({ idGrupo: grupo.id_grupo, volverA: "itinerario" });
    setPantalla("generando");
    try {
      setPropuesta(await generarPropuestaGrupal(grupo.id_grupo, presupuesto, sesion.token_sesion));
      setConfirmado(false);
      setPantalla("itinerario");
    } catch (error) {
      if (error.codigo === "sesion") {
        volverAlLogin(error.mensaje);
        return;
      }
      avisar("No se pudo generar el itinerario", error.mensaje);
      setPantalla("invitar");
    }
  }

  async function alGenerar(solicitud, nombreCiudad) {
    setGastos(null);
    setDesdeViajes(false);
    setViaje({
      ciudad: nombreCiudad,
      fechas: rangoDeFechas(solicitud.fecha_inicio, solicitud.fecha_fin),
      presupuesto: solicitud.presupuesto_maximo,
    });
    setErrorCU(null);
    setPantalla("generando");
    try {
      setPropuesta(await generarPropuesta(solicitud, sesion.token_sesion));
      setConfirmado(false);
      setPantalla("itinerario");
        } catch (error) {
      if (error.codigo === "sesion") {
        volverAlLogin(error.mensaje);
        return;
      }
      setErrorCU(error);
      setPantalla("nuevo");
    }
  }

  // paso 3: confirmarPropuesta -> confirmarItinerario
  async function alConfirmar() {
    setConfirmando(true);
    try {
      const confirmacion = await confirmarPropuesta(propuesta.id_propuesta, sesion.token_sesion);
      setIdItinerario(confirmacion.id_itinerario);
      try {
        const guardado = await verItinerario(confirmacion.id_itinerario, sesion.token_sesion);
        setPropuesta({ ...propuesta, puede_modificar: guardado.puede_modificar, es_grupal: guardado.es_grupal, dias: guardado.dias.map((d, i) => ({ ...d, titulo: propuesta.dias[i]?.titulo })) });
      } catch (e) {
        avisar("Itinerario", "Se guardó, pero no se pudo cargar para modificarlo.");
      }
      setConfirmado(true);
        } catch (error) {
      if (error.codigo === "sesion") {
        volverAlLogin(error.mensaje);
      } else {
        avisar("No se pudo confirmar", error.mensaje || String(error));
      }
    }
    setConfirmando(false);
  }

  if (!fuentesListas) {
    return (
      <View style={{ flex: 1, backgroundColor: colores.fondo, justifyContent: "center" }}>
        <ActivityIndicator color={colores.bordo} />
      </View>
    );
  }
  function irAlInicio() {
      const inicio = { planificacion: "misViajes", preferencias: "nuevo", registrar_comercio: "comercioLocal", validacion_codigos: "comercioPanel", panel_administracion: "adminPanel" };
      setPantalla(sesion ? inicio[sesion.pantalla] || "login" : "login");
    }
  const fondo = pantalla === "generando" ? colores.marca : colores.fondo;
  const escritorio = ["comercioLocal", "comercioAlta", "comercioEnviada", "comercioPromocion", "comercioPromociones", "comercioCanjes", "comercioPanel", "comercioMetricas","adminPanel", "adminSolicitudes", "adminDetalle", "adminMapa", "adminCalidad", "adminServicios", "adminSospechosas", "adminAuditoria", "adminMantenimiento"].includes(pantalla);
  const acceso = ["login", "registro", "recuperar", "nuevaContrasenia"].includes(pantalla);
  const conPanel = acceso && ancho >= 768;
  const tarjeta = acceso && ancho >= 600 && !conPanel;

  return (
    <SafeAreaProvider>
      <SafeAreaView style={{ flex: 1, flexDirection: conPanel ? "row" : "column", backgroundColor: escritorio || conPanel ? fondo : colores.segmento }}>
        <StatusBar style={pantalla === "generando" ? "light" : "dark"} />
        {conPanel && <PanelBienvenida />}
        <View style={[{ flex: 1, width: "100%", maxWidth: escritorio ? "100%" : 480, alignSelf: "center", backgroundColor: fondo }, conPanel && { maxHeight: 760, marginHorizontal: "auto" }, tarjeta && { maxHeight: 780, marginVertical: "auto", borderRadius: 24, borderWidth: 1, borderColor: colores.borde, overflow: "hidden", shadowColor: "#3c1e14", shadowOpacity: 0.12, shadowRadius: 30, shadowOffset: { width: 0, height: 12 } }]}>
                <FranjaMantenimiento />
                <PantallaError clave={pantalla} onInicio={irAlInicio}>
                {pantalla === "login" && (
          <IniciarSesion
            onIngresar={alIniciarSesion}
            onRegistrarse={() => setPantalla("registro")}
            onOlvide={() => setPantalla("recuperar")}
          />

        )}

        {pantalla === "compartido" && (
          <ItinerarioCompartido
            codigo={compartido.codigo}
            costos={compartido.costos}
            promociones={compartido.promociones}
            onIngresar={() => { window.history.replaceState(null, "", "/"); setPantalla("login"); }}
          />
        )}

        {pantalla === "registro" && <RegistrarUsuario onVolver={() => setPantalla("login")} />}
        {pantalla === "recuperar" && <RecuperarContrasenia onVolver={() => setPantalla("login")} />}

        {pantalla === "nuevaContrasenia" && (
          <NuevaContrasenia
            token={tokenRecuperacion}
            onListo={() => setPantalla("login")}
            onPedirOtro={() => setPantalla("recuperar")}
          />
        )}
        {pantalla === "preferencias" && (
          <Preferencias
            token={sesion.token_sesion}
                        onListo={() => setPantalla(volverDePreferencias)}
            onVolver={() => {
              if (volverDePreferencias === "perfil") {
                setPantalla("perfil");
              } else {
                setSesion(null);
                setPantalla("login");
              }
            }}
          />
        )}

        {pantalla === "perfil" && (
          <Perfil
            token={sesion.token_sesion}
            onVolver={() => setPantalla("nuevo")}
            onPreferencias={() => { setVolverDePreferencias("perfil"); setPantalla("preferencias"); }}
            onDatosPersonales={() => setPantalla("datosPersonales")}
            onNotificaciones={() => setPantalla("notificaciones")}
            onCupones={() => setPantalla("cupones")}
            onAyuda={() => setPantalla("ayuda")}
            onCerrarSesion={() => { setSesion(null); setPantalla("login"); }}
          />
        )}

        {pantalla === "datosPersonales" && (
          <DatosPersonales
            token={sesion.token_sesion}
            onVolver={() => setPantalla("perfil")}
            onCambiarContrasenia={() => setPantalla("cambiarContrasenia")}
            onEliminarCuenta={() => setPantalla("eliminarCuenta")}
          />
        )}

        {pantalla === "cambiarContrasenia" && (
          <CambiarContrasenia
            token={sesion.token_sesion}
            onVolver={() => setPantalla("datosPersonales")}
            onNuevoToken={(nuevo) => setSesion({ ...sesion, token_sesion: nuevo })}
          />
        )}
        {pantalla === "cupones" && (
          <MisCupones
            token={sesion.token_sesion}
            onVolver={() => setPantalla("perfil")}
            onAbrir={(cupon) => {
              setPromocionElegida({ promo: cupon, enItinerario: cupon.en_itinerario, volverA: "cupones" });
              setPantalla("promocion");
            }}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "clima" && (
          <ClimaViaje
            idItinerario={climaDe.idItinerario}
            token={sesion.token_sesion}
            onVolver={() => setPantalla(climaDe.volverA)}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "bandeja" && (
          <BandejaNotificaciones
            token={sesion.token_sesion}
            onVolver={() => setPantalla("nuevo")}
            onConfigurar={() => setPantalla("notificaciones")}
            onDestino={abrirNotificacion}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "notificaciones" && (
          <Notificaciones token={sesion.token_sesion} onVolver={() => setPantalla("perfil")} />
        )}
        {pantalla === "ayuda" && (
          <Ayuda onVolver={() => setPantalla("perfil")} onEscribinos={() => setPantalla("contactoSoporte")} />
        )}

        {pantalla === "contactoSoporte" && (
          <ContactoSoporte token={sesion.token_sesion} onVolver={() => setPantalla("ayuda")} />
        )}

        {pantalla === "eliminarCuenta" && (
          <EliminarCuenta
            token={sesion.token_sesion}
            onVolver={() => setPantalla("datosPersonales")}
            onEliminada={() => { setSesion(null); setPantalla("login"); }}
          />
        )}
        {/* el formulario queda siempre montado (oculto) para no perder lo que se cargó */}
        <View style={{ flex: 1, display: pantalla === "nuevo" ? "flex" : "none" }}>
          <NuevoViaje
            token={sesion?.token_sesion}
            onGrupoCreado={(grupo) => {
              setGrupoCreado(grupo);
              setDesdeViajes(false);
              setPantalla("invitar");
              avisarExito("Viaje grupal creado", "Compartí el código para invitar a tu grupo.");
            }}
            onGenerar={alGenerar}
            errorCasoDeUso={errorCU}
            onCerrarError={() => setErrorCU(null)}
            onPerfil={() => setPantalla("perfil")}
            onMisViajes={() => setPantalla("misViajes")}
            onNotificaciones={() => setPantalla("bandeja")}
            visible={pantalla === "nuevo"}
          />
        </View>

        {pantalla === "invitar" && (
          <InvitarPersonas
            grupo={grupoCreado}
            onVolver={() => { setPantalla(volverInvitar || (desdeViajes ? "misViajes" : "nuevo")); setVolverInvitar(null); }}
            textoVolver={volverInvitar ? "Volver al itinerario" : desdeViajes ? "Volver a Mis viajes" : null}
            onGastos={() => { setGastos({ idGrupo: grupoCreado.id_grupo, volverA: "invitar" }); setPantalla("gastos"); }}
            onGenerar={volverInvitar ? null : alGenerarGrupal}
          />
        )}
        {pantalla === "gastos" && (
          <GastosGrupo
            token={sesion.token_sesion}
            idGrupo={gastos.idGrupo}
            onVolver={() => setPantalla(gastos.volverA)}
            onAgregar={() => setPantalla("agregarGasto")}
            onCuentas={() => setPantalla("cuentas")}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "cuentas" && (
          <CuentasViaje
            token={sesion.token_sesion}
            idGrupo={gastos.idGrupo}
            onVolver={() => setPantalla("gastos")}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "agregarGasto" && (
          <AgregarGasto
            token={sesion.token_sesion}
            idGrupo={gastos.idGrupo}
            onVolver={() => setPantalla("gastos")}
            onGuardado={() => setPantalla("gastos")}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "misViajes" && (
          <MisViajes
            token={sesion.token_sesion}
            codigoInicial={codigoInvitacion}
            onVolver={() => setPantalla("nuevo")}
            onAbrirViaje={abrirViaje}
            onAbrirGrupo={(grupo) => { setCodigoInvitacion(""); abrirNotificacion(`grupo:${grupo.id_grupo}`); }}
            onSesionVencida={volverAlLogin}
          />
        )}

        {pantalla === "generando" && <Generando ciudad={viaje.ciudad} fechas={viaje.fechas} />}

        {pantalla === "itinerario" && (
          <Itinerario
            propuesta={propuesta}
            viaje={viaje}
            confirmado={confirmado}
            confirmando={confirmando}
            onConfirmar={alConfirmar}
            onEditar={() => setPantalla(viaje?.tipo === "Grupal" ? "invitar" : "nuevo")}
            onTerminar={() => setPantalla(desdeViajes ? "misViajes" : "nuevo")}
            token={sesion?.token_sesion}
            idItinerario={idItinerario}
            onDiaActualizado={(dia) => setPropuesta({ ...propuesta, dias: propuesta.dias.map((d) => (d.fecha === dia.fecha ? { ...dia, titulo: d.titulo } : d)) })}
            onPromocion={(promo, enItinerario) => { setPromocionElegida({ promo, enItinerario }); setPantalla("promocion"); }}
            onGastos={confirmado && viaje?.tipo === "Grupal" && gastos ? () => setPantalla("gastos") : null}
            onInvitar={confirmado && viaje?.tipo === "Grupal" && gastos ? abrirInvitacion : null}
            onClima={confirmado && idItinerario ? () => { setClimaDe({ idItinerario, volverA: "itinerario" }); setPantalla("clima"); } : null}
            onCancelado={() => setPantalla("misViajes")}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "promocion" && (
          <PromocionCanje
            token={sesion.token_sesion}
            promocion={promocionElegida.promo}
            enItinerario={promocionElegida.enItinerario}
            onVolver={() => setPantalla(promocionElegida.volverA || "itinerario")}
            onReportar={() => setPantalla("reportarPromocion")}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "reportarPromocion" && (
          <ReportarPromocion
            token={sesion.token_sesion}
            promocion={promocionElegida.promo}
            onVolver={() => setPantalla("promocion")}
            onSesionVencida={volverAlLogin}
          />
        )}

      {pantalla === "comercioLocal" && (
          <BuscarLocal
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            onContinuar={(formulario) => { setFormularioAlta(formulario); setPantalla("comercioAlta"); }}
            onSesionVencida={volverAlLogin}
          />
        )}

        {pantalla === "comercioAlta" && (
          <AltaComercio
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            formulario={formularioAlta}
            onCambiarLocal={() => setPantalla("comercioLocal")}
            onEnviada={(respuesta) => { setAltaEnviada({ respuesta, enviadaEn: new Date() }); setPantalla("comercioEnviada"); }}
            onSesionVencida={volverAlLogin}
          />
        )}

        {pantalla === "comercioEnviada" && (
          <SolicitudEnviada
            nombre={nombreUsuario}
            local={formularioAlta.local}
            respuesta={altaEnviada.respuesta}
            enviadaEn={altaEnviada.enviadaEn}
            onEntendido={() => {
              setSesion(null);
              setPantalla("login");
              avisarInfo("Panel del comercio", "El panel del comercio es otro caso de uso y todavía no está programado.");
            }}
          />
        )}

        {pantalla === "comercioPromocion" && (
          <NuevaPromocion token={sesion.token_sesion} nombre={nombreUsuario} onSesionVencida={volverAlLogin} onIr={irComercio} />
        )}

        {pantalla === "comercioPromociones" && (
          <PromocionesComercio token={sesion.token_sesion} nombre={nombreUsuario} onSesionVencida={volverAlLogin} onIr={irComercio} />
        )}

        {pantalla === "comercioCanjes" && (
          <CanjesComercio token={sesion.token_sesion} nombre={nombreUsuario} onSesionVencida={volverAlLogin} onIr={irComercio} />
        )}
        {pantalla === "comercioMetricas" && (
          <MetricasComercio token={sesion.token_sesion} nombre={nombreUsuario} onSesionVencida={volverAlLogin} onIr={irComercio} />
        )}
        {pantalla === "comercioPanel" && (
          <PanelComercio token={sesion.token_sesion} nombre={nombreUsuario} onSesionVencida={volverAlLogin} onIr={irComercio} />
        )}

        {pantalla === "adminPanel" && (
          <PanelAdmin
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            pendientes={pendientesAdmin}
            onIr={irAdmin}
            onSesionVencida={volverAlLogin}
          />
        )}

        {pantalla === "adminMapa" && (
          <MapaActividad
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            pendientes={pendientesAdmin}
            onIr={irAdmin}
            onSesionVencida={volverAlLogin}
          />
        )}

        {pantalla === "adminCalidad" && (
          <CalidadDatos
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            pendientes={pendientesAdmin}
            onIr={irAdmin}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "adminServicios" && (
          <ServiciosExternos
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            pendientes={pendientesAdmin}
            onIr={irAdmin}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "adminSospechosas" && (
          <ActividadSospechosa
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            pendientes={pendientesAdmin}
            onIr={irAdmin}
            onSesionVencida={volverAlLogin}
          />
        )}

        {pantalla === "adminAuditoria" && (
          <RegistroAuditoria
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            pendientes={pendientesAdmin}
            onIr={irAdmin}
            onSesionVencida={volverAlLogin}
          />
        )}
        {pantalla === "adminMantenimiento" && (
          <Mantenimiento
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            pendientes={pendientesAdmin}
            onIr={irAdmin}
            onSesionVencida={volverAlLogin}
          />
        )}

        {pantalla === "adminSolicitudes" && (
          <SolicitudesAlta
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            onPendientes={setPendientesAdmin}
            onRevisar={(cuit) => { setSolicitudElegida(cuit); setPantalla("adminDetalle"); }}
            onSesionVencida={volverAlLogin}
            onIr={irAdmin}
          />
        )}

        {pantalla === "adminDetalle" && (
          <DetalleSolicitud
            token={sesion.token_sesion}
            nombre={nombreUsuario}
            cuit={solicitudElegida}
            pendientes={pendientesAdmin}
            onVolver={() => setPantalla("adminSolicitudes")}
            onSesionVencida={volverAlLogin}
            onIr={irAdmin}
          />
        )}
          </PantallaError>
        </View>
        <Aviso />
      </SafeAreaView>
    </SafeAreaProvider>
  );
}