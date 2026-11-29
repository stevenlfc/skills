import copy
import importlib.util
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('contract',ROOT/'scripts/model_contract.py')
contract=importlib.util.module_from_spec(spec)
spec.loader.exec_module(contract)


class RelationContractTests(unittest.TestCase):
    def setUp(self):
        self.model={'schema_version':1,'title':'Independent research relation',
                    'nodes':[{'id':'observation','kind':'finding','label':'Observation'},
                             {'id':'hypothesis','kind':'claim','label':'Hypothesis'}],
                    'relations':[{'id':'supports','from':'observation','to':'hypothesis','kind':'supports',
                                  'label':'Supports under stated conditions','status':'verified','evidenceIds':['record']}],
                    'evidence':[{'id':'record','source':'Supplied research record','locator':'paragraph 4'}]}

    def test_accepts_non_software_domain(self):
        self.assertEqual([],contract.validate_model(self.model))

    def test_rejects_dangling_endpoint(self):
        self.model['relations'][0]['to']='not-present'
        self.assertTrue(any('unknown to' in e for e in contract.validate_model(self.model)))

    def test_evidence_reference_does_not_establish_truth_but_must_exist(self):
        self.model['relations'][0]['evidenceIds']=['missing']
        self.assertTrue(any('unknown evidence' in e for e in contract.validate_model(self.model)))
        self.model['relations'][0]['evidenceIds']=[]
        self.assertTrue(any('requires evidence' in e for e in contract.validate_model(self.model)))

    def test_duplicate_identity_and_false_group_membership(self):
        self.model['nodes'].append(copy.deepcopy(self.model['nodes'][0]))
        self.assertTrue(any('duplicate nodes' in e for e in contract.validate_model(self.model)))
        self.model['nodes'].pop()
        self.model['groups']=[{'id':'g','label':'Selected scope','nodeIds':['observation'],'relationIds':['supports']}]
        self.assertTrue(any('leaves group' in e for e in contract.validate_model(self.model)))

    def test_malformed_endpoint_reports_error_without_exception(self):
        self.model['relations'][0]['from']=['not-an-id']
        self.assertTrue(contract.validate_model(self.model))

    def test_undirected_and_illustrative_are_distinct_from_verified(self):
        self.model['relations'][0].update(direction='undirected',status='illustrative',evidenceIds=[])
        self.assertEqual([],contract.validate_model(self.model))


if __name__=='__main__':unittest.main()
