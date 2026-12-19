# Covering arrays at strengths three through six

AI tools used: yes

## Construction

The plain files use finite-field linear spaces or multiplicative orbits. In a linear block each column gives a vector of length t over GF(v). Multiply every coefficient vector by these columns. The optional maps permute the symbols in a column separately for each block. Sort the distinct resulting rows and append the saved patch. The search changed generator columns, reassigned symbols, then used density and tabu search on the remaining interactions.

For multiplicative development take one representative of each projective coefficient vector over GF(v+1), with its first nonzero coordinate one. Evaluate the columns and take discrete logs in the specified base. At zeros use the saved free entries, in column order. Add the extra rows, include every simultaneous cyclic shift modulo v, remove duplicates and sort. A nonsingular set of columns covers every requested nonzero lift. The free entries and extra rows address the column sets left singular in all blocks.

The CPHF files encode affine column vectors in the table's base-v convention. Every t-set of columns has a nonsingular minor in at least one generator. Equal leading coordinates in paired generators permit the indicated common rows to be counted once. The file and expansion mode in each certificate determine the full array. The generator searches used affine columns, shared-coordinate pairs, or evaluations on curves. The plane-quartic examples evaluate spaces of conics and cubics with vanishing conditions. The Hermitian quotient examples evaluate monomials on y^3 = x^5 + x over GF(25).

## Built from

Each plain claim identifies its generator data. Where earlier linear blocks were used, source_detail gives Craig Vander Galien's starting array and its text SHA-256. The associated recipes in the vandergalien-round5c submissions supplied the generator columns. No download of a starting array is needed for replay. The claims naming Bai XunDi extend his [Singer-cycle generators](https://doi.org/10.5281/zenodo.24054350) over the field indicated in each row. The other ordinary arrays start from field vectors.

The linear development follows Sherwood, Martirosyan and Colbourn. Related completion methods are due to Torres-Jimenez, Izquierdo-Marquez and coauthors, Bryce and Colbourn, and Nurmela. The certificate rows identify the construction used in each case. Credits include Bai XunDi for the Singer and genus-two constructions and for the higher-genus proposal in [paper C](https://doi.org/10.5281/zenodo.24055371), and Wagner, Colbourn and Simos for pair restrictions. See [Top](https://pure.rug.nl/ws/files/3643581/curvesofgenus.pdf) for the plane quartics and point counts and [Rovi and Izquierdo](https://manypoints.org/upload/1070601654.pdf) for the Hermitian quotient. The claimed improvements concern the explicit array sizes.

## Program

From this directory run `python3 recipes/regenerate.py` with Python 3.11 or later. It uses the standard library and writes the plain files to replay after checking the canonical SHA-256 of each. To compare them, run `for f in CA_*.txt; do cmp "$f" "replay/$f" || exit 1; done`. All final choices are in the recipes, including the free symbols and the patch. No stochastic search has to be repeated.

For the CPHF entries use the table's tools/check_certificates.py with this directory as its argument. Each mode specifies the affine expansion and any paired blocks. Large expansions are best checked directly from the family.
