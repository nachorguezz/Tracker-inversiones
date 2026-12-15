# Tracker de inversiones

Versión independiente del tracker de Muse para seguir en un mismo sitio:

- **Nextil** (`NXT.MC`)
- **Amper** (`AMP.MC`)
- **Cobas Internacional clase D** — ISIN `ES0119199018` (clase de referencia de partícipe normal)
- **MyInvestor Value clase C** — ISIN `ES0165243025`

Es una web estática sin dependencias: abre `index.html` o publícala con GitHub Pages.
Tus acciones/participaciones y precio medio se guardan solo en el `localStorage`
de tu navegador; no se suben al repositorio.

## Actualizar datos

```bash
python3 scripts/update.py
```

El script consulta el histórico público de Yahoo Finance para Nextil y Amper y
reescribe `data/latest.json`. Los fondos no cotizan en bolsa: su valor
liquidativo se mantiene en `data/funds.json` con su fecha, porque las gestoras
lo publican con retraso y sin una API pública estable. Edita ese fichero cuando
quieras refrescar un VL (fuentes habituales: Rankia MyPortfolio / Morningstar
para Cobas por ISIN, y la tabla de Andbank Wealth Management para MyInvestor
Value clase C). La web siempre muestra la fecha del VL.

En GitHub, el workflow `.github/workflows/update.yml` ejecuta la actualización
de lunes a viernes por la mañana y hace commit de `data/latest.json` si cambia.
Ten en cuenta que GitHub Actions usa UTC: ajusta el cron si quieres mantener
exactamente las 07:15 de Madrid todo el año (horario de verano/invierno).

## Probar

```bash
python3 -m unittest discover -s tests
python3 scripts/update.py --validate-only
```

## Aviso

Datos informativos, sin recomendación de compra o venta. Verifica siempre el
precio o valor liquidativo y su fecha en la fuente oficial antes de operar.
