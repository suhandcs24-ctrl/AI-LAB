def alpha_beta(node, depth, alpha, beta, maximizing):

    if isinstance(node, int):
        return node

    if maximizing:
        value = float('-inf')

        for i, child in enumerate(node):
            value = max(value, alpha_beta(
                child, depth + 1, alpha, beta, False))

            alpha = max(alpha, value)

            if alpha >= beta:
                print("Pruned:", node[i+1:])
                break

        return value

    else:
        value = float('inf')

        for i, child in enumerate(node):
            value = min(value, alpha_beta(
                child, depth + 1, alpha, beta, True))

            beta = min(beta, value)

            if beta <= alpha:
                print("Pruned:", node[i+1:])
                break

        return value


# Game tree
tree = [
    [[10, 9], [14, 18]],
    [[5, 4], [50, 3]]
]

# Initial values
alpha = float('-inf')
beta = float('inf')

# Apply Alpha-Beta Pruning
result = alpha_beta(tree, 0, alpha, beta, True)

print("Optimal value of root node:", result)