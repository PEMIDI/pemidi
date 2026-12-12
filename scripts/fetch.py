"""Fetch public GitHub stats for the Signal card and print them as JSON.

Usage: GITHUB_TOKEN=... python3 scripts/fetch.py <login> > data.json
"""
import datetime
import json
import os
import sys
import urllib.request

LOGIN = sys.argv[1]
TOKEN = os.environ['GITHUB_TOKEN']


def gql(query):
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        data=json.dumps({'query': query}).encode(),
        headers={'Authorization': f'bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'profile-signal'},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get('errors'):
        sys.exit(f'GraphQL error: {body["errors"]}')
    return body['data']['user']


created = gql(f'query {{ user(login: "{LOGIN}") {{ createdAt }} }}')['createdAt']
first_year = int(created[:4])
this_year = datetime.date.today().year

years = ' '.join(
    f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") '
    f'{{ contributionCalendar {{ totalContributions }} }}'
    for y in range(first_year, this_year + 1)
)
user = gql(f'''query {{ user(login: "{LOGIN}") {{
  {years}
  pullRequests(states: MERGED) {{ totalCount }}
  repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {{
    totalCount
    nodes {{ stargazerCount languages(first: 10, orderBy: {{field: SIZE, direction: DESC}}) {{ edges {{ size node {{ name color }} }} }} }}
  }}
}} }}''')

langs = {}
for repo in user['repositories']['nodes']:
    for e in repo['languages']['edges']:
        name = e['node']['name']
        langs.setdefault(name, {'size': 0, 'color': e['node']['color'] or '#71717A'})
        langs[name]['size'] += e['size']

json.dump({
    'first_year': first_year,
    'per_year': {str(y): user[f'y{y}']['contributionCalendar']['totalContributions'] for y in range(first_year, this_year + 1)},
    'merged_prs': user['pullRequests']['totalCount'],
    'public_repos': user['repositories']['totalCount'],
    'stars': sum(r['stargazerCount'] for r in user['repositories']['nodes']),
    'languages': langs,
}, sys.stdout, indent=1)
