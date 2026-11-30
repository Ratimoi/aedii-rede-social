"""Ordenação por Merge Sort usado no comando de RANKING (3.6)"""

def intercalar(esquerda, direita):
    resultado = []
    i = 0
    j = 0

    while i < len(esquerda) and j < len(direita):
        if esquerda[i] <= direita[j]:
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
        

if __name__ == "__main__":
    print(merge_sort([5, 2, 9, 1, 5, 6]))  # [1, 2, 5, 5, 6, 9]
