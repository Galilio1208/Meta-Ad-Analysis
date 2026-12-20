# Facebook and Instagram campaign performance

**Saurabh Malik** · [Analytics portfolio](https://github.com/Galilio1208/ecommerce-dashboard/tree/main/portfolio) · [MRI capacity planning](https://github.com/Galilio1208/ecommerce-dashboard/tree/main/portfolio/hospital-capacity-review) · [Grid peak response](https://github.com/Galilio1208/ecommerce-dashboard/tree/main/portfolio/grid-peak-planning)

[Power BI template](MetaAdsReport.pbit) · [Business requirements](Bussiness%20Requirement.pdf) · [Data model](Domain%20Knowledge.pdf) · [Findings](Dashboard%20Insights.pdf)

## Where does the funnel diverge?

Instagram's displayed click-through rate leads by **0.10 percentage points**, but its click-to-purchase conversion trails by **0.39 points**. Before moving budget, compare post-click performance for campaigns with the same objective, audience and attribution window.

| Metric | [Facebook](Facebook%20Dashboard.png) | [Instagram](Instagram%20Dashboard.png) |
| --- | ---: | ---: |
| Impressions | 216,000 | 123,800 |
| Click-through rate | 11.76% | 11.86% |
| Purchases per click | 5.21% | 4.82% |
| Purchases per impression | 0.61% | 0.57% |

The values come from the two saved views. The dashboard rounds counts. Multiplying click-through rate by conversion rate reproduces the purchase rate to the displayed precision.

![Facebook funnel and engagement by time, geography, audience and ad type](Facebook%20Dashboard.png)

## How to test a budget change

1. **Match campaigns.** Align dates, objectives and attribution rules. Compare format, audience and placement together to separate creative effects from differences in campaign mix.
2. **Reconcile spend.** Both views show a 2.5M budget. Check the campaign filter and join before treating that as separate platform spend. Use actual spend and attributed revenue for return on ad spend.
3. **Test the landing experience.** Randomise a page variation within each platform. Use purchases per eligible click as the primary outcome and monitor acquisition cost and order value before scaling.

## Power BI model

The [schema](Domain%20Knowledge.pdf) describes an `ad_events` fact table with ads, campaigns and users as dimensions. Aggregate events before joining campaign budgets to avoid repeating spend. Recalculate rates from totals when slicing by time, country or audience.

Open the template in Power BI Desktop with compatible source tables. The repository provides the report template, screenshots and documentation. The raw event tables are required for a fresh data load.
