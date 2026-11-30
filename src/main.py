"""
Atividade Final - AED II - Rede Social

Faz a implementação de uma rede social utilizando as mais diversas estruturas e algoritmos de dados estudados durante a disciplina em uma única implementação.

Comandos aceitos:
    BUSCAR:
        Use BUSCAR @nome_usuario para procurar o usuário dentro da rede social

    COMUNIDADES:
        Use COMUNIDADES para listar as comunidades (do maior para o menor) e a quantidade de usuários isolados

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

from tabela_hash import TabelaHash
from heap import HeapMaxima
from grafo import Grafo
from ordenacao import merge_sort

def main():
    """Carrega os dados e executa os comandos da rede social."""
    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    # usuarios:   [id, usuario, nome, data_cadastro]
    # seguidores: [seguidor, seguido]
    # posts:      [id, autor, data, curtidas, texto]

    print(f"Usuários carregados:  {len(usuarios)}")
    print(f"Conexões carregadas:  {len(seguidores)}")
    print(f"Posts carregados:     {len(posts)}\n")

    tabela = TabelaHash(4001)
    for u in usuarios:
        tabela.inserir(u[1], u)

    # Contadores indexados pelo id do usuário (ids vão de 1 a 2000).
    # Calculados uma vez só, para o BUSCAR responder em O(1).

    segue = [0] * (len(usuarios) + 1)
    seguidores_qtd = [0] * (len(usuarios) + 1)
    posts_qtd = [0] * (len(usuarios) + 1)
    curtidas_total = [0] * (len(usuarios) + 1)

    grafo = Grafo(len(usuarios))
    for s in seguidores:
        segue[int(s[0])] += 1
        seguidores_qtd[int(s[1])] += 1
        grafo.adicionar_aresta(int(s[0]), int(s[1]))

    for p in posts:
        posts_qtd[int(p[1])] += 1
        curtidas_total[int(p[1])] += int(p[3])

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
                usuario = tabela.buscar(partes[1])
                if usuario is None:
                    print(f"Usuário {partes[1]} não encontrado\n")
                else:
                    print(f"Nome: {usuario[2]}")
                    print(f"Data de cadastro: {usuario[3]}")
                    print(f"Seguindo: {segue[int(usuario[0])]}")
                    print(f"Seguidores: {seguidores_qtd[int(usuario[0])]}")
                    print(f"Posts: {posts_qtd[int(usuario[0])]}\n")

            case "COMUNIDADES":
                tamanhos = grafo.comunidades()
                isolados = 0
                heap = HeapMaxima()
                for t in tamanhos:
                    if t == 1:
                        isolados += 1
                    else:
                        heap.inserir(t)

                ordenados = []
                while True:
                    t = heap.remover_maior()
                    if t is None:
                        break

                    ordenados.append(t)

                print(f"Comunidades: {len(ordenados)}")

                for posicao, tamanho in enumerate(ordenados, 1):
                    print(f"{posicao}. {tamanho} usuários")

                print(f"Usuários isolados: {isolados}\n")

            case "RANKING":
                pares = []
                for u in usuarios:
                    id_usuario = int(u[0])
                    engajamento = seguidores_qtd[id_usuario] * 2 + curtidas_total[id_usuario]
                    pares.append([engajamento, u[1]])

                ranking = merge_sort(pares)

                for posicao, item in enumerate(ranking[:20], 1):
                    print(f"{posicao}. {item[1]} — {item[0]}")
                print()

            case "SUGERIR":
                if len(partes) < 3 or not partes[2].isdigit():
                    print("Comando inválido: insira o usuário e o número de sugeridos\n")
                    continue

                usuario = tabela.buscar(partes[1])
                if usuario is None:
                    print(f"Usuário {partes[1]} não encontrado\n")
                    continue

                heap = HeapMaxima()
                candidatos = grafo.sugerir(int(usuario[0]))
                if not candidatos:
                    print("Nenhuma sugestão para este usuário\n")
                    continue

                for par in candidatos:
                    heap.inserir([par[0], usuarios[par[1] - 1][1]])

                k = int(partes[2])
                for posicao in range(1, k + 1):
                    item = heap.remover_maior()
                    if item is None:
                        break
                    print(f"{posicao}. {item[1]} — {item[0]} conexões em comum")
                print()                        

            case "TOP_CURTIDOS":
                if len(partes) < 2 or not partes[1].isdigit():
                    print("Comando inválido: insira o número de posts\n")
                    continue

                heap = HeapMaxima()
                for p in posts:
                    heap.inserir([int(p[3]), p])

                k = int(partes[1])
                for posicao in range(1, k + 1):
                    item = heap.remover_maior()
                    if item is None:
                        break
                    post = item[1]
                    autor = usuarios[int(post[1]) - 1][1]
                    print(f"{posicao}. {post[4]} — {post[3]} curtidas — {autor} — {post[2]}")
                print()

            case "TOP_SEGUIDOS":
                if len(partes) < 2 or not partes[1].isdigit():
                    print("Comando inválido: insira o número de usuários\n")
                    continue

                heap = HeapMaxima()
                for u in usuarios:
                    heap.inserir([seguidores_qtd[int(u[0])], u[1]])

                k = int(partes[1])
                for posicao in range(1, k + 1):
                    item = heap.remover_maior()
                    if item is None:
                        break
                    print(f"{posicao}. {item[1]} — {item[0]} seguidores")
                print()

            case _:
                print("Comando inválido\n")

if __name__ == "__main__":
    main()
