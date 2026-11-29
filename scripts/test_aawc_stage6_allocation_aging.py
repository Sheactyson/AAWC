"""Execute migration source with explicit province/character scopes; not CK3 evidence."""
import unittest
from test_aawc_cohort_bounded_arithmetic import SourceVM, parse, S
from validate_aawc_reforging_stage1_cohort_engine import MOD_ROOT, definition_body, top_level_definitions

PREFIX = 'aawc_s6_local_slot_'
class AgingVM(SourceVM):
    def __init__(self):
        super().__init__()
        self.scopes = {}
        self.characters = []
        text = (MOD_ROOT / 'common/scripted_effects/aawc_stage6_allocation_aging_effects.txt').read_text(encoding='utf-8-sig')
        for name in top_level_definitions(text): self.effects[name] = parse(definition_body(text, name))
    def value(self, expr, initial=0):
        if isinstance(expr, str) and expr.startswith('scope:'):
            key, _, variable = expr[6:].partition('.var:')
            return self.scopes[key].get(variable, 0) if variable else id(self.scopes[key])
        return super().value(expr, initial)
    def in_scope(self, state, action):
        old = self.vars
        self.vars = state
        try: return action()
        finally: self.vars = old
    def condition(self, body):
        return all(self.in_scope(self.scopes[k[6:]], lambda: self.condition(v)) if k.startswith('scope:') and isinstance(v,list) else super(AgingVM,self).condition([(k,o,v)]) for k,o,v in body)
    def run(self, body):
        branch = False
        for k,o,v in body:
            if k in ('if', 'else_if'):
                take = (k == 'if' or not branch) and self.condition(next(a for b,_,a in v if b == 'limit'))
                if k == 'if': branch = False
                if take:
                    self.run([x for x in v if x[0] != 'limit']); branch = True
                continue
            if k == 'else':
                if not branch: self.run(v)
                continue
            if k == 'change_variable':
                name = next(a for b,_,a in v if b == 'name')
                if name.startswith(PREFIX) and name not in self.vars:
                    raise AssertionError('Undefined allocation destination: '+name)
            if k == 'save_scope_as': self.scopes[v] = self.vars
            elif k.startswith('scope:'): self.in_scope(self.scopes[k[6:]], lambda: self.run(v))
            elif k == 'every_living_character':
                for state in self.characters:
                    def visit():
                        if self.condition(next(a for b,_,a in v if b == 'limit')): self.run([x for x in v if x[0] != 'limit'])
                    self.in_scope(state, visit)
            else: super().run([(k,o,v)])
    def migrate(self, source, dest, amount):
        self.call('aawc_s6_local_age_allocations_effect', FROM='age_'+source, TO='age_'+dest, FROM_BUCKET='young' if int(source[:2])<40 else 'older', TO_BUCKET='young' if int(dest[:2])<40 else 'older', AMOUNT=amount)
    def slot(self, owner, n, station, age, count):
        p=PREFIX+f'{n:02}_'
        owner.update({p+'regiment':n*S,p+'station':id(station),p+'alloc_age_'+age:count*S,p+('young' if int(age[:2])<40 else 'older')+'_alloc':count*S})

class MigrationTests(unittest.TestCase):
    def test_cross_cohort_and_no_demographic_write(self):
        v=AgingVM(); h=v.vars; h['population']=1000*S; c={}; v.characters=[c]
        v.slot(c,1,h,'35_39',12); v.migrate('35_39','40_44',12)
        p=PREFIX+'01_'
        self.assertEqual([c[p+x]//S for x in ('alloc_age_35_39','alloc_age_40_44','young_alloc','older_alloc')],[0,12,0,12])
        self.assertEqual(h,{'population':1000*S})
        self.assertNotIn('aawc_s6_age_take',c)
    def test_budget_shared_across_slots_and_holding_isolation(self):
        v=AgingVM(); h=v.vars; other={}; c={}; v.characters=[c]
        v.slot(c,1,other,'35_39',20); v.slot(c,2,h,'35_39',6); v.slot(c,3,h,'35_39',8)
        v.migrate('35_39','40_44',10)
        self.assertEqual([c.get(PREFIX+f'{n:02}_alloc_age_40_44',0)//S for n in (1,2,3)],[0,6,4])
        self.assertEqual(c[PREFIX+'03_alloc_age_35_39'],4*S)
    def test_no_double_aging_and_zero_budget(self):
        v=AgingVM(); c={}; v.characters=[c]; v.slot(c,1,v.vars,'35_39',12)
        v.migrate('40_44','45_49',0); v.migrate('35_39','40_44',12)
        self.assertNotIn(PREFIX+'01_alloc_age_45_49',c)
        before=dict(c); v.migrate('35_39','40_44',0); self.assertEqual(c,before)
    def test_partial_and_multiple_owners(self):
        v=AgingVM(); a={}; b={}; v.characters=[a,b]
        v.slot(a,1,v.vars,'20_24',3); v.slot(b,1,v.vars,'20_24',7)
        v.migrate('20_24','25_29',5)
        self.assertEqual(a[PREFIX+'01_alloc_age_25_29'],3*S)
        self.assertEqual(b[PREFIX+'01_alloc_age_25_29'],2*S)
        self.assertEqual(b[PREFIX+'01_young_alloc'],7*S)
    def test_generator_commit_order_and_actual_amounts(self):
        from generate_aawc_cohort_rounding import generate, OUTPUT
        expected=generate()[OUTPUT]
        self.assertEqual(OUTPUT.read_text(encoding='utf-8-sig'),expected)
        body=definition_body(expected,'aawc_reforging_round_military_aging_effect')
        calls=[v for k,_,v in parse(body) if k=='if'][-1]
        hooks=[v for k,_,v in calls if k=='aawc_s6_local_age_allocations_effect']
        self.assertEqual(len(hooks),8)
        self.assertEqual([dict((k,v) for k,_,v in h)['FROM'] for h in hooks],['age_'+x for x in ('50_54','45_49','40_44','35_39','30_34','25_29','20_24','15_19')])
        for h in hooks:
            amount=dict((k,v) for k,_,v in h)['AMOUNT']
            self.assertEqual(amount, 'var:aawc_s6_age_commit_amount')
        snapshots=[v for k,_,v in calls if k=='set_variable' and ('name','=','aawc_s6_age_commit_amount') in v]
        self.assertEqual(len(snapshots),8)
        for snapshot in snapshots:
            self.assertIn('apportion_allocation',str(snapshot)); self.assertIn('military_forced',str(snapshot))
        self.assertEqual(sum(k=='remove_variable' and v=='aawc_s6_age_commit_amount' for k,_,v in calls),8)

    def test_release_declares_all_native_macro_arguments_and_conserves_parent(self):
        from generate_aawc_cohort_rounding import generate, OUTPUT
        body=definition_body(generate()[OUTPUT], 'aawc_reforging_round_release_band_effect')
        import re
        self.assertEqual(set(re.findall(r'\$([A-Z_]+)\$',body)), {'BAND','MILITARY','AMOUNT'})
        v=AgingVM(); v.initialize(10000)
        band='aawc_reforging_cohort_age_20_24'; military='aawc_reforging_military_age_20_24'
        parent=v.vars[band]
        v.call('aawc_reforging_cohort_classify_military_effect', BAND=band, MILITARY=military, AMOUNT=12)
        v.call('aawc_reforging_cohort_release_military_effect', BAND=band, MILITARY=military, AMOUNT=12)
        self.assertEqual(v.vars[military],0)
        self.assertEqual(v.vars[band],parent)


    def test_fresh_registration_copy_and_migration_conserve_exact_overlay(self):
        import random
        text = (MOD_ROOT / 'common/scripted_effects/aawc_stage6_local_maa_effects.txt').read_text(encoding='utf-8-sig')
        v = AgingVM()
        v.effects['aawc_s6_local_copy_commit_age_effect'] = parse(definition_body(text, 'aawc_s6_local_copy_commit_age_effect'))
        register = parse(definition_body(text, 'aawc_s6_local_register_slot_effect'))[0][2]
        # Execute registration's actual allocation initializers, before its process call.
        initializers = [x for x in register if x[0] == 'set_variable' and any(k == 'name' and ('_alloc' in a) for k,_,a in x[2])]
        v.effects['initialize_slot'] = initializers
        self.assertEqual(len(initializers), 11)
        order = [k for k,_,_ in register]
        self.assertLess(max(i for i,x in enumerate(register) if x in initializers), order.index('aawc_s6_local_process_slot_effect'))
        ages = ['15_19','20_24','25_29','30_34','35_39','40_44','45_49','50_54','55_59']
        rng = random.Random(637)
        for case in range(160):
            v.vars = {}; v.initialize(10000); h = v.vars; owner = {}; v.characters = [owner]
            slot = case % 16 + 1; p = PREFIX+f'{slot:02}_'
            owner[p+'regiment'] = slot*S; owner[p+'station'] = id(h)
            v.in_scope(owner, lambda: v.call('initialize_slot', SLOT=f'{slot:02}'))
            self.assertTrue(all(p+'alloc_age_'+a in owner for a in ages))
            v.scopes['aawc_s6_local_current_station'] = h
            for pulse in range(2):
                distribution = [0]*9
                for _ in range(6): distribution[rng.randrange(9)] += 1
                for age, amount in zip(ages, distribution):
                    # Real Stage 1 classification source changes the exact holding overlay.
                    if amount:
                        v.call('aawc_reforging_cohort_classify_military_effect', BAND='aawc_reforging_cohort_age_'+age, MILITARY='aawc_reforging_military_age_'+age, AMOUNT=amount)
                    h['aawc_s6_local_commit_age_'+age] = amount*S
                    v.in_scope(owner, lambda: v.call('aawc_s6_local_copy_commit_age_effect', SLOT=f'{slot:02}', AGE=age))
                for age in ages:
                    self.assertEqual(owner[p+'alloc_age_'+age], h.get('aawc_reforging_military_age_'+age,0))
                self.assertEqual(sum(owner[p+'alloc_age_'+a] for a in ages), (pulse+1)*6*S)
            owner[p+'young_alloc'] = sum(owner[p+'alloc_age_'+a] for a in ages[:5])
            owner[p+'older_alloc'] = sum(owner[p+'alloc_age_'+a] for a in ages[5:])
            for source,dest in reversed(list(zip(ages,ages[1:]))):
                amount = owner[p+'alloc_age_'+source]//S
                v.migrate(source,dest,amount)
            self.assertEqual(sum(owner[p+'alloc_age_'+a] for a in ages),12*S)
            self.assertEqual(owner[p+'young_alloc']+owner[p+'older_alloc'],12*S)
            self.assertTrue(all(p+'alloc_age_'+a in owner for a in ages))

    def test_destination_adds_existing_and_materializes_empty(self):
        for destination in (None,0,7*S):
            v=AgingVM(); c={}; v.characters=[c]; v.slot(c,1,v.vars,'35_39',6)
            if destination is not None:
                c[PREFIX+'01_alloc_age_40_44']=destination
                c[PREFIX+'01_older_alloc']=destination
            v.migrate('35_39','40_44',6)
            self.assertEqual(c[PREFIX+'01_alloc_age_40_44'],(destination or 0)+6*S)
            self.assertEqual(c[PREFIX+'01_older_alloc'],(destination or 0)+6*S)

if __name__=='__main__': unittest.main()
