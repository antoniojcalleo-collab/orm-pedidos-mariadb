from bbdd.bbdd import inicializar_bbdd
import modelo.modelo  


def main() -> None:
    engine = inicializar_bbdd()
    print(f"Base de datos lista y conectada: {engine.url}")


if __name__ == "__main__":
    main()