---
name: la-liga-results
description: Despliega un HTML con los resultados de La Liga de fútbol española
version: 1.0.0
license: MIT
author: "abasedebien1977"
tags:
  - football
  - laliga
  - html
  - deploy
---

## Instructions

Esta skill genera una página HTML con los resultados y clasificación actualizados de La Liga española de fútbol, y la sirve localmente.

### When to Use

- Cuando quieras ver la clasificación actual de La Liga
- Cuando quieras compartir los resultados de La Liga en una página web
- Para desplegar un dashboard rápido con datos futbolísticos

### How to Use

```
Ejecuta la skill la-liga-results
```

O con opciones:

```
Ejecuta la skill la-liga-results con api_key=TU_API_KEY
```

## Examples

**Example 1:**
```
User: Ejecuta la skill la-liga-results con api_key=test
Agent: Generando HTML de La Liga...
       ✓ HTML generado en la-liga-results/index.html
       ✓ Servidor iniciado en http://localhost:8080
```

**Example 2:**
```
User: Muestra los resultados de La Liga
Agent: [usa la-liga-results para generar y mostrar el HTML]
```

## Dependencies

- Python 3.9+
- requests (pip install requests)
- API key de football-data.org (gratis en https://www.football-data.org/client/register)
