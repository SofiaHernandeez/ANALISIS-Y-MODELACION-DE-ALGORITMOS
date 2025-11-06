import random
import copy
import time
import blosum

# MEJORA: Inicialización de métricas
blosum62 = blosum.BLOSUM(62)
NFE = 0
start_time = time.time()

def get_sequences():
    seq1 = "MGSSHHHHHHSSGLVPRGSHMASMTGGQQMGRDLYDDDDKDRWGKLVVLGAVTQGQKLVVLGAGGVGKSALTIQLIQNHFVDEYDPTIEDSYRKQVVIDGGGVGKSALTIQLIQNHFVDEYDPTIEDSYRKQV"
    seq2 = "MKTLLVAAAVVAGGQGQAEKLVKQLEQKAKELQKQLEQKAKELQKQLEQKAKELQKQLEQKAKELQKQLEQKAGVGKSALTIQLIQNHFVDEYDPTIEDSYRKQVVIDGETCLLDILDTAGQEEYSAMRDQKELQKQLGQKAKEL"
    seq3 = "MAVTQGQKLVVLGAGGVGKSALTIQLIQNHFVDEYDPTIEDSYRKQVVIDGETCLLDILDTAGQEEYSAMRDQYMRTGEGFAVVAGGQGQAEKLVKQLEQKAKELQKQLEQKAKELQKQLEQKAKELQKQLEQKAKELQKQLEQKALCVFAIN"
    return [list(seq1), list(seq2), list(seq3)]

def crear_individuo():
    return get_sequences()

def crear_poblacion_inicial(n=10):
    base = crear_individuo()
    return [ [row[:] for row in base] for _ in range(n) ]

def igualar_longitud_secuencias(individuo, gap='-'):
    max_len = max(len(fila) for fila in individuo)
    return [fila + [gap]*(max_len - len(fila)) for fila in individuo]

def evaluar_individuo_blosum62(individuo):
    global NFE
    NFE += 1
    score = 0
    for col in range(len(individuo[0])):
        for i in range(len(individuo)):
            for j in range(i+1, len(individuo)):
                a, b = individuo[i][col], individuo[j][col]
                score += blosum62[a][b] if a != '-' and b != '-' else -4
    return score

def obtener_best(scores, poblacion):
    idx = scores.index(max(scores))
    return copy.deepcopy(poblacion[idx]), scores[idx]

# MEJORA: Selección por torneo
def seleccion_por_torneo(poblacion, scores, k=3):
    seleccionados = []
    for _ in range(len(poblacion)):
        participantes = random.sample(list(zip(poblacion, scores)), k)
        ganador = max(participantes, key=lambda x: x[1])[0]
        seleccionados.append(copy.deepcopy(ganador))
    return seleccionados

#MEJORA: Mutación dirigida
def mutar_individuo(individuo, n_gaps, p):
    nuevo = []
    for sec in individuo:
        s = sec[:]
        if random.random() < p:
            posiciones = set()
            for _ in range(n_gaps):
                pos = random.randint(0, len(s))
                while pos in posiciones:
                    pos = random.randint(0, len(s))
                posiciones.add(pos)
                s.insert(pos, '-')
        nuevo.append(s)
    return nuevo

def mutar_poblacion_dirigida(poblacion, scores, n_gaps=1):
    promedio = sum(scores) / len(scores)
    return [mutar_individuo(ind, n_gaps, 0.9 if score < promedio else 0.3) for ind, score in zip(poblacion, scores)]

# MEJORA: Cruza adaptativa
def cruzar_individuos_doble_punto(ind1, ind2):
    hijo1, hijo2 = [], []
    for seq1, seq2 in zip(ind1, ind2):
        aa_indices = [i for i, a in enumerate(seq1) if a != '-']
        if len(aa_indices) < 6:
            hijo1.append(seq1[:])
            hijo2.append(seq2[:])
            continue
        intentos = 0
        while True:
            p1, p2 = sorted(random.sample(aa_indices, 2))
            if p2 - p1 >= 5 or intentos > 10:
                break
            intentos += 1
        def cruza(seqA, seqB):
            aaA = [a for a in seqA if a != '-']
            aaB = [a for a in seqB if a != '-']
            nueva = aaA[:p1] + aaB[p1:p2] + aaA[p2:]
            resultado, idx = [], 0
            for a in seqA:
                resultado.append('-' if a == '-' else nueva[idx])
                if a != '-': idx += 1
            return resultado
        hijo1.append(cruza(seq1, seq2))
        hijo2.append(cruza(seq2, seq1))
    return mutar_individuo(hijo1, 1, 0.8), mutar_individuo(hijo2, 1, 0.8)

def cruzar_poblacion_adaptativa(poblacion, scores, umbral=10):
    nueva = []
    indices = list(range(len(poblacion)))
    random.shuffle(indices)
    for i in range(0, len(indices)-1, 2):
        ind1, ind2 = poblacion[indices[i]], poblacion[indices[i+1]]
        s1, s2 = scores[indices[i]], scores[indices[i+1]]
        if abs(s1 - s2) > umbral:
            h1, h2 = cruzar_individuos_doble_punto(ind1, ind2)
            nueva.extend([h1, h2])
        else:
            nueva.extend([copy.deepcopy(ind1), copy.deepcopy(ind2)])
    return nueva

#  MEJORA: Elitismo
def aplicar_elitismo(poblacion, scores, elite):
    poblacion[0] = copy.deepcopy(elite)
    return poblacion

def validar_poblacion_sin_gaps(poblacion, originales):
    for individuo in poblacion:
        for seq, orig in zip(individuo, originales):
            if [a for a in seq if a != '-'] != [a for a in orig if a != '-']:
                return False
    return True

# MEJORA: Bucle principal con salida ordenada
if __name__ == "__main__":
    veryBest = None
    fitnessVeryBest = None
    poblacion = crear_poblacion_inicial(10)
    poblacion = [mutar_individuo(ind, 1, 0.5) for ind in poblacion]
    poblacion = [igualar_longitud_secuencias(ind) for ind in poblacion]
    scores = [evaluar_individuo_blosum62(ind) for ind in poblacion]
    poblacion = seleccion_por_torneo(poblacion, scores)
    elite, fitness_elite = obtener_best(scores, poblacion)

    print("\n INICIO DE LA CORRIDA GENÉTICA\n")

    for generaciones in range(1000):
        poblacion = cruzar_poblacion_adaptativa(poblacion, scores)
        poblacion = mutar_poblacion_dirigida(poblacion, scores)
        poblacion = [igualar_longitud_secuencias(ind) for ind in poblacion]
        poblacion = aplicar_elitismo(poblacion, scores, elite)
        scores = [evaluar_individuo_blosum62(ind) for ind in poblacion]
        best, fitness_best = obtener_best(scores, poblacion)

        if veryBest is None or fitness_best > fitnessVeryBest:
            veryBest = best
            fitnessVeryBest = fitness_best

        end_time = time.time()
        transcurrido = end_time - start_time
        print(f"Generación {generaciones+1:>4} | Fitness: {fitnessVeryBest:>6} | NFE: {NFE:<5} | Tiempo: {transcurrido:.4f} s")

    print(veryBest)
    print("\n Validación de integridad:", validar_poblacion_sin_gaps(poblacion, get_sequences()))
