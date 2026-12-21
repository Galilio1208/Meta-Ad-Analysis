# Media buying decision brief

**Decision owner** · Paid media lead<br>
**Current action** · Keep the existing split and request delivered spend by platform, date and campaign. Test the carousel finding first.

The [pricing explorer](dashboard.html) shows a useful exception to the blended result. At the saved rates Instagram needs a **6.70% lower CPM** across all formats to equal Facebook's cost per recorded purchase. For carousel placements, Instagram records 0.61 purchases per 100 impressions versus 0.59 on Facebook. That ratio supports an Instagram CPM **3.39% higher** at parity. The video comparison points the other way, requiring a **14.52% discount**. Check whether the same campaigns ran on both platforms before drawing a buying conclusion.

## Business requirements

| ID | Requirement | Accountable role | Evidence for sign-off |
| --- | --- | --- | --- |
| M1 | Compare purchases at the same impression volume | Media analyst | Show both platform rates and purchase events per 100,000 impressions |
| M2 | Separate observed rates from modeled prices | Finance partner | The price slider changes the modeled index while the saved figures stay fixed |
| M3 | Identify when a result can reverse through rounding | BI developer | Show the minimum and maximum price ceiling for the selected format |
| M4 | Protect the budget from double counting | Campaign owner | Reconcile actual invoices to platform delivery before moving funds |

These are proposed responsibilities. The model covers recorded purchase events. It has no verified ad spend, deduplicated orders or margin.

## Data architecture

```mermaid
flowchart LR
    A["Facebook and Instagram screenshots"] --> B["Two platform cards"]
    A --> C["Eight format rows"]
    D["Power BI template"] --> E["Check DAX and filter direction"]
    B --> F["Funnel decomposition"]
    E --> F
    C --> G["Rounding checks"]
    F --> H["Price ceilings"]
    G --> H
    H --> I["Offline scenario dashboard"]
```

The source tables are [overall cards](data/saved_views.csv) and [format rows](data/saved_formats.csv). The latter preserve the rounded labels from the bottom-right tables of the [Facebook](Facebook%20Dashboard.png) and [Instagram](Instagram%20Dashboard.png) views. In those tables PR is purchases per impression and CR is purchases per click. A row represents one platform and format combination. Totals come from the platform cards. Summing individually rounded format counts would distort exposure.

The all-format comparison multiplies CTR and purchases per click because each card has two decimal places in percentage points. Format CTR and CR have one decimal place. For those rows, use the direct purchase rate shown to two decimals. The validation checks that the possible product of the rounded CTR and CR intersects the displayed PR interval. The sensitivity range varies each input by half of its final reported digit.

## Buying process

```mermaid
flowchart TD
    A["Select one format"] --> B["Calculate the CPM parity range"]
    B --> C{"Actual spend and comparable campaigns available?"}
    C -->|No| D["Retain budget and request extracts"]
    C -->|Yes| E{"Measured price advantage outside rounding range?"}
    E -->|No| F["Hold allocation and review the data"]
    E -->|Yes| G["Run a controlled pilot"]
    G --> H["Review net contribution and attribution"]
```

Set Facebook CPM to 100. The Instagram ceiling is 100 × Instagram purchases per impression ÷ Facebook purchases per impression. The postulated change in Instagram purchase rate multiplies the numerator. For instance, +10% multiplies it by 1.10. Purchase cost index equals 100 × selected Instagram price ÷ ceiling. The controls describe scenarios, with no measured uplift implied.

## Validation and user acceptance

| Check | Verified result or expected behavior |
| --- | --- |
| Input coverage | Two saved platforms, four ad formats each, no missing or duplicate platform-format keys |
| Saved model | Three event relationships, two page filters, four source schemas and core rate expressions checked by [analysis.py](analysis.py) |
| Reset | At equal CPM and unchanged rates, the ceiling is 93.30 and the purchase cost index is 107.18 |
| Rounding | Set the price index to 93.3 for all formats. The comparison becomes indeterminate within display precision |
| Format selection | Carousel gives a 103.39 ceiling. Video gives 85.48. Both use their direct purchase rates |
| Revenue protection | The two 2.5M cards represent the same planned campaign budget under the model's filter direction. Neither belongs in platform cost |

Run `python analysis.py --check`, `python refresh_dashboard.py --check` and `python -m unittest -v`. Use `python refresh_dashboard.py` to regenerate the embedded JSON from the CSV inputs. The chart and calculations open directly from the downloaded HTML file.

## Staged delivery

1. **Reconcile delivery.** Finance supplies billed cost and credits by day, platform and campaign. Marketing supplies the attribution window, objective and placement. Account for currency and timezone. Reject duplicate spend keys and unmatched campaigns. The [source validation guide](powerbi/) covers the original four template inputs. Actual spend requires a separate source.
2. **Validate reporting.** BI runs the original exports through the model, checks one campaign against the invoice, verifies date slicers, then reconciles distinct purchases, cancellations and refunds with the order system.
3. **Test the threshold.** The campaign owner defines matched inventory, an experiment duration and the smallest worthwhile change in contribution. Review realized contribution after media cost before expanding. Retain the current allocation if attribution remains ambiguous.

**Limits.** The modelled source exports are unavailable. The dashboard is reproducible from the saved snapshots only. The range reflects rounding, with no estimate of sampling uncertainty, incremental effect or profitability. Desktop refresh and the proposed pilot remain unverified.
