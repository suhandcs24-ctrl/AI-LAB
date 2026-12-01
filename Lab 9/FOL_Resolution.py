def unify(x, y, subst):
    if x == y:
        return subst

    if x.startswith("?"):
        subst[x] = y
        return subst

    if y.startswith("?"):
        subst[y] = x
        return subst

    return None


def apply_subst(literal, subst):
    neg, pred, args = literal
    new_args = [subst.get(arg, arg) for arg in args]
    return (neg, pred, new_args)


def resolve(c1, c2):
    for i, l1 in enumerate(c1):
        for j, l2 in enumerate(c2):

            neg1, pred1, args1 = l1
            neg2, pred2, args2 = l2

            if neg1 != neg2 and pred1 == pred2:
                subst = {}

                for a, b in zip(args1, args2):
                    subst = unify(a, b, subst)
                    if subst is None:
                        break

                if subst is not None:
                    remaining = c1[:i] + c1[i+1:] + c2[:j] + c2[j+1:]

                    result = [apply_subst(lit, subst)
                              for lit in remaining]

                    return result

    return None


# Knowledge Base in CNF

C1 = [(True, "food", ["?x"]),
      (False, "likes", ["John", "?x"])]

C2 = [(True, "eats", ["?y", "?z"]),
      (False, "killed", ["?y"]),
      (False, "food", ["?z"])]

C3 = [(False, "eats", ["Anil", "Peanuts"])]

C4 = [(False, "alive", ["Anil"])]

C5 = [(True, "alive", ["?x"]),
      (True, "killed", ["?x"])]

# Negation of Goal:
# John likes peanuts

G = [(True, "likes", ["John", "Peanuts"])]

print("FOL Resolution")

# Step 1: Resolve C1 and G
r1 = resolve(C1, G)
print("Step 1:", r1)

# Step 2: Resolve C2 and C3
r2 = resolve(C2, C3)
print("Step 2:", r2)

# Step 3: Resolve C5 and C4
r3 = resolve(C5, C4)
print("Step 3:", r3)

# Step 4: Resolve Step 2 and Step 3
r4 = resolve(r2, r3)
print("Step 4:", r4)

# Step 5: Resolve Step 1 and Step 4
r5 = resolve(r1, r4)
print("Step 5:", r5)

if r5 == []:
    print("Goal Proved: John likes peanuts")
else:
    print("Goal not proved")