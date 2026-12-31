# EFI de OpenCore para la HP 15-ef2xxx (Ryzen 7 5700U), macOS Tahoe

[English](README.md) | **Español** | [Cambios](CHANGELOG.md)

Es la EFI que uso en mi portátil, sin mis números de serie. Un solo comando descarga cada componente de su autor, lo comprueba y crea números de serie nuevos para ti.

## ¿Sirve para tu portátil?

Está hecha para este hardware:

| Parte | La mía |
|---|---|
| Portátil | HP 15-ef2xxx, placa `887A` |
| Procesador | Ryzen 7 5700U (8 núcleos), Radeon integrada `1002:164C` |
| WiFi y Bluetooth | Realtek RTL8852AE (`10EC:A85A`, `0BDA:385A`) |
| Audio | Realtek ALC236 |
| macOS | Tahoe 26.7.5, OpenCore 1.0.9 |

**Con otro hardware, no la uses tal cual.** El número de núcleos, el mapa USB, los archivos ACPI y el layout de audio son de este portátil. Úsala como referencia o crea tu propia EFI con [OpCore Simplify ES](https://github.com/tonyreeldev/OpCore-Simplify-ES).

## Qué funciona

| Funciona | No funciona | Sin probar |
|---|---|---|
| Gráficos (Metal 3), brillo | Reposo: no despierta | Lector de tarjetas SD |
| WiFi, Bluetooth | AirDrop | |
| Altavoces, auriculares y su micrófono | Tiempo restante de batería | |
| Cámara, teclado, touchpad | | |
| Imagen y sonido por HDMI (4K a 60 Hz en un televisor, duplicada y extendida) | | |
| Los tres puertos USB (dos USB-A y un USB-C) a 5 Gb/s | | |
| Adaptador de red USB (Realtek RTL8153, 1 Gb/s) | | |

El micrófono interno también funciona, pero su driver se instala en macOS, no en la EFI: mira la [guía de audio](https://github.com/tonyreeldev/ryzen-5700u-hackintosh-graphics/blob/main/AUDIO.es.md).

## Crea tu EFI

Necesitas Python 3.8 o posterior en Windows, macOS o Linux. Yo solo he ejecutado el script en macOS.

1. Descarga este repositorio: **Code → Download ZIP**, y descomprímelo.
2. Abre una terminal en esa carpeta y ejecuta `python3 build_efi.py` (en Windows, `py build_efi.py`).
3. Tu EFI quedará en `output/EFI`.
4. Copia esa carpeta `EFI` a la partición EFI de una **memoria USB** y pruébala desde ahí. Desactiva Secure Boot en la BIOS.
5. Pásala al disco interno solo cuando funcione. Guarda una copia de la EFI que tenías.

El script no escribe en la partición EFI de ningún disco.

## Números de serie

El script los crea con `macserial`, la herramienta incluida en OpenCore: número de serie, serie de la placa, UUID y ROM. Son nuevos cada vez que lo ejecutas, así que **ejecútalo una vez y guarda el resultado**. Si más adelante actualizas tu EFI, copia tus números del `config.plist` anterior (`PlatformInfo → Generic`).

Antes de iniciar sesión en iCloud, escribe el número de serie en la [página de cobertura de Apple](https://checkcoverage.apple.com). Si pertenece a una Mac real, crea otro. Los números generados no garantizan que iMessage o FaceTime funcionen.

No publiques tu carpeta `output`: contiene tus números.

## Después de instalar macOS

Aplica los dos ajustes gráficos de mi [guía de gráficos](https://github.com/tonyreeldev/ryzen-5700u-hackintosh-graphics/blob/main/README.es.md#dos-ajustes-que-sigo-usando). Sin ellos tuve cuelgues con video.

## Conviene saber

- **Seguridad:** esta EFI desactiva parte de la Protección de Integridad del Sistema (`csr-active-config` `030A0000`) y usa AMFIPass. Los drivers lo necesitan.
- **Menú de arranque:** usa el menú de texto de OpenCore. Mi portátil tiene un tema, y es el único cambio aparte de los números de serie. No he arrancado este paquete exacto.
- **WiFi:** AirPort_RTW89 0.8.0 cuelga macOS con esta tarjeta cuando intenta iniciar AirDrop. El script cambia 6 bytes para evitarlo.
- **Adaptadores de red USB:** el driver de WiFi necesita un `IOSkywalkFamily` antiguo, y el driver de Apple para estos adaptadores se cierra con él. `ECM-Override`, de OpenCore Legacy Patcher, hace que macOS use el driver anterior. Con AMD, macOS 26 puede entonces dar un kernel panic `now >= *pkt_enq_time` al enviar datos, así que añadí también un parche del kernel, basado en el de [thanhnndev](https://github.com/thanhnndev/ga403wm-hackintosh). El mío usa un patrón más largo porque el original coincide en dos sitios del kernel de 26.7.5. Medí 950–980 Mb/s de bajada, pero lo he probado poco tiempo y el adaptador muestra errores al subir datos. Tras actualizar macOS, vuelve a probar el adaptador antes de confiar en él.
- **Archivos exactos:** `sources.json` lista cada descarga y su SHA-256. El script se detiene si un archivo no es el que yo probé.

## Gracias

A Acidanthera, Dortania, AMD OSX, ChefKiss, steve12311, FranciumOS, Nguyen12345tt, VoodooI2C, USBToolBox, RattletraPM, 1Revenger1, thanhnndev y lzhoang2801. Cada componente conserva su propia licencia. Mi script y mis notas usan la [licencia BSD de 3 cláusulas](LICENSE).

Sin relación con Apple ni HP. Úsala bajo tu responsabilidad.
