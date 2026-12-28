# Source discovery for Phase 11.10

On 28 December 2026 the search used eight separate queries with up to 12 results each. The exact queries are recorded in the search log. The only eligible source type was a public English HTML manual on the publisher's site. The search returned 95 results. One result was a PDF (manual 97461, query 4) and was excluded before collecting the 94 HTML hits. No identifiers were generated. A document was assigned to its first search query, regardless of its actual product family. Titles in the inventory identify the product.

Search terms used the prefix `site:manuals.toro.com "Recommended Maintenance Schedule"` followed by each of the following phrases in order.

1. Dingo Compact Tool Carrier
2. Z Master Professional Riding Mower
3. GrandStand Mower
4. Groundsmaster
5. Sand Pro
6. stump grinder trencher
7. Multi Pro Sprayer
8. Power Clear Snowthrower

The lookup removed repeated IDs and IDs already in the entire prior 98-document register. It tried the standard HTML location for each indexed ID and kept the original result URL as a fallback. If the source digest matched a previous document, it was excluded. Each retained document contained one recognized English summary table and at least one distinct procedure heading with a separate schedule of marked entries. The inventory records the number of such detail tables and the number of distinct headings per document. The checks concern document structure only. The inventory contains every eligible manual from these eight queries.

The product search terms, source language, publisher markup and search engine ranking determine this convenience sample. The same equipment, terminology and procedures may recur in different releases. A separate assessment must determine which versions apply to a given product and date.

`sources.csv` contains the eligible register. `discovery.csv` contains each HTML hit, the search and source identifiers, the canonical URLs and the retrieval status. The digests refer to the downloaded HTML, which is subject to change.
