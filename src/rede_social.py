"""Fachada da rede social: monta as estruturas uma vez e responde a cada comando (sem imprimir)."""

from tabela_hash import TabelaHash
from heap import HeapMaxima
from grafo import Grafo
from ordenacao import merge_sort
from avl import ArvoreAVL


class RedeSocial:
    """
    Reúne todas as estruturas do projeto e oferece um método por comando.

    Os métodos apenas calculam e devolvem os resultados; quem imprime
    (no terminal ou em JSON) é o main.py. Assim a mesma lógica serve
    para o modo interativo e para a API de linha de comando (bônus).
    """

    def __init__(self, usuarios, seguidores, posts):
        """
        Monta todas as estruturas a partir dos dados carregados.

        Parâmetros:
            usuarios (list): linhas [id, usuario, nome, data_cadastro].
            seguidores (list): linhas [seguidor, seguido].
            posts (list): linhas [id, autor, data, curtidas, texto].

        Retorno:
            None, por ser o construtor.

        Complexidade: O(U + S + P log P), sendo U usuários, S conexões e P posts
        (cada inserção na AVL custa O(log P)).
        """
        self.usuarios = usuarios
        self.seguidores = seguidores
        self.posts = posts

        # Tabela hash para buscar usuários pelo @ em O(1) médio.
        self.tabela = TabelaHash(4001)
        for u in usuarios:
            self.tabela.inserir(u[1], u)

        # Contadores indexados pelo id do usuário (ids vão de 1 a N),
        # calculados uma única vez para que as consultas sejam O(1).
        self.segue = [0] * (len(usuarios) + 1)
        self.seguidores_qtd = [0] * (len(usuarios) + 1)
        self.posts_qtd = [0] * (len(usuarios) + 1)
        self.curtidas_total = [0] * (len(usuarios) + 1)

        self.grafo = Grafo(len(usuarios))
        for s in seguidores:
            self.segue[int(s[0])] += 1
            self.seguidores_qtd[int(s[1])] += 1
            self.grafo.adicionar_aresta(int(s[0]), int(s[1]))

        self.arvore = ArvoreAVL()
        for p in posts:
            self.posts_qtd[int(p[1])] += 1
            self.curtidas_total[int(p[1])] += int(p[3])
            self.arvore.inserir(p[2], p)

    def _nome_por_id(self, id_usuario):
        """
        Devolve o @usuario a partir do id (os ids começam em 1, a lista em 0).

        Parâmetros:
            id_usuario (int): id do usuário.

        Retorno:
            O @usuario (str).

        Complexidade: O(1).
        """
        return self.usuarios[id_usuario - 1][1]

    def buscar(self, nome):
        """
        Busca um usuário pelo @ na tabela hash (3.1).

        Parâmetros:
            nome (str): o @usuario.

        Retorno:
            [@usuario, nome, data_cadastro, seguindo, seguidores, posts]
            ou None se o usuário não existir.

        Complexidade: O(1) em média.
        """
        usuario = self.tabela.buscar(nome)
        if usuario is None:
            return None
        id_u = int(usuario[0])
        return [usuario[1], usuario[2], usuario[3],
                self.segue[id_u], self.seguidores_qtd[id_u], self.posts_qtd[id_u]]

    def sugerir(self, nome, k):
        """
        Sugere até k usuários para seguir, por conexões em comum (3.2).

        Parâmetros:
            nome (str): o @usuario que recebe as sugestões.
            k (int): quantidade máxima de sugestões.

        Retorno:
            Lista de [@usuario, conexões_em_comum], da maior para a menor
            (vazia se não houver candidatos), ou None se o usuário não existir.

        Complexidade: O(V + soma dos graus dos amigos + c log c), sendo c o
        número de candidatos inseridos na heap.
        """
        usuario = self.tabela.buscar(nome)
        if usuario is None:
            return None

        heap = HeapMaxima()
        for par in self.grafo.sugerir(int(usuario[0])):
            heap.inserir([par[0], self._nome_por_id(par[1])])

        resultado = []
        for _ in range(k):
            item = heap.remover_maior()
            if item is None:
                break
            resultado.append([item[1], item[0]])
        return resultado

    def comunidades(self):
        """
        Encontra as comunidades (componentes conexos) e os usuários isolados (3.3).

        Parâmetros:
            Nenhum.

        Retorno:
            [tamanhos_em_ordem_decrescente, quantidade_de_comunidades, isolados].
            Comunidades de tamanho 1 são contadas como usuários isolados.

        Complexidade: O(V + E) para a BFS + O(c log c) para ordenar os tamanhos na heap.
        """
        tamanhos = self.grafo.comunidades()
        isolados = 0
        heap = HeapMaxima()
        for t in tamanhos:
            if t == 1:
                isolados += 1
            else:
                heap.inserir(t)

        # Esvazia a heap: os tamanhos saem do maior para o menor.
        ordenados = []
        while True:
            t = heap.remover_maior()
            if t is None:
                break
            ordenados.append(t)

        return [ordenados, len(ordenados), isolados]

    def posts_entre(self, inicio, fim):
        """
        Lista os posts entre duas datas, inclusive, em ordem cronológica (3.4).

        Parâmetros:
            inicio (str): data inicial AAAA-MM-DD (menor ou igual a fim).
            fim (str): data final AAAA-MM-DD.

        Retorno:
            Lista de [data, @autor, curtidas, texto] (vazia se não houver posts).

        Complexidade: O(log n + m), sendo m a quantidade de posts encontrados.
        """
        resultado = []
        for p in self.arvore.buscar_intervalo(inicio, fim):
            resultado.append([p[2], self._nome_por_id(int(p[1])), int(p[3]), p[4]])
        return resultado

    def top_seguidos(self, k):
        """
        Devolve os k usuários com mais seguidores, usando a heap (3.5).

        Parâmetros:
            k (int): quantidade de usuários.

        Retorno:
            Lista de [@usuario, seguidores], do maior para o menor.

        Complexidade: O(n log n + k log n).
        """
        heap = HeapMaxima()
        for u in self.usuarios:
            heap.inserir([self.seguidores_qtd[int(u[0])], u[1]])

        resultado = []
        for _ in range(k):
            item = heap.remover_maior()
            if item is None:
                break
            resultado.append([item[1], item[0]])
        return resultado

    def top_curtidos(self, k):
        """
        Devolve os k posts com mais curtidas, usando a heap (3.5).

        Parâmetros:
            k (int): quantidade de posts.

        Retorno:
            Lista de [texto, curtidas, @autor, data], do mais para o menos curtido.

        Complexidade: O(p log p + k log p), sendo p a quantidade de posts.
        """
        heap = HeapMaxima()
        for p in self.posts:
            heap.inserir([int(p[3]), p])

        resultado = []
        for _ in range(k):
            item = heap.remover_maior()
            if item is None:
                break
            post = item[1]
            resultado.append([post[4], int(post[3]), self._nome_por_id(int(post[1])), post[2]])
        return resultado

    def ranking(self, limite):
        """
        Gera o ranking de engajamento com Merge Sort (3.6).

        engajamento = seguidores x 2 + soma das curtidas dos posts.
        Empates são decididos pela ordem alfabética do @usuario.

        Parâmetros:
            limite (int): quantos primeiros colocados devolver.

        Retorno:
            Lista de [@usuario, engajamento] com os primeiros colocados.

        Complexidade: O(n log n).
        """
        pares = []
        for u in self.usuarios:
            id_u = int(u[0])
            pares.append([self.seguidores_qtd[id_u] * 2 + self.curtidas_total[id_u], u[1]])

        resultado = []
        for item in merge_sort(pares)[:limite]:
            resultado.append([item[1], item[0]])
        return resultado
