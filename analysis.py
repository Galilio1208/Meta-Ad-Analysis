"""Reconcile the displayed rates, then show the price required for equal acquisition cost."""
import argparse
import csv
import json
import re
import zipfile
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HALF = D('0.005')  # half of the final displayed percentage point digit
SOURCES = ('ad_events', 'ads', 'campaigns', 'users')


def read_model():
    """Read metadata only. Do not execute the embedded queries or expose source paths."""
    with zipfile.ZipFile(ROOT / 'MetaAdsReport.pbit') as template:
        model = json.loads(template.read('DataModelSchema').decode('utf-16-le'))['model']
        pages = json.loads(template.read('Report/Layout').decode('utf-16-le'))['sections']
    return model, pages


def check_template(model, pages):
    tables = {table['name']: table for table in model['tables']}
    if {p['displayName'] for p in pages} != {'Facebook', 'Instagram'}:
        raise ValueError('Platform pages have changed')
    for p in pages:
        filt, = json.loads(p['filters'])
        field = filt['expression']['Column']
        value = filt['filter']['Where'][0]['Condition']['In']['Values'][0][0]['Literal']['Value']
        if (field['Expression']['SourceRef']['Entity'], field['Property'], value) != (
                'ads', 'ad_platform', "'" + p['displayName'] + "'"):
            raise ValueError('Check page filters before comparing platforms')
    paths = {(r['fromTable'], r['fromColumn'], r['toTable'], r['toColumn'])
             for r in model['relationships']
             if r.get('isActive', True) and r.get('crossFilteringBehavior', 'oneDirection') == 'oneDirection'}
    for child, parent, key in [('ad_events', 'ads', 'ad_id'), ('ads', 'campaigns', 'campaign_id'),
                               ('ad_events', 'users', 'user_id')]:
        if (child, key, parent, key) not in paths:
            raise ValueError(f'Check filter direction for {child} and {parent}')
    measures = {}
    for m in tables['ad_events']['measures']:
        expr = m['expression']
        measures[m['name']] = re.sub(r'\s+', '', ''.join(expr))
    required = {
        'CTR (Click-Through Rate)': 'DIVIDE([Clicks],[Impressions],0)',
        'Conversion Rate': 'DIVIDE([Purchases(Conversions)],[Clicks],0)',
        'Purchase Rate': 'DIVIDE([Purchases(Conversions)],[Impressions],0)',
        'Total Budget': 'SUM(campaigns[total_budget])',
        'CPC': 'DIVIDE([TotalBudget],[Clicks],0)',
        'CPM': 'DIVIDE([TotalBudget],[Impressions],0)*1000',
    }
    for name, event in [('Impressions', 'Impression'), ('Clicks', 'Click'),
                        ('Purchases (Conversions)', 'Purchase')]:
        required[name] = f'COUNTROWS(FILTER(ad_events,ad_events[event_type]="{event}"))'
    for name, expected in required.items():
        if measures.get(name) != expected:
            raise ValueError(f'Review the changed measure {name} before reusing this analysis')
    schemas = {}
    for name in SOURCES:
        table = tables[name]
        schemas[name] = [c['sourceColumn'] for c in table['columns'] if 'sourceColumn' in c]
        query = '\n'.join(table['partitions'][0]['source']['expression'])
        if name + '.csv' not in query or 'File.Contents' not in query:
            raise ValueError(f'Review source instructions for {name}')
    return schemas


def rates():
    with (ROOT / 'data/saved_views.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    if [r['platform'] for r in rows] != ['Facebook', 'Instagram']:
        raise ValueError('Expected exactly one row per platform in the published order')
    pairs = []
    for r in rows:
        ctr, cvr, pr = (D(r[key]) for key in
                        ('ctr_pct', 'purchases_per_click_pct', 'purchases_per_impression_pct'))
        if min(ctr, cvr, pr) <= HALF or (ctr * cvr / 100).quantize(D('.01')) != pr:
            raise ValueError('Rates disagree with the displayed purchases per impression')
        pairs.append((ctr, cvr))
    return pairs


def bridge(pairs):
    # Percentage point inputs. Multiply their product by ten for events per 100k.
    (fc, fp), (ic, ip) = pairs
    start, end = fc * fp * 10, ic * ip * 10
    click_change, post_click_change = (ic - fc) * fp * 10, ic * (ip - fp) * 10
    if start + click_change + post_click_change != end:
        raise ArithmeticError('Rate decomposition does not reconcile')
    discounts = [1 - (ic + e) * (ip + e) / ((fc - e) * (fp - e))
                 for e in (HALF, D(0), -HALF)]
    return start, click_change, post_click_change, end, discounts


def draw(result):
    start, clicks, conversion, end, (low, central, high) = result
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="340" viewBox="0 0 960 340" role="img" aria-labelledby="title desc">',
           '<title id="title">Why the Instagram rate is lower</title>',
           f'<desc id="desc">Per 100,000 impressions Facebook implies {start:.1f} purchases. Changing click rate adds {clicks:.1f}, then changing conversion subtracts {-conversion:.1f}.</desc>',
           '<rect width="960" height="340" fill="#f3f7fa" rx="10"/>',
           '<g font-family="Segoe UI, Arial, sans-serif" fill="#16304c">']

    def label(x, y, value, size=16, weight=400, color='#16304c', align='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{align}">{value}</text>')

    label(30, 35, 'META ADS     /     SAVED POWER BI VIEWS', 14, 700, '#086a64')
    label(30, 73, 'Purchase events per 100,000 impressions', 28, 700)
    label(30, 103, 'The rate comparison holds exposure constant. Values use rounded dashboard inputs.', 16)
    rows = [('Facebook', start, '#1e476f'), ('Change click rate', clicks, '#08756f'),
            ('Change purchase rate per click', conversion, '#ae481f'), ('Instagram', end, '#1e476f')]
    pos = 30
    widths = [175, 200, 310, 184]
    for i, (name, number, color) in enumerate(rows):
        width = widths[i]
        svg.append(f'<rect x="{pos}" y="133" width="{width}" height="5" fill="{color}"/>')
        label(pos, 166, name, 17, 600, color)
        value = f'{number:+.3f}' if i in (1, 2) else f'{number:.3f}'
        label(pos, 215, value.replace('-', '−'), 34, 700, color)
        pos += width + 10
    svg.append('<rect y="252" width="960" height="88" fill="#16304c"/>')
    label(30, 288, f'Equal cost per purchase event would require Instagram CPM to be {central:.1%} lower.', 21, 600, '#ffffff')
    label(30, 317, f'Display rounding gives a range of {low:.2%} to {high:.2%}. Actual media prices are unavailable.', 16, 400, '#d6edf3')
    return '\n'.join(svg + ['</g></svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if the chart is stale')
    args = parser.parse_args()
    for name, columns in check_template(*read_model()).items():
        print(name + '.csv', ','.join(columns))
    result = bridge(rates())
    print('Events per 100k and required CPM discounts', result)
    chart = ROOT / 'report/funnel.svg'
    if args.check:
        if chart.read_text(encoding='utf-8') != draw(result):
            raise SystemExit('Regenerate the chart with python analysis.py')
    else:
        chart.write_text(draw(result), encoding='utf-8')
