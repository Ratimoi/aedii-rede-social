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
        else:
            no.posts.append(post)

        return no

    def inserir(self, data, post):
        self.raiz = self._inserir(self.raiz, data, post)

if __name__ == "__main__":
    import aedlib
    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    arvore = ArvoreAVL()
    for p in posts:
        arvore.inserir(p[2], p)
    print(arvore.raiz.data)
