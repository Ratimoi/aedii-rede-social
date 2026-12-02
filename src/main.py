"""
Atividade Final - AED II - Rede Social: API de consulta via linha de comando.

Cada consulta é uma única chamada no terminal, por exemplo:
    python src/main.py buscar @ana_silva
    python src/main.py top-seguidos 10 --json

Use "python src/main.py ajuda" para ver todos os comandos e parâmetros.
Código de saída: 0 em caso de sucesso, 1 em caso de erro.

As estruturas de dados ficam em rede_social.py e nos módulos de cada
estrutura; este arquivo cuida apenas da interface (argumentos e saída).
"""

import aedlib  # biblioteca base do projeto (obrigatória - não remova)
import sys
from rede_social import RedeSocial

def mostrar_ajuda():
    """
    Imprime os comandos da API, seus parâmetros e um exemplo de uso de cada um.

    Parâmetros:
        Nenhum.

    Retorno:
        None.

    Complexidade: O(1).
    """
    print("Uso: python src/main.py <comando> [parâmetros] [--json]\n")
    print("Comandos:")
    print("  buscar @usuario              dados do usuário (nome, cadastro, seguindo, seguidores, posts)")
    print("      ex.: python src/main.py buscar @ana_silva")
    print("  sugerir @usuario k           até k sugestões de quem seguir (amigos de amigos)")
    print("      ex.: python src/main.py sugerir @ana_silva 5")
    print("  comunidades                  comunidades (maior para menor) e usuários isolados")
    print("      ex.: python src/main.py comunidades")
    print("  posts-entre data1 data2      posts entre as datas (AAAA-MM-DD), em ordem cronológica")
    print("      ex.: python src/main.py posts-entre 2025-03-01 2025-03-31")
    print("  top-seguidos k               os k usuários com mais seguidores")
    print("      ex.: python src/main.py top-seguidos 10")
    print("  top-curtidos k               os k posts com mais curtidas")
    print("      ex.: python src/main.py top-curtidos 10")
    print("  ranking [--limite N]         ranking de engajamento (padrão: 20 primeiros)")
    print("      ex.: python src/main.py ranking --limite 20")
    print("  ajuda                        mostra esta mensagem")
    print("\nOpção:")
    print("  --json                       troca a saída legível por JSON válido")
    print("      ex.: python src/main.py top-seguidos 3 --json > saida.json")

def data_valida(texto):
    """
    Verifica se o texto está no formato de data AAAA-MM-DD.

    Parâmetros:
        texto (str): a data digitada pelo usuário.

    Retorno:
        True se o formato for válido, False caso contrário.

    Complexidade: O(1), pois o texto tem tamanho fixo (10 caracteres).
    """
    return (len(texto) == 10
            and texto[0:4].isdigit() and texto[4] == "-"
            and texto[5:7].isdigit() and texto[7] == "-"
            and texto[8:10].isdigit())

def para_json(valor):
    """
    Converte um valor Python em texto JSON.

    Não usa o módulo json nem dict, por causa das regras da seção 4.

    Parâmetros:
        valor (str, bool, int, None ou list): valor a converter.

    Retorno:
        Texto JSON correspondente (str).

    Complexidade: O(n), em que n é o tamanho total do valor.
    """
    if isinstance(valor, str):
        # escapa \ primeiro, senão ele "come" os \ que vamos adicionar depois
        texto = valor.replace("\\", "\\\\")
        texto = texto.replace('"', '\\"')
        texto = texto.replace("\n", "\\n")
        return '"' + texto + '"'

    # bool antes de int: em Python, True também é considerado int
    if isinstance(valor, bool):
        if valor:
            return "true"
        return "false"

    if isinstance(valor, int):
        return str(valor)

    if valor is None:
        return "null"

    # lista: converte cada item (recursão) e junta com vírgulas
    itens = []
    for item in valor:
        itens.append(para_json(item))
    return "[" + ", ".join(itens) + "]"

def objeto_json(pares):
    """
    Monta um objeto JSON ({...}) a partir de uma lista de pares.

    Parâmetros:
        pares (list): pares [chave, valor_ja_em_json].

    Retorno:
        Texto do objeto JSON (str).

    Complexidade: O(n), em que n é a quantidade de pares.
    """
    campos = []
    for par in pares:
        # par = [chave, valor_ja_em_json]
        campos.append(para_json(par[0]) + ": " + par[1])
    return "{" + ", ".join(campos) + "}"

def erro(mensagem):
    """
    Mostra uma mensagem de erro no stderr e encerra o programa com código 1.

    As mensagens vão para o stderr para não misturar com a saída
    (assim "--json > saida.json" grava só o JSON).

    Parâmetros:
        mensagem (str): texto explicando o erro.

    Retorno:
        Não retorna: encerra o programa com sys.exit(1).

    Complexidade: O(1).
    """
    print(f"Erro: {mensagem}", file=sys.stderr)
    sys.exit(1)


def main():
    """
    Lê os argumentos, executa o comando pedido e imprime o resultado.

    Sem argumentos ou com comando desconhecido, mostra a ajuda e sai com
    código 1. Com --json, a saída é JSON válido em vez de texto legível.
    """
    # Garante saída em UTF-8 (acentos e JSON válido) também no Windows,
    # inclusive ao redirecionar com "> saida.json".
    sys.stdout.reconfigure(encoding="utf-8")

    partes = sys.argv[1:]
    if not partes:
        mostrar_ajuda()
        sys.exit(1)

    usar_json = "--json" in partes
    if usar_json:
        partes.remove("--json")

    comando = partes[0].lower()
    if comando == "ajuda":
        mostrar_ajuda()
        sys.exit(0)

    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    # usuarios:   [id, usuario, nome, data_cadastro]
    # seguidores: [seguidor, seguido]
    # posts:      [id, autor, data, curtidas, texto]
    rede = RedeSocial(usuarios, seguidores, posts)

    match comando:
        case "buscar":
            if len(partes) < 2:
                erro("informe o usuário. Ex.: buscar @ana_silva")

            dados = rede.buscar(partes[1])
            if dados is None:
                erro(f"usuário {partes[1]} não encontrado")

            if usar_json:
                print(objeto_json([
                    ["usuario", para_json(dados[0])],
                    ["nome", para_json(dados[1])],
                    ["data_cadastro", para_json(dados[2])],
                    ["seguindo", para_json(dados[3])],
                    ["seguidores", para_json(dados[4])],
                    ["posts", para_json(dados[5])],
                ]))
            else:
                print(f"Nome: {dados[1]}")
                print(f"Data de cadastro: {dados[2]}")
                print(f"Seguindo: {dados[3]}")
                print(f"Seguidores: {dados[4]}")
                print(f"Posts: {dados[5]}")

        case "comunidades":
            dados = rede.comunidades()

            if usar_json:
                print(objeto_json([
                    ["comunidades", para_json(dados[1])],
                    ["tamanhos", para_json(dados[0])],
                    ["isolados", para_json(dados[2])],
                ]))
            else:
                print(f"Comunidades: {dados[1]}")
                for posicao, tamanho in enumerate(dados[0], 1):
                    print(f"{posicao}. {tamanho} usuários")
                print(f"Usuários isolados: {dados[2]}")

        case "posts-entre":
            if len(partes) < 3:
                erro("informe as duas datas. Ex.: posts-entre 2025-03-01 2025-03-31")
            if not data_valida(partes[1]) or not data_valida(partes[2]):
                erro("data mal formatada, use AAAA-MM-DD")

            inicio, fim = partes[1], partes[2]
            if fim < inicio:
                inicio, fim = fim, inicio
                # Aviso no stderr: não é erro, mas não pode sujar o JSON.
                print(f"Aviso: datas invertidas, considerando de {inicio} até {fim}", file=sys.stderr)

            dados = rede.posts_entre(inicio, fim)

            if usar_json:
                lista = []
                for p in dados:
                    lista.append(objeto_json([
                        ["data", para_json(p[0])],
                        ["autor", para_json(p[1])],
                        ["curtidas", para_json(p[2])],
                        ["texto", para_json(p[3])],
                    ]))
                print(objeto_json([
                    ["inicio", para_json(inicio)],
                    ["fim", para_json(fim)],
                    ["total", para_json(len(dados))],
                    ["posts", "[" + ", ".join(lista) + "]"],
                ]))
            else:
                if not dados:
                    print("Nenhum post nesse intervalo")
                for p in dados:
                    print(f"{p[0]} — {p[1]} — {p[2]} curtidas — {p[3]}")
                print(f"Total: {len(dados)} posts")

        case "ranking":
            limite = 20
            if "--limite" in partes:
                i = partes.index("--limite")
                if i + 1 >= len(partes) or not partes[i + 1].isdigit():
                    erro("use --limite N, com N número natural")
                limite = int(partes[i + 1])

            dados = rede.ranking(limite)

            if usar_json:
                lista = []
                for posicao, item in enumerate(dados, 1):
                    lista.append(objeto_json([
                        ["posicao", para_json(posicao)],
                        ["usuario", para_json(item[0])],
                        ["engajamento", para_json(item[1])],
                    ]))
                print("[" + ", ".join(lista) + "]")
            else:
                for posicao, item in enumerate(dados, 1):
                    print(f"{posicao}. {item[0]} — {item[1]}")

        case "sugerir":
            if len(partes) < 3:
                erro("informe o usuário e k. Ex.: sugerir @ana_silva 5")
            if not partes[2].isdigit():
                erro("k precisa ser um número natural")

            dados = rede.sugerir(partes[1], int(partes[2]))
            if dados is None:
                erro(f"usuário {partes[1]} não encontrado")

            if usar_json:
                lista = []
                for posicao, item in enumerate(dados, 1):
                    lista.append(objeto_json([
                        ["posicao", para_json(posicao)],
                        ["usuario", para_json(item[0])],
                        ["conexoes_em_comum", para_json(item[1])],
                    ]))
                print("[" + ", ".join(lista) + "]")
            else:
                if not dados:
                    print("Nenhuma sugestão para este usuário")
                for posicao, item in enumerate(dados, 1):
                    print(f"{posicao}. {item[0]} — {item[1]} conexões em comum")

        case "top-curtidos":
            if len(partes) < 2 or not partes[1].isdigit():
                erro("informe k como número natural. Ex.: top-curtidos 10")

            dados = rede.top_curtidos(int(partes[1]))

            if usar_json:
                lista = []
                for posicao, item in enumerate(dados, 1):
                    lista.append(objeto_json([
                        ["posicao", para_json(posicao)],
                        ["texto", para_json(item[0])],
                        ["curtidas", para_json(item[1])],
                        ["autor", para_json(item[2])],
                        ["data", para_json(item[3])],
                    ]))
                print("[" + ", ".join(lista) + "]")
            else:
                for posicao, item in enumerate(dados, 1):
                    print(f"{posicao}. {item[0]} — {item[1]} curtidas — {item[2]} — {item[3]}")

        case "top-seguidos":
            if len(partes) < 2 or not partes[1].isdigit():
                erro("informe k como número natural. Ex.: top-seguidos 10")

            dados = rede.top_seguidos(int(partes[1]))

            if usar_json:
                lista = []
                for posicao, item in enumerate(dados, 1):
                    lista.append(objeto_json([
                        ["posicao", para_json(posicao)],
                        ["usuario", para_json(item[0])],
                        ["seguidores", para_json(item[1])],
                    ]))
                print("[" + ", ".join(lista) + "]")
            else:
                for posicao, item in enumerate(dados, 1):
                    print(f"{posicao}. {item[0]} — {item[1]} seguidores")

        case _:
            print(f"Comando desconhecido: {partes[0]}\n", file=sys.stderr)
            mostrar_ajuda()
            sys.exit(1)


if __name__ == "__main__":
    main()
