# Capa de Persistencia y Validación ORM (`orm-pedidos-mariadb`)

Implementación de una capa de acceso a datos en Python utilizando **SQLModel** y **SQLAlchemy** sobre **MariaDB**, con separación de responsabilidades por paquetes, validación de reglas de negocio en los modelos y carga inicial idempotente.

## Arquitectura del proyecto

```text
orm-pedidos-mariadb/
├── app/
│   ├── __init__.py
│   └── main.py              # Punto de entrada e inicialización de la base de datos
├── bbdd/
│   ├── __init__.py
│   └── bbdd.py              # Conexión PyMySQL, engine SQLModel, sesiones y seeding idempotente
├── modelo/
│   ├── __init__.py
│   └── modelo.py            # Entidades ORM (Cliente, Pedido), relaciones y validadores Pydantic
├── Capturas/                # Evidencias de ejecución y esquema generado en MariaDB
├── .env.example             # Plantilla de variables de entorno
├── .gitignore
└── requirements.txt
```

## Modelo de datos y reglas de negocio

* **`Cliente` (`cliente`):** Clave primaria `NIF` (`VARCHAR(9)`), `nombre`, `apellidos`, `direccion` opcional y relación uno-a-muchos con `Pedido`. Incluye normalización automática de cadenas (`strip`, mayúsculas en NIF) mediante `@field_validator` de Pydantic.
* **`Pedido` (`pedido`):** Clave primaria autoincremental `id_pedido`, clave foránea `NIF_cliente` con integridad referencial (`ON UPDATE CASCADE`, `ON DELETE RESTRICT`) e `importe` (`DECIMAL(10, 2)`). Valida que el importe no sea negativo y lo redondea a dos decimales.

## Tecnologías

* **Lenguaje:** Python 3.12+
* **ORM y Validación:** SQLModel, SQLAlchemy, Pydantic
* **Base de Datos y Driver:** MariaDB / MySQL, PyMySQL
* **Configuración:** python-dotenv

## Instalación y ejecución

1. **Clonar el repositorio y crear el entorno virtual:**
   ```bash
   git clone [https://github.com/antonio-calle/orm-pedidos-mariadb.git](https://github.com/antonio-calle/orm-pedidos-mariadb.git)
   cd orm-pedidos-mariadb
   python -m venv venv
   source venv/bin/activate
   ```

2. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configurar variables de entorno:**
   ```bash
   cp .env.example .env
   # Edita .env con tus credenciales locales de MariaDB
   ```

4. **Crear esquema y poblar datos iniciales:**
   ```bash
   python -m app.main
   python -m bbdd.bbdd
   ```

