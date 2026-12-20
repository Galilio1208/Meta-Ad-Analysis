# Power BI refresh and acceptance checks

The original [template](../MetaAdsReport.pbit) stores model definitions, report layout and local source references. The four original CSV files are absent. For an immediate review, use the [saved-view comparison](../README.md).

## Connect a local export

1. Work in a copy. In Power BI Desktop, open the PBIT. If a local file cannot be found, dismiss the refresh error and open **Transform data → Data source settings**. Use **Change Source** on each of the four local file connections or edit the Source step in each query.
2. Run `python analysis.py --check` at the repository root for the exact source headers. Power Query reads comma-separated Windows-1252 files with a header row. The original queries use `QuoteStyle.None`. Check date parsing, decimal conventions, text encoding, timestamps and timezone before applying changes. Use one line per record.
3. Optionally run `python validate_sources.py /path/to/exports` before loading. This local check rejects duplicate identifiers, missing foreign keys, unsupported platforms and negative budgets. It assumes nonnegative numeric event, ad and campaign IDs, case-insensitive text user IDs and decimal-point budgets. Other event types are counted separately. It prints unfiltered platform counts and ratios without exporting user-level data. Keep raw exports outside this repository.
4. Choose **Close & Apply**, then **Refresh**. Compare the unfiltered counts to the DAX results below. Investigate row, date, platform or CSV parsing differences before interpreting rates. Different data releases can produce different results from the two saved screenshots.

## Review the model

Run [Reviewed.dax](Reviewed.dax) in **DAX Query View**. It defines nine query-scoped measures and returns one row per platform. Use **Update model with changes** only in a working copy after checking the preview. Percentages returned by the query are decimal fractions.

| Check | What to change in a working copy | Acceptance test |
| --- | --- | --- |
| Campaign money | Remove the budget and average budget cards from platform views. Hide legacy CPC and CPM. Use **Selected campaign budget** for a separate campaign overview. | Budget is blank for either platform. Compare the overview against one budget per campaign. Do not allocate budget to platforms without delivery costs. |
| Rates | Replace zero fallback rates with the reviewed measures. Format CTR, purchases per click and engagements per impression as percentages. Label the new per-100k measure with its unit. | Zero impressions or clicks produces a blank for the affected ratio. Zero purchases with positive exposure produces zero. |
| Identity | Compare **Distinct users with impressions** to impression rows. Use **Engagements**, the plural measure, for clicks + comments + shares. | Distinct impression users cannot exceed impression rows. **Duplicate event rows** must be zero. The singular legacy **Engagement** counts all events. |
| Audience | Use **User age title** and **Target gender title** on their respective cards. Review the age visual's filter at 50 and disclose any retained exclusions. | Age comes from `users.user_age`. The donut groups by `ads.target_gender`, where All describes ad targeting. |
| Date scope | The June slicer has custom interactions on both pages. Use **Edit interactions** to set filter behaviour for both KPI rows and the ad-type matrix, or label a calendar-only control. Use a full year-month for multi-year sources. | Select two periods with different event counts and verify the intended visuals follow the selection. The saved monthly control alone cannot establish a June reporting window. |

The model links campaigns to ads and ads to events. Filters travel from campaigns down to ads, then events. The ad platform filter does not flow back up to campaigns. Converting these relationships to bidirectional filtering would still leave overlapping campaign budgets across platforms.

Native DAX execution and source refresh require Power BI Desktop and the original exports. The Python checks inspect the template directly and run independently of Desktop.
