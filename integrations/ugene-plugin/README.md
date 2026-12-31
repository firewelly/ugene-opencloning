# UGENE OpenCloning plugin

Native UGENE 53.1 plugin that adds an **OpenCloning** submenu to the Actions
menu and to the right-click context menu of sequence views, circular views and
the annotations tree.

Actions:

- **Send vector '<name>' to OpenCloning** – whole sequence with all annotations
  and its circular/linear topology.
- **Send region START..END to OpenCloning** – one or more selected sequence
  regions (linear), with annotations clipped to the local region coordinates.
- **Send feature '<label>' to OpenCloning** (or **Send N features...**) –
  selected annotation(s), extracted as subsequence record(s); minus-strand
  features are reverse-complemented. Feature key and qualifiers are preserved.

The plugin writes a temporary GenBank file and invokes the bundled bridge:

```text
UGENE/opencloning/bridge/oc-bridge.exe send-web --input <temp.gb> --source-name <name>
```

`oc-bridge` posts the sequence to the local OpenCloning `/local_import/import`
API and opens `/?local_import=<token>` in the browser (or an already-open
OpenCloning tab picks it up via inbox polling).

Optional environment variables for automation/diagnostics:

- `OPENCLONING_NO_BROWSER=1` – pass `--no-browser` to the bridge.
- `OPENCLONING_WEB_PORT=<port>` – preferred first local port (bridge scans
  20 consecutive ports).
- `OPENCLONING_BRIDGE=<path>` – explicit path to `oc-bridge.exe` / `.cmd`.

## Files

- `src/OpenCloningPlugin.{h,cpp}` – plugin/context/actions and menu integration.
- `src/OpenCloningGenBank.{h,cpp}` – fixed-column GenBank serializer and
  IUPAC reverse-complement helper.
- `CMakeLists.txt` – in-tree UGENE plugin descriptor (uses `cmake/Plugin.cmake`).
- `opencloning.license` – license notice.

## Building

### In a UGENE 53.1 source tree

Copy this directory to `src/plugins/opencloning` and add:

```cmake
add_subdirectory(src/plugins/opencloning)
```

to the plugin section of UGENE's root `CMakeLists.txt`, then build with Qt
5.15.2 + MSVC x64 (same ABI as the prebuilt UGENE 53.1 binaries):

```bat
call D:\bin\Qt\qtdev_env.bat
cmake -S <ugene-source> -B <build-dir> -G Ninja -DCMAKE_BUILD_TYPE=Release ^
      -DQt5_DIR=D:\bin\Qt\5.15.2\msvc2019_64\lib\cmake\Qt5
cmake --build <build-dir> --target opencloning -j 8
```

The plugin descriptor and DLL are produced under `<build-dir>/dist/plugins/`:
`opencloning.plugin` and `opencloning.dll`. Copy both (and
`opencloning.license`) into `<UGENE>/plugins/`.

The release packages since v1.2.0 use this in-tree build: run
`scripts/build_ugene_source.cmd` (clean rebuild of all 2,984 UGENE targets,
about 25 minutes) and package with
`scripts/build_portable.py --force --ugene-build <build-dir>/dist`, which
installs every built executable, library and plugin and writes
`UGENE-BUILD-INFO.txt`.

A ready-made source tree for that build is branch
[`53.1-opencloning-plugin`](https://github.com/firewelly/ugene/tree/53.1-opencloning-plugin)
of [firewelly/ugene](https://github.com/firewelly/ugene) (tag `53.1` plus this
plugin and the `add_subdirectory` line):

```bash
git clone -b 53.1-opencloning-plugin https://github.com/firewelly/ugene
scripts\build_ugene_source.cmd D:\bin\ugene\build-full-53.1 <clone>
```

### Standalone against the prebuilt UGENE 53.1 portable

The Windows portable package ships a prebuilt `config/ugene_plugins/opencloning.dll`
built against the prebuilt UGENE 53.1 DLLs (`U2Core.dll`, `U2Gui.dll`,
`U2View.dll`, Qt 5.15.2, MSVC x64). To rebuild it without a full UGENE build:

1. Generate import libraries from the prebuilt DLLs (e.g. `dumpbin /exports`
   → `lib /def:U2Core.def /machine:x64 /out:U2Core.lib` for `U2Core`, `U2Gui`,
   `U2View`).
2. Compile `OpenCloningPlugin.cpp` and `OpenCloningGenBank.cpp` with
   `CMAKE_AUTOMOC ON`, include `UGENE/src/include` plus the `U2Core/U2Gui/U2View`
   source directories, define `QT_NO_DEBUG`, and link against Qt5 Core/Gui/Widgets
   plus the generated `U2Core.lib`, `U2Gui.lib`, `U2View.lib`.
3. Place the resulting `opencloning.dll` and a descriptor matching the
   in-tree `PluginDescriptor.cmake` output into `config/ugene_plugins/`:

```xml
<?xml version="1.0" encoding="iso-8859-1"?>
<ugene-plugin id="opencloning" version="53.1" ugene-version="53.1" qt-version="5.15.2">
    <name>OpenCloning integration</name>
    <plugin-vendor>OpenCloning portable</plugin-vendor>
    <plugin-mode>ui</plugin-mode>
    <library>opencloning.dll</library>
    <platform name="win" arch="64"/>
</ugene-plugin>
```

`scripts/build_portable.py` copies the artifacts from `config/ugene_plugins/`
into `UGENE/plugins/` when rebuilding the portable package.
