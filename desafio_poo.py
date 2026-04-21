from abc import ABC, abstractmethod
from datetime import datetime

class Cliente:
    def __init__(self,endereco):
        self.endereco = endereco
        self.contas = []

    def add_conta(self,conta):
        self.contas.append(conta)

    def realizar_transacao(self,conta,transacao):
        transacao.registrar(conta)

class PessoaFisica(Cliente):
    def __init__(self,nome,data_nasc,cpf,endereco):
        super().__init__(endereco)
        self.nome = nome
        self.data_nasc = data_nasc
        self.cpf = cpf
        
class Conta:
    def __init__(self,numero,cliente):
        self._saldo = 0
        self._numero = numero
        self._agencia = '0001'
        self._cliente = cliente
        self._historico = Historico()

    @classmethod
    def nova_conta(cls,cliente,numero):
        return cls(numero,cliente)
    
    @property
    def saldo(self):
        return self._saldo
    
    @property 
    def numero(self):
        return self._numero
    
    @property
    def agencia(self):
        return self._agencia
    
    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico
    
    def sacar(self,valor):
        saldo = self._saldo
        excedeu = valor > saldo

        if excedeu:
            print("saldo insuficiente")

        elif valor > 0:
            self._saldo -= valor
            print("saque realizado com sucesso")
            return True

        else:
            print("operação inválida")

        return False
    
    def depositar(self,valor):
        if valor > 0:
            self._saldo += valor
            print("depósito realizado com sucesso")

        else:
            print("operação inválida")
            return False
        
        return True
    
class ContaCorrente(Conta):
    def __init__(self, numero, cliente,limite=500,limite_saque=3):
        super().__init__(numero, cliente)
        self.limite = limite
        self.limite_saque = limite_saque

    def sacar(self,valor):
        numero_saques = len([transacao for transacao in self.historico.transacoes if transacao['tipo'] == Saque.__name__])

        excedeu_limite = valor > self.limite
        excedeu_saque = numero_saques > self.limite_saque

        if excedeu_limite:
            print("Operacao inválida: limite excedido")
            return False

        elif excedeu_saque:
            print("operação inválida: numero de saques excedido")
            return False

        else: 
            return super().sacar(valor)
    
    def __str__(self):
        cliente_nome = self.cliente.nome if self.cliente else "Sem titular"
        return f"""\
            Agência:\t {self.agencia}
            C/C: \t\t {self.numero}
            Titular: \t {cliente_nome}
        """
        
class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes
    
    def adicionar_transacao(self, transacao):
        self._transacoes.append(
            {
              "tipo": transacao.__class__.__name__,
              "valor": transacao.valor,
              "data": datetime.now().strftime  ("%d/%m/%Y,%H:%M:%S")
            }
        )

class Transacao(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def registrar(self,conta):
        pass

class Saque(Transacao):
    def __init__(self,valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor
    
    def registrar(self,conta):
        sucesso_transacao = conta.sacar(self.valor)

        if sucesso_transacao:
            conta.historico.adicionar_transacao(self)

class Deposito(Transacao):
    def __init__(self,valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        sucesso_transacao = conta.depositar(self.valor)

        if sucesso_transacao:
            conta.historico.adicionar_transacao(self)

def menu():
    men = """\n
    [d] = depositar
    [s] = sacar
    [e] = extrato
    [nc] = nova conta
    [lc] = listar contas
    [nu] = novo usuário
    [q] = sair
    """

    return input(men)
def filtrar_cliente(cpf,clientes):
    clientes_filtrados = [cliente for cliente in clientes if cliente.cpf == cpf]
    return clientes_filtrados[0] if clientes_filtrados else None

def recuperar_conta_cliente(cliente):
    if not cliente.contas:
        print("Cliente não possui conta")
        return 
    
    return cliente.contas[0]
    
def depositar(clientes):
    cpf = input("informe o CPF do cliente: ")
    cliente = filtrar_cliente(cpf,clientes)

    if not cliente:
        print("cliente não encontrado")
        return
    
    valor = float(input("informe o valor do depósito: "))
    transacao = Deposito(valor)

    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return
    
    cliente.realizar_transacao(conta,transacao)

def sacar(clientes):
    cpf = input("digite o cpf do cliente: ")
    cliente = filtrar_cliente(cpf,clientes)

    if not cliente:
        print("Cliente não encontrado")
        return
    
    valor = float(input("Informe o valor do saque: "))
    transacao = Saque(valor)

    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return
    
    cliente.realizar_transacao(conta,transacao)

def exibir_extrato(clientes):
    cpf = input("digite o cpf do cliente: ")
    cliente = filtrar_cliente(cpf,clientes)

    if not cliente:
        print("Cliente não encontrado")
        return
    
    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return
    
    transacoes = conta.historico.transacoes

    extrato = ""
    if not transacoes: 
        extrato = "Não foram realizadas transações"

    else: 
        for transacao in transacoes:
            extrato += f"\n{transacao['tipo']}:\n\t R$ {transacao['valor']:.2f}"

    print(extrato)

def criar_conta(numero_conta,clientes,contas):
    cpf = input("digite o cpf do cliente: ")
    cliente = filtrar_cliente(cpf,clientes)

    if not cliente:
        print("Cliente não encontrado")
        return
    
    conta = ContaCorrente.nova_conta(cliente= cliente, numero=numero_conta)
    contas.append(conta)
    cliente.contas.append(conta)

def listar_contas(contas):
    for conta in contas: 
        print(conta)

def criar_cliente(clientes):
    cpf = input("digite o cpf do cliente: ")
    cliente = filtrar_cliente(cpf,clientes)

    if cliente:
        print("Cliente já existe")
        return   
    
    nome = input("informe o nome: ")
    data_nascimento = input("informe a data de nascimento: ")
    endereco = input("informe o endereco: ")

    cliente = PessoaFisica(nome=nome,data_nasc=data_nascimento,cpf=cpf,endereco=endereco)
    clientes.append(cliente)

def main():

    clientes = []
    contas = []

    while True:
        opc = menu()

        if opc == 'd':
            depositar(clientes)

        elif opc == "s":
            sacar(clientes)

        elif opc == "e":
            exibir_extrato(clientes)

        elif opc == "nu":
            criar_cliente(clientes)

        elif opc == "nc":
            numero_conta = len(contas) + 1
            criar_conta(numero_conta,clientes,contas)

        elif opc == "lc":
            listar_contas(contas)

        elif opc == "q":
            break

        else:
            print("operação inválida. Tente novamente")

if __name__ == "__main__":
    main()

