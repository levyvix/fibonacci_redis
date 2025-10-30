import redis

r = redis.Redis(decode_responses=True)


def fib_cached(n: int) -> int:
    max_n_calculated = r.get("fib:max_n")

    if max_n_calculated is None:
        max_n_calculated = 0
        r.delete("fib:terms")  # Limpar qualquer lixo
    else:
        max_n_calculated = int(max_n_calculated)

    # Validar integridade
    list_size = r.llen("fib:terms")
    if list_size != max_n_calculated:
        print(f"⚠️  Cache corrompido! max_n={max_n_calculated}, list_size={list_size}")
        print("   Limpando e recalculando...")
        r.delete("fib:terms")
        r.delete("fib:max_n")
        max_n_calculated = 0

    # Cache hit
    if max_n_calculated >= n:
        print(f"✅ Cache HIT! fib({n})")
        result = r.lindex("fib:terms", n - 1)

        if result is None:
            raise ValueError(f"ERRO CRÍTICO: índice {n - 1} retornou None! list_size={r.llen('fib:terms')}, max_n={max_n_calculated}")

        return int(result)

    # Cache miss
    print(f"❌ Cache MISS! Calculando até fib({n})")

    if max_n_calculated >= 2:
        # Continuar de onde parou
        a = int(r.lindex("fib:terms", -2))
        b = int(r.lindex("fib:terms", -1))

        new_terms = []
        for i in range(max_n_calculated, n):
            c = a + b
            new_terms.append(c)
            a, b = b, c

        r.rpush("fib:terms", *new_terms)
    else:
        # Calcular do zero
        terms = [1, 1]
        for i in range(2, n):
            terms.append(terms[-1] + terms[-2])

        r.rpush("fib:terms", *terms)

    r.set("fib:max_n", n)

    result = r.lindex("fib:terms", n - 1)
    return int(result)


# Limpar antes de testar
# r.delete("fib:terms")
# r.delete("fib:max_n")

print("1ª chamada: fib(10)")
print(f"Resultado: {fib_cached(10)}\n")

print("2ª chamada: fib(15)")
print(f"Resultado: {fib_cached(15)}\n")

print("3ª chamada: fib(50)")
print(f"Resultado: {fib_cached(50)}\n")

print("4ª chamada: fib(35)")
print(f"Resultado: {fib_cached(35)}\n")
