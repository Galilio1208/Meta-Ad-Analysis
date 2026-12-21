# Meta Ads | When would Instagram cost less per purchase?

[Interactive case study](https://galilio1208.github.io/Galilio1208/cases/advertising.html) · [2-minute walkthrough](https://galilio1208.github.io/Galilio1208/cases/advertising.html#film) · [Offline dashboard](dashboard.html) · [Implementation plan and acceptance tests](IMPLEMENTATION.md)

[![Verify analysis](https://github.com/Galilio1208/Meta-Ad-Analysis/actions/workflows/analysis.yml/badge.svg?branch=main)](https://github.com/Galilio1208/Meta-Ad-Analysis/actions/workflows/analysis.yml) · [Portfolio](https://galilio1208.github.io/Galilio1208/)

[Saurabh Malik](https://github.com/Galilio1208) · [Power BI template](MetaAdsReport.pbit) · [Facebook view](Facebook%20Dashboard.png) · [Instagram view](Instagram%20Dashboard.png) · [Model review and DAX](powerbi/)

**Hold the budget split until actual media prices are available.** At the rates in the two saved views, Instagram would need to cost about **6.7% less per thousand impressions** than Facebook to match its cost per recorded purchase. A higher click-through rate alone makes a poor case for moving money.

![Starting from Facebook's 612.696 purchase events per 100,000 impressions, changing click rate adds 5.210 and changing purchases per click subtracts 46.254, yielding Instagram's 571.652.](report/funnel.svg)

## Explore the decision

Try **Carousel** and **Video** in the pricing explorer. The [saved format rows](data/saved_formats.csv) imply that carousel could tolerate an Instagram CPM 3.39% higher at parity. Video would require a 14.52% discount. These are price thresholds from rounded rates.

Download the HTML file and open it locally to use the dashboard offline. Run `python refresh_dashboard.py` after rebuilding the analysis, then `python refresh_dashboard.py --check` and `python -m unittest -v` to verify the report.

## Where the gap opens

| Saved dashboard metric | Facebook | Instagram | Instagram minus Facebook |
| --- | ---: | ---: | ---: |
| Clicks per impression | 11.76% | 11.86% | +0.10 pp |
| Engagements per impression | 13.56% | 13.60% | +0.04 pp |
| Purchases per click | 5.21% | 4.82% | −0.39 pp |
| Purchases per impression | 0.61% | 0.57% | −0.04 pp |

The [input file](data/saved_views.csv) transcribes the dashboard cards and preserves rounded count labels. The chart starts with Facebook's rates, swaps in Instagram's click rate, then swaps in its purchase-to-click ratio. The net difference is about **41 fewer recorded purchases per 100,000 impressions**. This arithmetic comparison cannot identify a cause or show that a particular click led to a purchase.

For equal cost per purchase, the ratio of platform CPMs must equal the ratio of purchases per impression. Multiplying the two higher-precision funnel rates gives an Instagram-to-Facebook price threshold of **0.933**. Allowing each displayed input to vary by half its last digit gives a required discount of **6.43% to 6.96%**. This range describes rounding only. Campaign mix, attribution and sampling uncertainty remain unresolved.

## What to verify before a budget change

1. **Reconcile costs.** Both pages show 2.5M. The model sums campaign budgets and a platform filter only reaches ads and events. Adding these cards would double count the plan. The template's CPC and CPM measures use planned budget. Obtain actual spend by platform, campaign and day before comparing prices.
2. **Match the campaigns.** Align objectives, dates, placements and attribution windows. Check the June slicer's interactions with the KPI cards. The saved views cannot establish the exact period. Compare distinct orders, refunds and contribution per order before drawing a profit conclusion.
3. **Test the post-click experience.** Within each platform, randomise eligible visitors to the existing page or a revised page. Predefine the attribution window, minimum detectable improvement and sample size. Compare verified purchases per assigned visitor and check contribution after media costs before scaling.

## Reproduce the analysis

Use Python 3.10+ with the standard library. The included snapshot is sufficient for these commands.

```bash
python analysis.py --check
python -m unittest -v
python analysis.py
```

The first command checks the template's filters, relationships, source columns and core DAX formulas, then verifies the chart against the transcribed values. The final command regenerates the SVG. The original event exports are absent, so the historical counts cannot be independently reproduced. For a compatible export, follow the [local validation and Power BI instructions](powerbi/README.md).

<details>
<summary>Original project material</summary>

[Requirements](Bussiness%20Requirement.pdf) · [Domain notes](Domain%20Knowledge.pdf) · [Original dashboard commentary](Dashboard%20Insights.pdf)

The original notes describe a modelled advertising dataset. Event counts can include repeat users. The gender chart shows the ad's targeting setting, while the age chart uses user age. The archived suggestions on targeting and geography require separate testing. The model contains no actual spend or order revenue to support a return-on-ad-spend claim.

![Facebook report with event measures and format breakdown](Facebook%20Dashboard.png)
![Instagram report with event measures and format breakdown](Instagram%20Dashboard.png)

</details>
