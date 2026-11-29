"""Read-only verification of retained native combat evidence; does not pass D9."""
from pathlib import Path
import hashlib, json, re, zipfile

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'playtest/stage6-native-20261123/1.11.6.1'

def block(s, key):
    start = s.index(key) + len(key)
    assert s[start] == '{'
    depth, end = 1, start + 1
    while depth:
        depth += (s[end] == '{') - (s[end] == '}')
        end += 1
    return s[start:end]

def read(name):
    return zipfile.ZipFile(RAW / name).read('gamestate').decode('utf-8-sig')

def verify():
    before, after = read('11-precombat.ck3'), read('12-postcombat.ck3')
    checks = []
    def check(name, result):
        checks.append({'name': name, 'result': 'PASS' if result else 'FAIL'})
    check('native_dates', 'meta_date=7900.2.13' in before and 'meta_date=7900.4.25' in after)
    combat = block(block(after, 'combat_results='), '\n\t\t16777216=')
    check('completed_player_battle', all(x in combat for x in ['location=3373', 'main_participant=34693', 'start_date=7900.2.18', 'end_date=7900.4.12', 'winning_side=1']))
    records = {}
    for rid, pre, post in [(16786656,80,76),(16786668,194,154),(16786843,96,78)]:
        b, a = block(before, f'\n\t\t{rid}='), block(after, f'\n\t\t{rid}=')
        check(f'regiment_{rid}_native_counts', f'owner=34693' in b and f'owner=34693' in a and (f'current={pre}\n' in b or f'size={pre}\n' in b) and f'current={post}\n' in a)
        records[str(rid)] = {'before': b, 'after': a, 'classified_loss_attribution': None}
    check('phase_statistics_present', all(x in combat for x in ['main_losses=', 'pursuit_losses_maa=', 'pursuit_losses_self=']))
    check('completed_statistics_have_no_regiment_link', re.search(r'\b(?:regiment|origin)=', combat) is None)
    check('retained_probe_regiment_unchanged', block(before,'\n\t\t16786629=') == block(after,'\n\t\t16786629='))
    log = (RAW / 'session2-combat-game.log').read_text(encoding='utf-8-sig')
    marker = [x for x in log.splitlines() if 'AAWC S6 PROBE 1.11.6.1 SNAPSHOT BEGIN' in x]
    check('executed_runtime_version_marker', bool(marker))
    return {'candidate':'1.11.6.1', 'checks':checks, 'native_regiments':records,
            'combat_result_excerpt':combat, 'runtime_version_lines':marker,
            'saves':{n:hashlib.sha256((RAW/n).read_bytes()).hexdigest() for n in ['11-precombat.ck3','12-postcombat.ck3']},
            'exact_classified_regiment_attribution':'FAIL acceptance: absent persistent regiment-to-classified-loss link in observed completed-battle records; no callable route demonstrated',
            'limits':['Count differences are observations, not classified casualty transactions.',
                      'Other ongoing battles serialize combat regiment references and soft_casualties. This does not establish a persistent MAA-to-cause callable bridge for this completed battle or prove engine impossibility.',
                      'Combat phase loss floats are not assumed to equal permanent deaths or rounded into an accounting input.'],
            'gate':'BLOCKED / NO FALLBACK'}

if __name__ == '__main__':
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(any(x['result'] != 'PASS' for x in result['checks']))
