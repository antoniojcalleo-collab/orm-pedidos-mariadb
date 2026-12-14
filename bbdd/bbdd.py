import os
from urllib.parse import quote_plus
from dotenv import load_dotenv
import pymysql
from sqlmodel import Session, SQLModel, create_engine

load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "gestión_pedido")


def crear_base_de_datos() -> None:
    """Crea la base de datos en el servidor si no existe."""
    conn = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        charset="utf8mb4",
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
        conn.commit()
    finally:
        conn.close()


def obtener_engine():
    """Devuelve el engine de SQLModel conectado mediante PyMySQL."""
    password_encoded = quote_plus(DB_PASSWORD)
    database_url = (
        f"mysql+pymysql://{DB_USER}:{password_encoded}"
        f"@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
    )
    return create_engine(database_url, echo=True)


def inicializar_bbdd():
    """Crea la base de datos y las tablas definidas en los modelos."""
    from modelo.modelo import Cliente, Pedido  # noqa: F401

    crear_base_de_datos()
    engine = obtener_engine()
    SQLModel.metadata.create_all(engine)
    return engine


def obtener_sesion(engine=None) -> Session:
    """Abre una sesión de SQLModel sobre el engine indicado o el configurado."""
    target_engine = engine if engine is not None else obtener_engine()
    return Session(target_engine)


from decimal import Decimal
from sqlmodel import Session, select
from modelo.modelo import Cliente, Pedido


def poblar_datos_iniciales(engine=None) -> None:
    """Inserta los clientes y pedidos indicados via ORM evitando duplicados."""
    target_engine = engine if engine is not None else obtener_engine()

    clientes = [
        Cliente(
            NIF="12345678Z",
            nombre="Juan",
            apellidos="Pérez García",
            direccion="Calle Mayor 10, 28013 Madrid",
        ),
        Cliente(
            NIF="87654321T",
            nombre="María",
            apellidos="López Rodríguez",
            direccion="Avenida de la Libertad 25, 08001 Barcelona",
        ),
        Cliente(
            NIF="11223344K",
            nombre="Carlos",
            apellidos="Martín Sánchez",
            direccion="Plaza de España 5, 41001 Sevilla",
        ),
        Cliente(
            NIF="99887766L",
            nombre="Ana",
            apellidos="Gómez Fernández",
            direccion="Calle Colón 12, 46004 Valencia",
        ),
    ]

    pedidos = [
        Pedido(NIF_cliente="99887766L", importe=Decimal("45.50")),
        Pedido(NIF_cliente="99887766L", importe=Decimal("120.00")),
        Pedido(NIF_cliente="99887766L", importe=Decimal("89.99")),
        Pedido(NIF_cliente="99887766L", importe=Decimal("15.75")),
        Pedido(NIF_cliente="99887766L", importe=Decimal("200.50")),
        Pedido(NIF_cliente="99887766L", importe=Decimal("55.20")),
        Pedido(NIF_cliente="12345678Z", importe=Decimal("30.00")),
        Pedido(NIF_cliente="12345678Z", importe=Decimal("42.50")),
        Pedido(NIF_cliente="12345678Z", importe=Decimal("18.90")),
        Pedido(NIF_cliente="87654321T", importe=Decimal("65.00")),
        Pedido(NIF_cliente="87654321T", importe=Decimal("99.95")),
        Pedido(NIF_cliente="87654321T", importe=Decimal("12.30")),
        Pedido(NIF_cliente="11223344K", importe=Decimal("210.00")),
        Pedido(NIF_cliente="11223344K", importe=Decimal("54.40")),
        Pedido(NIF_cliente="11223344K", importe=Decimal("33.15")),
    ]

    with Session(target_engine) as session:
        for cliente in clientes:
            if session.get(Cliente, cliente.NIF) is None:
                session.add(cliente)
        session.commit()

        # Solo inserta los 15 pedidos si la tabla pedido aún está vacía
        if session.exec(select(Pedido)).first() is None:
            session.add_all(pedidos)
            session.commit()

if __name__ == "__main__":
    eng = inicializar_bbdd()
    poblar_datos_iniciales(eng)
