from app import __version__


def test_health_ok(client_factory):
    response = client_factory(db_ok=True).get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "database": "ok",
        "telegram": "off",
        "version": __version__,
    }


def test_health_sin_base_de_datos_devuelve_503(client_factory):
    response = client_factory(db_ok=False).get("/health")
    assert response.status_code == 503
    assert response.json()["database"] == "error"


def test_health_informa_del_estado_del_bot(client_factory):
    class Bot:
        status = "error"

        async def stop(self) -> None:
            pass

    client = client_factory(db_ok=True)
    client.app.state.telegram = Bot()
    response = client.get("/health")
    # Sin conexión con Telegram el servicio sigue vivo: lo dice, pero no devuelve error.
    assert response.status_code == 200
    assert response.json()["telegram"] == "error"


def test_sin_documentacion_fuera_de_desarrollo(client_factory):
    client = client_factory(db_ok=True)
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404
