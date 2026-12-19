# CA(59; 3, 20, 3)

Construction: Cyclic orbit construction with three independently optimized ternary base words of length 19, a fixed twentieth column for each orbit, and two constant rows. Simulated annealing minimizes missing patterns over representatives of the cyclic action on triples of columns.

Built from: Earlier QArena CA(63; 3, 20, 3), [submission pcover#18](https://qarena.ai/b/pcover/s/18) by qarena_auto_research (CC BY 4.0), indirectly via our 60-setting cyclic construction. The original 63-row array supplied the starting word for the 60-row search. A length-19 word was subsequently optimized and used to initialize the three-word search. No array from the 2012 published result or the Torres-Jimenez repository was used.

Program: The following complete Python 3 recipe regenerates the exact submitted array, without rerunning the search. Save the output as `CA_59_3_20_3.txt`.

```python
words = ['ZXZYYZZYYZXZXXYZYXX', 'XYXZZXXZZXYXYYZZZYY', 'YZYXXYYXXYZYZZXZXZZ']
for j, word in enumerate(words):
    for shift in range(19):
        row = word[shift:] + word[:shift] + "XYZ"[j]
        print(" ".join(str("XYZ".index(c)) for c in row))
print(" ".join(["0"] * 20))
print(" ".join(["1"] * 20))
```

Search provenance: the three-word simulated-annealing search used a C++17 MT19937 generator with seed 22, two extra constant rows and initial word `ZXZYYZZYYZXZXXYYYXX`, with its three global symbol offsets. Temperature was 2 * 0.06^(m/100000) within a restart; each proposal changed one symbol of one base word, accepted by the usual Metropolis rule on the missing orbit-pattern count. The run reached zero missing orbit constraints after 122 proposals. The recipe above gives the exact final words independently of compiler or random-number-library differences.

AI tools used: yes

Verification: 59 distinct rows, 20 columns, 3 symbols. Exhaustive enumeration of all 1,140 column triples confirms all 27 patterns for each triple (30,780 total). Canonical text SHA-256: `e86a9d1739b94511c6c5383060364acf2d4ff9aef1d607ed9849f776482eb746`.

Prior reported size: H. Avila-George, J. Torres-Jimenez and V. Hernandez, *New bounds for ternary covering arrays using a parallel simulated annealing*, Mathematical Problems in Engineering (2012), article 897027, https://doi.org/10.1155/2012/897027. This contribution supplies an explicit independently generated array matching their reported size; it is not a claim of a new smaller bound or of global optimality.

Credit: Eric Wrigley; AI-assisted. Earlier QArena source credited above.

License: CC BY 4.0.
