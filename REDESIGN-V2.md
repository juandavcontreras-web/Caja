# PapelCalc 2.0 — Compact & Dynamic

La rama `redesign-v2` parte de `1f96674`. La aplicación conserva el archivo `index.html` como entrada, el manifiesto, los dos iconos y las rutas relativas para GitHub Pages. No requiere compilación. Este cambio no incluye un despliegue.

## Uso diario

| Área | Cambios |
| --- | --- |
| Calculadora | Teclas de 40, 45 o 48 px en escritorio según la densidad, pantalla reducida, accesos a productos frecuentes y respuesta inmediata al teclado. Se conservan las cuentas en espera y los borradores. |
| Caja y catálogo | Tarjetas de icono, nombre y precio base. Un producto sin precio invita a completar el importe en el recibo. Los tramos y promedios se aplican al seleccionar el producto. Se mantienen los alias, la entrada por texto y la búsqueda con cantidad. |
| Recibo y cobro | La cuenta suelta está junto al recibo. La selección de billetes, el faltante, el vuelto y el pago dividido se distinguen visualmente. Los importes de cobro se actualizan de inmediato. Solo las estadísticas interpolan valores. |
| Historial y estadísticas | Comparación del período filtrado, gráfica de acumulados, barras por intervalo, desglose por forma de pago y productos ordenados por unidades o importe. Al elegir una barra, un segmento o un producto se pueden abrir sus recibos. |
| Fiados | Saldo global, número de personas, antigüedad, movimientos, abonos y acceso a cuentas saldadas. El indicador de cartera se distingue de las ventas a crédito. |
| Clientes y facturación | El directorio permite buscar, crear y editar clientes sobre el mismo mapa de datos de las facturas. Los cambios en el directorio se aplican a futuros comprobantes. Siguen disponibles la vista previa, la numeración, el IVA y los tres formatos de salida. |
| Precios aprendidos | Edición de precios y alias, sugerencias, rangos para precios variables, tramos, confianza y restauración de productos. |
| Cierre de caja | Al cambiar la fecha se desactiva la salida hasta recibir el nuevo resumen. Una respuesta anterior no puede sustituir el último día elegido. |
| Ajustes | Escala inicial del 100 % y densidad normal, con opciones compacta y amplia. Se respetan las preferencias de escala y tema ya guardadas en cada navegador. |

En móvil, **Más** abre Clientes, Precios y Ajustes. **Ver pago** e **Ir al cobro** desplazan la pantalla al bloque de pago. En escritorio se conservan Alt + 1 a 6 y se añade Alt + 7 para Clientes. El botón del teclado muestra la lista de atajos.

## Cómo leer los indicadores

- Se excluyen las ventas anuladas. Se conservan en el detalle y en el recuento de anulaciones. Cada pago dividido cuenta como una transacción y aporta a cada medio únicamente su parte.
- El ticket promedio sigue el redondeo de la aplicación. Los pagos digitales agrupan Nequi, Daviplata y transferencias. Los abonos de fiados se contabilizan aparte en el cierre.
- Hoy se compara con ayer hasta la misma hora del dispositivo. Ayer se compara con anteayer completo. Los intervalos de 7 y 30 días y los personalizados toman el bloque anterior de la misma duración. Si acaban hoy se aplica el mismo corte horario al último día anterior. Este mes se compara con los días equivalentes del mes anterior, hasta su último día disponible.
- Se aplica la misma búsqueda y los mismos filtros de ventas a ambos períodos. El indicador **Fiados pendientes** siempre corresponde a la cartera global al cierre de cada período. Suma los saldos positivos por persona según movimientos vigentes. Las anulaciones se excluyen de ambos cortes. Los movimientos anulados sin fecha de anulación no permiten reconstruir el saldo que se veía antes de anularlos.
- Con una base anterior de cero se muestra **Sin base** si existe valor actual y **Sin cambios** si ambos son cero. Una caída a cero desde una base positiva da una disminución del 100 %. En cartera, una reducción del saldo se marca en verde. Si solo se dispone de una lectura incompleta de caché se avisa y se evita expresar una variación como confirmada.
- El ranking usa las líneas de ventas con productos. Sus importes corresponden a cantidad por precio unitario antes del descuento global. El detalle muestra el total de cada recibo completo. Las ventas rápidas siguen separadas.

## Código y datos

Se sustituyeron las capas superpuestas de estilos por una hoja integrada con variables comunes. La versión original repetía reglas del menú, teclado, grilla y cobro, además de varias definiciones de la paleta. Se conservaron los 152 identificadores estáticos originales. Se acotó el selector de ajustes para evitar que escribiera valores en las teclas de la calculadora y en las líneas del recibo.

No cambian la configuración de Firebase, las rutas de documentos, el proveedor de Google, las reglas ni las claves de almacenamiento de ventas y borradores. La interfaz informa del modo local, de operaciones pendientes, de errores y de la falta de red. La cola de escrituras y la persistencia de Firestore siguen a cargo del SDK.

`sw.js` permite reabrir la interfaz tras una primera carga correcta en HTTPS o localhost y la activación del trabajador. Solo trata la entrada, el manifiesto, los iconos y las versiones fijas de los scripts de Firebase y jsPDF. No almacena consultas, sesiones ni registros de caja en esa caché. La disponibilidad sin conexión de datos y PDF depende de que se hayan cargado antes. Una primera autenticación de Google requiere conexión. El modo local es independiente de la cuenta compartida.

## Verificación realizada

Se usó Chromium con datos ficticios aislados. Las pruebas de integración sustituyeron el proveedor de identidad y Firestore por simulaciones. No se crearon registros de prueba en producción.

| Prueba | Resultado |
| --- | --- |
| Catálogo a 1366 × 768 | En la misma sesión de prueba y con la escala inicial de cada versión, el original mostraba 4 tarjetas completas en 2 columnas. La versión nueva mostró 17 en 5 columnas, de aproximadamente 113 px. |
| Adaptación | Se midieron las 7 vistas en 12 tamaños entre 320 × 640 y 1920 × 1080, 3 densidades y escalas de 100 % y 120 %. Se corrigieron el solapamiento en tableta y el desbordamiento del recibo a ancho mínimo. Se revisaron visualmente ambos temas. |
| Operación | Pasaron aritmética, porcentajes, deshacer, F2, F3, F4, F8, F9, cambio de cuentas, borradores, precio aprendido, tramos, precio variable, redondeo, descuentos, validación de efectivo, pagos divididos y corrección de pago. |
| Documentos | Se generaron y leyeron los PDF de 58 mm, 80 mm, carta y cierre. Se comprobó la conservación de número al reemitir, el autocompletado de clientes, la vista con IVA, la llamada a impresión simulada, el CSV y la copia y restauración JSON. |
| Fiados | Pasaron abono inicial, pago parcial, anulación del pago, liquidación, deuda independiente y cálculo de efectivo en el cierre. |
| Estadísticas | Con un reloj fijo a las 15:30, se compararon $ 110.000 de hoy con $ 50.000 de ayer al corte. Se excluyó una venta posterior de $ 300.000. La variación fue +120 %. El cierre mostró $ 18.000 en efectivo, compuestos por $ 15.000 de ventas y $ 3.000 de abonos. También se probaron períodos sin ventas, filtros, detalle de gráficas, un rango superior a 400 días y movimiento reducido. |
| Conectividad | Se simularon inicio de sesión, persistencia, escrituras pendientes, reconexión, reintento y cambio rápido de rango. En localhost se detuvo el servidor y se recargó sin red después de activar la caché. Se recuperó una venta local tras otra recarga. |

### Prueba reproducible

`tests/regresion.py` incluye un subconjunto de las comprobaciones. Usa un navegador temporal, intercepta todas las solicitudes, bloquea el trabajador de servicio y solo permite el HTML de la copia local. Desde la raíz del repositorio, con Python y Playwright para Chromium disponibles, se ejecuta con `python tests/regresion.py`. Para preparar un entorno de pruebas se pueden usar `python -m pip install playwright` y `python -m playwright install chromium`.

### Revisión manual antes de autorizar una publicación

1. Verificar la entrada, salida y redirección reales de Google en un dominio autorizado, junto con los permisos de propietario y miembro.
2. En un entorno de ensayo aislado, cotejar las escrituras y la recuperación de la cola de Firestore después de desconectar, cerrar y reabrir el navegador. Comprobar el trabajo en dos equipos. La versión conserva la estrategia original de lectura y escritura.
3. Comprobar márgenes, corte y legibilidad en las impresoras reales de 58 y 80 mm y en carta. Revisar el flujo de impresión del sistema operativo.
4. Comprobar la instalación y la actualización del trabajador de servicio bajo el subdirectorio previsto de GitHub Pages, además del teclado táctil y la descarga en los dispositivos utilizados en caja.
