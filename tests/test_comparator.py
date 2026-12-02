import unittest
from core.comparator import compare_specs
from core.risk_analyzer import calculate_risk, summarize_changes

class ComparatorTests(unittest.TestCase):
    def test_removed_endpoint_is_breaking(self):
        old={'paths':{'/items':{'get':{'responses':{'200':{'description':'ok'}}}}}}
        self.assertEqual(compare_specs(old,{'paths':{}})[0]['severity'],'Breaking')
    def test_added_endpoint_is_informational(self):
        old={'paths':{}}; new={'paths':{'/items':{'get':{'responses':{'200':{'description':'ok'}}}}}}
        self.assertEqual(compare_specs(old,new)[0]['severity'],'Informational')
    def test_removed_response_property_is_breaking(self):
        schema1={'type':'object','properties':{'id':{'type':'integer'},'name':{'type':'string'}}}
        schema2={'type':'object','properties':{'id':{'type':'integer'}}}
        old={'paths':{'/x':{'get':{'responses':{'200':{'content':{'application/json':{'schema':schema1}}}}}}}}
        new={'paths':{'/x':{'get':{'responses':{'200':{'content':{'application/json':{'schema':schema2}}}}}}}}
        self.assertTrue(any("Property 'name' removed" in c['summary'] for c in compare_specs(old,new)))
    def test_newly_required_schema_property_is_breaking(self):
        a={'type':'object','properties':{'name':{'type':'string'}}}; b={'type':'object','required':['name'],'properties':{'name':{'type':'string'}}}
        old={'paths':{'/x':{'post':{'requestBody':{'content':{'application/json':{'schema':a}}}}}}}
        new={'paths':{'/x':{'post':{'requestBody':{'content':{'application/json':{'schema':b}}}}}}}
        self.assertTrue(any('now required' in c['summary'] for c in compare_specs(old,new)))
    def test_risk_summary(self):
        changes=[{'category':'Endpoint','severity':'Breaking'}]
        self.assertEqual(calculate_risk(changes),(30,'Moderate'))
        self.assertEqual(summarize_changes(changes)['breaking'],1)

if __name__=='__main__': unittest.main()
