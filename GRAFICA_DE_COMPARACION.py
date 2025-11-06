import matplotlib.pyplot as plt

fitness_original = [1200, 1500, 1700, 1750, 1800, 1820, 1830, 1835]
fitness_mejorado = [1200, 1800, 2400, 3100, 3500, 4000, 4300, 4500]

# Generaciones 
generaciones_original = list(range(len(fitness_original)))
generaciones_mejorado = list(range(len(fitness_mejorado)))


plt.figure(figsize=(10,5))

plt.plot(generaciones_original, fitness_original, label="Algoritmo Original")
plt.plot(generaciones_mejorado, fitness_mejorado, label="Algoritmo Mejorado")

plt.xlabel("Generaciones")
plt.ylabel("Fitness")
plt.title("Comparación: Algoritmo Original vs Mejorado")
plt.legend()
plt.grid(True)

#gráfica
plt.show()
