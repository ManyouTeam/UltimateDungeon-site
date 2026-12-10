# ➗ Math expressions

Use math expressions in numeric calculations such as damage formulas. Enable `math.enabled` in `config.yml` first. It is enabled by default.

<a id="result-precision"></a>

## Rounding

`math.scale` controls the number of decimal places in results. UltimateDungeon rounds `HALF_UP`.

```yaml
math:
  scale: 2
```

For example, at `scale: 2`, multiplying `10` by `0.333333` gives `3.33`.

## Operators and constants

* `()` evaluates the contents first (`3 * (4 + 1)`).
* `$` marks a variable (`$1 / 3`).
* `e` is Euler's number (`log(e)`). `pi` is π (`sin(pi)`).
* `+` adds (`1 + 1`). `-` subtracts or negates (`3-2`, `-(4+2)`).
* `/` divides (`3 / 4`). `*` multiplies (`2 * 3`).
* `^` raises to a power (`3^3`). `%` returns the remainder (`7 % 4`).
* `abs` returns absolute value (`abs$1`, `abs-1`).
* `round` rounds to the nearest integer (`round1.5`, `round(2.3)`).
* `ceil` rounds up (`ceil1.05`). `floor` rounds down (`floor0.95`).
* `rand` draws from zero to the given bound (`rand4`).
* `log` takes a natural logarithm (`log(e)`).
* `sqrt` and `cbrt` take square and cube roots (`sqrt4`, `cbrt(8)`).
* `sin`, `cos`, and `tan` give sine, cosine, and tangent (`sin$2`, `cos(2*pi)`, `tanpi`).
* `asin`, `acos`, and `atan` give inverse sine, cosine, and tangent (`asin$2`, `acos0.45`, `atan1`).
* `sinh` and `cosh` give hyperbolic sine and cosine (`sinh(4)`, `cosh(4)`).
* `true` and `false` are boolean constants for `1` and `0`.
* `=` or `==` tests equality (`1 = 1` gives `1`; `1 = 3` gives `0`).
* `!=` tests inequality (`1 != 2` gives `1`; `1 != 1` gives `0`).
* `>`, `<`, `>=`, and `<=` compare order (`1 > 0`, `0 < 1`, `1 >= 1`, `0 <= 1`).
* `|` or `||` is logical OR (`true | false`). `&` or `&&` is logical AND (`true & true`). `!` is logical NOT (`!true`).

## Functions

All functions below, including `piecewise()`, require both `math.enabled: true` and `math.enable-function: true`.

| Function | Returns | Example |
| --- | --- | --- |
| `sum(...)` | Sum | `sum(1, 2, 3)` → `6` |
| `max(...)` | Maximum | `max(5, 12, 8)` → `12` |
| `min(...)` | Minimum | `min(5, 12, 8)` → `5` |
| `avg(...)` | Average | `avg(10, 20, 30)` → `20` |
| `random(...)` | Random decimal in the given range | `random(2, 5)` → at least 2, less than 5 |
| `piecewise(...)` | Value for the first true condition | `piecewise(3 < 5, 10, 20)` → `10` |

`sum`, `max`, `min`, and `avg` return `0` with no arguments.

### Random draws

* `random()` draws from zero to one.
* `random(4)` draws from zero to four. With a negative argument, `random(-4)` draws from −4 to zero.
* `random(2, 5)` draws from two to five. The bounds can be given in either order. Any further arguments are ignored.

The lower bound is inclusive and the upper bound is exclusive. Identical bounds return that value: `random(0)` returns `0` and `random(5, 5)` returns `5`.

### Piecewise values

`piecewise(condition1, value1, condition2, value2, default)` returns the value for the first true condition, or the default if none match. For example, `piecewise(3 < 5, 10, 20)` returns `10`. Every argument is evaluated first, so all branches must be valid expressions.

See [Power conditions and event modifiers](../dungeons/powers/conditions-and-modifiers.md) for dungeon examples.
