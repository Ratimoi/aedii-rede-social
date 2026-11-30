""""""

class No:
    """"""

    def __init__(self, data, post):
        self.data = data
        self.posts = [post]
        self.esquerda = None
        self.direita = None
        self.altura = 1

class ArvoreAVL:
    """"""

    def __init__(self):
        self.raiz = None

    def _inserir(self, no, data, post):
        if no is None:
            return No(data, post)
        elif data < no.data:
            no.esquerda = self._inserir(no.esquerda, data, post)
        elif data > no.data:
            no.direita = self._inserir(no.direita, data, post)
        elif data == no.data:
            no.posts.append(post)
            return no

        self._atualizar_altura(no)
        fator = self._fator(no)
        if fator > 1 and data < no.esquerda.data:                 # LL: esquerda pesada e a data foi para a esquerda do filho → uma rotação à direita
            return self._rotacao_direita(no)
        if fator > 1 and data > no.esquerda.data:               # LR: esquerda pesada, mas a data foi para a direita do filho (zigue-zague) → rotação dupla
            no.esquerda = self._rotacao_esquerda(no.esquerda)
            return self._rotacao_direita(no)
        if fator < -1 and data > no.direita.data:               # RR: direita pesada e a data foi para a direita do filho → uma rotação à esquerda
            return self._rotacao_esquerda(no)
        if fator < -1 and data < no.direita.data:               # RL: direita pesada, mas a data foi para a esquerda do filho (zigue-zague) → rotação dupla
            no.direita = self._rotacao_direita(no.direita)
            return self._rotacao_esquerda(no)

        return no

    def inserir(self, data, post):
        self.raiz = self._inserir(self.raiz, data, post)

    def _altura(self, no):
        if no is None:
            return 0
        return no.altura

    def _atualizar_altura(self, no):
        no.altura = 1 + max(self._altura(no.esquerda), self._altura(no.direita))

    def _fator(self, no):
        return self._altura(no.esquerda) - self._altura(no.direita)

    def _rotacao_direita(self, y):
        x = y.esquerda
        b = x.direita
        x.direita = y
        y.esquerda = b

        self._atualizar_altura(y)   # y primeiro: agora está embaixo
        self._atualizar_altura(x)
        return x
    
    def _rotacao_esquerda(self, y):
        x = y.direita
        b = x.esquerda
        x.esquerda = y
        y.direita = b

        self._atualizar_altura(y)   # y primeiro: agora está embaixo
        self._atualizar_altura(x)
        return x

    def _buscar_intervalo(self, no, inicio, fim, resultado):
        if no is None:
            return
        if inicio < no.data:
            self._buscar_intervalo(no.esquerda, inicio, fim, resultado)
        if inicio <= no.data <= fim:
            for p in no.posts:
                resultado.append(p)
        if no.data < fim:
            self._buscar_intervalo(no.direita, inicio, fim, resultado)

    def buscar_intervalo(self, inicio, fim):
        resultado = []
        self._buscar_intervalo(self.raiz, inicio, fim, resultado)
        return resultado
        

if __name__ == "__main__":
    import aedlib
    t = ArvoreAVL()

    # linha para a esquerda: 03 → 02 → 01  (precisa de rotação à direita)
    a = No("2025-03", None); b = No("2025-02", None); c = No("2025-01", None)
    a.esquerda = b; b.esquerda = c
    t._atualizar_altura(c); t._atualizar_altura(b); t._atualizar_altura(a)
    r = t._rotacao_direita(a)
    print(r.data, r.esquerda.data, r.direita.data)  # 2025-02 2025-01 2025-03

    # linha para a direita: 01 → 02 → 03  (precisa de rotação à esquerda)
    a = No("2025-01", None); b = No("2025-02", None); c = No("2025-03", None)
    a.direita = b; b.direita = c
    t._atualizar_altura(c); t._atualizar_altura(b); t._atualizar_altura(a)
    r = t._rotacao_esquerda(a)
    print(r.data, r.esquerda.data, r.direita.data)  # 2025-02 2025-01 2025-03
    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    arvore = ArvoreAVL()
    for p in posts:
        arvore.inserir(p[2], p)
    print(arvore.raiz.data, arvore.raiz.altura)  # 2026-02-13 11

    print(len(arvore.buscar_intervalo("2025-01-01", "2025-01-01")))  # 37
    print(len(arvore.buscar_intervalo("2025-03-01", "2025-03-31")))  # 922
    print(len(arvore.buscar_intervalo("2024-01-01", "2024-12-31")))  # 0
