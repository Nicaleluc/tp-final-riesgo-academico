// Frontend del TP Final: formulario -> JSON -> API Flask -> predicción en pantalla.

// Si el HTML se abre desde la API, la ruta es relativa.
// Si se abre el archivo directo (file://), apuntamos al backend local.
const API = location.protocol === "file:" ? "http://127.0.0.1:5000" : "";

const CAMPOS = [
    "edad",
    "carrera",
    "nota_admision",
    "nota_previa",
    "beca",
    "deudor",
    "cuotas_al_dia",
    "sem1_inscriptas",
    "sem1_aprobadas",
    "sem1_promedio",
    "sem2_inscriptas",
    "sem2_aprobadas",
    "sem2_promedio",
];

const EJEMPLOS = {
    riesgo: {
        edad: 24,
        carrera: 9500,
        nota_admision: 110,
        nota_previa: 120,
        beca: 0,
        deudor: 1,
        cuotas_al_dia: 0,
        sem1_inscriptas: 6,
        sem1_aprobadas: 1,
        sem1_promedio: 7.5,
        sem2_inscriptas: 6,
        sem2_aprobadas: 0,
        sem2_promedio: 0,
    },
    medio: {
        edad: 18,
        carrera: 9119,
        nota_admision: 141,
        nota_previa: 149,
        beca: 0,
        deudor: 0,
        cuotas_al_dia: 1,
        sem1_inscriptas: 5,
        sem1_aprobadas: 2,
        sem1_promedio: 11.67,
        sem2_inscriptas: 5,
        sem2_aprobadas: 2,
        sem2_promedio: 12.5,
    },
    favorable: {
        edad: 20,
        carrera: 9238,
        nota_admision: 118.3,
        nota_previa: 120,
        beca: 1,
        deudor: 0,
        cuotas_al_dia: 1,
        sem1_inscriptas: 11,
        sem1_aprobadas: 11,
        sem1_promedio: 12,
        sem2_inscriptas: 11,
        sem2_aprobadas: 11,
        sem2_promedio: 12.75,
    },
};

const formulario = document.getElementById("formulario");
const boton = document.getElementById("boton-predecir");
const estado = document.getElementById("estado");
const resultado = document.getElementById("resultado");

function mensaje(texto, esError = false) {
    estado.textContent = texto;
    estado.classList.toggle("error", esError);
}

function leerFormulario() {
    const datos = {};
    for (const campo of CAMPOS) {
        datos[campo] = document.getElementById(campo).value;
    }
    return datos;
}

function pintarResultado(respuesta) {
    resultado.classList.remove("oculto", "alto", "medio", "bajo");
    resultado.classList.add(respuesta.nivel_riesgo || "medio");

    document.getElementById("nivel").textContent = respuesta.prediccion;
    document.getElementById("confianza").textContent = `Confianza del modelo: ${respuesta.confianza}`;
    document.getElementById("recomendacion").textContent = respuesta.recomendacion || "";

    const probabilidades = respuesta.detalle.probabilidades;
    for (const [clase, porcentaje] of Object.entries(probabilidades)) {
        const barra = document.getElementById(`barra-${clase}`);
        const valor = document.getElementById(`valor-${clase}`);
        if (barra) barra.style.width = `${porcentaje}%`;
        if (valor) valor.textContent = `${porcentaje}%`;
    }
}

async function predecir(evento) {
    evento.preventDefault();
    boton.disabled = true;
    mensaje("Consultando el modelo...");

    try {
        const respuesta = await fetch(`${API}/predict`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(leerFormulario()),
        });

        const datos = await respuesta.json();

        if (!respuesta.ok) {
            throw new Error(datos.error || `Error HTTP ${respuesta.status}`);
        }

        pintarResultado(datos);
        mensaje("Predicción generada por la red neuronal.");
    } catch (error) {
        mensaje(`No se pudo obtener la predicción: ${error.message}`, true);
    } finally {
        boton.disabled = false;
    }
}

function cargarEjemplo(nombre) {
    const ejemplo = EJEMPLOS[nombre];
    for (const [campo, valor] of Object.entries(ejemplo)) {
        const input = document.getElementById(campo);
        if (input) input.value = valor;
    }
    mensaje("Ejemplo cargado. Presioná «Predecir riesgo».");
}

formulario.addEventListener("submit", predecir);

for (const botonEjemplo of document.querySelectorAll("[data-ejemplo]")) {
    botonEjemplo.addEventListener("click", () => cargarEjemplo(botonEjemplo.dataset.ejemplo));
}
