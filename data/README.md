# Data Provenance, Deduplication, and Split Rules

## Rule
Use **public data only**. Do not include any dataset in training or evaluation until its source URL/citation, access date, license/terms, and language are verified and logged below.

## Source Log Template
| Dataset / Source | URL or Citation | Access Date | License / Terms | Language(s) | Transformations Applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Kisan Call Centre (KCC) [verify] | [Add verified public URL] | YYYY-MM-DD | [Verify public terms] | hi, gu, mr, en | Deduplication + normalization |
| ICAR / KVK / State PoP [verify] | [Add verified public URL] | YYYY-MM-DD | [Verify public terms] | hi, gu, mr, en | Extractive snippet formatting |
| Govt Schemes / AI4Bharat [verify] | [Add verified public URL] | YYYY-MM-DD | [Verify public terms] | hi, gu, mr, en | Deduplication + split check |

## KCC Deduplication & Zero Train/Test Overlap Procedure
1. **Text normalization:** Apply Unicode `NFKC`, lowercase/casefold, strip punctuation/diacritics for matching, and collapse whitespace.
2. **Exact & normalized deduplication:** Remove exact duplicates and identical normalized `(query, answer/category)` pairs from KCC records before splitting.
3. **Near-duplicate check:** Remove near-duplicate records above a high character/word n-gram overlap threshold before creating splits.
4. **Zero train/test overlap:** Assign records into disjoint train and test groups so no exact, normalized, or near-duplicate item appears in both train and test.
