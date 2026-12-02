"""
Atividade Final - AED II - Rede Social

Faz a implementação de uma rede social utilizando as mais diversas estruturas e algoritmos de dados estudados durante a disciplina em uma única implementação.

Comandos aceitos:
    BUSCAR:
        Use BUSCAR @nome_usuario para procurar o usuário dentro da rede social

    COMUNIDADES:
        Use COMUNIDADES para listar as comunidades (do maior para o menor) e a quantidade de usuários isolados

    POSTS_ENTRE:
        Use POSTS_ENTRE data1 data2 (AAAA-MM-DD) para listar os posts do intervalo em ordem cronológica

    RANKING:
        Use RANKING para ver os 20 usuários com maior engajamento (seguidores x 2 + curtidas)
        
    SUGERIR:
        Use SUGERIR @usuario k (k é um número natural) para sugerir usuários para um outro usuário a partir de que ele segue

    TOP_SEGUIDOS:
        Use TOP_SEGUIDOS k (k é um número natural) para procurar os usuários mais seguidos até k
    
    TOP_CURTIDOS:
        Use TOP_CURTIDOS k (k é um número natural) para procurar os posts mais curtidos até k

    SAIR:
        Utilize para sair da aplicação
"""

import aedlib  # biblioteca base do projeto (obrigatória - não remova)
from rede_social import RedeSocial

def main():
    """Carrega os dados e executa os comandos da rede social."""

    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    # usuarios:   [id, usuario, nome, data_cadastro]
    # seguidores: [seguidor, seguido]
    # posts:      [id, autor, data, curtidas, texto]

    print(f"Usuários carregados:  {len(usuarios)}")
    print(f"Conexões carregadas:  {len(seguidores)}")
    print(f"Posts carregados:     {len(posts)}\n")

    rede = RedeSocial(usuarios, seguidores, posts)

    while True:
        try:
            comando = input("> ")
        except EOFError:
            break
        
        partes = comando.split()

        if not partes:
            continue

        match partes[0].upper():
            case "SAIR":
                break

            case "BUSCAR":
                if len(partes) < 2:
                    print("Comando inválido: insira o usuário que deseja buscar\n")
                    continue

                dados = rede.buscar(partes[1])
                if dados is None:
                    print(f"Usuário {partes[1]} não encontrado\n")
                else:
                    print(f"Nome: {dados[1]}")
                    print(f"Data de cadastro: {dados[2]}")
                    print(f"Seguindo: {dados[3]}")
                    print(f"Seguidores: {dados[4]}")
                    print(f"Posts: {dados[5]}\n")
                    
            case "COMUNIDADES":
                dados = rede.comunidades()

                print(f"Comunidades: {dados[1]}")        
                for posicao, tamanho in enumerate(dados[0], 1):
                    print(f"{posicao}. {tamanho} usuários")
                    
                print(f"Usuários isolados: {dados[2]}\n")

            case "POSTS_ENTRE":
                if len(partes) < 3 or not data_valida(partes[1]) or not data_valida(partes[2]):
                    print("Comando inválido: insira uma entrada válida\n")
                    continue

                inicio, fim = partes[1], partes[2]
                if fim < inicio:
                    inicio, fim = fim, inicio
                    print(f"Datas invertidas: considerando de {inicio} até {fim}")

                dados = rede.posts_entre(inicio, fim)
                if not dados:
                    print("Nenhum post nesse intervalo\n")
                    continue

                for p in dados:
                    print(f"{p[0]} — {p[1]} — {p[2]} curtidas — {p[3]}")
                print(f"Total: {len(dados)} posts\n")

            case "RANKING":
                for posicao, item in enumerate(rede.ranking(20), 1):
                    print(f"{posicao}. {item[0]} — {item[1]}")
                print()

            case "SUGERIR":
                if len(partes) < 3 or not partes[2].isdigit():
                    print("Comando inválido: insira o usuário e o número de sugeridos\n")
                    continue

                dados = rede.sugerir(partes[1], int(partes[2]))
                if dados is None:
                    print(f"Usuário {partes[1]} não encontrado\n")
                    continue
                if not dados:
                    print("Nenhuma sugestão para este usuário\n")
                    continue

                for posicao, item in enumerate(dados, 1):
                    print(f"{posicao}. {item[0]} — {item[1]} conexões em comum")
                print()

            case "TOP_CURTIDOS":
                if len(partes) < 2 or not partes[1].isdigit():
                    print("Comando inválido: insira o número de posts\n")
                    continue

                for posicao, item in enumerate(rede.top_curtidos(int(partes[1])), 1):
                    print(f"{posicao}. {item[0]} — {item[1]} curtidas — {item[2]} — {item[3]}")
                print()

            case "TOP_SEGUIDOS":
                if len(partes) < 2 or not partes[1].isdigit():
                    print("Comando inválido: insira o número de usuários\n")
                    continue

                for posicao, item in enumerate(rede.top_seguidos(int(partes[1])), 1):
                    print(f"{posicao}. {item[0]} — {item[1]} seguidores")
                print()

            case _:
                print("Comando inválido\n")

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

if __name__ == "__main__":
    main()
