# Acetic acid titration

This experiment compares 25.00 mL samples of 0.0500 M and 0.1000 M acetic acid titrated with 0.1000 M sodium hydroxide. Doubling the initial acid concentration doubles the equivalence volume, while both half-equivalence points stay near the model’s pKa of 4.76.

![Titration curves for 0.0500 M and 0.1000 M acetic acid, with half-equivalence and equivalence marked on each curve.](titration.svg)

## Reproduce the figure

Run these commands with Python 3.10 or later. The generator and tests use only the standard library.

```sh
python titration_svg.py
python -m unittest -v
```

The generator writes `titration.svg` by default. To use a different filename, pass it as an argument, for example `python titration_svg.py my-curve.svg`.

## Equilibrium model

The model assumes additive volumes and ideal aqueous equilibrium at 25 °C, with $K_a = 10^{-4.76}$ and $K_w = 10^{-14}$. At each volume, the solver bisects on pH between 0 and 14 until the bracket is less than or equal to $10^{-8}$ pH units wide. For $h = 10^{-\mathrm{pH}}$, it solves the following charge balance, where $C_T$ is the diluted total concentration of acetic acid and acetate and $C_{\mathrm{Na}}$ is the sodium concentration from the added titrant.

$$
h + C_{\mathrm{Na}} - \frac{K_w}{h} - C_T \frac{K_a}{K_a + h} = 0
$$

The equivalence volume comes from the stoichiometric mole balance $C_b V_{\mathrm{eq}} = C_a V_a$. The half-equivalence volume is $V_{\mathrm{eq}}/2$. The solver evaluates the pH at both volumes. [OpenStax, Acid–Base Titrations](https://openstax.org/books/chemistry-atoms-first-2e/pages/14-7-acid-base-titrations)

| Starting acetic acid | Half-equivalence volume | pH | Equivalence volume | pH |
| --- | ---: | ---: | ---: | ---: |
| 0.0500 M | 6.25 mL | 4.7608 | 12.50 mL | 8.6415 |
| 0.1000 M | 12.50 mL | 4.7605 | 25.00 mL | 8.7295 |
