Artículo 59. Informe Mensual. El informe mensual contemplado en el artículo 33 de la Ley núm. 184-17 deberá ser presentado al Instituto Dominicano de las Telecomunicaciones (INDOTEL) por las prestadoras de servicios de telecomunicaciones dentro de los cinco (5) días hábiles siguientes a la finalización de cada mes.

Párrafo. Para la presentación de las informaciones específicamente mencionadas en el párrafo del artículo 33 de la Ley núm. 184-17 se seguirán los siguientes parámetros:

Cada archivo se denominará de la siguiente manera: CDR_OOOO CCCC_TYP_AAAAMMDD.txt

Tabla 1. Nomenclatura

Acrónimo

Significado

CDR

TZ CCCC OOOO TYP

AAAAMMDD

Registro de Duración de la llamada (Call Detailed Record)

Zona horaria (Time Zone)

Código asignado al país (Country Code)

Código asignado al operador (Operator Code)

Será NAT para el tráfico nacional y INT para el internacional.

Fecha de la primera llamada en el archivo

Los archivos deben ser presentados en formato comprimido.

Formato de archivo. Cada archivo contendrá 3 tipos de registros: encabezamiento, contenido y seguimiento. Todos los registros estarán alineados en la parte izquierda, comenzarán con un código que identifique el tipo de registro y terminarán con un retorno de carro /salto de línea (CR/LF) al final de cada registro.

Encabezado. Sólo habrá un registro de encabezado por archivo en este formato:

Ejemplo: HDR1 AAAAMMDDaaaammdd Tabla 1. Registro de encabezado

Campo

Descripción

HDR1:

Tipo de encabezado del registro

AAAAMMDD Fecha de la primera llamada en el archivo en el formato AAAAMMDD

Aaaammdd

Fecha de la última llamada en el archivo en el formato AAAAMMDD

Caracteres aceptados A-Z 0-9 0-9

0-9

Todas las llamadas durante los días AAAAMMDD y aaaammdd deben incluirse en los archivos.

Contenido. Cada uno de estos registros contendrá información acerca de una única llamada incluyendo los siguientes campos separados por comas

Ejemplo: REG1:20071012,231012,BGT01,RFT30,345,42423222,54534324

Tabla 2 Registro del contenido

Campo

Descripción

Caracteres aceptados

REG1:

Tipo de registro REG1

A-Z 0-9

Fecha

Fecha de la llamada en el formato 0-9 AAAAMMDD

Tiempo

La hora de la llamada en formato 0-9 HHMMSS en zona horaria local

TGIN

Nombre del grupo de enlaces entrantes (Trunk Group In)

A-Z 0-9 - _

TGOUT

Nombre del grupo de enlaces salientes (Trunk Group Out)

A-Z 0-9 - _

Duración de la Duración de la llamada, en

0-9

llamada.

segundos.

GNC

Número llamante (Calling Number) 0-9 # +

CLD

Número llamado (Called Number) 0-9 # +

Hash GNC

Hash del Número llamante (Calling

Number)

md5 or Sha256

Hash CLD

Hash del Número llamado (Called

Number)

md5 or Sha256

Registro de control. Este será el último registro en el archivo y será un número con el total de las llamadas contenidas en el archivo.

Tabla 3. Registro de control

Ejemplo TRL1:432422

Campo TRL1: NN

Descripción

Tipo de registro de control Número de llamadas en el archivo

Caracteres aceptados A-Z 0-9 0-9

La información anteriormente citada será incluida en el informe mensual junto al resto de informaciones mencionadas en el artículo 33 de la Ley núm. 184-17, que establece el Sistema Nacional de Atención a Emergencias y Seguridad 9-1-1.
