[Español](README.es.md) | [English](README.en.md)

---

# MemoryNoteCLI

MemoryNoteCLI es una herramienta local-first de linea de comandos para capturar ideas, fragmentos de codigo y tareas sin salir del terminal.

Esta creada con Python, Typer y Rich. Ofrece una interfaz agradable, cifrado opcional basado en Age/SSH y una vista web sin servidor para revisar notas. Los datos se guardan localmente en SQLite.

## Instalacion

### Linux / macOS

```bash
git clone https://github.com/Antigravity/MemoryNoteCLI.git
cd MemoryNoteCLI
./init.sh
```

Reinicia el terminal o recarga tu shell para empezar a usar `mmcli`.

### Windows PowerShell

```powershell
git clone https://github.com/Antigravity/MemoryNoteCLI.git
cd MemoryNoteCLI
.\scripts\install.ps1
```

## Uso basico

```bash
mmcli add "Idea para el refactor"
mmcli list
mmcli search "refactor"
mmcli done 1
mmcli export -o backup.json
mmcli web-view
```

## Funciones principales

- Captura rapida de notas desde terminal.
- Tareas y snippets locales.
- Busqueda y filtros.
- Exportacion a JSON.
- Vista HTML local sin servidor.
- Cifrado opcional para privacidad.

## Filosofia

Tus notas viven en tu maquina. La herramienta prioriza velocidad, propiedad de datos y uso offline.
