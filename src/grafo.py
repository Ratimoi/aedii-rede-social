"""Grafo de seguidores usado nos comandos SUGERIR (3.2) e COMUNIDADES (3.3)."""

class Grafo:
    """Grafo não dirigido e dirigido: adjacente[i] guarda os vizinhos do usuário i e seguindo[i] guarda quem i segue"""

    def __init__(self, n):
        """
        Construtor da classe e serve para definir o tamanho do grafo e montá-lo.

        Parâmetros:
            n (int): tamanho do grafo.

        Retorno:
            Retorna None por ser o construtor.

        Complexidade: O(n), pois cria 2n listas vazias.
        """
        self.adjacente = [[] for _ in range(n + 1)]
        self.seguindo = [[] for _ in range(n + 1)]

    def adicionar_aresta(self, a, b):
        """
        Liga os usuários a e b nos dois sentidos por adjacência e salva a ligação de a segue b.

        Parâmetros:
            a (int): id de quem segue.
            b (int): id de quem é seguido.

        Retorno:
            Retorna None, pois apenas adiciona na lista de adjacência.

        Complexidade: O(1), pois faz apenas três append.
        """
        self.adjacente[a].append(b)
        self.adjacente[b].append(a)
        self.seguindo[a].append(b)

    def comunidades(self):
        """
        Encontra as comunidades (componentes conexos) do grafo usando BFS.

        Parâmetros:
            Nenhum.

        Retorno:
            Retorna os tamanhos das comunidades.

        Complexidade: O(V + E), pois cada usuário entra na fila uma vez e cada aresta é olhada duas vezes.
        """
        visitados = [False] * len(self.adjacente)
        tamanhos = []

        for inicio in range(1, len(self.adjacente)):
            if visitados[inicio]:
                continue

            visitados[inicio] = True
            fila = [inicio]

            # a fila usa um índice em vez de pop(0), que é O(n).
            frente = 0

            while frente < len(fila):
                atual = fila[frente]
                frente += 1

                for vizinho in self.adjacente[atual]:
                    if not visitados[vizinho]:
                        # o vizinho é marcado ao entrar na fila, para não ser adicionado duas vezes.
                        visitados[vizinho] = True
                        fila.append(vizinho)

            tamanhos.append(len(fila))
        return tamanhos

    def sugerir(self, u):
        """
        Faz sugestões de amigos de amigos para o usuário seguir.

        Parâmetros:
            u (int): id do usuário.

        Retorno:
            Retorna uma lista de pares [comuns, id_candidato], sem ordem.

        Complexidade: O(V + u), u = soma dos graus dos amigos, pois verifica todos as possibilidades de amigos de amigos do usuário.
        notação
        """
        ja_segue = [False] * len(self.seguindo)
        for seguido in self.seguindo[u]:
            # consultar se u já segue alguém custa O(1).
            ja_segue[seguido] = True

        comuns = [0] * len(self.seguindo)

        # o laço duplo representa os amigos dos amigos.
        for amigo in self.seguindo[u]:
            for c in self.seguindo[amigo]:
                if c != u and not ja_segue[c]:
                    comuns[c] += 1
                    
        candidatos = []
        for c in range(1, len(self.seguindo)):
            if comuns[c] > 0:
                candidatos.append([comuns[c], c])
        return candidatos


if __name__ == "__main__":
    import aedlib

    usuarios, seguidores, posts = aedlib.social_carregar_dados()

    g = Grafo(2000)
    for s in seguidores:
        g.adicionar_aresta(int(s[0]), int(s[1]))

    print(len(g.adjacente[1]))  # tem que dar 22

    t = g.comunidades()
    print(len(t), sum(t))  # soma tem que dar 2000

    print(len(g.sugerir(1))) # deve retornar 65
