"""Árvore AVL de posts indexados por data, usada no comando POSTS_ENTRE (3.4)."""


class No:
    """
    Nó da árvore AVL.

    Cada nó representa uma data e guarda todos os posts publicados nela,
    já que várias publicações podem ter a mesma data.
    """

    def __init__(self, data, post):
        """
        Cria um nó folha com a data e o primeiro post dessa data.

        Parâmetros:
            data (str): data no formato AAAA-MM-DD (chave do nó).
            post (list): post [id, autor, data, curtidas, texto].

        Retorno:
            None, por ser o construtor.

        Complexidade: O(1).
        """
        self.data = data
        self.posts = [post]
        self.esquerda = None
        self.direita = None
        self.altura = 1


class ArvoreAVL:
    """
    Árvore AVL (árvore binária de busca balanceada) indexada por data.

    À esquerda de cada nó ficam as datas menores e à direita as maiores.
    Após cada inserção, rotações mantêm a diferença de altura entre as
    subárvores de qualquer nó em no máximo 1, garantindo altura O(log n).
    As datas em texto AAAA-MM-DD já se comparam corretamente como strings.
    """

    def __init__(self):
        """
        Cria uma árvore vazia.

        Parâmetros:
            Nenhum.

        Retorno:
            None, por ser o construtor.

        Complexidade: O(1).
        """
        self.raiz = None

    def _inserir(self, no, data, post):
        """
        Insere o post recursivamente a partir de um nó e rebalanceia na volta.

        Parâmetros:
            no (No): raiz da subárvore atual (pode ser None).
            data (str): data do post (AAAA-MM-DD).
            post (list): post a ser inserido.

        Retorno:
            A nova raiz da subárvore, que pode mudar após uma rotação.

        Complexidade: O(log n), pois desce no máximo a altura da árvore.
        """
        if no is None:
            return No(data, post)
        elif data < no.data:
            no.esquerda = self._inserir(no.esquerda, data, post)
        elif data > no.data:
            no.direita = self._inserir(no.direita, data, post)
        elif data == no.data:
            # Data já existe: só acrescenta o post, a altura não muda.
            no.posts.append(post)
            return no

        self._atualizar_altura(no)
        fator = self._fator(no)

        # LL: esquerda pesada e a data foi para a esquerda do filho → uma rotação à direita.
        if fator > 1 and data < no.esquerda.data:
            return self._rotacao_direita(no)
        # LR: esquerda pesada, mas a data foi para a direita do filho (zigue-zague) → rotação dupla.
        if fator > 1 and data > no.esquerda.data:
            no.esquerda = self._rotacao_esquerda(no.esquerda)
            return self._rotacao_direita(no)
        # RR: direita pesada e a data foi para a direita do filho → uma rotação à esquerda.
        if fator < -1 and data > no.direita.data:
            return self._rotacao_esquerda(no)
        # RL: direita pesada, mas a data foi para a esquerda do filho (zigue-zague) → rotação dupla.
        if fator < -1 and data < no.direita.data:
            no.direita = self._rotacao_direita(no.direita)
            return self._rotacao_esquerda(no)

        return no

    def inserir(self, data, post):
        """
        Insere um post na árvore, indexado pela data.

        Parâmetros:
            data (str): data do post (AAAA-MM-DD).
            post (list): post [id, autor, data, curtidas, texto].

        Retorno:
            None.

        Complexidade: O(log n).
        """
        self.raiz = self._inserir(self.raiz, data, post)

    def _altura(self, no):
        """
        Devolve a altura de um nó, tratando None como altura 0.

        Parâmetros:
            no (No): nó ou None.

        Retorno:
            Altura do nó (int).

        Complexidade: O(1).
        """
        if no is None:
            return 0
        return no.altura

    def _atualizar_altura(self, no):
        """
        Recalcula a altura do nó a partir das alturas dos filhos.

        Parâmetros:
            no (No): nó a atualizar.

        Retorno:
            None.

        Complexidade: O(1).
        """
        no.altura = 1 + max(self._altura(no.esquerda), self._altura(no.direita))

    def _fator(self, no):
        """
        Calcula o fator de balanceamento do nó.

        Parâmetros:
            no (No): nó a avaliar.

        Retorno:
            altura(esquerda) - altura(direita). Fora de [-1, 1] o nó está desbalanceado.

        Complexidade: O(1).
        """
        return self._altura(no.esquerda) - self._altura(no.direita)

    def _rotacao_direita(self, y):
        """
        Rotação simples à direita, usada quando a esquerda está pesada.

                y                x
               / \\              / \\
              x   C     →      A   y
             / \\                  / \\
            A   B                B   C

        Parâmetros:
            y (No): nó desbalanceado.

        Retorno:
            x, a nova raiz da subárvore.

        Complexidade: O(1).
        """
        x = y.esquerda
        b = x.direita
        x.direita = y
        y.esquerda = b

        # y primeiro: agora está embaixo de x.
        self._atualizar_altura(y)
        self._atualizar_altura(x)
        return x

    def _rotacao_esquerda(self, y):
        """
        Rotação simples à esquerda (espelho da rotação à direita).

        Parâmetros:
            y (No): nó desbalanceado.

        Retorno:
            A nova raiz da subárvore (o antigo filho direito).

        Complexidade: O(1).
        """
        x = y.direita
        b = x.esquerda
        x.esquerda = y
        y.direita = b

        # y primeiro: agora está embaixo de x.
        self._atualizar_altura(y)
        self._atualizar_altura(x)
        return x

    def _buscar_intervalo(self, no, inicio, fim, resultado):
        """
        Coleta os posts com data entre inicio e fim, em ordem cronológica.

        Faz um percurso em ordem (esquerda, nó, direita), mas só desce
        pelos ramos que podem conter datas do intervalo.

        Parâmetros:
            no (No): raiz da subárvore atual.
            inicio (str): data inicial (inclusa).
            fim (str): data final (inclusa).
            resultado (list): lista onde os posts encontrados são acumulados.

        Retorno:
            None (os posts são colocados em resultado).

        Complexidade: O(log n + m), sendo m a quantidade de posts encontrados.
        """
        if no is None:
            return
        # Só existe data >= inicio à esquerda se este nó for maior que inicio.
        if inicio < no.data:
            self._buscar_intervalo(no.esquerda, inicio, fim, resultado)
        if inicio <= no.data <= fim:
            for p in no.posts:
                resultado.append(p)
        # Só existe data <= fim à direita se este nó for menor que fim.
        if no.data < fim:
            self._buscar_intervalo(no.direita, inicio, fim, resultado)

    def buscar_intervalo(self, inicio, fim):
        """
        Lista os posts publicados entre duas datas, com as duas incluídas.

        Parâmetros:
            inicio (str): data inicial (AAAA-MM-DD), menor ou igual a fim.
            fim (str): data final (AAAA-MM-DD).

        Retorno:
            Lista de posts em ordem cronológica (vazia se não houver nenhum).

        Complexidade: O(log n + m), sendo m a quantidade de posts encontrados.
        """
        resultado = []
        self._buscar_intervalo(self.raiz, inicio, fim, resultado)
        return resultado


if __name__ == "__main__":
    import aedlib

    def conferir(descricao, obtido, esperado):
        """Imprime uma linha de teste com o resultado obtido, o esperado e OK/FALHOU."""
        status = "OK    " if obtido == esperado else "FALHOU"
        print(f"  [{status}] {descricao:<38} obtido: {str(obtido):<28} esperado: {esperado}")

    t = ArvoreAVL()

    print("\n== Rotações (árvore montada à mão) ==")

    # Linha para a esquerda: 03 → 02 → 01 (precisa de rotação à direita).
    a = No("2025-03", None); b = No("2025-02", None); c = No("2025-01", None)
    a.esquerda = b; b.esquerda = c
    t._atualizar_altura(c); t._atualizar_altura(b); t._atualizar_altura(a)
    r = t._rotacao_direita(a)
    conferir("rotação à direita (raiz, esq, dir)",
             (r.data, r.esquerda.data, r.direita.data),
             ("2025-02", "2025-01", "2025-03"))

    # Linha para a direita: 01 → 02 → 03 (precisa de rotação à esquerda).
    a = No("2025-01", None); b = No("2025-02", None); c = No("2025-03", None)
    a.direita = b; b.direita = c
    t._atualizar_altura(c); t._atualizar_altura(b); t._atualizar_altura(a)
    r = t._rotacao_esquerda(a)
    conferir("rotação à esquerda (raiz, esq, dir)",
             (r.data, r.esquerda.data, r.direita.data),
             ("2025-02", "2025-01", "2025-03"))

    print("\n== Balanceamento (20.000 posts reais) ==")
    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    arvore = ArvoreAVL()
    for p in posts:
        arvore.inserir(p[2], p)
    conferir("data da raiz", arvore.raiz.data, "2026-02-13")
    conferir("altura da árvore", arvore.raiz.altura, 11)

    print("\n== Busca por intervalo ==")
    conferir("um único dia (2025-01-01)",
             len(arvore.buscar_intervalo("2025-01-01", "2025-01-01")), 37)
    conferir("um mês (2025-03)",
             len(arvore.buscar_intervalo("2025-03-01", "2025-03-31")), 922)
    conferir("intervalo sem posts (2024)",
             len(arvore.buscar_intervalo("2024-01-01", "2024-12-31")), 0)

    datas = [p[2] for p in arvore.buscar_intervalo("2025-01-01", "2025-12-31")]
    cronologica = True
    for i in range(1, len(datas)):
        if datas[i - 1] > datas[i]:
            cronologica = False
    conferir("resultado em ordem cronológica", cronologica, True)
    print()
