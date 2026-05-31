from fastapi import FastAPI, APIRouter
from pydantic import BaseModel
from uuid import uuid4

usuarios = {}
contas = {}


class Usuario:
    def __init__(self, nome, cpf):
        self.id = str(uuid4())
        self.nome = nome
        self.cpf = cpf


class Conta:
    def __init__(self, usuario_id):
        self.id = str(uuid4())
        self.usuario_id = usuario_id
        self.saldo = 0
        self.historico = []


class UsuarioCreate(BaseModel):
    nome: str
    cpf: str


class Deposito(BaseModel):
    valor: float


class Saque(BaseModel):
    valor: float


class Transferencia(BaseModel):
    destino_id: str
    valor: float


def criar_usuario(nome, cpf):
    for usuario in usuarios.values():
        if usuario.cpf == cpf:
            raise ValueError("CPF já cadastrado")

    usuario = Usuario(nome, cpf)
    usuarios[usuario.id] = usuario
    return usuario


def criar_conta(usuario_id):
    conta = Conta(usuario_id)
    contas[conta.id] = conta
    return conta


def depositar(conta_id, valor):
    conta = contas[conta_id]
    conta.saldo += valor
    conta.historico.append(f"Depósito de R$ {valor:.2f}")
    return conta


def sacar(conta_id, valor):
    conta = contas[conta_id]

    if valor > conta.saldo:
        raise ValueError("Saldo insuficiente")

    conta.saldo -= valor
    conta.historico.append(f"Saque de R$ {valor:.2f}")
    return conta


def transferir(origem_id, destino_id, valor):
    origem = contas[origem_id]
    destino = contas[destino_id]

    if valor > origem.saldo:
        raise ValueError("Saldo insuficiente")

    origem.saldo -= valor
    destino.saldo += valor

    origem.historico.append(
        f"Transferência enviada: R$ {valor:.2f}"
    )

    destino.historico.append(
        f"Transferência recebida: R$ {valor:.2f}"
    )


usuarios_router = APIRouter(prefix="/usuarios")
contas_router = APIRouter(prefix="/contas")


@usuarios_router.post("/")
async def novo_usuario(dados: UsuarioCreate):
    usuario = criar_usuario(dados.nome, dados.cpf)

    return {
        "id": usuario.id,
        "nome": usuario.nome
    }


@contas_router.post("/{usuario_id}")
async def nova_conta(usuario_id: str):
    conta = criar_conta(usuario_id)

    return {
        "conta_id": conta.id
    }


@contas_router.post("/{conta_id}/deposito")
async def realizar_deposito(conta_id: str, dados: Deposito):
    conta = depositar(conta_id, dados.valor)

    return {
        "saldo": conta.saldo
    }


@contas_router.post("/{conta_id}/saque")
async def realizar_saque(conta_id: str, dados: Saque):
    conta = sacar(conta_id, dados.valor)

    return {
        "saldo": conta.saldo
    }


@contas_router.post("/{conta_id}/transferencia")
async def realizar_transferencia(conta_id: str, dados: Transferencia):
    transferir(conta_id, dados.destino_id, dados.valor)

    return {
        "mensagem": "Transferência realizada"
    }


app = FastAPI(title="Banco API")

app.include_router(usuarios_router)
app.include_router(contas_router)
