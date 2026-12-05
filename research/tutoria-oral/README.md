# ¿Cuándo puede un escolar resolver un ejercicio sin ayuda?

**Protocolo piloto en preparación · 4 de diciembre de 2026 · versión 0.1**

El estudio propone examinar si la conversación durante una práctica de matemáticas en español ayuda a anticipar la primera elección independiente de un escolar. Dos llamadas al mismo modelo reciben la misma ficha del ejercicio. Una recibe además los turnos previos del tutor y del escolar. Se compararán los errores de los dos pronósticos y se informará cuántos escolares pudieron aportar una comparación válida.

Se prevé invitar a 30 escolares de primero y segundo de primaria. Las comprobaciones disponibles emplean sesiones ficticias. La validación docente, la revisión ética y la recogida de datos están pendientes.

- [Protocolo completo (PDF)](https://github.com/meet-aule/aule-docs/releases/download/tutoria-oral-v0.1/protocolo-springer.pdf)
- [Seis ejercicios y hoja de revisión docente (PDF)](https://github.com/meet-aule/aule-docs/releases/download/tutoria-oral-v0.1/banco-docente.pdf)
- [Fuentes y materiales para la plantilla Springer (ZIP)](https://github.com/meet-aule/aule-docs/releases/download/tutoria-oral-v0.1/fuentes-tutoria-oral.zip)
- [Verificación de las referencias](verificacion-bibliografica.csv) y [registro de búsqueda](busqueda/)
- [Observaciones de revisión y respuesta](respuesta-al-jurado.csv)

## Reproducir el análisis sintético

Desde esta carpeta, con Python 3.10 o posterior, ejecutar las órdenes siguientes. El último ensayo usa un receptor HTTP local y guarda seis peticiones ficticias con sus huellas.

```sh
python3 comprobar-ejemplo.py
python3 material/comprobar-corte.py
python3 material/simular-cobertura.py
python3 material/ensayar-envio.py --archivo capturas-sinteticas.json
```

El ejemplo de seis sesiones da una cobertura de 3/6 y una diferencia media de Brier por escolar de −0,0375. Al retirar un escolar, la diferencia puede cambiar de signo. El protocolo describe esa limitación. El [ensayo de aceptación](material/ensayo-de-campo.md) documenta las pruebas que faltan en el sistema de campo.

## Compilar o editar el manuscrito

El ZIP de la versión incluye los PDF de las figuras y los dos instrumentos docentes. Para usarlo en Overleaf, abrir una copia de la plantilla **Springer Nature LaTeX** v3.1, conservar sus archivos oficiales, copiar encima los contenidos del ZIP, elegir `main.tex` y compilar con pdfLaTeX. La plantilla y sus términos se obtienen de [Springer Nature](https://www.springernature.com/gp/authors/campaigns/latex-author-support).

Para compilar desde el repositorio, copiar `sn-jnl.cls` y `sn-apacite.bst` de esa misma plantilla a esta carpeta. Con TeX Live, latexmk, librsvg y Python con Matplotlib, ejecutar lo siguiente.

```sh
python3 material/generar-cobertura.py
rsvg-convert --format pdf --output secuencia.pdf secuencia.svg
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
(cd material && latexmk -pdf banco-docente.tex ficha-docente.tex)
```

El proyecto LaTeX, las pruebas y los instrumentos se pueden revisar de manera independiente. Los archivos de la plantilla Springer y las publicaciones citadas conservan sus propias condiciones de uso.
