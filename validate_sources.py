"""Local source checks and a platform-level rebuild. No output files or network calls."""
import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

from analysis import check_template, read_model


def rows(folder, name, columns):
    path = folder / (name + '.csv')
    with path.open(encoding='cp1252', newline='') as stream:
        data = csv.DictReader(stream, strict=True)
        if data.fieldnames != columns:
            raise ValueError(f'Unexpected headers in {path.name}. Expected {columns}')
        for index, row in enumerate(data, start=2):
            if None in row or None in row.values() or data.line_num != index:
                raise ValueError(f'Check field count or multiline CSV record in {path.name}, line {index}')
            yield index, row


def integer(value):
    if not value.isascii() or not value.isdecimal() or int(value) >= 2**63:
        raise ValueError('Expected an unsigned identifier within the Int64 range')
    return int(value)


def key(value):
    if not value or value != value.strip():
        raise ValueError('Expected a nonblank key without surrounding whitespace')
    return value.casefold()


def unique(keys, identifier, name, line):
    if identifier in keys:
        raise ValueError(f'Duplicate key in {name} at line {line}')
    keys.add(identifier)


def audit(folder, schema):
    campaigns, users, ads, events = set(), set(), {}, set()
    for line, row in rows(folder, 'campaigns', schema['campaigns']):
        unique(campaigns, integer(row['campaign_id']), 'campaigns', line)
        budget = Decimal(row['total_budget'])
        if not budget.is_finite() or budget < 0:
            raise ValueError(f'Invalid campaign budget at line {line}')
    for line, row in rows(folder, 'users', schema['users']):
        unique(users, key(row['user_id']), 'users', line)
    for line, row in rows(folder, 'ads', schema['ads']):
        identifier = integer(row['ad_id'])
        if identifier in ads or integer(row['campaign_id']) not in campaigns:
            raise ValueError(f'Duplicate ad or missing campaign at line {line}')
        platform = key(row['ad_platform'])
        if platform not in ('facebook', 'instagram'):
            raise ValueError(f'Unexpected platform at line {line}')
        ads[identifier] = platform

    counts = {'facebook': Counter(), 'instagram': Counter()}
    for line, row in rows(folder, 'ad_events', schema['ad_events']):
        unique(events, integer(row['event_id']), 'ad_events', line)
        ad = integer(row['ad_id'])
        if ad not in ads or key(row['user_id']) not in users:
            raise ValueError(f'Missing ad or user at event line {line}')
        if not row['timestamp'].strip():
            raise ValueError(f'Missing timestamp at event line {line}')
        counts[ads[ad]][key(row['event_type'])] += 1
    if not all((campaigns, users, ads, events)):
        raise ValueError('One or more source tables are empty')
    return counts


def rate(numerator, denominator):
    return f'{numerator / denominator:.2%}' if denominator else 'undefined'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, help='Folder containing the four original CSV files')
    args = parser.parse_args()
    counts = audit(args.folder, check_template(*read_model()))
    known = {'impression', 'click', 'purchase', 'share', 'comment'}
    for name, counter in counts.items():
        imp, click, buy = (counter[x] for x in ('impression', 'click', 'purchase'))
        extra = sum(n for event, n in counter.items() if event not in known)
        print(name, f'{imp:,} impressions, {click:,} clicks, {buy:,} purchase events')
        print('CTR', rate(click, imp), 'Purchases / clicks', rate(buy, click),
              'Purchases / impressions', rate(buy, imp), 'Other event rows', extra)


if __name__ == '__main__':
    main()
