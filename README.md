# Demo DAST con OWASP ZAP

Proyecto de ejemplo para mostrar **DAST** sobre una aplicacion de inventarios en ejecucion.

La idea es simple:
1. Levantas la app de inventario en Docker.
2. OWASP ZAP entra desde otro contenedor.
3. ZAP navega la aplicacion, descubre formularios y rutas, y ejecuta pruebas dinamicas sobre lo que realmente esta corriendo.
4. Se generan reportes HTML, JSON y Markdown con los hallazgos.

## Flujo del programa

```mermaid
flowchart LR
  U[Usuario o navegador] --> I[App de inventario]
  I --> D[(SQLite)]
  Z[OWASP ZAP] --> I
  Z --> R[Reportes DAST]
```

### Como funciona OWASP ZAP en esta demo

- ZAP actua como un cliente de seguridad.
- Primero descubre la superficie de ataque: paginas, formularios, enlaces y parametros.
- Despues prueba esas entradas mientras la aplicacion esta viva.
- Busca comportamientos inseguros visibles en tiempo real, por ejemplo:
  - cabeceras de seguridad ausentes,
  - reflejos inseguros de entrada,
  - patrones que parecen vulnerables durante la navegacion.
- Al final deja evidencia en los reportes dentro de `reports/`.

## Archivos principales

- `app.py`: aplicacion Flask de inventario.
- `templates/index.html`: interfaz principal.
- `templates/search.html`: ruta de demostracion usada por el escaneo.
- `docker-compose.yml`: levanta la app y el escaner.
- `Dockerfile`: construye la app.

## Requisitos

- Docker
- Docker Compose

## Ejecutar

### 1. Levantar la aplicacion

```bash
docker compose up --build inventory
```

Abre la app en:

```text
http://localhost:5000
```

### 2. Ejecutar el escaneo DAST con OWASP ZAP

En otra terminal:

```bash
docker compose run --rm zap-scan
```

Eso genera los reportes en la carpeta `reports/`:

- `zap_report.html`
- `zap_report.json`
- `zap_warnings.md`

### 3. Detener todo

```bash
docker compose down
```

## Que deberias ver

- La app de inventario con productos de ejemplo.
- Un formulario para agregar articulos.
- Un buscador que ZAP puede explorar.
- Un reporte de ZAP con hallazgos de la app en ejecucion.

## Notas sobre la demo

- La ruta `/search` esta intencionalmente expuesta para demostrar un hallazgo dinamico.
- El objetivo es educativo: ver como un DAST trabaja sobre una app real en marcha.
- Si quieres una version mas "limpia", puedo dejarla sin la ruta insegura y basar el reporte solo en misconfiguraciones y cabeceras.
