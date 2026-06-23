import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from american_put import crr_put_price, extract_boundary

# Baseline Parameters
S0, K, T, r, sigma, steps = 100, 100, 1.0, 0.05, 0.25, 500

# Task 2 & 3: Base Calculations
p_american = crr_put_price(S0, K, T, r, sigma, steps, american=True)
p_european = crr_put_price(S0, K, T, r, sigma, steps, american=False)
premium = p_american - p_european

print("=== Base Pricing Results ===")
print(f"American Put Price: {p_american:.6f}")
print(f"European Put Price: {p_european:.6f}")
print(f"Early-Exercise Premium: {premium:.6f}\n")

# Task 5: Convergence Table Generation
print("=== Convergence Table ===")
steps_list = [25, 50, 100, 200, 500, 1000]
print("| Steps | American Put | European Put | Premium |")
print("|---|---|---|---|")
for s in steps_list:
    amer = crr_put_price(S0, K, T, r, sigma, s, american=True)
    euro = crr_put_price(S0, K, T, r, sigma, s, american=False)
    print(f"| {s:4d} | {amer:.6f} | {euro:.6f} | {amer-euro:.6f} |")
print()

# Task 6: Plotting the American Put Price Surface
spots = np.linspace(60, 140, 41)
maturities = np.linspace(0.05, 2.0, 40)
S_grid, T_grid = np.meshgrid(spots, maturities)
V_grid = np.zeros_like(S_grid)

for i, t in enumerate(maturities):
    for j, s in enumerate(spots):
        # Scale pricing steps proportional to the maturity grid element
        sub_steps = max(1, int(round((t / T) * steps)))
        V_grid[i, j] = crr_put_price(s, K, t, r, sigma, sub_steps, american=True)

fig = plt.figure(figsize=(14, 6))

# Left plot: 3D Surface
ax1 = fig.add_subplot(121, projection='3d')
surf = ax1.plot_surface(S_grid, T_grid, V_grid, cmap='viridis', edgecolor='none')
ax1.set_xlabel('Spot Price S0')
ax1.set_ylabel('Time to Maturity T')
ax1.set_zlabel('American Put Price')
ax1.set_title('American Put Price Surface')
fig.colorbar(surf, ax=ax1, shrink=0.5, aspect=10)

# Task 7: Plotting the Early-Exercise Boundary
boundary = extract_boundary(S0, K, T, r, sigma, steps)
valid_boundary = [(t, s) for t, s in boundary if s is not None]
b_times, b_spots = zip(*valid_boundary)

# Right plot: Boundary
ax2 = fig.add_subplot(122)
ax2.plot(b_times, b_spots, 'b-', lw=2, label='Exercise Boundary S*(t)')
ax2.axhline(K, color='r', linestyle='--', label='Strike K')
ax2.fill_between(b_times, b_spots, 50, color='grey', alpha=0.15, label='Stopping Region')
ax2.set_xlabel('Time t')
ax2.set_ylabel('Boundary Stock Price')
ax2.set_title('American Put Exercise Boundary')
ax2.set_xlim(0, T)
ax2.set_ylim(50, 110)
ax2.grid(True, linestyle=':', alpha=0.6)
ax2.legend()

plt.tight_layout()
plt.savefig('figures_output.png', dpi=150)
plt.show()