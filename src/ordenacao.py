"""Ordenação por Merge Sort usado no comando de RANKING (3.6)"""

def intercalar(esquerda, direita):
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

    while i < len(esquerda):
        resultado.append(esquerda[i])
        i += 1
    
    while j < len(direita):
        resultado.append(direita[j])
        j += 1

    return resultado

def merge_sort(lista):
    if len(lista) <= 1:
        return lista
    
    meio = len(lista) // 2
    esquerda = merge_sort(lista[0:meio]) 
    direita = merge_sort(lista[meio:len(lista)])

    return intercalar(esquerda, direita)

def vem_antes(a, b):
    if a[0] != b[0]:
        return a[0] > b[0]

    return a[1] < b[1]


if __name__ == "__main__":
    print(merge_sort([[10, "@bia"], [20, "@zeca"], [10, "@ana"]]))
    # [[20, '@zeca'], [10, '@ana'], [10, '@bia']]
