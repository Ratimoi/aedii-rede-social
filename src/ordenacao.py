"""Ordenação por Merge Sort usada no comando RANKING (3.6)."""


def vem_antes(a, b):
    """
    Decide se o item a vem antes do item b no ranking.

    Critério: maior engajamento primeiro; em caso de empate,
    ordem alfabética do @usuario.

    Parâmetros:
        a (list): par [engajamento, @usuario].
        b (list): par [engajamento, @usuario].

    Retorno:
        True se a deve aparecer antes de b, False caso contrário.

    Complexidade: O(1), pois faz no máximo duas comparações.
    """
    if a[0] != b[0]:
        return a[0] > b[0]

    return a[1] < b[1]


def intercalar(esquerda, direita):
    """
    Junta duas listas já ordenadas em uma única lista ordenada.

    Usa um índice para cada lista e, a cada passo, copia o item
    que vem antes segundo vem_antes. Quando uma das listas acaba,
    copia o que sobrou da outra.

    Parâmetros:
        esquerda (list): lista de pares [engajamento, @usuario] já ordenada.
        direita (list): lista de pares [engajamento, @usuario] já ordenada.

    Retorno:
        Nova lista com todos os itens das duas, na ordem do ranking.

    Complexidade: O(n), pois cada item é copiado uma única vez.
    """
    resultado = []
    i = 0
    j = 0

    while i < len(esquerda) and j < len(direita):
        if vem_antes(esquerda[i], direita[j]):
            resultado.append(esquerda[i])
            i += 1
        else:
            resultado.append(direita[j])
            j += 1

    # Uma das listas acabou: o restante da outra já está em ordem.
    while i < len(esquerda):
        resultado.append(esquerda[i])
        i += 1

    while j < len(direita):
        resultado.append(direita[j])
        j += 1

    return resultado


def merge_sort(lista):
    """
    Ordena a lista pelo critério do ranking usando Merge Sort.

    Parâmetros:
        lista (list): pares [engajamento, @usuario].

    Retorno:
        Nova lista ordenada (a lista original não é alterada).

    Complexidade: O(n log n), pois são log n níveis de divisão
    e cada nível intercala n itens no total.
    """
    if len(lista) <= 1:
        return lista

    # Dividir para conquistar: ordena cada metade recursivamente
    # e depois intercala as duas metades já ordenadas.
    meio = len(lista) // 2
    esquerda = merge_sort(lista[0:meio])
    direita = merge_sort(lista[meio:len(lista)])

    return intercalar(esquerda, direita)


if __name__ == "__main__":
    print(merge_sort([[10, "@bia"], [20, "@zeca"], [10, "@ana"]]))
    # [[20, '@zeca'], [10, '@ana'], [10, '@bia']]
