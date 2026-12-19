# LICENSE

This license covers the whole super archive. / Эта лицензия покрывает весь супер-архив.

## Code

The Python sources (`src/`), the lab generator and the build scripts of this
package are released under the **MIT License**:

```
MIT License

Copyright (c) 2026 the P35 · THE REAL GYRE authors (Phase-Gyre Atlas continuation)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Data

All datasets consumed and shipped are **NOAA products in the public domain**
(IBTrACS v04r01, HURDAT2, NDBC stdmet, NCEP/NCAR Reanalysis-1). NOAA does not
require attribution for its public-domain data, but this package cites every
source in `DATA_SOURCES.md` as a matter of scientific hygiene.

## Relationship to the upstream program

This package is an editorial + computational continuation of the
[navier-stokes-b / B·BRIDGE / Phase-Gyre Atlas](https://github.com/wild8highlander/navier-stokes-b)
research program. The archive's own pinned protocols carried in
`data/archive_anchor/` remain under the upstream program's licence (**IPL–RP–1.0**,
see `LICENSE.md` upstream); they are quoted verbatim and re-distributed here for
self-containment of the bridge, unmodified.
