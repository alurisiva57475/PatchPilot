def calculate_risk(changes):
    weights={'Endpoint':30,'Parameter':15,'Request body':20,'Response':20,'Schema':15}
    score=min(100,sum(weights.get(c.get('category'),10) for c in changes if c.get('severity')=='Breaking'))
    level='Low' if score==0 else 'Moderate' if score<40 else 'High' if score<70 else 'Critical'
    return score,level

def summarize_changes(changes):
    result={'breaking':0,'review':0,'informational':0,'by_category':{}}
    for c in changes:
        key=c.get('severity','Review').lower()
        result[key if key in ('breaking','review','informational') else 'review']+=1
        cat=c.get('category','Other'); result['by_category'][cat]=result['by_category'].get(cat,0)+1
    return result
