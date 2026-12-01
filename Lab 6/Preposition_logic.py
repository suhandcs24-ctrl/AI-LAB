from itertools import product

def print_truth_table(kb, symbols):
    print(f"{'P':<6} {'Q':<6} {'R':<6} | {'Q->P':<8} {'P->~Q':<8} {'QvR':<8} | {'KB':<6}")
    print("-" * 55)

    kb_true_models = []

    # Iterating over truth values (True/False)
    for values in product([True, False], repeat=len(symbols)):
        model = dict(zip(symbols, values))

        s1 = kb[0](model)
        s2 = kb[1](model)
        s3 = kb[2](model)
        kb_val = s1 and s2 and s3

        if kb_val:
            kb_true_models.append(model)

        print(f"{str(model['P']):<6} {str(model['Q']):<6} {str(model['R']):<6} | "
              f"{str(s1):<8} {str(s2):<8} {str(s3):<8} | {str(kb_val):<6}")

    print("\nModels where KB is True:")
    for m in kb_true_models:
        print(" ", m)


def entails(kb, query, symbols):
    for values in product([True, False], repeat=len(symbols)):
        model = dict(zip(symbols, values))

        # If KB holds in this model, query must also hold
        if all(sentence(model) for sentence in kb):
            if not query(model):
                return False

    return True


symbols = ['P', 'Q', 'R']

# KB Sentences: Q->P, P->~Q, QvR
kb = [
    lambda m: not m['Q'] or m['P'],      # Q -> P
    lambda m: not m['P'] or not m['Q'],  # P -> ~Q
    lambda m: m['Q'] or m['R']           # Q v R
]

queries = {
    "R": lambda m: m['R'],
    "R -> P": lambda m: not m['R'] or m['P'],
    "Q -> R": lambda m: not m['Q'] or m['R']
}

print("=== TRUTH TABLE ===")
print_truth_table(kb, symbols)

print("\n=== ENTAILMENT CHECKS ===")
for name, query in queries.items():
    print(f"Does KB entail '{name}'? : {entails(kb, query, symbols)}")