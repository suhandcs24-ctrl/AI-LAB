import re

# Global counter to generate unique variable names for standardization
var_counter = 0


def is_variable(term):
    """Variables are represented as lowercase identifiers (e.g., x, y, p, q, x_1)."""
    return (
        isinstance(term, str)
        and term.islower()
        and "(" not in term
        and term.replace("_", "").isalnum()
    )


def parse_atom(atom_str):
    """Parses 'Predicate(arg1, arg2)' into ('Predicate', ['arg1', 'arg2'])."""
    atom_str = atom_str.strip()
    match = re.match(r"^([A-Za-z0-9_]+)\((.*)\)$", atom_str)
    if not match:
        raise ValueError(
            f"Invalid predicate format: '{atom_str}'. Expected format: Predicate(arg1, arg2)"
        )
    pred = match.group(1)
    args = [arg.strip() for arg in match.group(2).split(",") if arg.strip()]
    return (pred, args)


def format_atom(atom):
    """Formats ('Predicate', ['arg1', 'arg2']) back to 'Predicate(arg1, arg2)'."""
    return f"{atom[0]}({', '.join(atom[1])})"


def substitute(theta, x):
    """Applies substitution dictionary theta to a term, atom, or list of atoms."""
    if isinstance(x, str):
        while x in theta:
            x = theta[x]
        return x
    elif isinstance(x, tuple):  # Atomic sentence: (Predicate, [args])
        return (x[0], [substitute(theta, arg) for arg in x[1]])
    elif isinstance(x, list):
        return [substitute(theta, item) for item in x]
    return x


def occurs_check(var, x, theta):
    """Prevents infinite loops during unification."""
    if var == x:
        return True
    elif isinstance(x, str) and x in theta:
        return occurs_check(var, theta[x], theta)
    elif isinstance(x, list):
        return any(occurs_check(var, item, theta) for item in x)
    return False


def unify_var(var, x, theta):
    if var in theta:
        return unify(theta[var], x, theta)
    elif isinstance(x, str) and x in theta:
        return unify(var, theta[x], theta)
    elif occurs_check(var, x, theta):
        return None
    else:
        new_theta = theta.copy()
        new_theta[var] = x
        return new_theta


def unify(x, y, theta=None):
    """Standard Unification algorithm for FOL terms and predicates."""
    if theta is None:
        theta = {}
    if x == y:
        return theta
    elif is_variable(x):
        return unify_var(x, y, theta)
    elif is_variable(y):
        return unify_var(y, x, theta)
    elif isinstance(x, tuple) and isinstance(y, tuple):
        if x[0] != y[0] or len(x[1]) != len(y[1]):
            return None
        return unify(x[1], y[1], theta)
    elif isinstance(x, list) and isinstance(y, list):
        if len(x) != len(y):
            return None
        for xi, yi in zip(x, y):
            theta = unify(xi, yi, theta)
            if theta is None:
                return None
        return theta
    else:
        return None


def standardize_variables(rule):
    """Replaces all variables in a rule with fresh, unique variable names."""
    global var_counter
    var_counter += 1
    premises, conclusion = rule
    mapping = {}

    def rename_atom(atom):
        new_args = []
        for arg in atom[1]:
            if is_variable(arg):
                if arg not in mapping:
                    mapping[arg] = f"{arg}_{var_counter}"
                new_args.append(mapping[arg])
            else:
                new_args.append(arg)
        return (atom[0], new_args)

    new_premises = [rename_atom(p) for p in premises]
    new_conclusion = rename_atom(conclusion)
    return (new_premises, new_conclusion)


def is_renaming(atom1, atom2):
    """Checks if atom1 and atom2 are identical up to variable renaming."""
    theta = unify(atom1, atom2, {})
    if theta is None:
        return False
    mapped_vals = set()
    for k, v in theta.items():
        if not is_variable(v) or v in mapped_vals:
            return False
        mapped_vals.add(v)
    return True


def find_all_substitutions(premises, facts, theta):
    """Finds all valid substitutions theta that satisfy all premises against known facts."""
    if not premises:
        yield theta
        return

    first_premise = substitute(theta, premises[0])
    rest_premises = premises[1:]

    for fact in facts:
        new_theta = unify(first_premise, fact, theta.copy())
        if new_theta is not None:
            yield from find_all_substitutions(rest_premises, facts, new_theta)


def fol_fc_ask(facts, rules, alpha):
    """Implementation of FOL-FC-ASK(KB, alpha) from the lab manual."""
    for fact in facts:
        phi = unify(fact, alpha, {})
        if phi is not None:
            return phi

    while True:
        new_sentences = []
        for rule in rules:
            premises, conclusion = standardize_variables(rule)

            for theta in find_all_substitutions(premises, facts, {}):
                q_prime = substitute(theta, conclusion)

                already_exists = any(
                    is_renaming(q_prime, existing)
                    for existing in (facts + new_sentences)
                )

                if not already_exists:
                    new_sentences.append(q_prime)
                    print(f"  [Inferred]: {format_atom(q_prime)}")

                    phi = unify(q_prime, alpha, {})
                    if phi is not None:
                        return phi

        if not new_sentences:
            return False

        facts.extend(new_sentences)


def main():
    print("=== First-Order Logic: Forward Chaining (FOL-FC-ASK) ===")
    print("Syntax Rules:")
    print("  - Constants: Start with UPPERCASE (e.g., Robert, A, T1, America)")
    print("  - Variables: All lowercase (e.g., x, y, p, q, r)")
    print("  - Implication: Premise1 ^ Premise2 => Conclusion\n")

    facts = []
    rules = []

    num_facts = int(input("Enter the number of initial facts: "))
    print("Enter each fact (e.g., American(Robert)):")
    for i in range(num_facts):
        fact_str = input(f"  Fact {i+1}: ").strip()
        facts.append(parse_atom(fact_str))

    num_rules = int(input("\nEnter the number of rules: "))
    print(
        "Enter each rule (e.g., American(p) ^ Weapon(q) ^ Sells(p, q, r) ^ Hostile(r) => Criminal(p)):"
    )
    for i in range(num_rules):
        rule_str = input(f"  Rule {i+1}: ").strip()
        if "=>" not in rule_str:
            raise ValueError(
                "Rule must contain '=>' separating premises and conclusion."
            )
        lhs, rhs = rule_str.split("=>")
        premises = [parse_atom(p) for p in lhs.split("^")]
        conclusion = parse_atom(rhs)
        rules.append((premises, conclusion))

    query_str = input("\nEnter the query to prove (e.g., Criminal(Robert)): ").strip()
    alpha = parse_atom(query_str)

    print("\n--- Starting Forward Chaining Inference ---")
    result = fol_fc_ask(facts, rules, alpha)

    print("\n--- Result ---")
    if result is not False:
        print(f"Query '{format_atom(alpha)}' is PROVED (True)!")
        if result:
            print(f"Substitution: {result}")
    else:
        print(f"Query '{format_atom(alpha)}' CANNOT be proved (False).")


if __name__ == "__main__":
    main()