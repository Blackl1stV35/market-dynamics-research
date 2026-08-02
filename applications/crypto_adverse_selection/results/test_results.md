# Test results summary

## H1 -- funding level -> forward return, one-sided (b<0 = reversal-consistent)

| asset | h | n | beta_hat | p (circ-shift, one-sided) | p (naive HAC, two-sided) |
|---|---|---|---|---|---|
| btc | 1 | 2483 | -0.1169 | 0.5062 | 0.9423 |
| btc | 3 | 2481 | -1.0881 | 0.4333 | 0.7894 |
| btc | 7 | 2477 | -9.5827 | 0.1089 | 0.2410 |
| btc | 14 | 2470 | -21.1569 | 0.0550 | 0.0953 |
| eth | 1 | 2405 | 2.2414 | 0.9720 | 0.1829 |
| eth | 3 | 2403 | 5.5082 | 0.9590 | 0.1343 |
| eth | 7 | 2399 | 7.7371 | 0.8596 | 0.2798 |
| eth | 14 | 2392 | 13.3095 | 0.8436 | 0.2917 |

## H1b -- funding acceleration (exploratory, two-sided)

| asset | h | beta_hat | p (circ-shift) | p (naive HAC) |
|---|---|---|---|---|
| btc | 1 | -0.0487 | 0.9780 | 0.9833 |
| btc | 3 | 1.5109 | 0.6927 | 0.7972 |
| btc | 7 | 8.7511 | 0.3413 | 0.5012 |
| btc | 14 | -14.5943 | 0.3108 | 0.3901 |
| eth | 1 | -0.9072 | 0.6422 | 0.7229 |
| eth | 3 | -0.5563 | 0.9250 | 0.9324 |
| eth | 7 | -0.6419 | 0.9550 | 0.9640 |
| eth | 14 | -12.3769 | 0.4088 | 0.6082 |

## H2 -- OHLCV order-flow proxy (exploratory, two-sided)

| asset | h | beta_hat | p (circ-shift) | p (naive HAC) | sign vs H1 beta |
|---|---|---|---|---|---|
| btc | 1 | 0.0002 | 0.3473 | 0.5676 | OPPOSITE sign from funding |
| btc | 3 | 0.0005 | 0.3848 | 0.5397 | OPPOSITE sign from funding |
| btc | 7 | 0.0005 | 0.7246 | 0.7950 | OPPOSITE sign from funding |
| btc | 14 | 0.0009 | 0.6332 | 0.6953 | OPPOSITE sign from funding |
| eth | 1 | 0.0003 | 0.1654 | 0.4307 | same sign as funding |
| eth | 3 | 0.0010 | 0.1394 | 0.2914 | same sign as funding |
| eth | 7 | 0.0028 | 0.0465 | 0.0776 | same sign as funding |
| eth | 14 | 0.0059 | 0.0050 | 0.0206 | same sign as funding |

## H1 pre-registered verdict

```json
{
  "n_cells": 8,
  "n_negative_significant_p05": 0,
  "n_negative_sign": 4,
  "criterion": ">=5/8 significant AND >=6/8 negative-signed for 'H1 supported'",
  "H1_supported": false
}
```