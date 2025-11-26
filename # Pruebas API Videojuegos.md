# Pruebas API Videojuegos

## GET /api/juegos
```bash
curl http://127.0.0.1:8000/api/juegos
```

## POST /api/juegos
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"nombre":"Test","descripcion":"Test game","precio":9.99}' \
  http://127.0.0.1:8000/api/juegos
```

## PUT /api/juegos/1
```bash
curl -X PUT -H "Content-Type: application/json" \
  -d '{"precio":5.99}' \
  http://127.0.0.1:8000/api/juegos/1
```

## DELETE /api/juegos/1
```bash
curl -X DELETE http://127.0.0.1:8000/api/juegos/1
```