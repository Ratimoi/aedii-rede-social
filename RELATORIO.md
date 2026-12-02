# Relatório — Atividade Final de AED II: Rede Social Simplificada

**Aluno:** Ramiro Quevedo Paz
**Linguagem:** Python 3

---

## 1. O que foi feito

Todas as funcionalidades pedidas foram implementadas, cada uma com a estrutura de dados exigida e feita do zero, sem `dict`, `set`, `heapq`, `sorted` ou bibliotecas externas:

| Item | Funcionalidade | Estrutura | Situação |
|---|---|---|---|
| 3.1 | BUSCAR | Tabela hash | Completa |
| 3.2 | SUGERIR | Grafo + heap | Completa |
| 3.3 | COMUNIDADES | Grafo (BFS) | Completa |
| 3.4 | POSTS_ENTRE | Árvore AVL | Completa |
| 3.5 | TOP_SEGUIDOS / TOP_CURTIDOS | Heap | Completa |
| 3.6 | RANKING | Merge Sort | Completa |
| 3.7 | Bônus: API de linha de comando | — | Completa |

Todas as funcionalidades validam as entradas e tratam os casos de borda pedidos (usuário inexistente, `k` maior que o total, intervalo sem posts, datas invertidas e usuário isolado). O programa funciona como uma API de linha de comando (bônus 3.7), que substituiu o menu interativo: cada consulta é uma única chamada no terminal, com saída em texto ou em JSON.

---

## 2. Como foi feito

### 2.1 Organização do código

| Arquivo | Responsabilidade |
|---|---|
| `src/main.py` | Interface do programa: lê os argumentos do terminal, valida as entradas, chama a `RedeSocial` e imprime o resultado em texto ou JSON. Também define os códigos de saída (0 em caso de sucesso, 1 em caso de erro) e o conversor de JSON próprio. |
| `src/rede_social.py` | Classe `RedeSocial`: monta todas as estruturas uma única vez a partir dos dados e oferece um método por comando. Os métodos apenas calculam e devolvem os resultados, sem imprimir nada. |
| `src/tabela_hash.py` | Tabela hash com encadeamento, usada para encontrar um usuário pelo `@` (BUSCAR e SUGERIR). |
| `src/heap.py` | Heap de máximo representada em lista, usada para selecionar os maiores (TOP_SEGUIDOS, TOP_CURTIDOS, SUGERIR) e para ordenar os tamanhos das comunidades. |
| `src/grafo.py` | Grafo em lista de adjacência, com a BFS que encontra as comunidades (COMUNIDADES) e a busca de "amigos de amigos" (SUGERIR). |
| `src/avl.py` | Árvore AVL que indexa os posts por data, com as rotações e a busca por intervalo (POSTS_ENTRE). |
| `src/ordenacao.py` | Merge Sort com o critério do ranking: maior engajamento primeiro e, em caso de empate, ordem alfabética (RANKING). |
| `src/aedlib.py` | Biblioteca base fornecida pelo professor: faz a leitura padronizada dos arquivos CSV. |

### 2.2 Separação entre estruturas e interface

O código foi organizado em três camadas, cada uma com uma única responsabilidade:

1. **Estruturas de dados** (`tabela_hash.py`, `heap.py`, `grafo.py`, `avl.py` e `ordenacao.py`): cada estrutura fica em seu próprio arquivo e não sabe nada sobre a rede social nem sobre o terminal. A AVL, por exemplo, só sabe inserir posts por data e buscar um intervalo.
2. **Regras da rede social** (`rede_social.py`): a classe `RedeSocial` monta as estruturas uma única vez (a tabela hash, os contadores por usuário, o grafo e a AVL) e tem um método por comando, como `buscar`, `sugerir` e `posts_entre`. Esses métodos **devolvem** os resultados em listas e **nunca imprimem**.
3. **Interface** (`main.py`): lê os argumentos, valida as entradas, chama o método correspondente da `RedeSocial` e decide como mostrar o resultado.

Essa divisão facilitou o bônus. Para a opção `--json`, foi preciso mudar apenas a forma de imprimir no `main.py`; nenhum método da `RedeSocial` nem das estruturas precisou ser alterado. Ela também evitou a repetição de código: antes, cada comando calculava e imprimia no mesmo bloco, e a lógica parecida se repetia em vários lugares.

Dentro das classes, foi usada a convenção do Python de iniciar com `_` os métodos de uso interno. Na AVL, por exemplo, o método público `inserir(data, post)` é o único que quem usa a árvore precisa conhecer. Ele chama o método interno `_inserir(no, data, post)`, que é recursivo e trabalha com os nós. Da mesma forma, as rotações (`_rotacao_direita`, `_rotacao_esquerda`) e os cálculos de altura e balanceamento são internos, pois só fazem sentido durante a inserção. Assim, a interface de cada estrutura fica pequena e clara, e os detalhes de implementação ficam escondidos.

---

## 3. Escolhas tomadas e por quê

### 3.1 Tabela hash (BUSCAR)

**Função de hash.** Foi usado o hash polinomial: para cada caractere do `@usuario`, `h = h * 31 + ord(c)`, e no final `h % tamanho`. A multiplicação por 31 a cada passo faz a **posição** de cada letra influenciar o resultado, de modo que `@ab` e `@ba` caem em gavetas diferentes (uma soma simples dos códigos das letras daria o mesmo valor para os dois). O 31 é um número primo ímpar, uma escolha clássica que espalha bem as chaves.

**Colisões.** Foi usado **encadeamento**: cada posição da tabela (uma "gaveta") é uma lista de pares `[chave, valor]`, e todas as chaves que caem na mesma posição ficam nessa lista. É a forma mais simples de implementar, a tabela nunca "enche" e a busca continua correta mesmo com muitas colisões. Como o programa só insere e busca (nunca remove), não foi necessário lidar com as complicações de remoção do endereçamento aberto.

**Tamanho.** A tabela tem **4001** posições. Com 2.000 usuários, isso dá um fator de carga de cerca de 0,5, ou seja, em média menos de um usuário por gaveta, e as listas de colisão ficam curtíssimas. O tamanho é **primo** porque, com o resto da divisão (`% tamanho`), um número primo evita que padrões nas chaves se concentrem sempre nas mesmas posições.

### 3.2 Contadores por usuário

Os números exibidos no BUSCAR (quantos segue, quantos seguidores, quantos posts) e usados no TOP_SEGUIDOS e no RANKING (seguidores e total de curtidas) são calculados **uma única vez**, ao carregar os dados, em listas indexadas pelo id do usuário (`segue[id]`, `seguidores_qtd[id]`, `posts_qtd[id]` e `curtidas_total[id]`). Como os ids vão de 1 a 2.000, cada consulta depois é um acesso por índice, em O(1). Recontar a cada comando custaria O(conexões + posts) por consulta.

### 3.3 Heap (TOP_SEGUIDOS, TOP_CURTIDOS, SUGERIR e COMUNIDADES)

**Heap de máximo.** Foi usada uma heap de **máximo**, em que todo pai é maior que os filhos e, portanto, o maior elemento está sempre no topo. Para obter os `k` maiores, todos os itens são inseridos e o maior é removido `k` vezes; eles saem já em ordem decrescente, que é exatamente a ordem pedida. A alternativa seria uma heap de **mínimo** de tamanho `k`, que custa O(n log k) em vez de O(n log n), mas exige guardar só os `k` maiores e inverter a ordem no final. Como n é pequeno (2.000 usuários ou 20.000 posts), a diferença de tempo é imperceptível, e a heap de máximo deixou o código mais simples e reaproveitável: a mesma classe serve para os dois TOPs, para o SUGERIR e para ordenar os tamanhos das comunidades.

**Representação em lista.** A árvore da heap é guardada numa lista simples: o elemento do índice `i` tem os filhos em `2i + 1` e `2i + 2`, e o pai em `(i - 1) // 2`. A inserção coloca o item no final e o faz **subir** (sift-up) enquanto for maior que o pai; a remoção leva o último item para o topo e o faz **descer** (sift-down) trocando com o maior filho. As duas operações custam O(log n), a altura da árvore.

**Comparação.** Os itens são pares como `[seguidores, @usuario]`. O Python compara listas posição por posição, então a heap ordena pelo número e, se houver empate, pelo `@usuario`. Nos empates, a heap de máximo coloca primeiro o nome "maior" (ordem alfabética inversa). O README não exige desempate nos TOPs nem no SUGERIR, então esse comportamento foi mantido.

### 3.4 Grafo (SUGERIR e COMUNIDADES)

**Lista de adjacência.** O grafo tem 2.000 vértices e 15.000 arestas. Uma matriz de adjacência teria 2.000 × 2.000 = 4 milhões de posições, quase todas vazias. A lista de adjacência guarda só as conexões que existem, ocupando O(V + E) de memória, e permite percorrer os vizinhos de um usuário diretamente.

**Duas listas.** A classe `Grafo` guarda duas listas de adjacência, preenchidas juntas no mesmo método `adicionar_aresta(a, b)`:
- `adjacente`: **não dirigida**. Se A segue B, B entra nos vizinhos de A e A entra nos vizinhos de B. É a que o COMUNIDADES usa, pois o README pede para tratar "seguir" como uma ligação não dirigida.
- `seguindo`: **dirigida**. Guarda só quem cada usuário segue. É a que o SUGERIR usa, porque "amigos de amigos" depende da direção: os candidatos são quem é seguido por alguém que o usuário segue.

**BFS (COMUNIDADES).** Para cada usuário ainda não visitado, começa uma busca em largura com uma fila; todos que passam pela fila formam uma comunidade. Dois detalhes:
- A fila é uma lista com um índice `frente`, em vez de `fila.pop(0)`. O `pop(0)` desloca a lista inteira a cada chamada e custa O(n); com o índice, cada passo custa O(1).
- Cada vizinho é marcado como visitado **no momento em que entra na fila**, e não quando sai. Assim, ninguém entra na fila duas vezes.

**Isolados.** Dos 76 componentes conexos, 58 têm tamanho 1, ou seja, são usuários que não seguem ninguém e não são seguidos por ninguém. Como o README pede separadamente "quantas comunidades existem" e "quantos usuários estão isolados", os componentes de tamanho 1 foram contados como **isolados**, e só os demais como comunidades: o resultado é **18 comunidades** e **58 usuários isolados**.

**SUGERIR.** Primeiro, uma lista de `True`/`False` marca quem o usuário já segue, para que essa consulta custe O(1). Depois, um laço duplo percorre quem o usuário segue e, para cada um, quem essa pessoa segue, somando 1 no contador do candidato (excluindo o próprio usuário e quem ele já segue). O valor final do contador é o número de conexões em comum. Os candidatos vão para a heap, que devolve os `k` com mais conexões.

### 3.5 Árvore AVL (POSTS_ENTRE)

**Por que AVL, e não uma lista ordenada.** Numa lista ordenada por data, cada inserção custa O(n), pois é preciso deslocar os elementos para abrir espaço. Uma árvore binária de busca comum resolve isso, mas pode degenerar: se as datas chegarem em ordem, ela vira uma "linha" e as operações passam a custar O(n). A AVL se rebalanceia a cada inserção e garante altura O(log n), então tanto a inserção quanto a busca por intervalo ficam rápidas.

**Um nó por data.** Os 20.000 posts têm só **669 datas diferentes**. Cada nó representa uma data e guarda a lista de todos os posts publicados nela; quando chega um post com uma data que já existe, ele é apenas acrescentado à lista do nó. Assim, a árvore tem 669 nós em vez de 20.000. Com os dados reais, a árvore final tem raiz em `2026-02-13` e **altura 11**, enquanto o limite teórico de uma AVL com 669 nós é de cerca de 13,5.

**Datas como texto.** As datas estão no formato `AAAA-MM-DD`, que se compara corretamente como texto (`"2025-03-01" < "2025-11-20"`), então não foi preciso convertê-las.

**Rotações.** Depois de inserir, no caminho de volta da recursão, cada nó atualiza sua altura e calcula o fator de balanceamento (`altura da esquerda − altura da direita`). Se o fator sair do intervalo [−1, 1], há quatro casos:
- **LL** (esquerda pesada, data inserida à esquerda do filho esquerdo): uma rotação à direita.
- **LR** (esquerda pesada, data inserida à direita do filho esquerdo, em "zigue-zague"): rotação à esquerda no filho e depois à direita no nó.
- **RR** e **RL**: os espelhos dos anteriores.

**Busca por intervalo.** A busca faz um percurso em ordem (esquerda, nó, direita), o que já entrega os posts em ordem cronológica, mas só desce pelos ramos que **podem** conter datas do intervalo: só vai para a esquerda se `inicio < data do nó` e só vai para a direita se `data do nó < fim`. Assim, a árvore não é percorrida inteira, e o custo é O(log n + m), sendo m a quantidade de posts encontrados.

**Datas invertidas.** Se a primeira data for maior que a segunda, o programa troca as duas e avisa o usuário, em vez de dar erro. Essa decisão fica no `main.py`, e não na árvore, porque é uma regra de interface.

### 3.6 Ordenação (RANKING)

**Merge Sort.** Entre as três opções do README, o Merge Sort foi escolhido porque:
- é **sempre** O(n log n), inclusive no pior caso, enquanto o Quick Sort pode chegar a O(n²) com pivôs ruins;
- é **estável** (elementos "iguais" mantêm a ordem relativa), o que o Heap Sort não garante;
- é o mais simples de implementar corretamente e de explicar: dividir a lista ao meio, ordenar cada metade recursivamente e intercalar as duas.

**Critério.** O engajamento é `seguidores × 2 + soma das curtidas dos posts`. A comparação fica na função `vem_antes(a, b)`: se os engajamentos forem diferentes, vem antes o maior; se forem iguais, vem antes o `@usuario` em ordem alfabética. Esse desempate importa nos dados reais: há mais de 100 valores de engajamento compartilhados por dois ou mais usuários.

### 3.7 API e JSON (bônus)

**Somente API.** O README pede uma API "sem menu interativo", e o formato de comandos dos itens 3.1 a 3.6 é apenas uma sugestão. Por isso, o menu interativo foi substituído pela API: todas as funcionalidades continuam acessíveis, agora por argumentos.

**Conversor de JSON próprio.** O módulo `json` precisaria de `dict` para gerar objetos (`{"chave": valor}`), e `dict` é proibido pela seção 4. Por isso, foram escritas duas funções no `main.py`:
- `para_json(valor)` converte texto, booleano, número, `None` e listas (recursivamente) em texto JSON, escapando `\`, `"` e quebras de linha nos textos;
- `objeto_json(pares)` monta um objeto JSON a partir de uma lista de pares `[chave, valor_já_em_json]`.

**stdout e stderr.** O resultado é impresso no **stdout**, e as mensagens de erro e o aviso de datas invertidas vão para o **stderr**. Assim, `--json > saida.json` grava só o JSON no arquivo, enquanto os avisos continuam aparecendo na tela.

**Códigos de saída.** O programa termina com **1** em caso de erro (sem argumentos, comando desconhecido, parâmetro faltando, `k` ou `--limite` não numérico, data mal formatada e usuário inexistente) e com **0** em caso de sucesso. Um resultado vazio, como um intervalo sem posts, não é erro: a consulta era válida.

**Codificação.** No início do programa, `sys.stdout.reconfigure(encoding="utf-8")` garante que os acentos saiam corretos também no Windows ao redirecionar a saída para um arquivo, já que o padrão do JSON é UTF-8.

---

## 4. Complexidade de cada comando

n = usuários (2.000), E = conexões (15.000), p = posts (20.000), d = datas distintas (669), m = posts encontrados, c = candidatos do SUGERIR, k = parâmetro do comando.

| Comando | Complexidade | Justificativa |
|---|---|---|
| Montagem das estruturas (início) | O(n + E + p log d) | Insere n usuários na hash (O(1) cada), percorre as E conexões para o grafo e os contadores, e insere p posts na AVL de d nós (O(log d) cada). |
| BUSCAR | O(1) em média | Um cálculo de hash, uma gaveta com cerca de um item e três acessos por índice aos contadores. |
| SUGERIR | O(n + Σ graus + c log c) | O(n) para criar as listas de marcação e de contagem, a soma dos graus de saída dos seguidos no laço duplo, e c inserções na heap mais k remoções. |
| COMUNIDADES | O(n + E) | A BFS visita cada usuário uma vez e olha cada aresta duas vezes (o grafo é não dirigido); ordenar os poucos tamanhos na heap é desprezível. |
| POSTS_ENTRE | O(log d + m) | Desce só pelos ramos que podem conter datas do intervalo (altura O(log d)) e copia os m posts encontrados. |
| TOP_SEGUIDOS | O(n log n + k log n) | n inserções na heap e k remoções, cada uma O(log n). |
| TOP_CURTIDOS | O(p log p + k log p) | p inserções na heap e k remoções, cada uma O(log p). |
| RANKING | O(n log n) | O(n) para calcular os engajamentos e O(n log n) do Merge Sort (log n níveis, cada um intercalando n itens). |

---

## 5. Testes feitos manualmente

Os comandos abaixo foram executados no terminal. No PowerShell, o `@usuario` precisa estar entre aspas simples (ver a seção 6.3).

### 5.1 Casos normais

```
> python src/main.py buscar @henrique_nascimento
Nome: Henrique Nascimento
Data de cadastro: 2022-10-26
Seguindo: 10
Seguidores: 12
Posts: 8
(código de saída: 0)

> python src/main.py sugerir @henrique_nascimento 5
1. @vinicius_silva5 — 2 conexões em comum
2. @vinicius_silva2 — 2 conexões em comum
3. @sofia_freitas — 2 conexões em comum
4. @mateus_pereira2 — 2 conexões em comum
5. @eduarda_rocha5 — 2 conexões em comum
(código de saída: 0)

> python src/main.py comunidades
Comunidades: 18
1. 930 usuários
2. 620 usuários
3. 310 usuários
4. 8 usuários
...
18. 3 usuários
Usuários isolados: 58
(código de saída: 0)

> python src/main.py posts-entre 2025-01-01 2025-01-01
2025-01-01 — @quesia_almeida2 — 1 curtidas — Prova sabe livro isso viagem faculdade dados código hash heap resolver
2025-01-01 — @henrique_araujo3 — 1 curtidas — Amanhã isso sol consegui faculdade
...
2025-01-01 — @felipe_silva3 — 0 curtidas — Heap incrível javascript faculdade incrível
Total: 37 posts
(código de saída: 0)

> python src/main.py top-seguidos 5
1. @nicolas_mendes — 110 seguidores
2. @renata_pinto — 109 seguidores
3. @mariana_costa — 109 seguidores
4. @larissa_moreira — 108 seguidores
5. @isabela_freitas3 — 108 seguidores
(código de saída: 0)

> python src/main.py top-curtidos 3
1. De jogo de fim viagem livro café bom árvore cansado estruturas — 2988 curtidas — @zeca_pinto — 2025-06-16
2. Sol café finalmente ontem sabe algoritmo ruim — 1274 curtidas — @ursula_martins — 2025-01-17
3. Dados viagem algoritmo academia — 789 curtidas — @renata_souza2 — 2026-06-03
(código de saída: 0)

> python src/main.py ranking --limite 10
1. @zeca_pinto — 3012
2. @ursula_martins — 1301
3. @renata_souza2 — 939
4. @mateus_vieira — 771
5. @henrique_teixeira3 — 732
6. @andre_ferreira — 670
7. @joao_rocha — 653
8. @patricia_barbosa — 537
9. @rafael_rocha — 531
10. @eduarda_costa — 524
(código de saída: 0)
```

### 5.2 Casos de borda

**Usuário inexistente:**
```
> python src/main.py buscar @nao_existe
Erro: usuário @nao_existe não encontrado
(código de saída: 1)

> python src/main.py sugerir @nao_existe 3
Erro: usuário @nao_existe não encontrado
(código de saída: 1)
```

**Usuário isolado** (não segue ninguém, então não há candidatos):
```
> python src/main.py sugerir @mariana_gomes 5
Nenhuma sugestão para este usuário
(código de saída: 0)
```

**`k` maior que o número de candidatos ou de itens** (o programa mostra todos e para):
```
> python src/main.py sugerir @henrique_nascimento 500
1. @vinicius_silva5 — 2 conexões em comum
...
65. @aline_souza4 — 1 conexões em comum

> python src/main.py top-curtidos 30000
1. De jogo de fim viagem livro café bom árvore cansado estruturas — 2988 curtidas — @zeca_pinto — 2025-06-16
...
20000. Almoço bom prova — 0 curtidas — @vinicius_rodrigues — 2025-11-29
```

**Intervalo de datas sem posts:**
```
> python src/main.py posts-entre 2024-01-01 2024-12-31
Nenhum post nesse intervalo
Total: 0 posts
(código de saída: 0)
```

**Datas invertidas** (o programa troca e avisa):
```
> python src/main.py posts-entre 2025-03-31 2025-03-01
Aviso: datas invertidas, considerando de 2025-03-01 até 2025-03-31
2025-03-01 — @mariana_araujo3 — 0 curtidas — Hash grafo javascript treino viagem semana dados
...
Total: 922 posts
```

**Parâmetros inválidos ou faltando:**
```
> python src/main.py posts-entre 2025-13-01 abc
Erro: data mal formatada, use AAAA-MM-DD
(código de saída: 1)

> python src/main.py top-seguidos abc
Erro: informe k como número natural. Ex.: top-seguidos 10
(código de saída: 1)

> python src/main.py ranking --limite abc
Erro: use --limite N, com N número natural
(código de saída: 1)

> python src/main.py buscar
Erro: informe o usuário. Ex.: buscar @ana_silva
(código de saída: 1)

> python src/main.py xyz
Comando desconhecido: xyz
(seguido da ajuda completa)
(código de saída: 1)
```

### 5.3 Testes automáticos da AVL

O arquivo `src/avl.py` tem testes próprios, que rodam com `python src/avl.py`. Eles conferem as duas rotações numa árvore montada à mão, o balanceamento com os 20.000 posts reais e a busca por intervalo:

```
== Rotações (árvore montada à mão) ==
  [OK    ] rotação à direita (raiz, esq, dir)     obtido: ('2025-02', '2025-01', '2025-03') esperado: ('2025-02', '2025-01', '2025-03')
  [OK    ] rotação à esquerda (raiz, esq, dir)    obtido: ('2025-02', '2025-01', '2025-03') esperado: ('2025-02', '2025-01', '2025-03')

== Balanceamento (20.000 posts reais) ==
  [OK    ] data da raiz                           obtido: 2026-02-13                   esperado: 2026-02-13
  [OK    ] altura da árvore                       obtido: 11                           esperado: 11

== Busca por intervalo ==
  [OK    ] um único dia (2025-01-01)              obtido: 37                           esperado: 37
  [OK    ] um mês (2025-03)                       obtido: 922                          esperado: 922
  [OK    ] intervalo sem posts (2024)             obtido: 0                            esperado: 0
  [OK    ] resultado em ordem cronológica         obtido: True                         esperado: True
```

### 5.4 Verificação automática no GitHub

O repositório tem uma verificação automática (GitHub Actions) que roda a cada pull request e bloqueia o merge se encontrar algum problema. Ela confere: erros de sintaxe; uso de estruturas proibidas pela seção 4 (`dict`, `set`, `sorted`, `.sort()`, `{}`, `heapq`, `bisect`, `collections`); bibliotecas externas; classes e funções sem docstring; e se o programa executa sem erro. A branch `main` só recebe código por pull request com essa verificação aprovada.

---

## 6. API de linha de comando (bônus 3.7)

### 6.1 Tabela de comandos

| Comando | Parâmetros | Exemplo |
|---|---|---|
| `buscar` | `@usuario` | `python src/main.py buscar @henrique_nascimento` |
| `sugerir` | `@usuario k` | `python src/main.py sugerir @henrique_nascimento 5` |
| `comunidades` | — | `python src/main.py comunidades` |
| `posts-entre` | `data1 data2` | `python src/main.py posts-entre 2025-03-01 2025-03-31` |
| `top-seguidos` | `k` | `python src/main.py top-seguidos 10` |
| `top-curtidos` | `k` | `python src/main.py top-curtidos 10` |
| `ranking` | `[--limite N]` | `python src/main.py ranking --limite 20` |
| `ajuda` | — | `python src/main.py ajuda` |
| opção `--json` | em qualquer comando | `python src/main.py top-seguidos 3 --json > saida.json` |

### 6.2 Exemplos de chamada com a saída obtida

**Saída legível:**
```
> python src/main.py top-seguidos 3
1. @nicolas_mendes — 110 seguidores
2. @renata_pinto — 109 seguidores
3. @mariana_costa — 109 seguidores
(código de saída: 0)
```

**Saída em JSON:**
```
> python src/main.py top-seguidos 3 --json
[{"posicao": 1, "usuario": "@nicolas_mendes", "seguidores": 110}, {"posicao": 2, "usuario": "@renata_pinto", "seguidores": 109}, {"posicao": 3, "usuario": "@mariana_costa", "seguidores": 109}]
(código de saída: 0)

> python src/main.py buscar @henrique_nascimento --json
{"usuario": "@henrique_nascimento", "nome": "Henrique Nascimento", "data_cadastro": "2022-10-26", "seguindo": 10, "seguidores": 12, "posts": 8}
(código de saída: 0)

> python src/main.py comunidades --json
{"comunidades": 18, "tamanhos": [930, 620, 310, 8, 8, 8, 7, 6, 6, 6, 5, 5, 4, 4, 4, 4, 4, 3], "isolados": 58}
(código de saída: 0)
```

A validade do JSON foi conferida lendo a saída com o `ConvertFrom-Json` do PowerShell, que a transformou numa tabela sem erros:

```
> python src/main.py top-seguidos 3 --json | ConvertFrom-Json
posicao usuario         seguidores
------- -------         ----------
      1 @nicolas_mendes        110
      2 @renata_pinto          109
      3 @mariana_costa         109
```

**Erro com código de saída 1** (no PowerShell, o código aparece com `$LASTEXITCODE`):
```
> python src/main.py buscar '@nao_existe'; $LASTEXITCODE
Erro: usuário @nao_existe não encontrado
1
```

### 6.3 Observação de uso no Windows

No PowerShell, `@nome` é um operador especial (*splatting*), que tenta expandir uma variável chamada `nome`. Sem aspas, o PowerShell não repassa o `@usuario` para o programa, e o programa responde corretamente que o usuário não foi informado. Por isso, no PowerShell o usuário deve ser escrito entre aspas simples:

```
python src/main.py buscar '@henrique_nascimento'
```

No bash (Linux, macOS e na verificação do GitHub), as aspas não são necessárias.
