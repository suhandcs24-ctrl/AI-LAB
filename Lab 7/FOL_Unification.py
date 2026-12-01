import re

def is_variable(t):
    return isinstance(t, str) and t.islower() and len(t) == 1

def is_constant(t):
    return isinstance(t, str) and t.isupper() and len(t) == 1

def occurs_in(var, expr):
    if var == expr:
        return True
    if isinstance(expr, list):
        return any(occurs_in(var, sub) for sub in expr[1:])
    return False

def apply_subst(subst, expr):
    if not subst or subst == "NIL":
        return expr
    if isinstance(expr, str):
        return subst.get(expr, expr)
    if isinstance(expr, list):
        return [expr[0]] + [apply_subst(subst, arg) for arg in expr[1:]]
    return expr

def unify(psi1, psi2):
    if is_variable(psi1) or is_constant(psi1) or is_variable(psi2) or is_constant(psi2):
        if psi1 == psi2:
            return "NIL"
        elif is_variable(psi1):
            if occurs_in(psi1, psi2):
                return "FAILURE"
            else:
                return {psi1: psi2}
        elif is_variable(psi2):
            if occurs_in(psi2, psi1):
                return "FAILURE"
            else:
                return {psi2: psi1}
        else:
            return "FAILURE"

    if isinstance(psi1, list) and isinstance(psi2, list):
        if psi1[0] != psi2[0]:
            return "FAILURE"
        if len(psi1) != len(psi2):
            return "FAILURE"
    else:
        return "FAILURE"

    subst = "NIL"
    l1 = list(psi1)
    l2 = list(psi2)

    for i in range(1, len(l1)):
        s = unify(l1[i], l2[i])

        if s == "FAILURE":
            return "FAILURE"

        if s != "NIL":
            for j in range(i + 1, len(l1)):
                l1[j] = apply_subst(s, l1[j])
                l2[j] = apply_subst(s, l2[j])
            
            if subst == "NIL":
                subst = {}
            for k in subst:
                subst[k] = apply_subst(s, subst[k])
            subst.update(s)

    return subst

def parse_expression(s):
    s = s.replace(" ", "")
    tokens = re.findall(r'[a-zA-Z0-9]+|[\(\),]', s)
    
    def parse(tokens_list):
        if not tokens_list:
            return None
        token = tokens_list.pop(0)
        if tokens_list and tokens_list[0] == '(':
            tokens_list.pop(0)
            args = []
            while tokens_list[0] != ')':
                arg = parse(tokens_list)
                if arg:
                    args.append(arg)
                if tokens_list[0] == ',':
                    tokens_list.pop(0)
            tokens_list.pop(0)
            return [token] + args
        else:
            return token

    try:
        return parse(tokens)
    except Exception:
        return None

if __name__ == "__main__":
    print("=== First-Order Logic Unifier ===")
    print("Format examples: 'P(x, A)' or 'f(x, motherOf(x))'")
    print("Variables are lowercase single characters; Constants/Predicates are uppercase.")
    print("-" * 40)
    
    str1 = input("Enter Expression 1: ")
    str2 = input("Enter Expression 2: ")
    
    psi1 = parse_expression(str1)
    psi2 = parse_expression(str2)
    
    if psi1 is None or psi2 is None:
        print("\nInvalid expression syntax. Please check brackets and commas.")
    else:
        print(f"\nParsed internal structures:")
        print(f"Ψ1: {psi1}")
        print(f"Ψ2: {psi2}")
        print("-" * 40)
        
        result = unify(psi1, psi2)
        print(f"Unification Result: {result}")