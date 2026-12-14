
from sqlalchemy import Column, ForeignKey, Integer, Numeric, String
from decimal import Decimal
from typing import Optional
from pydantic import field_validator
from sqlmodel import Field, Relationship, SQLModel


class Cliente(SQLModel, table=True):
    __tablename__ = "cliente"

    NIF: str = Field(
        sa_column=Column("NIF", String(9), primary_key=True, nullable=False)
    )
    nombre: str = Field(
        sa_column=Column("nombre", String(50), nullable=False)
    )
    apellidos: str = Field(
        sa_column=Column("apellidos", String(50), nullable=False)
    )
    direccion: Optional[str] = Field(
        default=None,
        sa_column=Column("direccion", String(100), nullable=True),
    )

    pedidos: list["Pedido"] = Relationship(back_populates="cliente")

    @field_validator("NIF", mode="before")
    @classmethod
    def normalizar_nif(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip().upper()
        if not v or len(v) > 9:
            raise ValueError("El NIF es obligatorio y debe tener como máximo 9 caracteres.")
        return v

    @field_validator("nombre", "apellidos", mode="before")
    @classmethod
    def validar_texto_obligatorio(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip()
        if not v:
            raise ValueError("Este campo no puede estar vacío.")
        return v

    @field_validator("direccion", mode="before")
    @classmethod
    def normalizar_direccion(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        if isinstance(v, str):
            v = v.strip()
            return v if v else None
        return v


class Pedido(SQLModel, table=True):
    __tablename__ = "pedido"

    id_pedido: Optional[int] = Field(
        default=None,
        sa_column=Column("id_pedido", Integer, primary_key=True, autoincrement=True, nullable=False),
    )
    NIF_cliente: str = Field(
        sa_column=Column(
            "NIF_cliente",
            String(9),
            ForeignKey("cliente.NIF", onupdate="CASCADE", ondelete="RESTRICT"),
            nullable=False,
        )
    )
    importe: Optional[Decimal] = Field(
        default=None,
        sa_column=Column("importe", Numeric(10, 2), nullable=True),
    )

    cliente: Optional[Cliente] = Relationship(back_populates="pedidos")

    @field_validator("NIF_cliente", mode="before")
    @classmethod
    def normalizar_nif_cliente(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip().upper()
        if not v or len(v) > 9:
            raise ValueError("NIF_cliente es obligatorio y debe tener como máximo 9 caracteres.")
        return v

    @field_validator("importe", mode="before")
    @classmethod
    def validar_importe(cls, v: Optional[Decimal | float | int | str]) -> Optional[Decimal]:
        if v is None or v == "":
            return None
        valor = Decimal(str(v))
        if valor < Decimal("0.00"):
            raise ValueError("El importe no puede ser negativo.")
        return valor.quantize(Decimal("0.01"))