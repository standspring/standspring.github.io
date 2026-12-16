from math import comb, exp, log, log1p


def log_likelihood(p, k=7, n=10):
    if not 0 <= k <= n or not 0 <= p <= 1:
        raise ValueError("0 <= k <= n, 0 <= p <= 1이어야 합니다.")
    if p == 0:
        return 0.0 if k == 0 else float("-inf")
    if p == 1:
        return 0.0 if k == n else float("-inf")
    return log(comb(n, k)) + k * log(p) + (n - k) * log1p(-p)


def main():
    for p in (0.1, 0.3, 0.5, 0.7, 0.9):
        ell = log_likelihood(p)
        print(f"p={p:.1f}  L={exp(ell):.9f}  logL={ell:.6f}")

    grid = [i / 1000 for i in range(1001)]
    estimate = max(grid, key=log_likelihood)
    ratio = exp(log_likelihood(0.7) - log_likelihood(0.5))
    print(f"grid MLE={estimate:.3f}")
    print(f"L(0.7) / L(0.5)={ratio:.6f}")


if __name__ == "__main__":
    main()
