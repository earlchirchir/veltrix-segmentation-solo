# Veltrix Customer Demand Report (Synthetic Dataset)

Summarises demand across 100,573 deduplicated customers by region, property type, buyer price band, finance type, and payment method.

## 1. Demand by Preferred UK Region Viewed
| preferred_region_viewed | customers | conv_pct | mean_rev |
| --- | --- | --- | --- |
| London | 15706 | 13.2 | 34394.0 |
| North West | 13559 | 16.2 | 41430.0 |
| South East | 11925 | 12.3 | 45048.0 |
| Yorkshire and the Humber | 9201 | 15.4 | 37834.0 |
| West Midlands | 9064 | 15.3 | 35510.0 |
| East of England | 7954 | 12.6 | 41106.0 |
| South West | 6782 | 15.1 | 51412.0 |
| East Midlands | 6673 | 14.0 | 36203.0 |
| Scotland | 6276 | 16.8 | 34200.0 |
| North East | 4519 | 19.2 | 54747.0 |
| Wales | 3665 | 14.4 | 33793.0 |

## 2. Demand by Preferred Property Type
| preferred_property_type | customers | conv_pct | mean_rev |
| --- | --- | --- | --- |
| Flat | 68950 | 15.2 | 35644.0 |
| Semi-detached | 16791 | 11.2 | 46200.0 |
| Detached | 4496 | 14.6 | 55729.0 |
| Bungalow | 3057 | 18.8 | 74643.0 |
| Terraced | 1916 | 18.8 | 49763.0 |
| Maisonette | 114 | 17.5 | 41445.0 |

## 3. Buyer Demand by Cleaned Price Band (Buy Intent Only)
| price_band | customers | conv_pct | mean_rev |
| --- | --- | --- | --- |
| Under £200k | 14560 | 19.6 | 55502.0 |
| £200k–£350k | 31723 | 13.3 | 44077.0 |
| £350k–£500k | 17965 | 11.4 | 45308.0 |
| £500k–£750k | 11709 | 11.3 | 55093.0 |
| £750k+ | 3731 | 10.7 | 71320.0 |

## 4. Demand by Stated Finance Type
| finance_type | customers | conv_pct | mean_rev |
| --- | --- | --- | --- |
| Mortgage | 33378 | 9.9 | 37850.0 |
| Cash | 19464 | 16.7 | 63128.0 |
| Renting | 18213 | 18.4 | 4227.0 |
| Buy-to-let mortgage | 8626 | 27.0 | 83911.0 |
| Mortgage + Lifetime ISA | 8321 | 10.0 | 33776.0 |
| Shared ownership | 5765 | 10.5 | 32189.0 |
| Overseas mortgage | 2929 | 10.0 | 54370.0 |
| Company let | 2672 | 28.3 | 15043.0 |
| Equity release | 1205 | 19.4 | 74448.0 |

## 5. Payment Methods Used Across Completed Transactions (`payments` table)
| payment_method | payments | total_gbp_m | late_pct |
| --- | --- | --- | --- |
| Bank transfer | 46825 | 408.4 | 4.06 |
| Standing order | 32520 | 46.2 | 12.73 |
| CHAPS | 13674 | 3164.6 | 3.26 |
| Card | 10539 | 15.8 | 7.27 |
| International transfer | 2641 | 434.8 | 8.1 |
