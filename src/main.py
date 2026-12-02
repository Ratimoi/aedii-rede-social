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

def main():
    """Carrega os dados e executa os comandos da rede social."""
    
    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    # usuarios:   [id, usuario, nome, data_cadastro]
    # seguidores: [seguidor, seguido]
    # posts:      [id, autor, data, curtidas, texto]

    partes = sys.argv[1:]
    if not partes:
        mostrar_ajuda()
        sys.exit(1)

    rede = RedeSocial(usuarios, seguidores, posts)

    match partes[0].lower():
        case "ajuda":
            mostrar_ajuda()

        case "buscar":
            if len(partes) < 2:
                print("Comando inválido: insira o usuário que deseja buscar\n")
                sys.exit(1)

            dados = rede.buscar(partes[1])
            if dados is None:
                print(f"Usuário {partes[1]} não encontrado\n")
                sys.exit(1)
            else:
                print(f"Nome: {dados[1]}")
                print(f"Data de cadastro: {dados[2]}")
                print(f"Seguindo: {dados[3]}")
                print(f"Seguidores: {dados[4]}")
                print(f"Posts: {dados[5]}\n")
                
        case "comunidades":
            dados = rede.comunidades()

            print(f"Comunidades: {dados[1]}")        
            for posicao, tamanho in enumerate(dados[0], 1):
                print(f"{posicao}. {tamanho} usuários")
                
            print(f"Usuários isolados: {dados[2]}\n")

        case "posts-entre":
            if len(partes) < 3 or not data_valida(partes[1]) or not data_valida(partes[2]):
                print("Comando inválido: insira uma entrada válida\n")
                sys.exit(1)

            inicio, fim = partes[1], partes[2]
            if fim < inicio:
                inicio, fim = fim, inicio
                print(f"Datas invertidas: considerando de {inicio} até {fim}")

            dados = rede.posts_entre(inicio, fim)
            if not dados:
                print("Nenhum post nesse intervalo\n")

            for p in dados:
                print(f"{p[0]} — {p[1]} — {p[2]} curtidas — {p[3]}")
            print(f"Total: {len(dados)} posts\n")

        case "ranking":
            limite = 20
            if "--limite" in partes:
                i = partes.index("--limite")
                if i + 1 >= len(partes) or not partes[i + 1].isdigit():
                    print("Comando inválido: use --limite N (N número natural)\n")
                    sys.exit(1)
                limite = int(partes[i + 1])
            for posicao, item in enumerate(rede.ranking(limite), 1):
                print(f"{posicao}. {item[0]} — {item[1]}")
            print()

        case "sugerir":
            if len(partes) < 3 or not partes[2].isdigit():
                print("Comando inválido: insira o usuário e o número de sugeridos\n")
                sys.exit(1)

            dados = rede.sugerir(partes[1], int(partes[2]))
            if dados is None:
                print(f"Usuário {partes[1]} não encontrado\n")
                sys.exit(1)
            if not dados:
                print("Nenhuma sugestão para este usuário\n")

            for posicao, item in enumerate(dados, 1):
                print(f"{posicao}. {item[0]} — {item[1]} conexões em comum")
            print()

        case "top-curtidos":
            if len(partes) < 2 or not partes[1].isdigit():
                print("Comando inválido: insira o número de posts\n")
                sys.exit(1)

            for posicao, item in enumerate(rede.top_curtidos(int(partes[1])), 1):
                print(f"{posicao}. {item[0]} — {item[1]} curtidas — {item[2]} — {item[3]}")
            print()

        case "top-seguidos":
            if len(partes) < 2 or not partes[1].isdigit():
                print("Comando inválido: insira o número de usuários\n")
                sys.exit(1)

            for posicao, item in enumerate(rede.top_seguidos(int(partes[1])), 1):
                print(f"{posicao}. {item[0]} — {item[1]} seguidores")
            print()

        case _:
            print(f"Comando desconhecido: {partes[0]}\n")
            mostrar_ajuda()
            sys.exit(1)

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

if __name__ == "__main__":
    main()
